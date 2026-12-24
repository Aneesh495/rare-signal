from collections import OrderedDict
import random
import unittest
from rare_signal.eval.cache_locality import probe, compare_orders

def reference(keys,capacity):
    cache=OrderedDict()
    misses=0
    for key in keys:
        if key in cache:
            cache.move_to_end(key)
        else:
            misses+=1;cache[key]=None
            if len(cache)>capacity:
                cache.popitem(last=False)
    return misses

class CacheLocalityExperimentTests(unittest.TestCase):
    def test_actual_cache_popularity_preserving_order(self):
        trace=[str(k) for k in range(8)]*20
        result=compare_orders(trace,[4],seed=1035)
        self.assertEqual(result["orders"]["input"]["4"]["misses"],160)
        self.assertEqual(result["orders"]["grouped"]["4"]["misses"],8)
        self.assertEqual(result["requests"],160)
        self.assertEqual(result["distinct_keys"],8)

    def test_actual_cache_matches_independent_capacity_oracle(self):
        rng=random.Random(1435)
        for _ in range(22):
            trace=[str(rng.randrange(10)) for _ in range(50)]
            for capacity in [1,3,8]:
                result=probe(trace,capacity)
                self.assertEqual(result["misses"],reference(trace,capacity))
                self.assertEqual(result["hits"]+result["misses"],len(trace))
                self.assertEqual(result["expirations"],0)
