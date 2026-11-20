"""Curated Nobel, Fields Medal, and Turing Award laureates across eras."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _laur(
    cid: str,
    name: str,
    field: str,
    year: int,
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
        canonical_id=f"laur_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="nobel_laureate",
        categories=("Science & Chemistry", "Literature & Mythology"),
        aliases=tuple(recs),
        attributes={"field": field.lower(), "year": year, "country": country.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="nobelprize-archive-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_nobel_fields_turing_entities() -> list[CanonicalEntity]:
    """Return curated Nobel, Fields, and Turing laureates."""
    return [
        _laur("max_planck", "Max Planck", "physics", 1918, "Germany", pmw=3.2, fam=0.69, mem=0.68),
        _laur("niels_bohr", "Niels Bohr", "physics", 1922, "Denmark", pmw=4.1, fam=0.77, mem=0.58),
        _laur("paul_dirac", "Paul Dirac", "physics", 1933, "United Kingdom", pmw=2.4, fam=0.56, mem=0.82),
        _laur("cv_raman", "C. V. Raman", "physics", 1930, "India", pmw=1.2, fam=0.35, mem=0.90),
        _laur("hideki_yukawa", "Hideki Yukawa", "physics", 1949, "Japan", pmw=0.68, fam=0.21, mem=0.93),
        _laur("abdus_salam", "Abdus Salam", "physics", 1979, "Pakistan", pmw=1.1, fam=0.32, mem=0.91),
        _laur("donna_strickland", "Donna Strickland", "physics", 2018, "Canada", pmw=1.4, fam=0.38, mem=0.87),
        _laur("andrea_ghez", "Andrea Ghez", "physics", 2020, "United States", pmw=1.2, fam=0.34, mem=0.88),
        _laur("anne_lhuillier", "Anne L'Huillier", "physics", 2023, "France", pmw=0.81, fam=0.24, mem=0.91),
        _laur("fritz_haber", "Fritz Haber", "chemistry", 1918, "Germany", pmw=1.9, fam=0.49, mem=0.83),
        _laur("dorothy_hodgkin", "Dorothy Hodgkin", "chemistry", 1964, "United Kingdom", pmw=1.4, fam=0.39, mem=0.90),
        _laur("ahmed_zewail", "Ahmed Zewail", "chemistry", 1999, "Egypt", pmw=0.89, fam=0.26, mem=0.92),
        _laur("ada_yonath", "Ada Yonath", "chemistry", 2009, "Israel", pmw=0.94, fam=0.28, mem=0.90),
        _laur("jennifer_doudna", "Jennifer Doudna", "chemistry", 2020, "United States", pmw=2.7, fam=0.61, mem=0.77),
        _laur("emmanuelle_charpentier", "Emmanuelle Charpentier", "chemistry", 2020, "France", pmw=2.1, fam=0.52, mem=0.81),
        _laur("barbara_mcclintock", "Barbara McClintock", "medicine", 1983, "United States", pmw=1.8, fam=0.47, mem=0.88),
        _laur("santiago_ramon_y_cajal", "Santiago Ramon y Cajal", "medicine", 1906, "Spain", pmw=0.96, fam=0.29, mem=0.93),
        _laur("alexander_fleming", "Alexander Fleming", "medicine", 1945, "Scotland", pmw=4.4, fam=0.82, mem=0.49),
        _laur("gertrude_elion", "Gertrude Elion", "medicine", 1988, "United States", pmw=0.78, fam=0.24, mem=0.92),
        _laur("katalin_kariko", "Katalin Kariko", "medicine", 2023, "Hungary", pmw=2.3, fam=0.57, mem=0.79, aliases=("Katalin Karikó",)),
        _laur("selma_lagerlof", "Selma Lagerlof", "literature", 1909, "Sweden", pmw=0.84, fam=0.25, mem=0.92, aliases=("Selma Lagerlöf",)),
        _laur("sigrid_undset", "Sigrid Undset", "literature", 1928, "Norway", pmw=0.59, fam=0.18, mem=0.93),
        _laur("gabriel_mistral", "Gabriela Mistral", "literature", 1945, "Chile", pmw=1.3, fam=0.37, mem=0.90),
        _laur("grazia_deledda", "Grazia Deledda", "literature", 1926, "Italy", pmw=0.42, fam=0.13, mem=0.95),
        _laur("pearl_s_buck", "Pearl S. Buck", "literature", 1938, "United States", pmw=2.4, fam=0.61, mem=0.76),
    ]
