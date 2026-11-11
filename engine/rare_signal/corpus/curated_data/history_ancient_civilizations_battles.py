"""Curated ancient civilizations, archaeological capitals, decisive battles, and historical eras."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _hist(
    cid: str,
    etype: str,
    name: str,
    region: str,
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
        canonical_id=f"hist_civ:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics",),
        aliases=tuple(recs),
        attributes={"region": region.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="pleiades-historical-gazetteer-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_history_ancient_civilizations_battles_entities() -> list[CanonicalEntity]:
    """Return curated ancient cities, polities, and landmark battles."""
    return [
        _hist("uruk", "ancient_city", "Uruk", "Mesopotamia", -3500, pmw=1.9, fam=0.49, mem=0.87),
        _hist("ur_sumer", "ancient_city", "Ur", "Mesopotamia", -3800, pmw=3.1, fam=0.66, mem=0.74),
        _hist("hattusa", "ancient_city", "Hattusa", "Anatolia", -1650, pmw=0.61, fam=0.19, mem=0.94),
        _hist("carthage", "ancient_city", "Carthage", "Tunisia", -814, pmw=6.4, fam=0.86, mem=0.42),
        _hist("ctesiphon", "ancient_city", "Ctesiphon", "Mesopotamia", -120, pmw=0.78, fam=0.22, mem=0.92),
        _hist("axum", "ancient_city", "Aksum", "Ethiopia", 100, pmw=1.2, fam=0.34, mem=0.91, aliases=("Axum",)),
        _hist("meroe", "ancient_city", "Meroe", "Sudan", -300, pmw=0.58, fam=0.18, mem=0.94),
        _hist("tenochtitlan", "ancient_city", "Tenochtitlan", "Mexico", 1325, pmw=3.2, fam=0.71, mem=0.69),
        _hist("cahokia", "ancient_city", "Cahokia", "North America", 1050, pmw=1.1, fam=0.33, mem=0.90),
        _hist("chan_chan", "ancient_city", "Chan Chan", "Peru", 850, pmw=0.69, fam=0.21, mem=0.92),
        _hist("karakorum", "ancient_city", "Karakorum", "Mongolia", 1220, pmw=1.4, fam=0.39, mem=0.88),
        _hist("pataliputra", "ancient_city", "Pataliputra", "India", -490, pmw=0.74, fam=0.22, mem=0.92),
        _hist("marathon", "battle", "Battle of Marathon", "Greece", -490, pmw=4.3, fam=0.79, mem=0.56),
        _hist("thermopylae", "battle", "Battle of Thermopylae", "Greece", -480, pmw=4.8, fam=0.83, mem=0.49),
        _hist("gaugamela", "battle", "Battle of Gaugamela", "Mesopotamia", -331, pmw=1.7, fam=0.45, mem=0.86),
        _hist("cannae", "battle", "Battle of Cannae", "Italy", -216, pmw=2.4, fam=0.57, mem=0.80),
        _hist("zama", "battle", "Battle of Zama", "Tunisia", -202, pmw=1.3, fam=0.38, mem=0.87),
        _hist("red_cliffs", "battle", "Battle of Red Cliffs", "China", 208, pmw=0.95, fam=0.28, mem=0.91, aliases=("Chibi",)),
        _hist("ain_jalut", "battle", "Battle of Ain Jalut", "Galilee", 1260, pmw=0.51, fam=0.16, mem=0.95),
        _hist("agincourt", "battle", "Battle of Agincourt", "France", 1415, pmw=4.9, fam=0.78, mem=0.52),
        _hist("lepanto", "battle", "Battle of Lepanto", "Greece", 1571, pmw=1.6, fam=0.42, mem=0.86),
        _hist("trafalgar", "battle", "Battle of Trafalgar", "Spain", 1805, pmw=5.8, fam=0.85, mem=0.41),
        _hist("austerlitz", "battle", "Battle of Austerlitz", "Moravia", 1805, pmw=2.9, fam=0.61, mem=0.73),
        _hist("tsushima", "battle", "Battle of Tsushima", "Japan", 1905, pmw=1.4, fam=0.39, mem=0.88),
        _hist("adwa", "battle", "Battle of Adwa", "Ethiopia", 1896, pmw=0.62, fam=0.19, mem=0.94),
        _hist("kadesh_battle", "battle", "Battle of Kadesh", "Syria", -1274, pmw=0.88, fam=0.27, mem=0.92),
    ]
