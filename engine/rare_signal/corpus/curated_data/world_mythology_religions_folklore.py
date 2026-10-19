"""Extended world mythology, folklore figures, and classical epics across traditions."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _my(
    cid: str,
    etype: str,
    name: str,
    attrs: dict[str, object],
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
        canonical_id=f"myth_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Literature & Mythology",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref="wikidata-cc0-snapshot-2026:mythology_ext",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_world_mythology_extended_entities() -> list[CanonicalEntity]:
    """Return extended mythological deities and classical works across world traditions."""
    return [
        _my("poseidon", "mythological_figure", "Poseidon", {"pantheon": "greek", "domain": "sea"}, pmw=16.0, fam=0.94, mem=0.22),
        _my("artemis", "mythological_figure", "Artemis", {"pantheon": "greek", "domain": "hunt"}, pmw=11.0, fam=0.88, mem=0.34),
        _my("hermes", "mythological_figure", "Hermes", {"pantheon": "greek", "domain": "messenger"}, pmw=14.0, fam=0.90, mem=0.30),
        _my("demeter", "mythological_figure", "Demeter", {"pantheon": "greek", "domain": "harvest"}, pmw=4.9, fam=0.65, mem=0.63),
        _my("hestia", "mythological_figure", "Hestia", {"pantheon": "greek", "domain": "hearth"}, pmw=3.8, fam=0.56, mem=0.71),
        _my("dionysus", "mythological_figure", "Dionysus", {"pantheon": "greek", "domain": "wine"}, pmw=7.4, fam=0.79, mem=0.47, aliases=("Bacchus",)),
        _my("persephone", "mythological_figure", "Persephone", {"pantheon": "greek", "domain": "spring"}, pmw=6.2, fam=0.74, mem=0.55),
        _my("nemesis", "mythological_figure", "Nemesis", {"pantheon": "greek", "domain": "retribution"}, pmw=9.8, fam=0.83, mem=0.41),
        _my("hypnos", "mythological_figure", "Hypnos", {"pantheon": "greek", "domain": "sleep"}, pmw=1.8, fam=0.35, mem=0.84),
        _my("thanatos", "mythological_figure", "Thanatos", {"pantheon": "greek", "domain": "death"}, pmw=2.4, fam=0.44, mem=0.79),
        _my("morpheus", "mythological_figure", "Morpheus", {"pantheon": "greek", "domain": "dreams"}, pmw=5.4, fam=0.71, mem=0.57),
        _my("minerva", "mythological_figure", "Minerva", {"pantheon": "roman", "domain": "wisdom"}, pmw=6.8, fam=0.74, mem=0.52),
        _my("bellona", "mythological_figure", "Bellona", {"pantheon": "roman", "domain": "war"}, pmw=1.4, fam=0.28, mem=0.87),
        _my("pomona", "mythological_figure", "Pomona", {"pantheon": "roman", "domain": "orchards"}, pmw=2.1, fam=0.36, mem=0.81),
        _my("vesta", "mythological_figure", "Vesta", {"pantheon": "roman", "domain": "hearth"}, pmw=3.2, fam=0.49, mem=0.74),
        _my("vulcan", "mythological_figure", "Vulcan", {"pantheon": "roman", "domain": "forge"}, pmw=6.5, fam=0.72, mem=0.54),
        _my("loki", "mythological_figure", "Loki", {"pantheon": "norse", "domain": "trickster"}, pmw=18.0, fam=0.94, mem=0.21),
        _my("thor", "mythological_figure", "Thor", {"pantheon": "norse", "domain": "thunder"}, pmw=28.0, fam=0.97, mem=0.14),
        _my("baldur", "mythological_figure", "Baldur", {"pantheon": "norse", "domain": "light"}, pmw=2.8, fam=0.46, mem=0.78),
        _my("bragi", "mythological_figure", "Bragi", {"pantheon": "norse", "domain": "poetry"}, pmw=0.9, fam=0.18, mem=0.91),
        _my("idunn", "mythological_figure", "Idunn", {"pantheon": "norse", "domain": "youth"}, pmw=0.8, fam=0.17, mem=0.92),
        _my("njord", "mythological_figure", "Njord", {"pantheon": "norse", "domain": "sea"}, pmw=1.1, fam=0.22, mem=0.89),
        _my("osiris", "mythological_figure", "Osiris", {"pantheon": "egyptian", "domain": "afterlife"}, pmw=8.9, fam=0.83, mem=0.41),
        _my("isis", "mythological_figure", "Isis", {"pantheon": "egyptian", "domain": "magic"}, pmw=16.0, fam=0.89, mem=0.31),
        _my("horus", "mythological_figure", "Horus", {"pantheon": "egyptian", "domain": "sky"}, pmw=6.4, fam=0.72, mem=0.56),
        _my("bastet", "mythological_figure", "Bastet", {"pantheon": "egyptian", "domain": "cats"}, pmw=2.6, fam=0.45, mem=0.81),
        _my("sobek", "mythological_figure", "Sobek", {"pantheon": "egyptian", "domain": "crocodiles"}, pmw=1.8, fam=0.34, mem=0.86),
        _my("khepri", "mythological_figure", "Khepri", {"pantheon": "egyptian", "domain": "dawn"}, pmw=0.7, fam=0.15, mem=0.93),
        _my("morrigan", "mythological_figure", "The Morrigan", {"pantheon": "celtic", "domain": "fate"}, pmw=1.9, fam=0.36, mem=0.84),
        _my("cernunnos", "mythological_figure", "Cernunnos", {"pantheon": "celtic", "domain": "forest"}, pmw=0.9, fam=0.19, mem=0.91),
        _my("dagda", "mythological_figure", "The Dagda", {"pantheon": "celtic", "domain": "earth"}, pmw=0.8, fam=0.17, mem=0.90),
        _my("inari", "mythological_figure", "Inari Okami", {"pantheon": "japanese", "domain": "rice"}, pmw=1.5, fam=0.30, mem=0.86),
        _my("tsukuyomi", "mythological_figure", "Tsukuyomi", {"pantheon": "japanese", "domain": "moon"}, pmw=1.4, fam=0.28, mem=0.87),
        _my("ganesha", "mythological_figure", "Ganesha", {"pantheon": "hindu", "domain": "wisdom"}, pmw=7.1, fam=0.78, mem=0.48),
        _my("indra", "mythological_figure", "Indra", {"pantheon": "hindu", "domain": "storms"}, pmw=4.2, fam=0.58, mem=0.70),
        _my("varuna", "mythological_figure", "Varuna", {"pantheon": "hindu", "domain": "oceans"}, pmw=1.3, fam=0.26, mem=0.88),
        _my("perun", "mythological_figure", "Perun", {"pantheon": "slavic", "domain": "thunder"}, pmw=0.9, fam=0.19, mem=0.91),
        _my("veles", "mythological_figure", "Veles", {"pantheon": "slavic", "domain": "underworld"}, pmw=0.7, fam=0.15, mem=0.92),
    ]
