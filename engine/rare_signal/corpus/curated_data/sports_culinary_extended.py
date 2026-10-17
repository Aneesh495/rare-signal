"""Extended sports, chess openings, board games, culinary items, and currencies."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sc_ext(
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
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=(category,),
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_sports_culinary_extended_entities() -> list[CanonicalEntity]:
    """Return extended chess openings, board/Olympic sports, cheeses, spices, and currencies."""
    sports = [
        _sc_ext("sport", "archery", "sport_or_game", "Sports & Games", "Archery", {"olympic": True}, pmw=14.0, fam=0.92, mem=0.25),
        _sc_ext("sport", "bobsled", "sport_or_game", "Sports & Games", "Bobsled", {"olympic": True}, pmw=5.8, fam=0.79, mem=0.45),
        _sc_ext("sport", "luge", "sport_or_game", "Sports & Games", "Luge", {"olympic": True}, pmw=4.1, fam=0.69, mem=0.58),
        _sc_ext("sport", "pentathlon", "sport_or_game", "Sports & Games", "Modern pentathlon", {"olympic": True}, pmw=3.2, fam=0.56, mem=0.69),
        _sc_ext("sport", "water_polo", "sport_or_game", "Sports & Games", "Water polo", {"olympic": True}, pmw=9.4, fam=0.86, mem=0.35),
        _sc_ext("sport", "jai_alai", "sport_or_game", "Sports & Games", "Jai alai", {"olympic": False, "continent": "europe"}, pmw=1.8, fam=0.35, mem=0.88),
        _sc_ext("sport", "buzkashi", "sport_or_game", "Sports & Games", "Buzkashi", {"olympic": False, "continent": "asia"}, pmw=0.9, fam=0.19, mem=0.92),
        _sc_ext("sport", "pelota", "sport_or_game", "Sports & Games", "Basque pelota", {"olympic": False, "continent": "europe"}, pmw=1.1, fam=0.22, mem=0.89),
        _sc_ext("sport", "hnefatafl", "sport_or_game", "Sports & Games", "Hnefatafl", {"board_game": True, "continent": "europe"}, pmw=0.5, fam=0.12, mem=0.94),
        _sc_ext("sport", "senet", "sport_or_game", "Sports & Games", "Senet", {"board_game": True, "continent": "africa"}, pmw=1.3, fam=0.27, mem=0.90),
        _sc_ext("sport", "xiangqi", "sport_or_game", "Sports & Games", "Xiangqi", {"board_game": True, "continent": "asia"}, pmw=1.7, fam=0.31, mem=0.86),
        _sc_ext("sport", "carrom", "sport_or_game", "Sports & Games", "Carrom", {"board_game": True, "continent": "asia"}, pmw=2.1, fam=0.39, mem=0.82),
        _sc_ext("chess", "queens_gambit", "chess_opening", "Sports & Games", "Queen's Gambit", {"first_move": "d4"}, pmw=6.8, fam=0.77, mem=0.49),
        _sc_ext("chess", "kings_indian", "chess_opening", "Sports & Games", "King's Indian Defense", {"first_move": "d4"}, pmw=2.4, fam=0.41, mem=0.81),
        _sc_ext("chess", "french_defense", "chess_opening", "Sports & Games", "French Defense", {"first_move": "e4"}, pmw=3.2, fam=0.49, mem=0.73),
        _sc_ext("chess", "scandinavian", "chess_opening", "Sports & Games", "Scandinavian Defense", {"first_move": "e4"}, pmw=1.8, fam=0.33, mem=0.83),
        _sc_ext("chess", "catalan", "chess_opening", "Sports & Games", "Catalan Opening", {"first_move": "d4"}, pmw=1.4, fam=0.26, mem=0.87),
        _sc_ext("chess", "bongcloud", "chess_opening", "Sports & Games", "Grunfeld Defense", {"first_move": "d4"}, pmw=1.1, fam=0.21, mem=0.90),
    ]

    culinary = [
        _sc_ext("food", "gorgonzola", "food_item", "Food & Culinary", "Gorgonzola", {"kind": "cheese", "continent": "europe"}, pmw=3.8, fam=0.69, mem=0.55),
        _sc_ext("food", "pecorino", "food_item", "Food & Culinary", "Pecorino", {"kind": "cheese", "continent": "europe"}, pmw=3.4, fam=0.62, mem=0.63),
        _sc_ext("food", "stilton", "food_item", "Food & Culinary", "Stilton", {"kind": "cheese", "continent": "europe"}, pmw=2.6, fam=0.52, mem=0.71),
        _sc_ext("food", "taleggio", "food_item", "Food & Culinary", "Taleggio", {"kind": "cheese", "continent": "europe"}, pmw=1.1, fam=0.24, mem=0.89),
        _sc_ext("food", "epoisses", "food_item", "Food & Culinary", "Epoisses", {"kind": "cheese", "continent": "europe"}, pmw=0.8, fam=0.18, mem=0.92),
        _sc_ext("food", "turmeric", "food_item", "Food & Culinary", "Turmeric", {"kind": "spice", "continent": "asia"}, pmw=11.0, fam=0.88, mem=0.33),
        _sc_ext("food", "coriander", "food_item", "Food & Culinary", "Coriander", {"kind": "spice", "continent": "asia"}, pmw=6.8, fam=0.77, mem=0.49),
        _sc_ext("food", "star_anise", "food_item", "Food & Culinary", "Star anise", {"kind": "spice", "continent": "asia"}, pmw=2.9, fam=0.54, mem=0.70),
        _sc_ext("food", "zaatar", "food_item", "Food & Culinary", "Za'atar", {"kind": "spice", "continent": "asia"}, pmw=1.9, fam=0.39, mem=0.83),
        _sc_ext("food", "berbere", "food_item", "Food & Culinary", "Berbere", {"kind": "spice", "continent": "africa"}, pmw=1.1, fam=0.23, mem=0.90),
        _sc_ext("food", "pappardelle", "food_item", "Food & Culinary", "Pappardelle", {"kind": "pasta", "continent": "europe"}, pmw=2.4, fam=0.49, mem=0.74),
        _sc_ext("food", "rigatoni", "food_item", "Food & Culinary", "Rigatoni", {"kind": "pasta", "continent": "europe"}, pmw=4.9, fam=0.74, mem=0.49),
        _sc_ext("food", "gemelli", "food_item", "Food & Culinary", "Gemelli", {"kind": "pasta", "continent": "europe"}, pmw=1.5, fam=0.33, mem=0.84),
    ]

    currencies = [
        _sc_ext("curr", "baht", "currency", "Geography", "Baht", {"country": "thailand", "continent": "asia"}, pmw=5.8, fam=0.68, mem=0.58),
        _sc_ext("curr", "ringgit", "currency", "Geography", "Ringgit", {"country": "malaysia", "continent": "asia"}, pmw=3.2, fam=0.49, mem=0.74),
        _sc_ext("curr", "dirham", "currency", "Geography", "Dirham", {"country": "morocco", "continent": "africa"}, pmw=6.1, fam=0.69, mem=0.56),
        _sc_ext("curr", "birr", "currency", "Geography", "Birr", {"country": "ethiopia", "continent": "africa"}, pmw=1.9, fam=0.33, mem=0.85),
        _sc_ext("curr", "cedi", "currency", "Geography", "Cedi", {"country": "ghana", "continent": "africa"}, pmw=1.3, fam=0.24, mem=0.89),
        _sc_ext("curr", "somoni", "currency", "Geography", "Somoni", {"country": "tajikistan", "continent": "asia"}, pmw=0.6, fam=0.14, mem=0.94),
        _sc_ext("curr", "dram", "currency", "Geography", "Dram", {"country": "armenia", "continent": "asia"}, pmw=2.1, fam=0.34, mem=0.82),
        _sc_ext("curr", "lari", "currency", "Geography", "Lari", {"country": "georgia", "continent": "asia"}, pmw=1.8, fam=0.31, mem=0.84),
        _sc_ext("curr", "guarani", "currency", "Geography", "Guarani", {"country": "paraguay", "continent": "south america"}, pmw=1.2, fam=0.22, mem=0.90),
        _sc_ext("curr", "sol", "currency", "Geography", "Sol", {"country": "peru", "continent": "south america"}, pmw=4.4, fam=0.52, mem=0.71),
    ]

    return sports + culinary + currencies
