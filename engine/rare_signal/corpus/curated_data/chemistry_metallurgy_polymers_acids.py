"""Curated metallurgical alloys, historical pigments, organic acids, and synthetic polymers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _met(
    cid: str,
    etype: str,
    name: str,
    composition: str,
    year: int,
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
        canonical_id=f"chem_mat:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science & Chemistry",),
        aliases=tuple(recs),
        attributes={"composition": composition.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="asm-materials-handbook-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_chemistry_metallurgy_entities() -> list[CanonicalEntity]:
    """Return curated alloys, historic artist pigments, polymers, and organic acids."""
    return [
        _met("nitinol", "alloy", "Nitinol", "nickel titanium", 1959, pmw=0.78, fam=0.25, mem=0.94),
        _met("inconel", "alloy", "Inconel", "nickel chromium", 1932, pmw=0.91, fam=0.29, mem=0.90),
        _met("nichrome", "alloy", "Nichrome", "nickel chromium", 1906, pmw=0.84, fam=0.27, mem=0.89),
        _met("duralumin", "alloy", "Duralumin", "aluminium copper", 1909, pmw=0.69, fam=0.22, mem=0.91),
        _met("pewter", "alloy", "Pewter", "tin copper antimony", -1450, pmw=2.4, fam=0.61, mem=0.76),
        _met("electrum", "alloy", "Electrum", "gold silver", -600, pmw=1.8, fam=0.48, mem=0.89),
        _met("cupronickel", "alloy", "Cupronickel", "copper nickel", 1830, pmw=0.52, fam=0.17, mem=0.91),
        _met("babbitt_metal", "alloy", "Babbitt Metal", "tin antimony copper", 1839, pmw=0.31, fam=0.10, mem=0.93),
        _met("nordic_gold", "alloy", "Nordic Gold", "copper aluminium zinc tin", 1991, pmw=0.29, fam=0.10, mem=0.95),
        _met("invar", "alloy", "Invar", "iron nickel", 1896, pmw=0.61, fam=0.19, mem=0.93),
        _met("prussian_blue", "pigment", "Prussian Blue", "ferric ferrocyanide", 1704, pmw=1.9, fam=0.51, mem=0.87),
        _met("vermilion", "pigment", "Vermilion", "mercuric sulfide", -500, pmw=2.2, fam=0.55, mem=0.84),
        _met("verdigris", "pigment", "Verdigris", "copper acetate", -400, pmw=0.95, fam=0.31, mem=0.92),
        _met("tyrian_purple", "pigment", "Tyrian Purple", "6,6-dibromoindigo", -1500, pmw=1.2, fam=0.37, mem=0.94),
        _met("lead_white", "pigment", "Cremnitz White", "basic lead carbonate", -400, pmw=0.41, fam=0.13, mem=0.90, aliases=("Lead White",)),
        _met("viridian", "pigment", "Viridian", "hydrated chromium oxide", 1859, pmw=0.88, fam=0.28, mem=0.89),
        _met("kevlar", "polymer", "Kevlar", "poly-paraphenylene terephthalamide", 1965, pmw=5.1, fam=0.83, mem=0.48),
        _met("bakelite", "polymer", "Bakelite", "phenol formaldehyde", 1907, pmw=1.9, fam=0.52, mem=0.84),
        _met("ptfe_teflon", "polymer", "Polytetrafluoroethylene", "tetrafluoroethylene", 1938, pmw=2.4, fam=0.61, mem=0.77, aliases=("PTFE", "Teflon")),
        _met("neoprene", "polymer", "Neoprene", "polychloroprene", 1930, pmw=2.8, fam=0.67, mem=0.69),
        _met("formic_acid", "organic_acid", "Formic Acid", "HCOOH", 1671, pmw=1.7, fam=0.46, mem=0.86),
        _met("oxalic_acid", "organic_acid", "Oxalic Acid", "C2H2O4", 1776, pmw=1.4, fam=0.39, mem=0.88),
        _met("tartaric_acid", "organic_acid", "Tartaric Acid", "C4H6O6", 1769, pmw=1.5, fam=0.42, mem=0.87),
        _met("butyric_acid", "organic_acid", "Butyric Acid", "C4H8O2", 1814, pmw=1.1, fam=0.33, mem=0.90),
    ]
