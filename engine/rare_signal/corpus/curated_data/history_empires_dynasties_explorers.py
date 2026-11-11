"""Curated historical empires, dynasties, maritime explorers, and trade routes."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _emp(
    cid: str,
    etype: str,
    name: str,
    region: str,
    era_year: int,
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
        canonical_id=f"hist_emp:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics",),
        aliases=tuple(recs),
        attributes={"region": region.lower(), "year": era_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="seshat-global-history-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_history_empires_dynasties_entities() -> list[CanonicalEntity]:
    """Return curated dynasties, historical empires, and navigators."""
    return [
        _emp("achaemenid", "dynasty", "Achaemenid Empire", "Persia", -550, pmw=2.1, fam=0.51, mem=0.84),
        _emp("maurya", "dynasty", "Maurya Empire", "India", -322, pmw=1.8, fam=0.46, mem=0.86),
        _emp("gupta", "dynasty", "Gupta Empire", "India", 319, pmw=1.7, fam=0.44, mem=0.85),
        _emp("tang_dynasty", "dynasty", "Tang Dynasty", "China", 618, pmw=4.2, fam=0.73, mem=0.61),
        _emp("song_dynasty", "dynasty", "Song Dynasty", "China", 960, pmw=3.5, fam=0.66, mem=0.68),
        _emp("abbasid", "dynasty", "Abbasid Caliphate", "Baghdad", 750, pmw=2.6, fam=0.55, mem=0.79),
        _emp("umayyad", "dynasty", "Umayyad Caliphate", "Damascus", 661, pmw=2.2, fam=0.49, mem=0.82),
        _emp("malian_empire", "dynasty", "Mali Empire", "West Africa", 1235, pmw=2.4, fam=0.56, mem=0.80),
        _emp("songhai", "dynasty", "Songhai Empire", "West Africa", 1464, pmw=1.5, fam=0.42, mem=0.87),
        _emp("chola", "dynasty", "Chola Dynasty", "South India", 848, pmw=1.2, fam=0.33, mem=0.91),
        _emp("khmer_empire", "dynasty", "Khmer Empire", "Cambodia", 802, pmw=2.8, fam=0.61, mem=0.75),
        _emp("majapahit", "dynasty", "Majapahit", "Java", 1293, pmw=0.95, fam=0.28, mem=0.93),
        _emp("parthian", "dynasty", "Parthian Empire", "Iran", -247, pmw=1.6, fam=0.41, mem=0.86),
        _emp("sassanid", "dynasty", "Sasanian Empire", "Iran", 224, pmw=1.4, fam=0.37, mem=0.88, aliases=("Sassanid Empire",)),
        _emp("zheng_he", "explorer", "Zheng He", "China", 1405, pmw=2.9, fam=0.63, mem=0.82),
        _emp("ibn_battuta", "explorer", "Ibn Battuta", "Morocco", 1325, pmw=2.7, fam=0.59, mem=0.85),
        _emp("pytheas", "explorer", "Pytheas", "Massalia", -325, pmw=0.62, fam=0.19, mem=0.94),
        _emp("vasco_da_gama", "explorer", "Vasco da Gama", "Portugal", 1498, pmw=5.1, fam=0.84, mem=0.42),
        _emp("roald_amundsen", "explorer", "Roald Amundsen", "Norway", 1911, pmw=3.2, fam=0.71, mem=0.69),
        _emp("ernest_shackleton", "explorer", "Ernest Shackleton", "Ireland/UK", 1914, pmw=4.4, fam=0.78, mem=0.55),
        _emp("hanno_navigator", "explorer", "Hanno the Navigator", "Carthage", -500, pmw=0.48, fam=0.15, mem=0.94),
        _emp("neil_armstrong", "explorer", "Neil Armstrong", "United States", 1969, pmw=14.2, fam=0.97, mem=0.18),
        _emp("valentina_tereshkova", "explorer", "Valentina Tereshkova", "USSR", 1963, pmw=2.6, fam=0.63, mem=0.77),
        _emp("yuri_gagarin", "explorer", "Yuri Gagarin", "USSR", 1961, pmw=6.8, fam=0.88, mem=0.39),
    ]
