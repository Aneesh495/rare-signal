"""Curated factual domain registries packaged with the Rare Signal engine."""

from rare_signal.corpus.curated_data.arts_humanities_extended import (
    load_arts_humanities_extended_entities,
)
from rare_signal.corpus.curated_data.astronomy import load_astronomy_entities
from rare_signal.corpus.curated_data.astronomy_catalog import load_astronomy_catalog_entities
from rare_signal.corpus.curated_data.biology_extended import load_biology_extended_entities
from rare_signal.corpus.curated_data.biology_nature import load_biology_entities
from rare_signal.corpus.curated_data.botany_zoology_species import (
    load_botany_zoology_species_entities,
)
from rare_signal.corpus.curated_data.chemistry_compounds_alloys import (
    load_chemistry_compounds_entities,
)
from rare_signal.corpus.curated_data.chemistry_physics import load_chemistry_entities
from rare_signal.corpus.curated_data.computing_math_extended import (
    load_computing_math_extended_entities,
)
from rare_signal.corpus.curated_data.geography import load_geography_entities
from rare_signal.corpus.curated_data.geography_extended import (
    load_geography_extended_entities,
)
from rare_signal.corpus.curated_data.history_antiquity import load_history_entities
from rare_signal.corpus.curated_data.history_treaties_inventions import (
    load_history_extended_entities,
)
from rare_signal.corpus.curated_data.science_extended import load_science_extended_entities
from rare_signal.corpus.curated_data.sports_culinary_extended import (
    load_sports_culinary_extended_entities,
)
from rare_signal.corpus.curated_data.world_cities_ports import (
    load_world_cities_ports_entities,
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
from rare_signal.corpus.curated_data.world_mythology_religions_folklore import (
    load_world_mythology_extended_entities,
)
from rare_signal.corpus.curated_data.world_registries import (
    load_world_registries_entities,
)
from rare_signal.corpus.curated_data.world_rivers_mountains_islands import (
    load_world_rivers_mountains_islands_entities,
)

__all__ = [
    "MULTILINGUAL_EXONYMS",
    "MultilingualExonym",
    "index_exonyms_by_canonical",
    "load_arts_humanities_extended_entities",
    "load_astronomy_catalog_entities",
    "load_astronomy_entities",
    "load_biology_entities",
    "load_biology_extended_entities",
    "load_botany_zoology_species_entities",
    "load_chemistry_compounds_entities",
    "load_chemistry_entities",
    "load_computing_math_extended_entities",
    "load_geography_entities",
    "load_geography_extended_entities",
    "load_history_entities",
    "load_history_extended_entities",
    "load_language_culinary_games_math_entities",
    "load_linguistics_corpus_entities",
    "load_linguistics_morphology_entities",
    "load_literature_mythology_entities",
    "load_music_arts_architecture_entities",
    "load_music_theory_entities",
    "load_physics_math_pioneers_entities",
    "load_science_extended_entities",
    "load_sports_culinary_extended_entities",
    "load_us_states_entities",
    "load_wordplay_lexicon_entities",
    "load_world_architecture_extended_entities",
    "load_world_authors_entities",
    "load_world_cities_ports_entities",
    "load_world_mythology_extended_entities",
    "load_world_registries_entities",
    "load_world_rivers_mountains_islands_entities",
]
