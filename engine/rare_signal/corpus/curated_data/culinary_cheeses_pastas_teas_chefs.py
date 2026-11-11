"""Curated global artisanal cheeses, regional pasta shapes, tea cultivars, and culinary dishes."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _food(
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
        canonical_id=f"food_art:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="food_item",
        categories=("Culinary & Everyday",),
        aliases=tuple(recs),
        attributes={"kind": kind, "continent": continent.lower(), "origin": origin.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="slowfood-ark-taste-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_culinary_cheeses_pastas_teas_entities() -> list[CanonicalEntity]:
    """Return curated artisanal cheeses, pastas, tea cultivars, and dishes."""
    return [
        _food("comte", "cheese", "Comte", "Europe", "France", pmw=1.8, fam=0.45, mem=0.87, aliases=("Comté",)),
        _food("roquefort", "cheese", "Roquefort", "Europe", "France", pmw=2.9, fam=0.67, mem=0.72),
        _food("manchego", "cheese", "Manchego", "Europe", "Spain", pmw=2.4, fam=0.61, mem=0.76),
        _food("halloumi", "cheese", "Halloumi", "Europe", "Cyprus", pmw=3.2, fam=0.71, mem=0.66),
        _food("taleggio", "cheese", "Taleggio", "Europe", "Italy", pmw=0.92, fam=0.29, mem=0.91),
        _food("burrata", "cheese", "Burrata", "Europe", "Italy", pmw=3.8, fam=0.76, mem=0.58),
        _food("stilton", "cheese", "Stilton", "Europe", "England", pmw=2.7, fam=0.65, mem=0.73),
        _food("appenzeller", "cheese", "Appenzeller", "Europe", "Switzerland", pmw=0.64, fam=0.21, mem=0.92),
        _food("brunost", "cheese", "Brunost", "Europe", "Norway", pmw=0.31, fam=0.10, mem=0.96, aliases=("Gjetost",)),
        _food("oscypek", "cheese", "Oscypek", "Europe", "Poland", pmw=0.24, fam=0.08, mem=0.95),
        _food("paneer", "cheese", "Paneer", "Asia", "India", pmw=4.3, fam=0.79, mem=0.54),
        _food("chhurpi", "cheese", "Chhurpi", "Asia", "Nepal/Bhutan", pmw=0.14, fam=0.05, mem=0.97),
        _food("orechiette", "pasta", "Orecchiette", "Europe", "Italy", pmw=1.4, fam=0.39, mem=0.90),
        _food("trofie", "pasta", "Trofie", "Europe", "Italy", pmw=0.38, fam=0.12, mem=0.94),
        _food("bucatini", "pasta", "Bucatini", "Europe", "Italy", pmw=1.6, fam=0.44, mem=0.86),
        _food("pappardelle", "pasta", "Pappardelle", "Europe", "Italy", pmw=2.1, fam=0.54, mem=0.81),
        _food("cavatappi", "pasta", "Cavatappi", "Europe", "Italy", pmw=0.95, fam=0.31, mem=0.89),
        _food("gemelli", "pasta", "Gemelli", "Europe", "Italy", pmw=0.88, fam=0.28, mem=0.88),
        _food("farfalle", "pasta", "Farfalle", "Europe", "Italy", pmw=2.4, fam=0.64, mem=0.71),
        _food("gnocchetti", "pasta", "Malloreddus", "Europe", "Sardinia", pmw=0.19, fam=0.06, mem=0.96),
        _food("oolong", "tea", "Oolong", "Asia", "China/Taiwan", pmw=3.4, fam=0.73, mem=0.69),
        _food("pu_erh", "tea", "Pu-erh", "Asia", "Yunnan", pmw=1.1, fam=0.34, mem=0.92, aliases=("Puerh",)),
        _food("gyokuro", "tea", "Gyokuro", "Asia", "Japan", pmw=0.49, fam=0.16, mem=0.94),
        _food("genmaicha", "tea", "Genmaicha", "Asia", "Japan", pmw=0.86, fam=0.27, mem=0.91),
        _food("lapsang_souchong", "tea", "Lapsang Souchong", "Asia", "Fujian", pmw=0.79, fam=0.25, mem=0.93),
        _food("darjeeling", "tea", "Darjeeling", "Asia", "India", pmw=3.9, fam=0.76, mem=0.58),
    ]
