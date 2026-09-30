"""Extended science entities: subatomic particles, SI units, exoplanets, and geology."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sc(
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
        type_rarity=0.43,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_science_extended_entities() -> list[CanonicalEntity]:
    """Return subatomic particles, SI units, geological epochs, and deep-space missions."""
    particles = [
        _sc("particle", "electron", "physics_concept", "Science & Chemistry", "Electron", {"kind": "lepton", "charge": -1}, pmw=28.0, fam=0.95, mem=0.18, year=1897),
        _sc("particle", "proton", "physics_concept", "Science & Chemistry", "Proton", {"kind": "hadron", "charge": 1}, pmw=22.0, fam=0.94, mem=0.20, year=1919),
        _sc("particle", "neutron", "physics_concept", "Science & Chemistry", "Neutron", {"kind": "hadron", "charge": 0}, pmw=18.0, fam=0.91, mem=0.26, year=1932),
        _sc("particle", "photon", "physics_concept", "Science & Chemistry", "Photon", {"kind": "boson", "charge": 0}, pmw=16.0, fam=0.89, mem=0.31, year=1905),
        _sc("particle", "muon", "physics_concept", "Science & Chemistry", "Muon", {"kind": "lepton", "charge": -1}, pmw=2.4, fam=0.41, mem=0.81, year=1936),
        _sc("particle", "gluon", "physics_concept", "Science & Chemistry", "Gluon", {"kind": "boson", "charge": 0}, pmw=1.8, fam=0.34, mem=0.84, year=1979),
        _sc("particle", "neutrino", "physics_concept", "Science & Chemistry", "Neutrino", {"kind": "lepton", "charge": 0}, pmw=5.9, fam=0.66, mem=0.62, year=1956),
        _sc("particle", "positron", "physics_concept", "Science & Chemistry", "Positron", {"kind": "lepton", "charge": 1}, pmw=3.2, fam=0.49, mem=0.75, year=1932),
        _sc("particle", "pion", "physics_concept", "Science & Chemistry", "Pion", {"kind": "meson", "charge": 0}, pmw=1.1, fam=0.23, mem=0.88, year=1947),
        _sc("particle", "kaon", "physics_concept", "Science & Chemistry", "Kaon", {"kind": "meson", "charge": 0}, pmw=0.7, fam=0.16, mem=0.91, year=1947),
        _sc("particle", "tau_lepton", "physics_concept", "Science & Chemistry", "Tauon", {"kind": "lepton", "charge": -1}, pmw=0.5, fam=0.13, mem=0.92, year=1975),
        _sc("particle", "higgs_boson", "physics_concept", "Science & Chemistry", "Higgs boson", {"kind": "boson", "charge": 0}, pmw=6.8, fam=0.74, mem=0.56, year=2012),
    ]

    si_units = [
        _sc("unit", "kelvin", "si_unit", "Science & Chemistry", "Kelvin", {"quantity": "temperature"}, pmw=14.0, fam=0.88, mem=0.33, year=1954),
        _sc("unit", "ampere", "si_unit", "Science & Chemistry", "Ampere", {"quantity": "current"}, pmw=6.5, fam=0.76, mem=0.48, year=1948),
        _sc("unit", "candela", "si_unit", "Science & Chemistry", "Candela", {"quantity": "luminous_intensity"}, pmw=1.4, fam=0.29, mem=0.89, year=1948),
        _sc("unit", "mole", "si_unit", "Science & Chemistry", "Mole", {"quantity": "amount"}, pmw=9.2, fam=0.79, mem=0.45, year=1971),
        _sc("unit", "becquerel", "si_unit", "Science & Chemistry", "Becquerel", {"quantity": "radioactivity"}, pmw=1.1, fam=0.23, mem=0.90, year=1975),
        _sc("unit", "sievert", "si_unit", "Science & Chemistry", "Sievert", {"quantity": "radiation_dose"}, pmw=1.9, fam=0.36, mem=0.84, year=1979),
        _sc("unit", "weber", "si_unit", "Science & Chemistry", "Weber", {"quantity": "magnetic_flux"}, pmw=2.1, fam=0.39, mem=0.81, year=1948),
        _sc("unit", "henry_unit", "si_unit", "Science & Chemistry", "Henry", {"quantity": "inductance"}, pmw=4.4, fam=0.51, mem=0.72, year=1893),
        _sc("unit", "pascal", "si_unit", "Science & Chemistry", "Pascal", {"quantity": "pressure"}, pmw=11.0, fam=0.82, mem=0.41, year=1971),
    ]

    space_missions = [
        _sc("space", "new_horizons", "spacecraft", "Astronomy & Space", "New Horizons", {"agency": "nasa"}, pmw=5.2, fam=0.64, mem=0.61, year=2006),
        _sc("space", "hayabusa", "spacecraft", "Astronomy & Space", "Hayabusa", {"agency": "jaxa"}, pmw=2.4, fam=0.41, mem=0.83, year=2003),
        _sc("space", "juno", "spacecraft", "Astronomy & Space", "Juno", {"agency": "nasa"}, pmw=8.4, fam=0.74, mem=0.49, year=2011),
        _sc("space", "parker_solar", "spacecraft", "Astronomy & Space", "Parker Solar Probe", {"agency": "nasa"}, pmw=2.8, fam=0.46, mem=0.78, year=2018),
        _sc("space", "huygens", "spacecraft", "Astronomy & Space", "Huygens", {"agency": "esa"}, pmw=3.6, fam=0.53, mem=0.74, year=1997),
        _sc("space", "giotto", "spacecraft", "Astronomy & Space", "Giotto", {"agency": "esa"}, pmw=1.5, fam=0.29, mem=0.88, year=1985),
        _sc("space", "akatsuki", "spacecraft", "Astronomy & Space", "Akatsuki", {"agency": "jaxa"}, pmw=1.1, fam=0.21, mem=0.91, year=2010),
        _sc("dwarf", "ceres", "planet", "Astronomy & Space", "Ceres", {"dwarf_planet": True}, pmw=4.9, fam=0.63, mem=0.68, year=1801),
        _sc("dwarf", "eris", "planet", "Astronomy & Space", "Eris", {"dwarf_planet": True}, pmw=3.1, fam=0.47, mem=0.77, year=2005),
        _sc("dwarf", "haumea", "planet", "Astronomy & Space", "Haumea", {"dwarf_planet": True}, pmw=1.2, fam=0.24, mem=0.90, year=2004),
        _sc("dwarf", "makemake", "planet", "Astronomy & Space", "Makemake", {"dwarf_planet": True}, pmw=1.4, fam=0.27, mem=0.89, year=2005),
    ]

    return particles + si_units + space_missions
