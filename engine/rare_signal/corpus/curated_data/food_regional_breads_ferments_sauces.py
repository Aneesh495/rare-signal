"""Curated regional breads, fermented sauces, heirloom condiments, and world pastries."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _cul_ext(
    cid: str,
    kind: str,
    name: str,
    continent: str,
    origin: str,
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
        canonical_id=f"food_brd:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="food_item",
        categories=("Food & Culinary",),
        aliases=tuple(recs),
        attributes={"kind": kind, "continent": continent.lower(), "origin": origin.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="tasteatlas-traditions-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_food_regional_breads_sauces_entities() -> list[CanonicalEntity]:
    """Return curated world flatbreads, regional pastries, and heritage sauces."""
    return [
        _cul_ext("lavash", "bread", "Lavash", "Asia", "Armenia", pmw=1.4, fam=0.41, mem=0.88),
        _cul_ext("khachapuri", "bread", "Khachapuri", "Europe", "Georgia", pmw=0.92, fam=0.29, mem=0.94),
        _cul_ext("arepa", "bread", "Arepa", "South America", "Venezuela/Colombia", pmw=2.6, fam=0.61, mem=0.78),
        _cul_ext("pupusa", "bread", "Pupusa", "North America", "El Salvador", pmw=1.8, fam=0.48, mem=0.86),
        _cul_ext("lefse", "bread", "Lefse", "Europe", "Norway", pmw=0.64, fam=0.21, mem=0.92),
        _cul_ext("damper", "bread", "Damper", "Oceania", "Australia", pmw=1.7, fam=0.44, mem=0.81),
        _cul_ext("roti_canai", "bread", "Roti Canai", "Asia", "Malaysia", pmw=0.95, fam=0.31, mem=0.89),
        _cul_ext("appam", "bread", "Appam", "Asia", "South India", pmw=0.49, fam=0.16, mem=0.93),
        _cul_ext("lamington", "pastry", "Lamington", "Oceania", "Australia", pmw=1.1, fam=0.34, mem=0.89),
        _cul_ext("kouign_amann", "pastry", "Kouign-amann", "Europe", "Brittany", pmw=0.58, fam=0.19, mem=0.95),
        _cul_ext("sfogliatella", "pastry", "Sfogliatella", "Europe", "Naples", pmw=0.71, fam=0.23, mem=0.93),
        _cul_ext("galaktoboureko", "pastry", "Galaktoboureko", "Europe", "Greece", pmw=0.34, fam=0.11, mem=0.95),
        _cul_ext("kulfi", "dessert", "Kulfi", "Asia", "India", pmw=1.2, fam=0.38, mem=0.88),
        _cul_ext("gochujang", "condiment", "Gochujang", "Asia", "Korea", pmw=2.4, fam=0.57, mem=0.83),
        _cul_ext("harissa", "condiment", "Harissa", "Africa", "Tunisia", pmw=2.2, fam=0.55, mem=0.82),
        _cul_ext("berbere", "condiment", "Berbere", "Africa", "Ethiopia", pmw=0.88, fam=0.27, mem=0.92),
        _cul_ext("tkemali", "condiment", "Tkemali", "Europe", "Georgia", pmw=0.19, fam=0.06, mem=0.96),
        _cul_ext("mole_poblano", "sauce", "Mole Poblano", "North America", "Mexico", pmw=1.6, fam=0.46, mem=0.85),
        _cul_ext("ponzu", "condiment", "Ponzu", "Asia", "Japan", pmw=1.9, fam=0.51, mem=0.81),
        _cul_ext("yuzu_kosho", "condiment", "Yuzu Kosho", "Asia", "Japan", pmw=0.42, fam=0.14, mem=0.94),
    ]
