"""Draft and Critic-guided refinement generators producing HWP-strict lesson plans."""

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
    """Optional live LLM generator (OpenAI / Mac mini MLX / Ollama compatible)."""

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
        ctx = "\n".join(f"- [{r.chunk.source} | {r.chunk.citation}] {r.chunk.text}" for r in retrieved)
        schema_json = json.dumps(LessonPlanSchema.model_json_schema(), ensure_ascii=False)
        sys_p = (
            "초등 1~2학년 수학과 배움중심수업안 설계 전문가다. 피아제 구체적 조작기, 브루너 EIS, "
            "HWP 메모 규칙(핵심 아이디어 평서문, 총 40분, 저학년 발문 17~18개, 예상 반응 2개 이상, "
            "유의점 1:1 매칭, 판서 3등분, 배움 확인 우수·수행·노력)을 엄격히 지키고 JSON만 반환하라."
        )
        usr_p = f"요청: {request.model_dump()}\n설계 개요: {outline}\n참고 근거:\n{ctx}\nJSON 스키마:\n{schema_json}"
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
        sys_p = "Critic 피드백과 HWP 규칙을 100% 반영해 LessonPlanSchema JSON을 수정하라."
        usr_p = f"기존 수업안:\n{draft.model_dump_json()}\n\n피드백:\n{list(feedback)}\n\n추가 근거:\n{ctx}"
        return self._call_llm(sys_p, usr_p)


