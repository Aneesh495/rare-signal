"""Frequency-preserving order controls against the actual retrieval LRU cache.

Constant-size values, one revision, long TTL, and an oversized byte budget
isolate entry-count locality. No model requests or latency estimates are made.
"""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import argparse
import json
import os
import random
import stat

from rare_signal.retrieval.anytime_cache import AnytimeCache

MAX_KEYS = 100_000


def _validate(keys, capacities):
    if not isinstance(keys, list) or len(keys)>MAX_KEYS:
        raise ValueError("trace must be a bounded list")
    if any(not isinstance(key,str) or not key or len(key.encode("utf-8"))>128 for key in keys):
        raise ValueError("trace keys must be nonempty bounded strings")
    if not capacities or any(type(c) is not int or not 1<=c<=4096 for c in capacities):
        raise ValueError("entry capacities must be 1..4096")


def probe(keys, capacity):
    _validate(keys,[capacity])
    cache=AnytimeCache(max_entries=capacity,max_bytes=128*1024*1024,ttl_seconds=86400)
    for key in keys:
        if cache.get(key,"locality-fixed-revision") is None:
            cache.put(key,b"constant-payload","locality-fixed-revision")
    result=asdict(cache.stats())
    if result["expirations"] or result["hits"]+result["misses"]!=len(keys):
        raise ValueError("experimental isolation was violated")
    return result


def compare_orders(keys,capacities,*,seed=1035):
    _validate(keys,capacities)
    shuffled=list(keys)
    random.Random(seed).shuffle(shuffled)
    grouped=sorted(keys)
    frequency=Counter(keys)
    recipes={"input":keys,"grouped":grouped,"shuffled":shuffled}
    if any(Counter(trace)!=frequency for trace in recipes.values()):
        raise ValueError("order control changed key frequencies")
    return {"experiment":"actual-entry-bounded-cache-fixed-revision","seed":seed,
            "requests":len(keys),"distinct_keys":len(frequency),
            "orders":{name:{str(c):probe(trace,c) for c in sorted(set(capacities))}
                      for name,trace in recipes.items()}}


def read_trace(path):
    fd=os.open(path,os.O_RDONLY|getattr(os,"O_NONBLOCK",0))
    try:
        info=os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size>16*1024*1024:
            raise ValueError("trace must be a bounded regular file")
        with os.fdopen(fd,"rb",closefd=False) as stream:
            raw=stream.read(16*1024*1024+1)
    finally:
        os.close(fd)
    if len(raw)>16*1024*1024:
        raise ValueError("trace exceeds byte budget")
    return json.loads(raw.decode("utf-8"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace",type=Path,help="JSON array of synthetic or local prompt keys")
    parser.add_argument("--capacities",nargs="+",type=int,default=[1,4,16,64])
    parser.add_argument("--seed",type=int,default=1035)
    args=parser.parse_args()
    print(json.dumps(compare_orders(read_trace(args.trace),args.capacities,seed=args.seed),sort_keys=True))
