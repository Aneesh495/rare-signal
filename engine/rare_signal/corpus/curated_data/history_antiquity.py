"""Curated history, antiquity, rulers, polities, and treaties registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _hist(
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
        type_rarity=0.39,
        source_ref="wikidata-cc0-snapshot-2026:history",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_history_entities() -> list[CanonicalEntity]:
    """Return curated historical rulers, polities, treaties, and battles."""
    rulers = [
        _hist("ruler", "cleopatra", "historical_ruler", "Cleopatra", {"region": "egypt", "era": "antiquity"}, pmw=24.0, fam=0.95, mem=0.18, year=-51),
        _hist("ruler", "hatshepsut", "historical_ruler", "Hatshepsut", {"region": "egypt", "era": "antiquity"}, pmw=4.1, fam=0.54, mem=0.77, year=-1478),
        _hist("ruler", "akhenaten", "historical_ruler", "Akhenaten", {"region": "egypt", "era": "antiquity"}, pmw=3.8, fam=0.51, mem=0.79, year=-1353),
        _hist("ruler", "cyrus_the_great", "historical_ruler", "Cyrus the Great", {"region": "persia", "era": "antiquity"}, pmw=7.5, fam=0.69, mem=0.58, year=-559),
        _hist("ruler", "ashoka", "historical_ruler", "Ashoka", {"region": "india", "era": "antiquity"}, pmw=6.2, fam=0.62, mem=0.64, year=-268),
        _hist("ruler", "charlemagne", "historical_ruler", "Charlemagne", {"region": "europe", "era": "medieval"}, pmw=21.0, fam=0.89, mem=0.3, year=768),
        _hist("ruler", "mansa_musa", "historical_ruler", "Mansa Musa", {"region": "west africa", "era": "medieval"}, pmw=5.8, fam=0.64, mem=0.71, year=1312),
        _hist("ruler", "saladin", "historical_ruler", "Saladin", {"region": "levant", "era": "medieval"}, pmw=12.0, fam=0.78, mem=0.49, year=1174),
        _hist("ruler", "kublai_khan", "historical_ruler", "Kublai Khan", {"region": "east asia", "era": "medieval"}, pmw=9.4, fam=0.73, mem=0.54, year=1260),
        _hist("ruler", "justinian_i", "historical_ruler", "Justinian I", {"region": "byzantium", "era": "late_antiquity"}, pmw=7.2, fam=0.66, mem=0.62, year=527),
        _hist("ruler", "boudica", "historical_ruler", "Boudica", {"region": "britain", "era": "antiquity"}, pmw=4.9, fam=0.59, mem=0.72, year=60),
        _hist("ruler", "sejong", "historical_ruler", "Sejong the Great", {"region": "korea", "era": "early_modern"}, pmw=3.2, fam=0.45, mem=0.84, year=1418),
        _hist("ruler", "zenobia", "historical_ruler", "Zenobia", {"region": "palmyra", "era": "antiquity"}, pmw=2.1, fam=0.34, mem=0.88, year=267),
        _hist("ruler", "pachacuti", "historical_ruler", "Pachacuti", {"region": "andes", "era": "medieval"}, pmw=1.8, fam=0.29, mem=0.9, year=1438),
    ]

    polities = [
        _hist("polity", "byzantine_empire", "historical_polity", "Byzantine Empire", {"continent": "europe"}, pmw=22.0, fam=0.88, mem=0.32, year=395),
        _hist("polity", "ottoman_empire", "historical_polity", "Ottoman Empire", {"continent": "asia"}, pmw=34.0, fam=0.92, mem=0.24, year=1299),
        _hist("polity", "achaemenid_empire", "historical_polity", "Achaemenid Empire", {"continent": "asia"}, pmw=4.3, fam=0.52, mem=0.76, year=-550),
        _hist("polity", "carthage", "historical_polity", "Carthage", {"continent": "africa"}, pmw=14.0, fam=0.82, mem=0.44, year=-814),
        _hist("polity", "aksum", "historical_polity", "Kingdom of Aksum", {"continent": "africa"}, pmw=1.7, fam=0.28, mem=0.91, year=100, aliases=("Axum",)),
        _hist("polity", "khmer_empire", "historical_polity", "Khmer Empire", {"continent": "asia"}, pmw=4.6, fam=0.55, mem=0.73, year=802),
        _hist("polity", "mali_empire", "historical_polity", "Mali Empire", {"continent": "africa"}, pmw=5.1, fam=0.58, mem=0.69, year=1235),
        _hist("polity", "hittite_empire", "historical_polity", "Hittite Empire", {"continent": "asia"}, pmw=3.2, fam=0.45, mem=0.81, year=-1600),
        _hist("polity", "nabataea", "historical_polity", "Nabataean Kingdom", {"continent": "asia"}, pmw=1.5, fam=0.26, mem=0.9, year=-312),
    ]

    events = [
        _hist("event", "treaty_of_westphalia", "historical_event", "Peace of Westphalia", {"kind": "treaty", "continent": "europe"}, pmw=6.8, fam=0.63, mem=0.66, year=1648, aliases=("Treaty of Westphalia",)),
        _hist("event", "treaty_of_tordesillas", "historical_event", "Treaty of Tordesillas", {"kind": "treaty", "continent": "europe"}, pmw=5.4, fam=0.57, mem=0.72, year=1494),
        _hist("event", "battle_of_thermopylae", "historical_event", "Battle of Thermopylae", {"kind": "battle", "continent": "europe"}, pmw=9.8, fam=0.81, mem=0.42, year=-480),
        _hist("event", "battle_of_cannae", "historical_event", "Battle of Cannae", {"kind": "battle", "continent": "europe"}, pmw=4.9, fam=0.55, mem=0.74, year=-216),
        _hist("event", "battle_of_kadesh", "historical_event", "Battle of Kadesh", {"kind": "battle", "continent": "asia"}, pmw=2.4, fam=0.38, mem=0.85, year=-1274),
        _hist("event", "treaty_of_waitangi", "historical_event", "Treaty of Waitangi", {"kind": "treaty", "continent": "oceania"}, pmw=6.1, fam=0.56, mem=0.75, year=1840),
        _hist("event", "magna_carta", "historical_event", "Magna Carta", {"kind": "charter", "continent": "europe"}, pmw=21.0, fam=0.91, mem=0.25, year=1215),
    ]

    return rulers + polities + events
