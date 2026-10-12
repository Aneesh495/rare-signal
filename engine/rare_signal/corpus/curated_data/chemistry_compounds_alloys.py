"""Curated chemical compounds, alloys, isotopes, and physics constants registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ch(
    prefix: str,
    cid: str,
    etype: str,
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
        categories=("Science & Chemistry",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.42,
        source_ref=f"iupac-pubchem-cc0-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_chemistry_compounds_entities() -> list[CanonicalEntity]:
    """Return famous alloys, chemical compounds, isotopes, and gemstones."""
    return [
        _ch("alloy", "bronze", "alloy", "Bronze", {"base_metal": "copper"}, pmw=34.0, fam=0.96, mem=0.16, year=-3300),
        _ch("alloy", "brass", "alloy", "Brass", {"base_metal": "copper"}, pmw=28.0, fam=0.95, mem=0.18, year=-500),
        _ch("alloy", "steel", "alloy", "Steel", {"base_metal": "iron"}, pmw=78.0, fam=0.98, mem=0.10, year=-1800),
        _ch("alloy", "pewter", "alloy", "Pewter", {"base_metal": "tin"}, pmw=4.1, fam=0.61, mem=0.64),
        _ch("alloy", "electrum", "alloy", "Electrum", {"base_metal": "gold"}, pmw=1.4, fam=0.28, mem=0.89, year=-600),
        _ch("alloy", "nichrome", "alloy", "Nichrome", {"base_metal": "nickel"}, pmw=1.1, fam=0.23, mem=0.87, year=1905),
        _ch("alloy", "invar", "alloy", "Invar", {"base_metal": "iron"}, pmw=0.7, fam=0.15, mem=0.92, year=1896),
        _ch("alloy", "nitinol", "alloy", "Nitinol", {"base_metal": "nickel"}, pmw=1.2, fam=0.24, mem=0.90, year=1959),
        _ch("alloy", "duralumin", "alloy", "Duralumin", {"base_metal": "aluminum"}, pmw=0.9, fam=0.19, mem=0.88, year=1909),
        _ch("alloy", "amalgam", "alloy", "Amalgam", {"base_metal": "mercury"}, pmw=3.2, fam=0.51, mem=0.72),
        _ch("comp_chem", "ammonia", "chemical_compound", "Ammonia", {"formula": "NH3"}, pmw=18.0, fam=0.92, mem=0.26, year=1774),
        _ch("comp_chem", "methane", "chemical_compound", "Methane", {"formula": "CH4"}, pmw=24.0, fam=0.94, mem=0.22, year=1776),
        _ch("comp_chem", "benzene", "chemical_compound", "Benzene", {"formula": "C6H6"}, pmw=11.0, fam=0.81, mem=0.45, year=1825),
        _ch("comp_chem", "ethanol", "chemical_compound", "Ethanol", {"formula": "C2H5OH"}, pmw=22.0, fam=0.93, mem=0.24),
        _ch("comp_chem", "acetone", "chemical_compound", "Acetone", {"formula": "C3H6O"}, pmw=9.4, fam=0.82, mem=0.42),
        _ch("comp_chem", "urea", "chemical_compound", "Urea", {"formula": "CO(NH2)2"}, pmw=6.8, fam=0.71, mem=0.56, year=1828),
        _ch("comp_chem", "aspirin", "chemical_compound", "Acetylsalicylic acid", {"formula": "C9H8O4"}, pmw=2.1, fam=0.44, mem=0.81, year=1897, aliases=("Aspirin",)),
        _ch("comp_chem", "heavy_water", "chemical_compound", "Deuterium oxide", {"formula": "D2O"}, pmw=1.6, fam=0.35, mem=0.86, year=1932, aliases=("Heavy water",)),
        _ch("comp_chem", "buckminsterfullerene", "chemical_compound", "Buckminsterfullerene", {"formula": "C60"}, pmw=1.2, fam=0.28, mem=0.93, year=1985, aliases=("Buckyball",)),
        _ch("comp_chem", "graphene", "chemical_compound", "Graphene", {"formula": "C"}, pmw=11.0, fam=0.78, mem=0.49, year=2004),
        _ch("comp_chem", "aqua_regia", "chemical_compound", "Aqua regia", {"formula": "HNO3+3HCl"}, pmw=1.3, fam=0.29, mem=0.90),
        _ch("comp_chem", "prussian_blue", "chemical_compound", "Prussian blue", {"formula": "Fe4[Fe(CN)6]3"}, pmw=2.1, fam=0.41, mem=0.84, year=1706),
        _ch("mineral", "tourmaline", "mineral", "Tourmaline", {"mohs_hardness": 7.5}, pmw=2.4, fam=0.42, mem=0.77),
        _ch("mineral", "peridot", "mineral", "Peridot", {"mohs_hardness": 6.5}, pmw=2.8, fam=0.48, mem=0.74),
        _ch("mineral", "azurite", "mineral", "Azurite", {"mohs_hardness": 3.5}, pmw=1.4, fam=0.27, mem=0.86),
        _ch("mineral", "rhodochrosite", "mineral", "Rhodochrosite", {"mohs_hardness": 3.5}, pmw=0.6, fam=0.14, mem=0.93),
        _ch("mineral", "alexandrite", "mineral", "Alexandrite", {"mohs_hardness": 8.5}, pmw=1.2, fam=0.24, mem=0.89),
        _ch("mineral", "tanzanite", "mineral", "Tanzanite", {"mohs_hardness": 6.5}, pmw=1.8, fam=0.36, mem=0.84, year=1967),
        _ch("mineral", "beryl", "mineral", "Beryl", {"mohs_hardness": 8.0}, pmw=2.2, fam=0.39, mem=0.80),
        _ch("mineral", "labradorite", "mineral", "Labradorite", {"mohs_hardness": 6.0}, pmw=1.3, fam=0.26, mem=0.88),
    ]
