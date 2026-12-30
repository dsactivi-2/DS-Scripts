import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/ds-engineering"
TOOL = PLUGIN / "tools/engineering.py"


class EngineeringTools(unittest.TestCase):
    def cli(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                              capture_output=True, text=True, cwd=cwd)

    def test_audit_checks_files_without_executing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", tmp], check=True)
            (repo / "job.py").write_text("raise RuntimeError('must not execute')\n")
            subprocess.run(["git", "add", "job.py"], cwd=repo, check=True)
            self.assertEqual(self.cli("verify", repo).returncode, 0)
            (repo / "job.py").write_text("if True\n")
            result = self.cli("verify", repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("job.py", result.stderr)

    def test_plugin_layout(self):
        result = self.cli("plugin", PLUGIN)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["skills"], 5)

    def test_preview_and_invalid_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.cli("unit", "--directory", tmp, "--", sys.executable, "-V")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("NoNewPrivileges=yes", result.stdout)
            self.assertIn("ExecStart=", result.stdout)
            bad = self.cli("unit", "--directory", tmp, "--", "/missing/binary")
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual(bad.stdout, "")

    def test_preflight(self):
        result = self.cli("preflight")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("disk_free_bytes", json.loads(result.stdout))
