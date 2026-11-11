"""Curated world islands, archipelagos, volcanic atolls, and major peninsulas."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _isl(
    cid: str,
    etype: str,
    name: str,
    ocean_or_sea: str,
    sovereign: str,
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
        canonical_id=f"geo_isl:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography",),
        aliases=tuple(recs),
        attributes={"body_of_water": ocean_or_sea.lower(), "sovereign": sovereign.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="natural-earth-2026:islands",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_world_islands_peninsulas_entities() -> list[CanonicalEntity]:
    """Return curated world islands, archipelagos, and peninsulas."""
    return [
        _isl("borneo", "island", "Borneo", "Pacific Ocean", "Brunei/Indonesia/Malaysia", pmw=4.5, fam=0.77, mem=0.52),
        _isl("sumatra", "island", "Sumatra", "Indian Ocean", "Indonesia", pmw=3.8, fam=0.71, mem=0.58),
        _isl("sulawesi", "island", "Sulawesi", "Pacific Ocean", "Indonesia", pmw=1.7, fam=0.43, mem=0.88, aliases=("Celebes",)),
        _isl("hokkaido", "island", "Hokkaido", "Pacific Ocean", "Japan", pmw=3.2, fam=0.66, mem=0.63),
        _isl("shikoku", "island", "Shikoku", "Pacific Ocean", "Japan", pmw=0.84, fam=0.25, mem=0.89),
        _isl("kyushu", "island", "Kyushu", "Pacific Ocean", "Japan", pmw=1.6, fam=0.41, mem=0.82),
        _isl("luzon", "island", "Luzon", "Pacific Ocean", "Philippines", pmw=1.9, fam=0.46, mem=0.81),
        _isl("mindanao", "island", "Mindanao", "Pacific Ocean", "Philippines", pmw=1.5, fam=0.39, mem=0.83),
        _isl("palawan", "island", "Palawan", "Sulu Sea", "Philippines", pmw=0.78, fam=0.23, mem=0.89),
        _isl("tasmania", "island", "Tasmania", "Tasman Sea", "Australia", pmw=5.1, fam=0.84, mem=0.42),
        _isl("new_guinea", "island", "New Guinea", "Pacific Ocean", "Indonesia/Papua New Guinea", pmw=4.9, fam=0.79, mem=0.48),
        _isl("ellesmere", "island", "Ellesmere Island", "Arctic Ocean", "Canada", pmw=0.56, fam=0.18, mem=0.92),
        _isl("baffin", "island", "Baffin Island", "Arctic Ocean", "Canada", pmw=0.94, fam=0.29, mem=0.89),
        _isl("spitsbergen", "island", "Spitsbergen", "Arctic Ocean", "Norway", pmw=0.72, fam=0.23, mem=0.91),
        _isl("novaya_zemlya", "island", "Novaya Zemlya", "Arctic Ocean", "Russia", pmw=0.48, fam=0.16, mem=0.94),
        _isl("sakhalin", "island", "Sakhalin", "Sea of Okhotsk", "Russia", pmw=1.1, fam=0.31, mem=0.88),
        _isl("wrangel", "island", "Wrangel Island", "Arctic Ocean", "Russia", pmw=0.34, fam=0.11, mem=0.95),
        _isl("gotland", "island", "Gotland", "Baltic Sea", "Sweden", pmw=0.88, fam=0.27, mem=0.90),
        _isl("bornholm", "island", "Bornholm", "Baltic Sea", "Denmark", pmw=0.46, fam=0.15, mem=0.91),
        _isl("corsica", "island", "Corsica", "Mediterranean", "France", pmw=3.9, fam=0.73, mem=0.59, aliases=("Corse",)),
        _isl("sardinia", "island", "Sardinia", "Mediterranean", "Italy", pmw=4.4, fam=0.76, mem=0.54, aliases=("Sardegna",)),
        _isl("crete", "island", "Crete", "Mediterranean", "Greece", pmw=5.3, fam=0.82, mem=0.47, aliases=("Kriti",)),
        _isl("rhodes", "island", "Rhodes", "Aegean Sea", "Greece", pmw=4.1, fam=0.74, mem=0.55),
        _isl("socotra_isl", "island", "Socotra Island", "Arabian Sea", "Yemen", pmw=0.58, fam=0.19, mem=0.95),
        _isl("zanzibar_unguja", "island", "Unguja", "Indian Ocean", "Tanzania", pmw=0.35, fam=0.12, mem=0.95, aliases=("Zanzibar Island",)),
        _isl("st_helena", "island", "Saint Helena", "Atlantic Ocean", "United Kingdom", pmw=1.6, fam=0.44, mem=0.88),
        _isl("ascension", "island", "Ascension Island", "Atlantic Ocean", "United Kingdom", pmw=0.89, fam=0.27, mem=0.91),
        _isl("south_georgia", "island", "South Georgia", "Southern Ocean", "United Kingdom", pmw=1.2, fam=0.34, mem=0.90),
        _isl("bouvet", "island", "Bouvet Island", "Southern Ocean", "Norway", pmw=0.22, fam=0.08, mem=0.97),
        _isl("rapa_nui", "island", "Rapa Nui", "Pacific Ocean", "Chile", pmw=1.7, fam=0.48, mem=0.89, aliases=("Easter Island",)),
        _isl("marquesas", "archipelago", "Marquesas Islands", "Pacific Ocean", "French Polynesia", pmw=0.61, fam=0.20, mem=0.92),
        _isl("chagos", "archipelago", "Chagos Archipelago", "Indian Ocean", "United Kingdom", pmw=0.79, fam=0.24, mem=0.92),
        _isl("lofoten", "archipelago", "Lofoten", "Norwegian Sea", "Norway", pmw=0.88, fam=0.27, mem=0.91),
        _isl("faroe_arch", "archipelago", "Faroe Islands", "North Atlantic", "Denmark", pmw=2.1, fam=0.55, mem=0.80),
        _isl("kamchatka", "peninsula", "Kamchatka", "Pacific Ocean", "Russia", pmw=1.4, fam=0.39, mem=0.90),
        _isl("yucatan", "peninsula", "Yucatan", "Gulf of Mexico", "Mexico", pmw=3.2, fam=0.69, mem=0.64, aliases=("Yucatán",)),
        _isl("jutland", "peninsula", "Jutland", "North Sea", "Denmark", pmw=1.6, fam=0.44, mem=0.85),
        _isl("peloponnese", "peninsula", "Peloponnese", "Mediterranean", "Greece", pmw=1.8, fam=0.47, mem=0.84),
        _isl("crimea", "peninsula", "Crimea", "Black Sea", "Ukraine", pmw=5.4, fam=0.78, mem=0.52),
        _isl("kola", "peninsula", "Kola Peninsula", "Barents Sea", "Russia", pmw=0.59, fam=0.19, mem=0.92),
    ]
