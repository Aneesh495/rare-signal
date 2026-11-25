"""Multi-stage retrieval, SVD semantic projection, time-budget scheduler, and bounded cache."""

from rare_signal.retrieval.alias_graph import AliasEdge, AliasResolutionGraph, DisambiguationReport
from rare_signal.retrieval.anytime_cache import AnytimeCache, CacheStats
from rare_signal.retrieval.bm25 import BM25Index
from rare_signal.retrieval.bm25_bm25f_tuning import FieldedBM25TuningTrial, tune_fielded_bm25_weights
from rare_signal.retrieval.bm25_phrase_index import PhraseMatchHit, PhraseProximityIndex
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
from rare_signal.retrieval.query_intent_classifier import QueryIntentProfile, classify_query_intent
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
    "FieldedBM25TuningTrial",
    "FuzzyRecoveryHit",
    "IndexIntersectionTrace",
    "InvertedAttributeIndex",
    "LSHDuplicateIndex",
    "NearDuplicatePair",
    "PhraseMatchHit",
    "PhraseProximityIndex",
    "QueryIntentProfile",
    "RerankedEntityResult",
    "RetrievalResult",
    "RetrievalScheduler",
    "RetrievedCandidate",
    "SVDSemanticIndex",
    "SemanticDiversityReranker",
    "classify_query_intent",
    "compute_minhash_signature",
    "damerau_levenshtein",
    "fuse_retrieval_stages",
    "jaccard_minhash_estimate",
    "jaccard_trigram_similarity",
    "recover_fuzzy_candidates",
    "tune_fielded_bm25_weights",
]
