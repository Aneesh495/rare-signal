"""Curated human anatomy structures, cellular organelles, and pharmacology classics."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _med(
    cid: str,
    etype: str,
    name: str,
    system: str,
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
        canonical_id=f"med_bio:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Biology & Medicine",),
        aliases=tuple(recs),
        attributes={"system": system.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="terminologia-anatomica-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_medical_anatomy_pharmacology_entities() -> list[CanonicalEntity]:
    """Return curated organelles, cranial nerves, bones, and historic pharmaceuticals."""
    return [
        _med("mitochondrion", "organelle", "Mitochondrion", "bioenergetics", pmw=4.8, fam=0.87, mem=0.41, aliases=("Mitochondria",)),
        _med("golgi_apparatus", "organelle", "Golgi Apparatus", "secretion", pmw=1.8, fam=0.61, mem=0.79, aliases=("Golgi Body",)),
        _med("endoplasmic_reticulum", "organelle", "Endoplasmic Reticulum", "protein_folding", pmw=1.6, fam=0.58, mem=0.81),
        _med("lysosome", "organelle", "Lysosome", "autophagy", pmw=1.5, fam=0.52, mem=0.82),
        _med("peroxisome", "organelle", "Peroxisome", "oxidation", pmw=0.64, fam=0.22, mem=0.91),
        _med("ribosome", "organelle", "Ribosome", "translation", pmw=3.2, fam=0.76, mem=0.61),
        _med("centrosome", "organelle", "Centrosome", "cytoskeleton", pmw=0.71, fam=0.25, mem=0.89),
        _med("chloroplast", "organelle", "Chloroplast", "photosynthesis", pmw=3.4, fam=0.81, mem=0.54),
        _med("vacuole", "organelle", "Vacuole", "storage", pmw=1.9, fam=0.63, mem=0.72),
        _med("nucleolus", "organelle", "Nucleolus", "rrna", pmw=1.1, fam=0.39, mem=0.84),
        _med("hyoid_bone", "anatomy_bone", "Hyoid Bone", "neck", pmw=0.92, fam=0.31, mem=0.94),
        _med("stapes", "anatomy_bone", "Stapes", "middle_ear", pmw=0.84, fam=0.29, mem=0.93, aliases=("Stirrup Bone",)),
        _med("malleus", "anatomy_bone", "Malleus", "middle_ear", pmw=0.76, fam=0.27, mem=0.92),
        _med("incus", "anatomy_bone", "Incus", "middle_ear", pmw=0.74, fam=0.26, mem=0.92),
        _med("sphenoid", "anatomy_bone", "Sphenoid Bone", "cranium", pmw=0.58, fam=0.19, mem=0.93),
        _med("ethmoid", "anatomy_bone", "Ethmoid Bone", "cranium", pmw=0.45, fam=0.15, mem=0.94),
        _med("clavicle", "anatomy_bone", "Clavicle", "shoulder", pmw=3.1, fam=0.77, mem=0.56, aliases=("Collarbone",)),
        _med("vagus_nerve", "cranial_nerve", "Vagus Nerve", "parasympathetic", pmw=2.4, fam=0.59, mem=0.81, aliases=("Cranial Nerve X",)),
        _med("trigeminal_nerve", "cranial_nerve", "Trigeminal Nerve", "facial", pmw=1.1, fam=0.34, mem=0.88, aliases=("Cranial Nerve V",)),
        _med("trochlear_nerve", "cranial_nerve", "Trochlear Nerve", "ocular", pmw=0.32, fam=0.10, mem=0.94, aliases=("Cranial Nerve IV",)),
        _med("abducens_nerve", "cranial_nerve", "Abducens Nerve", "ocular", pmw=0.29, fam=0.09, mem=0.94, aliases=("Cranial Nerve VI",)),
        _med("hypoglossal_nerve", "cranial_nerve", "Hypoglossal Nerve", "lingual", pmw=0.34, fam=0.11, mem=0.93, aliases=("Cranial Nerve XII",)),
        _med("artemisinin", "pharmacology", "Artemisinin", "antimalarial", pmw=1.4, fam=0.37, mem=0.92),
        _med("quinine", "pharmacology", "Quinine", "antimalarial", pmw=3.2, fam=0.69, mem=0.71),
        _med("digitalis", "pharmacology", "Digoxin", "cardiac_glycoside", pmw=1.7, fam=0.44, mem=0.87, aliases=("Digitalis",)),
        _med("taxol", "pharmacology", "Paclitaxel", "antimitotic", pmw=1.3, fam=0.35, mem=0.88, aliases=("Taxol",)),
    ]
