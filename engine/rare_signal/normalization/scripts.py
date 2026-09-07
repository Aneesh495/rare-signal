"""Script detection, homoglyph security checks, and deterministic transliteration."""

from __future__ import annotations

from dataclasses import dataclass
import unicodedata

# Deterministic Greek to Latin transliteration map.
_GREEK_TO_LATIN: dict[str, str] = {
    "\u03b1": "a", "\u03b2": "b", "\u03b3": "g", "\u03b4": "d",
    "\u03b5": "e", "\u03b6": "z", "\u03b7": "e", "\u03b8": "th",
    "\u03b9": "i", "\u03ba": "k", "\u03bb": "l", "\u03bc": "m",
    "\u03bd": "n", "\u03be": "x", "\u03bf": "o", "\u03c0": "p",
    "\u03c1": "r", "\u03c3": "s", "\u03c2": "s", "\u03c4": "t",
    "\u03c5": "y", "\u03c6": "ph", "\u03c7": "ch", "\u03c8": "ps",
    "\u03c9": "o",
}

# Deterministic Cyrillic (Russian/Bulgarian/Serbian subset) to Latin map.
_CYRILLIC_TO_LATIN: dict[str, str] = {
    "\u0430": "a", "\u0431": "b", "\u0432": "v", "\u0433": "g",
    "\u0434": "d", "\u0435": "e", "\u0451": "yo", "\u0436": "zh",
    "\u0437": "z", "\u0438": "i", "\u0439": "y", "\u043a": "k",
    "\u043b": "l", "\u043c": "m", "\u043d": "n", "\u043e": "o",
    "\u043f": "p", "\u0440": "r", "\u0441": "s", "\u0442": "t",
    "\u0443": "u", "\u0444": "f", "\u0445": "kh", "\u0446": "ts",
    "\u0447": "ch", "\u0448": "sh", "\u0449": "shch", "\u044a": "",
    "\u044b": "y", "\u044c": "", "\u044d": "e", "\u044e": "yu",
    "\u044f": "ya", "\u0456": "i", "\u0457": "yi", "\u0454": "ye",
}

# Confusable non-Latin characters that resemble ASCII Latin letters.
_CONFUSABLE_HOMOGLYPHS: dict[str, str] = {
    "\u0430": "a",  # Cyrillic small a
    "\u0435": "e",  # Cyrillic small ie
    "\u043e": "o",  # Cyrillic small o
    "\u0440": "p",  # Cyrillic small er
    "\u0441": "c",  # Cyrillic small es
    "\u0443": "y",  # Cyrillic small u
    "\u0445": "x",  # Cyrillic small ha
    "\u0456": "i",  # Cyrillic small dotted i
    "\u03b1": "a",  # Greek alpha
    "\u03b5": "e",  # Greek epsilon
    "\u03b9": "i",  # Greek iota
    "\u03bf": "o",  # Greek omicron
    "\u03c1": "p",  # Greek rho
    "\u03ba": "k",  # Greek kappa
}

# Basic Hiragana / Katakana syllable table for deterministic Japanese surface matching.
_KANA_TO_ROMAJI: dict[str, str] = {
    "\u3042": "a", "\u3044": "i", "\u3046": "u", "\u3048": "e", "\u304a": "o",
    "\u304b": "ka", "\u304d": "ki", "\u304f": "ku", "\u3051": "ke", "\u3053": "ko",
    "\u3055": "sa", "\u3057": "shi", "\u3059": "su", "\u305b": "se", "\u305d": "so",
    "\u305f": "ta", "\u3061": "chi", "\u3064": "tsu", "\u3066": "te", "\u3068": "to",
    "\u306a": "na", "\u306b": "ni", "\u306c": "nu", "\u306d": "ne", "\u306e": "no",
    "\u306f": "ha", "\u3072": "hi", "\u3075": "fu", "\u3078": "he", "\u307b": "ho",
    "\u307e": "ma", "\u307f": "mi", "\u3080": "mu", "\u3081": "me", "\u3082": "mo",
    "\u3084": "ya", "\u3086": "yu", "\u3088": "yo",
    "\u3089": "ra", "\u308a": "ri", "\u308b": "ru", "\u308c": "re", "\u308d": "ro",
    "\u308f": "wa", "\u3092": "wo", "\u3093": "n",
    "\u3068\u3046\u304d\u3087\u3046": "tokyo",
    "\u304d\u3087\u3046\u3068": "kyoto",
}


