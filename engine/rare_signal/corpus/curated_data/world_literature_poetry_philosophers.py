"""Curated world poetry forms, philosophical traditions, and classical literary works."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _lit_item(
    cid: str,
    etype: str,
    name: str,
    tradition: str,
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
        canonical_id=f"lit_phil:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Literature & Mythology", "History & Politics"),
        aliases=tuple(recs),
        attributes={"tradition": tradition.lower(), "year": era_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="stanford-encyclopedia-2026:world_lit",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_world_literature_poetry_philosophers_entities() -> list[CanonicalEntity]:
    """Return curated verse forms, classical epics, and global philosophers."""
    return [
        _lit_item("villanelle", "poetic_form", "Villanelle", "French", 1570, pmw=1.2, fam=0.35, mem=0.91),
        _lit_item("sestina", "poetic_form", "Sestina", "Occitan", 1190, pmw=0.68, fam=0.21, mem=0.95),
        _lit_item("ghazal", "poetic_form", "Ghazal", "Arabic", 650, pmw=1.4, fam=0.37, mem=0.92),
        _lit_item("tanka", "poetic_form", "Tanka", "Japanese", 700, pmw=1.1, fam=0.32, mem=0.90),
        _lit_item("pantoum", "poetic_form", "Pantoum", "Malay", 1829, pmw=0.34, fam=0.11, mem=0.95),
        _lit_item("rubaiyat", "poetic_form", "Rubaiyat", "Persian", 1100, pmw=0.92, fam=0.29, mem=0.91),
        _lit_item("terza_rima", "poetic_form", "Terza Rima", "Italian", 1308, pmw=0.81, fam=0.25, mem=0.90),
        _lit_item("alexandrine", "poetic_form", "Alexandrine", "French", 1170, pmw=0.94, fam=0.28, mem=0.87),
        _lit_item("popol_vuh", "classical_work", "Popol Vuh", "Maya", 1550, pmw=0.95, fam=0.31, mem=0.94),
        _lit_item("shahnameh", "classical_work", "Shahnameh", "Persian", 1010, pmw=1.1, fam=0.33, mem=0.93),
        _lit_item("tale_of_genji", "classical_work", "The Tale of Genji", "Japanese", 1008, pmw=2.4, fam=0.58, mem=0.81),
        _lit_item("epic_of_gilgamesh", "classical_work", "Epic of Gilgamesh", "Sumerian", -2100, pmw=3.2, fam=0.69, mem=0.71),
        _lit_item("kalevala", "classical_work", "Kalevala", "Finnish", 1835, pmw=0.88, fam=0.26, mem=0.92),
        _lit_item("ramayana", "classical_work", "Ramayana", "Sanskrit", -400, pmw=3.9, fam=0.73, mem=0.62),
        _lit_item("mahabharata", "classical_work", "Mahabharata", "Sanskrit", -400, pmw=3.6, fam=0.71, mem=0.64),
        _lit_item("muqaddimah", "classical_work", "Muqaddimah", "Arabic", 1377, pmw=0.62, fam=0.19, mem=0.95),
        _lit_item("pillow_book", "classical_work", "The Pillow Book", "Japanese", 1002, pmw=1.2, fam=0.36, mem=0.89),
        _lit_item("nagarjuna", "philosopher", "Nagarjuna", "Madhyamaka", 200, pmw=1.4, fam=0.34, mem=0.92),
        _lit_item("adi_shankara", "philosopher", "Adi Shankara", "Advaita Vedanta", 800, pmw=1.1, fam=0.29, mem=0.91),
        _lit_item("ibn_sina", "philosopher", "Avicenna", "Islamic Golden Age", 1020, pmw=2.7, fam=0.61, mem=0.81, aliases=("Ibn Sina",)),
        _lit_item("ibn_rushd", "philosopher", "Averroes", "Andalusian", 1180, pmw=1.9, fam=0.47, mem=0.87, aliases=("Ibn Rushd",)),
        _lit_item("maimonides", "philosopher", "Maimonides", "Sephardic", 1190, pmw=2.8, fam=0.62, mem=0.78),
        _lit_item("zhuangzi", "philosopher", "Zhuangzi", "Daoism", -300, pmw=1.8, fam=0.45, mem=0.88, aliases=("Chuang Tzu",)),
        _lit_item("spinoza", "philosopher", "Baruch Spinoza", "Rationalism", 1677, pmw=3.9, fam=0.71, mem=0.68),
        _lit_item("hannah_arendt", "philosopher", "Hannah Arendt", "Political", 1951, pmw=4.6, fam=0.75, mem=0.63),
        _lit_item("simone_weil", "philosopher", "Simone Weil", "French", 1943, pmw=2.1, fam=0.49, mem=0.87),
        _lit_item("zera_yacob", "philosopher", "Zera Yacob", "Ethiopian", 1667, pmw=0.24, fam=0.08, mem=0.97),
    ]
