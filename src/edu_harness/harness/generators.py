"""Draft and Critic-guided refinement generators producing HWP-strict lesson plans for any subject."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path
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
        ctx = "\n".join(
            f"- [{r.chunk.subject} | {r.chunk.source} | {r.chunk.citation}] {r.chunk.text}"
            for r in retrieved
        )
        schema_json = json.dumps(LessonPlanSchema.model_json_schema(), ensure_ascii=False)
        sys_p = (
            "초등 1~6학년 전 교과 배움중심수업안 설계 전문가다. RAG로 검색된 2022 개정 교육과정 성취기준과 "
            "초등 교수학습이론(구체적 조작·EIS 표상 전환·탐구/토의), HWP 메모 규칙(핵심 아이디어 평서문, "
            "총 40분, 발문 17~18개, 예상 반응 2개 이상, 유의점 1:1 매칭, 판서 3등분, 배움 확인 우수·수행·노력)을 "
            "엄격히 지키고 JSON만 반환하라."
        )
        usr_p = (
            f"교사 자연어 요청: {outline.raw_prompt or request.model_dump()}\n"
            f"자동 해석 교육과정 개요: {outline}\n참고 근거(RAG):\n{ctx}\nJSON 스키마:\n{schema_json}"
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
        ctx = "\n".join(f"- [{r.chunk.subject} | {r.chunk.source}] {r.chunk.text}" for r in retrieved)
        sys_p = "Critic 피드백과 HWP 규칙을 100% 반영해 LessonPlanSchema JSON을 수정하라."
        usr_p = f"기존 수업안:\n{draft.model_dump_json()}\n\n피드백:\n{list(feedback)}\n\n추가 근거:\n{ctx}"
        return self._call_llm(sys_p, usr_p)


class OpenCodeGoDraftGenerator:
    """Live LLM generator invoking local OpenCode Go CLI (e.g. opencode-go/deepseek-v4.1-flash).

    Zero local GPU/RAM overhead on the dev laptop; parses strict LessonPlanSchema JSON with
    automatic GroundedPedagogicalSynthesizer fallback if CLI output is malformed or times out.
    """

    def __init__(
        self,
        model: str = "opencode-go/deepseek-v4.1-flash",
        opencode_bin: str | None = None,
        timeout: int = 60,
    ) -> None:
        self.model = model
        self.timeout = timeout
        self.opencode_bin = opencode_bin or self._find_bin()
        self._fallback = GroundedPedagogicalSynthesizer(simulate_imperfect_draft=False)

    @staticmethod
    def _find_bin() -> str:
        found = shutil.which("opencode")
        if found:
            return found
        candidate = Path.home() / ".opencode" / "bin" / "opencode"
        return str(candidate)

    def _invoke_opencode(self, prompt: str) -> LessonPlanSchema:
        res = subprocess.run(
            [self.opencode_bin, "run", "-m", self.model, prompt],
            capture_output=True,
            text=True,
            timeout=self.timeout,
        )
        if res.returncode != 0:
            raise RuntimeError(f"opencode exit {res.returncode}: {res.stderr[:240]}")
        match = re.search(r"\{[\s\S]*\}", res.stdout)
        if not match:
            raise ValueError(f"No JSON found in opencode output: {res.stdout[:240]}")
        return LessonPlanSchema.model_validate_json(match.group(0))

    @staticmethod
    def _json_template_hint(outline: LessonOutline) -> str:
        return json.dumps(
            {
                "plan_type": "약안",
                "subject": outline.resolved_subject,
                "grade": outline.resolved_grade,
                "unit": outline.resolved_unit,
                "topic": outline.resolved_topic,
                "lesson_number": outline.resolved_lesson_number,
                "textbook_pages": outline.resolved_textbook_pages,
                "core_idea": "평서문(~한다/~된다, '수 있다' 절대 금지)",
                "achievement_standards": ["[성취기준코드] ..."],
                "teacher_intent": "구체적 조작기·EIS·RAG 근거 반영 수업자 의도(40자 이상)",
                "learning_objectives": [
                    {"domain": "지식·이해", "statement": "..."},
                    {"domain": "과정·기능", "statement": "..."},
                    {"domain": "가치·태도", "statement": "..."},
                ],
                "phases": [
                    {
                        "phase_name": "배움 열기",
                        "minutes": 5,
                        "activities": [
                            {
                                "core_content": "...",
                                "teacher_prompts": ["발문1", "발문2", "발문3"],
                                "expected_student_responses": ["반응1.", "반응2."],
                                "materials": ["p5.js 교구"],
                                "teaching_notes": ["유의점1", "유의점2"],
                            }
                        ],
                    },
                    {
                        "phase_name": "배움 펼치기",
                        "minutes": 30,
                        "activities": [
                            {"core_content": "활동 1...", "teacher_prompts": ["발문4개"], "expected_student_responses": ["2개+"], "materials": ["p5.js 3D 교구"], "teaching_notes": ["2개+"]},
                            {"core_content": "활동 2...", "teacher_prompts": ["발문4개"], "expected_student_responses": ["2개+"], "materials": ["p5.js 2D 교구"], "teaching_notes": ["2개+"]},
                            {"core_content": "활동 3...", "teacher_prompts": ["발문3개"], "expected_student_responses": ["2개+"], "materials": ["미션 카드"], "teaching_notes": ["1개+"]},
                        ],
                    },
                    {
                        "phase_name": "배움 나누기",
                        "minutes": 5,
                        "activities": [
                            {"core_content": "정리·성찰", "teacher_prompts": ["발문3개"], "expected_student_responses": ["2개+"], "materials": ["성찰 일지"], "teaching_notes": ["1개+"]},
                        ],
                    },
                ],
                "board_plan": {
                    "topic_and_order": "...",
                    "core_board": "...",
                    "auxiliary_board": "...",
                },
                "assessment_plan": [
                    {
                        "criterion": "...",
                        "levels": {"excellent": "...", "proficient": "...", "needs_support": "..."},
                        "feedback_by_level": {"excellent": "...", "proficient": "...", "needs_support": "..."},
                        "timing_and_method": "배움 펼치기 / 관찰평가",
                    }
                ],
            },
            ensure_ascii=False,
        )

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        ctx = "\n".join(
            f"- [{r.chunk.subject} | {r.chunk.source} | {r.chunk.trust_tier}] {r.chunk.text[:260]}"
            for r in retrieved[:5]
        )
        prompt = (
            "너는 한국 초등 1~6학년 배움중심수업안 전문 설계자다. 다른 설명이나 마크다운 코드펜스 없이 순수 JSON 객체 하나만 출력하라.\n"
            "필수 HWP 메모 규칙:\n"
            "1) core_idea는 '~한다/~된다' 평서문 ('수 있다' 문자열 절대 포함 금지)\n"
            "2) 총 수업시간 정확히 40분: 배움 열기(5분, 발문 3개) + 배움 펼치기(30분, 활동1 발문 4개·활동2 발문 4개·활동3 발문 3개) + 배움 나누기(5분, 발문 3개) = 총 교사 발문 정확히 17개\n"
            "3) 모든 활동에 expected_student_responses 2개 이상, teaching_notes 2개 이상(발문 4개 활동), p5.js 교구 조작·시각화·오개념 교정 반영\n"
            "4) learning_objectives에 지식·이해, 과정·기능, 가치·태도 3영역 모두 포함\n\n"
            f"교사 자연어 요청: {outline.raw_prompt or outline.resolved_topic}\n"
            f"자동 해석 교과/학년/단원/주제: {outline.resolved_subject} / 초등 {outline.resolved_grade}학년 / {outline.resolved_unit} / {outline.resolved_topic}\n"
            f"성취기준 코드: {outline.matched_standard_code or '2022 개정 교육과정'}\n"
            f"집중 오개념: {outline.resolved_misconception}\n\n"
            f"RAG 검색 근거:\n{ctx}\n\n"
            f"출력 JSON 구조:\n{self._json_template_hint(outline)}"
        )
        try:
            return self._invoke_opencode(prompt)
        except Exception:
            return self._fallback.generate_draft(request, outline, retrieved)

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        prompt = (
            "아래 초등 배움중심수업안 JSON을 Critic 피드백에 따라 교정해 순수 JSON 객체 하나만 출력하라.\n"
            "반드시 총 40분(5+30+5), 총 교사 발문 17~18개(배움열기3 + 활동1:4 + 활동2:4 + 활동3:3 + 배움나누기3), "
            "core_idea 평서문('수 있다' 금지), 모든 활동에 p5.js/조작/관찰/분류 및 유의점 2개 이상을 만족시켜라.\n\n"
            f"Critic 피드백: {list(feedback)}\n\n"
            f"기존 JSON:\n{draft.model_dump_json()}"
        )
        try:
            refined = self._invoke_opencode(prompt)
            if refined.audit_rules().passed:
                return refined
            return self._fallback.refine_draft(request, outline, refined, retrieved, feedback)
        except Exception:
            return self._fallback.refine_draft(request, outline, draft, retrieved, feedback)


class GroundedPedagogicalSynthesizer:
    """RAG-grounded synthesizer enforcing HWP memo rules (17~18 prompts, 활동1~3) for any subject."""

    def __init__(self, simulate_imperfect_draft: bool = True) -> None:
        self.simulate_imperfect_draft = simulate_imperfect_draft

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        subj = outline.resolved_subject
        # Prefer curriculum & AI-Hub chunks matching resolved subject
        subj_stds = [
            r.chunk.text
            for r in retrieved
            if r.chunk.category in {"curriculum", "aihub_71855"}
            and r.chunk.subject == subj
        ][:2]
        if not subj_stds:
            subj_stds = [
                r.chunk.text
                for r in retrieved
                if r.chunk.category in {"curriculum", "aihub_71855"}
            ][:2]
        if not subj_stds:
            subj_stds = [
                f"[2022 개정 {outline.resolved_grade}학년 {subj}] {outline.resolved_unit}의 핵심 원리를 탐구하고 생활 속 문제 해결에 적용할 수 있다."
            ]

        draft = self._build_initial_draft(outline, subj_stds)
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
        """Mutate existing draft to satisfy all HWP memo rules (17 prompts, 활동1~3, EIS/inquiry)."""
        updated = draft.model_copy(deep=True)
        sources = ", ".join(dict.fromkeys(r.chunk.source for r in retrieved[:4]))
        mode = outline.widget_mode
        subj = outline.resolved_subject
        grade = outline.resolved_grade
        unit = outline.resolved_unit
        topic = outline.resolved_topic
        miscon = outline.resolved_misconception

        updated.subject = subj
        updated.grade = grade
        updated.unit = unit
        updated.topic = topic
        updated.lesson_number = outline.resolved_lesson_number
        updated.textbook_pages = outline.resolved_textbook_pages
        updated.target_class = f"제{grade}학년 1반 (남 11, 여 12, 계 23명)"
        updated.classroom = f"{grade}학년 1반 교실"

        if mode == "pattern":
            updated.core_idea = (
                "생활 속 물체와 수·시각 배열에서 반복 마디와 변화 규칙을 찾아 다양한 방법으로 표현한다."
            )
        elif mode == "clock":
            updated.core_idea = (
                "시계의 짧은바늘과 긴바늘의 1:12 연동 원리를 이해하여 몇 시 몇 분을 정확히 읽고 생활에 활용한다."
            )
        else:
            updated.core_idea = (
                f"{subj}과 '{unit}' 단원의 핵심 개념을 구체적 조작·시각화·토의 활동으로 탐구하여 생활 속 문제 해결과 성찰로 연결한다."
            )

        updated.teacher_intent = (
            f"2022 개정 {subj}과 교육과정과 검증된 교육론 근거({sources})를 바탕으로 "
            f"'{outline.enactive_goal}'(작동적·구체 탐색)에서 '{outline.iconic_goal}'(영상적 시각화)을 거쳐 "
            f"'{outline.symbolic_goal}'(상징적 구조화)으로 자연스럽게 연결하도록 설계하였다. "
            f"특히 '{miscon}'을 학생의 직접 조작·분류·짝 발문을 통해 스스로 발견하고 교정하도록 구성하였다."
        )

        if mode == "pattern":
            self._populate_pattern_phases(updated, outline)
        elif mode == "clock":
            self._populate_clock_phases(updated, outline)
        else:
            self._populate_universal_phases(updated, outline, retrieved)

        return updated

    @staticmethod
    def _populate_pattern_phases(updated: LessonPlanSchema, outline: LessonOutline) -> None:
        widget_3d = "p5.js 3D 입체 교구(WEBGL)"
        widget_2d = "p5.js 패턴 블록 위젯"
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        "교실 바닥 타일이나 옷 무늬에서 어떤 반복되는 특징을 발견할 수 있나요?",
                        "우리가 일상에서 자주 보는 배열 규칙에는 어떤 것이 있을까요?",
                        "오늘 배움 순서(활동 1 입체 조작 → 활동 2 마디 탐구 → 활동 3 미션 해결)를 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        "같은 모양과 색깔이 차례대로 반복되는 모습이 보입니다.",
                        "다음에 어떤 무늬가 올지 미리 예상해 본 적이 있습니다.",
                    ],
                    materials=["생활 속 사진 자료", widget_2d],
                    teaching_notes=[
                        "현실 맥락 기반 도입으로 학생의 실제 생활 경험과 자연스럽게 연결한다.",
                        "학습 흐름을 미리 안내해 활동 1~3의 목표를 예상하도록 돕는다.",
                    ],
                )
            ],
        )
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
                "용어 정의보다 직관적 묶기와 말로 설명하기를 우선한다.",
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
                "지각적 다양성 원리에 따라 모양·색·수 표상을 다양하게 연결한다.",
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
            teaching_notes=["짝 토의로 서로의 규칙 오류를 점검하도록 ZPD 스캐폴딩을 제공한다."],
        )
        updated.phases[1] = LessonPhase(phase_name="배움 펼치기", minutes=30, activities=[act1, act2, act3])
        updated.phases[2] = LessonPhase(
            phase_name="배움 나누기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="생활과 관련짓기, 배움 성찰 및 차시 예고하기",
                    teacher_prompts=[
                        "오늘 배운 반복 마디 규칙을 우리 집이나 학교 일과표에서 어떻게 활용할 수 있을까요?",
                        "활동 중 가장 잘 해결된 점과 헷갈렸던 점을 성찰 일지에 적어 발표해 봅시다.",
                        "다음 시간에는 수 배열표와 생활 속 다양한 규칙 만들기를 탐구해 볼까요?",
                    ],
                    expected_student_responses=[
                        "반복 마디를 먼저 묶으니 빈칸을 쉽게 예측할 수 있었습니다.",
                        "생활 속 무늬에서도 여러 가지 규칙을 스스로 찾을 수 있습니다.",
                    ],
                    materials=["배움 성찰 일지"],
                    teaching_notes=["HWP 지침에 따라 학생의 실제 삶과 연결하고 자기 성찰 일지로 구조화하게 한다."],
                )
            ],
        )
        updated.board_plan = BoardPlan(
            topic_and_order=f"{outline.resolved_unit} / {outline.resolved_topic} (활동 1~3)",
            core_board="반복 마디 묶기 → 빈칸 예측 → 시각·나만의 규칙 만들기",
            auxiliary_board="정례(규칙 O) vs 비례(규칙 X) | +15분 규칙",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{outline.resolved_topic}에서 반복 마디를 찾아 규칙을 설명할 수 있는가?",
                levels=AssessmentLevels(
                    excellent="반복 마디와 변화량을 구체적 조작으로 친구에게 정확히 설명한다.",
                    proficient="마디 묶기 안내를 활용해 빈칸 예측 과제를 바르게 해결한다.",
                    needs_support="마디 색 테두리 스캐폴딩과 교사의 단계적 발문 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="변형 규칙 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="다양한 배열 예시에서 마디를 스스로 표시해 확인하게 한다.",
                    needs_support="p5.js 패턴 위젯에서 마디 단위를 함께 짚으며 세어본다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가 및 짝 설명 평가",
            )
        ]

    @staticmethod
    def _populate_clock_phases(updated: LessonPlanSchema, outline: LessonOutline) -> None:
        widget_3d = "p5.js 3D 입체 교구(WEBGL)"
        widget_2d = "p5.js 기어 연동 모형시계 (5분 색띠)"
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        "아침 등교 시간과 급식 시간 사진 속 시계에서 무엇을 발견할 수 있나요?",
                        "우리가 일상에서 자주 헷갈리는 시각 읽기에는 어떤 순간이 있을까요?",
                        "오늘 배움 순서(활동 1 입체 조작 → 활동 2 색띠 탐구 → 활동 3 경계 미션)를 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        "교실 앞 시계 바늘이 움직이는 모습이 보입니다.",
                        "긴바늘이 12 근처에 있을 때 몇 시인지 헷갈린 적이 있습니다.",
                    ],
                    materials=["생활 속 사진 자료", widget_2d],
                    teaching_notes=[
                        "학생의 실제 생활 경험과 연결해 자연스럽게 호기심을 유발한다.",
                        "학습 흐름을 미리 안내해 활동 1~3의 목표를 예상하도록 돕는다.",
                    ],
                )
            ],
        )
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
                "구체적 조작기 아동이 3D 기어비를 직접 돌리며 가역적 관계를 발견하도록 기다린다.",
                "관계적 이해를 위해 공식 암기 없이 바늘 움직임을 먼저 관찰하게 한다.",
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
                "작동적 조작 뒤 5분 색띠(영상적 표상)로 자연스럽게 전환한다.",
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
            teaching_notes=["시침 경계 오류(2시 55분 vs 3시 55분)를 학생 스스로 조작·반증해 깨닫도록 지도한다."],
        )
        updated.phases[1] = LessonPhase(phase_name="배움 펼치기", minutes=30, activities=[act1, act2, act3])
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
                    teaching_notes=["HWP 지침에 따라 학생의 실제 삶과 연결하고 자기 성찰 일지로 경험을 구조화하게 한다."],
                )
            ],
        )
        updated.board_plan = BoardPlan(
            topic_and_order=f"{outline.resolved_unit} / {outline.resolved_topic} (활동 1~3)",
            core_board="긴바늘 1바퀴(60분) = 짧은바늘 1칸(1시간) | 시침 경계: 지나기 전 숫자 읽기",
            auxiliary_board="5분 색띠 뛰어세기: 5 - 10 - 15 - 20 - ... - 55",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{outline.resolved_topic}에서 모형시계 조작과 시각 표상을 연결해 설명할 수 있는가?",
                levels=AssessmentLevels(
                    excellent="시침 경계와 1:12 기어 원리를 구체적 조작으로 친구에게 정확히 설명한다.",
                    proficient="5분 색띠 안내를 활용해 몇 시 몇 분을 바르게 읽고 나타낸다.",
                    needs_support="시각적 스캐폴딩(5분 색띠)과 교사의 단계적 발문 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="변형 시각 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="디지털 시각 가림 모드로 다양한 예시를 스스로 확인하게 한다.",
                    needs_support="p5.js 5분 색띠를 켜고 작은 눈금을 함께 세어본다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가 및 짝 설명 평가",
            )
        ]

    @staticmethod
    def _populate_universal_phases(
        updated: LessonPlanSchema,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> None:
        """Build 17-prompt, 40-min universal HWP lesson plan grounded in retrieved 2022 curriculum."""
        subj = outline.resolved_subject
        unit = outline.resolved_unit
        topic = outline.resolved_topic
        miscon = outline.resolved_misconception
        std_code = outline.matched_standard_code or f"2022 개정 {subj}"
        rag_note = retrieved[0].chunk.citation if retrieved else "2022 개정 교육과정"

        widget_3d = "p5.js 3D 개념 프리즘 교구(WEBGL)"
        widget_2d = "p5.js 2D 인터랙티브 탐구·분류 보드"

        updated.learning_objectives = [
            LearningObjective(
                domain="지식·이해",
                statement=f"{unit}({std_code})의 핵심 원리와 {topic}의 의미를 설명할 수 있다.",
            ),
            LearningObjective(
                domain="과정·기능",
                statement=f"3D·2D 인터랙티브 교구 조작과 짝 토의로 {topic} 사례를 분류·탐구할 수 있다.",
            ),
            LearningObjective(
                domain="가치·태도",
                statement=f"일상생활 속 {unit}의 가치를 느끼고 친구의 의견을 존중하며 협력적으로 참여한다.",
            ),
        ]

        # 배움 열기 (5분, 발문 3개)
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="삶의 맥락 동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        f"우리 생활 속에서 '{unit}'과 관련된 장면을 직접 경험하거나 본 적이 있나요?",
                        f"제시된 사례 카드 중 '{topic}'과 잘 맞는 것과 헷갈리는 것은 무엇인지 살펴봅시다.",
                        "오늘 배움 순서(활동 1 3D 개념 탐색 → 활동 2 2D 분류·토의 → 활동 3 오개념 타파 미션)를 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        f"학교나 집에서 {unit}과 비슷한 상황을 겪은 적이 있습니다.",
                        "두 사례가 비슷해 보이지만 중요한 기준에서 차이가 납니다.",
                    ],
                    materials=["생활 맥락 사례 자료", widget_2d],
                    teaching_notes=[
                        f"학생의 실제 생활 경험에서 출발해 {subj}과 학습 동기를 자연스럽게 유발한다.",
                        "활동 1~3의 흐름을 먼저 안내해 학생들이 탐구 방향을 예측하도록 돕는다.",
                    ],
                )
            ],
        )

        # 배움 펼치기 (30분, 활동1=4, 활동2=4, 활동3=3 -> 11개 발문)
        act1 = LearningActivity(
            core_content=f"활동 1. 3D 개념 프리즘으로 {unit} 핵심 구조 탐색하기",
            teacher_prompts=[
                f"p5.js 3D 개념 프리즘을 마우스로 직접 돌려보며 '{unit}'을 이루는 핵심 요소들을 관찰해 봅시다.",
                "각 노드를 차례대로 눌러 보았을 때, 요소들이 서로 어떻게 연결되어 있나요?",
                f"'{topic}'에서 가장 중심이 되는 핵심 기준(원리)은 무엇이라고 생각하나요?",
                "방금 관찰한 구조와 원리를 짝에게 자신의 말로 쉽게 설명해 봅시다.",
            ],
            expected_student_responses=[
                "핵심 개념들이 따로 떨어져 있지 않고 서로 영향을 주며 연결되어 있습니다.",
                f"3D 모형을 직접 돌리며 보니 {topic}의 단계와 원리가 한눈에 이해됩니다.",
            ],
            materials=[widget_3d, f"{subj}과 교과서 및 탐구 자료"],
            teaching_notes=[
                f"구체적 조작기 특성에 맞게 교사의 일방적 설명 전 3D 교구 직접 조작·관찰 시간을 충분히 확보한다.",
                f"RAG 근거({rag_note})를 토대로 핵심 개념의 관계적 이해를 이끌어낸다.",
            ],
        )

        act2 = LearningActivity(
            core_content=f"활동 2. 2D 탐구 보드에서 정례·비례 분류 및 원리 시각화하기",
            teacher_prompts=[
                f"2D 인터랙티브 탐구 보드에서 제시된 카드를 보고 알맞은 기준 영역으로 직접 분류해 봅시다.",
                "이 카드를 해당 영역에 넣은 까닭은 무엇이며, 반대 영역의 사례와 어떤 점이 다른가요?",
                "모둠 친구와 분류 결과를 비교했을 때 서로 생각이 달랐던 카드는 무엇인가요?",
                f"정례와 비례를 비교한 결과를 바탕으로 '{topic}'의 핵심 규칙을 한 문장으로 정리해 봅시다.",
            ],
            expected_student_responses=[
                "핵심 조건이 들어 있는 정례와 조건이 빠진 비례를 비교하니 기준이 분명해졌습니다.",
                "친구와 이유를 나누어 보니 미처 못 보았던 중요한 단서를 발견했습니다.",
            ],
            materials=[widget_2d, "모둠 분류 활동지"],
            teaching_notes=[
                "브루너 EIS의 영상적 표상 단계로서 시각적 분류·대비를 통해 핵심 속성을 스스로 추상화하게 한다.",
                "단순 정답 확인에 그치지 않고 '왜 그렇게 분류했는가'를 근거와 함께 말하게 안내한다.",
            ],
        )

        act3 = LearningActivity(
            core_content=f"활동 3. 오개념 타파 및 {topic} 생활 적용 미션",
            teacher_prompts=[
                f"'{miscon}'처럼 흔히 헷갈리는 상황을 만났을 때 어떻게 점검하면 바르게 해결할 수 있을까요?",
                f"짝과 함께 우리 반·우리 생활에서 만날 수 있는 '{topic}' 미션 문제를 하나씩 만들어 서로 해결해 봅시다.",
                "미션을 해결하며 깨달은 핵심 전략과 근거를 학급 친구들 앞에서 발표해 봅시다.",
            ],
            expected_student_responses=[
                "겉모습만 보고 성급히 판단하지 않고 핵심 기준과 근거를 다시 확인해야 합니다.",
                f"우리 생활 속 사례로 직접 문제를 만들어 보니 {unit} 개념이 훨씬 잘 기억됩니다.",
            ],
            materials=[widget_2d, "짝·모둠 미션 카드"],
            teaching_notes=[
                f"집중 오개념({miscon})을 학생 스스로 반례와 토의로 교정하도록 스캐폴딩을 제공한다.",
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
                        f"오늘 배운 '{topic}'의 원리를 앞으로 우리 학교나 가정생활에서 어떻게 실천·활용할 수 있을까요?",
                        "활동 중 가장 잘 이해된 점과 더 탐구해 보고 싶은 점을 성찰 일지에 적어 나누어 봅시다.",
                        f"다음 시간에는 '{unit}'의 심화 탐구 및 표현 프로젝트로 이어서 배워 볼까요?",
                    ],
                    expected_student_responses=[
                        f"오늘 배운 기준을 떠올리면 생활 속에서 {topic} 상황을 스스로 해결할 수 있습니다.",
                        "3D 모형과 분류 보드로 직접 확인하니 헷갈렸던 개념이 명확해졌습니다.",
                    ],
                    materials=["배움 성찰 일지"],
                    teaching_notes=[
                        "HWP 지침에 따라 학생의 실제 삶과 연결하고 자기 언어로 배움을 구조화하게 돕는다.",
                    ],
                )
            ],
        )

        updated.board_plan = BoardPlan(
            topic_and_order=f"[{subj}] {unit} / {topic} (활동 1~3)",
            core_board=f"핵심 구조 탐색(3D) → 정례·비례 분류(2D) → 오개념 교정 및 생활 적용({std_code})",
            auxiliary_board=f"집중 점검: {miscon[:42]}",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{topic}의 핵심 원리를 근거를 들어 분류·설명하고 생활 사례에 적용할 수 있는가?",
                levels=AssessmentLevels(
                    excellent=f"{unit}의 핵심 기준과 오개념 교정 이유를 구체적 근거와 함께 친구에게 정확히 설명한다.",
                    proficient=f"시각 분류 보드와 안내 발문을 활용해 {topic} 탐구 과제를 바르게 해결한다.",
                    needs_support="시각적 스캐폴딩(분류 기준표)과 교사의 단계적 발문 도움이 필요하다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="생활 속 변형 사례 문제를 직접 제작해 짝에게 출제하도록 심화 안내한다.",
                    proficient="정례·비례 카드의 근거 문장을 스스로 한 번 더 점검하도록 안내한다.",
                    needs_support="p5.js 3D 개념 노드와 분류 힌트를 함께 짚으며 핵심 기준을 재확인한다.",
                ),
                timing_and_method="배움 펼치기 / 관찰평가·산출물 및 짝 설명 평가",
            )
        ]

    @staticmethod
    def _build_initial_draft(
        outline: LessonOutline,
        stds: list[str],
    ) -> LessonPlanSchema:
        return LessonPlanSchema(
            subject=outline.resolved_subject,
            grade=outline.resolved_grade,
            unit=outline.resolved_unit,
            topic=outline.resolved_topic,
            lesson_number=outline.resolved_lesson_number,
            textbook_pages=outline.resolved_textbook_pages,
            core_idea=f"{outline.resolved_unit}의 핵심 개념을 관찰하고 탐구하여 생활 속 상황에 적용한다.",
            achievement_standards=stds,
            teacher_intent="실물·시각 자료로 개념을 탐색하고 활동지를 통해 익힌다.",
            learning_objectives=[
                LearningObjective(domain="지식·이해", statement=f"{outline.resolved_topic}의 원리를 이해한다."),
                LearningObjective(domain="과정·기능", statement="교구와 자료를 조작하여 과제를 해결할 수 있다."),
                LearningObjective(domain="가치·태도", statement=f"생활 속 {outline.resolved_subject} 탐구에 관심을 가진다."),
            ],
            phases=[
                LessonPhase(
                    phase_name="배움 열기",
                    minutes=5,
                    activities=[
                        LearningActivity(
                            core_content="동기 유발 및 배움 주제 확인",
                            teacher_prompts=[
                                f"우리 주변에서 '{outline.resolved_unit}'과 관련된 모습을 본 적이 있나요?",
                                "오늘은 무엇을 탐구해 볼까요?",
                            ],
                            expected_student_responses=["생활 속에서 본 적이 있습니다.", "원리를 알아보고 싶습니다."],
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
                                "자료를 살펴보면 어떤 특징이 보이나요?",
                                "친구와 함께 결과를 비교해 봅시다.",
                                "왜 그런 결과가 나왔을까요?",
                            ],
                            expected_student_responses=["공통된 기준이 보입니다.", "서로 연결되어 있습니다."],
                            materials=["탐구 교구"],
                            teaching_notes=["학생이 충분히 탐구할 시간을 확보한다."],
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
                            expected_student_responses=["원리를 알게 되었습니다.", "생활에 활용해 보고 싶습니다."],
                            materials=["성찰 일지"],
                            teaching_notes=["학생 자신의 언어로 정리하도록 돕는다."],
                        )
                    ],
                ),
            ],
            board_plan=BoardPlan(
                topic_and_order=f"{outline.resolved_unit} - {outline.resolved_topic}",
                core_board=outline.iconic_goal,
                auxiliary_board="생활 속 예시",
            ),
            assessment_plan=[
                AssessmentCriterion(
                    criterion=f"{outline.resolved_topic} 과제를 바르게 해결하는가?",
                    levels=AssessmentLevels(
                        excellent="원리를 설명하며 정확히 해결한다.",
                        proficient="안내에 따라 과제를 해결한다.",
                        needs_support="교사의 추가 안내가 필요하다.",
                    ),
                    feedback_by_level=AssessmentLevels(
                        excellent="친구에게 설명하도록 격려한다.",
                        proficient="반복 탐구 기회를 제공한다.",
                        needs_support="기초 시각 보조선으로 함께 확인한다.",
                    ),
                    timing_and_method="배움 펼치기 / 관찰평가",
                )
            ],
        )
