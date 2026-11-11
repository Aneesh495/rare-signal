"""Curated world currencies, ancient monetary units, and calendrical/measurement systems."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _cur_item(
    cid: str,
    etype: str,
    name: str,
    country_or_tradition: str,
    iso_or_kind: str,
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
        canonical_id=f"curr_cal:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics", "Geography"),
        aliases=tuple(recs),
        attributes={"origin": country_or_tradition.lower(), "code": iso_or_kind},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="iso4217-calendars-2026",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_world_currencies_calendars_entities() -> list[CanonicalEntity]:
    """Return curated world currencies, ancient coinage, and calendar systems."""
    return [
        _cur_item("tugrik", "currency", "Togrog", "Mongolia", "MNT", pmw=0.31, fam=0.10, mem=0.96, aliases=("Tugrik",)),
        _cur_item("ngultrum", "currency", "Ngultrum", "Bhutan", "BTN", pmw=0.18, fam=0.06, mem=0.98),
        _cur_item("ouguiya", "currency", "Ouguiya", "Mauritania", "MRU", pmw=0.16, fam=0.05, mem=0.98),
        _cur_item("dalasi", "currency", "Dalasi", "Gambia", "GMD", pmw=0.22, fam=0.07, mem=0.96),
        _cur_item("kwacha", "currency", "Kwacha", "Zambia", "ZMW", pmw=0.68, fam=0.21, mem=0.91),
        _cur_item("pula_curr", "currency", "Pula (currency)", "Botswana", "BWP", pmw=0.49, fam=0.16, mem=0.94),
        _cur_item("lilangeni", "currency", "Lilangeni", "Eswatini", "SZL", pmw=0.14, fam=0.05, mem=0.97),
        _cur_item("lotis", "currency", "Loti", "Lesotho", "LSL", pmw=0.21, fam=0.07, mem=0.95),
        _cur_item("tala", "currency", "Tala", "Samoa", "WST", pmw=0.32, fam=0.10, mem=0.94),
        _cur_item("kina", "currency", "Kina", "Papua New Guinea", "PGK", pmw=0.41, fam=0.13, mem=0.93),
        _cur_item("vatu", "currency", "Vatu", "Vanuatu", "VUV", pmw=0.24, fam=0.08, mem=0.96),
        _cur_item("birr", "currency", "Birr", "Ethiopia", "ETB", pmw=0.84, fam=0.25, mem=0.90),
        _cur_item("nakfa", "currency", "Nakfa", "Eritrea", "ERN", pmw=0.27, fam=0.09, mem=0.94),
        _cur_item("forint", "currency", "Forint", "Hungary", "HUF", pmw=1.9, fam=0.49, mem=0.81),
        _cur_item("zloty", "currency", "Zloty", "Poland", "PLN", pmw=2.4, fam=0.56, mem=0.77, aliases=("Złoty",)),
        _cur_item("guarani_curr", "currency", "Guarani (currency)", "Paraguay", "PYG", pmw=0.58, fam=0.18, mem=0.91),
        _cur_item("cordoba", "currency", "Cordoba", "Nicaragua", "NIO", pmw=1.1, fam=0.32, mem=0.87, aliases=("Córdoba",)),
        _cur_item("shekel", "currency", "New Shekel", "Israel", "ILS", pmw=3.2, fam=0.69, mem=0.62, aliases=("Shekel",)),
        _cur_item("drachma", "currency", "Drachma", "Greece", "GRD", pmw=2.8, fam=0.66, mem=0.74),
        _cur_item("bezant", "currency", "Bezant", "Byzantium", "HISTORIC", pmw=0.44, fam=0.14, mem=0.95, aliases=("Solidus",)),
        _cur_item("haab_tzolkin", "calendar", "Tzolk'in", "Maya", "260-day", pmw=0.39, fam=0.13, mem=0.96, aliases=("Tzolkin",)),
        _cur_item("hijri_calendar", "calendar", "Islamic Hijri Calendar", "Islamic", "lunar", pmw=1.8, fam=0.49, mem=0.82),
        _cur_item("ethiopian_cal", "calendar", "Ge'ez Calendar", "Ethiopia", "13-month", pmw=0.42, fam=0.14, mem=0.95, aliases=("Ethiopian Calendar",)),
        _cur_item("julian_cal", "calendar", "Julian Calendar", "Roman", "solar", pmw=3.7, fam=0.77, mem=0.56),
        _cur_item("gregorian_cal", "calendar", "Gregorian Calendar", "Papal", "solar", pmw=5.9, fam=0.89, mem=0.35),
        _cur_item("french_republican", "calendar", "French Republican Calendar", "France", "decimal", pmw=0.78, fam=0.25, mem=0.94),
    ]
