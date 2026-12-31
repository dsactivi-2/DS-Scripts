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
            catalog_js = (profile / "oberflaeche/katalog.js").read_text()
            content = json.loads(catalog_js.removeprefix("window.voiceBuilderCatalog = ").rstrip().removesuffix(";"))
            self.assertEqual(set(content["pruefwerkzeuge"]), {"modul-regression", "mcp-pruefung", "sprachkosten"})
            skills = {f.parent.name for f in profile.glob(".agents/skills/*/SKILL.md")}
            self.assertEqual(skills, {"agent-builder", "dinko-umbau", "gespraechslage", "gespraechstraining",
                                      "voice-architektur", "werkzeugvertrag", "modul-regression", "mcp-pruefung", "sprachkosten"})
            for required in ("CLAUDE.md", "ISSUES.md", "decisions/ADR-0003-ecc-builder-skills.md", "knowledge/ecc-vergleich.json",
                             "docs/modulpruefung.md", "docs/mcp-pruefung.md", "docs/sprachkosten.md"):
                self.assertTrue((profile / required).is_file(), required)
            manifests = [json.loads((profile / f".{host}-plugin/plugin.json").read_text()) for host in ("codex", "claude")]
            self.assertTrue(all(meta["skills"] == "./.agents/skills/" for meta in manifests))
            self.assertEqual(manifests[0]["version"], manifests[1]["version"])
            self.assertIn("modul-regression", plan["skills"])
            self.assertNotIn("sprachkosten", plan["skills"])
            self.assertNotIn("mcp-pruefung", plan["skills"])
            plain = json.loads(run("plan", "--role", "support", "--channel", "browser").stdout)
            self.assertEqual(plain["pruefwerkzeuge"], [])
            docs = json.loads(run("plan", "--role", "support", "--channel", "browser", "--integration", "livekit-docs",
                                  "--mcp-pruefung", "--kostenvergleich").stdout)
            self.assertEqual([item["skill"] for item in docs["pruefwerkzeuge"]], ["mcp-pruefung", "sprachkosten"])
            modules = json.loads(run("plan", "--role", "support", "--channel", "browser", "--modulaenderung").stdout)
            self.assertEqual([item["skill"] for item in modules["pruefwerkzeuge"]], ["modul-regression"])
            self.assertEqual(run("mcp-pruefung", str(profile / "fixtures/mcp-pruefung/beispiel.json")).returncode, 1)
            self.assertEqual(run("mcp-pruefung", str(profile / "fehlt.json")).returncode, 2)
            self.assertEqual(run("sprachkosten", str(profile / "fixtures/sprachkosten/vergleich.json")).returncode, 0)
            self.assertEqual(run("modulpruefung", "voice_runtime/lookup.py").returncode, 0)
            self.assertNotEqual(run("modulpruefung", "gibt-es-nicht.py").returncode, 0)
            self.assertFalse((profile / "hooks").exists() or (profile / ".mcp.json").exists())
            self.assertFalse(list((profile / "automation").rglob("SKILL.md")))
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
