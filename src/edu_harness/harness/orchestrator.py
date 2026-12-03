"""Critic-Guided Refinement Harness: Planner -> FT-RAG -> Generator -> FT-Critic -> p5.js."""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Protocol, Sequence

from edu_harness.harness.formatter import format_lesson_plan_markdown
from edu_harness.ml.critic_model import CriticEvaluation, PedagogicalCritic
from edu_harness.rag.retriever import EduRetriever, RetrievalResult
from edu_harness.schemas.lesson_plan import (
    AssessmentCriterion,
    AssessmentLevels,
    BoardPlan,
    LearningActivity,
    LearningObjective,
    LessonPhase,
    LessonPlanSchema,
)
from edu_harness.schemas.slide_deck import (
    ClockWidgetConfig,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)
from edu_harness.slides.renderer import render_slide_deck_html


@dataclass(frozen=True)
class LessonRequest:
    """Teacher input specifying target elementary math lesson."""

    grade: int = 2
    unit: str = "시계 보기와 규칙 찾기"
    topic: str = "몇 시 몇 분을 알고 시계로 나타내기"
    lesson_number: str = "2/6"
    textbook_pages: str = "94~97쪽"
    focus_misconception: str = "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류"
    widget_focus: str = "auto"  # "auto" | "clock" | "pattern"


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

    lesson_plan: LessonPlanSchema
    slide_deck: SlideDeckSchema
    retrieved_chunks: list[RetrievalResult]
    critic_evaluation: CriticEvaluation
    trace: list[HarnessTraceStep]
    lesson_plan_markdown: str
    slides_html: str


