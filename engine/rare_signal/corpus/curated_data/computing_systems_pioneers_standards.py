"""Curated internet RFC standards, classic filesystems, hardware architectures, and pioneers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sys(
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
        canonical_id=f"comp_std:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Computing & Mathematics",),
        aliases=tuple(recs),
        attributes={"domain": domain.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="ieee-rfc-history-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_computing_systems_standards_entities() -> list[CanonicalEntity]:
    """Return curated filesystems, ISAs, character encodings, and computing milestones."""
    return [
        _sys("zfs_fs", "filesystem", "ZFS", "copy_on_write", 2005, pmw=1.8, fam=0.49, mem=0.85),
        _sys("btrfs_fs", "filesystem", "Btrfs", "copy_on_write", 2009, pmw=1.4, fam=0.41, mem=0.86),
        _sys("ext4_fs", "filesystem", "ext4", "journaling", 2008, pmw=2.3, fam=0.58, mem=0.77),
        _sys("plan9_9p", "network_protocol", "9P Protocol", "distributed_fs", 1992, pmw=0.38, fam=0.12, mem=0.95),
        _sys("bgp_routing", "network_protocol", "Border Gateway Protocol", "internet_routing", 1989, pmw=2.1, fam=0.52, mem=0.83, aliases=("BGP",)),
        _sys("quic_proto", "network_protocol", "QUIC", "transport", 2012, pmw=1.9, fam=0.48, mem=0.84),
        _sys("gopher_proto", "network_protocol", "Gopher", "hypertext", 1991, pmw=2.4, fam=0.59, mem=0.83),
        _sys("utf8_enc", "encoding_standard", "UTF-8", "unicode", 1992, pmw=6.8, fam=0.86, mem=0.41),
        _sys("ebcdic", "encoding_standard", "EBCDIC", "mainframe", 1963, pmw=0.92, fam=0.29, mem=0.94),
        _sys("ieee_754", "encoding_standard", "IEEE 754", "floating_point", 1985, pmw=1.9, fam=0.51, mem=0.85),
        _sys("risc_v", "instruction_set", "RISC-V", "open_isa", 2010, pmw=2.8, fam=0.61, mem=0.79),
        _sys("sparc_isa", "instruction_set", "SPARC", "risc", 1987, pmw=1.6, fam=0.43, mem=0.86),
        _sys("mips_isa", "instruction_set", "MIPS", "risc", 1985, pmw=2.7, fam=0.59, mem=0.77),
        _sys("transputer", "instruction_set", "INMOS Transputer", "parallel", 1985, pmw=0.29, fam=0.09, mem=0.96),
        _sys("ken_thompson", "cs_pioneer_ext", "Ken Thompson", "unix_utf8", 1983, pmw=2.9, fam=0.63, mem=0.81),
        _sys("dennis_ritchie", "cs_pioneer_ext", "Dennis Ritchie", "c_unix", 1983, pmw=3.2, fam=0.68, mem=0.76),
        _sys("barbara_liskov_ext", "cs_pioneer_ext", "Niklaus Wirth", "pascal", 1984, pmw=1.4, fam=0.39, mem=0.89),
        _sys("kristen_nygaard", "cs_pioneer_ext", "Kristen Nygaard", "simula", 2001, pmw=0.49, fam=0.15, mem=0.93),
        _sys("ole_johan_dahl", "cs_pioneer_ext", "Ole-Johan Dahl", "simula", 2001, pmw=0.47, fam=0.14, mem=0.93),
        _sys("john_backus", "cs_pioneer_ext", "John Backus", "fortran_bnf", 1977, pmw=1.5, fam=0.42, mem=0.88),
    ]
