"""Tests for the education-theory & curriculum RAG corpus and retriever."""

from pathlib import Path

from edu_harness.rag.retriever import EduRetriever, load_corpus

CORPUS_PATH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"


def test_load_corpus_has_pedagogy_curriculum_and_guide_entries() -> None:
    chunks = load_corpus(CORPUS_PATH)
    categories = {c.category for c in chunks}
    assert len(chunks) >= 12
    assert {"pedagogy", "curriculum", "teacher_guide", "lesson_format"}.issubset(categories)


def test_retriever_finds_clock_misconception_and_bruner_eis() -> None:
    retriever = EduRetriever.from_jsonl(CORPUS_PATH)
    results = retriever.retrieve(
        "2시 55분을 3시 55분으로 잘못 읽는 학생 오개념과 브루너 EIS 지도 방법",
        top_k=4,
    )
    assert len(results) == 4
    returned_ids = {r.chunk.id for r in results}
    assert "guide-clock-misconception-01" in returned_ids
    assert any(r.score > 0.0 for r in results)


def test_retriever_supports_category_and_unit_filters() -> None:
    retriever = EduRetriever.from_jsonl(CORPUS_PATH)
    results = retriever.retrieve(
        "규칙을 찾아 여러 가지 방법으로 표현하기",
        top_k=3,
        unit="시계 보기와 규칙 찾기",
        categories=["curriculum", "teacher_guide"],
    )
    assert len(results) >= 1
    assert all(r.chunk.unit == "시계 보기와 규칙 찾기" for r in results)
    assert all(r.chunk.category in {"curriculum", "teacher_guide"} for r in results)
