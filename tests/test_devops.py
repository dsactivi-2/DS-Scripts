import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/ds-devops"


class Devops(unittest.TestCase):
    def shell(self, name, *args, env=None):
        return subprocess.run(["bash", PLUGIN / "shell" / name, *args],
                              capture_output=True, text=True, env=env)

    def test_plans(self):
        for engine in ("kubeadm", "k3s"):
            for role in ("first", "control", "worker"):
                self.assertEqual(self.shell("cluster.sh", engine, role, "/test.yaml").returncode, 0)
        self.assertNotEqual(self.shell("cluster.sh", "k3s", "other", "/test").returncode, 0)
        self.assertEqual(self.shell("snapshot.sh", "k3s").returncode, 0)
        self.assertEqual(self.shell("schedule.sh", "plan").returncode, 0)

    def test_firewall_validation(self):
        cmd = [sys.executable, PLUGIN / "tools/host.py", "--admin-net"]
        self.assertEqual(subprocess.run(cmd + ["192.0.2.0/24", "--fail2ban"], capture_output=True).returncode, 0)
        for args in [["0.0.0.0/0"], ["192.0.2.1", "--allow", "192.0.2.0/24,90000,tcp"]]:
            self.assertNotEqual(subprocess.run(cmd + args, capture_output=True).returncode, 0)

    def test_consistent_sqlite_export_and_missing_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "agent.db"
            with sqlite3.connect(db) as c:
                c.execute("create table memory (note text)")
                c.execute("insert into memory values ('Termin')")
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
                       BACKUP_SQLITE=str(db), RESULT=str(result))
            run = self.shell("backup.sh", env=env)
            self.assertEqual(run.returncode, 0, run.stderr)
            with sqlite3.connect(result) as c:
                self.assertEqual(c.execute("select note from memory").fetchone(), ("Termin",))
            paths.write_text(str(root / "missing") + "\n")
            self.assertNotEqual(self.shell("backup.sh", env=env).returncode, 0)
