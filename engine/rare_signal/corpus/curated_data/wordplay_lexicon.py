"""Curated lexical wordplay, palindromes, lipograms, and rare-letter vocabulary registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _word(
    cid: str,
    surface: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
) -> CanonicalEntity:
    folded = fold_unicode(surface)
    return CanonicalEntity(
        canonical_id=f"word:{cid}",
        display_name=surface,
        normalized_name=folded,
        entity_type="lexical_word",
        categories=("Language & Linguistics",),
        aliases=(AliasRecord(surface=surface, normalized=folded, language="en"),),
        attributes={
            "letter_count": len(folded.replace(" ", "")),
            "is_palindrome": folded == folded[::-1],
            **attrs,
        },
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="enable-wordnik-public-lexicon-2026",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_wordplay_lexicon_entities() -> list[CanonicalEntity]:
    """Return curated English lexical words covering palindromes, rare letters, and loanwords."""
    entries = [
        _word("kayak", "Kayak", {"origin": "inuit", "part_of_speech": "noun"}, pmw=8.4, fam=0.88, mem=0.36),
        _word("rotator", "Rotator", {"origin": "latin", "part_of_speech": "noun"}, pmw=1.8, fam=0.45, mem=0.72),
        _word("redivider", "Redivider", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.2, fam=0.14, mem=0.92),
        _word("deified", "Deified", {"origin": "latin", "part_of_speech": "verb"}, pmw=0.9, fam=0.31, mem=0.84),
        _word("repaper", "Repaper", {"origin": "french", "part_of_speech": "verb"}, pmw=0.1, fam=0.12, mem=0.90),
        _word("reviver", "Reviver", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.4, fam=0.22, mem=0.82),
        _word("tenet", "Tenet", {"origin": "latin", "part_of_speech": "noun"}, pmw=6.5, fam=0.72, mem=0.58),
        _word("civic", "Civic", {"origin": "latin", "part_of_speech": "adjective"}, pmw=14.0, fam=0.86, mem=0.32),
        _word("radar", "Radar", {"origin": "acronym", "part_of_speech": "noun"}, pmw=19.0, fam=0.93, mem=0.24),
        _word("madam", "Madam", {"origin": "french", "part_of_speech": "noun"}, pmw=16.0, fam=0.92, mem=0.22),
        _word("solos", "Solos", {"origin": "italian", "part_of_speech": "noun"}, pmw=3.2, fam=0.61, mem=0.62),
        _word("quixotic", "Quixotic", {"origin": "spanish", "part_of_speech": "adjective"}, pmw=1.4, fam=0.34, mem=0.88),
        _word("zephyr", "Zephyr", {"origin": "greek", "part_of_speech": "noun"}, pmw=1.9, fam=0.42, mem=0.85),
        _word("zenith", "Zenith", {"origin": "arabic", "part_of_speech": "noun"}, pmw=4.8, fam=0.67, mem=0.63),
        _word("nadir", "Nadir", {"origin": "arabic", "part_of_speech": "noun"}, pmw=2.1, fam=0.44, mem=0.81),
        _word("syzygy", "Syzygy", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.2, fam=0.11, mem=0.96),
        _word("rhythm", "Rhythm", {"origin": "greek", "part_of_speech": "noun"}, pmw=22.0, fam=0.94, mem=0.28),
        _word("twyndyllyngs", "Twyndyllyngs", {"origin": "welsh", "part_of_speech": "noun"}, pmw=0.02, fam=0.03, mem=0.62),
        _word("crwth", "Crwth", {"origin": "welsh", "part_of_speech": "noun"}, pmw=0.05, fam=0.05, mem=0.78),
        _word("cwm", "Cwm", {"origin": "welsh", "part_of_speech": "noun"}, pmw=0.3, fam=0.15, mem=0.89),
        _word("fjord", "Fjord", {"origin": "norwegian", "part_of_speech": "noun"}, pmw=3.4, fam=0.64, mem=0.68),
        _word("quartz_word", "Quartzite", {"origin": "german", "part_of_speech": "noun"}, pmw=1.1, fam=0.29, mem=0.79),
        _word("chthonic", "Chthonic", {"origin": "greek", "part_of_speech": "adjective"}, pmw=0.3, fam=0.14, mem=0.93),
        _word("ephemeral", "Ephemeral", {"origin": "greek", "part_of_speech": "adjective"}, pmw=4.1, fam=0.59, mem=0.71),
        _word("ubiquitous", "Ubiquitous", {"origin": "latin", "part_of_speech": "adjective"}, pmw=7.2, fam=0.71, mem=0.55),
        _word("sesquipedalian", "Sesquipedalian", {"origin": "latin", "part_of_speech": "adjective"}, pmw=0.2, fam=0.12, mem=0.94),
        _word("schadenfreude", "Schadenfreude", {"origin": "german", "part_of_speech": "noun"}, pmw=2.3, fam=0.49, mem=0.83),
        _word("tsunami", "Tsunami", {"origin": "japanese", "part_of_speech": "noun"}, pmw=18.0, fam=0.95, mem=0.21),
        _word("karate", "Karate", {"origin": "japanese", "part_of_speech": "noun"}, pmw=15.0, fam=0.93, mem=0.22),
        _word("origami", "Origami", {"origin": "japanese", "part_of_speech": "noun"}, pmw=7.4, fam=0.82, mem=0.48),
        _word("bazaar", "Bazaar", {"origin": "persian", "part_of_speech": "noun"}, pmw=6.8, fam=0.77, mem=0.52),
        _word("pajamas", "Pajamas", {"origin": "hindi", "part_of_speech": "noun"}, pmw=11.0, fam=0.90, mem=0.29),
        _word("algebra", "Algebra", {"origin": "arabic", "part_of_speech": "noun"}, pmw=16.0, fam=0.94, mem=0.23),
        _word("algorithm_word", "Algorithm", {"origin": "arabic", "part_of_speech": "noun"}, pmw=28.0, fam=0.92, mem=0.25),
        _word("alchemy", "Alchemy", {"origin": "arabic", "part_of_speech": "noun"}, pmw=7.9, fam=0.79, mem=0.49),
        _word("kludge", "Kludge", {"origin": "german", "part_of_speech": "noun"}, pmw=0.9, fam=0.24, mem=0.84),
        _word("sphinx", "Sphinx", {"origin": "greek", "part_of_speech": "noun"}, pmw=8.1, fam=0.84, mem=0.44),
        _word("phalanx", "Phalanx", {"origin": "greek", "part_of_speech": "noun"}, pmw=2.4, fam=0.45, mem=0.79),
        _word("lynx", "Lynx", {"origin": "greek", "part_of_speech": "noun"}, pmw=3.8, fam=0.61, mem=0.67),
        _word("onyx", "Onyx", {"origin": "greek", "part_of_speech": "noun"}, pmw=3.2, fam=0.56, mem=0.69),
        _word("jukebox", "Jukebox", {"origin": "english", "part_of_speech": "noun"}, pmw=4.4, fam=0.73, mem=0.57),
        _word("kiosk", "Kiosk", {"origin": "turkish", "part_of_speech": "noun"}, pmw=6.2, fam=0.79, mem=0.49),
        _word("kayak_vowel", "Eunoia", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.1, fam=0.09, mem=0.95),
        _word("facetious", "Facetious", {"origin": "latin", "part_of_speech": "adjective"}, pmw=1.7, fam=0.38, mem=0.87),
        _word("abstemious", "Abstemious", {"origin": "latin", "part_of_speech": "adjective"}, pmw=0.4, fam=0.16, mem=0.91),
        _word("bookkeeper", "Bookkeeper", {"origin": "english", "part_of_speech": "noun"}, pmw=2.2, fam=0.51, mem=0.86),
        _word("subbookkeeper", "Subbookkeeper", {"origin": "english", "part_of_speech": "noun"}, pmw=0.03, fam=0.04, mem=0.66),
        _word("queueing", "Queueing", {"origin": "french", "part_of_speech": "noun"}, pmw=1.3, fam=0.33, mem=0.85),
    ]
    return entries
