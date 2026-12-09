"""Explicit runtime configuration, resource budgets, and domain constants."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

ProfileName = Literal["fast", "full"]


@dataclass(frozen=True)
class ResourceBudget:
    """Hard storage, buffer, and time bounds enforced across the engine."""

    max_project_bytes: int = 5_000_000_000
    max_cache_entries: int = 2048
    max_cache_bytes: int = 32 * 1024 * 1024
    cache_ttl_seconds: float = 3600.0
    default_retrieval_budget_ms: float = 180.0
    round_timer_seconds: float = 25.0
    typing_overhead_seconds: float = 2.5
    max_candidates_per_stage: int = 250
    max_returned_candidates: int = 25
    http_max_body_bytes: int = 2 * 1024 * 1024


@dataclass(frozen=True)
class ScoringRules:
    """Explicit Krillion-family scoring and tier configuration."""

    tier_count: int = 5
    tier_points: tuple[int, ...] = (10, 25, 50, 75, 100)
    tier_labels: tuple[str, ...] = (
        "Common",
        "Uncommon",
        "Rare",
        "Deep Cut",
        "Top Editorial Tier",
    )
    depth_metres_per_point: int = 10
    prompts_per_round: int = 7
    max_round_points: int = 700
    max_round_depth_metres: int = 7000
    invalid_answer_points: int = 0
    timeout_points: int = 0


@dataclass(frozen=True)
class EngineConfig:
    """Top-level configuration linking paths, profiles, seeds, and rules."""

    repo_root: Path
    profile: ProfileName = "fast"
    data_dir: Path = field(init=False)
    artifacts_dir: Path = field(init=False)
    db_path: Path = field(init=False)
    budget: ResourceBudget = field(default_factory=ResourceBudget)
    scoring: ScoringRules = field(default_factory=ScoringRules)
    training_seeds: tuple[int, ...] = (101, 202, 303)
    corpus_revision: str = "rs-corpus-2026.12.05-r1"
    ruleset_version: str = "rs-rules-v1.0.0"

    def __post_init__(self) -> None:
        object.__setattr__(self, "data_dir", self.repo_root / "data" / "generated")
        object.__setattr__(self, "artifacts_dir", self.repo_root / "artifacts")
        object.__setattr__(self, "db_path", self.data_dir / "rare_signal.sqlite")

    @classmethod
    def from_repo(
        cls,
        repo_root: Path | None = None,
        profile: ProfileName = "fast",
    ) -> EngineConfig:
        if repo_root is None:
            module_dir = Path(__file__).resolve().parent
            source_root = module_dir.parents[1]
            if module_dir.parent.name == "engine" and (source_root / "pyproject.toml").is_file():
                repo_root = source_root
            else:
                repo_root = Path.cwd()
        root = repo_root
        return cls(repo_root=root, profile=profile)
