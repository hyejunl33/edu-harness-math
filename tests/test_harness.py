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
    for forbidden_slide_txt in ("예상 학생 반응", "교사 핵심 발문", "지도 유의점", "교육과정 성취기준", "RAG 근거"):
        assert forbidden_slide_txt not in result.slides_html
    for expected_slide_txt in ("&lt;배움주제&gt;", "배움순서", "활동 방법 1", "자기점검", "생각 나누기", "다음 차시 예고"):
        assert expected_slide_txt in result.slides_html
    assert "배움 확인 계획" in result.lesson_plan_markdown
    assert "cover-page" in result.lesson_plan_html
    assert result.lesson_plan_html.count('class="a4-page') == 4
    assert "p5.js" not in result.lesson_plan_html.lower()
    assert "webgl" not in result.lesson_plan_html.lower()
    assert "hwp 지침" not in result.lesson_plan_html.lower()
    assert len(result.lesson_plan.assessment_plan) >= 2

    pdf_file = export_lesson_plan_pdf(result.lesson_plan, tmp_path / "lesson.pdf")
    assert pdf_file.exists()
    assert pdf_file.read_bytes()[:4] == b"%PDF"


def test_universal_natural_language_moral_and_unseen_subject_lessons() -> None:
    runtime = build_edu_runtime(CORPUS_PATH)

    # 1) Moral education inferred purely from natural-language prompt via RAG
    moral = runtime.harness.run(
        LessonRequest(prompt="친구와 놀이 순서 때문에 생기는 갈등을 공정하고 배려 있게 해결하는 3학년 수업안 짜줘")
    )
    assert moral.outline.resolved_subject == "도덕"
    assert moral.outline.resolved_grade == 3
    assert moral.outline.matched_standard_code == "[4도02-01]"
    assert moral.outline.widget_mode == "universal"
    assert moral.lesson_plan.audit_rules().passed is True
    assert moral.critic_evaluation.passed is True
    assert "도덕과 배움 중심 수업안" in moral.lesson_plan_html

    # 2) Arbitrary subject not yet in seed curriculum (Art grade 5) still generates clean HWP + 3D/2D
    art = runtime.harness.run(
        LessonRequest(prompt="초등 5학년 미술 수묵화 번짐과 농담 표현 수업안과 발표자료 만들어줘")
    )
    assert art.outline.resolved_subject == "미술"
    assert art.outline.resolved_grade == 5
    assert art.outline.widget_mode == "universal"
    assert "시계" not in art.lesson_plan.unit
    assert art.lesson_plan.audit_rules().passed is True
    assert art.critic_evaluation.passed is True


def test_three_way_benchmark_shows_harness_outperforms_baselines() -> None:
    report = run_three_way_benchmark(CORPUS_PATH)
    assert report.harness.avg_overall_score > report.zero_shot.avg_overall_score
    assert report.harness.avg_overall_score >= report.base_rag.avg_overall_score
    assert report.harness.hwp_pass_rate >= report.zero_shot.hwp_pass_rate
    assert "Zero-shot" in report.to_markdown()
    assert "FT-RAG + FT-Critic Harness" in report.to_markdown()
