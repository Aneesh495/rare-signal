"""Curated scientific instruments, classical inventions, and measurement apparatuses."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _inst(
    cid: str,
    etype: str,
    name: str,
    domain: str,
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
        canonical_id=f"sci_inst:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science & Chemistry", "History & Politics"),
        aliases=tuple(recs),
        attributes={"domain": domain.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="science-museum-2026:instruments",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_science_instruments_inventions_entities() -> list[CanonicalEntity]:
    """Return curated scientific instruments and historic inventions."""
    return [
        _inst("astrolabe", "scientific_instrument", "Astrolabe", "astronomy", -150, pmw=1.8, fam=0.49, mem=0.90),
        _inst("antikythera", "scientific_instrument", "Antikythera Mechanism", "chronometry", -100, pmw=1.4, fam=0.41, mem=0.95),
        _inst("orrey", "scientific_instrument", "Orrery", "astronomy", 1704, pmw=0.69, fam=0.22, mem=0.93),
        _inst("armillary_sphere", "scientific_instrument", "Armillary Sphere", "astronomy", -250, pmw=0.58, fam=0.18, mem=0.92),
        _inst("sextant", "scientific_instrument", "Sextant", "navigation", 1759, pmw=2.4, fam=0.62, mem=0.77),
        _inst("barometer", "scientific_instrument", "Barometer", "meteorology", 1643, pmw=4.3, fam=0.81, mem=0.48),
        _inst("hygrometer", "scientific_instrument", "Hygrometer", "meteorology", 1480, pmw=0.92, fam=0.31, mem=0.87),
        _inst("anemometer", "scientific_instrument", "Anemometer", "meteorology", 1450, pmw=1.4, fam=0.44, mem=0.83),
        _inst("calorimeter", "scientific_instrument", "Calorimeter", "thermodynamics", 1782, pmw=1.1, fam=0.36, mem=0.85),
        _inst("interferometer", "scientific_instrument", "Interferometer", "optics", 1887, pmw=1.9, fam=0.47, mem=0.84),
        _inst("cyclotron", "scientific_instrument", "Cyclotron", "nuclear_physics", 1931, pmw=1.6, fam=0.43, mem=0.87),
        _inst("bubble_chamber", "scientific_instrument", "Bubble Chamber", "particle_physics", 1952, pmw=0.78, fam=0.25, mem=0.91),
        _inst("cloud_chamber", "scientific_instrument", "Cloud Chamber", "particle_physics", 1911, pmw=1.2, fam=0.35, mem=0.88),
        _inst("mass_spectrometer", "scientific_instrument", "Mass Spectrometer", "chemistry", 1918, pmw=2.5, fam=0.57, mem=0.74),
        _inst("electroscope", "scientific_instrument", "Gold-leaf Electroscope", "electromagnetism", 1787, pmw=0.55, fam=0.19, mem=0.91, aliases=("Electroscope",)),
        _inst("galvanometer", "scientific_instrument", "Galvanometer", "electromagnetism", 1820, pmw=0.95, fam=0.31, mem=0.88),
        _inst("leyden_jar", "scientific_instrument", "Leyden Jar", "electrostatics", 1745, pmw=0.84, fam=0.28, mem=0.92),
        _inst("voltaic_pile", "scientific_instrument", "Voltaic Pile", "electrochemistry", 1799, pmw=0.79, fam=0.26, mem=0.92),
        _inst("aeolipile", "scientific_instrument", "Aeolipile", "thermodynamics", 50, pmw=0.34, fam=0.11, mem=0.96, aliases=("Hero's Engine",)),
        _inst("pyrometer", "scientific_instrument", "Pyrometer", "thermodynamics", 1782, pmw=0.48, fam=0.15, mem=0.90),
        _inst("refractometer", "scientific_instrument", "Refractometer", "optics", 1869, pmw=0.61, fam=0.19, mem=0.89),
        _inst("bolometer", "scientific_instrument", "Bolometer", "astrophysics", 1878, pmw=0.39, fam=0.12, mem=0.93),
        _inst("theodolite", "scientific_instrument", "Theodolite", "surveying", 1571, pmw=0.86, fam=0.27, mem=0.91),
    ]
