"""Weighted multilingual grammar rules mapping prompt phrases to typed constraints."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class GrammarRule:
    """Weighted pattern rule extracting typed constraints from natural language."""

    rule_id: str
    language: str
    weight: float
    pattern: re.Pattern[str]
    constraint_kind: str  # lexical, attribute, timeframe, set, format
    operator: str
    field_name: str


class WeightedGrammarRegistry:
    """Registry of weighted prompt grammar patterns across English, French, Spanish, and German."""

    def __init__(self) -> None:
        self.rules: tuple[GrammarRule, ...] = self._build_default_rules()

    @staticmethod
    def _build_default_rules() -> tuple[GrammarRule, ...]:
        return (
            GrammarRule(
                rule_id="lex_ends_with_en",
                language="en",
                weight=1.0,
                pattern=re.compile(
                    r"(?:ending|ends)\s+(?:in|with)\s+(?:the\s+letters?\s+)?[\"'\-]?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="ends_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_ends_with_fr",
                language="fr",
                weight=0.95,
                pattern=re.compile(
                    r"(?:qui\s+se\s+termine|se\s+terminant|finissant)\s+par\s+[\"'\-]?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="ends_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_ends_with_es",
                language="es",
                weight=0.95,
                pattern=re.compile(
                    r"(?:que\s+termina|terminado|termina)\s+en\s+[\"'\-]?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="ends_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_ends_with_de",
                language="de",
                weight=0.95,
                pattern=re.compile(
                    r"(?:das\s+auf|endet\s+auf|endend\s+auf)\s+[\"'\-]?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="ends_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_starts_with_en",
                language="en",
                weight=1.0,
                pattern=re.compile(
                    r"(?:starting|starts|beginning|begins)\s+with\s+(?:the\s+letters?\s+)?[\"']?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="starts_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_starts_with_fr",
                language="fr",
                weight=0.95,
                pattern=re.compile(
                    r"(?:commencant|commence)\s+par\s+[\"']?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="starts_with",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_contains_en",
                language="en",
                weight=0.9,
                pattern=re.compile(
                    r"(?:containing|contains|with\s+the\s+letters?)\s+[\"']?([a-z]{1,6})[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="contains",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_not_contains_en",
                language="en",
                weight=0.95,
                pattern=re.compile(
                    r"(?:without|containing\s+no|with\s+no|lacking)\s+(?:the\s+letter\s+)?[\"']?([a-z])[\"']?",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="not_contains",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_exact_length_en",
                language="en",
                weight=0.95,
                pattern=re.compile(
                    r"(?:of\s+exactly\s+|with\s+exactly\s+|)(\d{1,2})\s+letters?\b",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="length_exact",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_word_count_en",
                language="en",
                weight=0.92,
                pattern=re.compile(
                    r"(?:of\s+|with\s+|made\s+of\s+)?(\d{1,2})\s+words?\b",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="word_count",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_double_letter_en",
                language="en",
                weight=0.9,
                pattern=re.compile(
                    r"\b(double\s+letters?|consecutive\s+identical\s+letters?)\b",
                    re.IGNORECASE,
                ),
                constraint_kind="lexical",
                operator="double_letter",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="lex_palindrome_en",
                language="en",
                weight=0.95,
                pattern=re.compile(r"\b(palindrome|palindromic)\b", re.IGNORECASE),
                constraint_kind="lexical",
                operator="palindrome",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="time_before_year",
                language="en",
                weight=0.96,
                pattern=re.compile(
                    r"(?:before|prior\s+to|pre-|until)\s+(\d{3,4})\b",
                    re.IGNORECASE,
                ),
                constraint_kind="timeframe",
                operator="before",
                field_name="year",
            ),
            GrammarRule(
                rule_id="time_after_year",
                language="en",
                weight=0.96,
                pattern=re.compile(
                    r"(?:after|since|post-)\s+(\d{3,4})\b",
                    re.IGNORECASE,
                ),
                constraint_kind="timeframe",
                operator="after",
                field_name="year",
            ),
            GrammarRule(
                rule_id="time_century",
                language="en",
                weight=0.9,
                pattern=re.compile(
                    r"(?:in\s+the\s+)?(\d{1,2})(?:st|nd|rd|th)\s+century\b",
                    re.IGNORECASE,
                ),
                constraint_kind="timeframe",
                operator="century",
                field_name="year",
            ),
            GrammarRule(
                rule_id="attr_continent",
                language="en",
                weight=0.95,
                pattern=re.compile(
                    r"\b(?:in|from)\s+(Africa|Asia|Europe|North America|South America|Oceania|Antarctica)\b",
                    re.IGNORECASE,
                ),
                constraint_kind="attribute",
                operator="eq",
                field_name="continent",
            ),
            GrammarRule(
                rule_id="attr_landlocked",
                language="en",
                weight=0.96,
                pattern=re.compile(r"\b(landlocked)\b", re.IGNORECASE),
                constraint_kind="attribute",
                operator="eq",
                field_name="landlocked",
            ),
            GrammarRule(
                rule_id="attr_island_nation",
                language="en",
                weight=0.93,
                pattern=re.compile(r"\b(island\s+nation|archipelago)\b", re.IGNORECASE),
                constraint_kind="attribute",
                operator="eq",
                field_name="is_island",
            ),
            GrammarRule(
                rule_id="attr_single_syllable",
                language="en",
                weight=0.92,
                pattern=re.compile(r"\b(?:one|1|single)[-\s]syllable\b", re.IGNORECASE),
                constraint_kind="lexical",
                operator="syllables_exact",
                field_name="surface",
            ),
            GrammarRule(
                rule_id="attr_noble_gas",
                language="en",
                weight=0.98,
                pattern=re.compile(r"\b(noble\s+gas(?:es)?)\b", re.IGNORECASE),
                constraint_kind="attribute",
                operator="eq",
                field_name="chemical_series",
            ),
            GrammarRule(
                rule_id="attr_halogen",
                language="en",
                weight=0.98,
                pattern=re.compile(r"\b(halogens?)\b", re.IGNORECASE),
                constraint_kind="attribute",
                operator="eq",
                field_name="chemical_series",
            ),
            GrammarRule(
                rule_id="attr_discovered_by",
                language="en",
                weight=0.9,
                pattern=re.compile(
                    r"(?:discovered|composed|written|invented|painted)\s+by\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
                    re.IGNORECASE,
                ),
                constraint_kind="attribute",
                operator="contains",
                field_name="creator",
            ),
        )
