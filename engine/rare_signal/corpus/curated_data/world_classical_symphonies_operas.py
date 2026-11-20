"""Curated classical symphonies, operas, ballets, and concertos across centuries."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _work(
    cid: str,
    kind: str,
    name: str,
    composer: str,
    year: int,
    *,
    pmw: float,
    fam: float,
    mem: float,
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    recs = [AliasRecord(surface=name, normalized=fold_unicode(name), language="en")] + [
        AliasRecord(surface=a, normalized=fold_unicode(a), language="en") for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"mus_work_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="musical_work",
        categories=("Music & Arts",),
        aliases=tuple(recs),
        attributes={"kind": kind.lower(), "composer": composer.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="imslp-catalog-2026:works",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_world_classical_symphonies_entities() -> list[CanonicalEntity]:
    """Return curated operas, symphonies, ballets, and orchestral works."""
    return [
        _work("orfeo_monteverdi", "opera", "L'Orfeo", "Claudio Monteverdi", 1607, pmw=0.64, fam=0.20, mem=0.94),
        _work("dido_and_aeneas", "opera", "Dido and Aeneas", "Henry Purcell", 1689, pmw=0.91, fam=0.28, mem=0.90),
        _work("magic_flute", "opera", "The Magic Flute", "Mozart", 1791, pmw=3.2, fam=0.73, mem=0.64, aliases=("Die Zauberflöte",)),
        _work("don_giovanni", "opera", "Don Giovanni", "Mozart", 1787, pmw=2.8, fam=0.68, mem=0.69),
        _work("carmen_opera", "opera", "Carmen", "Georges Bizet", 1875, pmw=5.1, fam=0.81, mem=0.48),
        _work("turandot", "opera", "Turandot", "Giacomo Puccini", 1926, pmw=1.8, fam=0.49, mem=0.83),
        _work("porgy_and_bess", "opera", "Porgy and Bess", "George Gershwin", 1935, pmw=2.5, fam=0.63, mem=0.73),
        _work("wuzzeck", "opera", "Wozzeck", "Alban Berg", 1925, pmw=0.79, fam=0.24, mem=0.93),
        _work("peter_grimes", "opera", "Peter Grimes", "Benjamin Britten", 1945, pmw=0.88, fam=0.27, mem=0.90),
        _work("akhnaten", "opera", "Akhnaten", "Philip Glass", 1984, pmw=0.72, fam=0.22, mem=0.92),
        _work("new_world_symphony", "symphony", "New World Symphony", "Antonin Dvorak", 1893, pmw=2.7, fam=0.66, mem=0.73),
        _work("symphonie_fantastique", "symphony", "Symphonie Fantastique", "Hector Berlioz", 1830, pmw=1.6, fam=0.45, mem=0.87),
        _work("eroica", "symphony", "Eroica Symphony", "Beethoven", 1804, pmw=1.9, fam=0.52, mem=0.81),
        _work("jupiter_symphony", "symphony", "Jupiter Symphony", "Mozart", 1788, pmw=1.3, fam=0.39, mem=0.86),
        _work("unfinished_symphony", "symphony", "Unfinished Symphony", "Franz Schubert", 1822, pmw=1.7, fam=0.48, mem=0.82),
        _work("turangalila", "symphony", "Turangalila-Symphonie", "Olivier Messiaen", 1948, pmw=0.31, fam=0.10, mem=0.96),
        _work("rite_of_spring", "ballet", "The Rite of Spring", "Igor Stravinsky", 1913, pmw=3.1, fam=0.68, mem=0.76),
        _work("firebird", "ballet", "The Firebird", "Igor Stravinsky", 1910, pmw=2.1, fam=0.55, mem=0.79),
        _work("daphnis_et_chloe", "ballet", "Daphnis et Chloe", "Maurice Ravel", 1912, pmw=0.78, fam=0.23, mem=0.92),
        _work("bolero_ravel", "orchestral", "Bolero", "Maurice Ravel", 1928, pmw=3.4, fam=0.74, mem=0.61),
        _work("scheherazade_suite", "orchestral", "Scheherazade", "Nikolai Rimsky-Korsakov", 1888, pmw=1.9, fam=0.51, mem=0.85),
        _work("pictures_at_exhibition", "orchestral", "Pictures at an Exhibition", "Modest Mussorgsky", 1874, pmw=2.2, fam=0.56, mem=0.82),
        _work("planets_suite", "orchestral", "The Planets", "Gustav Holst", 1918, pmw=3.1, fam=0.69, mem=0.72),
    ]