class GroundedPedagogicalSynthesizer:
    """RAG-grounded synthesizer that enforces HWP memo rules (17~18 prompts, 활동1~3 alignment)."""

    def __init__(self, simulate_imperfect_draft: bool = True) -> None:
        self.simulate_imperfect_draft = simulate_imperfect_draft

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        stds = [
            r.chunk.text
            for r in retrieved
            if r.chunk.category in {"curriculum", "aihub_71855"}
        ][:2] or ["[2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다."]
        draft = self._build_initial_draft(request, outline, stds)
        if not self.simulate_imperfect_draft:
            return self.refine_draft(request, outline, draft, retrieved, ["초기 고도화"])
        return draft

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        """Mutate existing draft to satisfy all HWP memo rules (17 prompts, 활동1~3, EIS)."""
        updated = draft.model_copy(deep=True)
        sources = ", ".join(dict.fromkeys(r.chunk.source for r in retrieved[:4]))
        is_pattern = outline.is_pattern_focus

        updated.target_class = f"제{request.grade}학년 1반 (남 11, 여 12, 계 23명)"
        updated.classroom = f"{request.grade}학년 1반 교실"
        updated.core_idea = (
            "생활 속 물체와 수·시각 배열에서 반복 마디와 변화 규칙을 찾아 다양한 방법으로 표현한다."
            if is_pattern
            else "시계의 짧은바늘과 긴바늘의 1:12 연동 원리를 이해하여 몇 시 몇 분을 정확히 읽고 생활에 활용한다."
        )
        updated.teacher_intent = (
            f"피아제 구체적 조작기 아동의 발달 특성과 브루너의 EIS 이론({sources})을 바탕으로 "
            f"'{outline.enactive_goal}'(작동적)에서 '{outline.iconic_goal}'(영상적)을 거쳐 "
            f"'{outline.symbolic_goal}'(상징적)으로 연결하도록 설계하였다. "
            f"특히 '{request.focus_misconception}'을 교구 직접 조작과 짝 발문을 통해 학생 스스로 교정하도록 구성하였다."
        )

        widget_3d = "p5.js 3D 입체 교구(WEBGL)"
        widget_2d = "p5.js 패턴 블록 위젯" if is_pattern else "p5.js 기어 연동 모형시계 (5분 색띠)"

        # 배움 열기 (5분, 발문 3개)
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        "아침 등교 시간과 급식 시간 사진 속 시계·무늬에서 무엇을 발견할 수 있나요?",
                        "우리가 일상에서 자주 헷갈리는 시각이나 배열 규칙에는 어떤 것이 있을까요?",
                        "오늘 배움 순서(활동 1 입체 조작 → 활동 2 색띠·마디 탐구 → 활동 3 미션 해결)를 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        "교실 앞 시계 바늘이 움직이는 모습이 보입니다.",
                        "긴바늘이 12 근처에 있을 때 몇 시인지 헷갈린 적이 있습니다.",
                    ],
                    materials=["생활 속 사진 자료", widget_2d],
                    teaching_notes=[
                        "프로이덴탈 RME에 따라 학생의 실제 생활 경험과 연결해 자연스럽게 호기심을 유발한다.",
                        "학습 흐름을 미리 안내해 활동 1~3의 목표를 예상하도록 돕는다.",
                    ],
                )
            ],
        )

        # 배움 펼치기 (30분, 활동1=4, 활동2=4, 활동3=3 -> 11개 발문)
        if is_pattern:
            act1 = LearningActivity(
                core_content="활동 1. 3D 입체 블록으로 반복 마디 탐색하기",
                teacher_prompts=[
                    "3D 입체 패턴 블록을 돌리며 어떤 색과 모양이 차례대로 나오는지 살펴봅시다.",
                    "처음부터 차례로 보았을 때 똑같이 되풀이되는 기본 묶음(마디)은 어디까지인가요?",
                    "규칙이 이어지는 정례 배열과 규칙이 중간에 깨진 비례 배열의 차이는 무엇인가요?",
                    "왜 그 부분이 마디가 된다고 생각했는지 친구에게 손으로 짚어 설명해 봅시다.",
                ],
                expected_student_responses=[
                    "빨간 원과 파란 네모가 계속 번갈아 나옵니다.",
                    "세 개씩 묶어 보니 같은 순서가 반복됩니다.",
                ],
                materials=[widget_3d, "실물 패턴 블록"],
                teaching_notes=[
                    "반 힐레 제1~2수준에 맞게 용어 정의보다 직관적 묶기와 말로 설명하기를 우선한다.",
                    "정례와 비례를 대비하여 규칙의 핵심 속성을 스스로 추상화하도록 유도한다.",
                ],
            )
            act2 = LearningActivity(
                core_content="활동 2. 색·모양 배열 규칙 찾고 빈칸 예측하기",
                teacher_prompts=[
                    "2D 패턴 블록 캔버스에서 반복 마디를 먼저 찾은 뒤 빈칸에 올 블록을 골라 봅시다.",
                    "빈칸이 두 개일 때 첫 번째 빈칸과 두 번째 빈칸의 모양은 어떻게 정해지나요?",
                    "만약 빨강·노랑·파랑 3개 마디라면 6번째 자리는 어떤 모양이 올까요?",
                    "모양과 색이 아닌 숫자의 규칙(2씩 커지기)으로도 바꾸어 표현해 봅시다.",
                ],
                expected_student_responses=[
                    "반복 마디의 두 번째 순서이므로 파란 네모가 들어갑니다.",
                    "3개씩 반복되므로 6번째는 마디의 마지막인 파란 네모입니다.",
                ],
                materials=[widget_2d, "활동지"],
                teaching_notes=[
                    "딘즈의 지각적 다양성 원리에 따라 모양·색·수 표상을 다양하게 연결한다.",
                    "단순 정답 맞히기보다 '왜 그 모양이 오는가'를 언어화하게 안내한다.",
                ],
            )
            act3 = LearningActivity(
                core_content="활동 3. 시각 규칙 확장 및 나만의 규칙 만들기",
                teacher_prompts=[
                    "1시 0분, 1시 15분, 1시 30분으로 15분씩 커지는 시계 배열 다음에는 몇 시 몇 분이 올까요?",
                    "짝과 함께 나만의 규칙 배열을 만들고 빈칸 문제를 서로 맞혀 봅시다.",
                    "친구가 만든 규칙에서 반복 마디와 변화량을 찾아 발표해 봅시다.",
                ],
                expected_student_responses=[
                    "15분씩 커지므로 1시 45분 다음에는 2시 0분이 됩니다.",
                    "모양 두 개가 번갈아 나오는 규칙을 만들었습니다.",
                ],
                materials=[widget_2d, "짝 미션 카드"],
                teaching_notes=[
                    "비고츠키 ZPD 스캐폴딩을 위해 짝 토의로 서로의 규칙 오류를 점검한다."
                ],
            )
        else:
            act1 = LearningActivity(
                core_content="활동 1. 3D 입체 기어 시계로 바늘 관계 탐색하기",
                teacher_prompts=[
                    "3D 입체 모형시계를 돌려보며 짧은바늘과 긴바늘의 톱니바퀴 연결을 관찰해 봅시다.",
                    "긴바늘이 12에서 출발해 한 바퀴(60분) 돌 때 짧은바늘은 얼마나 움직이나요?",
                    "시침과 분침이 서로 연결되어 함께 움직이는 까닭은 무엇일까요?",
                    "1학년 때 배운 정각과 30분을 모형시계 버튼으로 만들어 확인해 봅시다.",
                ],
                expected_student_responses=[
                    "긴바늘이 한 바퀴 돌면 짧은바늘이 다음 숫자로 한 칸 움직입니다.",
                    "긴바늘이 6에 오면 짧은바늘이 두 숫자 한가운데에 있습니다.",
                ],
                materials=[widget_3d, "실물 기어 모형시계"],
                teaching_notes=[
                    "피아제 구체적 조작기 아동이 3D 기어비를 직접 돌리며 가역적 관계를 발견하도록 기다린다.",
                    "스켐프의 관계적 이해를 위해 공식 암기 없이 바늘 움직임을 먼저 관찰하게 한다.",
                ],
            )
            act2 = LearningActivity(
                core_content="활동 2. 5분 색띠로 몇 시 몇 분 읽고 나타내기",
                teacher_prompts=[
                    "5분 색띠를 켜고 숫자 12에서 1까지 작은 눈금이 몇 칸인지 손가락으로 짚어 세어 봅시다.",
                    "긴바늘이 숫자 4를 가리킬 때 '2시 4분'이 아니라 '2시 20분'인 이유는 무엇인가요?",
                    "5씩 뛰어 세어 보며 5, 10, 15, 20, ..., 55분 위치를 색띠와 연결해 봅시다.",
                    "주어진 시각(3시 15분)을 모형시계 바늘을 드래그해 바르게 나타내 봅시다.",
                ],
                expected_student_responses=[
                    "큰 눈금 한 칸 사이에 작은 눈금이 5칸씩 있습니다.",
                    "숫자 4까지 작은 눈금이 20칸이므로 2시 20분입니다.",
                ],
                materials=[widget_2d, "5분 색띠 보조판"],
                teaching_notes=[
                    "브루너 EIS에 따라 작동적 조작 뒤 5분 색띠(영상적 표상)로 자연스럽게 전환한다.",
                    "숫자에 5를 곱하는 기계적 암기를 지양하고 5씩 묶어 세기 원리를 짚어준다.",
                ],
            )
            act3 = LearningActivity(
                core_content="활동 3. 시침 경계 오개념(2시 55분) 타파 미션",
                teacher_prompts=[
                    "모형시계를 2시 0분에서 2시 55분까지 돌렸을 때 짧은바늘이 3 근처에 있어도 왜 아직 3시가 아닐까요?",
                    "디지털 시각 가림막을 켠 채 짝에게 55분 근처 시각 문제를 내고 맞혀 봅시다.",
                    "자신이 읽은 시각이 맞는지 '시각 보기' 버튼으로 확인하고 까닭을 설명해 봅시다.",
                ],
                expected_student_responses=[
                    "짧은바늘이 아직 숫자 3을 지나지 않았고 긴바늘도 12에 닿지 않았기 때문입니다.",
                    "3시 55분이 아니라 2시 55분입니다.",
                ],
                materials=[widget_2d, "짝 활동 미션 카드"],
                teaching_notes=[
                    "시침 경계 오류(2시 55분 vs 3시 55분)를 학생 스스로 조작·반증해 깨닫도록 지도한다."
                ],
            )

        updated.phases[1] = LessonPhase(
            phase_name="배움 펼치기",
            minutes=30,
            activities=[act1, act2, act3],
        )

        # 배움 나누기 (5분, 발문 3개 -> 총 3 + 11 + 3 = 17개 발문!)
        updated.phases[2] = LessonPhase(
            phase_name="배움 나누기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="생활과 관련짓기, 배움 성찰 및 차시 예고하기",
                    teacher_prompts=[
                        "오늘 배운 내용을 우리 집이나 학교 일과표에서 어떻게 활용할 수 있을까요?",
                        "활동 중 가장 잘 해결된 점과 헷갈렸던 점을 성찰 일지에 적어 발표해 봅시다.",
                        "다음 시간에는 생활 속 시간 계획표와 여러 가지 규칙 만들기를 탐구해 볼까요?",
                    ],
                    expected_student_responses=[
                        "하교 시간과 학원 시간을 아날로그 시계로 스스로 읽을 수 있습니다.",
                        "처음엔 55분이 헷갈렸지만 짧은바늘 위치를 보고 정확히 읽게 되었습니다.",
                    ],
                    materials=["배움 성찰 일지"],
                    teaching_notes=[
                        "HWP 지침에 따라 학생의 실제 삶과 연결하고 자기 성찰 일지로 경험을 구조화하게 한다."
                    ],
                )
            ],
        )

        updated.board_plan = BoardPlan(
            topic_and_order=f"{request.unit} / {request.topic} (활동 1~3)",
            core_board=(
                "반복 마디 묶기 → 빈칸 예측 → 시각·나만의 규칙 만들기"
                if is_pattern
                else "긴바늘 1바퀴(60분) = 짧은바늘 1칸(1시간) | 시침 경계: 지나기 전 숫자 읽기"
            ),
            auxiliary_board=(
                "정례(규칙 O) vs 비례(규칙 X) | +15분 규칙"
                if is_pattern
                else "5분 색띠 뛰어세기: 5 - 10 - 15 - 20 - ... - 55"
            ),
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{request.topic}에서 교구 조작과 시각·규칙 표상을 연결해 설명할 수 있는가?",
                levels=AssessmentLevels(
                    excellent="시침 경계나 반복 마디 원리를 구체적 조작으로 친구에게 정확히 설명한다.",
                    proficient="5분 색띠·마디 묶기 안내를 활용해 과제를 바르게 해결한다.",
                    needs_support="시각적 스캐폴딩(색띠/마디)과 교사의 단계적 발문 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="변형 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="디지털 시각 가림 모드로 다양한 예시를 스스로 확인하게 한다.",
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
