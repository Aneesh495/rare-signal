"""Multi-stage retrieval, SVD semantic projection, time-budget scheduler, and bounded cache."""

from rare_signal.retrieval.anytime_cache import AnytimeCache, CacheStats
from rare_signal.retrieval.bm25 import BM25Index
from rare_signal.retrieval.bounded_join import BoundedJoinRetriever
from rare_signal.retrieval.fusion import RetrievedCandidate, fuse_retrieval_stages
from rare_signal.retrieval.ngram_index import CharNgramIndex
from rare_signal.retrieval.scheduler import RetrievalResult, RetrievalScheduler
from rare_signal.retrieval.svd_semantic import SVDSemanticIndex

__all__ = [
    "AnytimeCache",
    "BM25Index",
    "BoundedJoinRetriever",
    "CacheStats",
    "CharNgramIndex",
    "RetrievalResult",
    "RetrievalScheduler",
    "RetrievedCandidate",
    "SVDSemanticIndex",
    "fuse_retrieval_stages",
]
