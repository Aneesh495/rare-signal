"""Typed AST node definitions for parsed Rare Signal Query DSL programs."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TypeClause:
    """Entity type requirement extracted from prompt."""

    entity_type: str
    raw_phrase: str
    weight: float = 1.0


@dataclass(frozen=True)
class LexicalQualifier:
    """String/orthographic constraint on the answer surface string."""

    operator: str  # starts_with, ends_with, contains, not_contains, length_exact, length_min, length_max, word_count, palindrome, double_letter, unique_letters
    value: str | int
    negated: bool = False
    weight: float = 1.0


@dataclass(frozen=True)
class AttributeQualifier:
    """Domain property constraint (e.g. continent=Africa, atomic_number>80, landlocked=true)."""

    field: str
    operator: str  # eq, neq, gt, gte, lt, lte, in, contains
    value: str | int | float | bool | tuple[str, ...]
    negated: bool = False
    weight: float = 1.0


@dataclass(frozen=True)
class TimeframeClause:
    """Temporal boundary constraint."""

    start_year: int | None
    end_year: int | None
    raw_phrase: str


@dataclass(frozen=True)
class SetMembershipClause:
    """Inclusion or exclusion against a named set or trait group."""

    set_name: str
    include: bool = True


@dataclass(frozen=True)
class FormatClause:
    """Expected answer surface format (single_word, proper_noun, symbol, phrase)."""

    answer_format: str
    language: str = "en"


@dataclass(frozen=True)
class ParseCandidate:
    """One weighted parse hypothesis produced by the grammar parser."""

    grammar_rule_id: str
    total_weight: float
    types: tuple[TypeClause, ...]
    lexical: tuple[LexicalQualifier, ...]
    attributes: tuple[AttributeQualifier, ...]
    timeframe: TimeframeClause | None
    sets: tuple[SetMembershipClause, ...]
    format_clause: FormatClause
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class DSLProgram:
    """Top-level parsed representation retaining ranked parses for ambiguity tracking."""

    raw_prompt: str
    primary: ParseCandidate
    alternatives: tuple[ParseCandidate, ...] = field(default_factory=tuple)
    contradictions: tuple[str, ...] = field(default_factory=tuple)
