import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/ds-engineering"
TOOL = PLUGIN / "tools/engineering.py"


class EngineeringTools(unittest.TestCase):
    def cli(self, *args, cwd=None, env=None):
        return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                              capture_output=True, text=True, cwd=cwd, env=env)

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
        env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        result = self.cli("plugin", PLUGIN, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["skills"], 5)

    def test_plugin_validates_each_manifest_before_comparing_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [root / folder / "plugin.json" for folder in (".codex-plugin", ".claude-plugin")]
            valid = {"name": "test-plugin", "description": "Prüfung", "version": "1.0.0"}
            for path in paths:
                path.parent.mkdir()
                path.write_text(json.dumps(valid), encoding="utf-8")
            skill = root / "skills/probe/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: probe\ndescription: Test\n---\nAnleitung\n", encoding="utf-8")
            for path in paths:
                for value, message in [
                    ([], "JSON-Objekt"), ("test-plugin", "JSON-Objekt"), (None, "JSON-Objekt"),
                    ({}, "name"), (dict(valid, name=2), "name"), (dict(valid, name="Kein Plugin"), "name"),
                    (dict(valid, description=["Text"]), "description"), (dict(valid, description="  "), "description"),
                    (dict(valid, version=True), "version"),
                ]:
                    with self.subTest(file=path, value=value):
                        path.write_text(json.dumps(value), encoding="utf-8")
                        result = self.cli("plugin", root)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertEqual(result.stdout, "")
                        self.assertTrue(result.stderr.startswith("Abbruch:"), result.stderr)
                        self.assertIn(str(path), result.stderr)
                        self.assertIn(message, result.stderr)
                        self.assertNotIn("Traceback", result.stderr)
                path.write_text(json.dumps(valid), encoding="utf-8")
            paths[1].write_text(json.dumps(dict(valid, version="2.0.0")), encoding="utf-8")
            self.assertIn("widersprechen sich bei version", self.cli("plugin", root).stderr)
            for path in paths:
                path.write_text(json.dumps(dict(valid, name=2)), encoding="utf-8")
            result = self.cli("plugin", root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(paths[0]), result.stderr)
            self.assertIn("'name'", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            paths[0].write_text(json.dumps(valid), encoding="utf-8")
            paths[1].write_text(json.dumps(valid), encoding="utf-8")
            result = self.cli("plugin", root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {"name": "test-plugin", "version": "1.0.0", "skills": 1})

    def test_plugin_validates_multiline_skill_descriptions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in (".codex-plugin", ".claude-plugin"):
                path = root / directory / "plugin.json"
                path.parent.mkdir()
                path.write_text('{"name":"probe","description":"Prüfung","version":"1"}', encoding="utf-8")
            skill = root / "skills/probe/SKILL.md"
            skill.parent.mkdir(parents=True)
            env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
            for name, value, valid in [
                ("probe", " |\n  Zwei Zeilen\n\n  mit Beispiel: Wert", True),
                ('"probe" # Kommentar', " >- # gefaltet\n  Ansatz und\n  Beispiel", True),
                ("'probe'", " Erste Zeile\n  zweite Zeile", True),
                ("probe", "\n  Eine eingerückte Zeile", True),
                ("probe", " |+", False),
                ("probe\nname: probe", " Text", False),
                ('"abweichend"', " Text", False),
                ("probe", " # nur ein Kommentar", False),
            ]:
                for encoding in ("utf-8", "utf-8-sig"):
                    with self.subTest(description=value, encoding=encoding):
                        skill.write_text("---\nname: " + name + "\ndescription:" + value
                                         + "\nmetadata:\n  owner: team\n---\nAnleitung\n", encoding=encoding)
                        result = self.cli("plugin", root, env=env)
                        self.assertEqual(result.returncode == 0, valid, result.stderr)
            skill.write_text("---\nname: probe\ndescription: Prüfung\n---\nAnleitung\n", encoding="utf-8")
            for path in root.glob(".*-plugin/plugin.json"):
                path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8-sig")
            result = self.cli("plugin", root, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)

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
