"""Unified KnowledgeBase assembling curated entities, aliases, and collision lookups."""

from __future__ import annotations

from rare_signal.corpus.curated_data import (
    index_exonyms_by_canonical,
    load_architecture_sacred_structures_entities,
    load_arts_humanities_extended_entities,
    load_astronomy_catalog_entities,
    load_astronomy_comets_asteroids_meteors_entities,
    load_astronomy_entities,
    load_astronomy_exoplanets_missions_entities,
    load_astronomy_galaxies_stars_entities,
    load_biology_endemic_ecosystems_entities,
    load_biology_entities,
    load_biology_extended_entities,
    load_botanical_culinary_origins_entities,
    load_botany_medicinal_trees_entities,
    load_botany_zoology_species_entities,
    load_chemistry_compounds_entities,
    load_chemistry_entities,
    load_chemistry_isotopes_minerals_entities,
    load_chemistry_metallurgy_entities,
    load_computing_algorithms_protocols_entities,
    load_computing_databases_compilers_entities,
    load_computing_math_extended_entities,
    load_computing_systems_standards_entities,
    load_earth_rocks_gemstones_entities,
    load_earth_oceans_currents_tides_climates_entities,
    load_exonyms_multilingual_entities,
    load_food_regional_breads_sauces_entities,
    load_geography_entities,
    load_geography_extended_entities,
    load_geology_paleontology_entities,
    load_history_entities,
    load_culinary_cheeses_pastas_teas_entities,
    load_history_ancient_civilizations_battles_entities,
    load_history_empires_dynasties_entities,
    load_history_extended_entities,
    load_history_revolutions_magna_rights_entities,
    load_language_culinary_games_math_entities,
    load_linguistics_corpus_entities,
    load_linguistics_loanwords_etymology_cognates_entities,
    load_linguistics_morphology_entities,
    load_linguistics_rhetoric_prosody_entities,
    load_literature_mythology_entities,
    load_medical_anatomy_pharmacology_entities,
    load_music_arts_architecture_entities,
    load_music_instruments_forms_entities,
    load_music_jazz_folk_electronic_entities,
    load_music_theory_entities,
    load_nobel_fields_turing_entities,
    load_olympic_cities_stadiums_entities,
    load_physics_math_pioneers_entities,
    load_science_extended_entities,
    load_science_instruments_inventions_entities,
    load_scientific_pioneers_theorems_entities,
    load_sports_culinary_extended_entities,
    load_treaties_constitutions_entities,
    load_us_states_entities,
    load_wordplay_lexicon_entities,
    load_world_architecture_extended_entities,
    load_world_authors_entities,
    load_world_rivers_lakes_extended_entities,
    load_world_authors_poets_entities,
    load_world_bridges_dams_tunnels_entities,
    load_world_capitals_regions_entities,
    load_world_cinema_sculpture_paintings_entities,
    load_world_cities_ports_entities,
    load_world_classical_symphonies_entities,
    load_world_currencies_calendars_entities,
    load_world_diplomacy_organizations_entities,
    load_world_festivals_dances_entities,
    load_world_folklore_creatures_entities,
    load_world_inventions_medical_breakthroughs_entities,
    load_world_islands_peninsulas_entities,
    load_world_lakes_falls_caves_entities,
    load_world_literature_poetry_philosophers_entities,
    load_world_museums_monuments_entities,
    load_world_mythology_extended_entities,
    load_world_registries_entities,
    load_world_rivers_mountains_islands_entities,
    load_world_scripts_dialects_entities,
    load_world_sports_tactics_entities,
    load_world_straits_deserts_passes_entities,
    load_world_volcanoes_tectonics_entities,
)
from rare_signal.corpus.schema import canonical_json_bytes, sha256_hex
from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.aliases import AliasCollisionIndex
from rare_signal.normalization.canonicalizer import CanonicalNormalizer
from rare_signal.normalization.unicode_fold import fold_unicode


