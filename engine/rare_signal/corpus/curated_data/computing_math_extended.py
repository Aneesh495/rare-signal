"""Extended computing, algorithms, mathematical concepts, and culinary entities."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _cm(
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
        type_rarity=0.42,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_computing_math_extended_entities() -> list[CanonicalEntity]:
    """Return classic algorithms, data structures, math concepts, and culinary additions."""
    algos = [
        _cm("algo", "quicksort", "algorithm", "Computing & Mathematics", "Quicksort", {"domain": "sorting"}, pmw=6.2, fam=0.76, mem=0.52, year=1959),
        _cm("algo", "dijkstra", "algorithm", "Computing & Mathematics", "Dijkstra's algorithm", {"domain": "graph"}, pmw=7.8, fam=0.79, mem=0.49, year=1956),
        _cm("algo", "bellman_ford", "algorithm", "Computing & Mathematics", "Bellman-Ford algorithm", {"domain": "graph"}, pmw=2.1, fam=0.39, mem=0.81, year=1958),
        _cm("algo", "floyd_warshall", "algorithm", "Computing & Mathematics", "Floyd-Warshall algorithm", {"domain": "graph"}, pmw=1.8, fam=0.34, mem=0.84, year=1962),
        _cm("algo", "karatsuba", "algorithm", "Computing & Mathematics", "Karatsuba algorithm", {"domain": "arithmetic"}, pmw=1.2, fam=0.24, mem=0.89, year=1960),
        _cm("algo", "tarjan_scc", "algorithm", "Computing & Mathematics", "Tarjan's algorithm", {"domain": "graph"}, pmw=1.4, fam=0.27, mem=0.87, year=1972),
        _cm("algo", "bloom_filter", "algorithm", "Computing & Mathematics", "Bloom filter", {"domain": "probabilistic"}, pmw=4.1, fam=0.58, mem=0.69, year=1970),
        _cm("algo", "hyperloglog", "algorithm", "Computing & Mathematics", "HyperLogLog", {"domain": "probabilistic"}, pmw=1.5, fam=0.29, mem=0.88, year=2007),
        _cm("algo", "aho_corasick", "algorithm", "Computing & Mathematics", "Aho-Corasick algorithm", {"domain": "string"}, pmw=1.1, fam=0.22, mem=0.90, year=1975),
        _cm("algo", "boyer_moore", "algorithm", "Computing & Mathematics", "Boyer-Moore algorithm", {"domain": "string"}, pmw=1.7, fam=0.33, mem=0.84, year=1977),
    ]

    math_concepts = [
        _cm("math", "mobius_strip", "mathematical_concept", "Computing & Mathematics", "Mobius strip", {"kind": "topology"}, pmw=5.8, fam=0.78, mem=0.49, year=1858),
        _cm("math", "klein_bottle", "mathematical_concept", "Computing & Mathematics", "Klein bottle", {"kind": "topology"}, pmw=3.2, fam=0.54, mem=0.76, year=1882),
        _cm("math", "cantor_set", "mathematical_concept", "Computing & Mathematics", "Cantor set", {"kind": "topology"}, pmw=2.4, fam=0.43, mem=0.81, year=1883),
        _cm("math", "menger_sponge", "mathematical_concept", "Computing & Mathematics", "Menger sponge", {"kind": "fractal"}, pmw=1.1, fam=0.23, mem=0.90, year=1926),
        _cm("math", "gomboc", "mathematical_concept", "Computing & Mathematics", "Gomboc", {"kind": "polyhedron"}, pmw=0.9, fam=0.19, mem=0.94, year=2006),
        _cm("math", "rhombic_dodecahedron", "mathematical_concept", "Computing & Mathematics", "Rhombic dodecahedron", {"kind": "polyhedron"}, pmw=0.6, fam=0.14, mem=0.91),
        _cm("plang", "fortran", "programming_language", "Computing & Mathematics", "Fortran", {"paradigm": "imperative"}, pmw=19.0, fam=0.88, mem=0.33, year=1957),
        _cm("plang", "lisp", "programming_language", "Computing & Mathematics", "Lisp", {"paradigm": "functional"}, pmw=14.0, fam=0.81, mem=0.42, year=1958),
        _cm("plang", "smalltalk", "programming_language", "Computing & Mathematics", "Smalltalk", {"paradigm": "oop"}, pmw=4.9, fam=0.58, mem=0.68, year=1972),
        _cm("plang", "elixir", "programming_language", "Computing & Mathematics", "Elixir", {"paradigm": "functional"}, pmw=7.1, fam=0.64, mem=0.61, year=2011),
    ]

    culinary = [
        _cm("food", "manchego", "food_item", "Food & Culinary", "Manchego", {"kind": "cheese", "continent": "europe"}, pmw=3.2, fam=0.56, mem=0.69),
        _cm("food", "gruyere", "food_item", "Food & Culinary", "Gruyere", {"kind": "cheese", "continent": "europe"}, pmw=5.1, fam=0.71, mem=0.54),
        _cm("food", "comte", "food_item", "Food & Culinary", "Comte", {"kind": "cheese", "continent": "europe"}, pmw=2.4, fam=0.45, mem=0.77),
        _cm("food", "paneer", "food_item", "Food & Culinary", "Paneer", {"kind": "cheese", "continent": "asia"}, pmw=6.8, fam=0.75, mem=0.50),
        _cm("food", "galangal", "food_item", "Food & Culinary", "Galangal", {"kind": "spice", "continent": "asia"}, pmw=1.4, fam=0.29, mem=0.87),
        _cm("food", "fenugreek", "food_item", "Food & Culinary", "Fenugreek", {"kind": "spice", "continent": "asia"}, pmw=3.1, fam=0.51, mem=0.74),
        _cm("food", "annatto", "food_item", "Food & Culinary", "Annatto", {"kind": "spice", "continent": "south america"}, pmw=1.6, fam=0.31, mem=0.85),
        _cm("food", "farfalle", "food_item", "Food & Culinary", "Farfalle", {"kind": "pasta", "continent": "europe"}, pmw=3.8, fam=0.62, mem=0.64),
        _cm("food", "bucatini", "food_item", "Food & Culinary", "Bucatini", {"kind": "pasta", "continent": "europe"}, pmw=2.2, fam=0.43, mem=0.79),
        _cm("food", "fregola", "food_item", "Food & Culinary", "Fregola", {"kind": "pasta", "continent": "europe"}, pmw=0.6, fam=0.14, mem=0.92),
    ]

    return algos + math_concepts + culinary
