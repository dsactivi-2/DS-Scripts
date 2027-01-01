import base64
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
import repo_wizard as wizard


class LabelSync(unittest.TestCase):
    def test_revision_and_apply(self):
        for apply in (False, True):
            with patch.object(wizard, "api", return_value={"content": base64.b64encode(b"test")}) as api, \
                    patch.object(wizard, "run") as run:
                wizard.sync_labels("example/repo", apply)
                self.assertEqual(api.call_count, 2)
                for call in api.call_args_list:
                    self.assertTrue(call.args[0].endswith("?ref=" + wizard.LABEL_KIT))
                self.assertEqual("--apply" in run.call_args.args[0], apply)

    def test_existing_repo_is_preview_by_default(self):
        args = ["wizard", "--labels-only", "--repo", "example/repo"]
        with patch.object(sys, "argv", args), patch.object(wizard, "sync_labels") as sync:
            wizard.main()
            sync.assert_called_once_with("example/repo", False)
