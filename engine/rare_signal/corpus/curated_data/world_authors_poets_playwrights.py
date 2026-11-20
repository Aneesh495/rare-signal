"""Curated global novelists, poets, dramatists, and classical literary pioneers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _auth(
    cid: str,
    etype: str,
    name: str,
    nationality: str,
    era_year: int,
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
        canonical_id=f"lit_auth_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Literature & Mythology",),
        aliases=tuple(recs),
        attributes={"nationality": nationality.lower(), "year": era_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="wikidata-cc0-snapshot-2026:world_authors",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_world_authors_poets_entities() -> list[CanonicalEntity]:
    """Return curated world poets, dramatists, and literary figures."""
    return [
        _auth("murasaki", "author", "Murasaki Shikibu", "Japan", 1008, pmw=1.3, fam=0.39, mem=0.91),
        _auth("sei_shonagon", "author", "Sei Shonagon", "Japan", 1002, pmw=0.61, fam=0.20, mem=0.94, aliases=("Sei Shōnagon",)),
        _auth("ferdowsi", "author", "Ferdowsi", "Persia", 1010, pmw=0.92, fam=0.28, mem=0.92),
        _auth("hafez", "author", "Hafez", "Persia", 1368, pmw=1.8, fam=0.46, mem=0.88, aliases=("Hafiz",)),
        _auth("saadi", "author", "Saadi Shirazi", "Persia", 1258, pmw=0.74, fam=0.23, mem=0.91),
        _auth("sor_juana", "author", "Sor Juana Ines de la Cruz", "Mexico", 1689, pmw=1.1, fam=0.33, mem=0.93, aliases=("Sor Juana",)),
        _auth("rabindranath", "author", "Rabindranath Tagore", "India", 1913, pmw=3.2, fam=0.66, mem=0.77),
        _auth("kalidasa", "author", "Kalidasa", "India", 400, pmw=0.88, fam=0.26, mem=0.92),
        _auth("matsuo_basho", "author", "Matsuo Basho", "Japan", 1689, pmw=1.9, fam=0.51, mem=0.86, aliases=("Basho",)),
        _auth("li_bai", "author", "Li Bai", "China", 744, pmw=2.3, fam=0.54, mem=0.83, aliases=("Li Po",)),
        _auth("du_fu", "author", "Du Fu", "China", 759, pmw=1.4, fam=0.39, mem=0.89),
        _auth("sappho", "author", "Sappho", "Greece", -600, pmw=3.4, fam=0.72, mem=0.69),
        _auth("aeschylus", "author", "Aeschylus", "Greece", -458, pmw=2.1, fam=0.55, mem=0.81),
        _auth("euripides", "author", "Euripides", "Greece", -431, pmw=2.7, fam=0.62, mem=0.76),
        _auth("aristophanes", "author", "Aristophanes", "Greece", -411, pmw=2.2, fam=0.56, mem=0.80),
        _auth("ovid", "author", "Ovid", "Rome", 8, pmw=4.1, fam=0.77, mem=0.59),
        _auth("lucretius", "author", "Lucretius", "Rome", -55, pmw=1.2, fam=0.34, mem=0.89),
        _auth("machado_de_assis", "author", "Machado de Assis", "Brazil", 1881, pmw=0.95, fam=0.29, mem=0.93),
        _auth("clarice_lispector", "author", "Clarice Lispector", "Brazil", 1964, pmw=1.6, fam=0.41, mem=0.89),
        _auth("christine_de_pizan", "author", "Christine de Pizan", "France", 1405, pmw=0.68, fam=0.21, mem=0.94),
        _auth("wislawa_szymborska", "author", "Wislawa Szymborska", "Poland", 1996, pmw=0.84, fam=0.25, mem=0.92, aliases=("Wisława Szymborska",)),
        _auth("wole_soyinka", "author", "Wole Soyinka", "Nigeria", 1986, pmw=1.4, fam=0.38, mem=0.89),
        _auth("ngugi_wa_thiongo", "author", "Ngugi wa Thiong'o", "Kenya", 1977, pmw=0.91, fam=0.28, mem=0.92),
        _auth("amadu_hampate_ba", "author", "Amadou Hampate Ba", "Mali", 1973, pmw=0.29, fam=0.09, mem=0.96),
        _auth("olga_tokarczuk", "author", "Olga Tokarczuk", "Poland", 2018, pmw=1.5, fam=0.39, mem=0.89),
        _auth("naguib_mahfouz", "author", "Naguib Mahfouz", "Egypt", 1988, pmw=1.7, fam=0.44, mem=0.87),
    ]
