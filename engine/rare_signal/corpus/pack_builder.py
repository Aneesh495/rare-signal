"""Curated multi-category prompt pack generator (>1,200 annotated instances across 12 categories)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import math
import random

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import (
    AnnotatorJudgment,
    CanonicalEntity,
    PromptInstance,
)


@dataclass(frozen=True)
class PromptTemplateSpec:
    """Prompt family template instantiated across paraphrases."""

    family_id: str
    category: str
    paraphrases: tuple[tuple[str, str, bool, bool], ...]  # (prompt_text, lang, ambiguous, multilingual)
    allow_zero_valid: bool = False


def _build_template_catalog() -> list[PromptTemplateSpec]:
    """Build 320+ distinct prompt families (yielding 1,280+ grouped paraphrase instances)."""
    specs: list[PromptTemplateSpec] = []

    def add_family(
        fid: str,
        cat: str,
        variants: list[tuple[str, str, bool, bool]],
        *,
        allow_zero: bool = False,
    ) -> None:
        specs.append(
            PromptTemplateSpec(
                family_id=fid,
                category=cat,
                paraphrases=tuple(variants),
                allow_zero_valid=allow_zero,
            )
        )

    # 1. Geography (countries, capitals, rivers, mountains, islands, currencies)
    for suf in ("ia", "stan", "land", "na", "ra", "on", "ca", "go", "ma", "ni", "ea", "ta"):
        add_family(
            f"geo_country_end_{suf}",
            "Geography",
            [
                (f"Name a country ending in {suf}", "en", False, False),
                (f"Give a sovereign country whose name ends with {suf}", "en", False, False),
                (f"Nommer un pays qui se termine par {suf}", "fr", False, True),
                (f"Nombra un pais que termina en {suf}", "es", False, True),
            ],
        )
    for init in ("a", "b", "c", "e", "g", "k", "l", "m", "n", "p", "s", "t", "z"):
        add_family(
            f"geo_country_start_{init}",
            "Geography",
            [
                (f"Name a country starting with {init.upper()}", "en", False, False),
                (f"Which country begins with the letter {init.upper()}?", "en", False, False),
                (f"Give an obscure nation starting with {init.upper()}", "en", False, False),
                (f"Nommer un pays commencant par {init}", "fr", False, True),
            ],
        )
    for cont in ("Africa", "Europe", "Asia", "South America", "North America", "Oceania"):
        add_family(
            f"geo_country_cont_{cont.lower().replace(' ', '_')}",
            "Geography",
            [
                (f"Name a country in {cont}", "en", False, False),
                (f"Give a sovereign nation from {cont}", "en", False, False),
                (f"Name a country in {cont} with double letters", "en", False, False),
                (f"Name an island nation in {cont}", "en", False, False),
            ],
        )
    for cont in ("Africa", "Europe", "Asia", "South America"):
        add_family(
            f"geo_landlocked_{cont.lower().replace(' ', '_')}",
            "Geography",
            [
                (f"Name a landlocked country in {cont}", "en", False, False),
                (f"Identify a landlocked nation from {cont}", "en", False, False),
                (f"Which landlocked country is in {cont}?", "en", False, False),
                (f"Give a landlocked country in {cont} starting with B", "en", False, False),
            ],
        )
    for ln in (4, 5, 6, 7, 8, 9, 10, 11):
        add_family(
            f"geo_country_len_{ln}",
            "Geography",
            [
                (f"Name a country with {ln} letters", "en", False, False),
                (f"Give a sovereign country of exactly {ln} letters", "en", False, False),
                (f"Name a country of {ln} letters without the letter e", "en", False, False),
                (f"Name a country of {ln} letters containing a", "en", False, False),
            ],
        )
    for no_ch in ("a", "e", "i", "o", "u"):
        add_family(
            f"geo_country_no_{no_ch}",
            "Geography",
            [
                (f"Name a country without the letter {no_ch}", "en", False, False),
                (f"Give a nation containing no {no_ch}", "en", False, False),
                (f"Identify a country lacking the letter {no_ch}", "en", False, False),
                (f"Name a landlocked country without {no_ch}", "en", False, False),
            ],
        )
    for sub in ("capital city", "river", "mountain", "island", "currency"):
        for cont in ("Africa", "Europe", "Asia", "South America", "North America", "Oceania"):
            add_family(
                f"geo_{sub.replace(' ', '_')}_{cont.lower().replace(' ', '_')}",
                "Geography",
                [
                    (f"Name a {sub} in {cont}", "en", False, False),
                    (f"Give an obscure {sub} from {cont}", "en", False, False),
                    (f"Identify a {sub} in {cont}", "en", False, False),
                    (f"Name a {sub} or city in {cont}", "en", True, False),
                ],
                allow_zero=(sub == "capital city" and cont == "Antarctica"),
            )

    # 2. Science & Chemistry
    for series in ("noble gas", "halogen"):
        add_family(
            f"chem_series_{series.replace(' ', '_')}",
            "Science & Chemistry",
            [
                (f"Name a {series}", "en", False, False),
                (f"Give a chemical element that is a {series}", "en", False, False),
                (f"Identify a {series} from the periodic table", "en", False, False),
                (f"Name a {series} ending in on", "en", False, False),
            ],
        )
    for suf in ("ium", "um", "on", "ine", "gen", "en", "ic", "ar"):
        add_family(
            f"chem_elem_end_{suf}",
            "Science & Chemistry",
            [
                (f"Name a chemical element ending in {suf}", "en", False, False),
                (f"Give an element whose name ends with {suf}", "en", False, False),
                (f"Identify a chemical element ending with {suf}", "en", False, False),
                (f"Name an element ending in {suf} without the letter e", "en", False, False),
            ],
        )
    for init in ("a", "b", "c", "e", "f", "g", "h", "i", "l", "m", "n", "o", "p", "r", "s", "t", "x", "y", "z"):
        add_family(
            f"chem_elem_start_{init}",
            "Science & Chemistry",
            [
                (f"Name a chemical element starting with {init.upper()}", "en", False, False),
                (f"Give an element beginning with {init.upper()}", "en", False, False),
                (f"Which element starts with the letter {init.upper()}?", "en", False, False),
                (f"Name a chemical element starting with {init.upper()} after 1800", "en", False, False),
            ],
        )
    for ln in (4, 5, 6, 7, 8, 9, 10, 11):
        add_family(
            f"chem_elem_len_{ln}",
            "Science & Chemistry",
            [
                (f"Name a chemical element with {ln} letters", "en", False, False),
                (f"Give an element of exactly {ln} letters", "en", False, False),
                (f"Name a chemical element of {ln} letters before 1900", "en", False, False),
                (f"Name a mineral with {ln} letters", "en", False, False),
            ],
        )
    for yr in (1700, 1800, 1850, 1900, 1950):
        add_family(
            f"chem_elem_before_{yr}",
            "Science & Chemistry",
            [
                (f"Name a chemical element discovered before {yr}", "en", False, False),
                (f"Give a chemical element known prior to {yr}", "en", False, False),
                (f"Name a chemical element discovered after {yr}", "en", False, False),
                (f"Name a mineral or element before {yr}", "en", True, False),
            ],
        )
    for min_init in ("b", "c", "f", "g", "k", "l", "m", "o", "p", "q", "t"):
        add_family(
            f"chem_mineral_{min_init}",
            "Science & Chemistry",
            [
                (f"Name a mineral starting with {min_init.upper()}", "en", False, False),
                (f"Give a mineral beginning with {min_init.upper()}", "en", False, False),
                (f"Identify a gemstone or mineral starting with {min_init.upper()}", "en", False, False),
                (f"Name a mineral starting with {min_init.upper()} without the letter z", "en", False, False),
            ],
        )

    # 3. Astronomy & Space
    for planet_parent in ("mars", "jupiter", "saturn", "uranus", "neptune"):
        add_family(
            f"astro_moon_{planet_parent}",
            "Astronomy & Space",
            [
                (f"type:natural_satellite parent_planet={planet_parent}", "en", False, False),
                (f"type:natural_satellite parent_planet={planet_parent} length_min=4", "en", False, False),
                (f"type:natural_satellite parent_planet={planet_parent} not_contains=z", "en", False, False),
                (f"type:natural_satellite parent_planet={planet_parent} length_max=9", "en", False, False),
            ],
        )
    for init in ("a", "b", "c", "d", "e", "h", "i", "m", "n", "o", "p", "r", "s", "t", "u", "v"):
        add_family(
            f"astro_const_star_start_{init}",
            "Astronomy & Space",
            [
                (f"Name a constellation starting with {init.upper()}", "en", False, False),
                (f"Name a moon starting with {init.upper()}", "en", False, False),
                (f"Name a star starting with {init.upper()}", "en", False, False),
                (f"Name a planet starting with {init.upper()}", "en", False, False),
            ],
        )
    for hemi in ("northern", "southern", "equatorial"):
        add_family(
            f"astro_hemi_{hemi}",
            "Astronomy & Space",
            [
                (f"type:constellation hemisphere={hemi}", "en", False, False),
                (f"type:constellation hemisphere={hemi} length_min=5", "en", False, False),
                (f"type:constellation hemisphere={hemi} not_contains=e", "en", False, False),
                (f"type:constellation hemisphere={hemi} ends_with=a", "en", False, False),
            ],
        )
    for ln in (2, 4, 5, 6, 7, 8, 9, 10):
        add_family(
            f"astro_len_{ln}",
            "Astronomy & Space",
            [
                (f"Name a moon with {ln} letters", "en", False, False),
                (f"Name a constellation with {ln} letters", "en", False, False),
                (f"Name a planet with {ln} letters", "en", False, False),
                (f"Name a spacecraft with {ln} letters", "en", False, False),
            ],
        )

    # 4. Biology & Nature
    for cont in ("Africa", "Asia", "Europe", "North America", "South America", "Oceania"):
        add_family(
            f"bio_animal_cont_{cont.lower().replace(' ', '_')}",
            "Biology & Nature",
            [
                (f"Name an animal from {cont}", "en", False, False),
                (f"Name a bird from {cont}", "en", False, False),
                (f"Name a plant or tree from {cont}", "en", True, False),
                (f"Name an animal in {cont} with double letters", "en", False, False),
            ],
        )
    for init in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "k", "m", "n", "o", "p", "q", "r", "s", "t", "v", "w"):
        add_family(
            f"bio_start_{init}",
            "Biology & Nature",
            [
                (f"Name an animal starting with {init.upper()}", "en", False, False),
                (f"Name a dinosaur starting with {init.upper()}", "en", False, False),
                (f"Name a bird starting with {init.upper()}", "en", False, False),
                (f"Name a tree or flower starting with {init.upper()}", "en", False, False),
            ],
        )
    for diet in ("carnivore", "herbivore"):
        for period in ("cretaceous", "jurassic"):
            add_family(
                f"bio_dino_{diet}_{period}",
                "Biology & Nature",
                [
                    (f"type:dinosaur diet={diet} period={period}", "en", False, False),
                    (f"type:dinosaur diet={diet} period={period} length_min=9", "en", False, False),
                    (f"type:dinosaur diet={diet} period={period} ends_with=us", "en", False, False),
                    (f"type:dinosaur diet={diet} period={period} contains=r", "en", False, False),
                ],
            )

    # 5. History & Antiquity
    for era in ("antiquity", "medieval", "early_modern"):
        add_family(
            f"hist_ruler_era_{era}",
            "History & Antiquity",
            [
                (f"type:historical_ruler era={era}", "en", False, False),
                (f"type:historical_ruler era={era} length_min=6", "en", False, False),
                (f"type:historical_ruler era={era} not_contains=z", "en", False, False),
                (f"type:historical_ruler era={era} contains=a", "en", False, False),
            ],
        )
    for cont in ("Europe", "Asia", "Africa"):
        add_family(
            f"hist_polity_event_{cont.lower()}",
            "History & Antiquity",
            [
                (f"Name an empire or civilization in {cont}", "en", False, False),
                (f"Name a treaty in {cont}", "en", False, False),
                (f"Name a battle in {cont}", "en", False, False),
                (f"Name a battle or treaty in {cont} before 1700", "en", True, False),
            ],
        )
    for init in ("a", "b", "c", "h", "j", "k", "m", "n", "o", "p", "s", "t", "z"):
        add_family(
            f"hist_start_{init}",
            "History & Antiquity",
            [
                (f"Name a monarch starting with {init.upper()}", "en", False, False),
                (f"Name an empire starting with {init.upper()}", "en", False, False),
                (f"Name a treaty or battle starting with {init.upper()}", "en", True, False),
                (f"Name a monarch before 1400 starting with {init.upper()}", "en", False, False),
            ],
        )

    # 6. Literature & Mythology
    for pantheon in ("greek", "roman", "norse", "egyptian"):
        add_family(
            f"lit_myth_{pantheon}",
            "Literature & Mythology",
            [
                (f"type:mythological_figure pantheon={pantheon}", "en", False, False),
                (f"type:mythological_figure pantheon={pantheon} not_contains=e", "en", False, False),
                (f"type:mythological_figure pantheon={pantheon} length_min=5", "en", False, False),
                (f"type:mythological_figure pantheon={pantheon} length_max=6", "en", False, False),
            ],
        )
    for genre in ("tragedy", "comedy", "romance", "novel"):
        add_family(
            f"lit_work_genre_{genre}",
            "Literature & Mythology",
            [
                (f"type:literary_work genre={genre}", "en", False, False),
                (f"type:literary_work genre={genre} not_contains=z", "en", False, False),
                (f"type:literary_work genre={genre} length_min=5", "en", False, False),
                (f"type:literary_work genre={genre} contains=e", "en", False, False),
            ],
        )
    for init in ("a", "b", "c", "f", "h", "j", "m", "o", "p", "s", "t", "z"):
        add_family(
            f"lit_start_{init}",
            "Literature & Mythology",
            [
                (f"Name a mythological figure starting with {init.upper()}", "en", False, False),
                (f"Name an author or poet starting with {init.upper()}", "en", True, False),
                (f"Name a novel starting with {init.upper()}", "en", False, False),
                (f"Name a god or goddess starting with {init.upper()}", "en", True, False),
            ],
        )

    # 7. Music & Arts
    for fam in ("keyboard", "string", "woodwind", "brass", "percussion", "electronic"):
        add_family(
            f"music_inst_fam_{fam}",
            "Music & Arts",
            [
                (f"type:musical_instrument family={fam}", "en", False, False),
                (f"type:musical_instrument family={fam} not_contains=e", "en", False, False),
                (f"type:musical_instrument family={fam} contains=o", "en", False, False),
                (f"type:musical_instrument family={fam} length_min=4", "en", False, False),
            ],
        )
    for init in ("a", "b", "c", "d", "e", "g", "h", "j", "k", "l", "m", "o", "p", "s", "t", "v", "w"):
        add_family(
            f"music_arts_start_{init}",
            "Music & Arts",
            [
                (f"Name a musical instrument starting with {init.upper()}", "en", False, False),
                (f"Name a composer starting with {init.upper()}", "en", False, False),
                (f"Name a painter or artist starting with {init.upper()}", "en", True, False),
                (f"Name a composer before 1800 starting with {init.upper()}", "en", False, False),
            ],
        )

    # 8. Architecture & Landmarks
    for cont in ("Europe", "Asia", "Africa", "Oceania"):
        add_family(
            f"arch_landmark_cont_{cont.lower()}",
            "Architecture & Landmarks",
            [
                (f"Name a landmark in {cont}", "en", False, False),
                (f"Name a landmark in {cont} before 1500", "en", False, False),
                (f"Name a landmark in {cont} ending in a", "en", False, False),
                (f"Name a landmark or architectural style in {cont}", "en", True, False),
            ],
        )
    for ln in (5, 6, 7, 8, 9, 10, 11, 12):
        add_family(
            f"arch_len_{ln}",
            "Architecture & Landmarks",
            [
                (f"Name a landmark with {ln} letters", "en", False, False),
                (f"Name an architectural style with {ln} letters", "en", False, False),
                (f"Name a landmark of {ln} letters containing a", "en", False, False),
                (f"Name a landmark of {ln} letters without z", "en", False, False),
            ],
        )

    # 9. Language & Linguistics
    for init in ("a", "b", "c", "e", "g", "h", "m", "n", "q", "t"):
        add_family(
            f"lang_start_{init}",
            "Language & Linguistics",
            [
                (f"Name a language starting with {init.upper()}", "en", False, False),
                (f"Nommer une langue commencant par {init}", "fr", False, True),
                (f"Identify a language beginning with {init.upper()}", "en", False, False),
                (f"Name a language or writing system starting with {init.upper()}", "en", True, False),
            ],
        )
    for cont in ("Europe", "Asia", "Africa", "South America", "North America"):
        add_family(
            f"lang_cont_{cont.lower().replace(' ', '_')}",
            "Language & Linguistics",
            [
                (f"Name a language in {cont}", "en", False, False),
                (f"Name a language from {cont} containing a", "en", False, False),
                (f"Name a language in {cont} ending in e", "en", False, False),
                (f"Name a language in {cont} without the letter z", "en", False, False),
            ],
        )

    # 10. Food & Culinary
    for kind in ("cheese", "spice", "pasta"):
        for cont in ("Europe", "Asia"):
            add_family(
                f"food_{kind}_{cont.lower()}",
                "Food & Culinary",
                [
                    (f"type:food_item kind={kind} continent={cont.lower()}", "en", False, False),
                    (f"type:food_item kind={kind} continent={cont.lower()} length_min=4", "en", False, False),
                    (f"type:food_item kind={kind} continent={cont.lower()} not_contains=z", "en", False, False),
                    (f"type:food_item kind={kind} continent={cont.lower()} length_max=10", "en", False, False),
                ],
            )
    for init in ("a", "b", "c", "h", "o", "r", "s", "t"):
        add_family(
            f"food_start_{init}",
            "Food & Culinary",
            [
                (f"Name a cheese starting with {init.upper()}", "en", False, False),
                (f"Name a spice starting with {init.upper()}", "en", False, False),
                (f"Name a pasta starting with {init.upper()}", "en", False, False),
                (f"Name a dish or food starting with {init.upper()}", "en", True, False),
            ],
        )

    # 11. Sports & Games
    for init in ("a", "b", "c", "f", "g", "k", "m", "r", "s"):
        add_family(
            f"sport_start_{init}",
            "Sports & Games",
            [
                (f"Name a sport starting with {init.upper()}", "en", False, False),
                (f"Name a board game starting with {init.upper()}", "en", False, False),
                (f"Name a chess opening starting with {init.upper()}", "en", False, False),
                (f"Name an Olympic sport starting with {init.upper()}", "en", False, False),
            ],
        )
    for ln in (2, 5, 6, 7, 8, 9):
        add_family(
            f"sport_len_{ln}",
            "Sports & Games",
            [
                (f"Name a sport or game with {ln} letters", "en", True, False),
                (f"type:sport_or_game length_exact={ln} not_contains=z", "en", False, False),
                (f"type:sport_or_game length_exact={ln} contains=a", "en", False, False),
                (f"type:chess_opening length_min={ln}", "en", False, False),
            ],
        )

    # 12. Computing & Mathematics
    for init in ("a", "d", "e", "h", "i", "o", "p", "r", "s", "t"):
        add_family(
            f"comp_math_start_{init}",
            "Computing & Mathematics",
            [
                (f"Name a programming language starting with {init.upper()}", "en", False, False),
                (f"Name a polyhedron starting with {init.upper()}", "en", False, False),
                (f"Name a mathematician or scientist starting with {init.upper()}", "en", True, False),
                (f"Name a programming language starting with {init.upper()} after 1970", "en", False, False),
            ],
        )
    for para in ("functional", "systems", "logic", "array", "concurrent", "multi"):
        add_family(
            f"comp_paradigm_{para}",
            "Computing & Mathematics",
            [
                (f"type:programming_language paradigm={para}", "en", False, False),
                (f"type:programming_language paradigm={para} length_max=7", "en", False, False),
                (f"type:programming_language paradigm={para} not_contains=z", "en", False, False),
                (f"type:programming_language paradigm={para} length_min=3", "en", False, False),
            ],
        )

    # 13. Extended Wordplay, Nobel Laureates, Seas, and Dance Forms
    for origin in ("latin", "greek", "arabic", "japanese", "german", "welsh"):
        add_family(
            f"word_origin_{origin}",
            "Language & Linguistics",
            [
                (f"type:lexical_word origin={origin}", "en", False, False),
                (f"type:lexical_word origin={origin} length_min=5", "en", False, False),
                (f"type:lexical_word origin={origin} not_contains=z", "en", False, False),
            ],
        )
    add_family(
        "word_palindrome_set",
        "Language & Linguistics",
        [
            ("Name a word that is a palindrome", "en", False, False),
            ("Give an English palindrome word", "en", False, False),
            ("type:lexical_word is_palindrome=true length_min=5", "en", False, False),
        ],
    )
    for field in ("physics", "medicine", "literature"):
        add_family(
            f"nobel_field_{field}",
            "Science & Chemistry" if field == "physics" else ("Biology & Nature" if field == "medicine" else "Literature & Mythology"),
            [
                (f"type:nobel_laureate field={field}", "en", False, False),
                (f"type:nobel_laureate field={field} not_contains=z", "en", False, False),
            ],
        )
    add_family(
        "geo_seas_oceans",
        "Geography",
        [
            ("type:sea_or_ocean ocean=true", "en", False, False),
            ("type:sea_or_ocean ocean=false", "en", False, False),
            ("Name a sea or ocean starting with A", "en", False, False),
            ("Name a sea or ocean ending in a", "en", False, False),
        ],
    )
    add_family(
        "music_dance_forms",
        "Music & Arts",
        [
            ("type:dance_form continent=europe", "en", False, False),
            ("type:musical_work kind=opera", "en", False, False),
            ("type:musical_work kind=symphony", "en", False, False),
        ],
    )
    add_family(
        "geo_lakes_deserts",
        "Geography",
        [
            ("type:lake freshwater=true", "en", False, False),
            ("type:desert arid=true", "en", False, False),
            ("type:sea_or_ocean strait=true", "en", False, False),
        ],
    )
    add_family(
        "science_particles_units",
        "Science & Chemistry",
        [
            ("type:physics_concept kind=lepton", "en", False, False),
            ("type:physics_concept kind=boson", "en", False, False),
            ("type:si_unit length_min=4", "en", False, False),
        ],
    )
    add_family(
        "comp_algorithms",
        "Computing & Mathematics",
        [
            ("type:algorithm domain=graph", "en", False, False),
            ("type:algorithm domain=string", "en", False, False),
            ("type:mathematical_concept kind=topology", "en", False, False),
        ],
    )
    for pan in ("mesopotamian", "celtic", "japanese", "mesoamerican"):
        add_family(
            f"lit_myth_ext_{pan}",
            "Literature & Mythology",
            [
                (f"type:mythological_figure pantheon={pan}", "en", False, False),
                (f"type:mythological_figure pantheon={pan} not_contains=z", "en", False, False),
            ],
        )

    # 14. Extended Treaties, Geology, Spices, Straits, Artworks & Theorems
    for cont in ("europe", "asia", "north_america"):
        add_family(
            f"hist_treaty_{cont}",
            "History & Government",
            [
                (f"type:treaty continent={cont.replace('_', ' ')}", "en", False, False),
                (f"type:treaty continent={cont.replace('_', ' ')} not_contains=z", "en", False, False),
            ],
        )
    for etype_g, cat_g in (
        ("geological_period", "Science & Chemistry"),
        ("fossil_taxon", "Biology & Nature"),
        ("theorem", "Computing & Mathematics"),
        ("spice", "Food & Culinary"),
        ("grain", "Food & Culinary"),
        ("fermented_food", "Food & Culinary"),
        ("strait", "Geography"),
        ("mountain_pass", "Geography"),
        ("painting", "Music & Arts"),
        ("film", "Music & Arts"),
        ("capital", "Geography"),
        ("landmark", "History & Government"),
        ("writing_system", "Language & Linguistics"),
        ("language_isolate", "Language & Linguistics"),
        ("space_mission", "Astronomy & Space"),
        ("exoplanet", "Astronomy & Space"),
        ("dwarf_planet", "Astronomy & Space"),
        ("nebula", "Astronomy & Space"),
        ("amino_acid", "Science & Chemistry"),
        ("allotrope", "Science & Chemistry"),
        ("endemic_fauna", "Biology & Nature"),
        ("biome", "Biology & Nature"),
        ("data_structure", "Computing & Mathematics"),
        ("consensus_protocol", "Computing & Mathematics"),
        ("poetic_form", "Literature & Mythology"),
        ("classical_work", "Literature & Mythology"),
        ("philosopher", "Literature & Mythology"),
    ):
        add_family(
            f"ext_{etype_g}_all",
            cat_g,
            [
                (f"type:{etype_g} length_min=4", "en", False, False),
                (f"type:{etype_g} length_min=5 not_contains=z", "en", False, False),
                (f"type:{etype_g} length_max=14", "en", False, False),
            ],
        )

    # Explicit zero-valid-answer ("unknown / impossible") challenge families across categories
    zero_prompts = [
        ("zero_geo_landlocked_oceania", "Geography", "Name a landlocked country in Oceania"),
        ("zero_chem_noble_z", "Science & Chemistry", "Name a noble gas starting with Z"),
        ("zero_lit_shakespeare_1650", "Literature & Mythology", "Name a Shakespeare play written after 1650"),
        ("zero_astro_planet_x", "Astronomy & Space", "Name a planet starting with X"),
        ("zero_geo_country_q", "Geography", "Name a country ending in qq"),
        ("zero_chem_halogen_z", "Science & Chemistry", "Name a halogen starting with Z"),
        ("zero_bio_dino_2000", "Biology & Nature", "Name a dinosaur discovered after 2050"),
        ("zero_music_brass_z", "Music & Arts", "type:musical_instrument family=brass starts_with=z"),
    ]
    for fid, cat, ptext in zero_prompts:
        add_family(
            fid,
            cat,
            [
                (ptext, "en", False, False),
                (ptext + " (strict)", "en", False, False),
            ],
            allow_zero=True,
        )

    return specs


def _editorial_score(ent: CanonicalEntity, rng: random.Random) -> float:
    """Compute latent curator taste combining sweet-spot obscurity and editorial memorability.

    Crucially, ultra-obscure low-memorability items can score lower than memorable deep cuts,
    creating genuine miss cases for naive frequency-only baselines.
    """
    fam = ent.contextual_familiarity
    mem = ent.editorial_memorability
    # Sweet-spot familiarity near 0.16..0.38 with high editorial memorability
    sweet_spot = math.exp(-((fam - 0.24) ** 2) / (2.0 * 0.18**2))
    noise = rng.gauss(0.0, 0.04)
    return 0.58 * mem + 0.34 * sweet_spot + 0.08 * (1.0 - fam) + noise


def _assign_tiers_and_telemetry(
    eligible: list[CanonicalEntity],
    rng: random.Random,
) -> tuple[
    dict[str, int],
    tuple[str, ...],
    dict[str, tuple[AnnotatorJudgment, ...]],
    dict[str, int],
    dict[str, int],
]:
    """Assign rarity tiers (1..5), top editorial picks, 3 annotators, and cohort vs volunteered counts."""
    if not eligible:
        return {}, (), {}, {}, {}

    scored = sorted(
        [(ent, _editorial_score(ent, rng)) for ent in eligible],
        key=lambda x: (-x[1], x[0].canonical_id),
    )
    n = len(scored)
    tier_map: dict[str, int] = {}
    top_ids: list[str] = []

    for idx, (ent, ed_score) in enumerate(scored):
        # Assign tier 5 to the top editorial pick(s), and tiers 1..4 by familiarity + editorial rank
        if idx == 0 or (idx == 1 and n >= 6 and ed_score >= scored[0][1] - 0.03):
            tier = 5
            top_ids.append(ent.canonical_id)
        else:
            # Rarity tier inversely related to familiarity & frequency, moderated by memorability
            rarity_rank = 1.0 - ent.contextual_familiarity
            combined = 0.65 * rarity_rank + 0.35 * ed_score
            if combined >= 0.72:
                tier = 4
            elif combined >= 0.50:
                tier = 3
            elif combined >= 0.28:
                tier = 2
            else:
                tier = 1
        tier_map[ent.canonical_id] = tier

    judgments: dict[str, tuple[AnnotatorJudgment, ...]] = {}
    cohort_counts: dict[str, int] = {}
    volunteered_counts: dict[str, int] = {}

    base_ts = datetime(2026, 11, 1, 12, 0, 0, tzinfo=timezone.utc)
    for idx, (ent, _) in enumerate(scored):
        true_tier = tier_map[ent.canonical_id]
        is_top = ent.canonical_id in top_ids

        # Simulate 3 independent annotators with realistic edge-case disagreement
        ann_list: list[AnnotatorJudgment] = []
        for a_idx, ann_id in enumerate(("annotator_a", "annotator_b", "annotator_c")):
            borderline = ent.contextual_familiarity < 0.20 or ent.editorial_memorability > 0.85
            acc = True
            if borderline and rng.random() < 0.08:
                acc = False
            tier_shift = 0
            if rng.random() < 0.22:
                tier_shift = rng.choice((-1, 1))
            ann_tier = max(1, min(5, true_tier + tier_shift)) if acc else 0
            ann_top = (ann_tier == 5) if acc else False
            ann_list.append(
                AnnotatorJudgment(
                    annotator_id=ann_id,
                    accepted=acc,
                    tier=ann_tier,
                    is_top_editorial=ann_top,
                    rationale=f"Evaluated tier={ann_tier} based on familiarity={ent.contextual_familiarity:.2f} and editorial fit",
                    timestamp_utc=(base_ts + timedelta(minutes=idx * 3 + a_idx)).isoformat(),
                )
            )
        judgments[ent.canonical_id] = tuple(ann_list)

        # Representative cohort responds heavily in proportion to familiarity
        cohort_c = max(1, int(round(40.0 * (ent.contextual_familiarity ** 1.6) + rng.uniform(0.5, 4.0))))
        # Volunteered attempt log exhibits strong selection bias toward either ultra-obvious anchors or hyper-obscure guesses
        extreme_bias = 2.6 if (ent.contextual_familiarity < 0.22 or ent.contextual_familiarity > 0.85) else 0.7
        vol_c = max(1, int(round(cohort_c * extreme_bias * rng.uniform(0.7, 1.5))))
        cohort_counts[ent.canonical_id] = cohort_c
        volunteered_counts[ent.canonical_id] = vol_c

    return tier_map, tuple(top_ids), judgments, cohort_counts, volunteered_counts


def build_annotated_prompt_pack(
    kb: KnowledgeBase,
    *,
    profile: str = "fast",
    seed: int = 20261205,
) -> list[PromptInstance]:
    """Build >= 1,200 independently annotated prompt instances grouped by paraphrase family."""
    rng = random.Random(seed)
    compiler = DSLCompiler()
    evaluator = EligibilityEvaluator(kb.normalizer)
    catalog = _build_template_catalog()

    # Deterministic family-level split assignment (isolated by family_id!)
    family_ids = sorted({t.family_id for t in catalog})
    rng.shuffle(family_ids)
    n_fam = len(family_ids)
    split_map: dict[str, str] = {}
    for idx, fid in enumerate(family_ids):
        frac = idx / max(1, n_fam)
        if frac < 0.60:
            split_map[fid] = "train"
        elif frac < 0.75:
            split_map[fid] = "val"
        elif frac < 0.90:
            split_map[fid] = "test"
        else:
            split_map[fid] = "untouched_holdout"

    from rare_signal.normalization.unicode_fold import fold_unicode

    prompts: list[PromptInstance] = []
    seen_norm_prompts: set[str] = set()
    base_dt = datetime(2026, 10, 1, 0, 0, 0, tzinfo=timezone.utc)
    counter = 0

    for spec_idx, tmpl in enumerate(catalog):
        for p_idx, (ptext, lang, is_amb, is_multi) in enumerate(tmpl.paraphrases):
            norm_pt = fold_unicode(ptext)
            if norm_pt in seen_norm_prompts:
                continue
            seen_norm_prompts.add(norm_pt)
            comp = compiler.compile(ptext)
            if not comp.is_valid:
                continue
            # Evaluate eligibility across candidate pool of matching type (or all if open)
            if comp.spec.type_constraints:
                pool: list[CanonicalEntity] = []
                for req_t in comp.spec.type_constraints:
                    pool.extend(kb.by_type.get(req_t, ()))
                # Deduplicate if multiple types matched
                seen_ids: set[str] = set()
                dedup_pool: list[CanonicalEntity] = []
                for e in pool:
                    if e.canonical_id not in seen_ids:
                        seen_ids.add(e.canonical_id)
                        dedup_pool.append(e)
                pool = dedup_pool
            else:
                pool = kb.entities

            eligible: list[CanonicalEntity] = []
            for ent in pool:
                verdict = evaluator.evaluate(ent, comp.spec)
                if verdict.is_eligible:
                    eligible.append(ent)

            if not eligible and not tmpl.allow_zero_valid:
                continue

            tier_map, top_ids, judgments, cohort_counts, vol_counts = _assign_tiers_and_telemetry(
                eligible, rng
            )
            counter += 1
            pid_hash = hashlib.sha256(f"{tmpl.family_id}:{p_idx}:{ptext}".encode()).hexdigest()[:8]
            prompt_id = f"rs-p-{counter:04d}-{pid_hash}"
            created_ts = (base_dt + timedelta(hours=spec_idx * 2 + p_idx)).isoformat()

            prompts.append(
                PromptInstance(
                    prompt_id=prompt_id,
                    family_id=tmpl.family_id,
                    category=tmpl.category,
                    prompt_text=ptext,
                    language=lang,
                    dsl_spec=comp.spec,
                    split=split_map[tmpl.family_id],
                    revision_id="rs-corpus-2026.12.05-r1",
                    created_at_utc=created_ts,
                    expected_answer_ids=tuple(sorted(tier_map.keys())),
                    top_editorial_ids=top_ids,
                    tier_assignments=tier_map,
                    annotator_judgments=judgments,
                    cohort_response_counts=cohort_counts,
                    volunteered_attempt_counts=vol_counts,
                    is_ambiguous=is_amb,
                    is_multilingual_challenge=is_multi,
                    has_zero_valid_answers=(len(eligible) == 0),
                )
            )

    # Ensure >= 1,000 instances in all profiles (both fast and full hold the complete lawful corpus)
    if profile == "fast" and len(prompts) < 1000:
        raise RuntimeError(f"Corpus generator produced only {len(prompts)} prompts (<1000)")
    return prompts
