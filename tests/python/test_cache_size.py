import unittest
from dataclasses import dataclass

from rare_signal.retrieval.anytime_cache import AnytimeCache


@dataclass
class Payload:
    items: list


class CacheSizeTests(unittest.TestCase):
    def test_large_values_after_first_fifty_items_cannot_evade_byte_budget(self):
        cache = AnytimeCache(max_bytes=4096)
        value = [0] * 50 + [b"x" * 6000]
        for key, item in (("list", value), ("nested", {"payload": value}),
                          ("record", Payload(value))):
            with self.subTest(key=key):
                cache.put(key, item, "rev")
                self.assertIsNone(cache.get(key, "rev"))
        self.assertEqual(cache.stats().entries, 0)

    def test_cycle_and_shared_references_do_not_recurse_or_double_count(self):
        cache = AnytimeCache(max_bytes=4096)
        shared = b"x" * 1000
        value = [shared, shared, shared]
        value.append(value)
        cache.put("cycle", value, "rev")
        self.assertIs(cache.get("cycle", "rev"), value)
        self.assertGreaterEqual(cache.stats().total_bytes, len(shared))
        self.assertLess(cache.stats().total_bytes, 2000)

    def test_nested_values_are_charged_and_evict_old_entries(self):
        cache = AnytimeCache(max_bytes=4096)
        first = {"value": b"a" * 1800}
        second = {"value": b"b" * 1800}
        cache.put("one", first, "rev")
        self.assertIs(cache.get("one", "rev"), first)
        cache.put("two", second, "rev")
        self.assertIsNone(cache.get("one", "rev"))
        self.assertIs(cache.get("two", "rev"), second)

    def test_oversized_replacement_does_not_leave_old_value_visible(self):
        cache = AnytimeCache(max_bytes=4096)
        cache.put("key", b"old", "rev")
        cache.put("other", b"unrelated", "rev")
        cache.put("key", b"x" * 6000, "rev")
        self.assertIsNone(cache.get("key", "rev"))
        self.assertEqual(cache.get("other", "rev"), b"unrelated")
        self.assertEqual(cache.stats().entries, 1)

    def test_oversized_key_is_not_admitted_or_allowed_to_evict(self):
        cache = AnytimeCache(max_bytes=4096)
        cache.put("small", b"keep", "rev")
        big_key = "x" * 8000
        cache.put(big_key, b"small", "rev")
        self.assertIsNone(cache.get(big_key, "rev"))
        self.assertEqual(cache.get("small", "rev"), b"keep")
        self.assertEqual(cache.stats().entries, 1)

    def test_revision_identifier_and_key_are_charged(self):
        cache = AnytimeCache(max_bytes=4096)
        cache.put("key", b"small", "r" * 8000)
        self.assertEqual(cache.stats().entries, 0)
        cache.put("k" * 1500, b"v", "r" * 1500)
        self.assertGreaterEqual(cache.stats().total_bytes, 3000)
