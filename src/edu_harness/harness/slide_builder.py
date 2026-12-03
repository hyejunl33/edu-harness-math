"""Dynamic slide deck & p5.js manipulative configuration builder."""

from __future__ import annotations

from typing import Sequence

from edu_harness.harness.types import LessonOutline, LessonRequest
from edu_harness.rag.retriever import RetrievalResult
from edu_harness.schemas.lesson_plan import LessonPlanSchema
from edu_harness.schemas.slide_deck import (
    ClockWidgetConfig,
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
    """Build slides dynamically linking teacher prompts, RAG theory cues, and p5.js widgets."""
    is_pattern = outline.is_pattern_focus
    theory_ref = next(
        (r.chunk.source for r in retrieved if r.chunk.category == "pedagogy"),
        "구체적 조작기·EIS",
    )

    slides: list[Slide] = [
        Slide(
            slide_number=1,
            phase="배움 열기",
            title=plan.topic,
            teacher_script=plan.prompt_for_phase(0, 0, 0),
            bullet_points=[
                f"단원: {plan.unit} ({plan.lesson_number})",
                f"핵심 아이디어: {plan.core_idea}",
                f"적용 이론: {theory_ref}",
            ],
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
            slide_number=2,
            phase="배움 펼치기",
            title=f"활동 1: {outline.enactive_goal}",
            teacher_script=plan.prompt_for_phase(1, 0, 0),
            bullet_points=[
                f"작동적(E): {outline.enactive_goal}",
                f"영상적(I): {outline.iconic_goal}",
            ],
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
            slide_number=3,
            phase="배움 펼치기",
            title="활동 2: 오개념 경계 탐구 & 미션 도전",
            teacher_script=plan.prompt_for_phase(1, 1, 0),
            bullet_points=[
                f"집중 오개념: {request.focus_misconception}",
                f"상징적(S): {outline.symbolic_goal}",
            ],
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
            slide_number=4,
            phase="배움 나누기",
            title="오늘 배움 정리 & 판서 요약",
            teacher_script=plan.prompt_for_phase(2, 0, 0),
            bullet_points=[
                plan.board_plan.core_board,
                plan.board_plan.auxiliary_board,
            ],
            p5_widget=ClockWidgetConfig(
                hour=12,
                minute=0,
                gear_coupled=True,
                show_5min_bands=True,
                show_digital=True,
                interactive_mode="explore",
            ),
        ),
    ]
    return SlideDeckSchema(
        deck_title=f"{plan.unit} - {plan.topic}",
        unit=plan.unit,
        topic=plan.topic,
        slides=slides,
    )
