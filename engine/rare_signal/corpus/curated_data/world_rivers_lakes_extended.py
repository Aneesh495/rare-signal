"""Curated transboundary rivers, inland deltas, major fjords, and oceanic currents."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _hyd(
    cid: str,
    etype: str,
    name: str,
    continent: str,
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
        canonical_id=f"geo_hyd_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography",),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), "country": country.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="hydrosheds-2026:rivers_fjords",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_world_rivers_lakes_extended_entities() -> list[CanonicalEntity]:
    """Return curated major global rivers, deltas, and fjords."""
    return [
        _hyd("okavango_delta", "river", "Okavango", "Africa", "Botswana", pmw=1.8, fam=0.49, mem=0.91, aliases=("Okavango Delta",)),
        _hyd("zambezi", "river", "Zambezi", "Africa", "Zambia/Zimbabwe", pmw=2.4, fam=0.61, mem=0.82),
        _hyd("limpopo", "river", "Limpopo", "Africa", "South Africa", pmw=1.6, fam=0.44, mem=0.86),
        _hyd("orange_river", "river", "Orange River", "Africa", "South Africa", pmw=1.4, fam=0.39, mem=0.85, aliases=("Gariep",)),
        _hyd("irrawaddy", "river", "Irrawaddy", "Asia", "Myanmar", pmw=1.3, fam=0.38, mem=0.89, aliases=("Ayeyarwady",)),
        _hyd("salween", "river", "Salween", "Asia", "Myanmar/Thailand", pmw=0.62, fam=0.19, mem=0.93, aliases=("Thanlwin",)),
        _hyd("amu_darya", "river", "Amu Darya", "Asia", "Uzbekistan", pmw=0.94, fam=0.29, mem=0.92, aliases=("Oxus",)),
        _hyd("syr_darya", "river", "Syr Darya", "Asia", "Kazakhstan", pmw=0.68, fam=0.21, mem=0.93, aliases=("Jaxartes",)),
        _hyd("yenisei", "river", "Yenisei", "Asia", "Russia", pmw=0.89, fam=0.27, mem=0.91),
        _hyd("lena_river", "river", "Lena", "Asia", "Russia", pmw=1.4, fam=0.41, mem=0.86),
        _hyd("ob_river", "river", "Ob", "Asia", "Russia", pmw=1.2, fam=0.36, mem=0.88),
        _hyd("dnieper", "river", "Dnieper", "Europe", "Ukraine", pmw=2.7, fam=0.59, mem=0.77, aliases=("Dnipro",)),
        _hyd("vistula", "river", "Vistula", "Europe", "Poland", pmw=1.3, fam=0.38, mem=0.88, aliases=("Wisła",)),
        _hyd("tagus", "river", "Tagus", "Europe", "Portugal/Spain", pmw=1.5, fam=0.42, mem=0.86, aliases=("Tejo", "Tajo")),
        _hyd("ebro", "river", "Ebro", "Europe", "Spain", pmw=1.6, fam=0.45, mem=0.84),
        _hyd("loire", "river", "Loire", "Europe", "France", pmw=2.9, fam=0.66, mem=0.69),
        _hyd("mackenzie_river", "river", "Mackenzie River", "North America", "Canada", pmw=1.7, fam=0.47, mem=0.82, aliases=("Dehcho",)),
        _hyd("orinoco", "river", "Orinoco", "South America", "Venezuela", pmw=2.1, fam=0.56, mem=0.81),
        _hyd("parana_river", "river", "Parana", "South America", "Brazil/Argentina", pmw=1.9, fam=0.49, mem=0.83, aliases=("Paraná",)),
        _hyd("murray_darling", "river", "Murray River", "Oceania", "Australia", pmw=2.5, fam=0.63, mem=0.74),
        _hyd("sognefjord", "fjord", "Sognefjord", "Europe", "Norway", pmw=0.79, fam=0.25, mem=0.94),
        _hyd("geirangerfjord", "fjord", "Geirangerfjord", "Europe", "Norway", pmw=0.64, fam=0.21, mem=0.94),
        _hyd("milford_sound", "fjord", "Milford Sound", "Oceania", "New Zealand", pmw=1.9, fam=0.52, mem=0.85, aliases=("Piopiotahi",)),
        _hyd("ilulissat", "fjord", "Ilulissat Icefjord", "North America", "Greenland", pmw=0.48, fam=0.15, mem=0.95),
    ]
