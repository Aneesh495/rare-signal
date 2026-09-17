"""Extended curated registries: Nobel laureates, seas/oceans, musical works, and dance forms."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _reg(
    prefix: str,
    cid: str,
    etype: str,
    category: str,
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
        categories=(category,),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.42,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_world_registries_entities() -> list[CanonicalEntity]:
    """Return Nobel laureates, seas/oceans, musical works, and traditional dance forms."""
    laureates = [
        _reg("nobel", "marie_curie", "nobel_laureate", "Science & Chemistry", "Marie Curie", {"field": "physics_chemistry", "continent": "europe"}, pmw=16.0, fam=0.96, mem=0.14, year=1903),
        _reg("nobel", "albert_einstein", "nobel_laureate", "Science & Chemistry", "Albert Einstein", {"field": "physics", "continent": "europe"}, pmw=48.0, fam=0.99, mem=0.08, year=1921),
        _reg("nobel", "richard_feynman", "nobel_laureate", "Science & Chemistry", "Richard Feynman", {"field": "physics", "continent": "north america"}, pmw=11.0, fam=0.81, mem=0.42, year=1965),
        _reg("nobel", "rosalind_franklin_note", "scientist_or_mathematician", "Biology & Nature", "Rosalind Franklin", {"field": "chemistry", "continent": "europe"}, pmw=7.4, fam=0.77, mem=0.49, year=1953),
        _reg("nobel", "barbara_mcclintock", "nobel_laureate", "Biology & Nature", "Barbara McClintock", {"field": "medicine", "continent": "north america"}, pmw=2.1, fam=0.38, mem=0.84, year=1983),
        _reg("nobel", "subrahmanyan_chandrasekhar", "nobel_laureate", "Astronomy & Space", "Subrahmanyan Chandrasekhar", {"field": "physics", "continent": "asia"}, pmw=1.8, fam=0.33, mem=0.88, year=1983, aliases=("Chandrasekhar",)),
        _reg("nobel", "maria_goeppert_mayer", "nobel_laureate", "Science & Chemistry", "Maria Goeppert Mayer", {"field": "physics", "continent": "europe"}, pmw=1.2, fam=0.24, mem=0.89, year=1963),
        _reg("nobel", "tu_youyou", "nobel_laureate", "Biology & Nature", "Tu Youyou", {"field": "medicine", "continent": "asia"}, pmw=2.4, fam=0.42, mem=0.86, year=2015),
        _reg("nobel", "hideki_yukawa", "nobel_laureate", "Science & Chemistry", "Hideki Yukawa", {"field": "physics", "continent": "asia"}, pmw=1.5, fam=0.27, mem=0.85, year=1949),
        _reg("nobel", "abdus_salam", "nobel_laureate", "Science & Chemistry", "Abdus Salam", {"field": "physics", "continent": "asia"}, pmw=1.9, fam=0.32, mem=0.84, year=1979),
        _reg("nobel", "katalin_kariko", "nobel_laureate", "Biology & Nature", "Katalin Kariko", {"field": "medicine", "continent": "europe"}, pmw=3.2, fam=0.49, mem=0.77, year=2023),
        _reg("nobel", "toni_morrison", "nobel_laureate", "Literature & Mythology", "Toni Morrison", {"field": "literature", "continent": "north america"}, pmw=14.0, fam=0.86, mem=0.34, year=1993),
        _reg("nobel", "kazuo_ishiguro", "nobel_laureate", "Literature & Mythology", "Kazuo Ishiguro", {"field": "literature", "continent": "asia"}, pmw=6.2, fam=0.68, mem=0.61, year=2017),
        _reg("nobel", "wislawa_szymborska", "nobel_laureate", "Literature & Mythology", "Wislawa Szymborska", {"field": "literature", "continent": "europe"}, pmw=1.1, fam=0.22, mem=0.91, year=1996),
    ]

    seas = [
        _reg("sea", "atlantic_ocean", "sea_or_ocean", "Geography", "Atlantic Ocean", {"ocean": True}, pmw=42.0, fam=0.98, mem=0.12),
        _reg("sea", "pacific_ocean", "sea_or_ocean", "Geography", "Pacific Ocean", {"ocean": True}, pmw=46.0, fam=0.98, mem=0.12),
        _reg("sea", "indian_ocean", "sea_or_ocean", "Geography", "Indian Ocean", {"ocean": True}, pmw=24.0, fam=0.95, mem=0.19),
        _reg("sea", "arctic_ocean", "sea_or_ocean", "Geography", "Arctic Ocean", {"ocean": True}, pmw=14.0, fam=0.90, mem=0.28),
        _reg("sea", "southern_ocean", "sea_or_ocean", "Geography", "Southern Ocean", {"ocean": True}, pmw=7.5, fam=0.73, mem=0.53),
        _reg("sea", "sargasso_sea", "sea_or_ocean", "Geography", "Sargasso Sea", {"ocean": False}, pmw=1.4, fam=0.29, mem=0.90),
        _reg("sea", "weddell_sea", "sea_or_ocean", "Geography", "Weddell Sea", {"ocean": False}, pmw=1.1, fam=0.24, mem=0.88),
        _reg("sea", "kara_sea", "sea_or_ocean", "Geography", "Kara Sea", {"ocean": False}, pmw=0.8, fam=0.18, mem=0.91),
        _reg("sea", "adriatic_sea", "sea_or_ocean", "Geography", "Adriatic Sea", {"ocean": False}, pmw=6.4, fam=0.68, mem=0.56),
        _reg("sea", "andaman_sea", "sea_or_ocean", "Geography", "Andaman Sea", {"ocean": False}, pmw=2.1, fam=0.38, mem=0.79),
        _reg("sea", "aral_sea", "sea_or_ocean", "Geography", "Aral Sea", {"ocean": False}, pmw=3.2, fam=0.49, mem=0.74),
        _reg("sea", "tasman_sea", "sea_or_ocean", "Geography", "Tasman Sea", {"ocean": False}, pmw=3.5, fam=0.52, mem=0.71),
    ]

    music_works_dances = [
        _reg("mwork", "carmen", "musical_work", "Music & Arts", "Carmen", {"kind": "opera", "creator": "georges bizet"}, pmw=11.0, fam=0.86, mem=0.38, year=1875),
        _reg("mwork", "magic_flute", "musical_work", "Music & Arts", "The Magic Flute", {"kind": "opera", "creator": "mozart"}, pmw=7.8, fam=0.81, mem=0.44, year=1791),
        _reg("mwork", "turandot", "musical_work", "Music & Arts", "Turandot", {"kind": "opera", "creator": "giacomo puccini"}, pmw=3.4, fam=0.54, mem=0.72, year=1926),
        _reg("mwork", "l_orfeo", "musical_work", "Music & Arts", "L'Orfeo", {"kind": "opera", "creator": "claudio monteverdi"}, pmw=1.2, fam=0.25, mem=0.90, year=1607),
        _reg("mwork", "eroica", "musical_work", "Music & Arts", "Eroica Symphony", {"kind": "symphony", "creator": "beethoven"}, pmw=2.9, fam=0.49, mem=0.76, year=1804),
        _reg("mwork", "new_world", "musical_work", "Music & Arts", "New World Symphony", {"kind": "symphony", "creator": "antonin dvorak"}, pmw=4.1, fam=0.61, mem=0.65, year=1893),
        _reg("dance", "flamenco", "dance_form", "Music & Arts", "Flamenco", {"continent": "europe"}, pmw=9.2, fam=0.85, mem=0.40),
        _reg("dance", "tarantella", "dance_form", "Music & Arts", "Tarantella", {"continent": "europe"}, pmw=1.9, fam=0.36, mem=0.85),
        _reg("dance", "kathakali", "dance_form", "Music & Arts", "Kathakali", {"continent": "asia"}, pmw=1.2, fam=0.24, mem=0.90),
        _reg("dance", "capoeira", "dance_form", "Music & Arts", "Capoeira", {"continent": "south america"}, pmw=4.8, fam=0.63, mem=0.68),
        _reg("dance", "mazurka", "dance_form", "Music & Arts", "Mazurka", {"continent": "europe"}, pmw=1.6, fam=0.32, mem=0.84),
        _reg("dance", "pavane", "dance_form", "Music & Arts", "Pavane", {"continent": "europe"}, pmw=0.9, fam=0.19, mem=0.91),
    ]

    return laureates + seas + music_works_dances
