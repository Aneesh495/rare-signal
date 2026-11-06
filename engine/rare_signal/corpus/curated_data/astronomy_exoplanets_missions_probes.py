"""Curated deep-space missions, exoplanets, pulsars, nebulae, and solar system bodies."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _astro_item(
    cid: str,
    etype: str,
    name: str,
    agency_or_host: str,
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
        canonical_id=f"astro_deep:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Astronomy & Space",),
        aliases=tuple(recs),
        attributes={"host": agency_or_host.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="iau-nasa-2026:deep_space",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_astronomy_exoplanets_missions_entities() -> list[CanonicalEntity]:
    """Return curated planetary probes, exoplanets, dwarf planets, and nebulae."""
    return [
        _astro_item("voyager_1", "space_mission", "Voyager 1", "NASA", 1977, pmw=5.2, fam=0.83, mem=0.49),
        _astro_item("cassini", "space_mission", "Cassini-Huygens", "NASA/ESA", 1997, pmw=3.1, fam=0.64, mem=0.76, aliases=("Cassini",)),
        _astro_item("rosetta", "space_mission", "Rosetta", "ESA", 2004, pmw=2.4, fam=0.53, mem=0.82),
        _astro_item("new_horizons", "space_mission", "New Horizons", "NASA", 2006, pmw=2.9, fam=0.61, mem=0.78),
        _astro_item("hayabusa2", "space_mission", "Hayabusa2", "JAXA", 2014, pmw=0.92, fam=0.28, mem=0.91),
        _astro_item("bepicolombo", "space_mission", "BepiColombo", "ESA/JAXA", 2018, pmw=0.41, fam=0.14, mem=0.94),
        _astro_item("giotto", "space_mission", "Giotto", "ESA", 1985, pmw=0.64, fam=0.19, mem=0.91),
        _astro_item("galileo_probe", "space_mission", "Galileo Probe", "NASA", 1989, pmw=1.8, fam=0.47, mem=0.81),
        _astro_item("juno", "space_mission", "Juno", "NASA", 2011, pmw=2.6, fam=0.58, mem=0.75),
        _astro_item("parker_solar", "space_mission", "Parker Solar Probe", "NASA", 2018, pmw=1.9, fam=0.48, mem=0.83),
        _astro_item("osiris_rex", "space_mission", "OSIRIS-REx", "NASA", 2016, pmw=1.4, fam=0.39, mem=0.88),
        _astro_item("chang_e_4", "space_mission", "Chang'e 4", "CNSA", 2018, pmw=1.2, fam=0.35, mem=0.89),
        _astro_item("mangalyaan", "space_mission", "Mangalyaan", "ISRO", 2013, pmw=0.85, fam=0.26, mem=0.93, aliases=("Mars Orbiter Mission",)),
        _astro_item("chandrayaan_3", "space_mission", "Chandrayaan-3", "ISRO", 2023, pmw=2.1, fam=0.52, mem=0.84),
        _astro_item("akatsuki", "space_mission", "Akatsuki", "JAXA", 2010, pmw=0.38, fam=0.12, mem=0.94),
        _astro_item("trappist_1e", "exoplanet", "TRAPPIST-1e", "TRAPPIST-1", 2017, pmw=1.1, fam=0.33, mem=0.90),
        _astro_item("proxima_b", "exoplanet", "Proxima Centauri b", "Proxima Centauri", 2016, pmw=1.6, fam=0.42, mem=0.86),
        _astro_item("51_pegasi_b", "exoplanet", "51 Pegasi b", "51 Pegasi", 1995, pmw=0.74, fam=0.23, mem=0.93, aliases=("Dimidium",)),
        _astro_item("kepler_186f", "exoplanet", "Kepler-186f", "Kepler-186", 2014, pmw=0.95, fam=0.29, mem=0.89),
        _astro_item("hd_189733b", "exoplanet", "HD 189733 b", "HD 189733", 2005, pmw=0.58, fam=0.18, mem=0.91),
        _astro_item("k2_18b", "exoplanet", "K2-18b", "K2-18", 2015, pmw=0.82, fam=0.24, mem=0.90),
        _astro_item("wasp_12b", "exoplanet", "WASP-12b", "WASP-12", 2008, pmw=0.44, fam=0.14, mem=0.92),
        _astro_item("gliese_581c", "exoplanet", "Gliese 581c", "Gliese 581", 2007, pmw=0.71, fam=0.22, mem=0.88),
        _astro_item("haumea", "dwarf_planet", "Haumea", "Kuiper Belt", 2004, pmw=0.89, fam=0.27, mem=0.93),
        _astro_item("makemake", "dwarf_planet", "Makemake", "Kuiper Belt", 2005, pmw=0.84, fam=0.25, mem=0.94),
        _astro_item("eris", "dwarf_planet", "Eris", "Scattered Disc", 2005, pmw=2.1, fam=0.53, mem=0.83),
        _astro_item("sedna", "dwarf_planet", "Sedna", "Oort Inner", 2003, pmw=0.76, fam=0.24, mem=0.92),
        _astro_item("gonggong", "dwarf_planet", "Gonggong", "Kuiper Belt", 2007, pmw=0.19, fam=0.07, mem=0.96),
        _astro_item("quaoar", "dwarf_planet", "Quaoar", "Kuiper Belt", 2002, pmw=0.31, fam=0.11, mem=0.95),
        _astro_item("crab_nebula", "nebula", "Crab Nebula", "Taurus", 1054, pmw=3.4, fam=0.68, mem=0.69, aliases=("Messier 1", "M1")),
        _astro_item("helix_nebula", "nebula", "Helix Nebula", "Aquarius", 1824, pmw=1.2, fam=0.34, mem=0.88, aliases=("NGC 7293",)),
        _astro_item("carina_nebula", "nebula", "Carina Nebula", "Carina", 1752, pmw=1.9, fam=0.49, mem=0.84, aliases=("NGC 3372",)),
        _astro_item("ring_nebula", "nebula", "Ring Nebula", "Lyra", 1779, pmw=1.7, fam=0.46, mem=0.85, aliases=("Messier 57",)),
        _astro_item("lagoon_nebula", "nebula", "Lagoon Nebula", "Sagittarius", 1654, pmw=0.88, fam=0.26, mem=0.89, aliases=("Messier 8",)),
        _astro_item("cat_eye_nebula", "nebula", "Cat's Eye Nebula", "Draco", 1786, pmw=0.94, fam=0.29, mem=0.91, aliases=("NGC 6543",)),
    ]
