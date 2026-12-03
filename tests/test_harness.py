"""Tests for Critic-Guided Refinement Harness and 3-way benchmark."""

from pathlib import Path

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.harness.types import LessonRequest
from edu_harness.runtime import build_edu_runtime

CORPUS_PATH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"


def test_harness_generates_passing_lesson_plan_and_p5_slides() -> None:
    runtime = build_edu_runtime(CORPUS_PATH)
    result = runtime.harness.run(
        LessonRequest(
            grade=2,
            unit="시계 보기와 규칙 찾기",
            topic="몇 시 몇 분을 알고 시계로 나타내기 (시침 경계 집중)",
            lesson_number="3/6",
            textbook_pages="96~99쪽",
            focus_misconception="2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류",
        )
    )

    assert result.outline.is_pattern_focus is False
    assert result.critic_evaluation.passed is True
    assert result.lesson_plan.audit_rules().passed is True
    assert len(result.trace) >= 2  # draft_generate -> critic_refine
    assert len(result.retrieved_chunks) >= 3
    assert len(result.slide_deck.slides) >= 4
    assert any(s.p5_widget is not None for s in result.slide_deck.slides)
    assert "p5.min.js" in result.slides_html
    assert "배움 확인 계획" in result.lesson_plan_markdown
    assert "<table" in result.lesson_plan_html


def test_three_way_benchmark_shows_harness_outperforms_baselines() -> None:
    report = run_three_way_benchmark(CORPUS_PATH)
    assert report.harness.avg_overall_score > report.zero_shot.avg_overall_score
    assert report.harness.avg_overall_score >= report.base_rag.avg_overall_score
    assert report.harness.hwp_pass_rate >= report.zero_shot.hwp_pass_rate
    assert "Zero-shot" in report.to_markdown()
    assert "FT-RAG + FT-Critic Harness" in report.to_markdown()
