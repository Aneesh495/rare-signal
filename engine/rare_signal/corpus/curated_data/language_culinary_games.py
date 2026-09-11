"""Curated languages, culinary items, sports/games, currencies, and computing/math entities."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _misc(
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
        type_rarity=0.41,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_language_culinary_games_math_entities() -> list[CanonicalEntity]:
    """Return entities for Language, Culinary, Sports/Games, and Computing/Mathematics."""
    languages = [
        _misc("lang", "basque", "language", "Language & Linguistics", "Basque", {"isolate": True, "continent": "europe"}, pmw=6.8, fam=0.64, mem=0.74, aliases=("Euskara",)),
        _misc("lang", "georgian", "language", "Language & Linguistics", "Georgian", {"isolate": False, "continent": "asia"}, pmw=9.1, fam=0.66, mem=0.58),
        _misc("lang", "quechua", "language", "Language & Linguistics", "Quechua", {"isolate": False, "continent": "south america"}, pmw=2.4, fam=0.41, mem=0.83),
        _misc("lang", "ainu", "language", "Language & Linguistics", "Ainu", {"isolate": True, "continent": "asia"}, pmw=1.1, fam=0.22, mem=0.91),
        _misc("lang", "burushaski", "language", "Language & Linguistics", "Burushaski", {"isolate": True, "continent": "asia"}, pmw=0.4, fam=0.09, mem=0.95),
        _misc("lang", "amharic", "language", "Language & Linguistics", "Amharic", {"isolate": False, "continent": "africa"}, pmw=2.8, fam=0.42, mem=0.79),
        _misc("lang", "esperanto", "language", "Language & Linguistics", "Esperanto", {"constructed": True, "continent": "europe"}, pmw=6.2, fam=0.69, mem=0.62, year=1887),
        _misc("lang", "maltese", "language", "Language & Linguistics", "Maltese", {"isolate": False, "continent": "europe"}, pmw=3.6, fam=0.48, mem=0.77),
        _misc("lang", "hungarian", "language", "Language & Linguistics", "Hungarian", {"family": "uralic", "continent": "europe"}, pmw=14.0, fam=0.78, mem=0.45),
        _misc("lang", "estonian", "language", "Language & Linguistics", "Estonian", {"family": "uralic", "continent": "europe"}, pmw=5.5, fam=0.57, mem=0.68),
        _misc("lang", "navajo", "language", "Language & Linguistics", "Navajo", {"family": "na-dene", "continent": "north america"}, pmw=7.9, fam=0.71, mem=0.59),
        _misc("script", "hangul", "writing_system", "Language & Linguistics", "Hangul", {"continent": "asia"}, pmw=4.8, fam=0.61, mem=0.73, year=1443),
        _misc("script", "cyrillic", "writing_system", "Language & Linguistics", "Cyrillic", {"continent": "europe"}, pmw=9.4, fam=0.79, mem=0.45, year=893),
        _misc("script", "glagolitic", "writing_system", "Language & Linguistics", "Glagolitic", {"continent": "europe"}, pmw=0.7, fam=0.14, mem=0.94, year=863),
        _misc("script", "tifinagh", "writing_system", "Language & Linguistics", "Tifinagh", {"continent": "africa"}, pmw=0.5, fam=0.11, mem=0.93),
    ]

    culinary = [
        _misc("food", "cheddar", "food_item", "Food & Culinary", "Cheddar", {"kind": "cheese", "continent": "europe"}, pmw=16.0, fam=0.94, mem=0.18),
        _misc("food", "brie", "food_item", "Food & Culinary", "Brie", {"kind": "cheese", "continent": "europe"}, pmw=14.0, fam=0.91, mem=0.25),
        _misc("food", "roquefort", "food_item", "Food & Culinary", "Roquefort", {"kind": "cheese", "continent": "europe"}, pmw=3.1, fam=0.49, mem=0.73),
        _misc("food", "halloumi", "food_item", "Food & Culinary", "Halloumi", {"kind": "cheese", "continent": "europe"}, pmw=3.8, fam=0.56, mem=0.71),
        _misc("food", "brunost", "food_item", "Food & Culinary", "Brunost", {"kind": "cheese", "continent": "europe"}, pmw=0.6, fam=0.13, mem=0.92),
        _misc("food", "saffron", "food_item", "Food & Culinary", "Saffron", {"kind": "spice", "continent": "asia"}, pmw=11.0, fam=0.83, mem=0.43),
        _misc("food", "cardamom", "food_item", "Food & Culinary", "Cardamom", {"kind": "spice", "continent": "asia"}, pmw=6.2, fam=0.68, mem=0.61),
        _misc("food", "sumac", "food_item", "Food & Culinary", "Sumac", {"kind": "spice", "continent": "asia"}, pmw=2.4, fam=0.41, mem=0.8),
        _misc("food", "asafoetida", "food_item", "Food & Culinary", "Asafoetida", {"kind": "spice", "continent": "asia"}, pmw=0.7, fam=0.15, mem=0.94),
        _misc("food", "orzo", "food_item", "Food & Culinary", "Orzo", {"kind": "pasta", "continent": "europe"}, pmw=4.3, fam=0.59, mem=0.69),
        _misc("food", "orecchiette", "food_item", "Food & Culinary", "Orecchiette", {"kind": "pasta", "continent": "europe"}, pmw=2.1, fam=0.39, mem=0.83),
        _misc("food", "trofie", "food_item", "Food & Culinary", "Trofie", {"kind": "pasta", "continent": "europe"}, pmw=0.5, fam=0.11, mem=0.92),
    ]

    sports_games = [
        _misc("sport", "curling", "sport_or_game", "Sports & Games", "Curling", {"olympic": True}, pmw=14.0, fam=0.86, mem=0.4),
        _misc("sport", "fencing", "sport_or_game", "Sports & Games", "Fencing", {"olympic": True}, pmw=17.0, fam=0.88, mem=0.34),
        _misc("sport", "biathlon", "sport_or_game", "Sports & Games", "Biathlon", {"olympic": True}, pmw=4.2, fam=0.57, mem=0.7),
        _misc("sport", "sepak_takraw", "sport_or_game", "Sports & Games", "Sepak Takraw", {"olympic": False, "continent": "asia"}, pmw=0.9, fam=0.19, mem=0.93),
        _misc("sport", "kabaddi", "sport_or_game", "Sports & Games", "Kabaddi", {"olympic": False, "continent": "asia"}, pmw=2.3, fam=0.36, mem=0.86),
        _misc("sport", "backgammon", "sport_or_game", "Sports & Games", "Backgammon", {"board_game": True}, pmw=8.1, fam=0.76, mem=0.49),
        _misc("sport", "go", "sport_or_game", "Sports & Games", "Go", {"board_game": True, "continent": "asia"}, pmw=28.0, fam=0.72, mem=0.61),
        _misc("sport", "mancala", "sport_or_game", "Sports & Games", "Mancala", {"board_game": True, "continent": "africa"}, pmw=3.2, fam=0.49, mem=0.77),
        _misc("sport", "shogi", "sport_or_game", "Sports & Games", "Shogi", {"board_game": True, "continent": "asia"}, pmw=2.2, fam=0.37, mem=0.84),
        _misc("chess", "sicilian_defense", "chess_opening", "Sports & Games", "Sicilian Defense", {"first_move": "e4"}, pmw=4.1, fam=0.58, mem=0.65),
        _misc("chess", "ruy_lopez", "chess_opening", "Sports & Games", "Ruy Lopez", {"first_move": "e4"}, pmw=2.6, fam=0.44, mem=0.78),
        _misc("chess", "caro_kann", "chess_opening", "Sports & Games", "Caro-Kann Defense", {"first_move": "e4"}, pmw=1.9, fam=0.34, mem=0.84),
        _misc("chess", "alekhine_defense", "chess_opening", "Sports & Games", "Alekhine's Defense", {"first_move": "e4"}, pmw=0.9, fam=0.18, mem=0.91),
    ]

    computing_math = [
        _misc("plang", "python", "programming_language", "Computing & Mathematics", "Python", {"paradigm": "multi"}, pmw=64.0, fam=0.97, mem=0.14, year=1991),
        _misc("plang", "rust", "programming_language", "Computing & Mathematics", "Rust", {"paradigm": "systems"}, pmw=31.0, fam=0.86, mem=0.35, year=2015),
        _misc("plang", "haskell", "programming_language", "Computing & Mathematics", "Haskell", {"paradigm": "functional"}, pmw=7.4, fam=0.64, mem=0.68, year=1990),
        _misc("plang", "erlang", "programming_language", "Computing & Mathematics", "Erlang", {"paradigm": "concurrent"}, pmw=3.2, fam=0.45, mem=0.79, year=1986),
        _misc("plang", "prolog", "programming_language", "Computing & Mathematics", "Prolog", {"paradigm": "logic"}, pmw=4.1, fam=0.51, mem=0.76, year=1972),
        _misc("plang", "ada", "programming_language", "Computing & Mathematics", "Ada", {"paradigm": "structured"}, pmw=6.8, fam=0.54, mem=0.74, year=1980),
        _misc("plang", "apl", "programming_language", "Computing & Mathematics", "APL", {"paradigm": "array"}, pmw=1.8, fam=0.31, mem=0.89, year=1966),
        _misc("plang", "ocaml", "programming_language", "Computing & Mathematics", "OCaml", {"paradigm": "functional"}, pmw=2.7, fam=0.41, mem=0.81, year=1996),
        _misc("math", "icosahedron", "mathematical_concept", "Computing & Mathematics", "Icosahedron", {"kind": "polyhedron"}, pmw=1.6, fam=0.32, mem=0.84),
        _misc("math", "dodecahedron", "mathematical_concept", "Computing & Mathematics", "Dodecahedron", {"kind": "polyhedron"}, pmw=2.3, fam=0.41, mem=0.78),
        _misc("math", "octahedron", "mathematical_concept", "Computing & Mathematics", "Octahedron", {"kind": "polyhedron"}, pmw=2.1, fam=0.39, mem=0.79),
        _misc("math", "tetrahedron", "mathematical_concept", "Computing & Mathematics", "Tetrahedron", {"kind": "polyhedron"}, pmw=3.8, fam=0.54, mem=0.66),
        _misc("sci", "emmy_noether", "scientist_or_mathematician", "Computing & Mathematics", "Emmy Noether", {"field": "mathematics"}, pmw=3.1, fam=0.46, mem=0.84, year=1882),
        _misc("sci", "ada_lovelace", "scientist_or_mathematician", "Computing & Mathematics", "Ada Lovelace", {"field": "computing"}, pmw=9.8, fam=0.79, mem=0.48, year=1815),
        _misc("sci", "ramanujan", "scientist_or_mathematician", "Computing & Mathematics", "Srinivasa Ramanujan", {"field": "mathematics"}, pmw=6.2, fam=0.65, mem=0.68, year=1887, aliases=("Ramanujan",)),
        _misc("sci", "alonzo_church", "scientist_or_mathematician", "Computing & Mathematics", "Alonzo Church", {"field": "logic"}, pmw=2.1, fam=0.35, mem=0.85, year=1903),
        _misc("curr", "zloty", "currency", "Geography", "Zloty", {"country": "poland", "continent": "europe"}, pmw=2.4, fam=0.39, mem=0.79),
        _misc("curr", "forint", "currency", "Geography", "Forint", {"country": "hungary", "continent": "europe"}, pmw=1.8, fam=0.31, mem=0.84),
        _misc("curr", "tugrik", "currency", "Geography", "Tugrik", {"country": "mongolia", "continent": "asia"}, pmw=0.6, fam=0.14, mem=0.94),
        _misc("curr", "quiche_quetzal", "currency", "Geography", "Quetzal", {"country": "guatemala", "continent": "north america"}, pmw=1.5, fam=0.28, mem=0.88),
        _misc("curr", "ngultrum", "currency", "Geography", "Ngultrum", {"country": "bhutan", "continent": "asia"}, pmw=0.4, fam=0.1, mem=0.95),
    ]

    return languages + culinary + sports_games + computing_math
