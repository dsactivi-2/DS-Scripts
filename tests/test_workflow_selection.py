import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class WorkflowSelection(unittest.TestCase):
    def test_only_workflows_and_actions_are_checked(self):
        script = Path(__file__).resolve().parents[1] / "scripts/validate_automation.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = ".github/workflows/ci.yml"
            template = "lint.yml"
            action = "examples/action.yml"
            raw_name = b"pruefung-\xff.py"
            paths = [os.fsdecode(raw_name), workflow, template, action, ".pre-commit-config.yaml", "examples/config.yml"]
            for name in paths:
                path = root / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.touch()
            (root / "scripts").mkdir()
            index = root / "scripts/workflow-templates.txt"
            index.write_text("\n  \t\n " + template + "  \n")
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            tools = root / "bin"
            tools.mkdir()
            for name in ("check-jsonschema", "ruff", "zizmor"):
                stub = tools / name
                stub.write_text('#!/bin/sh\nprintf "%s %s\\n" "$PWD" "$*"\n')
                stub.chmod(0o755)
            env = dict(os.environ, PATH=str(tools) + os.pathsep + os.environ["PATH"])
            for cwd in (root, root / "examples"):
                output = subprocess.check_output([sys.executable, script], cwd=cwd, env=env)
                self.assertIn(b"--select E9,F63,F7,F82 -- " + raw_name + b"\n", output)
                output = os.fsdecode(output)
                self.assertIn(f"{root} --builtin-schema vendor.github-workflows {workflow} {template}", output)
                self.assertIn(f"{root} --builtin-schema vendor.github-actions {action}", output)
                self.assertNotIn(".pre-commit", output)
                self.assertNotIn("examples/config.yml", output)
            index.write_text(template + "\nfehlend.yml\n")
            result = subprocess.run([sys.executable, script], cwd=root / "examples", env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("fehlend.yml", result.stderr)
