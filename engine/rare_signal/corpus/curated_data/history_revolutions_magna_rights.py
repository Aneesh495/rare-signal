"""Curated constitutional revolutions, foundational charters, and independence declarations."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _hist(
    cid: str,
    etype: str,
    name: str,
    polity: str,
    year: int,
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
        canonical_id=f"hist_rev:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics",),
        aliases=tuple(recs),
        attributes={"polity": polity.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref="constitute-2026:historic-charters",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_history_revolutions_magna_rights_entities() -> list[CanonicalEntity]:
    """Return curated constitutional milestones, uprisings, and civic rights charters."""
    return [
        _hist("magna_carta", "charter", "Magna Carta", "England", 1215, pmw=4.6, fam=0.81, mem=0.51),
        _hist("habeas_corpus_act", "charter", "Habeas Corpus Act 1679", "England", 1679, pmw=0.84, fam=0.27, mem=0.90),
        _hist("english_bill_of_rights", "charter", "Bill of Rights 1689", "England", 1689, pmw=1.5, fam=0.44, mem=0.85),
        _hist("glorious_revolution", "revolution", "Glorious Revolution", "England", 1688, pmw=2.1, fam=0.58, mem=0.81),
        _hist("french_revolution", "revolution", "French Revolution", "France", 1789, pmw=6.8, fam=0.88, mem=0.38),
        _hist("declaration_rights_man", "charter", "Declaration of the Rights of Man", "France", 1789, pmw=2.4, fam=0.62, mem=0.78),
        _hist("haitian_revolution", "revolution", "Haitian Revolution", "Haiti", 1791, pmw=2.2, fam=0.59, mem=0.80),
        _hist("haitian_constitution_1805", "charter", "Haitian Constitution of 1805", "Haiti", 1805, pmw=0.41, fam=0.13, mem=0.94),
        _hist("charter_of_kurukan_fuga", "charter", "Kouroukan Fouga", "Mali Empire", 1236, pmw=0.29, fam=0.09, mem=0.96, aliases=("Manden Charter",)),
        _hist("polish_may_3", "charter", "Constitution of 3 May 1791", "Poland-Lithuania", 1791, pmw=0.53, fam=0.17, mem=0.93),
        _hist("corsican_constitution", "charter", "Corsican Constitution", "Corsica", 1755, pmw=0.27, fam=0.08, mem=0.96),
        _hist("cadiz_constitution", "charter", "Spanish Constitution of 1812", "Spain", 1812, pmw=0.48, fam=0.15, mem=0.94, aliases=("La Pepa",)),
        _hist("meiji_restoration", "revolution", "Meiji Restoration", "Japan", 1868, pmw=3.1, fam=0.70, mem=0.69),
        _hist("xinhai_revolution", "revolution", "Xinhai Revolution", "China", 1911, pmw=0.95, fam=0.31, mem=0.89),
        _hist("mexican_revolution", "revolution", "Mexican Revolution", "Mexico", 1910, pmw=2.9, fam=0.68, mem=0.74),
        _hist("queretaro_constitution", "charter", "Constitution of Mexico 1917", "Mexico", 1917, pmw=0.46, fam=0.15, mem=0.93),
        _hist("weimar_constitution", "charter", "Weimar Constitution", "Germany", 1919, pmw=1.2, fam=0.37, mem=0.88),
        _hist("velvet_revolution", "revolution", "Velvet Revolution", "Czechoslovakia", 1989, pmw=2.3, fam=0.61, mem=0.79),
        _hist("carnation_revolution", "revolution", "Carnation Revolution", "Portugal", 1974, pmw=1.1, fam=0.35, mem=0.88),
        _hist("singing_revolution", "revolution", "Singing Revolution", "Baltic States", 1987, pmw=0.76, fam=0.24, mem=0.91),
        _hist("rose_revolution", "revolution", "Rose Revolution", "Georgia", 2003, pmw=0.89, fam=0.29, mem=0.89),
        _hist("orange_revolution", "revolution", "Orange Revolution", "Ukraine", 2004, pmw=1.6, fam=0.46, mem=0.84),
        _hist("tulip_revolution", "revolution", "Tulip Revolution", "Kyrgyzstan", 2005, pmw=0.44, fam=0.14, mem=0.94),
        _hist("jasmine_revolution", "revolution", "Tunisian Revolution", "Tunisia", 2010, pmw=1.3, fam=0.40, mem=0.87, aliases=("Jasmine Revolution",)),
        _hist("solidarity_gdansk", "charter", "Gdansk Agreement", "Poland", 1980, pmw=0.52, fam=0.17, mem=0.93),
        _hist("charter_77", "charter", "Charter 77", "Czechoslovakia", 1977, pmw=0.68, fam=0.22, mem=0.92),
        _hist("seneca_falls", "charter", "Declaration of Sentiments", "United States", 1848, pmw=1.1, fam=0.34, mem=0.88),
        _hist("atlantic_charter", "charter", "Atlantic Charter", "Allies", 1941, pmw=1.9, fam=0.53, mem=0.81),
        _hist("udhr_1948", "charter", "Universal Declaration of Human Rights", "United Nations", 1948, pmw=4.4, fam=0.80, mem=0.53),
        _hist("freedom_charter", "charter", "Freedom Charter", "South Africa", 1955, pmw=0.82, fam=0.26, mem=0.91),
        _hist("treaty_of_waitangi", "charter", "Treaty of Waitangi", "New Zealand", 1840, pmw=2.5, fam=0.64, mem=0.77),
        _hist("mayflower_compact", "charter", "Mayflower Compact", "Plymouth Colony", 1620, pmw=2.0, fam=0.55, mem=0.82),
        _hist("iroquois_gayanashagowa", "charter", "Great Law of Peace", "Haudenosaunee", 1450, pmw=0.74, fam=0.24, mem=0.91, aliases=("Gayanashagowa",)),
        _hist("statute_of_kalisz", "charter", "Statute of Kalisz", "Poland", 1264, pmw=0.26, fam=0.08, mem=0.96),
        _hist("golden_bull_1222", "charter", "Golden Bull of 1222", "Hungary", 1222, pmw=0.39, fam=0.12, mem=0.95),
        _hist("cyrus_cylinder", "charter", "Cyrus Cylinder", "Achaemenid Empire", -539, pmw=0.91, fam=0.29, mem=0.90),
        _hist("ashoka_edicts", "charter", "Edicts of Ashoka", "Maurya Empire", -250, pmw=0.86, fam=0.28, mem=0.90),
        _hist("peace_of_westphalia", "charter", "Peace of Westphalia", "Holy Roman Empire", 1648, pmw=2.2, fam=0.60, mem=0.79),
        _hist("edict_of_nantes", "charter", "Edict of Nantes", "France", 1598, pmw=1.4, fam=0.42, mem=0.86),
        _hist("edict_of_milan", "charter", "Edict of Milan", "Roman Empire", 313, pmw=1.5, fam=0.45, mem=0.85),
    ]
