"""Unit tests for typed Query DSL lexer, weighted multilingual parser, and compiler."""

from rare_signal.dsl import DSLCompiler
from rare_signal.dsl.ambiguity import assess_prompt_ambiguity
from rare_signal.dsl.serializer import serialize_dsl_spec, verify_dsl_roundtrip
from rare_signal.normalization.phonetic import phonetic_key, soundex_word


def test_compile_natural_english_prompt() -> None:
    compiler = DSLCompiler()
    res = compiler.compile("Name a landlocked country in Africa ending in ia")
    assert res.is_valid is True
    assert "country" in res.spec.type_constraints
    ops = {(q.field, q.operator, q.value) for q in res.spec.qualifiers}
    assert ("surface", "ends_with", "ia") in ops
    assert ("continent", "eq", "africa") in ops
    assert ("landlocked", "eq", True) in ops


def test_compile_multilingual_prompts() -> None:
    compiler = DSLCompiler()
    fr = compiler.compile("Nommer un pays qui se termine par ia")
    assert fr.spec.language == "fr"
    assert "country" in fr.spec.type_constraints
    assert any(q.operator == "ends_with" and q.value == "ia" for q in fr.spec.qualifiers)

    es = compiler.compile("Nombra un pais que termina en ia")
    assert es.spec.language == "es"
    assert "country" in es.spec.type_constraints


def test_compile_structured_dsl_and_contradiction_detection() -> None:
    compiler = DSLCompiler()
    ok = compiler.compile("type:chemical_element chemical_series=noble_gas length_exact=5")
    assert ok.is_valid is True
    assert ok.spec.type_constraints == ("chemical_element",)

    bad = compiler.compile("Name a country starting with A and starting with B")
    assert bad.is_valid is False
    assert len(bad.program.contradictions) >= 1


def test_compile_timeframe_and_ambiguity_notes() -> None:
    compiler = DSLCompiler()
    amb = compiler.compile("Name a river or mountain in Europe before 1900")
    assert amb.is_valid is True
    assert amb.spec.timeframe_end == 1900
    assert len(amb.program.alternatives) >= 1
    assert any("Multiple candidate entity types" in n for n in amb.spec.ambiguity_notes)
    amb_report = assess_prompt_ambiguity(amb.program)
    assert amb_report.is_ambiguous is True
    assert amb_report.entropy_bits > 0.0

    rt_ok = compiler.compile("Name a landlocked country in Africa ending in ia")
    assert serialize_dsl_spec(rt_ok.spec).startswith("type:country")
    assert verify_dsl_roundtrip(rt_ok.spec, compiler) is True

    assert soundex_word("Reykjavik") == soundex_word("Reykyavik")
    assert phonetic_key("Phoenix") == phonetic_key("Fenix")


def test_structured_time_bounds_intersect_independently_of_order() -> None:
    compiler = DSLCompiler()
    constraints = (
        "year_before=1900 year_before=2000 year_after=1850 year_after=1800",
        "year_after=1800 year_after=1850 year_before=2000 year_before=1900",
    )
    for prompt in constraints:
        result = compiler.compile(f"type:river {prompt}")
        assert result.is_valid
        assert (result.spec.timeframe_start, result.spec.timeframe_end) == (1850, 1900)

    impossible = compiler.compile(
        "type:river year_before=1800 year_before=2000 year_after=1850"
    )
    assert not impossible.is_valid
