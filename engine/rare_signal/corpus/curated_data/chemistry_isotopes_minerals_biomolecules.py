"""Curated essential amino acids, coenzymes, crystal minerals, allotropes, and superalloys."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _chem_item(
    cid: str,
    etype: str,
    name: str,
    group: str,
    formula: str,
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
        canonical_id=f"chem_bio:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science & Chemistry", "Biology & Medicine"),
        aliases=tuple(recs),
        attributes={"group": group.lower(), "formula": formula},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="iupac-goldbook-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_chemistry_isotopes_minerals_entities() -> list[CanonicalEntity]:
    """Return curated amino acids, allotropes, silicate minerals, and coenzymes."""
    return [
        _chem_item("tryptophan", "amino_acid", "Tryptophan", "aromatic", "C11H12N2O2", pmw=4.2, fam=0.73, mem=0.61),
        _chem_item("phenylalanine", "amino_acid", "Phenylalanine", "aromatic", "C9H11NO2", pmw=2.9, fam=0.61, mem=0.74),
        _chem_item("methionine", "amino_acid", "Methionine", "sulfur", "C5H11NO2S", pmw=1.8, fam=0.45, mem=0.84),
        _chem_item("histidine", "amino_acid", "Histidine", "basic", "C6H9N3O2", pmw=1.6, fam=0.41, mem=0.86),
        _chem_item("isoleucine", "amino_acid", "Isoleucine", "branched", "C6H13NO2", pmw=1.4, fam=0.38, mem=0.87),
        _chem_item("threonine", "amino_acid", "Threonine", "polar", "C4H9NO3", pmw=1.3, fam=0.36, mem=0.88),
        _chem_item("valine", "amino_acid", "Valine", "branched", "C5H11NO2", pmw=1.9, fam=0.48, mem=0.82),
        _chem_item("leucine", "amino_acid", "Leucine", "branched", "C6H13NO2", pmw=2.5, fam=0.56, mem=0.77),
        _chem_item("selenocysteine", "amino_acid", "Selenocysteine", "selenoprotein", "C3H7NO2Se", pmw=0.34, fam=0.11, mem=0.96),
        _chem_item("pyrrolysine", "amino_acid", "Pyrrolysine", "archaea", "C12H21N3O3", pmw=0.22, fam=0.07, mem=0.97),
        _chem_item("graphene", "allotrope", "Graphene", "carbon", "C", pmw=4.8, fam=0.76, mem=0.58),
        _chem_item("buckminsterfullerene", "allotrope", "Buckminsterfullerene", "carbon", "C60", pmw=0.71, fam=0.24, mem=0.95, aliases=("Buckyball",)),
        _chem_item("lonsdaleite", "allotrope", "Lonsdaleite", "carbon", "C", pmw=0.18, fam=0.06, mem=0.96, aliases=("Hexagonal Diamond",)),
        _chem_item("ozone", "allotrope", "Ozone", "oxygen", "O3", pmw=12.1, fam=0.92, mem=0.25),
        _chem_item("white_phosphorus", "allotrope", "White Phosphorus", "phosphorus", "P4", pmw=2.7, fam=0.59, mem=0.75),
        _chem_item("rhombic_sulfur", "allotrope", "Rhombic Sulfur", "sulfur", "S8", pmw=0.31, fam=0.10, mem=0.91),
        _chem_item("olivine", "mineral", "Olivine", "silicate", "(Mg,Fe)2SiO4", pmw=1.7, fam=0.43, mem=0.85, aliases=("Peridot",)),
        _chem_item("feldspar", "mineral", "Feldspar", "tectosilicate", "KAlSi3O8", pmw=3.2, fam=0.61, mem=0.73),
        _chem_item("kyanite", "mineral", "Kyanite", "nesosilicate", "Al2SiO5", pmw=0.48, fam=0.15, mem=0.93),
        _chem_item("cassiterite", "mineral", "Cassiterite", "oxide", "SnO2", pmw=0.36, fam=0.11, mem=0.94),
        _chem_item("wolframite", "mineral", "Wolframite", "tungstate", "(Fe,Mn)WO4", pmw=0.29, fam=0.09, mem=0.95),
        _chem_item("sphalerite", "mineral", "Sphalerite", "sulfide", "ZnS", pmw=0.54, fam=0.16, mem=0.92),
        _chem_item("barite", "mineral", "Barite", "sulfate", "BaSO4", pmw=0.79, fam=0.23, mem=0.88, aliases=("Baryte",)),
        _chem_item("azurite", "mineral", "Azurite", "carbonate", "Cu3(CO3)2(OH)2", pmw=0.88, fam=0.27, mem=0.90),
        _chem_item("malachite", "mineral", "Malachite", "carbonate", "Cu2CO3(OH)2", pmw=2.2, fam=0.54, mem=0.79),
        _chem_item("fluorite", "mineral", "Fluorite", "halide", "CaF2", pmw=1.9, fam=0.47, mem=0.82, aliases=("Fluorspar",)),
        _chem_item("cinnabar", "mineral", "Cinnabar", "sulfide", "HgS", pmw=1.4, fam=0.39, mem=0.90),
        _chem_item("stibnite", "mineral", "Stibnite", "sulfide", "Sb2S3", pmw=0.31, fam=0.10, mem=0.94),
        _chem_item("nad_plus", "coenzyme", "Nicotinamide Adenine Dinucleotide", "redox", "C21H27N7O14P2", pmw=1.3, fam=0.34, mem=0.87, aliases=("NAD+",)),
        _chem_item("flavin_mononucleotide", "coenzyme", "Flavin Adenine Dinucleotide", "redox", "C27H33N9O15P2", pmw=0.78, fam=0.21, mem=0.89, aliases=("FAD",)),
        _chem_item("thiamine_pyrophosphate", "coenzyme", "Thiamine Pyrophosphate", "vitamin_b1", "C12H19N4O7P2S", pmw=0.39, fam=0.12, mem=0.92, aliases=("TPP",)),
        _chem_item("pyridoxal_phosphate", "coenzyme", "Pyridoxal Phosphate", "vitamin_b6", "C8H10NO6P", pmw=0.45, fam=0.14, mem=0.91, aliases=("PLP",)),
    ]
