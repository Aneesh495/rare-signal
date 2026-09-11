"""Curated factual domain registries packaged with the Rare Signal engine."""

from rare_signal.corpus.curated_data.astronomy import load_astronomy_entities
from rare_signal.corpus.curated_data.biology_nature import load_biology_entities
from rare_signal.corpus.curated_data.chemistry_physics import load_chemistry_entities
from rare_signal.corpus.curated_data.geography import load_geography_entities
from rare_signal.corpus.curated_data.history_antiquity import load_history_entities
from rare_signal.corpus.curated_data.language_culinary_games import (
    load_language_culinary_games_math_entities,
)
from rare_signal.corpus.curated_data.literature_mythology import (
    load_literature_mythology_entities,
)
from rare_signal.corpus.curated_data.music_arts import (
    load_music_arts_architecture_entities,
)

__all__ = [
    "load_astronomy_entities",
    "load_biology_entities",
    "load_chemistry_entities",
    "load_geography_entities",
    "load_history_entities",
    "load_language_culinary_games_math_entities",
    "load_literature_mythology_entities",
    "load_music_arts_architecture_entities",
]
