from contextlib import closing
import os
import shutil
from pathlib import Path
import runpy
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/ds-devops"


class Devops(unittest.TestCase):
    def shell(self, name, *args, env=None, cwd=None):
        return subprocess.run(["bash", PLUGIN / "shell" / name, *args],
                              capture_output=True, text=True, env=env, cwd=cwd)

    def test_plans(self):
        for engine in ("kubeadm", "k3s"):
            for role in ("first", "control", "worker"):
                self.assertEqual(self.shell("cluster.sh", engine, role, "/test.yaml", "--plan").returncode, 0)
        self.assertNotEqual(self.shell("cluster.sh", "k3s", "other", "/test").returncode, 0)
        self.assertEqual(self.shell("snapshot.sh", "k3s").returncode, 0)
        self.assertEqual(self.shell("schedule.sh", "plan").returncode, 0)

    def test_k3s_binary_origin_and_exact_version(self):
        verify = runpy.run_path(str(PLUGIN / "tools/cluster_config.py"))["verified_binary"]
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "k3s"
            binary.write_text("#!/bin/sh\nexit 0\n")
            binary.chmod(0o755)
            with patch.object(subprocess, "check_output") as execute:
                with self.assertRaisesRegex(ValueError, "root gehören"):
                    verify(binary, "v1.31.4+k3s1")
                execute.assert_not_called()
        # Die Programmausgabe lässt sich unabhängig von den Rechten des Build-Dateisystems prüfen.
        binary = Path("/usr/bin/true").resolve(strict=True)
        tag = "v1.31.4+k3s1"
        for report, accepted in [(f"k3s version {tag} (abc)", True),
                                 ("k3s version v1.31.4+k3s10 (abc)", False),
                                 (f"anderes Programm {tag}", False)]:
            with (self.subTest(report=report), patch.dict(verify.__globals__, trusted=Mock()),
                  patch.object(subprocess, "check_output", return_value=report) as execute):
                if accepted:
                    self.assertEqual(verify(binary, tag), binary)
                else:
                    with self.assertRaisesRegex(ValueError, "K3s-Version"):
                        verify(binary, tag)
                execute.assert_called_once_with([str(binary), "--version"], text=True)

    def test_apply_checks_every_loaded_k3s_path(self):
        validate = runpy.run_path(str(PLUGIN / "tools/cluster_config.py"))["k3s_config"]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.yaml"
            config.write_text("cluster-init: false\n")
            directory = config.with_name("config.yaml.d")
            directory.mkdir()
            layer = directory / "20-first.yaml"
            layer.write_text("cluster-init: true\n")
            status = Path.lstat
            for special, mode, uid, accepted in [
                (layer, stat.S_IFREG | 0o640, 0, True),
                (layer, stat.S_IFREG | 0o640, 1001, False),
                (layer, stat.S_IFREG | 0o664, 0, False),
                (layer, stat.S_IFLNK | 0o777, 0, False),
                (layer, stat.S_IFIFO | 0o600, 0, False),
                (directory, stat.S_IFDIR | 0o775, 0, False),
                (directory, stat.S_IFLNK | 0o777, 0, False),
                (config, stat.S_IFREG | 0o644, 0, False),
            ]:
                def metadata(path):
                    if path == special:
                        return Mock(st_mode=mode, st_uid=uid)
                    info = status(path)
                    return Mock(st_mode=stat.S_IFDIR | 0o755 if stat.S_ISDIR(info.st_mode)
                                else stat.S_IFREG | 0o600, st_uid=0)
                with (self.subTest(special=special, mode=oct(mode), uid=uid),
                      patch.object(Path, "lstat", metadata)):
                    if accepted:
                        validate(config, "first", True)
                    else:
                        with self.assertRaisesRegex(ValueError, "root gehören|Modus"):
                            validate(config, "first", True)

    def test_cluster_preview_validates_files_and_kubeadm_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / "probe.yaml"
            for engine in ("kubeadm", "k3s"):
                result = self.shell("cluster.sh", engine, "worker", config)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(str(config), result.stderr)
            config.write_text("cluster-init: true\n")
            config.chmod(0)
            self.assertIn("lesbare", self.shell("cluster.sh", "k3s", "first", config).stderr)
            config.chmod(0o600)
            native = root / "kubeadm"
            native.write_text('#!/bin/sh\nprintf "%s\n" "$@" > "$CALLS"\nexit "$NATIVE_STATUS"\n')
            native.chmod(0o755)
            calls = root / "calls"
            env = dict(os.environ, PATH=tmp + ":" + os.environ["PATH"], CALLS=str(calls), NATIVE_STATUS="0")
            def preview(role, env):
                if os.geteuid() == 0:
                    # Root-Shells nutzen Systempfade. Die native Testattrappe bleibt im Testverzeichnis.
                    validate = runpy.run_path(str(PLUGIN / "tools/cluster_config.py"))["kubeadm_config"]
                    with patch.object(os, "geteuid", return_value=1000), patch.dict(os.environ, env):
                        try:
                            validate(config, role, False)
                        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
                            return subprocess.CompletedProcess([], 1, "", str(exc))
                    return subprocess.CompletedProcess([], 0, "", "")
                return self.shell("cluster.sh", "kubeadm", role, config, env=env)

            api = "apiVersion: kubeadm.k8s.io/v1beta4\n"
            for role, content, valid in [
                ("first", "kind: InitConfiguration", True),
                ("worker", "kind: JoinConfiguration", True),
                ("control", "kind: JoinConfiguration\n'controlPlane': {}", True),
                ("worker", "kind: JoinConfiguration\ncontrolPlane: {}", False),
                ("control", "kind: JoinConfiguration", False),
                ("first", "kind: JoinConfiguration", False),
                ("worker", "kind: [", False),
            ]:
                with self.subTest(role=role, content=content):
                    config.write_text(api + content)
                    result = preview(role, env)
                    self.assertEqual(result.returncode == 0, valid, result.stderr)
                    if valid:
                        self.assertEqual(calls.read_text().splitlines(), ["config", "validate", "--config", str(config)])
                        calls.unlink()
                    else:
                        self.assertFalse(calls.exists())
            config.write_text(api + "kind: JoinConfiguration")
            result = preview("worker", dict(env, NATIVE_STATUS="1"))
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(calls.is_file())

    def test_root_kubeadm_checks_the_canonical_executable(self):
        validate = runpy.run_path(str(PLUGIN / "tools/cluster_config.py"))["kubeadm_config"]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "join.yaml"
            config.write_text("apiVersion: kubeadm.k8s.io/v1beta4\nkind: JoinConfiguration\n")
            binary = Path(tmp) / "kubeadm"
            binary.touch()
            binary.chmod(0o755)
            with (patch.object(os, "geteuid", return_value=0), patch.dict(os.environ, PATH=tmp),
                  patch.object(shutil, "which", return_value=str(binary)) as lookup,
                  patch.object(subprocess, "run") as execute):
                with self.assertRaisesRegex(ValueError, "root gehören"):
                    validate(config, "worker", False)
                self.assertNotIn(tmp, lookup.call_args.kwargs["path"].split(os.pathsep))
                execute.assert_not_called()
                canonical = Path("/usr/bin/kubeadm")
                with patch.dict(validate.__globals__, trusted_executable=Mock(return_value=canonical)):
                    self.assertEqual(validate(config, "worker", False), canonical)
                execute.assert_called_once_with([str(canonical), "config", "validate", "--config", str(config)],
                                                stdout=sys.stderr, check=True)

    def test_k3s_join_accepts_both_token_forms_without_printing_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.yaml"
            layer = config.with_name("config.yaml.d") / "20-join.yaml"
            layer.parent.mkdir()
            marker = "BEISPIELWERT"
            base = "server: https://cluster.example.invalid\n"
            for role in ("control", "worker"):
                for main, extra, valid in [
                    (f"token: {marker}", "", True),
                    ("", f"token: {marker}", True),
                    ("token-file: /run/test-datei", "", True),
                    (f"token: {marker}", "token-file: ''", True),
                    ("token: ''", "token-file: /run/test-datei", True),
                    (f"token: {marker}", "cluster-init: true", False),
                    ("token: '   '", "", False),
                ]:
                    with self.subTest(role=role, main=main, extra=extra):
                        config.write_text(base + main)
                        layer.write_text(extra)
                        run = self.shell("cluster.sh", "k3s", role, config)
                        self.assertEqual(run.returncode == 0, valid, run.stderr)
                        self.assertNotIn(marker, run.stdout + run.stderr)

    def test_firewall_validation(self):
        cmd = [sys.executable, PLUGIN / "tools/host.py", "--admin-net"]
        self.assertEqual(subprocess.run(cmd + ["192.0.2.0/24", "--fail2ban"], capture_output=True).returncode, 0)
        for args in [["0.0.0.0/0"], ["192.0.2.1", "--allow", "192.0.2.0/24,90000,tcp"]]:
            self.assertNotEqual(subprocess.run(cmd + args, capture_output=True).returncode, 0)

    def test_k3s_missing_binary_and_yaml_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bash").symlink_to("/bin/bash")
            config = root / "config.yaml"
            missing = self.shell("cluster.sh", "k3s", "control", config, "--apply", env=dict(os.environ, PATH=tmp))
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("K3s-Binary fehlt", missing.stderr)
            join = "server: https://cluster.invalid\ntoken-file: /run/test-token\n"
            for value in ("true # erster Knoten", '"true"', "'true'", "TRUE"):
                config.write_text(join + "cluster-init: " + value)
                for role in ("control", "worker"):
                    denied = self.shell("cluster.sh", "k3s", role, config)
                    self.assertNotEqual(denied.returncode, 0)
                    self.assertIn("keinen Cluster initialisieren", denied.stderr)
                self.assertEqual(self.shell("cluster.sh", "k3s", "first", config).returncode, 0)
            config.write_text(join + 'cluster-init: "false"\n')
            self.assertEqual(self.shell("cluster.sh", "k3s", "control", config).returncode, 0)
            layer = root / "config.yaml.d/20-init.yaml"
            layer.parent.mkdir()
            layer.write_text("cluster-init: true\n")
            self.assertNotEqual(self.shell("cluster.sh", "k3s", "worker", config).returncode, 0)

    def test_fail2ban_validates_jail_before_service_start(self):
        main = runpy.run_path(str(PLUGIN / "tools/host.py"))["main"]
        args = ["host.py", "--admin-net", "192.0.2.0/24", "--fail2ban", "--apply", "--console-verified"]
        old = "# ds-devops\n[sshd]\nport = 2222\n"
        for previous, failure in [(old, "stage"), (None, "stage"), (old, "live"), (None, "live"),
                                  (old, "other-writer"), (old, None)]:
            valid = failure is None
            with self.subTest(existing=bool(previous), failure=failure), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                config = root / "etc/fail2ban"
                jail = config / "jail.d/90-ds-devops.local"
                jail.parent.mkdir(parents=True)
                (root / "etc/os-release").write_text("ID=ubuntu\n")
                (config / "jail.conf").write_text("[DEFAULT]\n")
                if previous:
                    jail.write_text(previous)

                def host_path(path):
                    path = Path(path)
                    return root / path.relative_to("/") if path.is_relative_to("/etc") else path

                commands = []
                checked_dirs = []
                other_jail = "# ds-devops\n[sshd]\nport = 2022\n"

                def run(cmd, *, check):
                    commands.append(tuple(cmd))
                    if cmd[0] == "fail2ban-client" and "-t" in cmd:
                        checked = Path(cmd[cmd.index("-c") + 1]) if "-c" in cmd else config
                        self.assertIn("port = 22\n", (checked / jail.relative_to(config)).read_text())
                        checked_dirs.append(checked)
                        if checked != config and failure in {"live", "other-writer"}:
                            (config / "jail.conf").write_text("[Geänderte Basis]\n")
                        if checked == config and failure == "other-writer":
                            replacement = jail.with_suffix(".tmp")
                            replacement.write_text(other_jail)
                            replacement.replace(jail)
                        if ((checked != config and failure == "stage")
                                or (checked / "jail.conf").read_text() != "[DEFAULT]\n"):
                            raise subprocess.CalledProcessError(1, cmd)

                with (patch.dict(main.__globals__, Path=host_path), patch.object(sys, "argv", args),
                      patch.object(os, "geteuid", return_value=0), patch.dict(os.environ, SSH_CONNECTION=""),
                      patch.object(subprocess, "check_output", return_value="port 22\n"),
                      patch.object(subprocess, "run", side_effect=run), patch("builtins.print")):
                    if valid:
                        main()
                    else:
                        with self.assertRaises(subprocess.CalledProcessError):
                            main()
                if valid:
                    self.assertIn("port = 22\n", jail.read_text())
                else:
                    self.assertEqual(jail.read_text() if jail.exists() else None,
                                     other_jail if failure == "other-writer" else previous)
                self.assertEqual(config in checked_dirs, failure != "stage")
                if failure != "stage":
                    self.assertEqual(checked_dirs[-1], config)
                self.assertEqual(("systemctl", "enable", "--now", "fail2ban") in commands, valid)

    def test_consistent_sqlite_export_and_missing_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "agent #1.db"
            with closing(sqlite3.connect(db)) as c:
                c.execute("create table memory (note text)")
                c.execute("insert into memory values ('Termin')")
                c.commit()
            restic = root / "restic"
            restic.write_text('#!/bin/sh\nif [ "$1" = backup ]; then cp memory.sqlite "$RESULT"; fi\n')
            restic.chmod(0o755)
            password = root / "pass"
            password.touch()
            paths = root / "paths"
            paths.write_text(str(db) + "\n")
            result = root / "restored"
            env = dict(os.environ, PATH=tmp + ":" + os.environ["PATH"], RESTIC_REPOSITORY=tmp,
                       RESTIC_PASSWORD_FILE=str(password), BACKUP_PATHS_FILE=str(paths),
                       RESULT=str(result))
            for source in (str(db), db.name):
                with self.subTest(source=source):
                    run = self.shell("backup.sh", cwd=root, env=dict(env, BACKUP_SQLITE=source))
                    self.assertEqual(run.returncode, 0, run.stderr)
                    with closing(sqlite3.connect(result)) as c:
                        self.assertEqual(c.execute("select note from memory").fetchone(), ("Termin",))
                    result.unlink()
            paths.write_text(str(root / "missing") + "\n")
            self.assertNotEqual(self.shell("backup.sh", env=env).returncode, 0)
