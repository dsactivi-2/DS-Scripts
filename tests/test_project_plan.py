import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "plugins/ds-engineering/tools/project_plan.py"
PROFILE = dict(name="Berichte", goal="Team erhält Tagesbericht", kind="Workflow",
               flow="CSV → Tagesbericht", tools="Python", server="Laptop",
               acceptance="Zehn Beispielzeilen erscheinen vollständig", reason="Mehrere Übergaben")


class Planning(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "bericht"
        self.answers = Path(tmp.name) / "antworten.json"

    def invoke(self, action, data=None, apply=False, stdin=""):
        args = [sys.executable, TOOL, action, self.root]
        if data is not None:
            self.answers.write_text(json.dumps(data))
            args += ["--answers", self.answers]
        if apply:
            args.append("--apply")
        return subprocess.run(args, input=stdin, capture_output=True, text=True)

    def test_versions_and_manual_notes(self):
        self.assertEqual(self.invoke("init", PROFILE).returncode, 0)
        self.assertFalse(self.root.exists())
        run = self.invoke("init", PROFILE, True)
        self.assertEqual(run.returncode, 0, run.stderr)
        tracker = self.root / "ISSUES.md"
        tracker.write_text(tracker.read_text() + "- [x] Team informiert\n")
        plan = self.root / "planung"
        first = plan / "v0001"
        adr = first / "ADR.md"
        adr.write_text(adr.read_text() + "Eigene Notiz\n")
        self.assertTrue((first / "uebergaben.md").is_file())
        self.assertNotEqual(self.invoke("init", PROFILE, True).returncode, 0)
        patch = {"server": "Testserver", "kind": "Dienst"}
        self.assertEqual(self.invoke("update", patch).returncode, 0)
        self.assertFalse((plan / "v0002").exists())
        result = self.invoke("update", patch, True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Laptop → Testserver", (plan / "v0002/ADR.md").read_text())
        self.assertTrue((plan / "v0002/betrieb.md").is_file())
        self.assertIn("Eigene Notiz", adr.read_text())
        self.assertIn("[x] Team informiert", tracker.read_text())
        self.assertEqual(self.invoke("update", {}, True).returncode, 0)
        self.assertFalse((plan / "v0003").exists())
        self.assertNotEqual(self.invoke("update", {"unknown": "Wert"}, True).returncode, 0)

    def test_pointer_failure_allows_retry(self):
        import runpy
        from unittest.mock import patch

        module = runpy.run_path(str(TOOL))
        self.assertEqual(self.invoke("init", PROFILE, True).returncode, 0)
        with patch.object(Path, "replace", side_effect=OSError("Testfehler")):
            with self.assertRaises(OSError):
                module["write_version"](self.root, PROFILE, dict(PROFILE, server="Köln"), 2)
        self.assertFalse((self.root / "planung/v0002").exists())
        self.assertEqual(self.invoke("update", {"server": "Köln"}, True).returncode, 0)

    def test_interview_choice_and_confirmation(self):
        answers = list(PROFILE.values())
        answers[2] = "2"
        for confirm in ("n", "j"):
            result = self.invoke("init", stdin="\n".join([*answers, confirm, ""]))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.root.exists(), confirm == "j")

    def test_menu_numbers_in_json(self):
        run = self.invoke("init", dict(PROFILE, kind=2), True)
        self.assertEqual(run.returncode, 0, run.stderr)
        plan = self.root / "planung"
        self.assertEqual(json.loads((plan / "v0001/profil.json").read_text())["kind"], "Workflow")
        run = self.invoke("update", {"kind": "3"}, True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads((plan / "v0002/profil.json").read_text())["kind"], "Dienst")
        self.assertNotEqual(self.invoke("update", {"kind": "9"}, True).returncode, 0)

    def test_unicode_spaces_survive_init_update_and_interview(self):
        goal = "Kunden\u00a0Portal für 10\u202f000\u2009Kontakte"
        run = self.invoke("init", dict(PROFILE, goal=goal), apply=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        plan = self.root / "planung"
        self.assertEqual(json.loads((plan / "v0001/profil.json").read_text(encoding="utf-8"))["goal"], goal)
        self.assertIn(goal, (plan / "v0001/README.md").read_text(encoding="utf-8"))
        new_goal = "Service\u2007Team für Köln"
        run = self.invoke("update", stdin="\n".join(["", new_goal, "", "", "", "", "", "", "j", ""]))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(new_goal, (plan / "v0002/README.md").read_text(encoding="utf-8"))

    def test_rejects_line_breaks_and_control_characters(self):
        for char in ("\r", "\n", "\x85", "\u2028", "\u2029", "\t", "\x00", "\x1b", "\x7f", "\u200b", "\u202e"):
            with self.subTest(char=repr(char)):
                run = self.invoke("init", dict(PROFILE, goal="Ein" + char + "Ziel"), apply=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("goal: Bitte einen einzeiligen Text", run.stderr)
                self.assertFalse(self.root.exists())
        run = self.invoke("init", dict(PROFILE, kind="Dienst\n"), apply=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(self.root.exists())
