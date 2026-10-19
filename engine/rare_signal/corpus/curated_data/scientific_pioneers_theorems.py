"""Curated scientific pioneers, laureates, mathematical constants, and theorems."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sci_item(
    cid: str,
    etype: str,
    name: str,
    field: str,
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
        canonical_id=f"sci_pioneer:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science & Chemistry", "Mathematics & Computing"),
        aliases=tuple(recs),
        attributes={"field": field, "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.50,
        source_ref="wikidata-cc0-snapshot-2026:laureate",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_scientific_pioneers_theorems_entities() -> list[CanonicalEntity]:
    """Return curated scientists, mathematicians, theorems, and named constants."""
    return [
        _sci_item("hypatia", "mathematician", "Hypatia", "astronomy", 400, pmw=1.8, fam=0.45, mem=0.89),
        _sci_item("brahmagupta", "mathematician", "Brahmagupta", "algebra", 628, pmw=0.65, fam=0.19, mem=0.93),
        _sci_item("al_khwarizmi", "mathematician", "Al-Khwarizmi", "algebra", 820, pmw=1.7, fam=0.43, mem=0.90, aliases=("Al Khwarizmi",)),
        _sci_item("ibn_al_haytham", "scientist", "Ibn al-Haytham", "optics", 1021, pmw=0.92, fam=0.24, mem=0.92, aliases=("Alhazen",)),
        _sci_item("emmy_noether", "mathematician", "Emmy Noether", "abstract_algebra", 1918, pmw=1.6, fam=0.41, mem=0.92),
        _sci_item("sofia_kovalevskaya", "mathematician", "Sofia Kovalevskaya", "analysis", 1888, pmw=0.54, fam=0.16, mem=0.94, aliases=("Sofya Kovalevskaya",)),
        _sci_item("maryam_mirzakhani", "mathematician", "Maryam Mirzakhani", "geometry", 2014, pmw=1.3, fam=0.35, mem=0.91),
        _sci_item("ramanujan", "mathematician", "Srinivasa Ramanujan", "number_theory", 1914, pmw=3.2, fam=0.63, mem=0.82),
        _sci_item("alonzo_church", "mathematician", "Alonzo Church", "lambda_calculus", 1936, pmw=1.1, fam=0.28, mem=0.87),
        _sci_item("grace_hopper", "scientist", "Grace Hopper", "compilers", 1952, pmw=4.1, fam=0.71, mem=0.64),
        _sci_item("katherine_johnson", "mathematician", "Katherine Johnson", "orbital_mechanics", 1962, pmw=3.8, fam=0.69, mem=0.69),
        _sci_item("rosalind_franklin", "scientist", "Rosalind Franklin", "crystallography", 1953, pmw=4.4, fam=0.74, mem=0.63),
        _sci_item("lise_meitner", "scientist", "Lise Meitner", "nuclear_physics", 1938, pmw=1.7, fam=0.42, mem=0.90),
        _sci_item("chien_shiung_wu", "scientist", "Chien-Shiung Wu", "particle_physics", 1956, pmw=0.88, fam=0.24, mem=0.93),
        _sci_item("subrahmanyan_chandrasekhar", "scientist", "Subrahmanyan Chandrasekhar", "astrophysics", 1930, pmw=1.4, fam=0.36, mem=0.89),
        _sci_item("rita_levi_montalcini", "scientist", "Rita Levi-Montalcini", "neurobiology", 1986, pmw=0.96, fam=0.25, mem=0.91),
        _sci_item("tu_youyou", "scientist", "Tu Youyou", "pharmacology", 2015, pmw=1.5, fam=0.39, mem=0.89),
        _sci_item("satyendra_bose", "scientist", "Satyendra Nath Bose", "quantum_statistics", 1924, pmw=1.2, fam=0.32, mem=0.88),
        _sci_item("pierre_fermat", "mathematician", "Pierre de Fermat", "number_theory", 1637, pmw=3.5, fam=0.67, mem=0.61),
        _sci_item("sophie_germain", "mathematician", "Sophie Germain", "elasticity", 1816, pmw=0.91, fam=0.25, mem=0.92),
        _sci_item("evans_galois", "mathematician", "Evariste Galois", "group_theory", 1832, pmw=1.5, fam=0.39, mem=0.91, aliases=("Évariste Galois",)),
        _sci_item("georg_cantor", "mathematician", "Georg Cantor", "set_theory", 1874, pmw=2.4, fam=0.52, mem=0.82),
        _sci_item("kurt_godel", "mathematician", "Kurt Godel", "logic", 1931, pmw=2.9, fam=0.57, mem=0.79, aliases=("Kurt Gödel",)),
        _sci_item("john_von_neumann", "mathematician", "John von Neumann", "game_theory", 1944, pmw=4.3, fam=0.69, mem=0.66),
        _sci_item("claude_shannon", "mathematician", "Claude Shannon", "information_theory", 1948, pmw=3.7, fam=0.62, mem=0.76),
        _sci_item("noether_theorem", "theorem", "Noether's Theorem", "physics", 1918, pmw=1.1, fam=0.29, mem=0.93),
        _sci_item("bayesian_theorem", "theorem", "Bayes' Theorem", "probability", 1763, pmw=5.9, fam=0.79, mem=0.45),
        _sci_item("godel_incompleteness", "theorem", "Incompleteness Theorem", "logic", 1931, pmw=2.6, fam=0.51, mem=0.81),
        _sci_item("fermat_last", "theorem", "Fermat's Last Theorem", "number_theory", 1995, pmw=3.4, fam=0.68, mem=0.63),
        _sci_item("four_color", "theorem", "Four Color Theorem", "graph_theory", 1976, pmw=1.8, fam=0.47, mem=0.85),
        _sci_item("euler_identity", "theorem", "Euler's Identity", "complex_analysis", 1748, pmw=2.7, fam=0.59, mem=0.78),
        _sci_item("pigeonhole_principle", "theorem", "Pigeonhole Principle", "combinatorics", 1834, pmw=1.9, fam=0.49, mem=0.86),
        _sci_item("banach_tarski", "theorem", "Banach-Tarski Paradox", "measure_theory", 1924, pmw=0.94, fam=0.27, mem=0.95),
        _sci_item("cantor_diagonal", "theorem", "Cantor's Diagonal Argument", "set_theory", 1891, pmw=1.3, fam=0.34, mem=0.90),
        _sci_item("central_limit", "theorem", "Central Limit Theorem", "statistics", 1920, pmw=4.8, fam=0.71, mem=0.51),
        _sci_item("feigenbaum_constant", "math_constant", "Feigenbaum Constant", "chaos_theory", 1975, pmw=0.42, fam=0.14, mem=0.95),
        _sci_item("euler_mascheroni", "math_constant", "Euler-Mascheroni Constant", "analysis", 1734, pmw=0.51, fam=0.16, mem=0.92),
        _sci_item("golden_ratio", "math_constant", "Golden Ratio", "geometry", -300, pmw=8.1, fam=0.86, mem=0.38, aliases=("Phi",)),
        _sci_item("ramanujan_hardy", "math_constant", "Taxicab Number 1729", "number_theory", 1918, pmw=0.63, fam=0.22, mem=0.96, aliases=("Hardy-Ramanujan Number",)),
        _sci_item("champernowne", "math_constant", "Champernowne Constant", "transcendental", 1933, pmw=0.18, fam=0.07, mem=0.93),
    ]
