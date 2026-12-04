"""Pedagogy, 2022 curriculum, and AI-Hub 71855 RAG retriever with 3-stage provenance reranking."""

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
    """Single pedagogical/curriculum/AI-Hub knowledge chunk with provenance metadata."""

    id: str
    source: str
    category: str
    unit: str
    grade: str
    stage: str
    eis: str
    text: str
    subject: str = "수학"
    trust_tier: str = "T2_Teacher_Guide"
    trust_score: float = 0.9
    citation: str = ""

    def to_document_text(self) -> str:
        """Render chunk with structured pedagogical & provenance metadata for indexing."""
        return (
            f"[{self.subject} | {self.source} | {self.trust_tier} | "
            f"{self.unit} | {self.grade} | {self.stage} | {self.eis}] {self.text}"
        )


@dataclass(frozen=True)
class RetrievalResult:
    """Ranked retrieval hit with decomposed hybrid + provenance scoring."""

    chunk: CorpusChunk
    score: float
    dense_score: float = 0.0
    lexical_score: float = 0.0
    rationale: str = ""


@dataclass(frozen=True)
class RetrievalStrategySummary:
    """Transparent description of the 3-stage retrieval strategy for UI/reports."""

    stage_1_gate: str
    stage_2_hybrid: str
    stage_3_rerank: str
    corpus_breakdown: dict[str, int]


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
    trust_tier: str = "T2_Teacher_Guide",
    trust_score: float = 0.9,
    citation: str = "",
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
                trust_tier=trust_tier,
                trust_score=trust_score,
                citation=citation or source,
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


def load_combined_corpus(
    pedagogy_jsonl: str | Path,
    aihub_json: str | Path | None = None,
    extra_jsonl_paths: Sequence[str | Path] | None = None,
) -> list[CorpusChunk]:
    """Load pedagogy/curriculum JSONL merged with multi-subject 2022 curriculum & AI-Hub 71855."""
    chunks = load_corpus(pedagogy_jsonl)
    existing_ids = {c.id for c in chunks}

    for extra_path in extra_jsonl_paths or ():
        p = Path(extra_path)
        if p.exists():
            for ec in load_corpus(p):
                if ec.id not in existing_ids:
                    chunks.append(ec)
                    existing_ids.add(ec.id)

    if aihub_json is not None and Path(aihub_json).exists():
        from edu_harness.rag.aihub_71855 import load_aihub_71855_chunks

        for ac in load_aihub_71855_chunks(aihub_json):
            if ac.id not in existing_ids:
                chunks.append(ac)
                existing_ids.add(ac.id)
    return chunks


