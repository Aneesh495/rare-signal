"""Curated sovereign microstates, autonomous regions, historic provinces, and world capitals."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _reg_item(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
    continent: str,
    attrs: dict[str, object],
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
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography",),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="un-geonames-2026:capitals_regions",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_world_capitals_regions_entities() -> list[CanonicalEntity]:
    """Return curated world capitals, autonomous territories, and historic regions."""
    return [
        _reg_item("cap_reg", "vaduz", "capital", "Vaduz", "Europe", {"country": "liechtenstein"}, pmw=0.95, fam=0.33, mem=0.91),
        _reg_item("cap_reg", "andorra_la_vella", "capital", "Andorra la Vella", "Europe", {"country": "andorra"}, pmw=0.68, fam=0.26, mem=0.89),
        _reg_item("cap_reg", "torshavn", "capital", "Torshavn", "Europe", {"country": "faroe islands"}, pmw=0.34, fam=0.14, mem=0.94, aliases=("Tórshavn",)),
        _reg_item("cap_reg", "nuuk", "capital", "Nuuk", "North America", {"country": "greenland"}, pmw=1.4, fam=0.39, mem=0.89, aliases=("Godthab",)),
        _reg_item("cap_reg", "belmopan", "capital", "Belmopan", "North America", {"country": "belize"}, pmw=0.58, fam=0.22, mem=0.92),
        _reg_item("cap_reg", "sucre", "capital", "Sucre", "South America", {"country": "bolivia"}, pmw=1.7, fam=0.43, mem=0.87),
        _reg_item("cap_reg", "paramaribo", "capital", "Paramaribo", "South America", {"country": "suriname"}, pmw=0.71, fam=0.25, mem=0.93),
        _reg_item("cap_reg", "cayenne", "capital", "Cayenne", "South America", {"country": "french guiana"}, pmw=1.9, fam=0.47, mem=0.83),
        _reg_item("cap_reg", "gaborone", "capital", "Gaborone", "Africa", {"country": "botswana"}, pmw=0.82, fam=0.27, mem=0.90),
        _reg_item("cap_reg", "mbabane", "capital", "Mbabane", "Africa", {"country": "eswatini"}, pmw=0.39, fam=0.14, mem=0.94),
        _reg_item("cap_reg", "maseru", "capital", "Maseru", "Africa", {"country": "lesotho"}, pmw=0.44, fam=0.15, mem=0.93),
        _reg_item("cap_reg", "windhoek", "capital", "Windhoek", "Africa", {"country": "namibia"}, pmw=0.91, fam=0.29, mem=0.89),
        _reg_item("cap_reg", "lilongwe", "capital", "Lilongwe", "Africa", {"country": "malawi"}, pmw=0.78, fam=0.24, mem=0.91),
        _reg_item("cap_reg", "bujumbura", "capital", "Bujumbura", "Africa", {"country": "burundi"}, pmw=0.56, fam=0.19, mem=0.90),
        _reg_item("cap_reg", "gitega", "capital", "Gitega", "Africa", {"country": "burundi"}, pmw=0.29, fam=0.10, mem=0.96),
        _reg_item("cap_reg", "ouagadougou", "capital", "Ouagadougou", "Africa", {"country": "burkina faso"}, pmw=1.1, fam=0.36, mem=0.94),
        _reg_item("cap_reg", "niamey", "capital", "Niamey", "Africa", {"country": "niger"}, pmw=0.87, fam=0.28, mem=0.88),
        _reg_item("cap_reg", "yamoussoukro", "capital", "Yamoussoukro", "Africa", {"country": "ivory coast"}, pmw=0.61, fam=0.23, mem=0.95),
        _reg_item("cap_reg", "astana", "capital", "Astana", "Asia", {"country": "kazakhstan"}, pmw=2.4, fam=0.49, mem=0.84, aliases=("Nur-Sultan",)),
        _reg_item("cap_reg", "bishkek", "capital", "Bishkek", "Asia", {"country": "kyrgyzstan"}, pmw=0.95, fam=0.31, mem=0.90),
        _reg_item("cap_reg", "dushanbe", "capital", "Dushanbe", "Asia", {"country": "tajikistan"}, pmw=0.77, fam=0.24, mem=0.91),
        _reg_item("cap_reg", "ashgabat", "capital", "Ashgabat", "Asia", {"country": "turkmenistan"}, pmw=0.84, fam=0.26, mem=0.92),
        _reg_item("cap_reg", "ulaanbaatar", "capital", "Ulaanbaatar", "Asia", {"country": "mongolia"}, pmw=1.9, fam=0.51, mem=0.88, aliases=("Ulan Bator",)),
        _reg_item("cap_reg", "thimphu", "capital", "Thimphu", "Asia", {"country": "bhutan"}, pmw=0.66, fam=0.24, mem=0.94),
        _reg_item("cap_reg", "vientiane", "capital", "Vientiane", "Asia", {"country": "laos"}, pmw=1.2, fam=0.38, mem=0.87),
        _reg_item("cap_reg", "bandar_seri_begawan", "capital", "Bandar Seri Begawan", "Asia", {"country": "brunei"}, pmw=0.52, fam=0.19, mem=0.95),
        _reg_item("cap_reg", "dili", "capital", "Dili", "Asia", {"country": "timor-leste"}, pmw=0.49, fam=0.17, mem=0.93),
        _reg_item("cap_reg", "naypyidaw", "capital", "Naypyidaw", "Asia", {"country": "myanmar"}, pmw=1.1, fam=0.32, mem=0.91, aliases=("Nay Pyi Taw",)),
        _reg_item("cap_reg", "sri_jayawardenepura_kotte", "capital", "Sri Jayawardenepura Kotte", "Asia", {"country": "sri lanka"}, pmw=0.32, fam=0.14, mem=0.97, aliases=("Kotte",)),
        _reg_item("cap_reg", "ngerulmud", "capital", "Ngerulmud", "Oceania", {"country": "palau"}, pmw=0.12, fam=0.05, mem=0.98),
        _reg_item("cap_reg", "palikir", "capital", "Palikir", "Oceania", {"country": "micronesia"}, pmw=0.18, fam=0.07, mem=0.96),
        _reg_item("cap_reg", "funafuti", "capital", "Funafuti", "Oceania", {"country": "tuvalu"}, pmw=0.22, fam=0.09, mem=0.96),
        _reg_item("cap_reg", "tarawa", "capital", "Tarawa", "Oceania", {"country": "kiribati"}, pmw=0.35, fam=0.13, mem=0.94),
        _reg_item("cap_reg", "yaren", "capital", "Yaren", "Oceania", {"country": "nauru"}, pmw=0.14, fam=0.06, mem=0.97),
        _reg_item("cap_reg", "apia", "capital", "Apia", "Oceania", {"country": "samoa"}, pmw=0.61, fam=0.21, mem=0.91),
        _reg_item("cap_reg", "nukualofa", "capital", "Nuku'alofa", "Oceania", {"country": "tonga"}, pmw=0.31, fam=0.11, mem=0.95, aliases=("Nukualofa",)),
        _reg_item("cap_reg", "port_vila", "capital", "Port Vila", "Oceania", {"country": "vanuatu"}, pmw=0.41, fam=0.15, mem=0.92),
        _reg_item("cap_reg", "honiara", "capital", "Honiara", "Oceania", {"country": "solomon islands"}, pmw=0.47, fam=0.16, mem=0.92),
        _reg_item("cap_reg", "port_moresby", "capital", "Port Moresby", "Oceania", {"country": "papua new guinea"}, pmw=1.2, fam=0.37, mem=0.84),
        _reg_item("cap_reg", "suva", "capital", "Suva", "Oceania", {"country": "fiji"}, pmw=1.1, fam=0.34, mem=0.87),
        _reg_item("reg_aut", "svalbard_arch", "territory", "Svalbard", "Europe", {"sovereign": "norway"}, pmw=1.6, fam=0.45, mem=0.88),
        _reg_item("reg_aut", "aland_islands", "territory", "Aland Islands", "Europe", {"sovereign": "finland"}, pmw=0.42, fam=0.14, mem=0.92, aliases=("Åland",)),
        _reg_item("reg_aut", "tristan_da_cunha", "territory", "Tristan da Cunha", "Africa", {"sovereign": "united kingdom"}, pmw=0.79, fam=0.28, mem=0.96),
        _reg_item("reg_aut", "socotra", "territory", "Socotra", "Asia", {"sovereign": "yemen"}, pmw=0.64, fam=0.21, mem=0.95),
        _reg_item("reg_aut", "kerguelen", "territory", "Kerguelen Islands", "Antarctica", {"sovereign": "france"}, pmw=0.38, fam=0.13, mem=0.95, aliases=("Desolation Islands",)),
        _reg_item("reg_aut", "pitcairn", "territory", "Pitcairn Islands", "Oceania", {"sovereign": "united kingdom"}, pmw=0.72, fam=0.27, mem=0.93),
        _reg_item("reg_aut", "reunion", "territory", "Reunion", "Africa", {"sovereign": "france"}, pmw=1.9, fam=0.39, mem=0.81, aliases=("Réunion",)),
        _reg_item("reg_aut", "curacao", "territory", "Curacao", "North America", {"sovereign": "netherlands"}, pmw=2.1, fam=0.51, mem=0.79, aliases=("Curaçao",)),
        _reg_item("reg_aut", "ceuta", "territory", "Ceuta", "Africa", {"sovereign": "spain"}, pmw=1.1, fam=0.29, mem=0.90),
        _reg_item("reg_aut", "melilla", "territory", "Melilla", "Africa", {"sovereign": "spain"}, pmw=0.94, fam=0.25, mem=0.91),
    ]
