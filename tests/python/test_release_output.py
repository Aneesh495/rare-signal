"""Exercise release assembly through its CLI command with a detached evidence fixture."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from rare_signal import cli
from rare_signal.config import EngineConfig


class ReleaseOutputTest(unittest.TestCase):
    def test_missing_acceptance_index_does_not_replace_previous_release_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = EngineConfig(repo_root=root)
            acceptance = config.artifacts_dir / "acceptance"
            verify = config.artifacts_dir / "verify"
            acceptance.mkdir(parents=True)
            verify.mkdir()
            (acceptance / "manifest.json").write_text('{"generation": 2}', encoding="utf-8")
            for name in ("verify_report.json", "negative_controls.json"):
                (verify / name).write_text("{}", encoding="utf-8")
            output = root / "release"
            output.mkdir()
            previous = output / "acceptance_manifest.json"
            previous.write_text('{"generation": 1}', encoding="utf-8")
            diagnostic = StringIO()
            with patch.object(cli.EngineConfig, "from_repo", return_value=config):
                # Capture both return-code and preservation guarantees on the failure path.
                with redirect_stderr(diagnostic):
                    try:
                        result = cli.main(["release", "--out", str(output)])
                    except FileNotFoundError:
                        result = None
                self.assertEqual(previous.read_text(encoding="utf-8"), '{"generation": 1}')
                self.assertEqual(result, 1)
                self.assertIn("evidence_index.json", diagnostic.getvalue())
                self.assertEqual(list(output.iterdir()), [previous])
                (acceptance / "evidence_index.json").write_text("{}", encoding="utf-8")
                self.assertEqual(cli.main(["release", "--out", str(output)]), 0)
                self.assertEqual(previous.read_text(encoding="utf-8"), '{"generation": 2}')
                self.assertEqual(len(list(output.iterdir())), 4)
