"""Autocomplete always honors a requested result limit."""
import unittest

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.retrieval.trie_autocomplete import PrefixTrieIndex


class TrieLimitsTest(unittest.TestCase):
    def test_nonpositive_limit_returns_nothing_in_both_modes(self):
        entities = [
            CanonicalEntity(
                canonical_id=cid, display_name=word, normalized_name=word,
                entity_type="example", categories=(),
                aliases=(AliasRecord(word, word),), attributes={},
                corpus_frequency_pmw=1, contextual_familiarity=0.5,
                editorial_memorability=0.5, type_rarity=0.5,
                source_ref="test", source_license="test", revision_id="test",
            )
            for cid, word in (("a", "cat"), ("b", "car"), ("c", "cap"))
        ]
        index = PrefixTrieIndex(entities)
        for limit in (-2, -1, 0):
            with self.subTest(limit=limit):
                self.assertEqual(index.prefix_search("ca", limit=limit), [])
                self.assertEqual(index.fuzzy_search("cat", limit=limit), [])
        self.assertEqual(len(index.prefix_search("ca", limit=1)), 1)
        self.assertEqual(index.fuzzy_search("cat", limit=1), [("a", "cat", 0)])


    def test_long_alias_fuzzy_search_uses_no_python_recursion(self):
        word = "x" * 1200
        entity = CanonicalEntity(
            canonical_id="long", display_name=word, normalized_name=word,
            entity_type="example", categories=(),
            aliases=(AliasRecord(word, word),), attributes={},
            corpus_frequency_pmw=1, contextual_familiarity=0.5,
            editorial_memorability=0.5, type_rarity=0.5,
            source_ref="test", source_license="test", revision_id="test",
        )
        index = PrefixTrieIndex([entity])
        self.assertEqual(index.fuzzy_search(word[:-1], max_edits=1),
                         [("long", word, 1)])
