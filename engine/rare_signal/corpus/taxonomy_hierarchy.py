"""Domain DAG taxonomy linking top-level trivia categories to canonical entity subtypes."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EntityTypeSpec:
    """Metadata describing an entity subtype and its parent domain category."""

    entity_type: str
    primary_category: str
    allowed_attributes: tuple[str, ...]
    parent_supertype: str | None = None


ENTITY_TAXONOMY: tuple[EntityTypeSpec, ...] = (
    EntityTypeSpec("country", "Geography", ("continent", "landlocked", "region")),
    EntityTypeSpec("capital", "Geography", ("continent", "country"), parent_supertype="city"),
    EntityTypeSpec("city", "Geography", ("continent", "country")),
    EntityTypeSpec("river", "Geography", ("continent", "length_km")),
    EntityTypeSpec("mountain_peak", "Geography", ("continent", "elevation_m")),
    EntityTypeSpec("island", "Geography", ("body_of_water", "sovereign")),
    EntityTypeSpec("strait", "Geography", ("continent", "connects")),
    EntityTypeSpec("desert", "Geography", ("continent", "type")),
    EntityTypeSpec("lake", "Geography", ("country", "freshwater")),
    EntityTypeSpec("volcano", "Geography", ("region", "elevation_or_depth_m")),
    EntityTypeSpec("chemical_element", "Science & Chemistry", ("atomic_number", "group", "discovered_year")),
    EntityTypeSpec("mineral", "Science & Chemistry", ("group", "formula")),
    EntityTypeSpec("amino_acid", "Science & Chemistry", ("group", "formula")),
    EntityTypeSpec("scientific_instrument", "Science & Chemistry", ("domain", "year")),
    EntityTypeSpec("planet", "Astronomy & Space", ("moons", "discovered_year")),
    EntityTypeSpec("natural_satellite", "Astronomy & Space", ("parent_planet",)),
    EntityTypeSpec("space_mission", "Astronomy & Space", ("host", "year")),
    EntityTypeSpec("exoplanet", "Astronomy & Space", ("host", "year")),
    EntityTypeSpec("nebula", "Astronomy & Space", ("host", "year")),
    EntityTypeSpec("endemic_fauna", "Biology & Nature", ("region", "taxon"), parent_supertype="animal"),
    EntityTypeSpec("fossil_taxon", "Biology & Nature", ("continent", "group")),
    EntityTypeSpec("organelle", "Biology & Medicine", ("system",)),
    EntityTypeSpec("treaty", "History & Government", ("year", "continent")),
    EntityTypeSpec("battle", "History & Politics", ("region", "year")),
    EntityTypeSpec("dynasty", "History & Politics", ("region", "year")),
    EntityTypeSpec("currency", "History & Politics", ("origin", "code")),
    EntityTypeSpec("writing_system", "Language & Linguistics", ("family", "region")),
    EntityTypeSpec("language_isolate", "Language & Linguistics", ("family", "region"), parent_supertype="language"),
    EntityTypeSpec("musical_instrument", "Music & Arts", ("family", "origin")),
    EntityTypeSpec("poetic_form", "Literature & Mythology", ("tradition", "year")),
    EntityTypeSpec("philosopher", "Literature & Mythology", ("tradition", "year")),
    EntityTypeSpec("food_item", "Food & Culinary", ("kind", "continent", "origin")),
    EntityTypeSpec("sport_or_game", "Sports & Games", ("origin",)),
    EntityTypeSpec("data_structure", "Computing & Mathematics", ("domain", "year")),
    EntityTypeSpec("theorem", "Computing & Mathematics", ("field", "year")),
)

_BY_TYPE: dict[str, EntityTypeSpec] = {spec.entity_type: spec for spec in ENTITY_TAXONOMY}


def get_type_ancestors(entity_type: str) -> tuple[str, ...]:
    """Return subtype plus any transitive supertypes in topological order."""
    chain: list[str] = [entity_type]
    cur = _BY_TYPE.get(entity_type)
    while cur is not None and cur.parent_supertype is not None:
        if cur.parent_supertype in chain:
            break
        chain.append(cur.parent_supertype)
        cur = _BY_TYPE.get(cur.parent_supertype)
    return tuple(chain)


def list_types_for_category(category: str) -> tuple[str, ...]:
    """List registered entity types belonging to a primary category."""
    cat_cf = category.casefold()
    return tuple(s.entity_type for s in ENTITY_TAXONOMY if s.primary_category.casefold() == cat_cf)
