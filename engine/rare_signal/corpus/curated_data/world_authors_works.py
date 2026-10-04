"""Curated world authors, poets, playwrights, and pen-name aliases."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _au(
    cid: str,
    name: str,
    nationality: str,
    birth_year: int,
    *,
    pmw: float,
    fam: float,
    mem: float,
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=name, normalized=fold_unicode(name))] + [
        AliasRecord(surface=a, normalized=fold_unicode(a)) for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"author:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="author",
        categories=("Literature & Mythology",),
        aliases=tuple(alias_recs),
        attributes={"nationality": nationality.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.37,
        source_ref="wikidata-cc0-snapshot-2026:authors",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=birth_year,
    )


def load_world_authors_entities() -> list[CanonicalEntity]:
    """Return world authors and poets with canonical identities and literary pen names."""
    return [
        _au("george_eliot", "George Eliot", "english", 1819, pmw=9.4, fam=0.81, mem=0.45, aliases=("Mary Ann Evans",)),
        _au("mark_twain", "Mark Twain", "american", 1835, pmw=28.0, fam=0.97, mem=0.14, aliases=("Samuel Clemens",)),
        _au("george_orwell", "George Orwell", "english", 1903, pmw=24.0, fam=0.95, mem=0.18, aliases=("Eric Arthur Blair",)),
        _au("voltaire", "Voltaire", "french", 1694, pmw=16.0, fam=0.91, mem=0.28, aliases=("Francois-Marie Arouet",)),
        _au("moliere", "Moliere", "french", 1622, pmw=7.8, fam=0.77, mem=0.49, aliases=("Jean-Baptiste Poquelin",)),
        _au("pablo_neruda", "Pablo Neruda", "chilean", 1904, pmw=6.4, fam=0.75, mem=0.52, aliases=("Ricardo Reyes",)),
        _au("jane_austen", "Jane Austen", "english", 1775, pmw=26.0, fam=0.96, mem=0.16),
        _au("charlotte_bronte", "Charlotte Bronte", "english", 1816, pmw=11.0, fam=0.86, mem=0.35, aliases=("Currer Bell",)),
        _au("emily_bronte", "Emily Bronte", "english", 1818, pmw=9.8, fam=0.84, mem=0.38, aliases=("Ellis Bell",)),
        _au("fyodor_dostoevsky", "Fyodor Dostoevsky", "russian", 1821, pmw=14.0, fam=0.89, mem=0.31),
        _au("leo_tolstoy", "Leo Tolstoy", "russian", 1828, pmw=19.0, fam=0.93, mem=0.22),
        _au("anton_chekhov", "Anton Chekhov", "russian", 1860, pmw=11.0, fam=0.85, mem=0.36),
        _au("franz_kafka", "Franz Kafka", "austrian", 1883, pmw=17.0, fam=0.91, mem=0.29),
        _au("virginia_woolf", "Virginia Woolf", "english", 1882, pmw=18.0, fam=0.92, mem=0.27),
        _au("gabriel_garcia_marquez", "Gabriel Garcia Marquez", "colombian", 1927, pmw=9.2, fam=0.83, mem=0.41),
        _au("chinua_achebe", "Chinua Achebe", "nigerian", 1930, pmw=6.8, fam=0.76, mem=0.51),
        _au("rabindranath_tagore", "Rabindranath Tagore", "indian", 1861, pmw=5.1, fam=0.67, mem=0.63),
        _au("natsume_soseki", "Natsume Soseki", "japanese", 1867, pmw=2.4, fam=0.42, mem=0.84),
        _au("fernando_pessoa", "Fernando Pessoa", "portuguese", 1888, pmw=2.8, fam=0.45, mem=0.83),
        _au("sor_juana", "Sor Juana Ines de la Cruz", "mexican", 1648, pmw=1.9, fam=0.34, mem=0.88),
        _au("christine_de_pizan", "Christine de Pizan", "french", 1364, pmw=1.4, fam=0.27, mem=0.91),
        _au("sei_shonagon", "Sei Shonagon", "japanese", 966, pmw=1.3, fam=0.25, mem=0.92),
        _au("omar_khayyam", "Omar Khayyam", "persian", 1048, pmw=4.3, fam=0.61, mem=0.68),
        _au("hafez", "Hafez", "persian", 1315, pmw=3.2, fam=0.52, mem=0.74),
        _au("rumi", "Rumi", "persian", 1207, pmw=11.0, fam=0.86, mem=0.38),
        _au("dante_alighieri", "Dante Alighieri", "italian", 1265, pmw=18.0, fam=0.92, mem=0.26, aliases=("Dante",)),
        _au("giovanni_boccaccio", "Giovanni Boccaccio", "italian", 1313, pmw=3.1, fam=0.49, mem=0.77),
        _au("miguel_de_cervantes", "Miguel de Cervantes", "spanish", 1547, pmw=14.0, fam=0.89, mem=0.31),
        _au("octavio_paz", "Octavio Paz", "mexican", 1914, pmw=4.2, fam=0.59, mem=0.69),
        _au("wisława_poet", "Czeslaw Milosz", "polish", 1911, pmw=2.5, fam=0.41, mem=0.84),
        _au("emily_dickinson", "Emily Dickinson", "american", 1830, pmw=16.0, fam=0.91, mem=0.26),
        _au("walt_whitman", "Walt Whitman", "american", 1819, pmw=17.0, fam=0.91, mem=0.26),
        _au("langston_hughes", "Langston Hughes", "american", 1901, pmw=12.0, fam=0.86, mem=0.35),
        _au("zora_neale_hurston", "Zora Neale Hurston", "american", 1891, pmw=8.4, fam=0.79, mem=0.45),
        _au("italo_calvino", "Italo Calvino", "italian", 1923, pmw=4.8, fam=0.63, mem=0.67),
        _au("wislawa_szymborska_au", "Umberto Eco", "italian", 1932, pmw=7.9, fam=0.77, mem=0.49),
    ]
