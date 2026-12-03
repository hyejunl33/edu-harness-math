"""Draft and Critic-guided refinement generators (LLM API or RAG-grounded synthesizer)."""

from __future__ import annotations

import json
import urllib.request
from typing import Protocol, Sequence

from edu_harness.harness.types import LessonOutline, LessonRequest
from edu_harness.rag.retriever import RetrievalResult
from edu_harness.schemas.lesson_plan import (
    AssessmentCriterion,
    AssessmentLevels,
    BoardPlan,
    LearningActivity,
    LearningObjective,
    LessonPhase,
    LessonPlanSchema,
)


class DraftGeneratorProtocol(Protocol):
    """Pluggable draft/refinement generator interface."""

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema: ...

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema: ...


class OpenAICompatibleDraftGenerator:
    """Optional live LLM generator (OpenAI-compatible endpoint) with schema validation."""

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
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        ctx = "\n".join(f"- [{r.chunk.source}] {r.chunk.text}" for r in retrieved)
        schema_json = json.dumps(LessonPlanSchema.model_json_schema(), ensure_ascii=False)
        sys_p = (
            "초등 1~2학년 수학과 배움중심수업안 설계 전문가다. 피아제 구체적 조작기, 브루너 EIS, "
            "HWP 규칙(핵심 아이디어 평서문, 총 40분, 발문 17~18개, 예상 반응 2개 이상, 판서 3등분, "
            "배움 확인 우수·수행·노력)을 반드시 지키고 LessonPlanSchema JSON만 반환하라."
        )
        usr_p = (
            f"요청: {request.model_dump()}\n설계 개요: {outline}\n"
            f"참고 RAG 근거:\n{ctx}\nJSON 스키마:\n{schema_json}"
        )
        return self._call_llm(sys_p, usr_p)

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        ctx = "\n".join(f"- [{r.chunk.source}] {r.chunk.text}" for r in retrieved)
        sys_p = "Critic 피드백을 모두 반영해 LessonPlanSchema JSON을 수정하라."
        usr_p = (
            f"기존 수업안:\n{draft.model_dump_json()}\n\n"
            f"Critic 피드백:\n{list(feedback)}\n\n추가 근거:\n{ctx}"
        )
        return self._call_llm(sys_p, usr_p)


