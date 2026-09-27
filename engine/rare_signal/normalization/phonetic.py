"""Deterministic Soundex and simplified Metaphone phonetic encoders."""

from __future__ import annotations

from rare_signal.normalization.unicode_fold import fold_unicode

_SOUNDEX_DIGITS: dict[str, str] = {
    "b": "1", "f": "1", "p": "1", "v": "1",
    "c": "2", "g": "2", "j": "2", "k": "2", "q": "2", "s": "2", "x": "2", "z": "2",
    "d": "3", "t": "3",
    "l": "4",
    "m": "5", "n": "5",
    "r": "6",
}


def soundex_word(word: str) -> str:
    """Compute standard 4-character American Soundex code for an ASCII word."""
    cleaned = "".join(ch for ch in fold_unicode(word, fold_roman=False) if "a" <= ch <= "z")
    if not cleaned:
        return ""
    first = cleaned[0].upper()
    digits: list[str] = []
    prev_code = _SOUNDEX_DIGITS.get(cleaned[0], "")
    for ch in cleaned[1:]:
        code = _SOUNDEX_DIGITS.get(ch, "")
        if code and code != prev_code:
            digits.append(code)
        if ch not in ("h", "w"):
            prev_code = code
        if len(digits) == 3:
            break
    return (first + "".join(digits) + "000")[:4]


def phonetic_key(surface: str) -> str:
    """Compute consonant-skeleton phonetic key handling silent letters and common digraphs."""
    s = fold_unicode(surface, fold_roman=False).replace(" ", "")
    if not s:
        return ""
    # Normalize common trivia phonetic equivalences
    replacements = (
        ("ph", "f"),
        ("qu", "kw"),
        ("ou", "u"),
        ("ae", "e"),
        ("oe", "e"),
        ("kn", "n"),
        ("gn", "n"),
        ("pn", "n"),
        ("pt", "t"),
        ("ps", "s"),
        ("wr", "r"),
        ("wh", "w"),
        ("ck", "k"),
        ("sch", "sk"),
        ("sh", "s"),
        ("ch", "k"),
        ("th", "t"),
        ("gh", ""),
        ("x", "ks"),
        ("z", "s"),
        ("c", "k"),
        ("y", "i"),
        ("j", "g"),
    )
    for src, dst in replacements:
        s = s.replace(src, dst)
    # Collapse consecutive duplicates and drop non-leading vowels
    out: list[str] = []
    for idx, ch in enumerate(s):
        if idx > 0 and ch in "aeiou":
            continue
        if not out or out[-1] != ch:
            out.append(ch)
    return "".join(out)
