"""Curated literature, plays, authors, and world mythology entity registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _lit(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
    year: int | None = None,
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=name, normalized=fold_unicode(name))] + [
        AliasRecord(surface=a, normalized=fold_unicode(a)) for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Literature & Mythology",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.36,
        source_ref="wikidata-cc0-snapshot-2026:literature_myth",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_literature_mythology_entities() -> list[CanonicalEntity]:
    """Return literary works, authors, and mythological deities."""
    works = [
        _lit("work", "hamlet", "literary_work", "Hamlet", {"creator": "william shakespeare", "genre": "tragedy"}, pmw=34.0, fam=0.97, mem=0.14, year=1601),
        _lit("work", "macbeth", "literary_work", "Macbeth", {"creator": "william shakespeare", "genre": "tragedy"}, pmw=28.0, fam=0.95, mem=0.18, year=1606),
        _lit("work", "othello", "literary_work", "Othello", {"creator": "william shakespeare", "genre": "tragedy"}, pmw=19.0, fam=0.9, mem=0.28, year=1603),
        _lit("work", "tempest", "literary_work", "The Tempest", {"creator": "william shakespeare", "genre": "comedy"}, pmw=16.0, fam=0.86, mem=0.35, year=1611),
        _lit("work", "cymbeline", "literary_work", "Cymbeline", {"creator": "william shakespeare", "genre": "romance"}, pmw=1.8, fam=0.31, mem=0.88, year=1610),
        _lit("work", "timon_of_athens", "literary_work", "Timon of Athens", {"creator": "william shakespeare", "genre": "tragedy"}, pmw=1.3, fam=0.25, mem=0.91, year=1606),
        _lit("work", "pericles", "literary_work", "Pericles", {"creator": "william shakespeare", "genre": "romance"}, pmw=2.1, fam=0.33, mem=0.84, year=1608),
        _lit("work", "coriolanus", "literary_work", "Coriolanus", {"creator": "william shakespeare", "genre": "tragedy"}, pmw=3.4, fam=0.45, mem=0.77, year=1608),
        _lit("work", "don_quixote", "literary_work", "Don Quixote", {"creator": "miguel de cervantes", "genre": "novel"}, pmw=18.0, fam=0.89, mem=0.32, year=1605),
        _lit("work", "frankenstein", "literary_work", "Frankenstein", {"creator": "mary shelley", "genre": "novel"}, pmw=32.0, fam=0.95, mem=0.19, year=1818),
        _lit("work", "middlemarch", "literary_work", "Middlemarch", {"creator": "george eliot", "genre": "novel"}, pmw=5.1, fam=0.58, mem=0.69, year=1871),
        _lit("work", "invisible_cities", "literary_work", "Invisible Cities", {"creator": "italo calvino", "genre": "novel"}, pmw=2.6, fam=0.39, mem=0.85, year=1972),
    ]

    authors = [
        _lit("author", "shakespeare", "author", "William Shakespeare", {"nationality": "english"}, pmw=62.0, fam=0.99, mem=0.08, year=1564),
        _lit("author", "sappho", "author", "Sappho", {"nationality": "greek"}, pmw=5.4, fam=0.61, mem=0.68, year=-630),
        _lit("author", "murasaki", "author", "Murasaki Shikibu", {"nationality": "japanese"}, pmw=2.8, fam=0.42, mem=0.84, year=973),
        _lit("author", "borges", "author", "Jorge Luis Borges", {"nationality": "argentine"}, pmw=7.2, fam=0.66, mem=0.63, year=1899),
        _lit("author", "akhmatova", "author", "Anna Akhmatova", {"nationality": "russian"}, pmw=2.5, fam=0.37, mem=0.85, year=1889),
        _lit("author", "kalidasa", "author", "Kalidasa", {"nationality": "indian"}, pmw=1.6, fam=0.27, mem=0.9, year=400),
    ]

    deities = [
        _lit("deity", "zeus", "mythological_figure", "Zeus", {"pantheon": "greek", "domain": "sky"}, pmw=28.0, fam=0.97, mem=0.14),
        _lit("deity", "athena", "mythological_figure", "Athena", {"pantheon": "greek", "domain": "wisdom"}, pmw=22.0, fam=0.94, mem=0.21),
        _lit("deity", "apollo", "mythological_figure", "Apollo", {"pantheon": "greek", "domain": "sun"}, pmw=34.0, fam=0.95, mem=0.19),
        _lit("deity", "mercury", "mythological_figure", "Mercury", {"pantheon": "roman", "domain": "messenger"}, pmw=18.0, fam=0.85, mem=0.36),
        _lit("deity", "hecate", "mythological_figure", "Hecate", {"pantheon": "greek", "domain": "magic"}, pmw=3.2, fam=0.46, mem=0.77),
        _lit("deity", "hephaestus", "mythological_figure", "Hephaestus", {"pantheon": "greek", "domain": "forge"}, pmw=4.1, fam=0.54, mem=0.72),
        _lit("deity", "mnemosyne", "mythological_figure", "Mnemosyne", {"pantheon": "greek", "domain": "memory"}, pmw=1.5, fam=0.27, mem=0.91),
        _lit("deity", "tyche", "mythological_figure", "Tyche", {"pantheon": "greek", "domain": "fortune"}, pmw=1.2, fam=0.22, mem=0.89),
        _lit("deity", "janus", "mythological_figure", "Janus", {"pantheon": "roman", "domain": "beginnings"}, pmw=6.4, fam=0.63, mem=0.64),
        _lit("deity", "odin", "mythological_figure", "Odin", {"pantheon": "norse", "domain": "wisdom"}, pmw=19.0, fam=0.9, mem=0.27),
        _lit("deity", "freya", "mythological_figure", "Freya", {"pantheon": "norse", "domain": "love"}, pmw=8.5, fam=0.72, mem=0.51),
        _lit("deity", "tyr", "mythological_figure", "Tyr", {"pantheon": "norse", "domain": "war"}, pmw=2.9, fam=0.41, mem=0.81),
        _lit("deity", "heimdall", "mythological_figure", "Heimdall", {"pantheon": "norse", "domain": "watchman"}, pmw=4.8, fam=0.58, mem=0.67),
        _lit("deity", "skadi", "mythological_figure", "Skadi", {"pantheon": "norse", "domain": "winter"}, pmw=1.1, fam=0.2, mem=0.9),
        _lit("deity", "anubis", "mythological_figure", "Anubis", {"pantheon": "egyptian", "domain": "underworld"}, pmw=9.4, fam=0.79, mem=0.46),
        _lit("deity", "thoth", "mythological_figure", "Thoth", {"pantheon": "egyptian", "domain": "wisdom"}, pmw=4.5, fam=0.54, mem=0.74),
        _lit("deity", "sekhmet", "mythological_figure", "Sekhmet", {"pantheon": "egyptian", "domain": "war"}, pmw=2.1, fam=0.35, mem=0.85),
    ]

    return works + authors + deities
