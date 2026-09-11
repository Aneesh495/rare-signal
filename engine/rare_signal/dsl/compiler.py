"""Compiles parsed DSLProgram ASTs into typed QueryDSLSpec objects."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.dsl.ast_nodes import DSLProgram
from rare_signal.dsl.parser import DSLParser
from rare_signal.models_types import ConstraintSpec, QueryDSLSpec


@dataclass(frozen=True)
class PromptCompilationResult:
    """Bundled compilation output preserving both typed QueryDSLSpec and parse tree."""

    spec: QueryDSLSpec
    program: DSLProgram
    is_valid: bool


class DSLCompiler:
    """Compiles raw prompt strings into validated QueryDSLSpec structures."""

    def __init__(self, parser: DSLParser | None = None) -> None:
        self.parser = parser or DSLParser()

    def compile(self, prompt_text: str) -> PromptCompilationResult:
        program = self.parser.parse(prompt_text)
        primary = program.primary

        qualifiers: list[ConstraintSpec] = []
        for lex in primary.lexical:
            qualifiers.append(
                ConstraintSpec(
                    field="surface",
                    operator=lex.operator,
                    value=lex.value,
                    negated=lex.negated,
                    confidence=lex.weight,
                )
            )
        for attr in primary.attributes:
            qualifiers.append(
                ConstraintSpec(
                    field=attr.field,
                    operator=attr.operator,
                    value=attr.value,
                    negated=attr.negated,
                    confidence=attr.weight,
                )
            )

        set_in = tuple(s.set_name for s in primary.sets if s.include)
        set_ex = tuple(s.set_name for s in primary.sets if not s.include)

        ambiguity_notes = list(primary.notes) + list(program.contradictions)

        spec = QueryDSLSpec(
            raw_prompt=prompt_text,
            language=primary.format_clause.language,
            type_constraints=tuple(t.entity_type for t in primary.types),
            qualifiers=tuple(qualifiers),
            timeframe_start=primary.timeframe.start_year if primary.timeframe else None,
            timeframe_end=primary.timeframe.end_year if primary.timeframe else None,
            set_inclusions=set_in,
            set_exclusions=set_ex,
            answer_format=primary.format_clause.answer_format,
            parse_confidence=primary.total_weight,
            grammar_rule_id=primary.grammar_rule_id,
            ambiguity_notes=tuple(ambiguity_notes),
        )
        return PromptCompilationResult(
            spec=spec,
            program=program,
            is_valid=(len(program.contradictions) == 0),
        )