class EduRetriever:
    """3-stage pedagogy & curriculum retriever with provenance reranking.

    Stage 1: Metadata Gate (unit, category, developmental stage, Bruner EIS).
    Stage 2: Hybrid Semantic Scoring (Contrastive FT Dense + Korean char-ngram TF-IDF).
    Stage 3: Provenance & Category-Diversity Reranking (T1/T2 trust weighting + MMR diversity).
    """

    def __init__(
        self,
        chunks: Sequence[CorpusChunk],
        dense_embed_fn: EmbedFn | None = None,
        dense_weight: float = 0.70,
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
        aihub_json: str | Path | None = None,
        dense_embed_fn: EmbedFn | None = None,
        dense_weight: float = 0.70,
    ) -> "EduRetriever":
        return cls(
            load_combined_corpus(jsonl_path, aihub_json),
            dense_embed_fn=dense_embed_fn,
            dense_weight=dense_weight,
        )

    @staticmethod
    def _normalize_rows(mat: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        return mat / norms

    def strategy_summary(self) -> RetrievalStrategySummary:
        """Return explicit breakdown of corpus provenance and retrieval pipeline."""
        counts: dict[str, int] = {}
        for c in self.chunks:
            counts[c.category] = counts.get(c.category, 0) + 1
        dense_desc = (
            "Contrastive FT Dense Embedding (0.70) + 한국어 char-ngram Lexical TF-IDF (0.30)"
            if self.dense_embed_fn is not None
            else "한국어 char-ngram Lexical TF-IDF (Dense 어댑터 미장착 모드)"
        )
        return RetrievalStrategySummary(
            stage_1_gate="단원(unit)·발달단계(구체적 조작기)·브루너 표상(EIS)·카테고리 메타데이터 필터링",
            stage_2_hybrid=dense_desc,
            stage_3_rerank="출처 신뢰도 가중(T1 교육과정·원전 교육론 / T2 AI-Hub 71855·지도서) + 카테고리 다양성 리랭킹",
            corpus_breakdown=counts,
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        subject: str | None = None,
        unit: str | None = None,
        categories: Iterable[str] | None = None,
        stage: str | None = None,
        eis: str | None = None,
        include_common_unit: bool = False,
        diversify_categories: bool = False,
    ) -> list[RetrievalResult]:
        """Execute 3-stage metadata-gated, hybrid-scored, trust-reranked retrieval."""
        cat_set = set(categories) if categories is not None else None
        q_vec = self._vectorizer.transform([query])
        lex_scores = cosine_similarity(q_vec, self._tfidf_matrix)[0]

        if self.dense_embed_fn is not None and self._dense_matrix is not None:
            q_dense = self._normalize_rows(self.dense_embed_fn([query]))
            dense_scores = (q_dense @ self._dense_matrix.T)[0]
        else:
            dense_scores = None

        pool: list[RetrievalResult] = []
        for idx, chunk in enumerate(self.chunks):
            if cat_set is not None and chunk.category not in cat_set:
                continue
            if subject is not None and chunk.subject not in {subject, "공통"}:
                # Keep universal HWP lesson format & pedagogy chunks accessible across all subjects
                if chunk.category not in {"lesson_format", "pedagogy"} or chunk.unit != "공통":
                    continue
            if unit is not None:
                allowed = {unit} | ({"공통"} if include_common_unit else set())
                if chunk.unit not in allowed:
                    continue
            if stage is not None and chunk.stage != stage:
                continue
            if eis is not None and eis not in chunk.eis and chunk.eis != "공통":
                continue

            lex_s = float(lex_scores[idx])
            if dense_scores is not None:
                den_s = float(dense_scores[idx])
                base_s = self.dense_weight * den_s + (1.0 - self.dense_weight) * lex_s
            else:
                den_s = 0.0
                base_s = lex_s

            # Subject alignment bonus so subject-specific 2022 curriculum outranks unrelated subjects
            subj_boost = 1.18 if (subject is not None and chunk.subject == subject) else 1.0
            # Trust tier factor keeps relevance primary while favoring T1/T2 verified sources on close ties
            final_s = base_s * subj_boost * (0.9 + 0.1 * chunk.trust_score)
            rationale = f"{chunk.subject} · {chunk.trust_tier} (신뢰도 {chunk.trust_score:.2f}) · EIS:{chunk.eis}"
            pool.append(
                RetrievalResult(
                    chunk=chunk,
                    score=round(final_s, 4),
                    dense_score=round(den_s, 4),
                    lexical_score=round(lex_s, 4),
                    rationale=rationale,
                )
            )

        pool.sort(key=lambda r: r.score, reverse=True)
        if not diversify_categories or len(pool) <= top_k:
            return pool[:top_k]

        # Stage 3 Diversity Reranking: cover pedagogy, curriculum, aihub_71855, teacher_guide
        selected: list[RetrievalResult] = []
        seen_cats: set[str] = set()
        remaining = list(pool)
        while remaining and len(selected) < top_k:
            pick_idx = 0
            for i, cand in enumerate(remaining):
                if cand.chunk.category not in seen_cats:
                    pick_idx = i
                    break
            chosen = remaining.pop(pick_idx)
            seen_cats.add(chosen.chunk.category)
            selected.append(chosen)
        return selected
