"""Curated historic databases, compiler toolchains, logic/functional languages, and OS kernels."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _db(
    cid: str,
    etype: str,
    name: str,
    paradigm: str,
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
        canonical_id=f"comp_db:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Computing & Mathematics",),
        aliases=tuple(recs),
        attributes={"paradigm": paradigm.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="db-engines-acm-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_computing_databases_compilers_entities() -> list[CanonicalEntity]:
    """Return curated pioneering DBMS engines, compilers, and historic languages."""
    return [
        _db("system_r", "database", "System R", "relational", 1974, pmw=0.58, fam=0.18, mem=0.94),
        _db("ingres", "database", "Ingres", "relational", 1974, pmw=0.71, fam=0.22, mem=0.91),
        _db("duckdb", "database", "DuckDB", "analytical", 2019, pmw=1.8, fam=0.45, mem=0.86),
        _db("lmdb", "database", "LMDB", "bplus_mmap", 2011, pmw=0.64, fam=0.19, mem=0.90),
        _db("rocksdb", "database", "RocksDB", "lsm_tree", 2012, pmw=1.9, fam=0.48, mem=0.83),
        _db("clickhouse", "database", "ClickHouse", "columnar", 2016, pmw=1.7, fam=0.44, mem=0.84),
        _db("berkeley_db", "database", "Berkeley DB", "embedded", 1991, pmw=1.3, fam=0.38, mem=0.85),
        _db("foundationdb", "database", "FoundationDB", "distributed_kv", 2013, pmw=0.69, fam=0.21, mem=0.91),
        _db("llvm_comp", "compiler", "LLVM", "ir_toolchain", 2003, pmw=4.1, fam=0.71, mem=0.68),
        _db("gcc_comp", "compiler", "GNU Compiler Collection", "ahead_of_time", 1987, pmw=4.8, fam=0.78, mem=0.59, aliases=("GCC",)),
        _db("mlton", "compiler", "MLton", "whole_program_sml", 1997, pmw=0.22, fam=0.07, mem=0.95),
        _db("compcert", "compiler", "CompCert", "formally_verified", 2006, pmw=0.35, fam=0.11, mem=0.96),
        _db("luajit", "compiler", "LuaJIT", "tracing_jit", 2005, pmw=1.4, fam=0.39, mem=0.88),
        _db("plan_9", "operating_system", "Plan 9 from Bell Labs", "distributed", 1992, pmw=0.92, fam=0.28, mem=0.94, aliases=("Plan 9",)),
        _db("sel4", "operating_system", "seL4", "microkernel", 2009, pmw=0.49, fam=0.16, mem=0.95),
        _db("multics", "operating_system", "Multics", "timesharing", 1969, pmw=1.1, fam=0.33, mem=0.91),
        _db("templeos", "operating_system", "TempleOS", "monolithic", 2013, pmw=0.74, fam=0.24, mem=0.94),
        _db("erlang_lang", "programming_language", "Erlang", "concurrent", 1986, pmw=3.2, fam=0.66, mem=0.76),
        _db("apl_lang", "programming_language", "APL", "array", 1966, pmw=1.8, fam=0.46, mem=0.92),
        _db("forth_lang", "programming_language", "Forth", "concatenative", 1970, pmw=1.4, fam=0.39, mem=0.89),
        _db("smalltalk_lang", "programming_language", "Smalltalk", "object_message", 1972, pmw=2.4, fam=0.58, mem=0.81),
        _db("prolog_lang", "programming_language", "Prolog", "logic", 1972, pmw=2.6, fam=0.61, mem=0.79),
    ]
