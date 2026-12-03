"""Tests for Critic-Guided Refinement Harness and 3-way benchmark."""

from pathlib import Path

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.harness.pdf_export import export_lesson_plan_pdf
from edu_harness.harness.types import LessonRequest
from edu_harness.runtime import build_edu_runtime

CORPUS_PATH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"


def test_harness_generates_passing_lesson_plan_pdf_and_3d_slides(tmp_path: Path) -> None:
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
    assert result.lesson_plan.audit_rules().total_teacher_prompts == 17
    assert len(result.trace) >= 2
    assert len(result.retrieved_chunks) >= 4
    assert len(result.slide_deck.slides) == 7
    assert any(s.p5_widget and s.p5_widget.widget_type == "clock3d" for s in result.slide_deck.slides)
    assert "p5.min.js" in result.slides_html
    assert "배움 확인 계획" in result.lesson_plan_markdown
    assert "cover-page" in result.lesson_plan_html

    pdf_file = export_lesson_plan_pdf(result.lesson_plan, tmp_path / "lesson.pdf")
    assert pdf_file.exists()
    assert pdf_file.read_bytes()[:4] == b"%PDF"


def test_three_way_benchmark_shows_harness_outperforms_baselines() -> None:
    report = run_three_way_benchmark(CORPUS_PATH)
    assert report.harness.avg_overall_score > report.zero_shot.avg_overall_score
    assert report.harness.avg_overall_score >= report.base_rag.avg_overall_score
    assert report.harness.hwp_pass_rate >= report.zero_shot.hwp_pass_rate
    assert "Zero-shot" in report.to_markdown()
    assert "FT-RAG + FT-Critic Harness" in report.to_markdown()
