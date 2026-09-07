"""Unit tests for Unicode normalization, scripts, obsolete names, and alias collisions."""

from rare_signal.normalization import (
    AliasCollisionIndex,
    CanonicalNormalizer,
    ObsoleteNameResolver,
    ScriptInspector,
    fold_unicode,
)


def test_unicode_folding_diacritics_and_special_latin() -> None:
    assert fold_unicode("Côte d'Ivoire") == "cote divoire"
    assert fold_unicode("São Tomé and Príncipe") == "sao tome and principe"
    assert fold_unicode("Straße") == "strasse"
    assert fold_unicode("İstanbul", strip_leading_article=False) == "istanbul"
    assert fold_unicode("The Hague", strip_leading_article=True) == "hague"
    assert fold_unicode("Henry VIII") == "henry 8"


def test_script_transliteration_and_homoglyph_detection() -> None:
    inspector = ScriptInspector()
    greek = inspector.inspect("Αθήνα")
    assert greek.primary_script == "Greek"
    assert "athena" in greek.transliterated_latin

    # Mixed Latin + Cyrillic 'a' spoof
    spoof = inspector.inspect("M\u0430rs")
    assert spoof.has_mixed_scripts is True
    assert spoof.has_confusable_homoglyphs is True


def test_obsolete_name_timeframe_resolution() -> None:
    resolver = ObsoleteNameResolver()
    before_rename = resolver.resolve("ceylon", timeframe_start=1950, timeframe_end=1970)
    assert before_rename.matched is True
    assert before_rename.valid_for_timeframe is True
    assert before_rename.entry is not None
    assert before_rename.entry.modern_canonical_id == "country:sri_lanka"

    after_rename = resolver.resolve("ceylon", timeframe_start=1990, timeframe_end=2020)
    assert after_rename.matched is True
    assert after_rename.valid_for_timeframe is False


def test_alias_collision_and_canonical_dedup() -> None:
    idx = AliasCollisionIndex()
    idx.register("mercury", "element:mercury", "chemical_element")
    idx.register("mercury", "planet:mercury", "planet")
    idx.register("mercury", "deity:mercury", "mythological_figure")

    report = idx.inspect("mercury")
    assert report.is_collision is True
    assert len(report.candidate_ids) == 3

    only_elem = idx.resolve_for_types("mercury", ("chemical_element",))
    assert only_elem == ("element:mercury",)

    deduped = CanonicalNormalizer.deduplicate_by_canonical_id(
        [("country:sri_lanka", 0.72), ("country:sri_lanka", 0.91), ("country:bhutan", 0.85)]
    )
    assert deduped == [("country:sri_lanka", 0.91), ("country:bhutan", 0.85)]
