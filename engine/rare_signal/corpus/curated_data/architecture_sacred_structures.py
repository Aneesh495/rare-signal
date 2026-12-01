"""Curated world architectural styles, domes, aqueducts, cathedrals, and sacred sites."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _arch(
    cid: str,
    etype: str,
    name: str,
    country: str,
    style: str,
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
        canonical_id=f"arch_sacred:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts", "Geography", "History & Politics"),
        aliases=tuple(recs),
        attributes={"country": country.lower(), "style": style.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.43,
        source_ref="unesco-whc-2026:architecture",
        source_license="CC-BY-3.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_architecture_sacred_structures_entities() -> list[CanonicalEntity]:
    """Return curated monuments, aqueducts, mosques, temples, and civic landmarks."""
    return [
        _arch("pont_du_gard", "aqueduct", "Pont du Gard", "France", "Roman", pmw=1.4, fam=0.42, mem=0.86),
        _arch("aqueduct_segovia", "aqueduct", "Aqueduct of Segovia", "Spain", "Roman", pmw=1.1, fam=0.35, mem=0.88),
        _arch("aqueduct_valens", "aqueduct", "Aqueduct of Valens", "Turkey", "Byzantine", pmw=0.42, fam=0.13, mem=0.94),
        _arch("great_mosque_djenne", "mosque", "Great Mosque of Djenne", "Mali", "Sudano-Sahelian", pmw=0.94, fam=0.31, mem=0.90),
        _arch("great_mosque_kairouan", "mosque", "Mosque of Uqba", "Tunisia", "Aghlabid", pmw=0.47, fam=0.15, mem=0.93, aliases=("Great Mosque of Kairouan",)),
        _arch("suleymaniye", "mosque", "Suleymaniye Mosque", "Turkey", "Ottoman", pmw=0.88, fam=0.28, mem=0.91),
        _arch("nasir_al_mulk", "mosque", "Nasir al-Mulk Mosque", "Iran", "Qajar", pmw=0.59, fam=0.19, mem=0.92, aliases=("Pink Mosque",)),
        _arch("chartres_cathedral", "cathedral", "Chartres Cathedral", "France", "Gothic", pmw=1.9, fam=0.53, mem=0.82),
        _arch("reims_cathedral", "cathedral", "Reims Cathedral", "France", "Gothic", pmw=1.2, fam=0.37, mem=0.88),
        _arch("salisbury_cathedral", "cathedral", "Salisbury Cathedral", "United Kingdom", "Early English", pmw=1.5, fam=0.44, mem=0.85),
        _arch("duomo_florence", "cathedral", "Florence Cathedral", "Italy", "Renaissance", pmw=2.8, fam=0.68, mem=0.74, aliases=("Santa Maria del Fiore",)),
        _arch("basilica_cistern", "landmark", "Basilica Cistern", "Turkey", "Byzantine", pmw=1.1, fam=0.35, mem=0.88),
        _arch("kailasa_ellora", "temple", "Kailasa Temple", "India", "Rock-cut Rashtrakuta", pmw=0.69, fam=0.22, mem=0.92),
        _arch("konark_sun", "temple", "Konark Sun Temple", "India", "Kalinga", pmw=0.63, fam=0.20, mem=0.92),
        _arch("brihadisvara", "temple", "Brihadisvara Temple", "India", "Chola", pmw=0.49, fam=0.16, mem=0.94),
        _arch("prambanan", "temple", "Prambanan", "Indonesia", "Hindu-Javanese", pmw=0.96, fam=0.31, mem=0.89),
        _arch("borobudur", "temple", "Borobudur", "Indonesia", "Shailendra", pmw=1.7, fam=0.48, mem=0.83),
        _arch("bagan_temples", "temple", "Bagan", "Myanmar", "Pagan", pmw=1.3, fam=0.40, mem=0.87),
        _arch("kinkaku_ji", "temple", "Kinkaku-ji", "Japan", "Muromachi", pmw=1.4, fam=0.42, mem=0.86, aliases=("Golden Pavilion",)),
        _arch("horyu_ji", "temple", "Horyu-ji", "Japan", "Asuka", pmw=0.62, fam=0.20, mem=0.93),
        _arch("lalibela_bete", "church", "Rock-Hewn Churches of Lalibela", "Ethiopia", "Zagwe", pmw=0.85, fam=0.27, mem=0.91, aliases=("Lalibela",)),
        _arch("stave_borgund", "church", "Borgund Stave Church", "Norway", "Stave", pmw=0.58, fam=0.19, mem=0.93),
        _arch("kizhi_pogost", "church", "Kizhi Pogost", "Russia", "Wooden Karelian", pmw=0.34, fam=0.11, mem=0.95),
        _arch("santa_prisca", "temple", "Temple of the Feathered Serpent", "Mexico", "Teotihuacan", pmw=0.55, fam=0.18, mem=0.93),
        _arch("el_castillo_chichen", "pyramid", "El Castillo", "Mexico", "Maya", pmw=1.8, fam=0.50, mem=0.83, aliases=("Temple of Kukulcan",)),
        _arch("newgrange", "monument", "Newgrange", "Ireland", "Neolithic", pmw=1.6, fam=0.46, mem=0.84),
        _arch("skara_brae", "monument", "Skara Brae", "United Kingdom", "Neolithic", pmw=1.1, fam=0.34, mem=0.88),
        _arch("gobekli_tepe", "monument", "Gobekli Tepe", "Turkey", "Pre-Pottery Neolithic", pmw=1.5, fam=0.44, mem=0.86),
        _arch("baalbek_heliopolis", "monument", "Baalbek", "Lebanon", "Roman-Phoenician", pmw=1.0, fam=0.33, mem=0.89),
        _arch("palmyra_bel", "monument", "Palmyra", "Syria", "Greco-Roman", pmw=2.1, fam=0.57, mem=0.80),
        _arch("mesa_verde_palace", "monument", "Cliff Palace", "United States", "Ancestral Puebloan", pmw=0.92, fam=0.30, mem=0.90),
        _arch("great_zimbabwe_ruins", "monument", "Great Zimbabwe", "Zimbabwe", "Dry-stone", pmw=1.4, fam=0.42, mem=0.87),
        _arch("nan_madol", "monument", "Nan Madol", "Micronesia", "Basalt Megalithic", pmw=0.46, fam=0.15, mem=0.94),
        _arch("derinkuyu", "monument", "Derinkuyu Underground City", "Turkey", "Cappadocian", pmw=0.71, fam=0.23, mem=0.91),
        _arch("fallingwater", "architecture_work", "Fallingwater", "United States", "Organic", pmw=2.3, fam=0.61, mem=0.79),
        _arch("villa_savoye", "architecture_work", "Villa Savoye", "France", "International Style", pmw=1.1, fam=0.35, mem=0.88),
        _arch("barcelona_pavilion", "architecture_work", "Barcelona Pavilion", "Spain", "Modernist", pmw=0.77, fam=0.25, mem=0.91),
        _arch("guggenheim_bilbao", "architecture_work", "Guggenheim Museum Bilbao", "Spain", "Deconstructivist", pmw=2.4, fam=0.62, mem=0.78),
        _arch("sagrada_familia", "cathedral", "Sagrada Familia", "Spain", "Catalan Modernism", pmw=5.1, fam=0.83, mem=0.46),
        _arch("palace_of_potala", "palace", "Potala Palace", "Tibet", "Tibetan Buddhist", pmw=1.7, fam=0.48, mem=0.83),
    ]
