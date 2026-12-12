"""Verify benchmark CLI destinations with reproducible lightweight reports."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Namespace
from unittest.mock import patch

from rare_signal import cli
from rare_signal.config import EngineConfig


class BenchOutputTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name) / "fixture-repo"
        self.config = EngineConfig(repo_root=self.root)
        self.retrieval = Namespace(
            to_dict=lambda: {"kind": "retrieval"},
            prompts_benchmarked=1,
            recall_at_5=1.0,
            recall_at_20=1.0,
            mean_reciprocal_rank=1.0,
            uncached_p50_ms=2.0,
            cached_p50_ms=1.0,
            cache_speedup_ratio=2.0,
        )
        self.rarity = Namespace(
            to_dict=lambda: {"kind": "rarity"},
            prespecified_gate_passed=True,
            gate_notes=[],
        )

    def run_bench(self, *args):
        with (
            patch.object(cli.EngineConfig, "from_repo", return_value=self.config),
            patch.object(cli, "_load_or_build_corpus", return_value=(object(), [])),
            patch.object(cli, "validate_corpus", return_value=object()),
            patch.object(cli, "run_retrieval_benchmark", return_value=self.retrieval),
            patch.object(cli, "run_rarity_evaluation", return_value=(self.rarity, None)),
            patch.object(cli, "write_study_report") as study,
        ):
            self.assertEqual(cli.main(["bench", *args]), 0)
        return study.call_args.args[0]

    def assert_reports_in(self, path):
        self.assertEqual(json.loads((path / "retrieval_bench.json").read_text()), {"kind": "retrieval"})
        self.assertEqual(json.loads((path / "rarity_eval.json").read_text()), {"kind": "rarity"})

    def test_explicit_out_relocates_both_reports_and_study(self):
        output = self.root.parent / "caller output" / "reports"
        study = self.run_bench("--out", str(output))
        self.assert_reports_in(output)
        self.assertEqual(study, output / "rarity_editorial_study.md")
        self.assertFalse(self.config.artifacts_dir.exists())
        self.assertFalse((self.root / "docs").exists())

    def test_default_preserves_existing_paths(self):
        study = self.run_bench()
        self.assert_reports_in(self.config.artifacts_dir / "bench")
        self.assertEqual(study, self.root / "docs" / "study" / "rarity_editorial_study.md")
