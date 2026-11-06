"""Curated Olympic/global sports disciplines, tactical formations, and historic venues."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sprt_item(
    cid: str,
    etype: str,
    name: str,
    origin: str,
    attrs: dict[str, object],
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
        canonical_id=f"sport_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Sports & Games",),
        aliases=tuple(recs),
        attributes={"origin": origin.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="olympic-museum-2026:disciplines",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_world_sports_tactics_entities() -> list[CanonicalEntity]:
    """Return curated global sports, chess tactics, martial disciplines, and board games."""
    return [
        _sprt_item("sepak_takraw", "sport_or_game", "Sepak Takraw", "Southeast Asia", {"team": True}, pmw=0.54, fam=0.18, mem=0.96),
        _sprt_item("kabaddi", "sport_or_game", "Kabaddi", "India", {"team": True}, pmw=1.8, fam=0.45, mem=0.91),
        _sprt_item("hurling", "sport_or_game", "Hurling", "Ireland", {"team": True}, pmw=2.4, fam=0.56, mem=0.84),
        _sprt_item("camogie", "sport_or_game", "Camogie", "Ireland", {"team": True}, pmw=0.61, fam=0.19, mem=0.92),
        _sprt_item("korfball", "sport_or_game", "Korfball", "Netherlands", {"team": True}, pmw=0.49, fam=0.15, mem=0.93),
        _sprt_item("bandy", "sport_or_game", "Bandy", "Europe", {"team": True}, pmw=0.88, fam=0.25, mem=0.90),
        _sprt_item("petanque", "sport_or_game", "Petanque", "France", {"team": False}, pmw=1.3, fam=0.39, mem=0.88, aliases=("Pétanque",)),
        _sprt_item("bocce", "sport_or_game", "Bocce", "Italy", {"team": False}, pmw=2.1, fam=0.58, mem=0.77),
        _sprt_item("pelota", "sport_or_game", "Basque Pelota", "Spain", {"team": False}, pmw=0.42, fam=0.13, mem=0.94, aliases=("Jai Alai",)),
        _sprt_item("buzkashi", "sport_or_game", "Buzkashi", "Central Asia", {"team": True}, pmw=0.64, fam=0.19, mem=0.96),
        _sprt_item("capoeira", "sport_or_game", "Capoeira", "Brazil", {"team": False}, pmw=2.8, fam=0.63, mem=0.78),
        _sprt_item("kendo", "sport_or_game", "Kendo", "Japan", {"team": False}, pmw=2.5, fam=0.61, mem=0.79),
        _sprt_item("sambo", "sport_or_game", "Sambo", "USSR", {"team": False}, pmw=1.4, fam=0.37, mem=0.87),
        _sprt_item("shogi", "sport_or_game", "Shogi", "Japan", {"board": True}, pmw=1.6, fam=0.43, mem=0.89),
        _sprt_item("xiangqi", "sport_or_game", "Xiangqi", "China", {"board": True}, pmw=0.82, fam=0.24, mem=0.92),
        _sprt_item("mancala", "sport_or_game", "Mancala", "Africa", {"board": True}, pmw=1.9, fam=0.57, mem=0.81),
        _sprt_item("hnefatafl", "sport_or_game", "Hnefatafl", "Scandinavia", {"board": True}, pmw=0.24, fam=0.08, mem=0.97),
        _sprt_item("carrom", "sport_or_game", "Carrom", "South Asia", {"board": True}, pmw=0.95, fam=0.29, mem=0.90),
        _sprt_item("zugzwang", "chess_tactic", "Zugzwang", "Germany", {"phase": "endgame"}, pmw=1.1, fam=0.31, mem=0.96),
        _sprt_item("zwischenzug", "chess_tactic", "Zwischenzug", "Germany", {"phase": "middlegame"}, pmw=0.42, fam=0.14, mem=0.95),
        _sprt_item("en_passant", "chess_tactic", "En Passant", "France", {"phase": "pawn"}, pmw=2.3, fam=0.64, mem=0.79),
        _sprt_item("fianchetto", "chess_tactic", "Fianchetto", "Italy", {"phase": "opening"}, pmw=0.69, fam=0.21, mem=0.93),
        _sprt_item("windmill_chess", "chess_tactic", "Windmill", "England", {"phase": "combination"}, pmw=1.4, fam=0.36, mem=0.84),
        _sprt_item("sicilian_najdorf", "chess_opening", "Sicilian Najdorf", "Poland", {"eco": "B90"}, pmw=0.74, fam=0.23, mem=0.93),
        _sprt_item("ruy_lopez", "chess_opening", "Ruy Lopez", "Spain", {"eco": "C60"}, pmw=1.3, fam=0.38, mem=0.87),
        _sprt_item("caro_kann", "chess_opening", "Caro-Kann Defense", "Austria", {"eco": "B10"}, pmw=0.91, fam=0.28, mem=0.91),
    ]
