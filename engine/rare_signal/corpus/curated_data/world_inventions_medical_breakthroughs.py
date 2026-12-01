"""Curated landmarks of medical science, diagnostic instruments, and public health inventions."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _med(
    cid: str,
    etype: str,
    name: str,
    discoverer: str,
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
        canonical_id=f"med_inv:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science", "History & Politics"),
        aliases=tuple(recs),
        attributes={"discoverer": discoverer.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.42,
        source_ref="nlm-history-2026:breakthroughs",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_world_inventions_medical_breakthroughs_entities() -> list[CanonicalEntity]:
    """Return curated diagnostic devices, medical procedures, and scientific breakthroughs."""
    return [
        _med("stethoscope", "invention", "Stethoscope", "Rene Laennec", 1816, pmw=4.4, fam=0.81, mem=0.52),
        _med("sphygmomanometer", "invention", "Sphygmomanometer", "Scipione Riva-Rocci", 1896, pmw=0.62, fam=0.20, mem=0.94),
        _med("ophthalmoscope", "invention", "Ophthalmoscope", "Hermann von Helmholtz", 1851, pmw=0.51, fam=0.17, mem=0.93),
        _med("laryngoscope", "invention", "Laryngoscope", "Manuel Garcia", 1854, pmw=0.47, fam=0.15, mem=0.92),
        _med("endoscope", "invention", "Endoscope", "Philipp Bozzini", 1806, pmw=2.1, fam=0.57, mem=0.79),
        _med("electrocardiograph", "invention", "Electrocardiograph", "Willem Einthoven", 1903, pmw=0.94, fam=0.31, mem=0.89, aliases=("ECG Machine", "EKG")),
        _med("electroencephalograph", "invention", "Electroencephalograph", "Hans Berger", 1924, pmw=0.73, fam=0.24, mem=0.91, aliases=("EEG",)),
        _med("iron_lung", "invention", "Iron Lung", "Philip Drinker", 1928, pmw=1.6, fam=0.46, mem=0.85, aliases=("Drinker Respirator",)),
        _med("pacemaker", "invention", "Artificial Pacemaker", "Rune Elmqvist", 1958, pmw=2.7, fam=0.67, mem=0.75, aliases=("Pacemaker",)),
        _med("hemodialysis", "invention", "Hemodialysis Machine", "Willem Kolff", 1943, pmw=0.89, fam=0.29, mem=0.90),
        _med("defibrillator", "invention", "Defibrillator", "Claude Beck", 1947, pmw=2.5, fam=0.64, mem=0.78),
        _med("mri_scanner", "invention", "Magnetic Resonance Imaging", "Paul Lauterbur", 1973, pmw=4.8, fam=0.82, mem=0.49, aliases=("MRI",)),
        _med("ct_scanner", "invention", "Computed Tomography", "Godfrey Hounsfield", 1971, pmw=3.2, fam=0.71, mem=0.68, aliases=("CAT Scan", "CT Scan")),
        _med("pulse_oximeter", "invention", "Pulse Oximeter", "Takuo Aoyagi", 1974, pmw=1.8, fam=0.50, mem=0.84),
        _med("gamma_knife", "invention", "Gamma Knife", "Lars Leksell", 1967, pmw=0.48, fam=0.15, mem=0.94),
        _med("smallpox_vaccine", "medical_breakthrough", "Smallpox Vaccine", "Edward Jenner", 1796, pmw=3.1, fam=0.70, mem=0.69),
        _med("rabies_vaccine", "medical_breakthrough", "Rabies Vaccine", "Louis Pasteur", 1885, pmw=1.9, fam=0.53, mem=0.81),
        _med("penicillin", "medical_breakthrough", "Penicillin", "Alexander Fleming", 1928, pmw=6.5, fam=0.88, mem=0.39),
        _med("streptomycin", "medical_breakthrough", "Streptomycin", "Selman Waksman", 1943, pmw=0.92, fam=0.30, mem=0.90),
        _med("ether_anesthesia", "medical_breakthrough", "Ether Anesthesia", "William Morton", 1846, pmw=0.77, fam=0.25, mem=0.91),
        _med("antiseptic_surgery", "medical_breakthrough", "Carbolic Antisepsis", "Joseph Lister", 1867, pmw=0.56, fam=0.18, mem=0.93),
        _med("insulin_isolation", "medical_breakthrough", "Insulin Therapy", "Frederick Banting", 1921, pmw=3.6, fam=0.74, mem=0.65),
        _med("oral_rehydration", "medical_breakthrough", "Oral Rehydration Therapy", "Dilip Mahalanabis", 1971, pmw=0.64, fam=0.21, mem=0.92),
        _med("apgar_score", "medical_breakthrough", "Apgar Score", "Virginia Apgar", 1952, pmw=0.88, fam=0.28, mem=0.91),
        _med("monoclonal_antibodies", "medical_breakthrough", "Hybridoma Technique", "Cesar Milstein", 1975, pmw=0.54, fam=0.17, mem=0.94),
        _med("crispr_cas9", "medical_breakthrough", "CRISPR-Cas9", "Jennifer Doudna", 2012, pmw=3.9, fam=0.76, mem=0.63),
        _med("pcr_technique", "medical_breakthrough", "Polymerase Chain Reaction", "Kary Mullis", 1983, pmw=2.9, fam=0.68, mem=0.73, aliases=("PCR",)),
        _med("sanger_sequencing", "medical_breakthrough", "Sanger Sequencing", "Frederick Sanger", 1977, pmw=0.97, fam=0.32, mem=0.89),
        _med("pap_smear", "medical_breakthrough", "Pap Test", "Georgios Papanikolaou", 1941, pmw=1.7, fam=0.48, mem=0.83, aliases=("Pap Smear",)),
        _med("boyle_air_pump", "invention", "Vacuum Air Pump", "Robert Boyle", 1659, pmw=0.43, fam=0.14, mem=0.94),
        _med("chronometer_h4", "invention", "Marine Chronometer", "John Harrison", 1759, pmw=0.91, fam=0.29, mem=0.90),
        _med("voltaic_pile", "invention", "Voltaic Pile", "Alessandro Volta", 1800, pmw=1.1, fam=0.35, mem=0.88),
        _med("daguerreotype", "invention", "Daguerreotype", "Louis Daguerre", 1839, pmw=1.4, fam=0.42, mem=0.86),
        _med("linotype", "invention", "Linotype Machine", "Ottmar Mergenthaler", 1884, pmw=0.69, fam=0.22, mem=0.92),
        _med("jacquard_loom", "invention", "Jacquard Loom", "Joseph Marie Jacquard", 1804, pmw=1.2, fam=0.37, mem=0.88),
        _med("bessemer_converter", "invention", "Bessemer Process", "Henry Bessemer", 1856, pmw=1.0, fam=0.33, mem=0.89),
        _med("haber_process", "invention", "Haber-Bosch Process", "Fritz Haber", 1909, pmw=0.87, fam=0.28, mem=0.91),
        _med("cloud_chamber", "invention", "Wilson Cloud Chamber", "Charles Wilson", 1911, pmw=0.66, fam=0.21, mem=0.92),
        _med("geiger_counter", "invention", "Geiger-Muller Counter", "Hans Geiger", 1908, pmw=2.4, fam=0.62, mem=0.77, aliases=("Geiger Counter",)),
        _med("cyclotron", "invention", "Cyclotron", "Ernest Lawrence", 1930, pmw=1.3, fam=0.39, mem=0.87),
        _med("synchrotron", "invention", "Synchrotron", "Vladimir Veksler", 1945, pmw=0.83, fam=0.26, mem=0.91),
        _med("maser_device", "invention", "Ammonia Maser", "Charles Townes", 1953, pmw=0.58, fam=0.19, mem=0.93),
        _med("atomic_clock", "invention", "Cesium Atomic Clock", "Louis Essen", 1955, pmw=1.9, fam=0.53, mem=0.81),
        _med("scanning_tunneling", "invention", "Scanning Tunneling Microscope", "Gerd Binnig", 1981, pmw=0.72, fam=0.23, mem=0.91),
        _med("lidar_sensor", "invention", "Lidar", "Malcolm Stitch", 1961, pmw=3.1, fam=0.70, mem=0.69),
    ]
