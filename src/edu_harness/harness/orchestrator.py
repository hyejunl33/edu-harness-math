"""Critic-Guided Refinement Harness: Planner -> FT-RAG -> Generator -> FT-Critic -> p5.js."""

from __future__ import annotations

import os

from edu_harness.harness.formatter import format_lesson_plan_html, format_lesson_plan_markdown
from edu_harness.harness.generators import (
    DraftGeneratorProtocol,
    GroundedPedagogicalSynthesizer,
    OpenAICompatibleDraftGenerator,
)
from edu_harness.harness.slide_builder import build_slide_deck
from edu_harness.harness.types import HarnessResult, HarnessTraceStep, LessonOutline, LessonRequest
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.rag.retriever import EduRetriever


class LessonPlanner:
    """Decomposes a teacher's lesson request into EIS goals and targeted RAG query."""

    def plan(self, request: LessonRequest) -> LessonOutline:
        if request.widget_focus == "pattern":
            is_pattern = True
        elif request.widget_focus == "clock":
            is_pattern = False
        else:
            is_pattern = "규칙" in request.topic and "시계" not in request.topic

        if is_pattern:
            enactive = "실물·p5.js 패턴 블록 직접 배열 및 마디 묶기"
            iconic = "도형·색·시각 변화 시퀀스 시각화"
            symbolic = "말·기호·시각(+15분) 규칙 표현"
        else:
            enactive = "1:12 기어 연동 모형시계 직접 돌리기"
            iconic = "5분 단위 색띠 스캐폴딩 및 시침 궤적 관찰"
            symbolic = "몇 시 몇 분(디지털 시각) 표기 연결"

        query = (
            f"초등 {request.grade}학년 {request.unit} {request.topic} "
            f"{request.focus_misconception} 구체적 조작기 브루너 EIS 배움중심수업안"
        )
        return LessonOutline(
            is_pattern_focus=is_pattern,
            enactive_goal=enactive,
            iconic_goal=iconic,
            symbolic_goal=symbolic,
            retrieval_query=query,
        )


class LessonHarness:
    """Orchestrates Planner -> FT-RAG -> Generator -> FT-Critic Refinement -> p5.js Slides."""

    def __init__(
        self,
        retriever: EduRetriever,
        critic: PedagogicalCritic,
        draft_generator: DraftGeneratorProtocol | None = None,
        planner: LessonPlanner | None = None,
        max_iterations: int = 3,
    ) -> None:
        self.retriever = retriever
        self.critic = critic
        self.planner = planner or LessonPlanner()
        self.max_iterations = max_iterations

        if draft_generator is not None:
            self.generator: DraftGeneratorProtocol = draft_generator
        else:
            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
            model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
            self.generator = (
                OpenAICompatibleDraftGenerator(
                    api_key=api_key, model=model_name, base_url=base_url
                )
                if api_key
                else GroundedPedagogicalSynthesizer(simulate_imperfect_draft=True)
            )

    def run(self, request: LessonRequest) -> HarnessResult:
        """Execute Planner -> FT-RAG -> Critic-Guided Refinement -> LessonPlan + Slides."""
        outline = self.planner.plan(request)
        retrieved = self.retriever.retrieve(
            outline.retrieval_query,
            top_k=6,
            stage="구체적 조작기",
            diversify_categories=True,
        )
        retrieved_ids = [r.chunk.id for r in retrieved]

        trace: list[HarnessTraceStep] = []
        plan = self.generator.generate_draft(request, outline, retrieved)
        evaluation = self.critic.evaluate(plan)
        trace.append(
            HarnessTraceStep(
                iteration=1,
                action="draft_generate",
                retrieved_ids=retrieved_ids,
                critic_eval=evaluation,
            )
        )

        iteration = 1
        while not evaluation.passed and iteration < self.max_iterations:
            iteration += 1
            plan = self.generator.refine_draft(
                request, outline, plan, retrieved, evaluation.feedback
            )
            evaluation = self.critic.evaluate(plan)
            trace.append(
                HarnessTraceStep(
                    iteration=iteration,
                    action="critic_refine",
                    retrieved_ids=retrieved_ids,
                    critic_eval=evaluation,
                )
            )

        deck = build_slide_deck(request, outline, plan, retrieved)
        slides_html = build_slides_html(deck)
        lesson_md = format_lesson_plan_markdown(plan)
        lesson_html = format_lesson_plan_html(plan)

        return HarnessResult(
            outline=outline,
            lesson_plan=plan,
            slide_deck=deck,
            retrieved_chunks=retrieved,
            retrieval_strategy=self.retriever.strategy_summary(),
            critic_evaluation=evaluation,
            trace=trace,
            lesson_plan_markdown=lesson_md,
            lesson_plan_html=lesson_html,
            slides_html=slides_html,
        )


def build_slides_html(deck) -> str:
    from edu_harness.slides.renderer import render_slide_deck_html

    return render_slide_deck_html(deck)
