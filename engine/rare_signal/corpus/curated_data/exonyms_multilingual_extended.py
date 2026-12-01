"""Extended multilingual geographic and historical exonym registry across six languages."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _exo(
    cid: str,
    etype: str,
    name: str,
    continent: str,
    exonyms: dict[str, tuple[str, ...]],
    *,
    pmw: float,
    fam: float,
    mem: float,
) -> CanonicalEntity:
    recs: list[AliasRecord] = [
        AliasRecord(surface=name, normalized=fold_unicode(name), language="en")
    ]
    for lang, forms in exonyms.items():
        for surface in forms:
            recs.append(AliasRecord(surface=surface, normalized=fold_unicode(surface), language=lang))
    return CanonicalEntity(
        canonical_id=f"exonym:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography", "Linguistics & Wordplay"),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), "exonym_count": len(recs) - 1},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.39,
        source_ref="ungegn-2026:exonyms",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


MULTILINGUAL_EXONYM_INDEX: dict[str, dict[str, tuple[str, ...]]] = {
    "Vienna": {"de": ("Wien",), "es": ("Viena",), "fr": ("Vienne",), "it": ("Vienna",), "ar": ("فيينا",), "ja": ("ウィーン",)},
    "Prague": {"de": ("Prag",), "es": ("Praga",), "fr": ("Prague",), "it": ("Praga",), "cs": ("Praha",), "ja": ("プラハ",)},
    "Warsaw": {"de": ("Warschau",), "es": ("Varsovia",), "fr": ("Varsovie",), "it": ("Varsavia",), "pl": ("Warszawa",), "ja": ("ワルシャワ",)},
    "Munich": {"de": ("Muenchen", "München"), "es": ("Munich",), "fr": ("Munich",), "it": ("Monaco di Baviera",), "ja": ("ミュンヘン",)},
    "Cologne": {"de": ("Koeln", "Köln"), "es": ("Colonia",), "fr": ("Cologne",), "it": ("Colonia",), "nl": ("Keulen",)},
    "Nuremberg": {"de": ("Nuernberg", "Nürnberg"), "es": ("Nuremberg",), "fr": ("Nuremberg",), "it": ("Norimberga",)},
    "Brussels": {"fr": ("Bruxelles",), "nl": ("Brussel",), "de": ("Bruessel", "Brüssel"), "es": ("Bruselas",), "it": ("Bruxelles",)},
    "Ghent": {"nl": ("Gent",), "fr": ("Gand",), "es": ("Gante",), "it": ("Gand",), "de": ("Gent",)},
    "Bruges": {"nl": ("Brugge",), "fr": ("Bruges",), "es": ("Brujas",), "de": ("Bruegge", "Brügge"), "it": ("Bruges",)},
    "Antwerp": {"nl": ("Antwerpen",), "fr": ("Anvers",), "es": ("Amberes",), "it": ("Anversa",), "de": ("Antwerpen",)},
    "Geneva": {"fr": ("Geneve", "Genève"), "de": ("Genf",), "it": ("Ginevra",), "es": ("Ginebra",)},
    "Basel": {"fr": ("Bale", "Bâle"), "it": ("Basilea",), "es": ("Basilea",), "de": ("Basel",)},
    "Zurich": {"de": ("Zuerich", "Zürich"), "fr": ("Zurich",), "it": ("Zurigo",), "es": ("Zurich",)},
    "Milan": {"it": ("Milano",), "de": ("Mailand",), "es": ("Milan",), "fr": ("Milan",), "ja": ("ミラノ",)},
    "Venice": {"it": ("Venezia",), "de": ("Venedig",), "es": ("Venecia",), "fr": ("Venise",), "ja": ("ヴェネツィア",)},
    "Florence": {"it": ("Firenze",), "de": ("Florenz",), "es": ("Florencia",), "fr": ("Florence",)},
        "Naples": {"it": ("Napoli",), "de": ("Neapel",), "es": ("Napoles",), "fr": ("Naples",)},
    "Turin": {"it": ("Torino",), "es": ("Turin",), "fr": ("Turin",), "de": ("Turin",)},
    "Lisbon": {"pt": ("Lisboa",), "es": ("Lisboa",), "fr": ("Lisbonne",), "de": ("Lissabon",), "it": ("Lisbona",)},
    "Seville": {"es": ("Sevilla",), "fr": ("Seville",), "it": ("Siviglia",), "de": ("Sevilla",)},
    "Thessaloniki": {"el": ("Thessaloniki",), "fr": ("Salonique",), "es": ("Salonica",), "it": ("Salonicco",), "tr": ("Selanik",)},
    "Belgrade": {"sr": ("Beograd",), "de": ("Belgrad",), "fr": ("Belgrade",), "es": ("Belgrado",), "it": ("Belgrado",)},
    "Bucharest": {"ro": ("Bucuresti",), "de": ("Bukarest",), "fr": ("Bucarest",), "es": ("Bucarest",), "it": ("Bucarest",)},
    "Krakow": {"pl": ("Krakow",), "de": ("Krakau",), "fr": ("Cracovie",), "es": ("Cracovia",), "it": ("Cracovia",)},
    "Gdansk": {"pl": ("Gdansk",), "de": ("Danzig",), "fr": ("Gdansk",), "es": ("Gdansk",)},
    "Tallinn": {"et": ("Tallinn",), "de": ("Reval",), "ru": ("Tallin",), "fr": ("Tallinn",)},
    "Aachen": {"de": ("Aachen",), "fr": ("Aix-la-Chapelle",), "es": ("Aquisgran",), "it": ("Aquisgrana",), "nl": ("Aken",)},
    "Trier": {"de": ("Trier",), "fr": ("Treves",), "es": ("Treveris",), "it": ("Treviri",)},
    "Regensburg": {"de": ("Regensburg",), "fr": ("Ratisbonne",), "es": ("Ratisbona",), "it": ("Ratisbona",)},
    "Lake Geneva": {"fr": ("Lac Leman",), "de": ("Genfersee",), "it": ("Lago di Ginevra",), "es": ("Lago Leman",)},
}


def load_exonyms_multilingual_entities() -> list[CanonicalEntity]:
    """Return curated geographic entities enriched with European and Asian exonyms."""
    spec_rows: list[tuple[str, str, str, str, float, float, float]] = [
        ("vienna_exo", "city", "Vienna", "Europe", 8.1, 0.91, 0.34),
        ("prague_exo", "city", "Prague", "Europe", 6.9, 0.89, 0.38),
        ("warsaw_exo", "city", "Warsaw", "Europe", 5.8, 0.86, 0.43),
        ("munich_exo", "city", "Munich", "Europe", 7.4, 0.90, 0.36),
        ("cologne_exo", "city", "Cologne", "Europe", 4.9, 0.82, 0.49),
        ("nuremberg_exo", "city", "Nuremberg", "Europe", 3.1, 0.70, 0.69),
        ("brussels_exo", "city", "Brussels", "Europe", 7.2, 0.90, 0.36),
        ("ghent_exo", "city", "Ghent", "Europe", 1.9, 0.53, 0.81),
        ("bruges_exo", "city", "Bruges", "Europe", 2.3, 0.61, 0.79),
        ("antwerp_exo", "city", "Antwerp", "Europe", 3.4, 0.72, 0.67),
        ("geneva_exo", "city", "Geneva", "Europe", 6.3, 0.87, 0.41),
        ("basel_exo", "city", "Basel", "Europe", 2.8, 0.68, 0.74),
        ("zurich_exo", "city", "Zurich", "Europe", 5.6, 0.85, 0.45),
        ("milan_exo", "city", "Milan", "Europe", 8.5, 0.92, 0.32),
        ("venice_exo", "city", "Venice", "Europe", 7.9, 0.91, 0.35),
        ("florence_exo", "city", "Florence", "Europe", 7.1, 0.89, 0.37),
        ("naples_exo", "city", "Naples", "Europe", 5.4, 0.84, 0.46),
        ("turin_exo", "city", "Turin", "Europe", 4.2, 0.79, 0.56),
        ("lisbon_exo", "city", "Lisbon", "Europe", 6.4, 0.88, 0.40),
        ("seville_exo", "city", "Seville", "Europe", 3.9, 0.77, 0.61),
        ("thessaloniki_exo", "city", "Thessaloniki", "Europe", 1.8, 0.50, 0.83),
        ("belgrade_exo", "city", "Belgrade", "Europe", 3.6, 0.74, 0.65),
        ("bucharest_exo", "city", "Bucharest", "Europe", 3.5, 0.73, 0.66),
        ("krakow_exo", "city", "Krakow", "Europe", 3.8, 0.76, 0.62),
        ("gdansk_exo", "city", "Gdansk", "Europe", 2.4, 0.62, 0.78),
        ("tallinn_exo", "city", "Tallinn", "Europe", 2.1, 0.57, 0.80),
        ("aachen_exo", "city", "Aachen", "Europe", 1.2, 0.37, 0.88),
        ("trier_exo", "city", "Trier", "Europe", 0.91, 0.29, 0.90),
        ("regensburg_exo", "city", "Regensburg", "Europe", 0.78, 0.25, 0.91),
        ("lake_geneva_exo", "lake", "Lake Geneva", "Europe", 2.5, 0.64, 0.77),
    ]
    return [
        _exo(cid, etype, name, continent, MULTILINGUAL_EXONYM_INDEX.get(name, {}), pmw=pmw, fam=fam, mem=mem)
        for cid, etype, name, continent, pmw, fam, mem in spec_rows
    ]
