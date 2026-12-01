"""Curated factual domain registries packaged with the Rare Signal engine."""

from rare_signal.corpus.curated_data.architecture_sacred_structures import (
    load_architecture_sacred_structures_entities,
)
from rare_signal.corpus.curated_data.arts_humanities_extended import (
    load_arts_humanities_extended_entities,
)
from rare_signal.corpus.curated_data.astronomy import load_astronomy_entities
from rare_signal.corpus.curated_data.astronomy_catalog import load_astronomy_catalog_entities
from rare_signal.corpus.curated_data.astronomy_comets_asteroids_meteors import (
    load_astronomy_comets_asteroids_meteors_entities,
)
from rare_signal.corpus.curated_data.astronomy_exoplanets_missions_probes import (
    load_astronomy_exoplanets_missions_entities,
)
from rare_signal.corpus.curated_data.biology_endemic_ecosystems_taxa import (
    load_biology_endemic_ecosystems_entities,
)
from rare_signal.corpus.curated_data.biology_extended import load_biology_extended_entities
from rare_signal.corpus.curated_data.biology_nature import load_biology_entities
from rare_signal.corpus.curated_data.botany_zoology_species import (
    load_botany_zoology_species_entities,
)
from rare_signal.corpus.curated_data.botanical_culinary_origins import (
    load_botanical_culinary_origins_entities,
)
from rare_signal.corpus.curated_data.chemistry_compounds_alloys import (
    load_chemistry_compounds_entities,
)
from rare_signal.corpus.curated_data.chemistry_isotopes_minerals_biomolecules import (
    load_chemistry_isotopes_minerals_entities,
)
from rare_signal.corpus.curated_data.chemistry_physics import load_chemistry_entities
from rare_signal.corpus.curated_data.computing_algorithms_protocols_pioneers import (
    load_computing_algorithms_protocols_entities,
)
from rare_signal.corpus.curated_data.computing_math_extended import (
    load_computing_math_extended_entities,
)
from rare_signal.corpus.curated_data.geography import load_geography_entities
from rare_signal.corpus.curated_data.geography_extended import (
    load_geography_extended_entities,
)
from rare_signal.corpus.curated_data.geology_paleontology import (
    load_geology_paleontology_entities,
)
from rare_signal.corpus.curated_data.history_antiquity import load_history_entities
from rare_signal.corpus.curated_data.history_treaties_inventions import (
    load_history_extended_entities,
)
from rare_signal.corpus.curated_data.science_extended import load_science_extended_entities
from rare_signal.corpus.curated_data.scientific_pioneers_theorems import (
    load_scientific_pioneers_theorems_entities,
)
from rare_signal.corpus.curated_data.sports_culinary_extended import (
    load_sports_culinary_extended_entities,
)
from rare_signal.corpus.curated_data.treaties_constitutions import (
    load_treaties_constitutions_entities,
)
from rare_signal.corpus.curated_data.world_cities_ports import (
    load_world_cities_ports_entities,
)
from rare_signal.corpus.curated_data.world_literature_poetry_philosophers import (
    load_world_literature_poetry_philosophers_entities,
)
from rare_signal.corpus.curated_data.world_sports_tactics_championships import (
    load_world_sports_tactics_entities,
)
from rare_signal.corpus.curated_data.language_culinary_games import (
    load_language_culinary_games_math_entities,
)
from rare_signal.corpus.curated_data.linguistics_corpus import load_linguistics_corpus_entities
from rare_signal.corpus.curated_data.literature_mythology import (
    load_literature_mythology_entities,
)
from rare_signal.corpus.curated_data.multilingual_exonyms import (
    MULTILINGUAL_EXONYMS,
    MultilingualExonym,
    index_exonyms_by_canonical,
)
from rare_signal.corpus.curated_data.linguistics_morphology_roots import (
    load_linguistics_morphology_entities,
)
from rare_signal.corpus.curated_data.music_arts import (
    load_music_arts_architecture_entities,
)
from rare_signal.corpus.curated_data.music_instruments_forms_composers import (
    load_music_instruments_forms_entities,
)
from rare_signal.corpus.curated_data.music_theory_history import load_music_theory_entities
from rare_signal.corpus.curated_data.physics_math_pioneers_laws import (
    load_physics_math_pioneers_entities,
)
from rare_signal.corpus.curated_data.us_states_territories import load_us_states_entities
from rare_signal.corpus.curated_data.wordplay_lexicon import (
    load_wordplay_lexicon_entities,
)
from rare_signal.corpus.curated_data.world_architecture_heritage import (
    load_world_architecture_extended_entities,
)
from rare_signal.corpus.curated_data.world_authors_works import load_world_authors_entities
from rare_signal.corpus.curated_data.world_capitals_regions_registry import (
    load_world_capitals_regions_entities,
)
from rare_signal.corpus.curated_data.world_cinema_sculpture_paintings import (
    load_world_cinema_sculpture_paintings_entities,
)
from rare_signal.corpus.curated_data.world_museums_monuments_wonders import (
    load_world_museums_monuments_entities,
)
from rare_signal.corpus.curated_data.world_mythology_religions_folklore import (
    load_world_mythology_extended_entities,
)
from rare_signal.corpus.curated_data.world_registries import (
    load_world_registries_entities,
)
from rare_signal.corpus.curated_data.world_rivers_mountains_islands import (
    load_world_rivers_mountains_islands_entities,
)
from rare_signal.corpus.curated_data.world_scripts_dialects_families import (
    load_world_scripts_dialects_entities,
)
from rare_signal.corpus.curated_data.culinary_cheeses_pastas_teas_chefs import (
    load_culinary_cheeses_pastas_teas_entities,
)
from rare_signal.corpus.curated_data.history_ancient_civilizations_battles import (
    load_history_ancient_civilizations_battles_entities,
)
from rare_signal.corpus.curated_data.history_empires_dynasties_explorers import (
    load_history_empires_dynasties_entities,
)
from rare_signal.corpus.curated_data.medical_anatomy_pathogens_pharmacology import (
    load_medical_anatomy_pharmacology_entities,
)
from rare_signal.corpus.curated_data.science_discoveries_inventions_instruments import (
    load_science_instruments_inventions_entities,
)
from rare_signal.corpus.curated_data.world_bridges_dams_tunnels_lighthouses import (
    load_world_bridges_dams_tunnels_entities,
)
from rare_signal.corpus.curated_data.world_currencies_weights_calendars import (
    load_world_currencies_calendars_entities,
)
from rare_signal.corpus.curated_data.world_islands_archipelagos_peninsulas import (
    load_world_islands_peninsulas_entities,
)
from rare_signal.corpus.curated_data.world_lakes_falls_caves_canyons import (
    load_world_lakes_falls_caves_entities,
)
from rare_signal.corpus.curated_data.world_straits_deserts_passes import (
    load_world_straits_deserts_passes_entities,
)
from rare_signal.corpus.curated_data.astronomy_galaxies_clusters_stars import (
    load_astronomy_galaxies_stars_entities,
)
from rare_signal.corpus.curated_data.botany_medicinal_trees_flowers import (
    load_botany_medicinal_trees_entities,
)
from rare_signal.corpus.curated_data.computing_systems_pioneers_standards import (
    load_computing_systems_standards_entities,
)
from rare_signal.corpus.curated_data.earth_rocks_gemstones_elements import (
    load_earth_rocks_gemstones_entities,
)
from rare_signal.corpus.curated_data.food_regional_breads_ferments_sauces import (
    load_food_regional_breads_sauces_entities,
)
from rare_signal.corpus.curated_data.nobel_fields_turing_laureates import (
    load_nobel_fields_turing_entities,
)
from rare_signal.corpus.curated_data.olympic_cities_stadiums_trophies import (
    load_olympic_cities_stadiums_entities,
)
from rare_signal.corpus.curated_data.world_authors_poets_playwrights import (
    load_world_authors_poets_entities,
)
from rare_signal.corpus.curated_data.chemistry_metallurgy_polymers_acids import (
    load_chemistry_metallurgy_entities,
)
from rare_signal.corpus.curated_data.computing_databases_languages_compilers import (
    load_computing_databases_compilers_entities,
)
from rare_signal.corpus.curated_data.linguistics_rhetoric_prosody_scripts import (
    load_linguistics_rhetoric_prosody_entities,
)
from rare_signal.corpus.curated_data.earth_oceans_currents_tides_climates import (
    load_earth_oceans_currents_tides_climates_entities,
)
from rare_signal.corpus.curated_data.exonyms_multilingual_extended import (
    load_exonyms_multilingual_entities,
)
from rare_signal.corpus.curated_data.history_revolutions_magna_rights import (
    load_history_revolutions_magna_rights_entities,
)
from rare_signal.corpus.curated_data.linguistics_loanwords_etymology_cognates import (
    load_linguistics_loanwords_etymology_cognates_entities,
)
from rare_signal.corpus.curated_data.music_jazz_folk_electronic_genres import (
    load_music_jazz_folk_electronic_entities,
)
from rare_signal.corpus.curated_data.world_classical_symphonies_operas import (
    load_world_classical_symphonies_entities,
)
from rare_signal.corpus.curated_data.world_diplomacy_charters_organizations import (
    load_world_diplomacy_organizations_entities,
)
from rare_signal.corpus.curated_data.world_inventions_medical_breakthroughs import (
    load_world_inventions_medical_breakthroughs_entities,
)
from rare_signal.corpus.curated_data.world_festivals_dances_heritage import (
    load_world_festivals_dances_entities,
)
from rare_signal.corpus.curated_data.world_folklore_creatures_epics import (
    load_world_folklore_creatures_entities,
)
from rare_signal.corpus.curated_data.world_rivers_lakes_extended import (
    load_world_rivers_lakes_extended_entities,
)
from rare_signal.corpus.curated_data.world_volcanoes_glaciers_tectonics import (
    load_world_volcanoes_tectonics_entities,
)

