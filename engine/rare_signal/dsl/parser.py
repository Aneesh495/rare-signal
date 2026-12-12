"""Weighted grammar and structured DSL parser with ambiguity and contradiction reporting."""

from __future__ import annotations

import re

from rare_signal.dsl.ast_nodes import (
    AttributeQualifier,
    DSLProgram,
    FormatClause,
    LexicalQualifier,
    ParseCandidate,
    SetMembershipClause,
    TimeframeClause,
    TypeClause,
)
from rare_signal.dsl.grammar_weights import WeightedGrammarRegistry
from rare_signal.dsl.lexer import DSLLexer
from rare_signal.dsl.tokens import ENTITY_TYPE_ALIASES, LANGUAGE_HINT_TOKENS, TokenKind
from rare_signal.normalization.unicode_fold import strip_diacritics

_STRUCTURED_PAIR_RE = re.compile(
    r"([a-z_][a-z0-9_]*)\s*(>=|<=|!=|=|>|<|:)\s*(\"[^\"]+\"|'[^']+'|[^\s,;]+)",
    re.IGNORECASE,
)


class DSLParser:
    """Parses natural-language prompts and explicit key-operator-value DSL clauses."""

    def __init__(self, registry: WeightedGrammarRegistry | None = None) -> None:
        self.lexer = DSLLexer()
        self.registry = registry or WeightedGrammarRegistry()

    def parse(self, prompt_text: str) -> DSLProgram:
        cleaned = strip_diacritics(prompt_text).strip()
        folded_full = cleaned.casefold()
        tokens = self.lexer.tokenize(cleaned)

        types: list[TypeClause] = []
        lexical: list[LexicalQualifier] = []
        attributes: list[AttributeQualifier] = []
        sets: list[SetMembershipClause] = []
        notes: list[str] = []
        tf_start: int | None = None
        tf_end: int | None = None
        tf_phrase = ""
        language = "en"
        matched_rules: list[str] = []

        # 1. Parse explicit structured DSL expressions if present (e.g. type:country ends_with=ia)
        for m in _STRUCTURED_PAIR_RE.finditer(cleaned):
            field = m.group(1).lower()
            op = m.group(2)
            raw_val = m.group(3).strip("\"'")
            matched_rules.append(f"dsl_pair:{field}")
            if field in ("type", "entity_type"):
                canonical_t = ENTITY_TYPE_ALIASES.get(raw_val.lower(), raw_val.lower())
                types.append(TypeClause(entity_type=canonical_t, raw_phrase=raw_val, weight=1.0))
            elif field in (
                "starts_with",
                "ends_with",
                "contains",
                "not_contains",
                "length_exact",
                "length_min",
                "length_max",
                "word_count",
                "syllables_exact",
            ):
                val: str | int = int(raw_val) if raw_val.isdigit() else raw_val.lower()
                lexical.append(LexicalQualifier(operator=field, value=val, weight=1.0))
            elif field == "in_set":
                sets.append(SetMembershipClause(set_name=raw_val.lower(), include=True))
            elif field == "not_in_set":
                sets.append(SetMembershipClause(set_name=raw_val.lower(), include=False))
            elif field == "lang":
                language = raw_val.lower()
            elif field == "year_before":
                year = int(raw_val)
                tf_end = year if tf_end is None else min(tf_end, year)
                tf_phrase = f"before {raw_val}"
            elif field == "year_after":
                year = int(raw_val)
                tf_start = year if tf_start is None else max(tf_start, year)
                tf_phrase = f"after {raw_val}"
            else:
                op_norm = {
                    "=": "eq",
                    ":": "eq",
                    "!=": "neq",
                    ">": "gt",
                    ">=": "gte",
                    "<": "lt",
                    "<=": "lte",
                }.get(op, "eq")
                parsed_val: str | int | float | bool
                if raw_val.lower() in ("true", "false"):
                    parsed_val = raw_val.lower() == "true"
                elif raw_val.lstrip("-").isdigit():
                    parsed_val = int(raw_val)
                else:
                    parsed_val = raw_val.lower()
                attributes.append(
                    AttributeQualifier(field=field, operator=op_norm, value=parsed_val, weight=1.0)
                )

        # 2. Extract entity types from multi-word and single-word phrases in natural language
        # Sort aliases longest-first so "capital city" or "noble gas" beats "city" or "gas"
        for alias in sorted(ENTITY_TYPE_ALIASES.keys(), key=len, reverse=True):
            pat = re.compile(rf"\b{re.escape(alias)}\b", re.IGNORECASE)
            if pat.search(folded_full):
                etype = ENTITY_TYPE_ALIASES[alias]
                if not any(t.entity_type == etype for t in types):
                    types.append(TypeClause(entity_type=etype, raw_phrase=alias, weight=0.95))

        # 3. Apply weighted grammar rules
        for rule in self.registry.rules:
            for match in rule.pattern.finditer(cleaned):
                matched_rules.append(rule.rule_id)
                if rule.language != "en" and language == "en":
                    language = rule.language
                val_raw = match.group(1).strip() if match.lastindex else match.group(0).strip()
                val_low = val_raw.lower()
                if rule.constraint_kind == "lexical":
                    if rule.operator in ("length_exact", "word_count"):
                        lexical.append(
                            LexicalQualifier(
                                operator=rule.operator,
                                value=int(val_low),
                                weight=rule.weight,
                            )
                        )
                    elif rule.operator == "syllables_exact":
                        lexical.append(
                            LexicalQualifier(
                                operator="syllables_exact",
                                value=1,
                                weight=rule.weight,
                            )
                        )
                    elif rule.operator in ("double_letter", "palindrome"):
                        lexical.append(
                            LexicalQualifier(
                                operator=rule.operator,
                                value=1,
                                weight=rule.weight,
                            )
                        )
                    else:
                        lexical.append(
                            LexicalQualifier(
                                operator=rule.operator,
                                value=val_low,
                                negated=(rule.operator == "not_contains"),
                                weight=rule.weight,
                            )
                        )
                elif rule.constraint_kind == "timeframe":
                    yr = int(val_low)
                    if rule.operator == "before":
                        tf_end = yr if tf_end is None else min(tf_end, yr)
                        tf_phrase = match.group(0)
                    elif rule.operator == "after":
                        tf_start = yr if tf_start is None else max(tf_start, yr)
                        tf_phrase = match.group(0)
                    elif rule.operator == "century":
                        c_start = (yr - 1) * 100 + 1
                        c_end = yr * 100
                        tf_start = c_start if tf_start is None else max(tf_start, c_start)
                        tf_end = c_end if tf_end is None else min(tf_end, c_end)
                        tf_phrase = match.group(0)
                elif rule.constraint_kind == "attribute":
                    if rule.field_name == "landlocked":
                        attributes.append(
                            AttributeQualifier(field="landlocked", operator="eq", value=True, weight=rule.weight)
                        )
                    elif rule.field_name == "is_island":
                        attributes.append(
                            AttributeQualifier(field="is_island", operator="eq", value=True, weight=rule.weight)
                        )
                    elif rule.field_name == "chemical_series":
                        norm_series = "noble_gas" if "noble" in val_low else "halogen"
                        attributes.append(
                            AttributeQualifier(field="chemical_series", operator="eq", value=norm_series, weight=rule.weight)
                        )
                    else:
                        attributes.append(
                            AttributeQualifier(
                                field=rule.field_name,
                                operator=rule.operator,
                                value=val_low,
                                weight=rule.weight,
                            )
                        )

        # 4. Language & answer format hints
        for tok in tokens:
            if tok.kind == TokenKind.WORD and tok.folded in LANGUAGE_HINT_TOKENS:
                # Only treat as prompt language hint if explicitly phrased like "in French"
                if re.search(rf"\bin\s+{re.escape(tok.folded)}\b", folded_full):
                    language = LANGUAGE_HINT_TOKENS[tok.folded]

        answer_format = "proper_noun"
        if any(t.entity_type == "lexical_word" for t in types):
            answer_format = "single_word"
        elif "symbol" in folded_full:
            answer_format = "symbol"

        timeframe = (
            TimeframeClause(start_year=tf_start, end_year=tf_end, raw_phrase=tf_phrase)
            if (tf_start is not None or tf_end is not None)
            else None
        )

        # Detect ambiguity when multiple distinct entity types or zero types are found
        if len(types) > 1:
            type_list = ", ".join(t.entity_type for t in types)
            notes.append(f"Multiple candidate entity types detected: {type_list}")
        if not types:
            notes.append("No explicit entity type extracted; broadening search across open types")

        total_weight = (
            sum(t.weight for t in types) * 0.45
            + sum(q.weight for q in lexical) * 0.3
            + sum(a.weight for a in attributes) * 0.25
        )
        if not types and not lexical and not attributes:
            total_weight = 0.25
        else:
            total_weight = min(1.0, max(0.35, total_weight / max(1.0, len(types) + 0.5)))

        primary = ParseCandidate(
            grammar_rule_id="+".join(sorted(set(matched_rules))) if matched_rules else "fallback_open",
            total_weight=round(total_weight, 4),
            types=tuple(types),
            lexical=tuple(lexical),
            attributes=tuple(attributes),
            timeframe=timeframe,
            sets=tuple(sets),
            format_clause=FormatClause(answer_format=answer_format, language=language),
            notes=tuple(notes),
        )

        # Build alternative hypotheses when ambiguous (multiple types)
        alternatives: list[ParseCandidate] = []
        if len(types) > 1:
            for alt_type in types[1:]:
                alternatives.append(
                    ParseCandidate(
                        grammar_rule_id=primary.grammar_rule_id + f":alt_{alt_type.entity_type}",
                        total_weight=round(primary.total_weight * 0.82, 4),
                        types=(alt_type,),
                        lexical=primary.lexical,
                        attributes=primary.attributes,
                        timeframe=primary.timeframe,
                        sets=primary.sets,
                        format_clause=primary.format_clause,
                        notes=(f"Alternative disambiguation prioritizing type '{alt_type.entity_type}'",),
                    )
                )

        contradictions = self._detect_contradictions(primary)
        return DSLProgram(
            raw_prompt=prompt_text,
            primary=primary,
            alternatives=tuple(alternatives),
            contradictions=tuple(contradictions),
        )

    @staticmethod
    def _detect_contradictions(parse: ParseCandidate) -> list[str]:
        issues: list[str] = []
        starts = [q.value for q in parse.lexical if q.operator == "starts_with"]
        if len(set(starts)) > 1:
            # Check prefix compatibility
            s_sorted = sorted((str(s) for s in starts), key=len)
            for i in range(len(s_sorted) - 1):
                if not s_sorted[i + 1].startswith(s_sorted[i]):
                    issues.append(f"Incompatible starts_with constraints: {s_sorted}")
                    break
        ends = [q.value for q in parse.lexical if q.operator == "ends_with"]
        if len(set(ends)) > 1:
            e_sorted = sorted((str(e) for e in ends), key=len)
            for i in range(len(e_sorted) - 1):
                if not e_sorted[i + 1].endswith(e_sorted[i]):
                    issues.append(f"Incompatible ends_with constraints: {e_sorted}")
                    break
        exact_lens = [int(q.value) for q in parse.lexical if q.operator == "length_exact"]
        if len(set(exact_lens)) > 1:
            issues.append(f"Conflicting exact length constraints: {exact_lens}")
        min_lens = [int(q.value) for q in parse.lexical if q.operator == "length_min"]
        max_lens = [int(q.value) for q in parse.lexical if q.operator == "length_max"]
        if min_lens and max_lens and max(min_lens) > min(max_lens):
            issues.append(
                f"Empty length interval: length_min={max(min_lens)} > length_max={min(max_lens)}"
            )
        if parse.timeframe and parse.timeframe.start_year is not None and parse.timeframe.end_year is not None:
            if parse.timeframe.start_year > parse.timeframe.end_year:
                issues.append(
                    f"Empty timeframe interval: {parse.timeframe.start_year}..{parse.timeframe.end_year}"
                )
        return issues