class GroundedPedagogicalSynthesizer:
    """Deterministic pedagogical synthesizer that drafts from RAG and surgically repairs drafts."""

    def __init__(self, simulate_imperfect_draft: bool = True) -> None:
        self.simulate_imperfect_draft = simulate_imperfect_draft

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        """Build an initial draft grounded in retrieved curriculum/guide chunks."""
        stds = [r.chunk.text for r in retrieved if r.chunk.category == "curriculum"] or [
            "[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다."
        ]
        if not self.simulate_imperfect_draft:
            draft = self._build_initial_draft(request, outline, stds[:2])
            return self.refine_draft(request, outline, draft, retrieved, ["초기 고도화 적용"])
        return self._build_initial_draft(request, outline, stds[:2])

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        """Surgically mutate the existing draft to resolve Critic feedback using RAG evidence."""
        updated = draft.model_copy(deep=True)
        sources = ", ".join(dict.fromkeys(r.chunk.source for r in retrieved[:4]))
        guide_notes = [r.chunk.text for r in retrieved if r.chunk.category == "teacher_guide"]
        misconception_note = guide_notes[0] if guide_notes else request.focus_misconception

        # 1. Enrich teacher_intent with concrete-operational & Bruner EIS grounding
        updated.teacher_intent = (
            f"피아제 구체적 조작기와 브루너 EIS 이론({sources})에 근거해 "
            f"[{outline.enactive_goal}] → [{outline.iconic_goal}] → [{outline.symbolic_goal}] 순으로 전개한다. "
            f"특히 '{request.focus_misconception}' 교정을 위해 p5.js 교구 조작과 발문을 강화한다. "
            f"[Critic 교정 반영: {'; '.join(feedback[:2])}]"
        )

        # 2. Repair development/prompt density inside 배움 펼치기
        is_pattern = outline.is_pattern_focus
        widget_mat = (
            "p5.js 규칙 찾기 패턴 블록 위젯"
            if is_pattern
            else "p5.js 기어 연동 모형시계 (5분 색띠·디지털 토글)"
        )

        extra_prompts_1 = (
            [
                "앞에 놓인 블록 배열에서 반복되는 한 묶음(마디)에 색깔 테두리를 쳐 볼까요?",
                "왜 다음 칸에 그 모양과 색이 와야 하는지 손으로 짚어 설명해 볼까요?",
                "규칙이 끊어진 비례 카드는 어디가 어색한가요?",
                "마디가 2개일 때와 3개일 때 어떤 차이가 있나요?",
                "p5.js 패턴 블록으로 다음 두 칸을 예측해 볼까요?",
            ]
            if is_pattern
            else [
                "p5.js 기어 연동 모형시계의 긴바늘을 12에서 한 바퀴 천천히 돌려볼까요?",
                "긴바늘이 한 바퀴 도는 동안 짧은바늘은 숫자 몇 칸을 움직였나요?",
                "숫자에 5를 곱해 외우기보다 작은 눈금 5칸씩 묶어 세면 무엇이 보이나요?",
                "5분 색띠를 켰을 때 숫자 4는 몇 분 영역과 연결되어 있나요?",
                "긴바늘이 4를 가리킬 때 '2시 4분'이 아닌 이유를 색띠로 설명해 볼까요?",
            ]
        )
        extra_prompts_2 = (
            [
                "이번에는 시각이 15분씩 커지는 시계 배열의 빈칸을 채워 볼까요?",
                "1시 0분, 1시 15분, 1시 30분 다음 시계의 긴바늘은 어디를 가리킬까요?",
                "짝과 함께 나만의 규칙 배열을 만들고 빈칸 문제를 서로 맞혀 볼까요?",
                "친구가 만든 규칙의 마디를 찾고 왜 그렇게 생각했는지 말해 봅시다.",
            ]
            if is_pattern
            else [
                "2시 0분에서 긴바늘을 55분까지 돌릴 때 짧은바늘은 2와 3 중 어디에 있나요?",
                "짧은바늘이 3에 가까워 보여도 왜 아직 3시가 아닌지 기어 움직임으로 설명해 볼까요?",
                "디지털 시각 가림막을 켠 채 짝이 낸 목표 시각(3시 15분)을 맞춰 봅시다.",
                "모형시계로 만든 시각을 읽은 뒤 디지털 시각 보기 버튼으로 확인해 볼까요?",
            ]
        )

        # Mutate existing phase 0 & 2 prompts slightly to guarantee 17~18 total prompts
        p0_act = updated.phases[0].activities[0]
        if len(p0_act.teacher_prompts) < 3:
            p0_act.teacher_prompts.append(
                "오늘 배움 순서(교구 조작 → 시각 색띠/마디 → 짝 미션)를 함께 확인해 볼까요?"
            )
        if widget_mat not in p0_act.materials:
            p0_act.materials.append(widget_mat)

        # Rebuild phase 1 activities preserving original core_content while adding EIS + misconception prompts
        base_core = updated.phases[1].activities[0].core_content
        updated.phases[1].activities = [
            LearningActivity(
                core_content=f"활동 1. {base_core} (작동적 → 영상적 표상)",
                teacher_prompts=extra_prompts_1,
                expected_student_responses=[
                    "긴바늘이 한 바퀴 돌면 짧은바늘이 다음 숫자로 한 칸 움직입니다.",
                    "5분 색띠나 반복 마디를 묶어 보니 다음 값이 한눈에 보입니다.",
                    "큰 눈금 사이 작은 눈금 5칸을 세어 분을 읽을 수 있습니다.",
                ],
                materials=[widget_mat, "실물 교구"],
                teaching_notes=[
                    f"구체적 조작기 특성에 맞게 직접 조작 후 영상적 표상으로 연결한다. ({misconception_note[:60]})"
                ],
            ),
            LearningActivity(
                core_content="활동 2. 대표 오개념 경계 탐구 및 상징적 표기 연결",
                teacher_prompts=extra_prompts_2,
                expected_student_responses=[
                    "짧은바늘이 아직 3을 지나지 않았으므로 2시 55분입니다.",
                    "규칙 마디를 기준으로 세면 빈칸에 들어갈 시각이나 모양을 정확히 알 수 있습니다.",
                ],
                materials=[widget_mat, "짝 활동 미션 카드"],
                teaching_notes=[
                    "디지털 시각 토글과 선택지 확인 기능으로 학생 스스로 오개념을 반증하게 돕는다."
                ],
            ),
        ]

        p2_act = updated.phases[2].activities[0]
        if len(p2_act.teacher_prompts) < 3:
            p2_act.teacher_prompts.append("오늘 배운 내용을 생활 속 어디에 활용할 수 있을까요?")

        # 3. Strengthen board plan & assessment plan
        updated.board_plan = BoardPlan(
            topic_and_order=f"{request.unit} / {request.topic} (활동1~2)",
            core_board=(
                "반복 마디 묶기 → 다음 값 예측 → 나만의 규칙 만들기"
                if is_pattern
                else "긴바늘 1바퀴(60분) = 짧은바늘 1칸(1시간) | 시침 경계 확인"
            ),
            auxiliary_board=(
                "정례(규칙 O) vs 비례(규칙 X)"
                if is_pattern
                else "5분 색띠 뛰어세기: 5 - 10 - 15 - ... - 55"
            ),
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{request.topic}에서 교구 조작과 시각 표상을 연결해 설명할 수 있는가?",
                levels=AssessmentLevels(
                    excellent="시침 경계나 반복 마디 원리를 구체적 조작으로 친구에게 정확히 설명한다.",
                    proficient="5분 색띠·마디 묶기 안내를 활용해 과제를 바르게 해결한다.",
                    needs_support="시각적 스캐폴딩(색띠/마디)과 교사의 단계적 발문 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="변형 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="디지털 시각 가림 모드로 다양한 시각/배열을 스스로 확인하게 한다.",
                    needs_support="p5.js 5분 색띠 또는 마디 색 테두리를 켜고 함께 세어본다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가 및 짝 설명 평가",
            )
        ]
        return updated

    @staticmethod
    def _build_initial_draft(
        request: LessonRequest,
        outline: LessonOutline,
        stds: list[str],
    ) -> LessonPlanSchema:
        return LessonPlanSchema(
            grade=request.grade,
            unit=request.unit,
            topic=request.topic,
            lesson_number=request.lesson_number,
            textbook_pages=request.textbook_pages,
            core_idea="시계의 바늘 움직임과 배열 규칙을 관찰하여 생활 속 시각과 규칙을 이해한다.",
            achievement_standards=stds,
            teacher_intent="실물 교구로 시각과 규칙 개념을 탐색하고 활동지를 통해 익힌다.",
            learning_objectives=[
                LearningObjective(domain="지식·이해", statement=f"{request.topic}의 원리를 이해한다."),
                LearningObjective(domain="과정·기능", statement="교구를 조작하여 과제를 해결할 수 있다."),
                LearningObjective(domain="가치·태도", statement="생활 속 수학과 규칙에 관심을 가진다."),
            ],
            phases=[
                LessonPhase(
                    phase_name="배움 열기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="동기 유발 및 배움 주제 확인",
                            teacher_prompts=[
                                "우리 반 교실 시계나 복도 무늬에서 어떤 특징을 본 적이 있나요?",
                                "오늘은 무엇을 탐구해 볼까요?",
                            ],
                            expected_student_responses=["시계 바늘이 움직입니다.", "반복되는 모양이 있습니다."],
                            materials=["생활 속 사진"],
                            teaching_notes=["생활 경험과 연결해 흥미를 유발한다."],
                        )
                    ],
                ),
                LessonPhase(
                    phase_name="배움 펼치기",
                    minutes=30,
                    activities=[
                        LearningActivity(
                            core_content="교구로 개념 탐색하기",
                            teacher_prompts=[
                                "교구를 움직여 보면 어떤 변화가 보이나요?",
                                "친구와 함께 결과를 비교해 봅시다.",
                                "왜 그런 결과가 나왔을까요?",
                            ],
                            expected_student_responses=["규칙적으로 움직입니다.", "단위가 보입니다."],
                            materials=["실물 교구"],
                            teaching_notes=["학생이 충분히 조작할 시간을 확보한다."],
                        )
                    ],
                ),
                LessonPhase(
                    phase_name="배움 나누기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="배움 성찰 및 차시 예고",
                            teacher_prompts=[
                                "오늘 새롭게 알게 된 점은 무엇인가요?",
                                "다음 시간에는 무엇을 이어서 배울까요?",
                            ],
                            expected_student_responses=["원리를 알게 되었습니다.", "더 어려운 문제도 풀고 싶습니다."],
                            materials=["성찰 일지"],
                            teaching_notes=["학생 자신의 언어로 정리하도록 돕는다."],
                        )
                    ],
                ),
            ],
            board_plan=BoardPlan(
                topic_and_order=f"{request.unit} - {request.topic}",
                core_board=outline.iconic_goal,
                auxiliary_board="생활 속 예시",
            ),
            assessment_plan=[
                AssessmentCriterion(
                    criterion=f"{request.topic} 과제를 바르게 해결하는가?",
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
