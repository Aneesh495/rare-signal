"""Curated writing systems, scripts, language isolates, and world dialects."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _scr_item(
    cid: str,
    etype: str,
    name: str,
    family: str,
    region: str,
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
        canonical_id=f"ling_scr:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Language & Linguistics", "History & Politics"),
        aliases=tuple(recs),
        attributes={"family": family.lower(), "region": region.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.51,
        source_ref="unicode-iso15924-2026:scripts",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_world_scripts_dialects_entities() -> list[CanonicalEntity]:
    """Return curated writing systems and underrepresented/isolate languages."""
    return [
        _scr_item("hangul", "writing_system", "Hangul", "featural_alphabet", "Korea", pmw=3.2, fam=0.69, mem=0.73, aliases=("Hangeul",)),
        _scr_item("hiragana", "writing_system", "Hiragana", "syllabary", "Japan", pmw=2.4, fam=0.61, mem=0.79),
        _scr_item("katakana", "writing_system", "Katakana", "syllabary", "Japan", pmw=2.1, fam=0.58, mem=0.80),
        _scr_item("devanagari", "writing_system", "Devanagari", "abugida", "South Asia", pmw=1.8, fam=0.48, mem=0.87),
        _scr_item("geez", "writing_system", "Ge'ez", "abugida", "Ethiopia", pmw=0.68, fam=0.19, mem=0.94, aliases=("Ethiopic",)),
        _scr_item("tifinagh", "writing_system", "Tifinagh", "abjad", "North Africa", pmw=0.34, fam=0.11, mem=0.96),
        _scr_item("glagolitic", "writing_system", "Glagolitic", "alphabet", "Slavic", pmw=0.45, fam=0.14, mem=0.95),
        _scr_item("ogham", "writing_system", "Ogham", "alphabet", "Ireland", pmw=0.71, fam=0.22, mem=0.93),
        _scr_item("cuneiform", "writing_system", "Cuneiform", "logosyllabic", "Mesopotamia", pmw=3.5, fam=0.72, mem=0.69),
        _scr_item("linear_b", "writing_system", "Linear B", "syllabary", "Aegean", pmw=1.2, fam=0.33, mem=0.92),
        _scr_item("linear_a", "writing_system", "Linear A", "undeciphered", "Crete", pmw=0.79, fam=0.25, mem=0.94),
        _scr_item("rongorongo", "writing_system", "Rongorongo", "undeciphered", "Rapa Nui", pmw=0.29, fam=0.10, mem=0.97),
        _scr_item("n_ko", "writing_system", "N'Ko", "alphabet", "West Africa", pmw=0.24, fam=0.08, mem=0.96, aliases=("Nko",)),
        _scr_item("cherokee_syllabary", "writing_system", "Cherokee Syllabary", "syllabary", "North America", pmw=0.88, fam=0.27, mem=0.91),
        _scr_item("baybayin", "writing_system", "Baybayin", "abugida", "Philippines", pmw=0.42, fam=0.14, mem=0.93),
        _scr_item("khmer_script", "writing_system", "Khmer Script", "abugida", "Cambodia", pmw=0.67, fam=0.19, mem=0.87),
        _scr_item("armenia_script", "writing_system", "Armenian Alphabet", "alphabet", "Caucasus", pmw=0.95, fam=0.29, mem=0.85),
        _scr_item("georgian_mkhedruli", "writing_system", "Mkhedruli", "alphabet", "Georgia", pmw=0.31, fam=0.10, mem=0.95),
        _scr_item("euskara", "language_isolate", "Basque", "isolate", "Iberia", pmw=4.4, fam=0.71, mem=0.69, aliases=("Euskara",)),
        _scr_item("ainu", "language_isolate", "Ainu", "isolate", "Hokkaido", pmw=1.3, fam=0.35, mem=0.90),
        _scr_item("burushaski", "language_isolate", "Burushaski", "isolate", "Karakoram", pmw=0.21, fam=0.07, mem=0.97),
        _scr_item("ket", "language_isolate", "Ket", "yeniseian", "Siberia", pmw=0.33, fam=0.10, mem=0.95),
        _scr_item("piraha", "language_isolate", "Piraha", "mura", "Amazon", pmw=0.58, fam=0.19, mem=0.95, aliases=("Pirahã",)),
        _scr_item("nivkh", "language_isolate", "Nivkh", "isolate", "Amur", pmw=0.19, fam=0.06, mem=0.96),
        _scr_item("sumerian", "language_isolate", "Sumerian", "isolate", "Mesopotamia", pmw=3.8, fam=0.71, mem=0.72),
        _scr_item("elamite", "language_isolate", "Elamite", "isolate", "Iran", pmw=0.49, fam=0.14, mem=0.93),
        _scr_item("koreanic_jeju", "language_rare", "Jejueo", "koreanic", "Jeju Island", pmw=0.15, fam=0.05, mem=0.96),
        _scr_item("silbo_gomero", "language_rare", "Silbo Gomero", "whistled_register", "Canary Islands", pmw=0.36, fam=0.13, mem=0.97),
        _scr_item("guaraní", "language_rare", "Guarani", "tupian", "Paraguay", pmw=1.4, fam=0.37, mem=0.89, aliases=("Guaraní",)),
        _scr_item("quechua", "language_rare", "Quechua", "quechuan", "Andes", pmw=2.9, fam=0.63, mem=0.78),
        _scr_item("amharic", "language_rare", "Amharic", "semitic", "Ethiopia", pmw=2.5, fam=0.58, mem=0.81),
        _scr_item("tagalog", "language_rare", "Tagalog", "austronesian", "Philippines", pmw=4.1, fam=0.74, mem=0.61),
    ]
