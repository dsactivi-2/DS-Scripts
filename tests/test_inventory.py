import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SYNC = Path(__file__).resolve().parents[1] / "scripts/sync_repo.py"


class PluginInventory(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plugin = self.root / "plugins/probe"
        self.manifest = self.plugin / ".codex-plugin/plugin.json"
        self.manifest.parent.mkdir(parents=True)
        self.meta = {"name": "probe", "description": "Prüfplugin", "version": "1.0.0"}
        self.manifest.write_text(json.dumps(self.meta, ensure_ascii=False), encoding="utf-8")
        skill = self.plugin / "skills/probe/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("Übung\n", encoding="utf-8")
        self.readme = self.root / "README.md"
        self.readme.write_text("Projektübersicht\n", encoding="utf-8")
        self.catalogs = {}
        for directory, source in (
            (".agents/plugins", {"source": "url", "url": "https://example.invalid/probe.git"}),
            (".claude-plugin", {"source": "github", "repo": "example/probe"}),
        ):
            catalog = self.root / directory / "marketplace.json"
            catalog.parent.mkdir(parents=True)
            catalog.with_name("inventory.enabled").touch()
            data = {"plugins": [{"name": "probe", "source": source, "description": "Prüfquelle"}]}
            catalog.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.catalogs[catalog] = data
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)

    def sync(self, *args):
        env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        return subprocess.run([sys.executable, SYNC, *args], cwd=self.root, capture_output=True, text=True, env=env)

    def enable_plugin(self):
        flag = self.manifest.with_name("inventory.enabled")
        flag.touch()
        subprocess.run(["git", "add", flag], cwd=self.root, check=True)

    def test_preserve_disabled_remote_entries_once(self):
        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        for catalog, data in self.catalogs.items():
            self.assertEqual(json.loads(catalog.read_text(encoding="utf-8")), data)
        self.assertEqual(self.sync("--check").returncode, 0)
        self.enable_plugin()
        result = self.sync()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Namenskonflikt", result.stderr)

    def test_utf8_mirror_and_catalogs_in_ascii_locale(self):
        self.enable_plugin()
        for catalog, data in self.catalogs.items():
            data["plugins"][0]["name"] = "extern"
            catalog.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        mirror = self.plugin / ".claude-plugin/plugin.json"
        mirror.parent.mkdir()
        mirror.write_text('{"author": "Jürgen"}', encoding="utf-8")
        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(mirror.read_text(encoding="utf-8")), dict(self.meta, author="Jürgen"))
        self.assertTrue(self.readme.read_text(encoding="utf-8").startswith("Projektübersicht\n"))
        for catalog, data in self.catalogs.items():
            self.assertIn(data["plugins"][0], json.loads(catalog.read_text(encoding="utf-8"))["plugins"])
        self.assertEqual(self.sync("--check").returncode, 0)

    def test_incomplete_manifest_reports_field_before_writing(self):
        self.enable_plugin()
        for field in self.meta:
            with self.subTest(field=field):
                meta = self.meta.copy()
                del meta[field]
                self.manifest.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
                result = self.sync()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(str(self.manifest.relative_to(self.root)), result.stderr)
                self.assertIn(field, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(self.readme.read_text(encoding="utf-8"), "Projektübersicht\n")
                self.assertFalse((self.plugin / ".claude-plugin/plugin.json").exists())
                for catalog, data in self.catalogs.items():
                    self.assertEqual(catalog.read_text(encoding="utf-8"), json.dumps(data, ensure_ascii=False))


class Inventory(unittest.TestCase):
    def test_add_remove_and_preserve_instructions(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("plugins", ".agents", ".claude-plugin"):
                shutil.copytree(source / name, root / name, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            for name in ("AGENTS.md", "CLAUDE.md"):
                (root / name).write_text("Eigene Anweisung\n")
            live = root / "voice/agents/CLAUDE.md"
            live.parent.mkdir(parents=True)
            live.write_text("Produktionsanweisung")
            (root / "README.md").write_text("Eigene Übersicht")
            (root / "policies").mkdir()
            policy = root / "policies/betrieb.md"
            policy.write_text("Fachliche Regel")
            plugin_policy = next((root / "plugins").iterdir()) / "knowledge/security.md"
            plugin_policy.parent.mkdir(exist_ok=True)
            plugin_policy.write_text("Plugin-Regel")
            # A copied plugin may reuse a real plugin name and manifest layout.
            copied = root / "examples/plugins"
            shutil.copytree(root / "plugins", copied)
            git = ["git", "-C", temp]
            subprocess.run([*git, "init", "-q"], check=True)
            tool = root / "neu.sh"
            tool.write_text("echo fertig\n")
            subprocess.run([*git, "add", "."], check=True)
            cmd = [sys.executable, source / "scripts/sync_repo.py"]
            def run(*args):
                return subprocess.run([*cmd, *args], cwd=root, capture_output=True, text=True)
            self.assertEqual(run("--check").returncode, 1)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            docs = [root / "AGENTS.md", root / "CLAUDE.md", *root.glob("plugins/*/skills/*/SKILL.md")]
            for page in docs:
                if page.is_relative_to(root / "plugins/ds-agent-builder/skills"):
                    self.assertIn("- `werkzeugvertrag`", page.read_text())
                    self.assertNotIn("neu.sh", page.read_text())
                    continue
                self.assertIn("neu.sh", page.read_text())
                self.assertEqual(page.read_text().count(f"- `{plugin_policy.relative_to(root)}`"), 1)
            for page in [root / "README.md", policy, *root.glob("plugins/*/agents/*.md")]:
                self.assertIn("neu.sh", page.read_text())
            for nested_skill in copied.glob("*/skills/*/SKILL.md"):
                self.assertNotIn("neu.sh", nested_skill.read_text())
            self.assertNotIn("./examples/plugins", (root / ".agents/plugins/marketplace.json").read_text())
            self.assertEqual(live.read_text(), "Produktionsanweisung")
            self.assertTrue(docs[0].read_text().startswith("Eigene Anweisung\n"))
            tool.unlink()
            self.assertEqual(run().returncode, 0)
            self.assertNotIn("neu.sh", docs[0].read_text())
            docs[0].write_text("<!-- repo-inventar:start -->")
            self.assertNotEqual(run().returncode, 0)
