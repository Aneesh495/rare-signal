"""Curated multilingual and English lexical corpus with cognates, roots, and frequency priors."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _lx(
    cid: str,
    word: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
    lang: str = "en",
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=word, normalized=fold_unicode(word), language=lang)] + [
        AliasRecord(surface=a, normalized=fold_unicode(a), language=lang) for a in aliases
    ]
    folded = fold_unicode(word)
    return CanonicalEntity(
        canonical_id=f"word:{cid}",
        display_name=word,
        normalized_name=folded,
        entity_type="lexical_word",
        categories=("Language & Linguistics",),
        aliases=tuple(alias_recs),
        attributes={
            "letter_count": len(folded.replace(" ", "")),
            "is_palindrome": folded == folded[::-1],
            **attrs,
        },
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="wordnik-wiktionary-cc-by-sa-snapshot-2026",
        source_license="CC-BY-SA-4.0",
        revision_id="rs-corpus-2026.12.05-r1",
        language=lang,
    )


def load_linguistics_corpus_entities() -> list[CanonicalEntity]:
    """Return curated rare-letter, etymological, heteronym, and cross-linguistic lexical entries."""
    return [
        _lx("defenestration", "Defenestration", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.5, fam=0.32, mem=0.94),
        _lx("petrichor", "Petrichor", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.9, fam=0.41, mem=0.93),
        _lx("callipygian", "Callipygian", {"origin": "greek", "part_of_speech": "adjective"}, pmw=0.1, fam=0.11, mem=0.91),
        _lx("perspicacious", "Perspicacious", {"origin": "latin", "part_of_speech": "adjective"}, pmw=0.7, fam=0.29, mem=0.86),
        _lx("lugubrious", "Lugubrious", {"origin": "latin", "part_of_speech": "adjective"}, pmw=1.2, fam=0.38, mem=0.84),
        _lx("pulchritude", "Pulchritude", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.6, fam=0.25, mem=0.88),
        _lx("borborygmus", "Borborygmus", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.2, fam=0.14, mem=0.95),
        _lx("tintinnabulation", "Tintinnabulation", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.3, fam=0.19, mem=0.92),
        _lx("apotheosis", "Apotheosis", {"origin": "greek", "part_of_speech": "noun"}, pmw=2.1, fam=0.47, mem=0.79),
        _lx("anachronism", "Anachronism", {"origin": "greek", "part_of_speech": "noun"}, pmw=3.4, fam=0.59, mem=0.71),
        _lx("palimpsest", "Palimpsest", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.8, fam=0.28, mem=0.90),
        _lx("shibboleth", "Shibboleth", {"origin": "hebrew", "part_of_speech": "noun"}, pmw=1.5, fam=0.39, mem=0.86),
        _lx("gossamer", "Gossamer", {"origin": "english", "part_of_speech": "noun"}, pmw=2.8, fam=0.55, mem=0.74),
        _lx("labyrinth", "Labyrinth", {"origin": "greek", "part_of_speech": "noun"}, pmw=11.0, fam=0.89, mem=0.34),
        _lx("halcyon", "Halcyon", {"origin": "greek", "part_of_speech": "adjective"}, pmw=1.9, fam=0.43, mem=0.82),
        _lx("mellifluous", "Mellifluous", {"origin": "latin", "part_of_speech": "adjective"}, pmw=1.1, fam=0.35, mem=0.85),
        _lx("sibilant", "Sibilant", {"origin": "latin", "part_of_speech": "adjective"}, pmw=0.9, fam=0.30, mem=0.84),
        _lx("soliloquy", "Soliloquy", {"origin": "latin", "part_of_speech": "noun"}, pmw=4.1, fam=0.69, mem=0.58),
        _lx("oxymoron", "Oxymoron", {"origin": "greek", "part_of_speech": "noun"}, pmw=5.9, fam=0.78, mem=0.49),
        _lx("zeugma", "Zeugma", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.3, fam=0.14, mem=0.92),
        _lx("tmesis", "Tmesis", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.2, fam=0.11, mem=0.94),
        _lx("chiasmus", "Chiasmus", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.5, fam=0.18, mem=0.89),
        _lx("anaphora", "Anaphora", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.7, fam=0.22, mem=0.87),
        _lx("pleonasm", "Pleonasm", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.3, fam=0.15, mem=0.90),
        _lx("litotes", "Litotes", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.4, fam=0.16, mem=0.91),
        _lx("synecdoche", "Synecdoche", {"origin": "greek", "part_of_speech": "noun"}, pmw=1.3, fam=0.36, mem=0.86),
        _lx("metonymy", "Metonymy", {"origin": "greek", "part_of_speech": "noun"}, pmw=1.4, fam=0.37, mem=0.85),
        _lx("prosody", "Prosody", {"origin": "greek", "part_of_speech": "noun"}, pmw=1.2, fam=0.33, mem=0.84),
        _lx("trochee", "Trochee", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.5, fam=0.19, mem=0.88),
        _lx("spondee", "Spondee", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.4, fam=0.16, mem=0.90),
        _lx("dactyl", "Dactyl", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.8, fam=0.24, mem=0.86),
        _lx("anapest", "Anapest", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.4, fam=0.16, mem=0.89),
        _lx("quincunx", "Quincunx", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.2, fam=0.10, mem=0.95),
        _lx("dodeca_word", "Boustrophedon", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.1, fam=0.09, mem=0.96),
        _lx("hapax", "Hapax legomenon", {"origin": "greek", "part_of_speech": "noun"}, pmw=0.3, fam=0.14, mem=0.93),
        _lx("mondegreen", "Mondegreen", {"origin": "english", "part_of_speech": "noun"}, pmw=0.6, fam=0.23, mem=0.91),
        _lx("portmanteau", "Portmanteau", {"origin": "french", "part_of_speech": "noun"}, pmw=3.8, fam=0.66, mem=0.63),
        _lx("ennui", "Ennui", {"origin": "french", "part_of_speech": "noun"}, pmw=2.9, fam=0.56, mem=0.72),
        _lx("faux_pas", "Faux pas", {"origin": "french", "part_of_speech": "noun"}, pmw=3.5, fam=0.64, mem=0.65),
        _lx("denouement", "Denouement", {"origin": "french", "part_of_speech": "noun"}, pmw=2.4, fam=0.51, mem=0.76),
        _lx("bildungsroman", "Bildungsroman", {"origin": "german", "part_of_speech": "noun"}, pmw=1.8, fam=0.44, mem=0.82),
        _lx("zeitgeist", "Zeitgeist", {"origin": "german", "part_of_speech": "noun"}, pmw=4.9, fam=0.71, mem=0.57),
        _lx("wanderlust", "Wanderlust", {"origin": "german", "part_of_speech": "noun"}, pmw=6.2, fam=0.81, mem=0.46),
        _lx("doppelganger", "Doppelganger", {"origin": "german", "part_of_speech": "noun"}, pmw=5.1, fam=0.76, mem=0.52),
        _lx("kintsugi", "Kintsugi", {"origin": "japanese", "part_of_speech": "noun"}, pmw=1.4, fam=0.36, mem=0.88),
        _lx("komorebi", "Komorebi", {"origin": "japanese", "part_of_speech": "noun"}, pmw=0.5, fam=0.18, mem=0.93),
        _lx("umami", "Umami", {"origin": "japanese", "part_of_speech": "noun"}, pmw=5.8, fam=0.75, mem=0.54),
        _lx("chiaroscuro", "Chiaroscuro", {"origin": "italian", "part_of_speech": "noun"}, pmw=1.9, fam=0.44, mem=0.83),
        _lx("sprezzatura", "Sprezzatura", {"origin": "italian", "part_of_speech": "noun"}, pmw=0.3, fam=0.13, mem=0.94),
        _lx("sotto_voce", "Sotto voce", {"origin": "italian", "part_of_speech": "adverb"}, pmw=0.7, fam=0.24, mem=0.87),
        _lx("aficionado", "Aficionado", {"origin": "spanish", "part_of_speech": "noun"}, pmw=4.6, fam=0.71, mem=0.56),
        _lx("desperado", "Desperado", {"origin": "spanish", "part_of_speech": "noun"}, pmw=5.4, fam=0.77, mem=0.49),
        _lx("siesta", "Siesta", {"origin": "spanish", "part_of_speech": "noun"}, pmw=9.8, fam=0.91, mem=0.28),
        _lx("level", "Level", {"origin": "latin", "part_of_speech": "noun"}, pmw=185.0, fam=0.99, mem=0.10),
        _lx("refer", "Refer", {"origin": "latin", "part_of_speech": "verb"}, pmw=62.0, fam=0.97, mem=0.14),
        _lx("stats", "Stats", {"origin": "latin", "part_of_speech": "noun"}, pmw=24.0, fam=0.92, mem=0.22),
        _lx("sagas", "Sagas", {"origin": "norse", "part_of_speech": "noun"}, pmw=3.2, fam=0.61, mem=0.67),
        _lx("minim", "Minim", {"origin": "latin", "part_of_speech": "noun"}, pmw=0.4, fam=0.17, mem=0.91),
        _lx("malayalam_word", "Malayalam", {"origin": "dravidian", "part_of_speech": "noun"}, pmw=1.9, fam=0.38, mem=0.88),
        _lx("tattarrattat", "Tattarrattat", {"origin": "english", "part_of_speech": "noun"}, pmw=0.05, fam=0.08, mem=0.94),
    ]
