"""Typed Query DSL for parsing natural-language and structured trivia prompts."""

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
from rare_signal.dsl.compiler import DSLCompiler, PromptCompilationResult
from rare_signal.dsl.grammar_weights import GrammarRule, WeightedGrammarRegistry
from rare_signal.dsl.lexer import DSLLexer, Token, TokenKind
from rare_signal.dsl.multilingual_grammar import MultilingualParseHint, detect_multilingual_cues
from rare_signal.dsl.parser import DSLParser

__all__ = [
    "AttributeQualifier",
    "DSLCompiler",
    "DSLLexer",
    "DSLParser",
    "DSLProgram",
    "FormatClause",
    "GrammarRule",
    "LexicalQualifier",
    "MultilingualParseHint",
    "ParseCandidate",
    "PromptCompilationResult",
    "SetMembershipClause",
    "TimeframeClause",
    "Token",
    "TokenKind",
    "TypeClause",
    "WeightedGrammarRegistry",
    "detect_multilingual_cues",
]
