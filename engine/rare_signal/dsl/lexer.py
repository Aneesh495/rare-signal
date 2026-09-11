"""Deterministic lexer for both natural-language trivia prompts and explicit DSL queries."""

from __future__ import annotations

import re

from rare_signal.dsl.tokens import Token, TokenKind
from rare_signal.normalization.unicode_fold import fold_unicode

_TOKEN_SPEC: tuple[tuple[str, str], ...] = (
    ("STRING", r'"[^"]*"|\'[^\']*\''),
    ("OPERATOR", r">=|<=|!=|==|=|>|<"),
    ("COLON", r":"),
    ("COMMA", r","),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("NUMBER", r"-?\d+(?:\.\d+)?"),
    ("WORD", r"[^\s:,()\"'=<>!]+"),
    ("SKIP", r"\s+"),
)
_MASTER_RE = re.compile(
    "|".join(f"(?P<{name}>{pat})" for name, pat in _TOKEN_SPEC),
    re.UNICODE,
)


class DSLLexer:
    """Tokenizes prompts and structured DSL expressions with exact character offsets."""

    def tokenize(self, text: str) -> list[Token]:
        tokens: list[Token] = []
        for match in _MASTER_RE.finditer(text):
            kind_name = match.lastgroup
            if kind_name is None or kind_name == "SKIP":
                continue
            raw = match.group()
            if kind_name == "STRING":
                inner = raw[1:-1]
                tokens.append(
                    Token(
                        kind=TokenKind.STRING,
                        raw=inner,
                        folded=fold_unicode(inner, fold_roman=False),
                        start=match.start(),
                        end=match.end(),
                    )
                )
            elif kind_name == "NUMBER":
                tokens.append(
                    Token(
                        kind=TokenKind.NUMBER,
                        raw=raw,
                        folded=raw,
                        start=match.start(),
                        end=match.end(),
                    )
                )
            else:
                kind = TokenKind(kind_name)
                tokens.append(
                    Token(
                        kind=kind,
                        raw=raw,
                        folded=fold_unicode(raw, fold_roman=False),
                        start=match.start(),
                        end=match.end(),
                    )
                )
        tokens.append(
            Token(kind=TokenKind.EOF, raw="", folded="", start=len(text), end=len(text))
        )
        return tokens
