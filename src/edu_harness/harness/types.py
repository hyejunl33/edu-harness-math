"""Shared request, planner outline, trace, and result types for LessonHarness."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

from edu_harness.ml.critic_model import CriticEvaluation
from edu_harness.rag.retriever import RetrievalResult, RetrievalStrategySummary
from edu_harness.schemas.lesson_plan import LessonPlanSchema
from edu_harness.schemas.slide_deck import SlideDeckSchema


class LessonRequest(BaseModel):
    """Natural-language-first teacher request for any elementary subject & unit.

    Teachers can pass only ``prompt`` in free-form Korean (e.g. "초등 4학년 과학 식물의
    한살이 씨앗 싹트기 탐구 수업안 만들어줘"). Structured fields remain optional overrides
    for backward compatibility with programmatic callers and benchmarks.
    """

    prompt: str = Field(
        default="",
        description="자유 자연어 수업 요청 (과목·학년·단원·주제·오개념을 자유롭게 서술)",
    )
    subject: str | None = None
    grade: int | None = Field(default=None, ge=1, le=6)
    unit: str | None = None
    topic: str | None = None
    lesson_number: str | None = None
    textbook_pages: str | None = None
    focus_misconception: str | None = None
    widget_focus: Literal["auto", "clock", "pattern", "concept3d"] = "auto"


@dataclass(frozen=True)
class LessonOutline:
    """Curriculum-grounded pedagogical plan emitted by Planner via Stage-0 RAG."""

    is_pattern_focus: bool
    enactive_goal: str
    iconic_goal: str
    symbolic_goal: str
    retrieval_query: str
    resolved_subject: str = "수학"
    resolved_grade: int = 2
    resolved_unit: str = "시계 보기와 규칙 찾기"
    resolved_topic: str = "몇 시 몇 분을 알고 시계로 나타내기"
    resolved_lesson_number: str = "2/6"
    resolved_textbook_pages: str = "교과서 해당 단원"
    resolved_misconception: str = "핵심 개념을 단순 암기하고 실제 맥락과 연결하지 못하는 오류"
    widget_mode: Literal["clock", "pattern", "universal"] = "clock"
    matched_standard_code: str = ""
    curriculum_confidence: float = 0.0
    raw_prompt: str = ""


@dataclass(frozen=True)
class HarnessTraceStep:
    """Single iteration log in the Refinement Harness."""

    iteration: int
    action: str
    retrieved_ids: list[str]
    critic_eval: CriticEvaluation


@dataclass(frozen=True)
class HarnessResult:
    """Complete deliverable from the EduHarness pipeline."""

    outline: LessonOutline
    lesson_plan: LessonPlanSchema
    slide_deck: SlideDeckSchema
    retrieved_chunks: list[RetrievalResult]
    retrieval_strategy: RetrievalStrategySummary
    critic_evaluation: CriticEvaluation
    trace: list[HarnessTraceStep]
    lesson_plan_markdown: str
    lesson_plan_html: str
    slides_html: str
