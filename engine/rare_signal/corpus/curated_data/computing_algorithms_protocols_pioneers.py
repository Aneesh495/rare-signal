"""Curated classic algorithms, cryptographic primitives, esoteric languages, and systems pioneers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _comp_item(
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
        canonical_id=f"comp_sys:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Computing & Mathematics",),
        aliases=tuple(recs),
        attributes={"domain": domain.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="acm-turing-archive-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_computing_algorithms_protocols_entities() -> list[CanonicalEntity]:
    """Return curated data structures, consensus/crypto protocols, and computing pioneers."""
    return [
        _comp_item("bloom_filter", "data_structure", "Bloom Filter", "probabilistic", 1970, pmw=1.8, fam=0.48, mem=0.87),
        _comp_item("hyperloglog", "data_structure", "HyperLogLog", "streaming", 2007, pmw=0.72, fam=0.22, mem=0.94),
        _comp_item("skip_list", "data_structure", "Skip List", "randomized", 1989, pmw=0.94, fam=0.31, mem=0.88),
        _comp_item("suffix_automaton", "data_structure", "Suffix Automaton", "string", 1985, pmw=0.29, fam=0.09, mem=0.95),
        _comp_item("fenwick_tree", "data_structure", "Fenwick Tree", "prefix_sum", 1994, pmw=0.61, fam=0.19, mem=0.92, aliases=("Binary Indexed Tree",)),
        _comp_item("red_black_tree", "data_structure", "Red-Black Tree", "balanced_tree", 1972, pmw=1.9, fam=0.52, mem=0.79),
        _comp_item("avl_tree", "data_structure", "AVL Tree", "balanced_tree", 1962, pmw=1.7, fam=0.49, mem=0.82),
        _comp_item("trie_struct", "data_structure", "Trie", "prefix_tree", 1959, pmw=2.4, fam=0.58, mem=0.81),
        _comp_item("merkle_tree", "data_structure", "Merkle Tree", "cryptography", 1979, pmw=2.6, fam=0.55, mem=0.82),
        _comp_item("rope_ds", "data_structure", "Rope", "text_editor", 1995, pmw=0.48, fam=0.16, mem=0.92),
        _comp_item("paxos", "consensus_protocol", "Paxos", "distributed", 1989, pmw=2.1, fam=0.49, mem=0.86),
        _comp_item("raft_proto", "consensus_protocol", "Raft", "distributed", 2013, pmw=2.7, fam=0.59, mem=0.79),
        _comp_item("pbft", "consensus_protocol", "Practical Byzantine Fault Tolerance", "distributed", 1999, pmw=0.82, fam=0.23, mem=0.91, aliases=("PBFT",)),
        _comp_item("diffie_hellman", "crypto_protocol", "Diffie-Hellman", "key_exchange", 1976, pmw=3.3, fam=0.66, mem=0.76),
        _comp_item("shamir_secret", "crypto_protocol", "Shamir's Secret Sharing", "threshold", 1979, pmw=0.95, fam=0.29, mem=0.91),
        _comp_item("chacha20", "crypto_protocol", "ChaCha20", "stream_cipher", 2008, pmw=1.1, fam=0.32, mem=0.88),
        _comp_item("blake3", "crypto_protocol", "BLAKE3", "hash", 2020, pmw=0.68, fam=0.21, mem=0.89),
        _comp_item("ed25519", "crypto_protocol", "Ed25519", "signature", 2011, pmw=1.4, fam=0.39, mem=0.85),
        _comp_item("edsger_dijkstra", "cs_pioneer", "Edsger Dijkstra", "algorithms", 1972, pmw=2.9, fam=0.62, mem=0.81),
        _comp_item("barbara_liskov", "cs_pioneer", "Barbara Liskov", "oop_systems", 2008, pmw=1.5, fam=0.41, mem=0.89),
        _comp_item("leslie_lamport", "cs_pioneer", "Leslie Lamport", "distributed", 2013, pmw=2.2, fam=0.51, mem=0.86),
        _comp_item("donald_knuth", "cs_pioneer", "Donald Knuth", "algorithms", 1974, pmw=4.4, fam=0.74, mem=0.66),
        _comp_item("tony_hoare", "cs_pioneer", "Tony Hoare", "quicksort", 1980, pmw=1.7, fam=0.45, mem=0.87, aliases=("C. A. R. Hoare",)),
        _comp_item("shafi_goldwasser", "cs_pioneer", "Shafi Goldwasser", "zero_knowledge", 2012, pmw=0.91, fam=0.25, mem=0.93),
        _comp_item("silvio_micali", "cs_pioneer", "Silvio Micali", "zero_knowledge", 2012, pmw=0.87, fam=0.24, mem=0.92),
        _comp_item("radia_perlman", "cs_pioneer", "Radia Perlman", "spanning_tree", 1985, pmw=1.1, fam=0.31, mem=0.92),
        _comp_item("frances_allen", "cs_pioneer", "Frances Allen", "compilers", 2006, pmw=0.84, fam=0.23, mem=0.93),
    ]