class DraftGeneratorProtocol(Protocol):
    """Pluggable draft/refinement generator interface (LLM API or local grounded synthesizer)."""

    def generate_draft(
        self,
        request: LessonRequest,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema: ...

    def refine_draft(
        self,
        request: LessonRequest,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema: ...


def _is_pattern_topic(request: LessonRequest) -> bool:
    if request.widget_focus == "pattern":
        return True
    if request.widget_focus == "clock":
        return False
    return "규칙" in request.topic and "시계" not in request.topic


class OpenAICompatibleDraftGenerator:
    """Optional live LLM generator (OpenAI-compatible endpoint) with schema-validated output."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str | None = None) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")

    def _call_llm(self, system_prompt: str, user_prompt: str) -> LessonPlanSchema:
        payload = json.dumps(
            {
                "model": self.model,
                "temperature": 0.3,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        return LessonPlanSchema.model_validate_json(content)

    def generate_draft(
        self, request: LessonRequest, retrieved: Sequence[RetrievalResult]
    ) -> LessonPlanSchema:
        ctx = "\n".join(f"- [{r.chunk.source}] {r.chunk.text}" for r in retrieved)
        schema_json = json.dumps(LessonPlanSchema.model_json_schema(), ensure_ascii=False)
        sys_p = (
            "초등 1~2학년 수학과 배움중심수업안 설계 전문가다. 피아제 구체적 조작기, 브루너 EIS, "
            "HWP 규칙(핵심 아이디어 평서문, 총 40분, 발문 17~18개, 예상 반응 2개 이상, 판서 3등분, "
            "배움 확인 우수·수행·노력)을 반드시 지키고 LessonPlanSchema JSON만 반환하라."
        )
        usr_p = (
            f"요청: {request}\n참고 RAG 근거:\n{ctx}\nJSON 스키마:\n{schema_json}"
        )
        return self._call_llm(sys_p, usr_p)

    def refine_draft(
        self,
        request: LessonRequest,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        ctx = "\n".join(f"- [{r.chunk.source}] {r.chunk.text}" for r in retrieved)
        sys_p = "Critic 피드백을 모두 반영해 LessonPlanSchema JSON을 수정하라."
        usr_p = (
            f"기존 수업안:\n{draft.model_dump_json()}\n\n"
            f"Critic 피드백:\n{feedback}\n\n추가 근거:\n{ctx}"
        )
        return self._call_llm(sys_p, usr_p)


class GroundedPedagogicalSynthesizer:
    """Deterministic pedagogical draft/refine synthesizer grounded in retrieved RAG chunks.

    Starts with a realistic initial draft (intentionally omitting some prompt density or
    EIS cues on iteration 0 when testing refinement, or synthesizing directly from RAG)
    and refines using Critic feedback + retrieved theory/guide chunks.
    """

    def __init__(self, simulate_imperfect_draft: bool = True) -> None:
        self.simulate_imperfect_draft = simulate_imperfect_draft

    def generate_draft(
        self, request: LessonRequest, retrieved: Sequence[RetrievalResult]
    ) -> LessonPlanSchema:
        if self.simulate_imperfect_draft:
            return self._build_initial_draft(request, retrieved)
        return self._build_grounded_plan(request, retrieved, extra_feedback=[])

    def refine_draft(
        self,
        request: LessonRequest,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        return self._build_grounded_plan(request, retrieved, extra_feedback=list(feedback))

    @staticmethod
    def _build_initial_draft(
        request: LessonRequest, retrieved: Sequence[RetrievalResult]
    ) -> LessonPlanSchema:
        """Initial draft with moderate prompt count (9) so Critic loop demonstrates repair."""
        std = next(
            (r.chunk.text for r in retrieved if r.chunk.category == "curriculum"),
            "[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다.",
        )
        return LessonPlanSchema(
            grade=2 if request.grade not in (1, 2) else request.grade,
            unit=request.unit,
            topic=request.topic,
            lesson_number=request.lesson_number,
            textbook_pages=request.textbook_pages,
            core_idea="시계의 바늘 위치와 배열 규칙을 관찰하여 생활 속 시각과 규칙을 이해한다.",
            achievement_standards=[std],
            teacher_intent="모형시계로 시각 읽기를 연습하고 학습지를 통해 정리한다.",
            learning_objectives=[
                LearningObjective(domain="지식·이해", statement=f"{request.topic}의 원리를 안다."),
                LearningObjective(domain="과정·기능", statement="교구를 조작하여 문제를 해결한다."),
            ],
            phases=[
                LessonPhase(
                    phase_name="배움 열기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="동기 유발 및 배움 주제 확인",
                            teacher_prompts=[
                                "우리 반 교실 시계가 가리키는 시각은 몇 시인가요?",
                                "오늘은 무엇을 배울까요?",
                            ],
                            expected_student_responses=["9시입니다.", "시계 보는 법을 배워요."],
                            materials=["실물 모형시계"],
                            teaching_notes=["생활 경험과 연결해 자연스럽게 흥미를 끈다."],
                        )
                    ],
                ),
                LessonPhase(
                    phase_name="배움 펼치기",
                    minutes=30,
                    activities=[
                        LearningActivity(
                            core_content="활동 1. 교구로 개념 탐색하기",
                            teacher_prompts=[
                                "긴바늘이 한 바퀴 돌면 어떻게 되나요?",
                                "모형시계를 직접 돌려봅시다.",
                                "친구의 설명을 들어보고 비교해 봅시다.",
                            ],
                            expected_student_responses=[
                                "짧은바늘이 움직여요.",
                                "숫자 사이가 5분입니다.",
                            ],
                            materials=["모형시계"],
                            teaching_notes=["학생 조작 시간을 충분히 준다."],
                        )
                    ],
                ),
                LessonPhase(
                    phase_name="배움 나누기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="배움 성찰 및 정리",
                            teacher_prompts=[
                                "오늘 새롭게 알게 된 점은 무엇인가요?",
                                "다음 시간에는 무엇을 배울까요?",
                            ],
                            expected_student_responses=["시계 읽는 법을 알았습니다.", "재미있었습니다."],
                            materials=["자기평가지"],
                            teaching_notes=["학생 언어로 정리하도록 돕는다."],
                        )
                    ],
                ),
            ],
            board_plan=BoardPlan(
                topic_and_order=f"{request.unit} - {request.topic}",
                core_board="시계 바늘 읽기와 규칙",
                auxiliary_board="생활 속 시각 예시",
            ),
            assessment_plan=[
                AssessmentCriterion(
                    criterion=f"{request.topic} 과제를 정확히 해결하는가?",
                    levels=AssessmentLevels(
                        excellent="원리를 설명하며 정확히 해결한다.",
                        proficient="안내에 따라 과제를 해결한다.",
                        needs_support="교사의 추가 안내가 필요하다.",
                    ),
                    feedback_by_level=AssessmentLevels(
                        excellent="친구에게 설명하도록 격려한다.",
                        proficient="반복 조작 기회를 제공한다.",
                        needs_support="기초 시각 보조선으로 함께 확인한다.",
                    ),
                    timing_and_method="배움 펼치기 / 관찰평가",
                )
            ],
        )

    @staticmethod
    def _build_grounded_plan(
        request: LessonRequest,
        retrieved: Sequence[RetrievalResult],
        extra_feedback: list[str],
    ) -> LessonPlanSchema:
        """Full EIS + concrete-operational + HWP-compliant plan grounded in RAG."""
        is_pattern = _is_pattern_topic(request)
        sources_summary = ", ".join(dict.fromkeys(r.chunk.source for r in retrieved[:4]))
        curriculum_stds = [
            r.chunk.text for r in retrieved if r.chunk.category == "curriculum"
        ] or [
            "[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다.",
            "[2수04-01] 물체, 무늬, 수 등의 배열에서 규칙을 찾아 여러 가지 방법으로 표현할 수 있다.",
        ]

        if is_pattern:
            core_idea = "생활 속 물체와 수·시각 배열에서 반복 마디와 변화 규칙을 찾아 다양한 방법으로 표현한다."
            intent = (
                f"피아제의 구체적 조작기와 브루너의 EIS 이론에 근거하여({sources_summary}), "
                "실물 패턴 블록을 손으로 배열하는 작동적(Enactive) 활동에서 p5.js 규칙 시뮬레이터의 "
                "영상적(Iconic) 마디 묶기를 거쳐 기호와 시각 규칙(Symbolic)으로 연결한다. "
                f"특히 '{request.focus_misconception}'을 정례·비례 비교 발문으로 교정한다."
            )
            act1_prompts = [
                "등교 시간 교실 타일과 시간표에서 반복되는 모양은 무엇인가요?",
                "앞에 놓인 빨강 동그라미·파랑 네모 블록 다음에는 무엇이 올까요?",
                "왜 그 블록이 온다고 생각했는지 친구에게 손으로 짚어 설명해 볼까요?",
                "규칙이 끊어지거나 바뀐 비례 카드는 어디가 이상한가요?",
                "p5.js 패턴 블록에서 반복되는 한 묶음(마디)에 색깔 테두리를 쳐 볼까요?",
                "마디가 2개짜리일 때와 3개짜리일 때 어떤 차이가 있나요?",
            ]
            act2_prompts = [
                "이번에는 도형 대신 시계 시각이 15분씩 커지는 배열을 만들어 볼까요?",
                "1시 0분, 1시 15분, 1시 30분 다음 시계의 긴바늘은 어디를 가리킬까요?",
                "짝과 함께 나만의 규칙 배열을 하나 만들고 한 칸을 가려 문제를 내 볼까요?",
                "친구가 만든 규칙을 보고 마디를 찾은 뒤 빈칸에 알맞은 답을 골라 봅시다.",
                "모양 규칙과 시각 규칙의 공통점은 무엇인가요?",
            ]
            widget_mat = "p5.js 규칙 찾기 패턴 블록 위젯"
            core_board = "반복 마디 묶기 → 다음 블록 예측 → 나만의 규칙 만들기"
            aux_board = "정례(규칙 O) vs 비례(규칙 X) 비교"
        else:
            core_idea = "시계의 짧은바늘과 긴바늘의 1:12 연동 원리를 이해하여 몇 시 몇 분을 정확히 읽고 생활에 활용한다."
            intent = (
                f"피아제의 구체적 조작기 특성과 브루너 EIS·스켐프 관계적 이해({sources_summary})를 반영해, "
                "p5.js 기어 연동 모형시계 직접 조작(Enactive) → 5분 단위 색띠 시각화(Iconic) → "
                f"디지털 시각 표기(Symbolic) 순으로 설계한다. '{request.focus_misconception}' 교정을 집중 배치한다."
            )
            act1_prompts = [
                "등교 시각과 급식 시간 사진 속 시계의 두 바늘 길이는 어떻게 다른가요?",
                "p5.js 기어 연동 모형시계의 긴바늘을 12에서 한 바퀴 돌려볼까요?",
                "긴바늘이 한 바퀴 도는 동안 짧은바늘은 숫자 몇 칸을 움직였나요?",
                "왜 숫자에 5를 곱해 외우지 않고 작은 눈금 5칸씩 묶어 세어야 할까요?",
                "5분 색띠를 켰을 때 숫자 4는 몇 분과 연결되어 보이나요?",
                "긴바늘이 4를 가리킬 때 '2시 4분'이 아닌 이유를 색띠로 설명해 볼까요?",
            ]
            act2_prompts = [
                "이제 2시 0분에서 긴바늘을 55분까지 천천히 돌려보며 짧은바늘을 관찰합시다.",
                "2시 55분일 때 짧은바늘이 3에 가까워 보이지만 왜 아직 3시가 아닐까요?",
                "짧은바늘이 숫자 3을 지나기 전까지는 몇 시 영역이라고 읽어야 할까요?",
                "디지털 시각 가림막을 켠 상태에서 짝에게 목표 시각(3시 15분) 문제를 내 봅시다.",
                "내가 맞춘 모형시계의 시각을 말로 읽고 디지털 시각을 눌러 확인해 볼까요?",
            ]
            widget_mat = "p5.js 기어 연동 모형시계 (5분 색띠·디지털 토글)"
            core_board = "긴바늘 1바퀴(60분) = 짧은바늘 1칸(1시간) | 시침 경계: 지나기 전 숫자 읽기"
            aux_board = "5분 색띠 뛰어세기: 5 - 10 - 15 - 20 - ... - 55"

        if extra_feedback:
            intent += f" [Critic 반영: {'; '.join(extra_feedback[:2])}]"

        return LessonPlanSchema(
            grade=2 if request.grade not in (1, 2) else request.grade,
            unit=request.unit,
            topic=request.topic,
            lesson_number=request.lesson_number,
            textbook_pages=request.textbook_pages,
            core_idea=core_idea,
            achievement_standards=curriculum_stds[:2],
            teacher_intent=intent,
            learning_objectives=[
                LearningObjective(
                    domain="지식·이해",
                    statement=f"구체적 조작과 시각적 표상을 통해 {request.topic}의 원리를 이해한다.",
                ),
                LearningObjective(
                    domain="과정·기능",
                    statement="모형시계 및 패턴 교구를 조작하며 자신의 사고 과정을 친구에게 설명할 수 있다.",
                ),
                LearningObjective(
                    domain="가치·태도",
                    statement="생활 속 시각과 규칙에 호기심을 갖고 친구의 다양한 풀이를 존중한다.",
                ),
            ],
            phases=[
                LessonPhase(
                    phase_name="배움 열기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="실생활 맥락 동기 유발 및 배움 주제 파악하기",
                            teacher_prompts=[
                                "아침에 학교에 오는 시간과 급식 시간을 어떻게 알 수 있을까요?",
                                "우리가 흔히 헷갈리기 쉬운 시각이나 배열에는 무엇이 있을까요?",
                                "오늘 배움 순서(조작 탐색 → 색띠/마디 시각화 → 짝 미션)를 확인해 볼까요?",
                            ],
                            expected_student_responses=[
                                "교실 앞 아날로그 시계를 보고 확인합니다.",
                                "긴바늘이 12 근처에 있을 때 몇 시인지 헷갈린 적이 있습니다.",
                            ],
                            materials=["실물 생활 사진", widget_mat],
                            teaching_notes=[
                                "프로이덴탈 RME에 따라 학생 생활 경험에서 출발하여 허용적 분위기를 조성한다."
                            ],
                        )
                    ],
                ),
                LessonPhase(
                    phase_name="배움 펼치기",
                    minutes=30,
                    activities=[
                        LearningActivity(
                            core_content="활동 1. 작동적(E) 조작에서 영상적(I) 표상으로 원리 발견하기",
                            teacher_prompts=act1_prompts,
                            expected_student_responses=[
                                "긴바늘이 한 바퀴 돌면 짧은바늘이 다음 숫자로 한 칸 이동합니다.",
                                "큰 숫자 사이 작은 눈금이 5칸씩 묶여 있어 5씩 뛰어 셀 수 있습니다.",
                                "시계 바깥 색띠를 보니 4가 20분이라는 것이 한눈에 보입니다.",
                            ],
                            materials=[widget_mat, "실물 모형시계"],
                            teaching_notes=[
                                "공식 암기를 지양하고 구체적 조작기 아동이 직접 돌려보며 관계를 발견하도록 기다린다."
                            ],
                        ),
                        LearningActivity(
                            core_content="활동 2. 오개념 경계 탐구 및 상징적(S) 표기 연결하기",
                            teacher_prompts=act2_prompts,
                            expected_student_responses=[
                                "짧은바늘이 3에 가까워 보여도 아직 3을 지나지 않았으므로 2시 55분입니다.",
                                "규칙 마디를 먼저 묶으면 그다음 빈칸에 무엇이 올지 쉽게 예측됩니다.",
                            ],
                            materials=[widget_mat, "짝 활동 미션 카드"],
                            teaching_notes=[
                                "시침 경계 오류(2시 55분 vs 3시 55분) 등 대표 오개념을 학생 스스로 조작으로 반증하게 한다."
                            ],
                        ),
                    ],
                ),
                LessonPhase(
                    phase_name="배움 나누기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="생활 적용, 배움 성찰 및 차시 예고하기",
                            teacher_prompts=[
                                "오늘 활동에서 가장 잘 풀렸던 점과 헷갈렸던 점은 무엇인가요?",
                                "집이나 교실에서 오늘 배운 내용을 어디에 써먹을 수 있을까요?",
                                "다음 시간에는 생활 속 시간 계획표와 규칙 만들기로 확장해 볼까요?",
                            ],
                            expected_student_responses=[
                                "이제 55분처럼 어려운 시각도 짧은바늘 위치를 보고 정확히 읽을 수 있습니다.",
                                "하교 시간이나 놀이 시간 규칙을 시계로 확인해 보겠습니다.",
                            ],
                            materials=["배움 성찰 일지"],
                            teaching_notes=[
                                "학생 스스로 자신의 언어로 개념을 정리하며 수직적 수학화를 마무리한다."
                            ],
                        )
                    ],
                ),
            ],
            board_plan=BoardPlan(
                topic_and_order=f"{request.unit} / {request.topic} (활동1~2)",
                core_board=core_board,
                auxiliary_board=aux_board,
            ),
            assessment_plan=[
                AssessmentCriterion(
                    criterion=f"{request.topic}에서 교구 조작과 시각 표상을 연결해 설명할 수 있는가?",
                    levels=AssessmentLevels(
                        excellent="시침 경계나 반복 마디 원리를 친구에게 구체적 조작으로 정확히 설명한다.",
                        proficient="5분 색띠·마디 묶기 안내를 활용하여 과제를 바르게 해결한다.",
                        needs_support="시각적 스캐폴딩(색띠/마디)과 교사의 단계적 발문 도움이 필요하다.",
                    ),
                    feedback_by_level=AssessmentLevels(
                        excellent="새로운 변형 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                        proficient="디지털 시각 가림 모드로 다양한 예시를 스스로 확인하게 격려한다.",
                        needs_support="p5.js 5분 색띠를 켠 상태에서 긴바늘 5칸씩 짚어보며 함께 재확인한다.",
                    ),
                    timing_and_method="배움 펼치기 / 관찰평가 및 짝 설명 평가",
                )
            ],
        )


def build_slide_deck(request: LessonRequest, plan: LessonPlanSchema) -> SlideDeckSchema:
    """Create synchronized SlideDeckSchema embedding p5.js clock & pattern manipulatives."""
    is_pattern = _is_pattern_topic(request)
    slides: list[Slide] = [
        Slide(
            slide_number=1,
            phase="배움 열기",
            title=f"{plan.topic}",
            teacher_script=plan.phases[0].activities[0].teacher_prompts[0],
            bullet_points=[
                f"단원: {plan.unit} ({plan.lesson_number})",
                f"핵심 아이디어: {plan.core_idea}",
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
                    interactive_mode="explore",
                )
            ),
        ),
        Slide(
            slide_number=2,
            phase="배움 펼치기",
            title="활동 1: 직접 조작하며 원리 찾기 (작동적 → 영상적)",
            teacher_script=plan.phases[1].activities[0].teacher_prompts[0],
            bullet_points=[
                "교구를 직접 움직이며 규칙과 관계 관찰하기",
                "5분 색띠 / 마디 묶기로 눈으로 확인하기",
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
                    hidden_indices=[5],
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
            title="활동 2: 헷갈리는 오개념 잡기 & 미션 도전",
            teacher_script=plan.phases[1].activities[-1].teacher_prompts[0],
            bullet_points=[
                f"집중 포인트: {request.focus_misconception}",
                "조작 후 디지털 시각 / 선택지 버튼으로 스스로 검증하기",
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
            title="오늘 배움 정리 & 생활 속 연결",
            teacher_script=plan.phases[2].activities[0].teacher_prompts[0],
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


class LessonHarness:
    """Orchestrates Planner -> FT-RAG -> Generator -> FT-Critic Refinement -> p5.js Slides."""

    def __init__(
        self,
        retriever: EduRetriever,
        critic: PedagogicalCritic,
        draft_generator: DraftGeneratorProtocol | None = None,
        max_iterations: int = 3,
    ) -> None:
        self.retriever = retriever
        self.critic = critic
        self.max_iterations = max_iterations

        if draft_generator is not None:
            self.generator: DraftGeneratorProtocol = draft_generator
        else:
            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            self.generator = (
                OpenAICompatibleDraftGenerator(api_key=api_key)
                if api_key
                else GroundedPedagogicalSynthesizer(simulate_imperfect_draft=True)
            )

    def run(self, request: LessonRequest) -> HarnessResult:
        """Execute full Critic-Guided Refinement loop and compile lesson plan + p5 slides."""
        query = (
            f"초등 {request.grade}학년 {request.unit} {request.topic} "
            f"{request.focus_misconception} 구체적 조작기 브루너 EIS 배움중심수업안"
        )
        retrieved = self.retriever.retrieve(query, top_k=6)
        retrieved_ids = [r.chunk.id for r in retrieved]

        trace: list[HarnessTraceStep] = []
        plan = self.generator.generate_draft(request, retrieved)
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
            plan = self.generator.refine_draft(request, plan, retrieved, evaluation.feedback)
            evaluation = self.critic.evaluate(plan)
            trace.append(
                HarnessTraceStep(
                    iteration=iteration,
                    action="critic_refine",
                    retrieved_ids=retrieved_ids,
                    critic_eval=evaluation,
                )
            )

        deck = build_slide_deck(request, plan)
        slides_html = render_slide_deck_html(deck)
        lesson_md = format_lesson_plan_markdown(plan)

        return HarnessResult(
            lesson_plan=plan,
            slide_deck=deck,
            retrieved_chunks=retrieved,
            critic_evaluation=evaluation,
            trace=trace,
            lesson_plan_markdown=lesson_md,
            slides_html=slides_html,
        )
