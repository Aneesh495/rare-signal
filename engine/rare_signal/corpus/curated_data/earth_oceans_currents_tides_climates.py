"""Curated oceans, major currents, gyres, pelagic basins, and climate phenomena."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _oce(
    cid: str,
    etype: str,
    name: str,
    basin: str,
    thermal: str,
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
        canonical_id=f"ocean_cli:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography", "Science"),
        aliases=tuple(recs),
        attributes={"basin": basin.lower(), "thermal_regime": thermal.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="noaa-iho-2026:oceanography",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_earth_oceans_currents_tides_climates_entities() -> list[CanonicalEntity]:
    """Return curated ocean currents, marginal seas, trenches, and climate oscillations."""
    return [
        _oce("gulf_stream", "ocean_current", "Gulf Stream", "North Atlantic", "warm", pmw=4.3, fam=0.80, mem=0.54),
        _oce("kuroshio", "ocean_current", "Kuroshio Current", "North Pacific", "warm", pmw=0.68, fam=0.22, mem=0.92, aliases=("Black Stream",)),
        _oce("humboldt", "ocean_current", "Humboldt Current", "South Pacific", "cold", pmw=0.95, fam=0.31, mem=0.89, aliases=("Peru Current",)),
        _oce("agulhas", "ocean_current", "Agulhas Current", "Indian Ocean", "warm", pmw=0.49, fam=0.16, mem=0.94),
        _oce("benguela", "ocean_current", "Benguela Current", "South Atlantic", "cold", pmw=0.44, fam=0.14, mem=0.94),
        _oce("canary_current", "ocean_current", "Canary Current", "North Atlantic", "cold", pmw=0.39, fam=0.12, mem=0.95),
        _oce("oyashio", "ocean_current", "Oyashio Current", "North Pacific", "cold", pmw=0.35, fam=0.11, mem=0.95),
        _oce("acc_circumpolar", "ocean_current", "Antarctic Circumpolar Current", "Southern Ocean", "cold", pmw=0.72, fam=0.23, mem=0.91, aliases=("West Wind Drift",)),
        _oce("labrador_current", "ocean_current", "Labrador Current", "North Atlantic", "cold", pmw=0.81, fam=0.26, mem=0.90),
        _oce("california_current", "ocean_current", "California Current", "North Pacific", "cold", pmw=0.78, fam=0.25, mem=0.90),
        _oce("somali_current", "ocean_current", "Somali Current", "Indian Ocean", "seasonal", pmw=0.28, fam=0.09, mem=0.96),
        _oce("sargasso_sea", "marginal_sea", "Sargasso Sea", "North Atlantic", "subtropical", pmw=1.7, fam=0.48, mem=0.84),
        _oce("weddell_sea", "marginal_sea", "Weddell Sea", "Southern Ocean", "polar", pmw=0.88, fam=0.28, mem=0.90),
        _oce("ross_sea", "marginal_sea", "Ross Sea", "Southern Ocean", "polar", pmw=0.92, fam=0.30, mem=0.89),
        _oce("chukchi_sea", "marginal_sea", "Chukchi Sea", "Arctic Ocean", "polar", pmw=0.51, fam=0.17, mem=0.93),
        _oce("beaufort_sea", "marginal_sea", "Beaufort Sea", "Arctic Ocean", "polar", pmw=0.74, fam=0.24, mem=0.91),
        _oce("kara_sea", "marginal_sea", "Kara Sea", "Arctic Ocean", "polar", pmw=0.48, fam=0.15, mem=0.94),
        _oce("laptev_sea", "marginal_sea", "Laptev Sea", "Arctic Ocean", "polar", pmw=0.31, fam=0.10, mem=0.96),
        _oce("andaman_sea", "marginal_sea", "Andaman Sea", "Indian Ocean", "tropical", pmw=1.2, fam=0.37, mem=0.87),
        _oce("arafura_sea", "marginal_sea", "Arafura Sea", "Pacific Ocean", "tropical", pmw=0.29, fam=0.09, mem=0.96),
        _oce("tyrrhenian_sea", "marginal_sea", "Tyrrhenian Sea", "Mediterranean", "temperate", pmw=0.83, fam=0.26, mem=0.90),
        _oce("adriatic_sea", "marginal_sea", "Adriatic Sea", "Mediterranean", "temperate", pmw=2.3, fam=0.61, mem=0.79),
        _oce("ionian_sea", "marginal_sea", "Ionian Sea", "Mediterranean", "temperate", pmw=1.1, fam=0.35, mem=0.88),
        _oce("aegean_sea", "marginal_sea", "Aegean Sea", "Mediterranean", "temperate", pmw=3.4, fam=0.72, mem=0.67),
        _oce("levantine_sea", "marginal_sea", "Levantine Sea", "Mediterranean", "subtropical", pmw=0.26, fam=0.08, mem=0.96),
        _oce("white_sea", "marginal_sea", "White Sea", "Arctic Ocean", "polar", pmw=0.96, fam=0.31, mem=0.89),
        _oce("celebes_sea", "marginal_sea", "Celebes Sea", "Pacific Ocean", "tropical", pmw=0.45, fam=0.14, mem=0.94),
        _oce("sulu_sea", "marginal_sea", "Sulu Sea", "Pacific Ocean", "tropical", pmw=0.42, fam=0.13, mem=0.94),
        _oce("mariana_trench", "ocean_trench", "Mariana Trench", "Western Pacific", "abyssal", pmw=3.8, fam=0.76, mem=0.62, aliases=("Challenger Deep",)),
        _oce("tonga_trench", "ocean_trench", "Tonga Trench", "South Pacific", "abyssal", pmw=0.52, fam=0.17, mem=0.93),
        _oce("puerto_rico_trench", "ocean_trench", "Puerto Rico Trench", "North Atlantic", "abyssal", pmw=0.67, fam=0.21, mem=0.91),
        _oce("java_trench", "ocean_trench", "Java Trench", "Indian Ocean", "abyssal", pmw=0.61, fam=0.19, mem=0.92, aliases=("Sunda Trench",)),
        _oce("kuril_trench", "ocean_trench", "Kuril-Kamchatka Trench", "North Pacific", "abyssal", pmw=0.34, fam=0.11, mem=0.95),
        _oce("el_nino", "climate_oscillation", "El Nino", "Tropical Pacific", "warm", pmw=6.9, fam=0.89, mem=0.38, aliases=("ENSO Warm Phase",)),
        _oce("la_nina", "climate_oscillation", "La Nina", "Tropical Pacific", "cold", pmw=4.1, fam=0.78, mem=0.58),
        _oce("indian_ocean_dipole", "climate_oscillation", "Indian Ocean Dipole", "Indian Ocean", "oscillating", pmw=0.43, fam=0.14, mem=0.94, aliases=("IOD",)),
        _oce("madden_julian", "climate_oscillation", "Madden-Julian Oscillation", "Indo-Pacific", "oscillating", pmw=0.33, fam=0.10, mem=0.95, aliases=("MJO",)),
        _oce("mistral_wind", "regional_wind", "Mistral", "Mediterranean", "cold", pmw=1.3, fam=0.40, mem=0.87),
        _oce("sirocco_wind", "regional_wind", "Sirocco", "Mediterranean", "warm", pmw=0.98, fam=0.32, mem=0.89),
        _oce("chinook_wind", "regional_wind", "Chinook", "North America", "warm", pmw=2.1, fam=0.57, mem=0.80),
        _oce("katabatic_foehn", "regional_wind", "Foehn", "Central Europe", "warm", pmw=0.71, fam=0.23, mem=0.92, aliases=("Fohn",)),
        _oce("harmattan_wind", "regional_wind", "Harmattan", "West Africa", "dry", pmw=0.46, fam=0.15, mem=0.94),
        _oce("bora_wind", "regional_wind", "Bora", "Adriatic", "cold", pmw=0.55, fam=0.18, mem=0.93),
    ]
