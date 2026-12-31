from contextlib import closing
import os
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/ds-devops"


class Devops(unittest.TestCase):
    def shell(self, name, *args, env=None, cwd=None):
        return subprocess.run(["bash", PLUGIN / "shell" / name, *args],
                              capture_output=True, text=True, env=env, cwd=cwd)

    def test_plans(self):
        for engine in ("kubeadm", "k3s"):
            for role in ("first", "control", "worker"):
                self.assertEqual(self.shell("cluster.sh", engine, role, "/test.yaml").returncode, 0)
        self.assertNotEqual(self.shell("cluster.sh", "k3s", "other", "/test").returncode, 0)
        self.assertEqual(self.shell("snapshot.sh", "k3s").returncode, 0)
        self.assertEqual(self.shell("schedule.sh", "plan").returncode, 0)

    def test_k3s_apply_checks_exact_installed_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            binary = root / "k3s"
            binary.write_text('#!/bin/sh\n[ "$1" = --version ] || exit 2\nprintf "%s\\n" "$REPORT" "go version go1.23"\n')
            binary.chmod(0o755)
            tag = "v1.31.4+k3s1"
            for expected, output, diagnostic in [
                ("", f"k3s version {tag} (abc)", "INSTALL_K3S_VERSION"),
                (tag, "k3s version v1.31.4+k3s10 (abc)", "v1.31.4+k3s10"),
                (tag, f"anderes Programm {tag} (abc)", "K3s-Version"),
                (tag, f"k3s version {tag} (abc)", "Konfiguration muss"),
            ]:
                with self.subTest(expected=expected, output=output):
                    env = dict(os.environ, PATH=tmp + ":" + os.environ["PATH"],
                               INSTALL_K3S_VERSION=expected, REPORT=output)
                    run = self.shell("cluster.sh", "k3s", "first", root / "missing.yaml", "--apply", env=env)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(diagnostic, run.stderr)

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
        for previous, valid in [(old, False), (None, False), (old, True)]:
            with self.subTest(existing=bool(previous), valid=valid), tempfile.TemporaryDirectory() as tmp:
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

                def run(cmd, *, check):
                    commands.append(tuple(cmd))
                    if cmd[0] == "fail2ban-client" and "-t" in cmd:
                        checked = Path(cmd[cmd.index("-c") + 1]) if "-c" in cmd else config
                        self.assertIn("port = 22\n", (checked / jail.relative_to(config)).read_text())
                        self.assertEqual((checked / "jail.conf").read_text(), "[DEFAULT]\n")
                        if not valid:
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
                    self.assertEqual(jail.read_text() if jail.exists() else None, previous)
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
