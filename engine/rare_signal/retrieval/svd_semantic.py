"""Truncated SVD semantic embedding retriever implemented using NumPy."""

from __future__ import annotations

import re

import numpy as np

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

_TOK_RE = re.compile(r"[a-z0-9]+")


def _entity_semantic_text(ent: CanonicalEntity) -> list[str]:
    parts = [
        ent.display_name,
        ent.entity_type.replace("_", " "),
        " ".join(ent.categories),
    ]
    for k, v in ent.attributes.items():
        parts.append(f"{k.replace('_', ' ')} {v}")
    for al in ent.aliases:
        parts.append(al.surface)
    return _TOK_RE.findall(fold_unicode(" ".join(parts), fold_roman=False))


class SVDSemanticIndex:
    """Low-rank TF-IDF + SVD dense projection for semantic prompt-entity retrieval."""

    def __init__(self, entities: list[CanonicalEntity], *, dims: int = 48) -> None:
        self._entity_ids = [e.canonical_id for e in entities]
        docs = [_entity_semantic_text(e) for e in entities]
        vocab: dict[str, int] = {}
        df: dict[str, int] = {}

        for toks in docs:
            for t in set(toks):
                df[t] = df.get(t, 0) + 1
                if t not in vocab:
                    vocab[t] = len(vocab)

        self._vocab = vocab
        n_docs = len(docs)
        n_terms = max(1, len(vocab))
        self._idf = np.zeros(n_terms, dtype=np.float64)
        for term, tidx in vocab.items():
            self._idf[tidx] = np.log((n_docs + 1.0) / (df[term] + 1.0)) + 1.0

        mat = np.zeros((max(1, n_docs), n_terms), dtype=np.float64)
        for d_idx, toks in enumerate(docs):
            for t in toks:
                mat[d_idx, vocab[t]] += 1.0
            row_sum = float(np.sum(mat[d_idx]))
            if row_sum > 0.0:
                mat[d_idx] /= row_sum
            mat[d_idx] *= self._idf

        k = min(dims, mat.shape[0], mat.shape[1])
        if k >= 1 and n_docs > 0 and len(vocab) > 0:
            u, s, vt = np.linalg.svd(mat, full_matrices=False)
            self._vt_k = vt[:k, :]  # (k, n_terms)
            doc_emb = u[:, :k] * s[:k]  # (n_docs, k)
            norms = np.linalg.norm(doc_emb, axis=1, keepdims=True)
            norms[norms == 0.0] = 1.0
            self._doc_emb = doc_emb / norms
        else:
            self._vt_k = np.zeros((1, n_terms), dtype=np.float64)
            self._doc_emb = np.zeros((max(1, n_docs), 1), dtype=np.float64)

    def query(self, query_text: str, *, top_k: int = 80) -> list[tuple[str, float]]:
        """Project query_text into SVD space and return top cosine similarities."""
        toks = _TOK_RE.findall(fold_unicode(query_text, fold_roman=False))
        if not toks or not self._vocab or not self._entity_ids:
            return []

        q_vec = np.zeros(len(self._vocab), dtype=np.float64)
        for t in toks:
            idx = self._vocab.get(t)
            if idx is not None:
                q_vec[idx] += 1.0
        q_sum = float(np.sum(q_vec))
        if q_sum == 0.0:
            return []
        q_vec = (q_vec / q_sum) * self._idf
        q_proj = self._vt_k @ q_vec
        q_norm = float(np.linalg.norm(q_proj))
        if q_norm == 0.0:
            return []
        q_proj /= q_norm

        sims = self._doc_emb @ q_proj
        top_idx = np.argsort(-sims)[:top_k]
        out: list[tuple[str, float]] = []
        for idx in top_idx:
            val = float(sims[idx])
            if val > 0.01:
                out.append((self._entity_ids[int(idx)], round(val, 6)))
        return out
