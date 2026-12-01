"""Curated historical loanwords, etymological cognates, and cross-linguistic roots."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _lex(
    cid: str,
    etype: str,
    name: str,
    donor_language: str,
    semantic_domain: str,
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
        canonical_id=f"etym_lex:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Linguistics & Wordplay", "History & Politics"),
        aliases=tuple(recs),
        attributes={"donor_language": donor_language.lower(), "domain": semantic_domain.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.43,
        source_ref="oed-etymology-2026:loanwords",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_linguistics_loanwords_etymology_cognates_entities() -> list[CanonicalEntity]:
    """Return curated cross-linguistic loanwords, false friends, and root etyma."""
    return [
        _lex("algebra", "loanword", "Algebra", "Arabic", "mathematics", pmw=6.2, fam=0.87, mem=0.41, aliases=("al-jabr",)),
        _lex("algorithm", "loanword", "Algorithm", "Arabic", "mathematics", pmw=9.5, fam=0.93, mem=0.28, aliases=("al-Khwarizmi",)),
        _lex("azimuth", "loanword", "Azimuth", "Arabic", "astronomy", pmw=0.92, fam=0.30, mem=0.90),
        _lex("nadir", "loanword", "Nadir", "Arabic", "astronomy", pmw=1.4, fam=0.42, mem=0.87),
        _lex("zenith", "loanword", "Zenith", "Arabic", "astronomy", pmw=2.1, fam=0.58, mem=0.81),
        _lex("amber", "loanword", "Amber", "Arabic", "mineralogy", pmw=4.3, fam=0.80, mem=0.53),
        _lex("camphor", "loanword", "Camphor", "Sanskrit", "botany", pmw=0.87, fam=0.28, mem=0.91),
        _lex("saffron", "loanword", "Saffron", "Arabic", "culinary", pmw=2.6, fam=0.65, mem=0.77),
        _lex("tariff", "loanword", "Tariff", "Arabic", "commerce", pmw=5.8, fam=0.85, mem=0.44),
        _lex("magazine", "loanword", "Magazine", "Arabic", "publishing", pmw=11.2, fam=0.94, mem=0.22),
        _lex("shampoo", "loanword", "Shampoo", "Hindi", "personal_care", pmw=4.9, fam=0.82, mem=0.49),
        _lex("pajamas", "loanword", "Pajamas", "Persian", "apparel", pmw=3.7, fam=0.75, mem=0.64, aliases=("Pyjamas",)),
        _lex("bazaar", "loanword", "Bazaar", "Persian", "commerce", pmw=2.8, fam=0.68, mem=0.75),
        _lex("caravan", "loanword", "Caravan", "Persian", "travel", pmw=3.1, fam=0.70, mem=0.69),
        _lex("spinach", "loanword", "Spinach", "Persian", "culinary", pmw=4.2, fam=0.79, mem=0.55),
        _lex("tulip", "loanword", "Tulip", "Turkish", "botany", pmw=3.6, fam=0.74, mem=0.65),
        _lex("kiosk", "loanword", "Kiosk", "Turkish", "architecture", pmw=2.9, fam=0.69, mem=0.73),
        _lex("yogurt", "loanword", "Yogurt", "Turkish", "culinary", pmw=5.4, fam=0.84, mem=0.46),
        _lex("kangaroo", "loanword", "Kangaroo", "Guugu Yimithirr", "zoology", pmw=4.1, fam=0.78, mem=0.58),
        _lex("boomerang", "loanword", "Boomerang", "Dharug", "artifact", pmw=2.7, fam=0.67, mem=0.76),
        _lex("koala", "loanword", "Koala", "Dharug", "zoology", pmw=3.5, fam=0.73, mem=0.66),
        _lex("canoe", "loanword", "Canoe", "Taino", "maritime", pmw=4.5, fam=0.81, mem=0.51),
        _lex("hammock", "loanword", "Hammock", "Taino", "artifact", pmw=2.4, fam=0.62, mem=0.78),
        _lex("hurricane", "loanword", "Hurricane", "Taino", "meteorology", pmw=8.4, fam=0.91, mem=0.33),
        _lex("chocolate", "loanword", "Chocolate", "Nahuatl", "culinary", pmw=14.1, fam=0.96, mem=0.18),
        _lex("avocado", "loanword", "Avocado", "Nahuatl", "culinary", pmw=5.6, fam=0.85, mem=0.45),
        _lex("coyote", "loanword", "Coyote", "Nahuatl", "zoology", pmw=3.8, fam=0.76, mem=0.62),
        _lex("quinoa", "loanword", "Quinoa", "Quechua", "culinary", pmw=2.2, fam=0.59, mem=0.80),
        _lex("condor", "loanword", "Condor", "Quechua", "zoology", pmw=1.8, fam=0.49, mem=0.84),
        _lex("typhoon", "loanword", "Typhoon", "Cantonese", "meteorology", pmw=3.4, fam=0.72, mem=0.67),
        _lex("ketchup", "loanword", "Ketchup", "Hokkien", "culinary", pmw=4.7, fam=0.82, mem=0.50),
        _lex("tsunami", "loanword", "Tsunami", "Japanese", "geology", pmw=5.9, fam=0.86, mem=0.42),
        _lex("origami", "loanword", "Origami", "Japanese", "art", pmw=2.5, fam=0.64, mem=0.78),
        _lex("karaoke", "loanword", "Karaoke", "Japanese", "music", pmw=4.6, fam=0.81, mem=0.51),
        _lex("mammoth", "loanword", "Mammoth", "Russian", "paleontology", pmw=3.3, fam=0.71, mem=0.68),
        _lex("steppe", "loanword", "Steppe", "Russian", "geography", pmw=1.5, fam=0.44, mem=0.85),
        _lex("tundra", "loanword", "Tundra", "Kildin Sami", "geography", pmw=2.1, fam=0.57, mem=0.81),
        _lex("geyser", "loanword", "Geyser", "Icelandic", "geology", pmw=1.9, fam=0.53, mem=0.82),
        _lex("fjord", "loanword", "Fjord", "Norwegian", "geography", pmw=2.3, fam=0.61, mem=0.79),
        _lex("sauna", "loanword", "Sauna", "Finnish", "architecture", pmw=3.9, fam=0.77, mem=0.60),
        _lex("robot_word", "loanword", "Robot", "Czech", "technology", pmw=12.4, fam=0.95, mem=0.20),
        _lex("vampire", "loanword", "Vampire", "Serbian", "folklore", pmw=7.1, fam=0.90, mem=0.36),
        _lex("sabotage", "loanword", "Sabotage", "French", "history", pmw=3.2, fam=0.70, mem=0.68),
        _lex("renaissance", "loanword", "Renaissance", "French", "history", pmw=8.9, fam=0.92, mem=0.30),
        _lex("zeitgeist", "loanword", "Zeitgeist", "German", "philosophy", pmw=1.3, fam=0.39, mem=0.89),
    ]
