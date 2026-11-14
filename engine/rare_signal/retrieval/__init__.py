"""Multi-stage retrieval, SVD semantic projection, time-budget scheduler, and bounded cache."""

from rare_signal.retrieval.alias_graph import AliasEdge, AliasResolutionGraph, DisambiguationReport
from rare_signal.retrieval.anytime_cache import AnytimeCache, CacheStats
from rare_signal.retrieval.bm25 import BM25Index
from rare_signal.retrieval.bounded_join import BoundedJoinRetriever
from rare_signal.retrieval.fusion import RetrievedCandidate, fuse_retrieval_stages
from rare_signal.retrieval.inverted_attr_index import IndexIntersectionTrace, InvertedAttributeIndex
from rare_signal.retrieval.minhash_lsh import (
    LSHDuplicateIndex,
    NearDuplicatePair,
    compute_minhash_signature,
    jaccard_minhash_estimate,
)
from rare_signal.retrieval.phonetic_fuzzy_rerank import (
    FuzzyRecoveryHit,
    damerau_levenshtein,
    recover_fuzzy_candidates,
)
from rare_signal.retrieval.ngram_index import CharNgramIndex
from rare_signal.retrieval.scheduler import RetrievalResult, RetrievalScheduler
from rare_signal.retrieval.semantic_reranker import (
    RerankedEntityResult,
    SemanticDiversityReranker,
    jaccard_trigram_similarity,
)
from rare_signal.retrieval.svd_semantic import SVDSemanticIndex

__all__ = [
    "AliasEdge",
    "AliasResolutionGraph",
    "AnytimeCache",
    "BM25Index",
    "BoundedJoinRetriever",
    "CacheStats",
    "CharNgramIndex",
    "DisambiguationReport",
    "FuzzyRecoveryHit",
    "IndexIntersectionTrace",
    "InvertedAttributeIndex",
    "LSHDuplicateIndex",
    "NearDuplicatePair",
    "RerankedEntityResult",
    "RetrievalResult",
    "RetrievalScheduler",
    "RetrievedCandidate",
    "SVDSemanticIndex",
    "SemanticDiversityReranker",
    "compute_minhash_signature",
    "damerau_levenshtein",
    "fuse_retrieval_stages",
    "jaccard_minhash_estimate",
    "jaccard_trigram_similarity",
    "recover_fuzzy_candidates",
]
