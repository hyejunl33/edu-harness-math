"""Unit tests for LessonPlanSchema and SlideDeckSchema."""

import pytest
from pydantic import ValidationError

from edu_harness.schemas import (
    AssessmentCriterion,
    AssessmentLevels,
    BoardPlan,
    ClockWidgetConfig,
    LearningActivity,
    LearningObjective,
    LessonPhase,
    LessonPlanSchema,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)


def _make_activity(num_prompts: int = 5) -> LearningActivity:
    return LearningActivity(
        core_content="시계 바늘의 움직임 관찰하기",
        teacher_prompts=[f"발문 {i+1}: 바늘이 어떻게 움직이나요?" for i in range(num_prompts)],
        expected_student_responses=[
            "긴바늘이 한 바퀴 돌면 짧은바늘이 다음 숫자로 갑니다.",
            "짧은바늘이 두 숫자 사이에 있을 때도 있습니다.",
        ],
        materials=["수업 발표자료(기어 연동 모형시계)"],
        teaching_notes=[
            "구체적 조작 활동 후 시각적 5분 색띠로 연결한다.",
            "학생 스스로 바늘 변화를 말로 표현하게 유도한다.",
        ],
    )


def _make_valid_lesson_plan() -> LessonPlanSchema:
    return LessonPlanSchema(
        grade=2,
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분을 알고 시계로 나타내기",
        lesson_number="2/6",
        textbook_pages="94~97쪽",
        core_idea="시계의 짧은바늘과 긴바늘의 관계를 이해하여 시각을 정확히 읽고 생활에 활용한다.",
        achievement_standards=[
            "[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다."
        ],
        teacher_intent="구체적 조작기 아동의 특성을 고려해 모형시계 조작에서 영상적 색띠 모델로 연결한다.",
        learning_objectives=[
            LearningObjective(
                domain="지식·이해",
                statement="긴바늘과 짧은바늘의 역할을 알고 몇 시 몇 분을 읽을 수 있다.",
            ),
            LearningObjective(
                domain="과정·기능",
                statement="주어진 시각을 모형시계로 바르게 나타낼 수 있다.",
            ),
            LearningObjective(
                domain="가치·태도",
                statement="생활 속 시각에 관심을 갖고 친구 풀이를 존중한다.",
            ),
        ],
        phases=[
            LessonPhase(phase_name="배움 열기", minutes=5, activities=[_make_activity(3)]),
            LessonPhase(
                phase_name="배움 펼치기",
                minutes=30,
                activities=[_make_activity(6), _make_activity(5)],
            ),
            LessonPhase(phase_name="배움 나누기", minutes=5, activities=[_make_activity(3)]),
        ],
        board_plan=BoardPlan(
            topic_and_order="2. 시계 보기와 규칙 찾기 / 활동1~3",
            core_board="짧은바늘(시) + 긴바늘(분, 작은 눈금 1칸=1분)",
            auxiliary_board="5분씩 묶어 세기: 5, 10, 15, ...",
        ),
        assessment_plan=[
            AssessmentCriterion(
                criterion="시계의 바늘을 보고 몇 시 몇 분을 정확히 읽고 나타낼 수 있는가?",
                levels=AssessmentLevels(
                    excellent="시침의 경계 위치까지 고려해 몇 시 몇 분을 정확히 읽고 설명한다.",
                    proficient="모형시계를 보고 몇 시 몇 분을 바르게 읽는다.",
                    needs_support="정각과 30분 읽기에 교사의 5분 색띠 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="친구에게 읽는 방법을 설명하도록 격려한다.",
                    proficient="다양한 시각을 직접 돌려보며 익히도록 안내한다.",
                    needs_support="5분 단위 색띠를 켜고 긴바늘 숫자부터 함께 센다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가",
            )
        ],
    )


def test_valid_lesson_plan_and_audit() -> None:
    plan = _make_valid_lesson_plan()
    audit = plan.audit_rules()
    assert audit.total_minutes == 40
    assert audit.total_teacher_prompts == 17
    assert audit.passed is True


def test_core_idea_rejects_hal_su_itda() -> None:
    plan_data = _make_valid_lesson_plan().model_dump()
    plan_data["core_idea"] = "시계를 보고 몇 시 몇 분을 읽을 수 있다."
    with pytest.raises(ValidationError, match="할 수 있다"):
        LessonPlanSchema(**plan_data)


def test_missing_phase_rejected() -> None:
    plan_data = _make_valid_lesson_plan().model_dump()
    plan_data["phases"][1]["phase_name"] = "배움 열기"
    with pytest.raises(ValidationError, match="필수 수업 단계"):
        LessonPlanSchema(**plan_data)


def test_slide_deck_with_p5_widgets() -> None:
    deck = SlideDeckSchema(
        deck_title="몇 시 몇 분 알아보기",
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분을 알고 시계로 나타내기",
        slides=[
            Slide(
                slide_number=1,
                phase="배움 열기",
                title="긴바늘이 움직이면 짧은바늘은?",
                teacher_script="모형시계의 긴바늘을 돌려보며 짧은바늘이 어디로 가는지 살펴봅시다.",
                bullet_points=["긴바늘 한 바퀴 = 60분", "짧은바늘 한 칸 = 1시간"],
                p5_widget=ClockWidgetConfig(
                    hour=2,
                    minute=55,
                    gear_coupled=True,
                    show_5min_bands=True,
                    show_digital=False,
                    interactive_mode="explore",
                ),
            ),
            Slide(
                slide_number=2,
                phase="배움 펼치기",
                title="시각의 규칙을 찾아라!",
                teacher_script="시계가 15분씩 커질 때 다음 시계는 몇 시 몇 분일까요?",
                p5_widget=PatternWidgetConfig(
                    pattern_type="clock_sequence",
                    sequence=["1:00", "1:15", "1:30", "1:45"],
                    hidden_indices=[3],
                    options=["1:40", "1:45", "2:00"],
                ),
            ),
        ],
    )
    assert len(deck.slides) == 2
    assert deck.slides[0].p5_widget.widget_type == "clock"
    assert deck.slides[1].p5_widget.widget_type == "pattern"
