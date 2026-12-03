"""IR benchmark metrics (Recall@K, MRR, nDCG) and lightweight contrastive metric adapter."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from edu_harness.ml.retriever_dataset import ContrastiveExample
from edu_harness.rag.retriever import CorpusChunk, EduRetriever


@dataclass(frozen=True)
class RetrievalMetrics:
    """Information retrieval evaluation metrics."""

    k: int
    recall_at_k: float
    mrr: float
    ndcg_at_k: float
    num_queries: int


@dataclass(frozen=True)
class RetrieverComparison:
    """Side-by-side comparison between base and fine-tuned retrievers."""

    base: RetrievalMetrics
    ft: RetrievalMetrics


def evaluate_retriever(
    retriever: EduRetriever,
    eval_examples: Sequence[ContrastiveExample],
    k: int = 5,
) -> RetrievalMetrics:
    """Compute Recall@K, MRR, and nDCG@K on held-out queries."""
    if not eval_examples:
        raise ValueError("eval_examples must not be empty.")
    hits = 0
    rr_sum = 0.0
    ndcg_sum = 0.0

    for ex in eval_examples:
        results = retriever.retrieve(ex.query, top_k=k)
        ranked_ids = [r.chunk.id for r in results]
        if ex.positive_id in ranked_ids:
            rank = ranked_ids.index(ex.positive_id) + 1
            hits += 1
            rr_sum += 1.0 / rank
            ndcg_sum += 1.0 / math.log2(rank + 1)

    n = len(eval_examples)
    return RetrievalMetrics(
        k=k,
        recall_at_k=round(hits / n, 4),
        mrr=round(rr_sum / n, 4),
        ndcg_at_k=round(ndcg_sum / n, 4),
        num_queries=n,
    )


def _cosine_normalize_jacobian(raw: np.ndarray, grad_normed: np.ndarray) -> np.ndarray:
    """Exact Jacobian projection through row-wise L2 normalization: dL/dz."""
    norms = np.linalg.norm(raw, axis=1, keepdims=True) + 1e-8
    normed = raw / norms
    proj = np.sum(grad_normed * normed, axis=1, keepdims=True)
    return (grad_normed - normed * proj) / norms


class MetricContrastiveAdapter:
    """CPU-trainable low-rank contrastive adapter over char+word n-gram features.

    Optimizes InfoNCE cross-entropy over all corpus documents plus extra hard-negative
    weight, serving as a fast local adapter alongside the PyTorch/LoRA pipeline for
    ``google/embeddinggemma-2`` or ``BAAI/bge-m3``.
    """

    def __init__(
        self,
        vectorizer: TfidfVectorizer,
        proj_matrix: np.ndarray,
    ) -> None:
        self.vectorizer = vectorizer
        self.proj_matrix = proj_matrix

    @classmethod
    def fit(
        cls,
        train_examples: Sequence[ContrastiveExample],
        chunks: Sequence[CorpusChunk],
        proj_dim: int = 96,
        epochs: int = 80,
        lr: float = 0.25,
        seed: int = 42,
    ) -> "MetricContrastiveAdapter":
        """Train a low-rank projection matrix W via InfoNCE + hard-negative margin loss."""
        chunk_idx = {c.id: idx for idx, c in enumerate(chunks)}
        corpus_texts = [c.to_document_text() for c in chunks]
        query_texts = [ex.query for ex in train_examples]

        vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=2048)
        vectorizer.fit(corpus_texts + query_texts)

        doc_vecs = vectorizer.transform(corpus_texts).toarray().astype(np.float32)
        q_vecs = vectorizer.transform(query_texts).toarray().astype(np.float32)

        _, _, vt = np.linalg.svd(doc_vecs, full_matrices=False)
        k_dim = min(proj_dim, vt.shape[0])
        w = vt[:k_dim].T.copy().astype(np.float32)
        if k_dim < proj_dim:
            rng = np.random.default_rng(seed)
            pad = rng.normal(0.0, 0.01, size=(doc_vecs.shape[1], proj_dim - k_dim)).astype(np.float32)
            w = np.hstack([w, pad])

        temp = 0.12
        pos_indices = np.array([chunk_idx[ex.positive_id] for ex in train_examples], dtype=np.int64)
        hard_neg_mask = np.zeros((len(train_examples), len(chunks)), dtype=np.float32)
        for qi, ex in enumerate(train_examples):
            for nid in ex.hard_negative_ids:
                hard_neg_mask[qi, chunk_idx[nid]] = 0.5

        for _ in range(epochs):
            zq = q_vecs @ w
            zd = doc_vecs @ w
            zq_norm = zq / (np.linalg.norm(zq, axis=1, keepdims=True) + 1e-8)
            zd_norm = zd / (np.linalg.norm(zd, axis=1, keepdims=True) + 1e-8)

            logits = (zq_norm @ zd_norm.T) / temp + hard_neg_mask
            logits -= np.max(logits, axis=1, keepdims=True)
            exp_logits = np.exp(logits)
            probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)

            d_logits = probs
            d_logits[np.arange(len(train_examples)), pos_indices] -= 1.0
            d_logits /= max(len(train_examples), 1)

            d_zq = _cosine_normalize_jacobian(zq, (d_logits @ zd_norm) / temp)
            d_zd = _cosine_normalize_jacobian(zd, (d_logits.T @ zq_norm) / temp)
            grad = q_vecs.T @ d_zq + doc_vecs.T @ d_zd

            grad_norm = float(np.linalg.norm(grad))
            if grad_norm > 5.0:
                grad = grad * (5.0 / grad_norm)
            w = w - lr * grad - 5e-4 * w

        return cls(vectorizer=vectorizer, proj_matrix=w)

    def embed_texts(self, texts: Sequence[str]) -> np.ndarray:
        """Project input texts into the fine-tuned contrastive space."""
        raw = self.vectorizer.transform(list(texts)).toarray().astype(np.float32)
        return raw @ self.proj_matrix


def compare_retrievers(
    base_retriever: EduRetriever,
    ft_retriever: EduRetriever,
    eval_examples: Sequence[ContrastiveExample],
    k: int = 5,
) -> RetrieverComparison:
    """Evaluate and compare base vs fine-tuned retrievers on the same eval set."""
    return RetrieverComparison(
        base=evaluate_retriever(base_retriever, eval_examples, k=k),
        ft=evaluate_retriever(ft_retriever, eval_examples, k=k),
    )
