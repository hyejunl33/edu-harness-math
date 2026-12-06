"""Tests for Pedagogical Critic dataset generation and scoring/feedback model."""

from pathlib import Path

from edu_harness.ml.critic_dataset import build_critic_dataset, export_critic_jsonl
from edu_harness.ml.critic_model import CriticEvaluation, PedagogicalCritic
from edu_harness.schemas import (
    AssessmentCriterion,
    AssessmentLevels,
    BoardPlan,
    LearningActivity,
    LearningObjective,
    LessonPhase,
    LessonPlanSchema,
)


def _sample_good_plan() -> LessonPlanSchema:
    act = LearningActivity(
        core_content="모형시계 조작으로 몇 시 몇 분 탐구하기",
        teacher_prompts=[
            "긴바늘을 돌리면 짧은바늘이 어떻게 되나요?",
            "5분 색띠로 작은 눈금을 묶어 세어 볼까요?",
            "2시 55분일 때 짧은바늘은 어디쯤 있나요?",
            "수업 발표자료 모형시계로 3시 15분을 맞춰 볼까요?",
        ],
        expected_student_responses=[
            "긴바늘이 한 바퀴 돌면 짧은바늘이 한 칸 움직입니다.",
            "짧은바늘이 아직 3을 지나지 않았으므로 2시 55분입니다.",
        ],
        materials=["수업 발표자료(기어 연동 모형시계)", "실물 모형시계"],
        teaching_notes=[
            "구체적 조작기 특성에 맞게 직접 조작 후 5분 색띠를 연결한다.",
            "시침 경계 오류를 스스로 발견하도록 기다린다.",
        ],
    )
    act5 = LearningActivity(
        core_content="모형시계 조작으로 몇 시 몇 분 탐구하기",
        teacher_prompts=[
            "긴바늘을 돌리면 짧은바늘이 어떻게 되나요?",
            "5분 색띠로 작은 눈금을 묶어 세어 볼까요?",
            "2시 55분일 때 짧은바늘은 어디쯤 있나요?",
            "수업 발표자료 모형시계로 3시 15분을 맞춰 볼까요?",
            "왜 3시 55분이 아니라 2시 55분일까요?",
        ],
        expected_student_responses=[
            "긴바늘이 한 바퀴 돌면 짧은바늘이 한 칸 움직입니다.",
            "짧은바늘이 아직 3을 지나지 않았으므로 2시 55분입니다.",
        ],
        materials=["수업 발표자료(기어 연동 모형시계)", "실물 모형시계"],
        teaching_notes=[
            "구체적 조작기 특성에 맞게 직접 조작 후 5분 색띠를 연결한다.",
            "시침 경계 오류를 스스로 발견하도록 기다린다.",
        ],
    )
    return LessonPlanSchema(
        grade=2,
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분을 알고 시계로 나타내기",
        lesson_number="2/6",
        textbook_pages="94~97쪽",
        core_idea="시계의 짧은바늘과 긴바늘의 관계를 이해하여 시각을 정확히 읽고 생활에 활용한다.",
        achievement_standards=["[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다."],
        teacher_intent="구체적 조작기 아동을 위해 수업 발표자료 모형시계 조작과 5분 색띠로 브루너 EIS를 구현한다.",
        learning_objectives=[
            LearningObjective(domain="지식·이해", statement="긴바늘과 짧은바늘의 관계를 이해한다."),
            LearningObjective(domain="과정·기능", statement="모형시계로 시각을 바르게 나타낸다."),
            LearningObjective(domain="가치·태도", statement="생활 속 시각에 관심을 갖고 친구 풀이를 존중한다."),
        ],
        phases=[
            LessonPhase(phase_name="배움 열기", minutes=5, activities=[act]),
            LessonPhase(phase_name="배움 펼치기", minutes=30, activities=[act5, act]),
            LessonPhase(phase_name="배움 나누기", minutes=5, activities=[act]),
        ],
        board_plan=BoardPlan(
            topic_and_order="시계 보기와 규칙 찾기 / 활동 1~2",
            core_board="긴바늘 1바퀴 = 짧은바늘 1칸",
            auxiliary_board="5분 색띠 뛰어세기",
        ),
        assessment_plan=[
            AssessmentCriterion(
                criterion="몇 시 몇 분을 정확히 읽고 나타내는가?",
                levels=AssessmentLevels(
                    excellent="시침 경계까지 설명하며 읽는다.",
                    proficient="모형시계를 보고 시각을 읽는다.",
                    needs_support="5분 색띠 안내가 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="친구에게 설명하도록 격려한다.",
                    proficient="다양한 시각을 조작하게 한다.",
                    needs_support="5분 색띠로 함께 세어본다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가",
            )
        ],
    )


def test_critic_dataset_contrasts_exemplar_and_flawed_plans(tmp_path: Path) -> None:
    examples = build_critic_dataset()
    assert len(examples) >= 12
    high_scores = [ex for ex in examples if ex.overall_score >= 4.2]
    low_scores = [ex for ex in examples if ex.overall_score <= 2.8]
    assert len(high_scores) >= 4
    assert len(low_scores) >= 6

    out_file = export_critic_jsonl(tmp_path / "critic_train.jsonl")
    assert out_file.exists()
    assert len(out_file.read_text(encoding="utf-8").splitlines()) == len(examples)


def test_pedagogical_critic_passes_good_plan_and_catches_abstract_flaws() -> None:
    critic = PedagogicalCritic.fit_from_dataset()

    good_plan = _sample_good_plan()
    good_eval: CriticEvaluation = critic.evaluate(good_plan)
    assert good_eval.passed is True
    assert good_eval.overall_score >= 4.0
    assert good_eval.scores.lesson_format_compliance >= 4

    # Inject abstract/procedural teaching flaw + insufficient prompts
    bad_data = good_plan.model_dump()
    bad_data["teacher_intent"] = "추상적 공식 암기와 곱셈식으로 빠르게 계산하게 지도한다."
    bad_data["phases"][1]["activities"] = [
        {
            "core_content": "공식 암기하기",
            "teacher_prompts": ["숫자에 5를 곱해서 공식을 외우세요."],
            "expected_student_responses": ["네.", "모르겠습니다."],
            "materials": ["칠판"],
            "teaching_notes": ["공식 암기 확인"],
        }
    ]
    bad_plan = LessonPlanSchema(**bad_data)
    bad_eval = critic.evaluate(bad_plan)
    assert bad_eval.passed is False
    assert bad_eval.overall_score < good_eval.overall_score
    assert len(bad_eval.feedback) >= 1
