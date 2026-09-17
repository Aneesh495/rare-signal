"""Multilingual exonyms, script variants, and cross-lingual alias tables."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MultilingualExonym:
    """Maps non-English or multi-script surface forms to canonical entity IDs."""

    surface: str
    language: str
    script: str
    canonical_id: str
    english_display: str


MULTILINGUAL_EXONYMS: tuple[MultilingualExonym, ...] = (
    MultilingualExonym("Allemagne", "fr", "Latin", "country:germany", "Germany"),
    MultilingualExonym("Alemania", "es", "Latin", "country:germany", "Germany"),
    MultilingualExonym("Deutschland", "de", "Latin", "country:germany", "Germany"),
    MultilingualExonym("Espagne", "fr", "Latin", "country:spain", "Spain"),
    MultilingualExonym("Espana", "es", "Latin", "country:spain", "Spain"),
    MultilingualExonym("Spanien", "de", "Latin", "country:spain", "Spain"),
    MultilingualExonym("Suisse", "fr", "Latin", "country:switzerland", "Switzerland"),
    MultilingualExonym("Suiza", "es", "Latin", "country:switzerland", "Switzerland"),
    MultilingualExonym("Schweiz", "de", "Latin", "country:switzerland", "Switzerland"),
    MultilingualExonym("Helvetia", "la", "Latin", "country:switzerland", "Switzerland"),
    MultilingualExonym("Autriche", "fr", "Latin", "country:austria", "Austria"),
    MultilingualExonym("Osterreich", "de", "Latin", "country:austria", "Austria"),
    MultilingualExonym("Pays-Bas", "fr", "Latin", "country:netherlands", "Netherlands"),
    MultilingualExonym("Paises Bajos", "es", "Latin", "country:netherlands", "Netherlands"),
    MultilingualExonym("Niederlande", "de", "Latin", "country:netherlands", "Netherlands"),
    MultilingualExonym("Bouthan", "fr", "Latin", "country:bhutan", "Bhutan"),
    MultilingualExonym("Butan", "es", "Latin", "country:bhutan", "Bhutan"),
    MultilingualExonym("Birmanie", "fr", "Latin", "country:myanmar", "Myanmar"),
    MultilingualExonym("Etats-Unis", "fr", "Latin", "country:united_states", "United States"),
    MultilingualExonym("Estados Unidos", "es", "Latin", "country:united_states", "United States"),
    MultilingualExonym("Royaume-Uni", "fr", "Latin", "country:united_kingdom", "United Kingdom"),
    MultilingualExonym("Reino Unido", "es", "Latin", "country:united_kingdom", "United Kingdom"),
    MultilingualExonym("Japon", "fr", "Latin", "country:japan", "Japan"),
    MultilingualExonym("Nihon", "ja", "Latin", "country:japan", "Japan"),
    MultilingualExonym("Nippon", "ja", "Latin", "country:japan", "Japan"),
    MultilingualExonym("Chine", "fr", "Latin", "country:china", "China"),
    MultilingualExonym("Zhongguo", "zh", "Latin", "country:china", "China"),
    MultilingualExonym("Grece", "fr", "Latin", "country:greece", "Greece"),
    MultilingualExonym("Ellas", "el", "Latin", "country:greece", "Greece"),
    MultilingualExonym("Hellas", "el", "Latin", "country:greece", "Greece"),
    MultilingualExonym("Egypte", "fr", "Latin", "country:egypt", "Egypt"),
    MultilingualExonym("Egipto", "es", "Latin", "country:egypt", "Egypt"),
    MultilingualExonym("Agypten", "de", "Latin", "country:egypt", "Egypt"),
    MultilingualExonym("Hongrie", "fr", "Latin", "country:hungary", "Hungary"),
    MultilingualExonym("Magyarorszag", "hu", "Latin", "country:hungary", "Hungary"),
    MultilingualExonym("Pologne", "fr", "Latin", "country:poland", "Poland"),
    MultilingualExonym("Polska", "pl", "Latin", "country:poland", "Poland"),
    MultilingualExonym("Suede", "fr", "Latin", "country:sweden", "Sweden"),
    MultilingualExonym("Sverige", "sv", "Latin", "country:sweden", "Sweden"),
    MultilingualExonym("Norvege", "fr", "Latin", "country:norway", "Norway"),
    MultilingualExonym("Norge", "no", "Latin", "country:norway", "Norway"),
    MultilingualExonym("Finlande", "fr", "Latin", "country:finland", "Finland"),
    MultilingualExonym("Suomi", "fi", "Latin", "country:finland", "Finland"),
    MultilingualExonym("Islande", "fr", "Latin", "country:iceland", "Iceland"),
    MultilingualExonym("Island", "is", "Latin", "country:iceland", "Iceland"),
    MultilingualExonym("Maroc", "fr", "Latin", "country:morocco", "Morocco"),
    MultilingualExonym("Marruecos", "es", "Latin", "country:morocco", "Morocco"),
    MultilingualExonym("Al-Maghrib", "ar", "Latin", "country:morocco", "Morocco"),
    MultilingualExonym("Hydrogene", "fr", "Latin", "element:hydrogen", "Hydrogen"),
    MultilingualExonym("Wasserstoff", "de", "Latin", "element:hydrogen", "Hydrogen"),
    MultilingualExonym("Oxygene", "fr", "Latin", "element:oxygen", "Oxygen"),
    MultilingualExonym("Sauerstoff", "de", "Latin", "element:oxygen", "Oxygen"),
    MultilingualExonym("Azote", "fr", "Latin", "element:nitrogen", "Nitrogen"),
    MultilingualExonym("Stickstoff", "de", "Latin", "element:nitrogen", "Nitrogen"),
    MultilingualExonym("Mercure", "fr", "Latin", "element:mercury", "Mercury"),
    MultilingualExonym("Quecksilber", "de", "Latin", "element:mercury", "Mercury"),
    MultilingualExonym("Or", "fr", "Latin", "element:gold", "Gold"),
    MultilingualExonym("Oro", "es", "Latin", "element:gold", "Gold"),
    MultilingualExonym("Argent", "fr", "Latin", "element:silver", "Silver"),
    MultilingualExonym("Plata", "es", "Latin", "element:silver", "Silver"),
    MultilingualExonym("Plomb", "fr", "Latin", "element:lead", "Lead"),
    MultilingualExonym("Plomo", "es", "Latin", "element:lead", "Lead"),
    MultilingualExonym("Blei", "de", "Latin", "element:lead", "Lead"),
    MultilingualExonym("Soufre", "fr", "Latin", "element:sulfur", "Sulfur"),
    MultilingualExonym("Schwefel", "de", "Latin", "element:sulfur", "Sulfur"),
    MultilingualExonym("Wien", "de", "Latin", "capital:vienna", "Vienna"),
    MultilingualExonym("Vienne", "fr", "Latin", "capital:vienna", "Vienna"),
    MultilingualExonym("Praha", "cs", "Latin", "capital:prague", "Prague"),
    MultilingualExonym("Warszawa", "pl", "Latin", "capital:warsaw", "Warsaw"),
    MultilingualExonym("Moskva", "ru", "Latin", "capital:moscow", "Moscow"),
    MultilingualExonym("Athina", "el", "Latin", "capital:athens", "Athens"),
    MultilingualExonym("Αθηνα", "el", "Greek", "capital:athens", "Athens"),
    MultilingualExonym("Москва", "ru", "Cyrillic", "capital:moscow", "Moscow"),
    MultilingualExonym("とうきょう", "ja", "Kana", "capital:tokyo", "Tokyo"),
)


def index_exonyms_by_canonical() -> dict[str, list[MultilingualExonym]]:
    grouped: dict[str, list[MultilingualExonym]] = {}
    for ex in MULTILINGUAL_EXONYMS:
        grouped.setdefault(ex.canonical_id, []).append(ex)
    return grouped
