"""Bounded and deterministic character n-gram ranking on synthetic aliases."""
import unittest

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.retrieval.ngram_index import CharNgramIndex


def entity(cid, *words):
    return CanonicalEntity(
        canonical_id=cid, display_name=words[0], normalized_name=words[0],
        entity_type="example", categories=(),
        aliases=tuple(AliasRecord(word, word) for word in words), attributes={},
        corpus_frequency_pmw=1, contextual_familiarity=0.5,
        editorial_memorability=0.5, type_rarity=0.5,
        source_ref="test", source_license="test", revision_id="test",
    )


class NgramLimitsAndTiesTest(unittest.TestCase):
    def test_nonpositive_result_limit_returns_empty(self):
        index = CharNgramIndex([entity("a", "abx"), entity("b", "aby")])
        for limit in (-1, -2, 0):
            with self.subTest(limit=limit):
                self.assertEqual(index.query("ab", top_k=limit), [])
        self.assertEqual(len(index.query("ab", top_k=1)), 1)

    def test_equal_alias_scores_choose_same_lexical_surface(self):
        for aliases in [("abx", "aby"), ("aby", "abx")]:
            with self.subTest(aliases=aliases):
                index = CharNgramIndex([entity("a", *aliases)])
                self.assertEqual(index.query("ab"), [("a", "abx", 0.658248)])

    def test_nonpositive_ngram_width_is_invalid(self):
        for n in (0, -1):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    CharNgramIndex([entity("a", "abx")], n=n)
