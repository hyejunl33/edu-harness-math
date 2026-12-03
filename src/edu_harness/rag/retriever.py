"""Pedagogy, curriculum, and teacher-guide RAG retriever with pluggable embedding backends."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class CorpusChunk:
    """Single pedagogical/curriculum/guide knowledge chunk with provenance."""

    id: str
    source: str
    category: str
    unit: str
    grade: str
    stage: str
    eis: str
    text: str

    def to_document_text(self) -> str:
        """Render chunk with structured pedagogical metadata for indexing."""
        return f"[{self.source} | {self.unit} | {self.stage} | {self.eis}] {self.text}"


@dataclass(frozen=True)
class RetrievalResult:
    """Ranked retrieval hit with similarity score."""

    chunk: CorpusChunk
    score: float


EmbedFn = Callable[[Sequence[str]], np.ndarray]


def chunk_document_text(
    text: str,
    *,
    doc_id_prefix: str,
    source: str,
    category: str,
    unit: str,
    grade: str = "1-2",
    stage: str = "구체적 조작기",
    eis: str = "공통",
    max_chars: int = 420,
    overlap: int = 60,
) -> list[CorpusChunk]:
    """Split a raw textbook/theory document into overlapping CorpusChunks."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    step = max(max_chars - overlap, 1)
    chunks: list[CorpusChunk] = []
    for idx, start in enumerate(range(0, len(cleaned), step)):
        segment = cleaned[start : start + max_chars].strip()
        if not segment:
            continue
        chunks.append(
            CorpusChunk(
                id=f"{doc_id_prefix}-{idx + 1:02d}",
                source=source,
                category=category,
                unit=unit,
                grade=grade,
                stage=stage,
                eis=eis,
                text=segment,
            )
        )
        if start + max_chars >= len(cleaned):
            break
    return chunks


def load_corpus(jsonl_path: str | Path) -> list[CorpusChunk]:
    """Load structured JSONL knowledge chunks."""
    path = Path(jsonl_path)
    chunks: list[CorpusChunk] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if not stripped:
                continue
            raw = json.loads(stripped)
            chunks.append(CorpusChunk(**raw))
    return chunks


class EduRetriever:
    """Hybrid retriever over education theory, 2022 curriculum, and teacher guides.

    Uses character+word n-gram TF-IDF by default for zero-latency CPU inference,
    and accepts any dense embedding callable (e.g., LoRA fine-tuned
    ``google/embeddinggemma-2`` or ``BAAI/bge-m3``) for semantic dense + lexical scoring.
    """

    def __init__(
        self,
        chunks: Sequence[CorpusChunk],
        dense_embed_fn: EmbedFn | None = None,
        dense_weight: float = 0.75,
    ) -> None:
        if not chunks:
            raise ValueError("Corpus chunks must not be empty.")
        self.chunks: list[CorpusChunk] = list(chunks)
        self.dense_embed_fn = dense_embed_fn
        self.dense_weight = dense_weight

        docs = [c.to_document_text() for c in self.chunks]
        self._vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
        self._tfidf_matrix = self._vectorizer.fit_transform(docs)
        self._dense_matrix: np.ndarray | None = (
            self._normalize_rows(dense_embed_fn(docs))
            if dense_embed_fn is not None
            else None
        )

    @classmethod
    def from_jsonl(
        cls,
        jsonl_path: str | Path,
        dense_embed_fn: EmbedFn | None = None,
        dense_weight: float = 0.75,
    ) -> "EduRetriever":
        return cls(
            load_corpus(jsonl_path),
            dense_embed_fn=dense_embed_fn,
            dense_weight=dense_weight,
        )

    @staticmethod
    def _normalize_rows(mat: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        return mat / norms

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        unit: str | None = None,
        categories: Iterable[str] | None = None,
        stage: str | None = None,
        eis: str | None = None,
        include_common_unit: bool = False,
    ) -> list[RetrievalResult]:
        """Return top-k relevant chunks filtered by unit, category, stage, and EIS."""
        cat_set = set(categories) if categories is not None else None
        q_vec = self._vectorizer.transform([query])
        lex_scores = cosine_similarity(q_vec, self._tfidf_matrix)[0]

        if self.dense_embed_fn is not None and self._dense_matrix is not None:
            q_dense = self._normalize_rows(self.dense_embed_fn([query]))
            dense_scores = (q_dense @ self._dense_matrix.T)[0]
            scores = self.dense_weight * dense_scores + (1.0 - self.dense_weight) * lex_scores
        else:
            scores = lex_scores

        candidates: list[RetrievalResult] = []
        for idx, chunk in enumerate(self.chunks):
            if cat_set is not None and chunk.category not in cat_set:
                continue
            if unit is not None:
                allowed = {unit} | ({"공통"} if include_common_unit else set())
                if chunk.unit not in allowed:
                    continue
            if stage is not None and chunk.stage != stage:
                continue
            if eis is not None and eis not in chunk.eis and chunk.eis != "공통":
                continue
            candidates.append(RetrievalResult(chunk=chunk, score=float(scores[idx])))

        candidates.sort(key=lambda r: r.score, reverse=True)
        return candidates[:top_k]
