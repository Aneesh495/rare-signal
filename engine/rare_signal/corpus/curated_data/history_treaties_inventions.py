"""Curated historical inventions, ancient polities, treaties, and archaeological sites."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _hx(
    prefix: str,
    cid: str,
    etype: str,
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
        categories=("History & Antiquity",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_history_extended_entities() -> list[CanonicalEntity]:
    """Return extended historical rulers, polities, battles, and treaties."""
    return [
        _hx("ruler", "ramesses_ii", "historical_ruler", "Ramesses II", {"region": "egypt", "era": "antiquity"}, pmw=8.4, fam=0.79, mem=0.48, year=-1279),
        _hx("ruler", "hammurabi", "historical_ruler", "Hammurabi", {"region": "mesopotamia", "era": "antiquity"}, pmw=6.8, fam=0.77, mem=0.51, year=-1792),
        _hx("ruler", "chandragupta", "historical_ruler", "Chandragupta Maurya", {"region": "india", "era": "antiquity"}, pmw=2.4, fam=0.39, mem=0.83, year=-321),
        _hx("ruler", "eleanor_aquitaine", "historical_ruler", "Eleanor of Aquitaine", {"region": "europe", "era": "medieval"}, pmw=5.1, fam=0.61, mem=0.69, year=1137),
        _hx("ruler", "frederick_ii", "historical_ruler", "Frederick II", {"region": "europe", "era": "medieval"}, pmw=6.2, fam=0.65, mem=0.63, year=1220),
        _hx("ruler", "suleiman", "historical_ruler", "Suleiman the Magnificent", {"region": "ottoman", "era": "early_modern"}, pmw=6.5, fam=0.71, mem=0.58, year=1520),
        _hx("ruler", "akbar", "historical_ruler", "Akbar the Great", {"region": "india", "era": "early_modern"}, pmw=5.9, fam=0.66, mem=0.62, year=1556),
        _hx("ruler", "tamar_georgia", "historical_ruler", "Tamar of Georgia", {"region": "caucasus", "era": "medieval"}, pmw=1.4, fam=0.25, mem=0.90, year=1184),
        _hx("ruler", "wu_zetian", "historical_ruler", "Wu Zetian", {"region": "china", "era": "medieval"}, pmw=4.1, fam=0.55, mem=0.76, year=690),
        _hx("ruler", "nefertiti", "historical_ruler", "Nefertiti", {"region": "egypt", "era": "antiquity"}, pmw=7.9, fam=0.81, mem=0.46, year=-1350),
        _hx("polity", "hanseatic_league", "historical_polity", "Hanseatic League", {"continent": "europe"}, pmw=3.2, fam=0.46, mem=0.81, year=1358),
        _hx("polity", "polish_lithuanian", "historical_polity", "Polish-Lithuanian Commonwealth", {"continent": "europe"}, pmw=4.4, fam=0.54, mem=0.74, year=1569),
        _hx("polity", "maurya_empire", "historical_polity", "Maurya Empire", {"continent": "asia"}, pmw=3.8, fam=0.51, mem=0.76, year=-322),
        _hx("polity", "songhai_empire", "historical_polity", "Songhai Empire", {"continent": "africa"}, pmw=2.9, fam=0.43, mem=0.82, year=1464),
        _hx("polity", "srivijaya", "historical_polity", "Srivijaya", {"continent": "asia"}, pmw=1.1, fam=0.21, mem=0.91, year=650),
        _hx("polity", "garamantes", "historical_polity", "Garamantes", {"continent": "africa"}, pmw=0.5, fam=0.11, mem=0.94, year=-500),
        _hx("polity", "parthian_empire", "historical_polity", "Parthian Empire", {"continent": "asia"}, pmw=2.6, fam=0.39, mem=0.83, year=-247),
        _hx("event", "battle_of_waterloo", "historical_event", "Battle of Waterloo", {"kind": "battle", "continent": "europe"}, pmw=21.0, fam=0.94, mem=0.21, year=1815),
        _hx("event", "battle_of_hastings", "historical_event", "Battle of Hastings", {"kind": "battle", "continent": "europe"}, pmw=16.0, fam=0.91, mem=0.26, year=1066),
        _hx("event", "battle_of_agincourt", "historical_event", "Battle of Agincourt", {"kind": "battle", "continent": "europe"}, pmw=8.5, fam=0.76, mem=0.48, year=1415),
        _hx("event", "battle_of_lepanto", "historical_event", "Battle of Lepanto", {"kind": "battle", "continent": "europe"}, pmw=3.2, fam=0.46, mem=0.79, year=1571),
        _hx("event", "battle_of_talas", "historical_event", "Battle of Talas", {"kind": "battle", "continent": "asia"}, pmw=1.4, fam=0.26, mem=0.89, year=751),
        _hx("event", "battle_of_adwa", "historical_event", "Battle of Adwa", {"kind": "battle", "continent": "africa"}, pmw=1.9, fam=0.32, mem=0.88, year=1896),
        _hx("event", "treaty_of_utrecht", "historical_event", "Treaty of Utrecht", {"kind": "treaty", "continent": "europe"}, pmw=3.8, fam=0.49, mem=0.75, year=1713),
        _hx("event", "treaty_of_nerchinsk", "historical_event", "Treaty of Nerchinsk", {"kind": "treaty", "continent": "asia"}, pmw=0.9, fam=0.18, mem=0.92, year=1689),
        _hx("event", "treaty_of_kadesh", "historical_event", "Egyptian-Hittite peace treaty", {"kind": "treaty", "continent": "africa"}, pmw=1.2, fam=0.23, mem=0.90, year=-1259),
    ]
