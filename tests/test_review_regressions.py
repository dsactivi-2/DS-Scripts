import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "plugins/ds-agent-builder/tools"
PACKAGE = ROOT / "scripts/package_voice_builder.py"


def load_file(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReviewRegressions(unittest.TestCase):
    def test_knowledge_methods_can_follow_links_and_need_both_sources(self):
        knowledge = load_file(TOOLS / "wissenstest.py")
        docs, cases = knowledge.pilot("A")
        case = next(c for c in cases if c["gruppe"] == "beziehung")
        for method in ("dateisuche", "wort-und-zeichen", "graph"):
            with self.subTest(method=method):
                value, evidence = knowledge.retrieve(case, list(reversed(docs)), method)
                self.assertEqual((value, evidence), (case["antwort"], case["belege"]))
                missing = [d for d in docs if d["id"] != case["belege"][0]]
                self.assertEqual(knowledge.retrieve(case, missing, method), (None, []))
                # A different tenant's second hop is never a valid substitute.
                foreign = [dict(d, mandant="Fremder Mandant") if d["id"] == case["belege"][1] else d for d in docs]
                self.assertEqual(knowledge.retrieve(case, foreign, method), (None, []))

    def test_missing_release_is_distinct_from_wrong_existing_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = [sys.executable, "-B", PACKAGE, "--output-dir", tmp, "--check"]
            missing = subprocess.run(args, text=True, capture_output=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("ohne --check", missing.stderr)
            self.assertNotIn("neue Version", missing.stderr)
            self.assertFalse(list(Path(tmp).iterdir()))
            archive = Path(subprocess.check_output(args[:-1], text=True).strip())
            archive.write_bytes(b"anderer Stand")
            mismatch = subprocess.run(args, text=True, capture_output=True)
            self.assertNotEqual(mismatch.returncode, 0)
            self.assertIn("neue Version", mismatch.stderr)
            self.assertEqual(archive.read_bytes(), b"anderer Stand")

    def test_generated_inventories_are_all_stripped_or_rejected(self):
        packager = load_file(PACKAGE)
        begin, end = packager.START, packager.END
        content = f"vor\n{begin}\neins\n{end}\nmitte\n{begin}\nzwei\n{end}\nnach\n"
        self.assertEqual(packager.strip_inventory(content, Path("AGENTS.md")).split(), ["vor", "mitte", "nach"])
        for broken in (end, begin, begin + begin + end + end):
            with self.subTest(broken=broken), self.assertRaisesRegex(ValueError, "Inventar"):
                packager.strip_inventory(broken, Path("AGENTS.md"))

    def test_connector_copy_preserves_utf8_under_ascii_locale(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", PYTHONIOENCODING="utf-8")
            command = [sys.executable, "-B", TOOLS / "builder.py", "build", "--out", tmp, "--role", "support",
                       "--name", "Test", "--goal", "Test", "--connector", "grafana"]
            result = subprocess.run(command, env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((Path(result.stdout.strip()) / "connectors.py").read_bytes(), (TOOLS / "connectors.py").read_bytes())

    def test_setup_does_not_install_into_foreign_virtualenv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            venv = root / "existing"
            subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True)
            built = subprocess.check_output([sys.executable, "-B", TOOLS / "builder.py", "build", "--out", root / "prof",
                                            "--role", "support", "--name", "Probe", "--goal", "Probe", "--connector", "livekit"],
                                           text=True).strip()
            result = subprocess.run([sys.executable, "-B", TOOLS / "builder.py", "setup", built, "--venv", venv],
                                    env=dict(os.environ, PIP_NO_INDEX="1"), text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("neuen Ordner", result.stderr)
            self.assertNotIn("No module named pip", result.stderr)
            python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            site = Path(subprocess.check_output([python, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
                                                text=True).strip())
            requirement = (Path(built) / "requirements-connectors.txt").read_text().strip()
            name, version = requirement.split("==")
            info = site / f"{name.replace('-', '_')}-{version}.dist-info"
            info.mkdir()
            (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n", encoding="utf-8")
            reuse = subprocess.run([sys.executable, "-B", TOOLS / "builder.py", "setup", built, "--venv", venv],
                                   env={"PIP_NO_INDEX": "1"}, text=True, capture_output=True)
            self.assertIn(f"Connector-Laufzeit: {python}", reuse.stdout)
            self.assertIn("LIVEKIT_URL", reuse.stdout)
            self.assertFalse((venv / ".ds-connector-venv").exists())
