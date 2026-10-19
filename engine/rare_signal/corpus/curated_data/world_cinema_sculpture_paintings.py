"""Curated world cinema landmarks, sculptures, paintings, and architectural artifacts."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _art_item(
    cid: str,
    etype: str,
    name: str,
    creator: str,
    year: int,
    country: str,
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
        canonical_id=f"art_work:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts", "Literature & Mythology"),
        aliases=tuple(recs),
        attributes={"creator": creator.lower(), "year": year, "country": country.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="wikidata-cc0-snapshot-2026:artwork",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_world_cinema_sculpture_paintings_entities() -> list[CanonicalEntity]:
    """Return curated paintings, sculptures, and landmark world cinema works."""
    return [
        _art_item("arnolfini", "painting", "The Arnolfini Portrait", "Jan van Eyck", 1434, "Netherlands", pmw=1.8, fam=0.45, mem=0.87),
        _art_item("las_meninas", "painting", "Las Meninas", "Diego Velazquez", 1656, "Spain", pmw=2.1, fam=0.49, mem=0.86),
        _art_item("night_watch", "painting", "The Night Watch", "Rembrandt", 1642, "Netherlands", pmw=2.9, fam=0.61, mem=0.73),
        _art_item("guernica", "painting", "Guernica", "Pablo Picasso", 1937, "Spain", pmw=4.6, fam=0.74, mem=0.62),
        _art_item("wanderer_fog", "painting", "Wanderer above the Sea of Fog", "Caspar David Friedrich", 1818, "Germany", pmw=1.6, fam=0.43, mem=0.88),
        _art_item("raft_medusa", "painting", "The Raft of the Medusa", "Theodore Gericault", 1819, "France", pmw=1.4, fam=0.39, mem=0.89),
        _art_item("garden_delights", "painting", "The Garden of Earthly Delights", "Hieronymus Bosch", 1510, "Netherlands", pmw=2.3, fam=0.56, mem=0.84),
        _art_item("great_wave", "painting", "The Great Wave off Kanagawa", "Hokusai", 1831, "Japan", pmw=5.1, fam=0.79, mem=0.51),
        _art_item("ambassadors", "painting", "The Ambassadors", "Hans Holbein", 1533, "England", pmw=1.5, fam=0.41, mem=0.87),
        _art_item("winged_victory", "sculpture", "Winged Victory of Samothrace", "Unknown", -190, "Greece", pmw=2.4, fam=0.58, mem=0.79, aliases=("Nike of Samothrace",)),
        _art_item("laocoon", "sculpture", "Laocoon and His Sons", "Agesander", -40, "Italy", pmw=1.2, fam=0.35, mem=0.90, aliases=("Laocoön and His Sons",)),
        _art_item("thinker", "sculpture", "The Thinker", "Auguste Rodin", 1904, "France", pmw=6.8, fam=0.84, mem=0.39),
        _art_item("terracotta_army", "sculpture", "Terracotta Army", "Qin Shi Huang", -210, "China", pmw=4.7, fam=0.78, mem=0.53),
        _art_item("olmec_heads", "sculpture", "Olmec Colossal Heads", "Olmec", -900, "Mexico", pmw=0.92, fam=0.27, mem=0.91),
        _art_item("bicycle_thieves", "film", "Bicycle Thieves", "Vittorio De Sica", 1948, "Italy", pmw=2.1, fam=0.48, mem=0.84, aliases=("Ladri di biciclette",)),
        _art_item("pather_panchali", "film", "Pather Panchali", "Satyajit Ray", 1955, "India", pmw=1.3, fam=0.34, mem=0.91),
        _art_item("tokyo_story", "film", "Tokyo Story", "Yasujiro Ozu", 1953, "Japan", pmw=2.4, fam=0.51, mem=0.85),
        _art_item("rashomon", "film", "Rashomon", "Akira Kurosawa", 1950, "Japan", pmw=3.2, fam=0.63, mem=0.79),
        _art_item("seven_samurai", "film", "Seven Samurai", "Akira Kurosawa", 1954, "Japan", pmw=5.8, fam=0.79, mem=0.48),
        _art_item("metropolis_1927", "film", "Metropolis", "Fritz Lang", 1927, "Germany", pmw=6.4, fam=0.77, mem=0.52),
        _art_item("battleship_potemkin", "film", "Battleship Potemkin", "Sergei Eisenstein", 1925, "USSR", pmw=2.7, fam=0.56, mem=0.81),
        _art_item("persona_1966", "film", "Persona", "Ingmar Bergman", 1966, "Sweden", pmw=2.2, fam=0.47, mem=0.83),
        _art_item("stalker_1979", "film", "Stalker", "Andrei Tarkovsky", 1979, "USSR", pmw=2.5, fam=0.49, mem=0.86),
        _art_item("cleopatra_1963", "film", "Cleo from 5 to 7", "Agnes Varda", 1962, "France", pmw=1.1, fam=0.29, mem=0.89, aliases=("Cléo de 5 à 7",)),
        _art_item("close_up_1990", "film", "Close-Up", "Abbas Kiarostami", 1990, "Iran", pmw=0.95, fam=0.25, mem=0.91),
        _art_item("in_the_mood", "film", "In the Mood for Love", "Wong Kar-wai", 2000, "Hong Kong", pmw=4.1, fam=0.69, mem=0.71),
        _art_item("touki_bouki", "film", "Touki Bouki", "Djibril Diop Mambety", 1973, "Senegal", pmw=0.41, fam=0.12, mem=0.96),
        _art_item("jeanne_dielman", "film", "Jeanne Dielman", "Chantal Akerman", 1975, "Belgium", pmw=1.4, fam=0.33, mem=0.92),
        _art_item("spirited_away", "film", "Spirited Away", "Hayao Miyazaki", 2001, "Japan", pmw=9.8, fam=0.91, mem=0.29),
        _art_item("parasite_2019", "film", "Parasite", "Bong Joon-ho", 2019, "South Korea", pmw=12.4, fam=0.93, mem=0.24),
    ]
