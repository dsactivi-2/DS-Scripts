import base64
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("compare_ecc_plugin", ROOT / "scripts/compare_ecc_plugin.py")
comparison = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comparison)


class ComparisonTest(unittest.TestCase):
    def test_pinned_tree_and_release_have_separate_catalogs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "ecc"
            repo.mkdir()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

            git("init", "-q")
            manifest = json.dumps({"version": "2.2.3"}).encode()
            old = {".codex-plugin/plugin.json": manifest, ".codex-plugin/README.md": b"release",
                   "skills/gemeinsam/SKILL.md": b"gleich", "skills/anders/SKILL.md": b"alt",
                   "skills/nur-alt/SKILL.md": b"alt"}
            new = dict(old)
            del new["skills/nur-alt/SKILL.md"]
            new.update({".codex-plugin/README.md": b"main", "skills/nur-neu/SKILL.md": b"neu",
                        "skills/anders/SKILL.md": b"geaendert"})
            for name, content in new.items():
                target = repo / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@localhost", "commit", "-qm", "test")
            commit = git("rev-parse", "HEAD")
            (repo / ".codex-plugin/plugin.json").write_bytes(b"nur im Arbeitsbaum")
            archive = base / "release.tgz"
            with tarfile.open(archive, "w:gz") as tar:
                for name, content in old.items():
                    member = tarfile.TarInfo("package/" + name)
                    member.size = len(content)
                    tar.addfile(member, io.BytesIO(content))
            pin = base / "pin.json"
            integrity = "sha512-" + base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode()
            pin.write_text(json.dumps({"version": "2.2.3", "tarball": "test", "integrity": integrity}))
            with patch.object(comparison, "PIN", pin):
                result = comparison.compare(repo, archive, commit, details=True)
                self.assertEqual(result["katalog"], {"release": 3, "main": 3, "nur_main": 1,
                                                     "nur_release": 1, "geaendert": 1, "identisch": 1})
                self.assertEqual(result["skillnamen"]["geaendert"], ["anders"])
                self.assertEqual(result["oberflaechen"][".codex-plugin/plugin.json"], "identisch")
                self.assertEqual(result["oberflaechen"][".codex-plugin/README.md"], "geaendert")
                archive.write_bytes(archive.read_bytes() + b"anderer Stand")
                with self.assertRaisesRegex(ValueError, "Integritätswert"):
                    comparison.compare(repo, archive, commit)
                with self.assertRaisesRegex(ValueError, "vollständige Commit-ID"):
                    comparison.compare(repo, archive, "HEAD")
