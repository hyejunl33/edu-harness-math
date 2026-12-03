"""Build 7-slide classroom presentation strictly aligned with LessonPlanSchema flow."""

from __future__ import annotations

from typing import Sequence

from edu_harness.harness.types import LessonOutline, LessonRequest
from edu_harness.rag.retriever import RetrievalResult
from edu_harness.schemas.lesson_plan import LessonPlanSchema
from edu_harness.schemas.slide_deck import (
    Clock3DWidgetConfig,
    ClockWidgetConfig,
    Pattern3DWidgetConfig,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)


def build_slide_deck(
    request: LessonRequest,
    outline: LessonOutline,
    plan: LessonPlanSchema,
    retrieved: Sequence[RetrievalResult],
) -> SlideDeckSchema:
    """Build slides in exact classroom order: 표지 -> 배움 열기 -> 목표/순서 -> 활동1~3 -> 배움 정리."""
    is_pattern = outline.is_pattern_focus
    theory_refs = list(dict.fromkeys(r.chunk.source for r in retrieved[:3]))
    act1_prompts = plan.phases[1].activities[0].teacher_prompts
    act2_prompts = plan.phases[1].activities[1].teacher_prompts
    act3_prompts = plan.phases[1].activities[-1].teacher_prompts

    slides: list[Slide] = [
        Slide(
            slide_number=1,
            slide_kind="cover",
            phase="표지",
            badge=f"초등 {plan.grade}학년 수학과 배움 중심 수업",
            title=plan.unit,
            subtitle=f"{plan.topic}  |  {plan.lesson_number}차시  |  교과서 {plan.textbook_pages}",
            teacher_script=plan.teacher_intent,
            bullet_points=[
                f"성취기준: {plan.achievement_standards[0]}",
                *[f"근거 교육론: {src}" for src in theory_refs],
            ],
            teaching_tip=request.focus_misconception,
        ),
        Slide(
            slide_number=2,
            slide_kind="opener",
            phase="배움 열기",
            badge="배움 열기 · 동기 유발",
            title="생활 속 시계와 규칙을 찾아보아요",
            subtitle=plan.phases[0].activities[0].core_content,
            teacher_script=plan.prompt_for_phase(0, 0, 0),
            bullet_points=plan.phases[0].activities[0].teacher_prompts[1:],
            expected_responses=plan.phases[0].activities[0].expected_student_responses,
            teaching_tip=plan.phases[0].activities[0].teaching_notes[0],
            p5_widget=(
                PatternWidgetConfig(
                    pattern_type="shape_color",
                    sequence=["circle:red", "square:blue", "circle:red", "square:blue", "circle:red"],
                    hidden_indices=[4],
                    options=["circle:red", "square:blue", "triangle:yellow"],
                )
                if is_pattern
                else ClockWidgetConfig(
                    hour=8,
                    minute=30,
                    gear_coupled=True,
                    show_5min_bands=False,
                    show_digital=False,
                    interactive_mode="read_time",
                )
            ),
        ),
        Slide(
            slide_number=3,
            slide_kind="objectives",
            phase="배움 열기",
            badge="오늘의 배움 목표 & 활동 순서 🎯",
            title="무엇을 어떤 순서로 배울까요?",
            subtitle="교과 역량별 배움 목표와 활동 1·2·3 흐름",
            teacher_script=plan.prompt_for_phase(0, 0, 2),
            bullet_points=[
                f"[{obj.domain}] {obj.statement}" for obj in plan.learning_objectives
            ],
            expected_responses=[
                act.core_content for act in plan.phases[1].activities
            ],
            teaching_tip=plan.core_idea,
        ),
        Slide(
            slide_number=4,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="[활동 1] 3D 입체 교구 작동적 탐색",
            title=plan.phases[1].activities[0].core_content,
            subtitle=f"Processing(p5.js WEBGL) 3D 교구를 마우스로 돌려보며 원리를 발견해요",
            teacher_script=act1_prompts[0],
            bullet_points=act1_prompts[1:3],
            expected_responses=plan.phases[1].activities[0].expected_student_responses,
            teaching_tip=plan.phases[1].activities[0].teaching_notes[0],
            p5_widget=(
                Pattern3DWidgetConfig(
                    sequence=["circle:red", "square:blue", "triangle:yellow", "circle:red", "square:blue"],
                    hidden_indices=[4],
                    options=["circle:red", "square:blue", "triangle:yellow"],
                )
                if is_pattern
                else Clock3DWidgetConfig(
                    hour=2,
                    minute=15,
                    show_gears=True,
                    show_5min_bands=True,
                )
            ),
        ),
        Slide(
            slide_number=5,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="[활동 2] 영상적 시각화 & 정밀 조작",
            title=plan.phases[1].activities[1].core_content,
            subtitle=f"영상적(I): {outline.iconic_goal}",
            teacher_script=act2_prompts[0],
            bullet_points=act2_prompts[1:3],
            expected_responses=plan.phases[1].activities[1].expected_student_responses,
            teaching_tip=plan.phases[1].activities[1].teaching_notes[0],
            p5_widget=(
                PatternWidgetConfig(
                    pattern_type="shape_color",
                    sequence=[
                        "circle:red",
                        "triangle:yellow",
                        "square:blue",
                        "circle:red",
                        "triangle:yellow",
                        "square:blue",
                    ],
                    hidden_indices=[2, 5],
                    options=["circle:red", "triangle:yellow", "square:blue"],
                )
                if is_pattern
                else ClockWidgetConfig(
                    hour=2,
                    minute=20,
                    gear_coupled=True,
                    show_5min_bands=True,
                    show_digital=False,
                    interactive_mode="explore",
                )
            ),
        ),
        Slide(
            slide_number=6,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="[활동 3] 오개념 경계 타파 & 짝 미션",
            title=plan.phases[1].activities[-1].core_content,
            subtitle=f"집중 오개념 교정: {request.focus_misconception}",
            teacher_script=act3_prompts[0],
            bullet_points=act3_prompts[1:],
            expected_responses=plan.phases[1].activities[-1].expected_student_responses,
            teaching_tip=plan.phases[1].activities[-1].teaching_notes[0],
            p5_widget=(
                PatternWidgetConfig(
                    pattern_type="clock_sequence",
                    sequence=["1:00", "1:15", "1:30", "1:45", "2:00"],
                    hidden_indices=[3],
                    options=["1:40", "1:45", "2:15"],
                )
                if is_pattern
                else ClockWidgetConfig(
                    hour=2,
                    minute=55,
                    gear_coupled=True,
                    show_5min_bands=True,
                    show_digital=False,
                    interactive_mode="set_time",
                    target_hour=3,
                    target_minute=15,
                )
            ),
        ),
        Slide(
            slide_number=7,
            slide_kind="summary",
            phase="배움 나누기",
            badge="배움 정리 · 판서 3등분 & 성찰 🌟",
            title="오늘 배운 내용을 정리하고 생활과 연결해요",
            subtitle=plan.phases[2].activities[0].core_content,
            teacher_script=plan.prompt_for_phase(2, 0, 0),
            bullet_points=[
                f"주제 및 활동 순서: {plan.board_plan.topic_and_order}",
                f"핵심 판서: {plan.board_plan.core_board}",
                f"보조 판서: {plan.board_plan.auxiliary_board}",
            ],
            expected_responses=plan.phases[2].activities[0].expected_student_responses,
            teaching_tip=plan.phases[2].activities[0].teacher_prompts[-1],
        ),
    ]
    return SlideDeckSchema(
        deck_title=f"{plan.unit} - {plan.topic}",
        unit=plan.unit,
        topic=plan.topic,
        lesson_number=plan.lesson_number,
        grade=plan.grade,
        core_idea=plan.core_idea,
        slides=slides,
    )
