"""Cryptographic SHA-256 eligibility proof certificates binding DSL ASTs to entity verdicts."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

from rare_signal.eligibility.evaluator import EligibilityVerdict
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec


@dataclass(frozen=True)
class EligibilityProofCertificate:
    """Immutable deterministic proof certificate linking prompt DSL and entity verdict."""

    canonical_id: str
    prompt_hash_sha256: str
    verdict_eligible: bool
    deterministic_score: float
    satisfied_rules: tuple[str, ...]
    violated_rules: tuple[str, ...]
    certificate_sha256: str

    def verify_integrity(self) -> bool:
        """Recompute SHA-256 digest and confirm no certificate tampering."""
        expected = compute_certificate_digest(
            canonical_id=self.canonical_id,
            prompt_hash_sha256=self.prompt_hash_sha256,
            verdict_eligible=self.verdict_eligible,
            deterministic_score=self.deterministic_score,
            satisfied_rules=self.satisfied_rules,
            violated_rules=self.violated_rules,
        )
        return expected == self.certificate_sha256


def compute_certificate_digest(
    *,
    canonical_id: str,
    prompt_hash_sha256: str,
    verdict_eligible: bool,
    deterministic_score: float,
    satisfied_rules: tuple[str, ...],
    violated_rules: tuple[str, ...],
) -> str:
    payload = {
        "canonical_id": canonical_id,
        "prompt_hash_sha256": prompt_hash_sha256,
        "verdict_eligible": verdict_eligible,
        "deterministic_score": round(deterministic_score, 6),
        "satisfied_rules": list(satisfied_rules),
        "violated_rules": list(violated_rules),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def issue_proof_certificate(
    entity: CanonicalEntity,
    spec: QueryDSLSpec,
    verdict: EligibilityVerdict,
) -> EligibilityProofCertificate:
    """Issue a tamper-evident SHA-256 eligibility proof certificate."""
    spec_bytes = json.dumps(spec.to_dict(), sort_keys=True, separators=(",", ":")).encode("utf-8")
    prompt_hash = hashlib.sha256(spec_bytes).hexdigest()
    sat = tuple(e.rule_id for e in verdict.evidence_for)
    viol = tuple(e.rule_id for e in verdict.evidence_against)
    digest = compute_certificate_digest(
        canonical_id=entity.canonical_id,
        prompt_hash_sha256=prompt_hash,
        verdict_eligible=verdict.is_eligible,
        deterministic_score=verdict.deterministic_score,
        satisfied_rules=sat,
        violated_rules=viol,
    )
    return EligibilityProofCertificate(
        canonical_id=entity.canonical_id,
        prompt_hash_sha256=prompt_hash,
        verdict_eligible=verdict.is_eligible,
        deterministic_score=round(verdict.deterministic_score, 6),
        satisfied_rules=sat,
        violated_rules=viol,
        certificate_sha256=digest,
    )
