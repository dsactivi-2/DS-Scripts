import base64
import json
import os
import pty
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
from agent_wizard import build, validate
import agent_wizard
import repo_wizard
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

    def test_custom_profile_reaches_worker_and_changes_build(self):
        import runpy
        from importlib.resources import files

        raw = files("voice_hormones.profiles").joinpath("support_de.toml").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            data = dict(self.p, gespraechsrolle="individuell", hormonprofil_toml=raw)
            target = build(Path(tmp), data)
            worker = runpy.run_path(str(target / "agent.py"))
            agent = worker["make_agent"](worker["profile"])
            self.assertEqual(len(agent.tools), 1)
            self.assertIn("problem_klar", agent.instructions)
            self.assertNotEqual(target, build(Path(tmp), dict(data, hormonprofil_toml=raw + "\n")))
            with self.assertRaises(ValueError):
                build(Path(tmp), dict(data, hormonprofil_toml="[meta]"))

    def test_bad_module_fails(self):
        for key, value in [
            ("knowledge", ""),
            ("address", "egal"),
            ("tts", "provider/model"),
            ("id", "../other"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(self.p, **{key: value}))

    def test_missing_wheel_copy_instruction_stops_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template = root / "template"
            shutil.copytree(agent_wizard.TEMPLATE, template)
            dockerfile = template / "Dockerfile"
            dockerfile.write_bytes(dockerfile.read_bytes().replace(b"COPY requirements.txt .", b"# COPY requirements.txt ."))
            with patch.object(agent_wizard, "TEMPLATE", template), self.assertRaisesRegex(ValueError, "COPY"):
                build(root, dict(self.p, gespraechsrolle="support"))
            self.assertFalse((root / "builds").exists())

    def test_empty_interactive_toml_path_and_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = [sys.executable, agent_wizard.__file__, "new", "--id", "probe", "--root", tmp,
                    "--gespraechsrolle", "individuell"]
            env = dict(os.environ, DS_WIZARD_LOG_DIR=tmp)
            master, slave = pty.openpty()
            try:
                os.write(master, b"\n")
                blank = subprocess.run(args, stdin=slave, env=env, capture_output=True, text=True, timeout=10)
            finally:
                os.close(master)
                os.close(slave)
            self.assertNotEqual(blank.returncode, 0)
            self.assertIn("Eingabe fehlt: Pfad", blank.stderr)
            directory = subprocess.run([*args, "--hormonprofil", tmp], env=env, capture_output=True, text=True)
            self.assertNotEqual(directory.returncode, 0)
            self.assertIn("TOML-Datei", directory.stderr)
            self.assertFalse((Path(tmp) / "profiles").exists())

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
    def test_pinned_kit_supplies_all_templates_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp) / "kit"
            target = Path(tmp) / "target"
            subprocess.run(["git", "init", "-q", kit], check=True)
            expected = {}
            for src, dest in repo_wizard.FILES.items():
                path = kit / src
                path.parent.mkdir(parents=True, exist_ok=True)
                expected[dest] = (src + "  \n\n").encode()
                path.write_bytes(expected[dest])
            subprocess.run(["git", "add", "."], cwd=kit, check=True)
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                            "commit", "-qm", "Test-Kit"], cwd=kit, check=True)
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=kit, text=True).strip()
            for src in repo_wizard.FILES:
                (kit / src).write_bytes(b"lokaler Entwurf")
            with patch.object(repo_wizard, "KIT", sha):
                repo_wizard.install_kit(kit, target)
                # --source kann bereits die Inventarprüfung und ihr Skript enthalten.
                script = target / "scripts/sync_repo.py"
                workflow = target / ".github/workflows/inventory.yml"
                inode = workflow.stat().st_ino
                repo_wizard.install_kit(kit, target)
                self.assertEqual(workflow.stat().st_ino, inode)
                script.unlink()
                workflow.write_bytes(b"eigene Aenderungen\n")
                with self.assertRaisesRegex(ValueError, "Vorlagenkonflikt.*inventory.yml"):
                    repo_wizard.install_kit(kit, target)
                self.assertFalse(script.exists())
                self.assertEqual(workflow.read_bytes(), b"eigene Aenderungen\n")
                workflow.unlink()
                workflow.symlink_to(kit / ".github/workflows/inventory.yml")
                with self.assertRaisesRegex(ValueError, "Unsicheres Vorlagenziel"):
                    repo_wizard.install_kit(kit, target)
                workflow.unlink()
                repo_wizard.install_kit(kit, target)
            self.assertIn("scripts/sync_repo.py", expected)
            self.assertIn(".github/workflows/inventory.yml", expected)
            self.assertEqual({dest: (target / dest).read_bytes() for dest in expected}, expected)

    def test_resume_rejects_old_kit_before_changing_remote_settings(self):
        repo = "beispiel/probe"
        marker = json.dumps({"repo": repo, "kit": repo_wizard.PREVIOUS_KIT}).encode()
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(os.environ, DS_WIZARD_STATE_DIR=tmp),
            patch.object(sys, "argv", ["repo_wizard.py", "--resume", "--apply", "--repo", repo]),
            patch.object(repo_wizard, "run") as run,
            patch.object(repo_wizard, "event"),
            patch.object(repo_wizard, "api", return_value={"content": base64.b64encode(marker).decode()}) as api,
        ):
            with self.assertRaisesRegex(ValueError, "Älteres Repo-Kit"):
                repo_wizard.main()
            run.assert_called_once_with(["gh", "auth", "status", "--hostname", "github.com"])
            api.assert_called_once_with(f"repos/{repo}/contents/.github/ds-wizard.json?ref=main")

    def test_github_defaults_do_not_break_resume(self):
        from repo_wizard import contains_rule

        expected = rules()
        actual = rules()
        actual["rules"].reverse()
        actual["id"] = 123
        self.assertTrue(contains_rule(actual, expected))
        actual["bypass_actors"] = [{"actor_id": 42}]
        self.assertFalse(contains_rule(actual, expected))
