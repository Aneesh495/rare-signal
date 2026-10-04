"""Curated music theory, instruments, composers, and classical works registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _mu(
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
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts",),
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.39,
        source_ref="wikidata-cc0-snapshot-2026:music",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_music_theory_entities() -> list[CanonicalEntity]:
    """Return extended composers, orchestral works, and world instruments."""
    return [
        _mu("comp", "chopin", "composer", "Frederic Chopin", {"era": "romantic"}, pmw=18.0, fam=0.94, mem=0.21, year=1810),
        _mu("comp", "tchaikovsky", "composer", "Pyotr Ilyich Tchaikovsky", {"era": "romantic"}, pmw=19.0, fam=0.95, mem=0.19, year=1840),
        _mu("comp", "debussy", "composer", "Claude Debussy", {"era": "impressionist"}, pmw=12.0, fam=0.87, mem=0.35, year=1862),
        _mu("comp", "ravel", "composer", "Maurice Ravel", {"era": "impressionist"}, pmw=7.8, fam=0.77, mem=0.51, year=1875),
        _mu("comp", "stravinsky", "composer", "Igor Stravinsky", {"era": "modern"}, pmw=9.4, fam=0.82, mem=0.43, year=1882),
        _mu("comp", "shostakovich", "composer", "Dmitri Shostakovich", {"era": "modern"}, pmw=6.8, fam=0.72, mem=0.59, year=1906),
        _mu("comp", "vivaldi", "composer", "Antonio Vivaldi", {"era": "baroque"}, pmw=16.0, fam=0.92, mem=0.25, year=1678),
        _mu("comp", "handel", "composer", "George Frideric Handel", {"era": "baroque"}, pmw=14.0, fam=0.90, mem=0.29, year=1685),
        _mu("comp", "mahler", "composer", "Gustav Mahler", {"era": "romantic"}, pmw=7.4, fam=0.75, mem=0.54, year=1860),
        _mu("comp", "bartok", "composer", "Bela Bartok", {"era": "modern"}, pmw=4.1, fam=0.58, mem=0.72, year=1881),
        _mu("comp", "dvorak", "composer", "Antonin Dvorak", {"era": "romantic"}, pmw=8.2, fam=0.79, mem=0.47, year=1841),
        _mu("comp", "prokofiev", "composer", "Sergei Prokofiev", {"era": "modern"}, pmw=6.1, fam=0.69, mem=0.61, year=1891),
        _mu("comp", "fanny_mendelssohn", "composer", "Fanny Mendelssohn", {"era": "romantic"}, pmw=1.8, fam=0.35, mem=0.86, year=1805),
        _mu("comp", "clara_schumann", "composer", "Clara Schumann", {"era": "romantic"}, pmw=2.9, fam=0.48, mem=0.79, year=1819),
        _mu("comp", "amy_beach", "composer", "Amy Beach", {"era": "romantic"}, pmw=1.1, fam=0.23, mem=0.89, year=1867),
        _mu("comp", "florence_price", "composer", "Florence Price", {"era": "modern"}, pmw=1.5, fam=0.29, mem=0.88, year=1887),
        _mu("comp", "toru_takemitsu", "composer", "Toru Takemitsu", {"era": "modern"}, pmw=0.9, fam=0.19, mem=0.91, year=1930),
        _mu("inst", "english_horn", "musical_instrument", "Cor anglais", {"family": "woodwind"}, pmw=1.9, fam=0.37, mem=0.86),
        _mu("inst", "piccolo", "musical_instrument", "Piccolo", {"family": "woodwind"}, pmw=6.8, fam=0.79, mem=0.48),
        _mu("inst", "contrabassoon", "musical_instrument", "Contrabassoon", {"family": "woodwind"}, pmw=0.8, fam=0.18, mem=0.91),
        _mu("inst", "flugelhorn", "musical_instrument", "Flugelhorn", {"family": "brass"}, pmw=1.4, fam=0.30, mem=0.87),
        _mu("inst", "sousaphone", "musical_instrument", "Sousaphone", {"family": "brass"}, pmw=2.1, fam=0.44, mem=0.81),
        _mu("inst", "nyckelharpa", "musical_instrument", "Nyckelharpa", {"family": "string"}, pmw=0.4, fam=0.10, mem=0.94),
        _mu("inst", "erhu", "musical_instrument", "Erhu", {"family": "string"}, pmw=1.6, fam=0.33, mem=0.88),
        _mu("inst", "shamisen", "musical_instrument", "Shamisen", {"family": "string"}, pmw=1.8, fam=0.36, mem=0.86),
        _mu("inst", "mbira", "musical_instrument", "Mbira", {"family": "percussion"}, pmw=1.1, fam=0.24, mem=0.90),
        _mu("inst", "tabla", "musical_instrument", "Tabla", {"family": "percussion"}, pmw=4.3, fam=0.61, mem=0.66),
        _mu("inst", "vibraphone", "musical_instrument", "Vibraphone", {"family": "percussion"}, pmw=2.8, fam=0.51, mem=0.74),
        _mu("inst", "clavichord", "musical_instrument", "Clavichord", {"family": "keyboard"}, pmw=1.5, fam=0.31, mem=0.86),
        _mu("inst", "pipe_organ", "musical_instrument", "Pipe organ", {"family": "keyboard"}, pmw=7.2, fam=0.82, mem=0.44),
    ]
