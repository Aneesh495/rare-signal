"""Curated scientific pioneers, mathematical theorems, conjectures, and algorithms."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sc_law(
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
        canonical_id=f"sci_law:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=(category,),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}_pioneers",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_physics_math_pioneers_entities() -> list[CanonicalEntity]:
    """Return extended mathematicians, scientists, theorems, and algorithms."""
    return [
        _sc_law("euclid", "scientist_or_mathematician", "Computing & Mathematics", "Euclid", {"field": "mathematics"}, pmw=14.0, fam=0.92, mem=0.25, year=-300),
        _sc_law("archimedes", "scientist_or_mathematician", "Computing & Mathematics", "Archimedes", {"field": "mathematics"}, pmw=16.0, fam=0.94, mem=0.21, year=-287),
        _sc_law("hypatia", "scientist_or_mathematician", "Computing & Mathematics", "Hypatia", {"field": "mathematics"}, pmw=3.8, fam=0.54, mem=0.77, year=360),
        _sc_law("al_khwarizmi", "scientist_or_mathematician", "Computing & Mathematics", "Al-Khwarizmi", {"field": "mathematics"}, pmw=2.9, fam=0.46, mem=0.84, year=780),
        _sc_law("euler", "scientist_or_mathematician", "Computing & Mathematics", "Leonhard Euler", {"field": "mathematics"}, pmw=11.0, fam=0.84, mem=0.41, year=1707, aliases=("Euler",)),
        _sc_law("gauss", "scientist_or_mathematician", "Computing & Mathematics", "Carl Friedrich Gauss", {"field": "mathematics"}, pmw=12.0, fam=0.86, mem=0.38, year=1777, aliases=("Gauss",)),
        _sc_law("sophie_germain", "scientist_or_mathematician", "Computing & Mathematics", "Sophie Germain", {"field": "mathematics"}, pmw=2.4, fam=0.41, mem=0.85, year=1776),
        _sc_law("kovalevskaya", "scientist_or_mathematician", "Computing & Mathematics", "Sofia Kovalevskaya", {"field": "mathematics"}, pmw=1.6, fam=0.30, mem=0.89, year=1850),
        _sc_law("galois", "scientist_or_mathematician", "Computing & Mathematics", "Evariste Galois", {"field": "mathematics"}, pmw=3.2, fam=0.49, mem=0.79, year=1811),
        _sc_law("alan_turing", "scientist_or_mathematician", "Computing & Mathematics", "Alan Turing", {"field": "computing"}, pmw=21.0, fam=0.95, mem=0.19, year=1912),
        _sc_law("grace_hopper", "scientist_or_mathematician", "Computing & Mathematics", "Grace Hopper", {"field": "computing"}, pmw=9.8, fam=0.82, mem=0.44, year=1906),
        _sc_law("claude_shannon", "scientist_or_mathematician", "Computing & Mathematics", "Claude Shannon", {"field": "computing"}, pmw=6.8, fam=0.72, mem=0.59, year=1916),
        _sc_law("maryam_mirzakhani", "scientist_or_mathematician", "Computing & Mathematics", "Maryam Mirzakhani", {"field": "mathematics"}, pmw=2.1, fam=0.38, mem=0.87, year=1977),
        _sc_law("katherine_johnson", "scientist_or_mathematician", "Computing & Mathematics", "Katherine Johnson", {"field": "mathematics"}, pmw=7.4, fam=0.77, mem=0.51, year=1918),
        _sc_law("galileo", "scientist_or_mathematician", "Science & Chemistry", "Galileo Galilei", {"field": "physics"}, pmw=28.0, fam=0.97, mem=0.14, year=1564),
        _sc_law("faraday", "scientist_or_mathematician", "Science & Chemistry", "Michael Faraday", {"field": "physics"}, pmw=14.0, fam=0.89, mem=0.31, year=1791),
        _sc_law("meitner", "scientist_or_mathematician", "Science & Chemistry", "Lise Meitner", {"field": "physics"}, pmw=3.8, fam=0.54, mem=0.78, year=1878),
        _sc_law("chien_shiung_wu", "scientist_or_mathematician", "Science & Chemistry", "Chien-Shiung Wu", {"field": "physics"}, pmw=2.2, fam=0.39, mem=0.88, year=1912),
        _sc_law("collatz", "mathematical_concept", "Computing & Mathematics", "Collatz conjecture", {"kind": "conjecture"}, pmw=1.8, fam=0.36, mem=0.86, year=1937),
        _sc_law("riemann_hyp", "mathematical_concept", "Computing & Mathematics", "Riemann hypothesis", {"kind": "conjecture"}, pmw=4.1, fam=0.59, mem=0.69, year=1859),
        _sc_law("goldbach", "mathematical_concept", "Computing & Mathematics", "Goldbach's conjecture", {"kind": "conjecture"}, pmw=2.9, fam=0.48, mem=0.77, year=1742),
        _sc_law("fermat_last", "mathematical_concept", "Computing & Mathematics", "Fermat's Last Theorem", {"kind": "theorem"}, pmw=6.2, fam=0.74, mem=0.55, year=1637),
        _sc_law("bayes_theorem", "mathematical_concept", "Computing & Mathematics", "Bayes' theorem", {"kind": "theorem"}, pmw=8.4, fam=0.79, mem=0.47, year=1763),
        _sc_law("kruskal", "algorithm", "Computing & Mathematics", "Kruskal's algorithm", {"domain": "graph"}, pmw=2.1, fam=0.41, mem=0.79, year=1956),
        _sc_law("prim", "algorithm", "Computing & Mathematics", "Prim's algorithm", {"domain": "graph"}, pmw=2.3, fam=0.43, mem=0.77, year=1957),
        _sc_law("knuth_morris_pratt", "algorithm", "Computing & Mathematics", "Knuth-Morris-Pratt algorithm", {"domain": "string"}, pmw=1.6, fam=0.33, mem=0.86, year=1977),
        _sc_law("kadane", "algorithm", "Computing & Mathematics", "Kadane's algorithm", {"domain": "dynamic_programming"}, pmw=1.4, fam=0.29, mem=0.87, year=1984),
        _sc_law("strassen", "algorithm", "Computing & Mathematics", "Strassen algorithm", {"domain": "linear_algebra"}, pmw=1.1, fam=0.23, mem=0.89, year=1969),
    ]
