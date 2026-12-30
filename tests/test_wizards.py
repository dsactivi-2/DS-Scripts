import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
from agent_wizard import build, validate
from repo_wizard import rules


class Wizards(unittest.TestCase):
    def setUp(self):
        self.p = dict(
            id="beratung",
            name="Lina",
            persona="Beraterin",
            address="du",
            style="freundlich",
            product="Kosmetik",
            goal="Beratung",
            knowledge="Produkt A",
            llm="openai/test",
            tts="cartesia/test:stimme",
            stt="deepgram/test",
        )

    def test_build_is_versioned_and_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = build(root, self.p)
            self.assertEqual(first, build(root, self.p))
            second = build(root, dict(self.p, address="Sie"))
            self.assertNotEqual(second, first)
            self.assertEqual(
                json.loads((first / "profile.json").read_text())["address"], "du"
            )
            (first / "agent.py").write_text("changed")
            with self.assertRaisesRegex(ValueError, "weicht"):
                build(root, self.p)

    def test_bad_module_fails(self):
        for key, value in [
            ("knowledge", ""),
            ("address", "egal"),
            ("tts", "provider/model"),
            ("id", "../other"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(self.p, **{key: value}))

    def test_required_check_is_strict(self):
        check = next(
            rule
            for rule in rules()["rules"]
            if rule["type"] == "required_status_checks"
        )
        self.assertTrue(check["parameters"]["strict_required_status_checks_policy"])
        self.assertEqual(
            check["parameters"]["required_status_checks"][0]["context"],
            "Projektprüfung bestanden",
        )


class RulesetReadback(unittest.TestCase):
    def test_github_defaults_do_not_break_resume(self):
        from repo_wizard import contains_rule

        expected = rules()
        actual = rules()
        actual["rules"].reverse()
        actual["id"] = 123
        self.assertTrue(contains_rule(actual, expected))
        actual["bypass_actors"] = [{"actor_id": 42}]
        self.assertFalse(contains_rule(actual, expected))