__all__ = [
    "MULTILINGUAL_EXONYMS",
    "MultilingualExonym",
    "index_exonyms_by_canonical",
    "load_architecture_sacred_structures_entities",
    "load_arts_humanities_extended_entities",
    "load_astronomy_catalog_entities",
    "load_astronomy_comets_asteroids_meteors_entities",
    "load_astronomy_entities",
    "load_astronomy_exoplanets_missions_entities",
    "load_astronomy_galaxies_stars_entities",
    "load_biology_endemic_ecosystems_entities",
    "load_biology_entities",
    "load_biology_extended_entities",
    "load_botanical_culinary_origins_entities",
    "load_botany_medicinal_trees_entities",
    "load_botany_zoology_species_entities",
    "load_chemistry_compounds_entities",
    "load_chemistry_entities",
    "load_chemistry_isotopes_minerals_entities",
    "load_chemistry_metallurgy_entities",
    "load_computing_algorithms_protocols_entities",
    "load_computing_databases_compilers_entities",
    "load_computing_math_extended_entities",
    "load_computing_systems_standards_entities",
    "load_culinary_cheeses_pastas_teas_entities",
    "load_earth_oceans_currents_tides_climates_entities",
    "load_earth_rocks_gemstones_entities",
    "load_exonyms_multilingual_entities",
    "load_food_regional_breads_sauces_entities",
    "load_geography_entities",
    "load_geography_extended_entities",
    "load_geology_paleontology_entities",
    "load_history_ancient_civilizations_battles_entities",
    "load_history_empires_dynasties_entities",
    "load_history_entities",
    "load_history_extended_entities",
    "load_history_revolutions_magna_rights_entities",
    "load_language_culinary_games_math_entities",
    "load_linguistics_corpus_entities",
    "load_linguistics_loanwords_etymology_cognates_entities",
    "load_linguistics_morphology_entities",
    "load_linguistics_rhetoric_prosody_entities",
    "load_literature_mythology_entities",
    "load_medical_anatomy_pharmacology_entities",
    "load_music_arts_architecture_entities",
    "load_music_instruments_forms_entities",
    "load_music_jazz_folk_electronic_entities",
    "load_music_theory_entities",
    "load_nobel_fields_turing_entities",
    "load_olympic_cities_stadiums_entities",
    "load_physics_math_pioneers_entities",
    "load_science_extended_entities",
    "load_science_instruments_inventions_entities",
    "load_scientific_pioneers_theorems_entities",
    "load_sports_culinary_extended_entities",
    "load_treaties_constitutions_entities",
    "load_us_states_entities",
    "load_wordplay_lexicon_entities",
    "load_world_architecture_extended_entities",
    "load_world_authors_entities",
    "load_world_authors_poets_entities",
    "load_world_bridges_dams_tunnels_entities",
    "load_world_capitals_regions_entities",
    "load_world_cinema_sculpture_paintings_entities",
    "load_world_cities_ports_entities",
    "load_world_classical_symphonies_entities",
    "load_world_currencies_calendars_entities",
    "load_world_diplomacy_organizations_entities",
    "load_world_festivals_dances_entities",
    "load_world_folklore_creatures_entities",
    "load_world_inventions_medical_breakthroughs_entities",
    "load_world_islands_peninsulas_entities",
    "load_world_lakes_falls_caves_entities",
    "load_world_literature_poetry_philosophers_entities",
    "load_world_museums_monuments_entities",
    "load_world_mythology_extended_entities",
    "load_world_registries_entities",
    "load_world_rivers_lakes_extended_entities",
    "load_world_rivers_mountains_islands_entities",
    "load_world_scripts_dialects_entities",
    "load_world_sports_tactics_entities",
    "load_world_straits_deserts_passes_entities",
    "load_world_volcanoes_tectonics_entities",
]
