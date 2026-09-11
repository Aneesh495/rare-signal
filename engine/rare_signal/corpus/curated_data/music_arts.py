"""Curated music, fine arts, architecture, and world landmarks registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _art(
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
        type_rarity=0.37,
        source_ref="wikidata-cc0-snapshot-2026:music_arts_arch",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_music_arts_architecture_entities() -> list[CanonicalEntity]:
    """Return musical instruments, composers, artists, architectural styles, and landmarks."""
    instruments = [
        _art("inst", "piano", "musical_instrument", "Music & Arts", "Piano", {"family": "keyboard"}, pmw=54.0, fam=0.98, mem=0.12),
        _art("inst", "violin", "musical_instrument", "Music & Arts", "Violin", {"family": "string"}, pmw=36.0, fam=0.96, mem=0.16),
        _art("inst", "oboe", "musical_instrument", "Music & Arts", "Oboe", {"family": "woodwind"}, pmw=6.2, fam=0.69, mem=0.58),
        _art("inst", "bassoon", "musical_instrument", "Music & Arts", "Bassoon", {"family": "woodwind"}, pmw=4.4, fam=0.6, mem=0.68),
        _art("inst", "theremin", "musical_instrument", "Music & Arts", "Theremin", {"family": "electronic"}, pmw=3.2, fam=0.49, mem=0.86, year=1920),
        _art("inst", "harpsichord", "musical_instrument", "Music & Arts", "Harpsichord", {"family": "keyboard"}, pmw=4.9, fam=0.62, mem=0.67),
        _art("inst", "marimba", "musical_instrument", "Music & Arts", "Marimba", {"family": "percussion"}, pmw=3.1, fam=0.51, mem=0.75),
        _art("inst", "glockenspiel", "musical_instrument", "Music & Arts", "Glockenspiel", {"family": "percussion"}, pmw=2.3, fam=0.46, mem=0.82),
        _art("inst", "hurdy_gurdy", "musical_instrument", "Music & Arts", "Hurdy-gurdy", {"family": "string"}, pmw=1.4, fam=0.31, mem=0.91),
        _art("inst", "sitar", "musical_instrument", "Music & Arts", "Sitar", {"family": "string"}, pmw=5.8, fam=0.66, mem=0.61),
        _art("inst", "koto", "musical_instrument", "Music & Arts", "Koto", {"family": "string"}, pmw=2.1, fam=0.36, mem=0.84),
        _art("inst", "dulcimer", "musical_instrument", "Music & Arts", "Dulcimer", {"family": "string"}, pmw=1.9, fam=0.34, mem=0.85),
        _art("inst", "cornet", "musical_instrument", "Music & Arts", "Cornet", {"family": "brass"}, pmw=2.7, fam=0.43, mem=0.76),
        _art("inst", "euphonium", "musical_instrument", "Music & Arts", "Euphonium", {"family": "brass"}, pmw=1.8, fam=0.33, mem=0.88),
        _art("inst", "celesta", "musical_instrument", "Music & Arts", "Celesta", {"family": "keyboard"}, pmw=1.1, fam=0.22, mem=0.92, year=1886),
        _art("inst", "duduk", "musical_instrument", "Music & Arts", "Duduk", {"family": "woodwind"}, pmw=0.9, fam=0.19, mem=0.93),
    ]

    composers = [
        _art("comp", "mozart", "composer", "Music & Arts", "Wolfgang Amadeus Mozart", {"era": "classical"}, pmw=38.0, fam=0.98, mem=0.12, year=1756, aliases=("Mozart",)),
        _art("comp", "beethoven", "composer", "Music & Arts", "Ludwig van Beethoven", {"era": "romantic"}, pmw=41.0, fam=0.98, mem=0.12, year=1770, aliases=("Beethoven",)),
        _art("comp", "bach", "composer", "Music & Arts", "Johann Sebastian Bach", {"era": "baroque"}, pmw=36.0, fam=0.97, mem=0.14, year=1685, aliases=("Bach",)),
        _art("comp", "hildegard", "composer", "Music & Arts", "Hildegard of Bingen", {"era": "medieval"}, pmw=2.8, fam=0.43, mem=0.86, year=1098),
        _art("comp", "satie", "composer", "Music & Arts", "Erik Satie", {"era": "modern"}, pmw=4.3, fam=0.54, mem=0.76, year=1866),
        _art("comp", "messiaen", "composer", "Music & Arts", "Olivier Messiaen", {"era": "modern"}, pmw=2.1, fam=0.34, mem=0.87, year=1908),
        _art("comp", "purcell", "composer", "Music & Arts", "Henry Purcell", {"era": "baroque"}, pmw=3.9, fam=0.49, mem=0.75, year=1659),
    ]

    artists = [
        _art("artist", "da_vinci", "artist", "Music & Arts", "Leonardo da Vinci", {"movement": "renaissance"}, pmw=44.0, fam=0.99, mem=0.1, year=1452),
        _art("artist", "vermeer", "artist", "Music & Arts", "Johannes Vermeer", {"movement": "baroque"}, pmw=9.8, fam=0.79, mem=0.46, year=1632),
        _art("artist", "artemisia", "artist", "Music & Arts", "Artemisia Gentileschi", {"movement": "baroque"}, pmw=2.7, fam=0.42, mem=0.86, year=1593),
        _art("artist", "hilma_af_klint", "artist", "Music & Arts", "Hilma af Klint", {"movement": "abstract"}, pmw=2.4, fam=0.38, mem=0.89, year=1862),
        _art("artist", "kandinsky", "artist", "Music & Arts", "Wassily Kandinsky", {"movement": "abstract"}, pmw=7.6, fam=0.71, mem=0.56, year=1866),
    ]

    landmarks = [
        _art("landmark", "colosseum", "landmark", "Architecture & Landmarks", "Colosseum", {"continent": "europe", "country": "italy"}, pmw=24.0, fam=0.96, mem=0.16, year=80),
        _art("landmark", "petra", "landmark", "Architecture & Landmarks", "Petra", {"continent": "asia", "country": "jordan"}, pmw=11.0, fam=0.8, mem=0.47, year=-300),
        _art("landmark", "angkor_wat", "landmark", "Architecture & Landmarks", "Angkor Wat", {"continent": "asia", "country": "cambodia"}, pmw=9.2, fam=0.76, mem=0.52, year=1150),
        _art("landmark", "hagia_sophia", "landmark", "Architecture & Landmarks", "Hagia Sophia", {"continent": "europe", "country": "turkey"}, pmw=8.8, fam=0.74, mem=0.55, year=537),
        _art("landmark", "sagrada_familia", "landmark", "Architecture & Landmarks", "Sagrada Familia", {"continent": "europe", "country": "spain"}, pmw=7.9, fam=0.71, mem=0.57, year=1882),
        _art("landmark", "lalibela", "landmark", "Architecture & Landmarks", "Lalibela", {"continent": "africa", "country": "ethiopia"}, pmw=1.4, fam=0.25, mem=0.91, year=1200),
        _art("landmark", "nan_madol", "landmark", "Architecture & Landmarks", "Nan Madol", {"continent": "oceania", "country": "micronesia"}, pmw=0.6, fam=0.13, mem=0.95, year=1200),
        _art("landmark", "chand_baori", "landmark", "Architecture & Landmarks", "Chand Baori", {"continent": "asia", "country": "india"}, pmw=0.9, fam=0.18, mem=0.92, year=800),
        _art("landmark", "sigiriya", "landmark", "Architecture & Landmarks", "Sigiriya", {"continent": "asia", "country": "sri lanka"}, pmw=1.7, fam=0.31, mem=0.87, year=480),
        _art("landmark", "borobudur", "landmark", "Architecture & Landmarks", "Borobudur", {"continent": "asia", "country": "indonesia"}, pmw=2.9, fam=0.45, mem=0.81, year=800),
        _art("style", "brutalism", "architectural_style", "Architecture & Landmarks", "Brutalism", {"century": 20}, pmw=6.1, fam=0.65, mem=0.62, year=1950),
        _art("style", "art_nouveau", "architectural_style", "Architecture & Landmarks", "Art Nouveau", {"century": 19}, pmw=8.9, fam=0.74, mem=0.51, year=1890),
        _art("style", "mud_brick", "architectural_style", "Architecture & Landmarks", "Sudano-Sahelian", {"century": 14}, pmw=0.5, fam=0.12, mem=0.92, year=1325),
        _art("style", "manueline", "architectural_style", "Architecture & Landmarks", "Manueline", {"century": 16}, pmw=0.7, fam=0.15, mem=0.93, year=1500),
    ]

    return instruments + composers + artists + landmarks
