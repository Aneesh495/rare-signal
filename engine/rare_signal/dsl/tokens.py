"""Token types and lexical vocabulary tables for the Rare Signal Query DSL."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TokenKind(str, Enum):
    WORD = "WORD"
    NUMBER = "NUMBER"
    STRING = "STRING"
    OPERATOR = "OPERATOR"
    COLON = "COLON"
    COMMA = "COMMA"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    EOF = "EOF"


@dataclass(frozen=True)
class Token:
    """Single lexed token with original surface span and folded value."""

    kind: TokenKind
    raw: str
    folded: str
    start: int
    end: int


# Canonical entity type aliases mapped to normalized entity_type tags.
ENTITY_TYPE_ALIASES: dict[str, str] = {
    # Geography
    "country": "country",
    "countries": "country",
    "nation": "country",
    "nations": "country",
    "state": "sovereign_or_subnational",
    "sovereign state": "country",
    "pays": "country",
    "pais": "country",
    "land": "country",
    "capital": "capital_city",
    "capitals": "capital_city",
    "capital city": "capital_city",
    "city": "city",
    "cities": "city",
    "river": "river",
    "rivers": "river",
    "fleuve": "river",
    "rio": "river",
    "mountain": "mountain",
    "mountains": "mountain",
    "peak": "mountain",
    "island": "island",
    "islands": "island",
    "sea": "sea_or_ocean",
    "ocean": "sea_or_ocean",
    # Science & Chemistry
    "element": "chemical_element",
    "elements": "chemical_element",
    "chemical element": "chemical_element",
    "noble gas": "chemical_element",
    "halogen": "chemical_element",
    "lanthanide": "chemical_element",
    "actinide": "chemical_element",
    "metal": "chemical_element",
    "mineral": "mineral",
    "minerals": "mineral",
    "gemstone": "mineral",
    "gemstones": "mineral",
    # Astronomy & Space
    "planet": "planet",
    "planets": "planet",
    "moon": "natural_satellite",
    "moons": "natural_satellite",
    "satellite": "natural_satellite",
    "constellation": "constellation",
    "constellations": "constellation",
    "star": "star",
    "stars": "star",
    "spacecraft": "spacecraft",
    # Biology & Nature
    "animal": "animal",
    "animals": "animal",
    "mammal": "animal",
    "bird": "bird",
    "birds": "bird",
    "dinosaur": "dinosaur",
    "dinosaurs": "dinosaur",
    "tree": "plant",
    "trees": "plant",
    "flower": "plant",
    "flowers": "plant",
    "plant": "plant",
    # History & Antiquity
    "monarch": "historical_ruler",
    "king": "historical_ruler",
    "queen": "historical_ruler",
    "emperor": "historical_ruler",
    "pharaoh": "historical_ruler",
    "president": "historical_leader",
    "empire": "historical_polity",
    "civilization": "historical_polity",
    "treaty": "historical_event",
    "battle": "historical_event",
    # Literature & Mythology
    "shakespeare play": "literary_work",
    "novel": "literary_work",
    "book": "literary_work",
    "author": "author",
    "poet": "author",
    "mythological figure": "mythological_figure",
    "greek deity": "mythological_figure",
    "roman deity": "mythological_figure",
    "norse deity": "mythological_figure",
    "god": "mythological_figure",
    "goddess": "mythological_figure",
    # Music & Arts
    "instrument": "musical_instrument",
    "instruments": "musical_instrument",
    "musical instrument": "musical_instrument",
    "composer": "composer",
    "composers": "composer",
    "painter": "artist",
    "artist": "artist",
    "opera": "musical_work",
    "symphony": "musical_work",
    "dance": "dance_form",
    # Language & Linguistics
    "language": "language",
    "languages": "language",
    "langue": "language",
    "idioma": "language",
    "alphabet": "writing_system",
    "script": "writing_system",
    "word": "lexical_word",
    "words": "lexical_word",
    # Food & Culinary
    "cheese": "food_item",
    "cheeses": "food_item",
    "pasta": "food_item",
    "spice": "food_item",
    "fruit": "food_item",
    "dish": "food_item",
    # Sports & Games
    "sport": "sport_or_game",
    "game": "sport_or_game",
    "chess opening": "chess_opening",
    "board game": "sport_or_game",
    "olympic sport": "sport_or_game",
    # Architecture & Landmarks
    "landmark": "landmark",
    "landmarks": "landmark",
    "wonder": "landmark",
    "bridge": "landmark",
    "cathedral": "landmark",
    "architectural style": "architectural_style",
    # Computing & Mathematics
    "programming language": "programming_language",
    "algorithm": "algorithm",
    "mathematician": "scientist_or_mathematician",
    "scientist": "scientist_or_mathematician",
    "nobel laureate": "nobel_laureate",
    "prime": "mathematical_concept",
    "polyhedron": "mathematical_concept",
    "currency": "currency",
    "currencies": "currency",
}

LANGUAGE_HINT_TOKENS: dict[str, str] = {
    "french": "fr",
    "francais": "fr",
    "spanish": "es",
    "espanol": "es",
    "german": "de",
    "deutsch": "de",
    "latin": "la",
    "japanese": "ja",
    "greek": "el",
    "italian": "it",
}

NEGATION_WORDS: frozenset[str] = frozenset({
    "not",
    "without",
    "excluding",
    "except",
    "no",
    "never",
    "lacking",
    "sans",
    "sin",
    "ohne",
})
