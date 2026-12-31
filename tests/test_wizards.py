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
import agent_wizard
import repo_wizard
from agent_wizard import TEMPLATE, build, main, validate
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

    def test_custom_profile_is_validated_and_changes_build(self):
        from importlib.resources import files

        raw = files("voice_hormones.profiles").joinpath("support_de.toml").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            data = dict(self.p, gespraechsrolle="individuell", hormonprofil_toml=raw)
            target = build(Path(tmp), data)
            self.assertEqual(json.loads((target / "profile.json").read_text())["hormonprofil_toml"], raw)
            self.assertNotEqual(target, build(Path(tmp), dict(data, hormonprofil_toml=raw + "\n")))
            with self.assertRaises(ValueError):
                build(Path(tmp), dict(data, hormonprofil_toml="[meta]"))

    def test_bad_module_fails(self):
        for key, value in [
            ("knowledge", ""),
            ("address", "egal"),
            ("tts", "provider/model"),
            ("id", "../other"),
            ("tools_requested", ["kalender-schreiben"]),
            ("voice_profile_version", 99),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(self.p, **{key: value}))
        for changes in ({"role": "hotel"}, {"language": "en"}, {"stt": "anbieter/modell:en", "language": "de"},
                        {"address": "you", "language": "en", "gespraechsrolle": "verkauf"},
                        {"tools_requested": ["n8n-callback"]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate(dict(self.p, **changes))

    def test_nested_modules_are_versioned_verified_and_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "template"
            shutil.copytree(TEMPLATE, base)
            profile = dict(self.p, tools_requested=["n8n-callback"], tenant_id="test")
            with patch("agent_wizard.TEMPLATE", base):
                first = build(root, profile)
                filename = "voice_runtime/factory.py"
                original = (first / filename).read_bytes()
                (base / filename).write_bytes(original + b"\n")
                second = build(root, profile)
                self.assertNotEqual(second, first)
                self.assertEqual((first / filename).read_bytes(), original)
                self.assertIn("COPY --chown=worker:worker voice_runtime/", (second / "Dockerfile").read_text())
                local_path = root / "profiles" / "beratung.json"
                local_path.parent.mkdir()
                local_path.write_text(json.dumps(profile))

                def fake_lk(command, *, cwd):
                    self.assertEqual(command[:4], ["lk", "--project", "offline", "agent"])
                    self.assertEqual((cwd / filename).read_bytes(), (second / filename).read_bytes())
                    self.assertEqual((cwd / "voice_runtime/callback.py").read_bytes(),
                                     (second / "voice_runtime/callback.py").read_bytes())
                    if command[-1] == "create":
                        (cwd / "livekit.toml").write_text("[agent]\nid='offline'\n")
                    else:
                        self.assertTrue((cwd / "livekit.toml").is_file())

                argv = ["agent_wizard.py", "deploy", "--id", "beratung", "--project", "offline", "--root", str(root)]
                with patch("agent_wizard.run", side_effect=fake_lk) as cli, patch("agent_wizard.event"), \
                     patch.object(sys, "argv", argv):
                    main()
                    cli.assert_not_called()
                    argv.append("--apply")
                    main()
                    main()
                self.assertEqual([c.args[0][-1] for c in cli.call_args_list], ["create", "status", "deploy", "status"])
                self.assertFalse((second / "livekit.toml").exists())
                (second / filename).write_text("abweichend")
                with self.assertRaisesRegex(ValueError, "weicht"):
                    build(root, profile)

    def test_old_builder_profile_and_rejected_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "fachprofil"
            (source / "wissen").mkdir(parents=True)
            (source / "wissen/regel.md").write_text("Fiktive Regel.")
            path = source / "profile.json"
            old = dict(name="Altprofil", goal="Hotelanfragen", role="hotel", method="Prüfe die alte Regel.",
                       sources=["regel.md"], tools_requested=[])

            def create(template, *options):
                return subprocess.run([sys.executable, TEMPLATE.parent / "agent_wizard.py", "new",
                                       "--root", root / "voice", "--id", "probe", "--from-profile", template,
                                       "--style", "klar", "--address", "Sie", "--product", "Hotel",
                                       "--llm", self.p["llm"], "--stt", self.p["stt"], "--tts", self.p["tts"],
                                       *options], text=True, capture_output=True,
                                      env={**os.environ, "DS_WIZARD_LOG_DIR": str(root / "log")})

            for changes, error in [({"connectors": ["grafana"]}, "Codex-Leseadapter"),
                                   ({"tools_requested": ["kalender-schreiben"]}, "kalender-schreiben"),
                                   ({"tools_requested": ["n8n-callback"]}, "--tenant-id"),
                                   ({"sources": ["../regel.md"]}, "Dateiname"),
                                   ({"sources": ["fehlt.txt"]}, "Wissensquelle")]:
                path.write_text(json.dumps(dict(old, **changes)))
                with self.subTest(changes=changes):
                    result = create(source)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                    self.assertFalse((root / "voice/profiles/probe.json").exists())
            path.write_text(json.dumps(old))
            result = create(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            saved = json.loads((root / "voice/profiles/probe.json").read_text())
            self.assertEqual(saved["knowledge_sources"], {"regel.md": "Fiktive Regel."})
            self.assertEqual((saved["method"], saved["role"], saved["persona"], saved["voice_profile_version"]),
                             (old["method"], "hotel", "hotel", 2))

    def test_edit_can_retire_unimplemented_requests_in_an_old_voice_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "profiles/beratung.json"
            path.parent.mkdir()
            old = dict(self.p, tools_requested=["fremddienst"], connectors=["grafana"])
            previous = json.dumps(old, indent=2).encode()
            path.write_bytes(previous)
            with patch("agent_wizard.event"), patch.object(sys, "argv", [
                    "agent_wizard.py", "edit", "--root", tmp, "--id", "beratung", "--no-tools"]):
                main()
            snapshot, = (root / "profiles/history/beratung").iterdir()
            self.assertEqual(snapshot.read_bytes(), previous)
            saved = json.loads(path.read_text())
            self.assertEqual(saved["tools_requested"], [])
            self.assertNotIn("connectors", saved)
            self.assertEqual(saved["knowledge"], self.p["knowledge"])
            self.assertTrue(build(root, saved).is_dir())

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
                    "--gespraechsrolle", "individuell", "--language", "de", "--no-tools"]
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