class KnowledgeBase:
    """In-memory indexed entity knowledge base with canonical collision tracking."""

    def __init__(self, entities: list[CanonicalEntity]) -> None:
        self.entities: list[CanonicalEntity] = list(entities)
        self.by_id: dict[str, CanonicalEntity] = {}
        self.by_type: dict[str, list[CanonicalEntity]] = {}
        self.by_category: dict[str, list[CanonicalEntity]] = {}
        self.by_surface: dict[str, list[CanonicalEntity]] = {}
        self.collision_index = AliasCollisionIndex()

        for ent in self.entities:
            if ent.canonical_id in self.by_id:
                raise ValueError(f"Duplicate canonical_id detected: {ent.canonical_id}")
            self.by_id[ent.canonical_id] = ent
            self.by_type.setdefault(ent.entity_type, []).append(ent)
            for cat in ent.categories:
                self.by_category.setdefault(cat, []).append(ent)
            for alias in ent.aliases:
                self.by_surface.setdefault(alias.normalized, []).append(ent)
                self.collision_index.register(
                    alias.normalized, ent.canonical_id, ent.entity_type
                )
            # Also register normalized display name if absent
            if ent.normalized_name not in {a.normalized for a in ent.aliases}:
                self.by_surface.setdefault(ent.normalized_name, []).append(ent)
                self.collision_index.register(
                    ent.normalized_name, ent.canonical_id, ent.entity_type
                )

        self.normalizer = CanonicalNormalizer(collision_index=self.collision_index)

    @classmethod
    def build_curated(cls) -> KnowledgeBase:
        """Assemble the full curated KnowledgeBase across all 12 domain categories."""
        all_entities: list[CanonicalEntity] = []
        all_entities.extend(load_geography_entities())
        all_entities.extend(load_chemistry_entities())
        all_entities.extend(load_astronomy_entities())
        all_entities.extend(load_biology_entities())
        all_entities.extend(load_history_entities())
        all_entities.extend(load_literature_mythology_entities())
        all_entities.extend(load_music_arts_architecture_entities())
        all_entities.extend(load_language_culinary_games_math_entities())
        all_entities.extend(load_wordplay_lexicon_entities())
        all_entities.extend(load_world_registries_entities())
        all_entities.extend(load_geography_extended_entities())
        all_entities.extend(load_science_extended_entities())
        all_entities.extend(load_biology_extended_entities())
        all_entities.extend(load_arts_humanities_extended_entities())
        all_entities.extend(load_computing_math_extended_entities())
        all_entities.extend(load_linguistics_corpus_entities())
        all_entities.extend(load_us_states_entities())
        all_entities.extend(load_world_authors_entities())
        all_entities.extend(load_botany_zoology_species_entities())
        all_entities.extend(load_music_theory_entities())
        all_entities.extend(load_astronomy_catalog_entities())
        all_entities.extend(load_world_cities_ports_entities())
        all_entities.extend(load_chemistry_compounds_entities())
        all_entities.extend(load_history_extended_entities())
        all_entities.extend(load_sports_culinary_extended_entities())
        all_entities.extend(load_world_rivers_mountains_islands_entities())
        all_entities.extend(load_world_mythology_extended_entities())
        all_entities.extend(load_world_architecture_extended_entities())
        all_entities.extend(load_linguistics_morphology_entities())
        all_entities.extend(load_physics_math_pioneers_entities())
        all_entities.extend(load_geology_paleontology_entities())
        all_entities.extend(load_treaties_constitutions_entities())
        all_entities.extend(load_scientific_pioneers_theorems_entities())
        all_entities.extend(load_botanical_culinary_origins_entities())
        all_entities.extend(load_world_cinema_sculpture_paintings_entities())
        all_entities.extend(load_world_straits_deserts_passes_entities())
        all_entities.extend(load_world_capitals_regions_entities())
        all_entities.extend(load_world_museums_monuments_entities())
        all_entities.extend(load_world_scripts_dialects_entities())
        all_entities.extend(load_music_instruments_forms_entities())
        all_entities.extend(load_astronomy_exoplanets_missions_entities())
        all_entities.extend(load_chemistry_isotopes_minerals_entities())
        all_entities.extend(load_biology_endemic_ecosystems_entities())
        all_entities.extend(load_computing_algorithms_protocols_entities())
        all_entities.extend(load_world_sports_tactics_entities())
        all_entities.extend(load_world_literature_poetry_philosophers_entities())
        all_entities.extend(load_world_islands_peninsulas_entities())
        all_entities.extend(load_world_volcanoes_tectonics_entities())
        all_entities.extend(load_world_lakes_falls_caves_entities())
        all_entities.extend(load_world_bridges_dams_tunnels_entities())
        all_entities.extend(load_history_ancient_civilizations_battles_entities())
        all_entities.extend(load_history_empires_dynasties_entities())
        all_entities.extend(load_science_instruments_inventions_entities())
        all_entities.extend(load_medical_anatomy_pharmacology_entities())
        all_entities.extend(load_world_currencies_calendars_entities())
        all_entities.extend(load_culinary_cheeses_pastas_teas_entities())
        all_entities.extend(load_world_authors_poets_entities())
        all_entities.extend(load_nobel_fields_turing_entities())
        all_entities.extend(load_world_classical_symphonies_entities())
        all_entities.extend(load_earth_rocks_gemstones_entities())
        all_entities.extend(load_botany_medicinal_trees_entities())
        all_entities.extend(load_olympic_cities_stadiums_entities())
        all_entities.extend(load_world_folklore_creatures_entities())
        all_entities.extend(load_astronomy_galaxies_stars_entities())
        all_entities.extend(load_food_regional_breads_sauces_entities())
        all_entities.extend(load_computing_systems_standards_entities())
        all_entities.extend(load_world_festivals_dances_entities())
        all_entities.extend(load_chemistry_metallurgy_entities())
        all_entities.extend(load_computing_databases_compilers_entities())
        all_entities.extend(load_linguistics_rhetoric_prosody_entities())
        all_entities.extend(load_world_rivers_lakes_extended_entities())
        all_entities.extend(load_world_diplomacy_organizations_entities())
        all_entities.extend(load_architecture_sacred_structures_entities())
        all_entities.extend(load_astronomy_comets_asteroids_meteors_entities())
        all_entities.extend(load_earth_oceans_currents_tides_climates_entities())
        all_entities.extend(load_exonyms_multilingual_entities())
        all_entities.extend(load_history_revolutions_magna_rights_entities())
        all_entities.extend(load_linguistics_loanwords_etymology_cognates_entities())
        all_entities.extend(load_music_jazz_folk_electronic_entities())
        all_entities.extend(load_world_inventions_medical_breakthroughs_entities())

        # Merge duplicate (normalized_name, entity_type) records and deduplicate per-entity aliases
        deduped_by_key: dict[tuple[str, str], CanonicalEntity] = {}
        ordered_keys: list[tuple[str, str]] = []
        for ent in all_entities:
            key = (ent.normalized_name, ent.entity_type.casefold())
            existing = deduped_by_key.get(key)
            if existing is None:
                seen_surf: set[str] = set()
                uniq_aliases: list[AliasRecord] = []
                for al in ent.aliases:
                    sk = al.surface.strip().casefold()
                    if sk and sk not in seen_surf:
                        seen_surf.add(sk)
                        uniq_aliases.append(al)
                if len(uniq_aliases) != len(ent.aliases):
                    ent = CanonicalEntity(
                        canonical_id=ent.canonical_id,
                        display_name=ent.display_name,
                        normalized_name=ent.normalized_name,
                        entity_type=ent.entity_type,
                        categories=ent.categories,
                        aliases=tuple(uniq_aliases),
                        attributes=ent.attributes,
                        corpus_frequency_pmw=ent.corpus_frequency_pmw,
                        contextual_familiarity=ent.contextual_familiarity,
                        editorial_memorability=ent.editorial_memorability,
                        type_rarity=ent.type_rarity,
                        source_ref=ent.source_ref,
                        source_license=ent.source_license,
                        revision_id=ent.revision_id,
                        first_attested_year=ent.first_attested_year,
                        last_attested_year=ent.last_attested_year,
                        language=ent.language,
                    )
                deduped_by_key[key] = ent
                ordered_keys.append(key)
            else:
                merged_attrs = dict(existing.attributes)
                for ak, av in ent.attributes.items():
                    merged_attrs.setdefault(ak, av)
                merged_cats = tuple(dict.fromkeys([*existing.categories, *ent.categories]))
                seen_norm = {a.normalized for a in existing.aliases}
                seen_surf = {a.surface.strip().casefold() for a in existing.aliases}
                merged_aliases = list(existing.aliases)
                for al in ent.aliases:
                    sk = al.surface.strip().casefold()
                    if al.normalized and al.normalized not in seen_norm and sk not in seen_surf:
                        seen_norm.add(al.normalized)
                        seen_surf.add(sk)
                        merged_aliases.append(al)
                deduped_by_key[key] = CanonicalEntity(
                    canonical_id=existing.canonical_id,
                    display_name=existing.display_name,
                    normalized_name=existing.normalized_name,
                    entity_type=existing.entity_type,
                    categories=merged_cats,
                    aliases=tuple(merged_aliases),
                    attributes=merged_attrs,
                    corpus_frequency_pmw=existing.corpus_frequency_pmw,
                    contextual_familiarity=existing.contextual_familiarity,
                    editorial_memorability=existing.editorial_memorability,
                    type_rarity=existing.type_rarity,
                    source_ref=existing.source_ref,
                    source_license=existing.source_license,
                    revision_id=existing.revision_id,
                    first_attested_year=existing.first_attested_year,
                    last_attested_year=existing.last_attested_year,
                    language=existing.language,
                )

        exonym_map = index_exonyms_by_canonical()
        enriched: list[CanonicalEntity] = []
        for key in ordered_keys:
            ent = deduped_by_key[key]
            extra = exonym_map.get(ent.canonical_id, [])
            if extra:
                existing_norm = {a.normalized for a in ent.aliases}
                new_aliases = list(ent.aliases)
                for ex in extra:
                    nf = fold_unicode(ex.surface)
                    if nf and nf not in existing_norm:
                        existing_norm.add(nf)
                        new_aliases.append(
                            AliasRecord(
                                surface=ex.surface,
                                normalized=nf,
                                language=ex.language,
                                script=ex.script,
                            )
                        )
                ent = CanonicalEntity(
                    canonical_id=ent.canonical_id,
                    display_name=ent.display_name,
                    normalized_name=ent.normalized_name,
                    entity_type=ent.entity_type,
                    categories=ent.categories,
                    aliases=tuple(new_aliases),
                    attributes=ent.attributes,
                    corpus_frequency_pmw=ent.corpus_frequency_pmw,
                    contextual_familiarity=ent.contextual_familiarity,
                    editorial_memorability=ent.editorial_memorability,
                    type_rarity=ent.type_rarity,
                    source_ref=ent.source_ref,
                    source_license=ent.source_license,
                    revision_id=ent.revision_id,
                    first_attested_year=ent.first_attested_year,
                    last_attested_year=ent.last_attested_year,
                    language=ent.language,
                )
            enriched.append(ent)
        return cls(enriched)

    def digest(self) -> str:
        payload = [e.to_dict() for e in sorted(self.entities, key=lambda x: x.canonical_id)]
        return sha256_hex(canonical_json_bytes(payload))

    def categories(self) -> tuple[str, ...]:
        return tuple(sorted(self.by_category.keys()))