@dataclass(frozen=True)
class ScriptProfile:
    """Detected script mix and potential mixed-script homoglyph anomalies."""

    primary_script: str
    scripts_present: tuple[str, ...]
    has_mixed_scripts: bool
    has_confusable_homoglyphs: bool
    transliterated_latin: str


def _classify_char_script(ch: str) -> str:
    if not ch.isalpha():
        return "Common"
    name = unicodedata.name(ch, "")
    if "LATIN" in name:
        return "Latin"
    if "GREEK" in name:
        return "Greek"
    if "CYRILLIC" in name:
        return "Cyrillic"
    if "HIRAGANA" in name or "KATAKANA" in name:
        return "Kana"
    if "CJK" in name:
        return "Han"
    if "ARABIC" in name:
        return "Arabic"
    if "HEBREW" in name:
        return "Hebrew"
    return "Other"


class ScriptInspector:
    """Inspects scripts, detects homoglyph spoofing, and transliterates to Latin."""

    def inspect(self, text: str) -> ScriptProfile:
        counts: dict[str, int] = {}
        confusable_count = 0
        for ch in text:
            if not ch.isalpha():
                continue
            sc = _classify_char_script(ch)
            counts[sc] = counts.get(sc, 0) + 1
            if ch.casefold() in _CONFUSABLE_HOMOGLYPHS:
                confusable_count += 1

        scripts_sorted = tuple(
            k for k, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        )
        primary = scripts_sorted[0] if scripts_sorted else "Common"
        has_mixed = len(scripts_sorted) > 1
        # Mixed Latin + Cyrillic/Greek with confusables indicates spoofing or encoding corruption
        has_confusable = has_mixed and "Latin" in counts and confusable_count > 0
        transliterated = self.transliterate_to_latin(text)
        return ScriptProfile(
            primary_script=primary,
            scripts_present=scripts_sorted,
            has_mixed_scripts=has_mixed,
            has_confusable_homoglyphs=has_confusable,
            transliterated_latin=transliterated,
        )

    def transliterate_to_latin(self, text: str) -> str:
        """Convert supported non-Latin characters deterministically to ASCII-compatible Latin."""
        # Convert Katakana to Hiragana and strip Greek/Latin combining accents before lookup
        normalized = unicodedata.normalize("NFD", text).casefold()
        normalized = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
        normalized = unicodedata.normalize("NFKC", normalized)
        hira_chars: list[str] = []
        for ch in normalized:
            code = ord(ch)
            if 0x30A1 <= code <= 0x30F6:
                hira_chars.append(chr(code - 0x60))
            else:
                hira_chars.append(ch)
        s = "".join(hira_chars)

        out: list[str] = []
        i = 0
        while i < len(s):
            matched_multi = False
            for span in (5, 4, 3, 2):
                if i + span <= len(s) and s[i : i + span] in _KANA_TO_ROMAJI:
                    out.append(_KANA_TO_ROMAJI[s[i : i + span]])
                    i += span
                    matched_multi = True
                    break
            if matched_multi:
                continue
            ch = s[i]
            if ch in _GREEK_TO_LATIN:
                out.append(_GREEK_TO_LATIN[ch])
            elif ch in _CYRILLIC_TO_LATIN:
                out.append(_CYRILLIC_TO_LATIN[ch])
            elif ch in _KANA_TO_ROMAJI:
                out.append(_KANA_TO_ROMAJI[ch])
            else:
                out.append(ch)
            i += 1
        return "".join(out)
