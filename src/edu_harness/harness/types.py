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
    """Teacher input specifying target elementary math lesson."""

    grade: Literal[1, 2] = 2
    unit: str = "시계 보기와 규칙 찾기"
    topic: str = "몇 시 몇 분을 알고 시계로 나타내기"
    lesson_number: str = "2/6"
    textbook_pages: str = "94~97쪽"
    focus_misconception: str = "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류"
    widget_focus: Literal["auto", "clock", "pattern"] = "auto"


@dataclass(frozen=True)
class LessonOutline:
    """Structured pedagogical plan emitted by Planner before RAG retrieval."""

    is_pattern_focus: bool
    enactive_goal: str
    iconic_goal: str
    symbolic_goal: str
    retrieval_query: str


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
