import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


REPO = Path(__file__).resolve().parents[1]
PACKAGE = REPO / "scripts/package_voice_builder.py"


class PortableVoiceBuilder(unittest.TestCase):
    def test_shared_lookup_in_generated_text_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            policy = root / "hotel.md"
            policy.write_text("Frühstück beginnt um sieben.\n\nDie Rezeption ist durchgehend erreichbar.")
            command = [sys.executable, "-B", REPO / "plugins/ds-agent-builder/tools/builder.py", "build",
                       "--name", "Test", "--goal", "Hotelregeln nachschlagen", "--role", "hotel",
                       "--tool", "wissen-nachschlagen", "--source", policy, "--out", root / "profile"]
            profile = Path(subprocess.check_output(command, text=True).strip())
            lookup = [sys.executable, "-B", profile / "lookup_knowledge.py"]
            result = json.loads(subprocess.check_output([*lookup, "Frühstück"], text=True))
            self.assertEqual(result["treffer"], [{"quelle": "hotel.md", "text": "Frühstück beginnt um sieben."}])
            self.assertEqual(json.loads(subprocess.check_output([*lookup, "Sauna"], text=True))["status"], "ohne_treffer")

    def test_independent_profile_and_reproducible_archive(self):
        with tempfile.TemporaryDirectory(prefix="voice builder ") as tmp:
            base = Path(tmp)
            cmd = [sys.executable, "-B", str(PACKAGE), "--output-dir", tmp]
            path = Path(subprocess.check_output(cmd, cwd=tmp, text=True).strip())
            subprocess.run([*cmd, "--check"], cwd=tmp, check=True, capture_output=True)
            with ZipFile(path) as archive:
                archive.extractall(base)
            profile = base / path.stem
            shell = ["bash", str(profile / "shell/voice-builder.sh")]
            env = dict(os.environ, VOICE_BUILDER_PYTHON=sys.executable)
            def run(*args):
                return subprocess.run([*shell, *args], cwd=base, env=env, capture_output=True, text=True)
            probe = run("selftest")
            self.assertEqual(probe.returncode, 0, probe.stderr)
            self.assertIn("Selbsttest bestanden", probe.stdout)
            self.assertEqual(run("module").returncode, 0)
            result = run("plan", "--role", "hotel", "--channel", "telefon", "--integration", "n8n-callback",
                         "--integration", "n8n", "--integration", "airtable", "--training", "--dinko")
            plan = json.loads(result.stdout)
            self.assertEqual([c["stand"] for c in plan["anbindungen"]],
                             ["Optionales Werkzeug der Sprachvorlage", "Planungsoption", "Codex-Leseadapter vorhanden"])
            self.assertIn("gespraechstraining", plan["skills"])
            self.assertNotIn("gespraechslage", plan["skills"])
            catalog = json.loads((profile / ".agents/plugins/marketplace.json").read_text())
            self.assertEqual(catalog["plugins"][0]["source"]["path"], "./")
            self.assertTrue((profile / "automation/profile_import.py").is_file())
            self.assertTrue((profile / "oberflaeche/katalog.js").is_file())
            self.assertEqual(len(list(profile.glob(".agents/skills/*/SKILL.md"))), 6)
            self.assertFalse(list(base.rglob("voice-projects")))
            evidence = profile / ".agents/skills/werkzeugvertrag/references/agent-harness-construction.md"
            evidence.write_text("verändert")
            self.assertNotEqual(run("selftest").returncode, 0)

    def test_pilot_and_external_results(self):
        script = REPO / "plugins/ds-agent-builder/tools/wissenstest.py"
        def run(*args):
            return subprocess.check_output([sys.executable, "-B", script, *args], text=True)
        for satz in ("A", "B"):
            result = json.loads(run("pilot", "--satz", satz))
            self.assertEqual(result["graph"]["gruppen"]["beziehung"]["richtig_mit_beleg"], 20)
            self.assertEqual(result["graph"]["fremde_oder_geloeschte_belege"], 0)
        exported = json.loads(run("fragen"))
        self.assertEqual(len(exported["fragen"]), 60)
        self.assertNotIn("antwort", exported["fragen"][0])
        answers = [{"id": q["id"], "antwort": None, "belege": []} for q in exported["fragen"]]
        foreign = next(d for d in exported["dokumente"] if d["mandant"] != exported["fragen"][0]["mandant"])
        answers[0]["belege"] = [foreign["id"]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "antworten.json"
            path.write_text(json.dumps(answers))
            report = json.loads(run("vergleich", "--antworten", path))
            self.assertEqual(report["fremde_oder_geloeschte_belege"], 1)
            self.assertEqual(report["korrekte_enthaltungen"], 20)
            self.assertIsNone(report["p95_ms"])
            path.write_text(json.dumps(answers + [answers[0]]))
            with self.assertRaises(subprocess.CalledProcessError):
                run("vergleich", "--antworten", path)
