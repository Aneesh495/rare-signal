"""Curated jazz, folk, Afro-Latin, classical modernist, and electronic musical traditions."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _mg(
    cid: str,
    etype: str,
    name: str,
    origin: str,
    era_year: int,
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
        canonical_id=f"music_genre:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts",),
        aliases=tuple(recs),
        attributes={"origin": origin.lower(), "era_year": era_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="musicbrainz-2026:genres",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_music_jazz_folk_electronic_entities() -> list[CanonicalEntity]:
    """Return curated world musical traditions, jazz idioms, and acoustic pioneers."""
    return [
        _mg("bebop", "music_genre", "Bebop", "United States", 1945, pmw=1.8, fam=0.49, mem=0.84, aliases=("Be-bop",)),
        _mg("hard_bop", "music_genre", "Hard Bop", "United States", 1955, pmw=0.9, fam=0.31, mem=0.88),
        _mg("modal_jazz", "music_genre", "Modal Jazz", "United States", 1959, pmw=0.68, fam=0.22, mem=0.91),
        _mg("cool_jazz", "music_genre", "Cool Jazz", "United States", 1949, pmw=0.82, fam=0.27, mem=0.87),
        _mg("free_jazz", "music_genre", "Free Jazz", "United States", 1960, pmw=0.95, fam=0.33, mem=0.89),
        _mg("ragtime", "music_genre", "Ragtime", "United States", 1897, pmw=2.4, fam=0.61, mem=0.79),
        _mg("dixieland", "music_genre", "Dixieland", "United States", 1917, pmw=1.5, fam=0.44, mem=0.85),
        _mg("bossa_nova", "music_genre", "Bossa Nova", "Brazil", 1958, pmw=2.6, fam=0.66, mem=0.78),
        _mg("samba_canaco", "music_genre", "Samba", "Brazil", 1917, pmw=5.1, fam=0.83, mem=0.45),
        _mg("choro", "music_genre", "Choro", "Brazil", 1870, pmw=0.41, fam=0.14, mem=0.94),
        _mg("tropicalia", "music_genre", "Tropicalia", "Brazil", 1968, pmw=0.53, fam=0.18, mem=0.92),
        _mg("tango", "music_genre", "Tango", "Argentina", 1885, pmw=6.2, fam=0.87, mem=0.40),
        _mg("milonga", "music_genre", "Milonga", "Argentina", 1875, pmw=0.49, fam=0.16, mem=0.93),
        _mg("son_cubano", "music_genre", "Son Cubano", "Cuba", 1909, pmw=0.58, fam=0.19, mem=0.91),
        _mg("mambo", "music_genre", "Mambo", "Cuba", 1938, pmw=2.1, fam=0.58, mem=0.82),
        _mg("cha_cha_cha", "music_genre", "Cha-cha-cha", "Cuba", 1953, pmw=1.9, fam=0.52, mem=0.81),
        _mg("calypso", "music_genre", "Calypso", "Trinidad and Tobago", 1912, pmw=2.3, fam=0.60, mem=0.78),
        _mg("soca", "music_genre", "Soca", "Trinidad and Tobago", 1973, pmw=0.87, fam=0.28, mem=0.89),
        _mg("ska", "music_genre", "Ska", "Jamaica", 1959, pmw=2.8, fam=0.69, mem=0.74),
        _mg("rocksteady", "music_genre", "Rocksteady", "Jamaica", 1966, pmw=0.76, fam=0.24, mem=0.90),
        _mg("dub_music", "music_genre", "Dub", "Jamaica", 1969, pmw=2.5, fam=0.63, mem=0.77),
        _mg("highlife", "music_genre", "Highlife", "Ghana", 1920, pmw=0.65, fam=0.21, mem=0.92),
        _mg("afrobeat", "music_genre", "Afrobeat", "Nigeria", 1968, pmw=1.4, fam=0.42, mem=0.86),
        _mg("juju_music", "music_genre", "Juju", "Nigeria", 1929, pmw=0.38, fam=0.12, mem=0.95),
        _mg("mbalax", "music_genre", "Mbalax", "Senegal", 1974, pmw=0.29, fam=0.09, mem=0.96),
        _mg("gnawa", "music_genre", "Gnawa", "Morocco", 1890, pmw=0.46, fam=0.15, mem=0.94),
        _mg("raai_music", "music_genre", "Rai", "Algeria", 1925, pmw=0.52, fam=0.17, mem=0.93),
        _mg("rebetiko", "music_genre", "Rebetiko", "Greece", 1922, pmw=0.37, fam=0.11, mem=0.95),
        _mg("klezmer", "music_genre", "Klezmer", "Eastern Europe", 1850, pmw=1.3, fam=0.39, mem=0.89),
        _mg("polka", "music_genre", "Polka", "Bohemia", 1835, pmw=3.2, fam=0.72, mem=0.69),
        _mg("mazurka", "music_genre", "Mazurka", "Poland", 1750, pmw=0.84, fam=0.26, mem=0.91),
        _mg("gamelan", "music_genre", "Gamelan", "Indonesia", 1400, pmw=1.1, fam=0.34, mem=0.92),
        _mg("carnatic", "music_genre", "Carnatic", "India", 1500, pmw=0.91, fam=0.29, mem=0.91),
        _mg("hindustani", "music_genre", "Hindustani Classical", "India", 1300, pmw=0.88, fam=0.28, mem=0.90),
        _mg("qawwali", "music_genre", "Qawwali", "South Asia", 1290, pmw=0.73, fam=0.23, mem=0.93),
        _mg("gagaku", "music_genre", "Gagaku", "Japan", 701, pmw=0.45, fam=0.14, mem=0.95),
        _mg("pansori", "music_genre", "Pansori", "Korea", 1700, pmw=0.32, fam=0.10, mem=0.96),
        _mg("khoomei", "music_genre", "Khoomei", "Tuva", 1600, pmw=0.24, fam=0.07, mem=0.97, aliases=("Tuvan Throat Singing",)),
        _mg("joik", "music_genre", "Joik", "Sapmi", 1500, pmw=0.31, fam=0.09, mem=0.96, aliases=("Yoik",)),
        _mg("musique_concrete", "music_genre", "Musique Concrete", "France", 1948, pmw=0.59, fam=0.19, mem=0.93),
        _mg("krautrock", "music_genre", "Krautrock", "Germany", 1968, pmw=0.86, fam=0.27, mem=0.90),
        _mg("synthwave", "music_genre", "Synthwave", "France", 2007, pmw=1.6, fam=0.46, mem=0.83),
        _mg("shoegaze", "music_genre", "Shoegaze", "United Kingdom", 1988, pmw=1.2, fam=0.36, mem=0.87),
        _mg("trip_hop", "music_genre", "Trip Hop", "United Kingdom", 1991, pmw=1.4, fam=0.41, mem=0.86),
        _mg("ambient_music", "music_genre", "Ambient", "United Kingdom", 1978, pmw=7.4, fam=0.89, mem=0.35),
        _mg("drum_and_bass", "music_genre", "Drum and Bass", "United Kingdom", 1992, pmw=1.7, fam=0.47, mem=0.82),
        _mg("house_music", "music_genre", "House", "United States", 1984, pmw=9.8, fam=0.93, mem=0.25),
        _mg("detroit_techno", "music_genre", "Detroit Techno", "United States", 1985, pmw=0.67, fam=0.21, mem=0.91),
        _mg("zydeco", "music_genre", "Zydeco", "United States", 1954, pmw=0.79, fam=0.25, mem=0.91),
        _mg("bluegrass", "music_genre", "Bluegrass", "United States", 1945, pmw=3.8, fam=0.76, mem=0.61),
    ]
