"""Unicode normalization, diacritic folding, punctuation cleanup, and Roman numeral folding."""

from __future__ import annotations

import re
import unicodedata

# Special Latin extensions whose NFD decompositions do not produce ASCII equivalents.
_SPECIAL_LATIN_MAP: dict[str, str] = {
    "\u00df": "ss",  # ß
    "\u1e9e": "ss",  # ẞ
    "\u00e6": "ae",  # æ
    "\u00c6": "ae",  # Æ
    "\u0153": "oe",  # œ
    "\u0152": "oe",  # Œ
    "\u00f8": "o",   # ø
    "\u00d8": "o",   # Ø
    "\u0142": "l",   # ł
    "\u0141": "l",   # Ł
    "\u0111": "d",   # đ
    "\u0110": "d",   # Đ
    "\u00f0": "d",   # ð
    "\u00d0": "d",   # Ð
    "\u00fe": "th",  # þ
    "\u00de": "th",  # Þ
    "\u0131": "i",   # ı (Turkish dotless i)
    "\u0130": "i",   # İ (Turkish dotted I)
    "\u0127": "h",   # ħ
    "\u0126": "h",   # Ħ
    "\u0167": "t",   # ŧ
    "\u0166": "t",   # Ŧ
}

_PUNCT_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("\u2018", "'"),
    ("\u2019", "'"),
    ("\u02bc", "'"),
    ("\u201c", '"'),
    ("\u201d", '"'),
    ("\u2010", "-"),
    ("\u2011", "-"),
    ("\u2012", "-"),
    ("\u2013", "-"),
    ("\u2014", "-"),
    ("\u2212", "-"),
    ("\u00a0", " "),
    ("\u200b", ""),
    ("\ufeff", ""),
)

_WHITESPACE_RE = re.compile(r"\s+")
_LEADING_ARTICLE_RE = re.compile(r"^(?:the|a|an)\s+", re.IGNORECASE)
_HYPHEN_RE = re.compile(r"[-_/]+")
_NON_ALNUM_SPACE_RE = re.compile(r"[^a-z0-9\s]")

_ROMAN_NUMERAL_MAP: dict[str, str] = {
    "i": "1",
    "ii": "2",
    "iii": "3",
    "iv": "4",
    "v": "5",
    "vi": "6",
    "vii": "7",
    "viii": "8",
    "ix": "9",
    "x": "10",
    "xi": "11",
    "xii": "12",
    "xiii": "13",
    "xiv": "14",
    "xv": "15",
    "xvi": "16",
    "xvii": "17",
    "xviii": "18",
    "xix": "19",
    "xx": "20",
}


def normalize_punctuation(text: str) -> str:
    """Normalize smart quotes, dashes, zero-width marks, and whitespace."""
    out = unicodedata.normalize("NFKC", text)
    for src, dst in _PUNCT_REPLACEMENTS:
        out = out.replace(src, dst)
    return _WHITESPACE_RE.sub(" ", out).strip()


def strip_diacritics(text: str) -> str:
    """Remove combining marks while mapping non-decomposing Latin characters."""
    mapped_chars: list[str] = []
    for ch in text:
        if ch in _SPECIAL_LATIN_MAP:
            mapped_chars.append(_SPECIAL_LATIN_MAP[ch])
        else:
            mapped_chars.append(ch)
    joined = "".join(mapped_chars)
    decomposed = unicodedata.normalize("NFD", joined)
    stripped = "".join(
        ch for ch in decomposed if unicodedata.category(ch) != "Mn"
    )
    return unicodedata.normalize("NFC", stripped)


def normalize_roman_numerals(tokens: list[str]) -> list[str]:
    """Fold trailing or standalone Roman numerals (I..XX) to Arabic digits for matching."""
    if len(tokens) <= 1:
        return tokens
    out: list[str] = []
    for idx, tok in enumerate(tokens):
        # Avoid converting personal initial "i" when it is the first token
        if idx > 0 and tok in _ROMAN_NUMERAL_MAP:
            out.append(_ROMAN_NUMERAL_MAP[tok])
        else:
            out.append(tok)
    return out


def fold_unicode(
    text: str,
    *,
    strip_leading_article: bool = False,
    fold_roman: bool = True,
) -> str:
    """Canonical lowercase ASCII-safe folding for Latin and mixed-punctuation strings."""
    cleaned = normalize_punctuation(text)
    if not cleaned:
        return ""
    folded = strip_diacritics(cleaned).casefold()
    folded = _HYPHEN_RE.sub(" ", folded)
    folded = folded.replace("'", "")
    folded = _NON_ALNUM_SPACE_RE.sub(" ", folded)
    folded = _WHITESPACE_RE.sub(" ", folded).strip()
    if strip_leading_article:
        folded = _LEADING_ARTICLE_RE.sub("", folded).strip()
    if fold_roman and folded:
        tokens = normalize_roman_numerals(folded.split())
        folded = " ".join(tokens)
    return folded
