"""Extended arts, humanities, world mythologies, architecture, and historical inventions."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ah(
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
        type_rarity=0.40,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_arts_humanities_extended_entities() -> list[CanonicalEntity]:
    """Return extended mythological figures, literary classics, instruments, and monuments."""
    myths = [
        _ah("deity", "quetzalcoatl", "mythological_figure", "Literature & Mythology", "Quetzalcoatl", {"pantheon": "mesoamerican", "domain": "wind"}, pmw=3.2, fam=0.52, mem=0.79),
        _ah("deity", "tezcatlipoca", "mythological_figure", "Literature & Mythology", "Tezcatlipoca", {"pantheon": "mesoamerican", "domain": "night"}, pmw=0.6, fam=0.14, mem=0.92),
        _ah("deity", "ishtar", "mythological_figure", "Literature & Mythology", "Ishtar", {"pantheon": "mesopotamian", "domain": "love"}, pmw=3.5, fam=0.51, mem=0.77),
        _ah("deity", "enki", "mythological_figure", "Literature & Mythology", "Enki", {"pantheon": "mesopotamian", "domain": "water"}, pmw=1.8, fam=0.31, mem=0.86),
        _ah("deity", "marduk", "mythological_figure", "Literature & Mythology", "Marduk", {"pantheon": "mesopotamian", "domain": "patron"}, pmw=2.4, fam=0.38, mem=0.83),
        _ah("deity", "brigid", "mythological_figure", "Literature & Mythology", "Brigid", {"pantheon": "celtic", "domain": "craft"}, pmw=2.1, fam=0.36, mem=0.81),
        _ah("deity", "lugh", "mythological_figure", "Literature & Mythology", "Lugh", {"pantheon": "celtic", "domain": "light"}, pmw=1.3, fam=0.24, mem=0.88),
        _ah("deity", "amaterasu", "mythological_figure", "Literature & Mythology", "Amaterasu", {"pantheon": "japanese", "domain": "sun"}, pmw=3.8, fam=0.55, mem=0.76),
        _ah("deity", "susanoo", "mythological_figure", "Literature & Mythology", "Susanoo", {"pantheon": "japanese", "domain": "storms"}, pmw=1.9, fam=0.33, mem=0.84),
        _ah("deity", "saraswati", "mythological_figure", "Literature & Mythology", "Saraswati", {"pantheon": "hindu", "domain": "knowledge"}, pmw=4.1, fam=0.58, mem=0.72),
    ]

    books = [
        _ah("work", "tale_of_genji", "literary_work", "Literature & Mythology", "The Tale of Genji", {"creator": "murasaki shikibu", "genre": "novel"}, pmw=3.4, fam=0.54, mem=0.79, year=1008),
        _ah("work", "gilgamesh", "literary_work", "Literature & Mythology", "Epic of Gilgamesh", {"creator": "unknown", "genre": "epic"}, pmw=6.8, fam=0.76, mem=0.56, year=-2100),
        _ah("work", "kalevala", "literary_work", "Literature & Mythology", "Kalevala", {"creator": "elias lonnrot", "genre": "epic"}, pmw=1.4, fam=0.27, mem=0.89, year=1835),
        _ah("work", "popol_vuh", "literary_work", "Literature & Mythology", "Popol Vuh", {"creator": "unknown", "genre": "epic"}, pmw=1.7, fam=0.30, mem=0.88, year=1550),
        _ah("work", "pedantic_ulysses", "literary_work", "Literature & Mythology", "Ulysses", {"creator": "james joyce", "genre": "novel"}, pmw=19.0, fam=0.88, mem=0.32, year=1922),
        _ah("work", "pedro_paramo", "literary_work", "Literature & Mythology", "Pedro Paramo", {"creator": "juan rulfo", "genre": "novel"}, pmw=1.2, fam=0.23, mem=0.90, year=1955),
    ]

    instruments_landmarks = [
        _ah("inst", "balalaika", "musical_instrument", "Music & Arts", "Balalaika", {"family": "string"}, pmw=2.4, fam=0.45, mem=0.82),
        _ah("inst", "didgeridoo", "musical_instrument", "Music & Arts", "Didgeridoo", {"family": "wind"}, pmw=5.1, fam=0.74, mem=0.58),
        _ah("inst", "kalimba", "musical_instrument", "Music & Arts", "Kalimba", {"family": "percussion"}, pmw=2.2, fam=0.41, mem=0.83),
        _ah("inst", "oud", "musical_instrument", "Music & Arts", "Oud", {"family": "string"}, pmw=2.6, fam=0.43, mem=0.85),
        _ah("inst", "bagpipes", "musical_instrument", "Music & Arts", "Bagpipes", {"family": "woodwind"}, pmw=12.0, fam=0.92, mem=0.26),
        _ah("inst", "accordion", "musical_instrument", "Music & Arts", "Accordion", {"family": "keyboard"}, pmw=14.0, fam=0.93, mem=0.24),
        _ah("inst", "bandoneon", "musical_instrument", "Music & Arts", "Bandoneon", {"family": "keyboard"}, pmw=0.9, fam=0.19, mem=0.91),
        _ah("inst", "glas_harmonica", "musical_instrument", "Music & Arts", "Glass harmonica", {"family": "percussion"}, pmw=1.1, fam=0.22, mem=0.92, year=1761),
        _ah("landmark", "machu_picchu", "landmark", "Architecture & Landmarks", "Machu Picchu", {"continent": "south america", "country": "peru"}, pmw=19.0, fam=0.95, mem=0.19, year=1450),
        _ah("landmark", "alhambra", "landmark", "Architecture & Landmarks", "Alhambra", {"continent": "europe", "country": "spain"}, pmw=8.4, fam=0.77, mem=0.51, year=1238),
        _ah("landmark", "newgrange", "landmark", "Architecture & Landmarks", "Newgrange", {"continent": "europe", "country": "ireland"}, pmw=2.1, fam=0.38, mem=0.85, year=-3200),
        _ah("landmark", "chichen_itza", "landmark", "Architecture & Landmarks", "Chichen Itza", {"continent": "north america", "country": "mexico"}, pmw=9.8, fam=0.83, mem=0.43, year=600),
        _ah("landmark", "teotihuacan", "landmark", "Architecture & Landmarks", "Teotihuacan", {"continent": "north america", "country": "mexico"}, pmw=4.9, fam=0.61, mem=0.70, year=100),
        _ah("landmark", "great_zimbabwe", "landmark", "Architecture & Landmarks", "Great Zimbabwe", {"continent": "africa", "country": "zimbabwe"}, pmw=2.4, fam=0.41, mem=0.86, year=1100),
        _ah("landmark", "skara_brae", "landmark", "Architecture & Landmarks", "Skara Brae", {"continent": "europe", "country": "united kingdom"}, pmw=1.8, fam=0.34, mem=0.89, year=-3180),
        _ah("landmark", "gobekli_tepe", "landmark", "Architecture & Landmarks", "Gobekli Tepe", {"continent": "asia", "country": "turkey"}, pmw=3.2, fam=0.49, mem=0.83, year=-9500),
    ]

    return myths + books + instruments_landmarks
