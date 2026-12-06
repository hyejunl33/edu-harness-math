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


def _sanitize_classroom_text(text: str) -> str:
    """Remove developer/tech jargon so lesson plans use authentic Korean classroom terms."""
    cleaned = text
    replacements = (
        (r"p5\.js\s*3D\s*입체\s*교구\s*\(WEBGL\)", "수업 발표자료(입체 모형 교구)"),
        (r"p5\.js\s*3D\s*개념\s*프리즘\s*교구\s*\(WEBGL\)", "수업 발표자료(입체 개념 모형)"),
        (r"p5\.js\s*2D\s*인터랙티브\s*탐구[·\s]*분류\s*보드", "수업 발표자료(분류·탐구 보드)"),
        (r"p5\.js\s*기어\s*연동\s*모형시계", "수업 발표자료(기어 연동 디지털 모형시계)"),
        (r"p5\.js\s*패턴\s*블록\s*위젯", "수업 발표자료(패턴 블록 조작 화면)"),
        (r"p5\.js\s*패턴\s*위젯", "수업 발표자료(패턴 블록 화면)"),
        (r"p5\.js\s*5분\s*색띠", "수업 발표자료의 5분 색띠 안내"),
        (r"p5\.js\s*시계", "수업 발표자료의 디지털 모형시계"),
        (r"p5\.js\s*교구", "수업 발표자료의 조작 교구"),
        (r"p5\.js", "수업 발표자료"),
        (r"\(?WEBGL\)?", ""),
        (r"HWP\s*지침에\s*따라\s*", "배움 중심 수업 원리에 따라 "),
        (r"HWP\s*지침", "배움 중심 수업 구성 원리"),
        (r"RAG\s*근거\([^)]*\)", "2022 개정 교육과정과 지도서"),
    )
    for pat, rep in replacements:
        cleaned = re.sub(pat, rep, cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _clean_achievement_standard(raw: str) -> str:
    """Extract only the concise official 2022 curriculum standard sentence (drop QA/caption tails)."""
    s = raw.strip()
    for cut in ("성취기준 해설:", "Q:", "말풍선 해설", "교과서 삽화", "대표 오개념"):
        if cut in s:
            s = s.split(cut, 1)[0].strip()
    m = re.search(r"(\[[0-9][가-힣]{1,2}\d{2}-\d{2}\][^.\n]*(?:\.[^.\n]*)?)", s)
    if m:
        first = m.group(1).strip()
        # Keep just the first sentence of the official standard (usually ends with '있다.' or '한다.')
        sent = re.match(r"(\[[0-9][가-힣]{1,2}\d{2}-\d{2}\][^.]+?\.)", first)
        if sent:
            return _sanitize_classroom_text(sent.group(1).strip())
        return _sanitize_classroom_text(first)
    # Fallback: first sentence capped at 110 chars
    first_sent = s.split(".", 1)[0].strip()
    return _sanitize_classroom_text((first_sent + ".") if first_sent and not first_sent.endswith(".") else first_sent)[:120]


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
    """Live LLM generator invoking local OpenCode Go CLI (opencode-go/deepseek-v4.1-flash).

    Uses compact structured JSON prompting in an isolated cwd (/tmp) with --archived so
    DeepSeek 4.1 generates bespoke Korean classroom prompts, core ideas, expected responses,
    and board plans for ANY subject in ~10s, merged into strict HWP LessonPlanSchema.
    """

    def __init__(
        self,
        model: str = "opencode-go/deepseek-v4.1-flash",
        opencode_bin: str | None = None,
        timeout: int = 40,
    ) -> None:
        self.model = model
        self.timeout = timeout
        self.opencode_bin = opencode_bin or self._find_bin()
        self._base_synth = GroundedPedagogicalSynthesizer(simulate_imperfect_draft=False)

    @staticmethod
    def _find_bin() -> str:
        found = shutil.which("opencode")
        if found:
            return found
        return str(Path.home() / ".opencode" / "bin" / "opencode")

    def _invoke_compact_json(self, prompt: str) -> dict:
        res = subprocess.run(
            [self.opencode_bin, "run", "--archived", "-m", self.model, prompt],
            cwd="/tmp",
            capture_output=True,
            text=True,
            timeout=self.timeout,
        )
        if res.returncode != 0:
            raise RuntimeError(f"opencode exit {res.returncode}: {res.stderr[:240]}")
        match = re.search(r"\{[\s\S]*\}", res.stdout)
        if not match:
            raise ValueError(f"No JSON found in opencode output: {res.stdout[:240]}")
        return json.loads(match.group(0))

    @staticmethod
    def _clean_declarative(text: str, fallback: str) -> str:
        s = _sanitize_classroom_text(text.strip())
        if not s or len(s) < 10 or "수 있다" in s:
            return fallback
        return s

    @staticmethod
    def _apply_llm_payload(base_plan: LessonPlanSchema, data: dict) -> LessonPlanSchema:
        updated = base_plan.model_copy(deep=True)
        updated.core_idea = OpenCodeGoDraftGenerator._clean_declarative(
            str(data.get("core_idea", "")), updated.core_idea
        )
        intent = _sanitize_classroom_text(str(data.get("teacher_intent", "")).strip())
        if len(intent) >= 80:
            updated.teacher_intent = intent

        def _patch_act(
            act: LearningActivity,
            prompts_key: str,
            expected_len: int,
            title_key: str = "",
            resp_key: str = "",
            notes_key: str = "",
        ) -> None:
            ps = [_sanitize_classroom_text(str(x).strip()) for x in (data.get(prompts_key) or []) if str(x).strip()]
            if len(ps) >= expected_len:
                act.teacher_prompts = ps[:expected_len]
            if title_key and str(data.get(title_key, "")).strip():
                act.core_content = _sanitize_classroom_text(str(data[title_key]).strip())
            if resp_key:
                rs = [_sanitize_classroom_text(str(x).strip()) for x in (data.get(resp_key) or []) if str(x).strip()]
                if len(rs) >= 2:
                    act.expected_student_responses = rs[:expected_len]
            if notes_key:
                ns = [_sanitize_classroom_text(str(x).strip()) for x in (data.get(notes_key) or []) if str(x).strip()]
                if len(ns) >= 2:
                    act.teaching_notes = ns[:4]

        _patch_act(updated.phases[0].activities[0], "opener_prompts", 3, resp_key="opener_responses")
        if len(updated.phases[1].activities) >= 3:
            _patch_act(
                updated.phases[1].activities[0], "act1_prompts", 4, "act1_title", "act1_responses", "act1_notes"
            )
            _patch_act(
                updated.phases[1].activities[1], "act2_prompts", 4, "act2_title", "act2_responses", "act2_notes"
            )
            _patch_act(
                updated.phases[1].activities[2], "act3_prompts", 3, "act3_title", "act3_responses", "act3_notes"
            )
        _patch_act(updated.phases[2].activities[0], "closing_prompts", 3, resp_key="closing_responses")

        if str(data.get("core_board", "")).strip():
            updated.board_plan.core_board = _sanitize_classroom_text(str(data["core_board"]).strip())
        if str(data.get("auxiliary_board", "")).strip():
            updated.board_plan.auxiliary_board = _sanitize_classroom_text(str(data["auxiliary_board"]).strip())
        return updated

    def generate_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> LessonPlanSchema:
        base_plan = self._base_synth.generate_draft(request, outline, retrieved)
        rag_brief = " / ".join(r.chunk.text[:65].replace("\n", " ") for r in retrieved[:3])[:220]
        prompt = (
            "Output ONLY a compact JSON object (no markdown, no tools, no explanation) for a Korean elementary lesson plan. "
            'STRICT RULE: NEVER write "p5.js", "WEBGL", "HWP 지침", or coding words; use "수업 발표자료", "실물 교구", "활동지". '
            "Keys: "
            'core_idea (1 Korean declarative sentence without "수 있다"), '
            "teacher_intent (3 concise Korean sentences labeled (1), (2), (3) covering concept/misconception, real-life manipulation/visualization, and 수업 발표자료 pair inquiry), "
            "opener_prompts (3 classroom questions), "
            "act1_prompts (4 step-by-step prompts), "
            "act2_prompts (4 prompts), "
            "act3_prompts (3 pair-mission prompts), "
            "closing_prompts (3 reflection prompts). "
            f"Target: 초등 {outline.resolved_grade}학년 {outline.resolved_subject} '{outline.resolved_unit}' - '{outline.resolved_topic}'. "
            f"Misconception: {outline.resolved_misconception[:60]}. "
            f"Curriculum context: {rag_brief}."
        )
        try:
            data = self._invoke_compact_json(prompt)
            return self._apply_llm_payload(base_plan, data)
        except Exception:
            return base_plan

    def refine_draft(
        self,
        request: LessonRequest,
        outline: LessonOutline,
        draft: LessonPlanSchema,
        retrieved: Sequence[RetrievalResult],
        feedback: Sequence[str],
    ) -> LessonPlanSchema:
        prompt = (
            "Output ONLY a single compact JSON object fixing the Korean lesson plan using Critic feedback. "
            'NEVER write "p5.js", "WEBGL", or "HWP 지침"; use "수업 발표자료", "실물 교구", "활동지".\n'
            f"Critic feedback: {list(feedback)}\n"
            f"Current core_idea: {draft.core_idea}\n"
            f"Current teacher_intent: {draft.teacher_intent}\n"
            'Keys: core_idea (declarative, no "수 있다"), '
            "teacher_intent (3 Korean sentences with 구체적 조작, 수업 발표자료 시각화, 오개념 교정), "
            "opener_prompts (3), act1_prompts (4), act2_prompts (4), act3_prompts (3), closing_prompts (3)."
        )
        try:
            data = self._invoke_compact_json(prompt)
            repaired = self._apply_llm_payload(draft, data)
            if repaired.audit_rules().passed:
                return repaired
            return self._base_synth.refine_draft(request, outline, repaired, retrieved, feedback)
        except Exception:
            return self._base_synth.refine_draft(request, outline, draft, retrieved, feedback)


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
        # Prefer curriculum & AI-Hub chunks matching resolved subject, cleaned to official sentences
        raw_stds = [
            _clean_achievement_standard(r.chunk.text)
            for r in retrieved
            if r.chunk.category in {"curriculum", "aihub_71855"}
            and r.chunk.subject == subj
        ]
        if not raw_stds:
            raw_stds = [
                _clean_achievement_standard(r.chunk.text)
                for r in retrieved
                if r.chunk.category in {"curriculum", "aihub_71855"}
            ]
        subj_stds = list(dict.fromkeys(s for s in raw_stds if s))[:2]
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
        """Mutate existing draft to satisfy all HWP memo rules (17 prompts, 활동1~3, rich classroom depth)."""
        updated = draft.model_copy(deep=True)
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
        updated.achievement_standards = list(
            dict.fromkeys(_clean_achievement_standard(s) for s in updated.achievement_standards if s.strip())
        ) or updated.achievement_standards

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

        updated.teacher_intent = _sanitize_classroom_text(
            f"(1) 핵심 개념 이해 및 오개념 교정: 2022 개정 {subj}과 교육과정에 따라 '{unit}' 단원의 핵심 원리를 "
            f"단순 암기가 아닌 학생 스스로의 탐구로 이해하도록 설계하였다. 특히 초등 {grade}학년 학생들이 자주 겪는 "
            f"'{miscon}'을 정례와 비례의 대비, 반례 탐색을 통해 스스로 발견하고 교정하도록 구성하였다.\n"
            f"(2) 실생활 맥락 및 표상 전환(작동적→영상적→상징적): 구체적 조작기 학습자의 발달 특성에 맞추어 "
            f"일상생활 속 친숙한 장면에서 출발해 '{outline.enactive_goal}'(구체적 조작)에서 '{outline.iconic_goal}'(시각화)을 거쳐 "
            f"'{outline.symbolic_goal}'(언어·기호 정리)으로 자연스럽게 이어지도록 단계를 배치하였다.\n"
            f"(3) 수업 발표자료 연계 학생 주도 상호작용: 수업 발표자료의 시각화 화면과 실물 교구·활동지를 병행하여 "
            f"개별 탐색에서 모둠 토의, 짝 문제 출제 미션으로 확장함으로써 모든 학생이 능동적으로 참여하도록 의도하였다."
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
        slide_3d = "수업 발표자료(입체 패턴 블록 화면)"
        slide_2d = "수업 발표자료(규칙 탐색·빈칸 예측 화면)"
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        "수업 발표자료 속 교실 바닥 타일, 보도블록, 옷 무늬 사진에서 어떤 반복되는 특징을 발견할 수 있나요?",
                        "우리가 일상생활에서 다음에 무엇이 올지 미리 예상해 본 규칙 배열에는 어떤 경험이 있었나요?",
                        "오늘 배움 주제와 활동 순서(활동 1 입체 블록 마디 탐색 → 활동 2 빈칸 예측 및 표상 변환 → 활동 3 시각 규칙 확장·나만의 규칙 만들기)를 함께 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        "빨간색과 파란색 타일이 번갈아 나오거나 같은 모양이 차례대로 되풀이되는 모습이 보입니다.",
                        "횡단보도 줄무늬나 신호등 색깔, 요일 순서처럼 계속 반복되는 규칙을 본 적이 있습니다.",
                        "세 가지 활동을 통해 규칙의 마디를 찾고 직접 나만의 규칙 문제를 만들어 보겠습니다.",
                    ],
                    materials=["수업 발표자료(생활 속 무늬 사진)", "교과서"],
                    teaching_notes=[
                        "교사가 '규칙'이나 '반복 마디'라는 용어를 먼저 정의하지 않고, 학생이 일상 경험에서 발견한 말을 그대로 수용하며 동기를 유발한다.",
                        "배움 순서를 칠판 왼쪽에 게시해 학생들이 40분 수업의 전체 흐름과 목표를 예측하도록 돕는다.",
                        "발표가 소수 학생에게 치우치지 않도록 짝과 30초간 먼저 생각을 나눈 뒤 전체 발표로 이어간다.",
                    ],
                )
            ],
        )
        act1 = LearningActivity(
            core_content="활동 1. 입체 패턴 블록으로 반복 마디 탐색하기",
            teacher_prompts=[
                "실물 패턴 블록과 수업 발표자료의 입체 블록을 직접 돌려 보며 어떤 색과 모양이 차례대로 놓여 있는지 관찰해 봅시다.",
                "처음부터 차례대로 보았을 때 똑같이 되풀이되는 가장 작은 기본 묶음(반복 마디)은 어디서 끊어지나요?",
                "규칙이 끝까지 이어지는 정례 배열과 중간에 모양이 바뀐 비례 배열을 나란히 비교해 보면 어떤 차이가 있나요?",
                "왜 그 묶음이 반복 마디가 된다고 생각했는지 손가락으로 블록을 짚어 가며 짝에게 설명해 봅시다.",
            ],
            expected_student_responses=[
                "빨간 원, 파란 네모, 노란 세모가 같은 순서대로 계속 이어져 나옵니다.",
                "처음 두 개(빨강-파랑) 또는 세 개(빨강-파랑-노랑)씩 묶어 보니 똑같은 묶음이 반복됩니다.",
                "정례는 묶음이 끝까지 똑같이 반복되는데, 비례는 중간에 순서가 바뀌거나 다른 도형이 끼어들어 규칙이 깨졌습니다.",
                "앞의 묶음과 뒤의 묶음을 겹쳐 보았을 때 색과 모양 순서가 완전히 같기 때문에 이것이 기본 마디입니다.",
            ],
            materials=[slide_3d, "실물 패턴 블록(모둠별 1세트)", "활동지 1"],
            teaching_notes=[
                "구체적 조작기 특성에 맞게 교사의 일방적 설명 전, 학생이 실물 블록을 직접 손으로 묶고 떼어 보며 직관적으로 마디를 찾도록 충분한 시간(8분)을 부여한다.",
                "정례와 비례(규칙이 깨진 다양한 반례)를 반드시 함께 제시하여 규칙이 성립하기 위한 조건을 스스로 추상화하게 유도한다.",
                "마디 구분을 어려워하는 학생에게는 활동지에 점선 묶음 칸이 인쇄된 기초 활동지를 제공해 시각적으로 끊어 보도록 지원한다.",
            ],
        )
        act2 = LearningActivity(
            core_content="활동 2. 색·모양 배열 규칙 찾고 빈칸 예측하기",
            teacher_prompts=[
                "수업 발표자료의 배열 화면에서 먼저 반복 마디에 표시를 한 뒤, 빈칸 1곳에 들어갈 알맞은 블록을 골라 봅시다.",
                "빈칸이 두 곳 이상 떨어져 있을 때, 앞뒤 마디를 비교해 각각의 빈칸에 올 모양을 어떻게 찾을 수 있나요?",
                "만약 빨강·노랑·파랑 3개 마디가 반복된다면 6번째와 9번째 자리에는 각각 어떤 모양이 올지 예상해 봅시다.",
                "방금 찾은 도형 규칙을 숫자(1, 2, 3, 1, 2, 3)나 손뼉·발 구르기 같은 몸짓 규칙으로도 바꾸어 표현해 봅시다.",
            ],
            expected_student_responses=[
                "반복 마디의 두 번째 순서가 비어 있으므로 파란 네모 블록이 들어가야 합니다.",
                "빈칸 앞의 마디 끝과 뒤의 마디 시작을 이어서 확인하면 빠진 자리를 정확히 찾을 수 있습니다.",
                "3개씩 반복되므로 3번째, 6번째, 9번째 자리는 모두 마디의 마지막인 파란 세모가 옵니다.",
                "빨강은 손뼉, 노랑은 무릎 치기, 파랑은 만세로 바꾸어 보니 모양이 달라도 같은 규칙임을 알 수 있습니다.",
            ],
            materials=[slide_2d, "활동지 2", "색연필·형광펜"],
            teaching_notes=[
                "단순히 정답 모양만 고르게 하지 않고, 활동지에 반드시 반복 마디를 괄호로 묶어 표시한 뒤 까닭을 말로 설명하도록 지도한다.",
                "지각적 다양성 원리에 따라 모양·색·수·몸짓 등 다양한 표상으로 같은 규칙을 변환해 보며 구조적 이해를 돕는다.",
                "과제를 빨리 해결한 모둠은 10번째, 12번째 자리까지 예측하는 심화 물음을 추가로 탐색하도록 안내한다.",
            ],
        )
        act3 = LearningActivity(
            core_content="활동 3. 시각 규칙 확장 및 나만의 규칙 만들기 미션",
            teacher_prompts=[
                "1시 0분, 1시 15분, 1시 30분처럼 15분씩 커지는 시계 배열 다음에는 몇 시 몇 분이 올지 근거를 들어 말해 봅시다.",
                "이제 5분 동안 짝과 함께 나만의 규칙 배열을 만들고, 중간에 빈칸 2개를 남겨 서로 문제를 맞히는 미션을 진행해 봅시다.",
                "친구가 만든 규칙에서 반복 마디와 변화량을 어떻게 찾았는지 학급 앞에서 시연하며 발표해 봅시다.",
            ],
            expected_student_responses=[
                "15분씩 일정하게 늘어나므로 1시 30분 다음은 1시 45분, 그다음은 2시 0분이 됩니다.",
                "모양 2개와 색깔 3개가 섞인 규칙을 만들고 5번째와 8번째 칸을 빈칸으로 비워 짝에게 출제했습니다.",
                "친구가 만든 배열에서 3개씩 반복되는 마디를 찾아 빈칸을 채웠고, 규칙이 맞는지 서로 확인해 주었습니다.",
            ],
            materials=[slide_2d, "짝 미션 카드", "타이머", "실물 화상기"],
            teaching_notes=[
                "활동 시간(5분)을 타이머로 안내하고, 짝이 규칙을 추론할 수 있도록 최소 2회 이상 마디가 반복되게 문제를 출제하도록 지도한다.",
                "짝 토의 과정에서 규칙이 모호하거나 중간에 깨진 경우 서로 피드백하며 스스로 수정하도록 협력적 학습 분위기를 조성한다.",
                "실물 화상기로 2~3개 모둠의 우수·독창적 규칙 카드를 공유해 학급 전체가 함께 풀어 보며 성취감을 높인다.",
            ],
        )
        updated.phases[1] = LessonPhase(phase_name="배움 펼치기", minutes=30, activities=[act1, act2, act3])
        updated.phases[2] = LessonPhase(
            phase_name="배움 나누기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="생활과 관련짓기, 배움 성찰 및 차시 예고하기",
                    teacher_prompts=[
                        "오늘 배운 반복 마디 규칙을 우리 집이나 학교 일과표, 교실 꾸미기에서 어떻게 활용할 수 있을까요?",
                        "오늘 활동 중 스스로 잘 해결한 점과 처음에 헷갈렸다가 알게 된 점을 배움 성찰 일지에 한 문장으로 적어 발표해 봅시다.",
                        "다음 시간에는 수 배열표에서 가로·세로·대각선 방향의 다양한 규칙을 찾아보는 활동을 이어서 배워 볼까요?",
                    ],
                    expected_student_responses=[
                        "학급 청소 당번표나 알림장 꾸미기 테두리에 나만의 반복 규칙을 넣어 꾸밀 수 있습니다.",
                        "처음에는 빈칸이 두 개여서 헷갈렸지만 반복 마디를 먼저 묶으니 쉽게 예측할 수 있었습니다.",
                        "수 배열표에서는 어떤 규칙이 숨어 있을지 기대됩니다.",
                    ],
                    materials=["수업 발표자료(정리 화면)", "배움 성찰 일지"],
                    teaching_notes=[
                        "학생의 실제 생활 맥락과 배운 개념을 연결하여 수학의 유용성을 느끼도록 마무리한다.",
                        "배움 성찰 일지를 회수해 반복 마디 개념에 미흡한 학생을 파악하고 다음 차시 보충 지도에 반영한다.",
                    ],
                )
            ],
        )
        updated.board_plan = BoardPlan(
            topic_and_order=f"단원: {outline.resolved_unit}\n주제: {outline.resolved_topic}\n[배움 순서]\n1. 입체 블록 마디 탐색\n2. 빈칸 예측·표상 변환\n3. 시각 규칙·나만의 규칙 만들기",
            core_board="▶ 반복 마디: 똑같이 되풀이되는 가장 작은 묶음\n▶ 규칙 찾기 순서: ① 마디 묶기 → ② 순서 확인 → ③ 빈칸 예측\n▶ 시각 규칙 확장: 1시 0분 → 1시 15분 → 1시 30분 → 1시 45분 (+15분)",
            auxiliary_board="[정례 vs 비례]\n· 정례(규칙 O): ○△□ / ○△□\n· 비례(규칙 X): ○△□ / ○□□\n[짝 미션 규칙]\n· 최소 2번 이상 마디 반복 제시",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{outline.resolved_topic}에서 반복 마디를 찾아 빈칸을 예측하고 까닭을 설명할 수 있는가?",
                levels=AssessmentLevels(
                    excellent="반복 마디와 변화량을 정확히 찾고 정례·비례의 차이를 구체적 근거로 친구에게 설명한다.",
                    proficient="반복 마디 묶기 안내를 활용해 색·모양·시각 배열의 빈칸 과제를 바르게 해결한다.",
                    needs_support="교사의 마디 구분 발문과 점선 묶음 활동지의 도움을 받아 기초 배열 규칙을 찾는다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="모양과 색이 동시에 변하는 복합 규칙 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="다양한 배열 예시에서 반복 마디를 괄호로 표시하며 스스로 검산하도록 안내한다.",
                    needs_support="수업 발표자료의 2개 마디 기초 예시를 실물 블록으로 함께 짚어 세며 반복 구조를 재확인한다.",
                ),
                timing_and_method="배움 펼치기(활동 1~2) / 관찰평가 및 활동지 평가",
            ),
            AssessmentCriterion(
                criterion="스스로 규칙을 정해 배열을 구성하고 짝과의 토의에 협력적으로 참여하는가?",
                levels=AssessmentLevels(
                    excellent="창의적인 규칙 배열을 정확히 구성하여 짝에게 출제하고, 친구의 풀이 과정을 경청하며 피드백한다.",
                    proficient="교사의 안내에 따라 기본 마디가 반복되는 규칙 배열을 만들고 짝 활동에 성실히 참여한다.",
                    needs_support="예시 카드를 참고해 단순 반복 배열을 따라 구성하며 짝의 도움을 받아 활동을 완수한다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="실물 화상기로 학급 전체에 자신의 규칙을 소개하고 풀이 전략을 공유하도록 격려한다.",
                    proficient="규칙이 2회 이상 일관되게 반복되는지 짝과 함께 점검표를 확인하도록 안내한다.",
                    needs_support="2색 교대 규칙 카드부터 함께 배열해 보며 성공 경험을 쌓도록 격려한다.",
                ),
                timing_and_method="배움 펼치기(활동 3)·배움 나누기 / 상호평가 및 성찰일지",
            ),
        ]

    @staticmethod
    def _populate_clock_phases(updated: LessonPlanSchema, outline: LessonOutline) -> None:
        slide_3d = "수업 발표자료(입체 기어 모형시계 화면)"
        slide_2d = "수업 발표자료(5분 색띠 디지털 모형시계)"
        updated.phases[0] = LessonPhase(
            phase_name="배움 열기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="동기 유발 및 배움 순서 확인하기",
                    teacher_prompts=[
                        "수업 발표자료 속 아침 등교 시간(8시 30분), 급식 시간(12시 10분), 하교 시간 사진의 교실 시계에서 무엇을 발견할 수 있나요?",
                        "일상생활에서 아날로그 시계를 읽다가 긴바늘이 12 가까이에 있을 때 몇 시인지 헷갈렸던 경험이 있나요?",
                        "오늘 배움 주제와 활동 순서(활동 1 입체 기어 시계 탐색 → 활동 2 5분 색띠 시각 읽기 → 활동 3 시침 경계 오개념 타파 미션)를 함께 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        "시계마다 짧은바늘과 긴바늘의 위치가 다르고, 작은 눈금들이 숫자와 숫자 사이에 들어 있습니다.",
                        "긴바늘이 11에 가 있을 때 짧은바늘이 다음 숫자에 너무 가까워서 2시 55분인지 3시 55분인지 헷갈린 적이 있습니다.",
                        "모형시계를 직접 돌려 보며 몇 시 몇 분을 정확히 읽고 짝과 시계 미션을 해결해 보겠습니다.",
                    ],
                    materials=["수업 발표자료(생활 속 시계 사진)", "교실 벽시계"],
                    teaching_notes=[
                        "학생들이 매일 마주하는 등교·급식·하교 시각 등 친숙한 생활 맥락에서 출발해 학습 필요성을 자연스럽게 느끼게 한다.",
                        "1학년에서 배운 '정각(몇 시)'과 '30분(몇 시 30분)' 선수 학습 내용을 간단히 되짚어 본 차시와 연결한다.",
                        "오늘의 배움 순서를 칠판 왼쪽에 안내해 학생들이 활동 1~3의 목표를 미리 파악하도록 돕는다.",
                    ],
                )
            ],
        )
        act1 = LearningActivity(
            core_content="활동 1. 입체 기어 모형시계로 바늘의 연동 관계 탐색하기",
            teacher_prompts=[
                "실물 기어 모형시계와 수업 발표자료의 입체 시계를 직접 돌려 보며 짧은바늘과 긴바늘이 어떻게 연결되어 움직이는지 관찰해 봅시다.",
                "긴바늘이 숫자 12에서 출발해 시계 방향으로 한 바퀴(60분) 돌 때 짧은바늘은 어느 숫자에서 어느 숫자로 움직이나요?",
                "2시 30분일 때 짧은바늘은 숫자 2 위에 그대로 있나요, 아니면 어디쯤에 위치하고 그 까닭은 무엇인가요?",
                "2시 0분에서 2시 55분까지 긴바늘을 천천히 돌려 보며 짧은바늘이 2와 3 사이에서 어떻게 이동하는지 짝에게 손으로 짚어 설명해 봅시다.",
            ],
            expected_student_responses=[
                "긴바늘을 돌리면 톱니바퀴가 맞물려 짧은바늘도 아주 천천히 함께 움직입니다.",
                "긴바늘이 숫자 12까지 한 바퀴 돌면 짧은바늘은 숫자 2에서 숫자 3으로 정확히 한 큰 칸 움직입니다.",
                "긴바늘이 반 바퀴(6)를 돌았으므로 짧은바늘도 2와 3의 한가운데로 절반만큼 이동해 있습니다.",
                "2시 55분에는 짧은바늘이 3에 아주 가까워지지만, 긴바늘이 아직 12에 닿지 않아 짧은바늘도 3을 넘지 않았습니다.",
            ],
            materials=[slide_3d, "실물 기어 모형시계(2인 1개)", "활동지 1"],
            teaching_notes=[
                "구체적 조작기 아동이 1:12 기어 연동 원리를 말로 외우지 않고 직접 모형시계를 돌리며 가역적 관계를 체험하도록 충분한 조작 시간(8분)을 확보한다.",
                "시침과 분침이 따로 움직이는 종이 시계는 오개념을 유발하므로 반드시 톱니바퀴가 연동되는 실물 교구와 수업 발표자료를 함께 사용한다.",
                "바늘 조작이 서툰 학생은 교사가 시범을 보인 뒤 2시 정각 → 2시 30분 → 3시 정각 순서로 천천히 따라 돌려 보도록 개별 지원한다.",
            ],
        )
        act2 = LearningActivity(
            core_content="활동 2. 5분 색띠로 몇 시 몇 분 읽고 나타내기",
            teacher_prompts=[
                "수업 발표자료의 5분 색띠 안내를 보며 숫자 12에서 1까지 작은 눈금이 몇 칸인지 손가락으로 하나씩 짚어 세어 봅시다.",
                "긴바늘이 숫자 4를 가리킬 때 '2시 4분'이 아니라 '2시 20분'으로 읽어야 하는 까닭은 무엇인가요?",
                "5분 색띠를 따라 숫자 1부터 11까지 5, 10, 15, 20, ..., 55분으로 5씩 뛰어 세어 보며 활동지 시계에 표시해 봅시다.",
                "이제 활동지에 제시된 시각(3시 15분, 4시 40분, 7시 25분)을 실물 모형시계로 직접 나타내고 짝과 서로 맞는지 확인해 봅시다.",
            ],
            expected_student_responses=[
                "숫자 12와 1 사이에 작은 눈금이 5칸 들어 있고, 큰 숫자 한 칸마다 5분씩 늘어납니다.",
                "긴바늘은 작은 눈금 한 칸이 1분이므로 숫자 4까지는 작은 눈금이 20칸 지나서 2시 20분입니다.",
                "5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55분 순서로 색띠 묶음과 딱 맞아떨어집니다.",
                "3시 15분은 짧은바늘이 3을 조금 지나고 긴바늘이 3에 오도록 맞추었습니다.",
            ],
            materials=[slide_2d, "5분 색띠 보조판", "실물 기어 모형시계", "활동지 2"],
            teaching_notes=[
                "구체적 조작(활동 1)에서 5분 색띠라는 시각적 스캐폴딩(활동 2)으로 자연스럽게 표상을 전환한다.",
                "숫자에 5를 곱하는 공식 암기(예: 5×4=20)를 강요하지 않고, 작은 눈금 5칸 묶음의 뛰어 세기 원리를 눈으로 확인하게 지도한다.",
                "분 눈금을 혼동해 '2시 4분'으로 읽는 학생에게는 5분 색띠 보조판을 시계 테두리에 직접 대어 보며 작은 눈금을 함께 세어 보도록 안내한다.",
            ],
        )
        act3 = LearningActivity(
            core_content="활동 3. 시침 경계 오개념(2시 55분) 타파 짝 미션",
            teacher_prompts=[
                "모형시계가 2시 55분을 가리킬 때 짧은바늘이 숫자 3 바로 앞에 있는데도 왜 '3시 55분'이 아니라 '2시 55분'인지 까닭을 설명해 봅시다.",
                "수업 발표자료의 '시각 가리기' 기능을 켠 상태에서 5분 동안 짝과 번갈아 50분·55분 근처 시각 문제를 출제하고 맞혀 봅시다.",
                "비슷한 시계 문제를 만났을 때 실수하지 않으려면 어떤 순서로 바늘을 확인해야 하는지 나만의 비법을 발표해 봅시다.",
            ],
            expected_student_responses=[
                "긴바늘이 아직 숫자 12를 지나지 않았고, 짧은바늘도 숫자 3을 아직 넘어가지 않았기 때문에 2시 영역입니다.",
                "짝이 만든 6시 55분 문제를 보고 짧은바늘이 7을 지나지 않았음을 먼저 확인해 정확히 맞혔습니다.",
                "① 짧은바늘이 어느 숫자와 어느 숫자 사이에 있는지(지나기 전 숫자) 먼저 보고, ② 긴바늘을 5씩 뛰어 세어 확인하면 틀리지 않습니다.",
            ],
            materials=[slide_2d, "짝 활동 미션 카드", "타이머"],
            teaching_notes=[
                "시침 경계 오개념(2시 55분 vs 3시 55분)을 교사가 정답만 알려 주지 않고, 2시 55분에서 5분을 더 돌려 3시 정각이 되는 순간을 학생 스스로 관찰·반증하게 지도한다.",
                "짝 활동 시 '시각 가리기' 상태로 문제를 낸 뒤 정답을 공개하여 즉각적인 자기 점검이 이루어지게 한다.",
                "5분 단위 읽기가 능숙한 학생에게는 2시 57분 등 1분 단위 시각까지 확장해 출제해 보도록 심화 안내한다.",
            ],
        )
        updated.phases[1] = LessonPhase(phase_name="배움 펼치기", minutes=30, activities=[act1, act2, act3])
        updated.phases[2] = LessonPhase(
            phase_name="배움 나누기",
            minutes=5,
            activities=[
                LearningActivity(
                    core_content="생활과 관련짓기, 배움 성찰 및 차시 예고하기",
                    teacher_prompts=[
                        "오늘 배운 시계 읽기 규칙을 우리 집이나 학교 일과표에서 어떤 시각을 읽을 때 바로 써먹을 수 있을까요?",
                        "오늘 수업에서 가장 잘 알게 된 점과 2시 55분처럼 헷갈렸던 시각을 정확히 읽게 된 비법을 배움 성찰 일지에 적어 발표해 봅시다.",
                        "다음 시간에는 '1시간 = 60분' 관계를 활용해 하루의 시간과 오전·오후 시각을 함께 탐구해 볼까요?",
                    ],
                    expected_student_responses=[
                        "학교 끝나는 시간이나 학원 갈 시간, 쉬는 시간이 끝나는 시각을 아날로그 시계로 스스로 읽을 수 있습니다.",
                        "처음에는 짧은바늘이 3에 가까우면 3시라고 생각했는데, 지나기 전 숫자를 읽는 규칙을 확실히 알게 되었습니다.",
                        "오전과 오후에 같은 시각이 두 번 나오는 이유도 다음 시간에 알아보고 싶습니다.",
                    ],
                    materials=["수업 발표자료(정리 화면)", "배움 성찰 일지"],
                    teaching_notes=[
                        "학생의 실제 하루 일과와 시계 읽기를 연결해 교실 밖에서도 스스로 시각을 확인하는 태도를 기르도록 돕는다.",
                        "배움 성찰 일지를 통해 시침 경계 오류가 남아 있는 학생을 확인하고 차시 도입에서 보충 복습한다.",
                    ],
                )
            ],
        )
        updated.board_plan = BoardPlan(
            topic_and_order=f"단원: {outline.resolved_unit}\n주제: {outline.resolved_topic}\n[배움 순서]\n1. 입체 기어 시계 탐색\n2. 5분 색띠 시각 읽기\n3. 2시 55분 경계 타파 미션",
            core_board="▶ 긴바늘 1바퀴(60분) = 짧은바늘 1큰칸(1시간)\n▶ 시계 읽기 2단계\n  ① 짧은바늘: 두 숫자 사이 → 아직 지나지 않은 앞 숫자 읽기\n  ② 긴바늘: 큰 숫자 1칸 = 작은 눈금 5칸(5분씩 뛰어 세기)",
            auxiliary_board="[주의! 헷갈리는 시각]\n· 2시 55분 (O) / 3시 55분 (X)\n  → 짧은바늘이 아직 3을 넘지 않음!\n[5분 색띠 뛰어 세기]\n5-10-15-20-25-30-35-40-45-50-55",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{outline.resolved_topic}에서 모형시계 조작과 5분 눈금 원리를 연결해 몇 시 몇 분을 읽고 나타낼 수 있는가?",
                levels=AssessmentLevels(
                    excellent="1:12 바늘 연동과 5분 눈금 원리를 정확히 이해하고, 2시 55분 같은 경계 시각까지 친구에게 근거를 들어 설명한다.",
                    proficient="5분 색띠 안내를 활용해 아날로그 시계의 몇 시 몇 분을 바르게 읽고 모형시계로 나타낸다.",
                    needs_support="5분 색띠 보조판과 교사의 단계적 발문 도움을 받아 정각·30분 및 기초 5분 단위 시각을 읽는다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="57분·58분 등 1분 단위 경계 시각 문제를 직접 만들어 짝에게 출제하도록 심화 안내한다.",
                    proficient="수업 발표자료의 시각 가리기 모드로 다양한 50~55분 예시를 스스로 확인하며 정확도를 높이게 한다.",
                    needs_support="5분 색띠 보조판을 시계에 대고 교사와 함께 작은 눈금을 5칸씩 묶어 세며 원리를 재확인한다.",
                ),
                timing_and_method="배움 펼치기(활동 1~2) / 관찰평가 및 활동지 평가",
            ),
            AssessmentCriterion(
                criterion="시침 경계 오개념을 스스로 점검하고 짝 미션 활동에서 자신의 풀이 까닭을 바르게 설명하는가?",
                levels=AssessmentLevels(
                    excellent="오개념이 발생하는 이유를 모형시계 조작으로 반증하여 설명하고, 짝의 오류를 친절히 안내한다.",
                    proficient="짝과 번갈아 시각 문제를 출제·해결하며 짧은바늘과 긴바늘 위치를 차례대로 점검한다.",
                    needs_support="짝과 교사의 안내에 따라 짧은바늘이 지나온 숫자를 손가락으로 짚으며 시각을 확인한다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="학급 발표에서 '실수하지 않는 시계 읽기 비법'을 친구들에게 소개하도록 격려한다.",
                    proficient="정답을 말한 뒤 '왜 그렇게 읽었는지' 한 문장으로 덧붙여 설명하는 습관을 기르게 한다.",
                    needs_support="2시 55분에서 3시 정각까지 바늘을 5분씩 천천히 돌려 보며 경계 변화를 반복 관찰하게 한다.",
                ),
                timing_and_method="배움 펼치기(활동 3)·배움 나누기 / 짝 설명 평가 및 성찰일지",
            ),
        ]

    @staticmethod
    def _populate_universal_phases(
        updated: LessonPlanSchema,
        outline: LessonOutline,
        retrieved: Sequence[RetrievalResult],
    ) -> None:
        """Build rich 17-prompt, 40-min universal HWP lesson plan grounded in retrieved 2022 curriculum."""
        subj = outline.resolved_subject
        unit = outline.resolved_unit
        topic = outline.resolved_topic
        miscon = outline.resolved_misconception
        std_code = outline.matched_standard_code or f"2022 개정 {subj}"

        slide_3d = "수업 발표자료(입체 개념 모형 화면)"
        slide_2d = "수업 발표자료(정례·비례 분류·탐구 보드)"

        updated.learning_objectives = [
            LearningObjective(
                domain="지식·이해",
                statement=f"{unit}({std_code})의 핵심 원리와 {topic}의 의미를 자신의 말로 설명할 수 있다.",
            ),
            LearningObjective(
                domain="과정·기능",
                statement=f"수업 발표자료 조작과 모둠 분류·토의 활동을 통해 {topic} 사례를 근거에 따라 탐구할 수 있다.",
            ),
            LearningObjective(
                domain="가치·태도",
                statement=f"일상생활 속 {unit}의 가치를 느끼고 친구의 의견을 경청하며 협력적으로 참여한다.",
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
                        f"수업 발표자료에 제시된 우리 생활 속 장면에서 '{unit}'과 관련된 경험을 떠올려 말해 볼까요?",
                        f"비슷해 보이는 두 사례 카드 중 '{topic}'의 핵심에 더 잘 맞는 것은 어느 쪽이며, 왜 그렇게 생각했나요?",
                        "오늘 배움 주제와 활동 순서(활동 1 입체 개념 구조 탐색 → 활동 2 정례·비례 분류 및 토의 → 활동 3 오개념 타파·생활 적용 미션)를 확인해 봅시다.",
                    ],
                    expected_student_responses=[
                        f"학교나 가정에서 {unit}과 관련된 상황을 직접 겪거나 책·뉴스에서 본 적이 있습니다.",
                        "겉모습은 비슷해 보이지만 중요한 조건이 들어 있는지 여부에 따라 차이가 나는 것 같습니다.",
                        "세 가지 탐구 활동을 통해 핵심 원리를 찾고 우리 생활 속 사례에 직접 적용해 보겠습니다.",
                    ],
                    materials=["수업 발표자료(생활 속 도입 사례)", f"{subj}과 교과서"],
                    teaching_notes=[
                        f"학생의 실제 생활 경험에서 출발해 {subj}과 학습의 필요성과 호기심을 자연스럽게 유발한다.",
                        "도입 단계에서는 정답을 바로 제시하지 않고 다양한 직관적 의견을 자유롭게 수용하여 탐구 동기를 높인다.",
                        "오늘의 배움 순서를 칠판 왼쪽에 게시해 40분 수업의 흐름을 미리 예상하도록 돕는다.",
                    ],
                )
            ],
        )

        # 배움 펼치기 (30분, 활동1=4, 활동2=4, 활동3=3 -> 11개 발문)
        act1 = LearningActivity(
            core_content=f"활동 1. 입체 개념 모형으로 {unit} 핵심 구조 탐색하기",
            teacher_prompts=[
                f"수업 발표자료의 입체 개념 모형을 직접 돌려 보며 '{unit}'을 이루는 핵심 요소들을 차례대로 관찰해 봅시다.",
                "각 개념 요소를 하나씩 눌러 살펴보았을 때, 요소들이 서로 어떤 관계로 연결되어 있나요?",
                f"교과서 본문과 탐구 자료를 함께 읽고 '{topic}'에서 가장 중심이 되는 핵심 기준을 찾아 밑줄을 그어 봅시다.",
                "방금 관찰한 핵심 구조와 원리를 짝에게 예시를 하나 들어 쉽게 설명해 봅시다.",
            ],
            expected_student_responses=[
                "핵심 개념들이 따로 떨어져 있지 않고 원인과 결과, 또는 단계로 서로 영향을 주며 연결되어 있습니다.",
                f"입체 모형과 교과서 자료를 함께 살펴보니 {topic}의 중요한 기준이 한눈에 정리됩니다.",
                "교과서에서 강조하는 핵심 문장에 밑줄을 긋고 중심 낱말을 활동지에 정리했습니다.",
                f"예를 들어 우리 주변 사례에 비추어 보면 {topic}의 원리가 어떻게 작동하는지 쉽게 알 수 있습니다.",
            ],
            materials=[slide_3d, f"{subj}과 교과서", "활동지 1"],
            teaching_notes=[
                "구체적 조작기 학습자 특성에 맞게 교사의 일방적 강의 전, 학생이 수업 발표자료와 교과서 자료를 직접 탐색할 시간(8분)을 충분히 확보한다.",
                "2022 개정 교육과정 성취기준과 지도서 해설에 근거해 핵심 개념의 단편적 암기가 아닌 관계적 이해를 유도한다.",
                "핵심 기준 추출을 어려워하는 학생에게는 활동지에 핵심 질문 안내선과 키워드 힌트를 제공해 개별 지원한다.",
            ],
        )

        act2 = LearningActivity(
            core_content=f"활동 2. 탐구 보드에서 정례·비례 분류 및 원리 시각화하기",
            teacher_prompts=[
                "수업 발표자료의 분류·탐구 보드와 모둠 카드를 살펴보고, 알맞은 기준 영역으로 각 사례를 직접 분류해 봅시다.",
                "이 사례 카드를 해당 영역에 넣은 까닭은 무엇이며, 반대 영역에 놓인 비례 사례와 어떤 결정적 차이가 있나요?",
                "모둠 친구와 분류 결과를 비교했을 때 서로 의견이 달랐던 카드는 무엇이며, 어떤 근거로 합의에 도달했나요?",
                f"정례와 비례를 대비한 결과를 바탕으로 '{topic}'의 핵심 원리를 모둠별로 한 문장으로 정리해 발표해 봅시다.",
            ],
            expected_student_responses=[
                "핵심 기준을 충족하는 정례 카드와 조건이 빠지거나 어긋난 비례 카드로 나누어 분류했습니다.",
                "겉보기는 비슷해도 핵심 조건이 빠져 있기 때문에 반대 영역으로 분류해야 합니다.",
                "헷갈리던 카드 하나를 두고 교과서 근거를 다시 찾아보며 모둠원 모두 납득할 수 있는 기준을 세웠습니다.",
                f"정례와 비례의 차이를 모아 보니 '{topic}'에서 꼭 지켜야 할 핵심 기준이 분명하게 정리되었습니다.",
            ],
            materials=[slide_2d, "모둠 분류 카드 세트", "활동지 2", "타이머"],
            teaching_notes=[
                "시각적 분류와 정례·비례 대비를 통해 학생 스스로 핵심 속성을 추상화하도록 안내한다.",
                "단순히 정답 영역만 맞히는 데 그치지 않고 '왜 그렇게 분류했는가'를 반드시 근거 문장으로 말하게 지도한다.",
                "모둠 토의 시 소극적인 학생도 최소 1장의 카드를 맡아 이유를 설명하도록 역할을 균등 배분한다.",
            ],
        )

        act3 = LearningActivity(
            core_content=f"활동 3. 오개념 타파 및 {topic} 생활 적용 미션",
            teacher_prompts=[
                f"'{miscon}'처럼 흔히 범하기 쉬운 오류 상황을 만났을 때, 어떤 기준으로 점검하면 바르게 판단할 수 있을까요?",
                f"5분 동안 짝과 함께 우리 반·우리 생활에서 만날 수 있는 '{topic}' 미션 상황 카드를 하나씩 만들고 서로 해결해 봅시다.",
                "미션을 해결하며 깨달은 핵심 전략과 근거를 실물 화상기로 공유하며 학급 친구들 앞에서 발표해 봅시다.",
            ],
            expected_student_responses=[
                "겉모습이나 느낌만으로 성급히 판단하지 않고 오늘 정리한 핵심 기준과 근거를 차례대로 확인해야 합니다.",
                f"우리 생활 속 실제 장면을 떠올려 미션 카드를 만들고 짝과 함께 해결 방법을 이야기해 보았습니다.",
                "친구들이 만든 다양한 생활 사례를 같이 풀어 보니 배운 원리를 일상에서도 바르게 실천할 수 있겠다는 자신이 생겼습니다.",
            ],
            materials=[slide_2d, "짝·모둠 미션 카드", "타이머", "실물 화상기"],
            teaching_notes=[
                f"대표 오개념({miscon})을 교사가 일방적으로 교정하기보다, 반례 상황 카드를 제시해 학생 스스로 토의·반증하도록 스캐폴딩을 제공한다.",
                "미션 제작 시간(5분)을 타이머로 안내하고, 과제를 일찍 끝낸 짝은 다른 모둠의 미션 카드에 도전하도록 심화 활동을 안내한다.",
                "발표 시 정답 여부보다 근거의 타당성과 생활 적용의 진정성을 중심으로 긍정적 피드백을 제공한다.",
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
                        f"오늘 배운 '{topic}'의 핵심 원리를 앞으로 우리 학교나 가정생활에서 구체적으로 어떻게 실천·활용할 수 있을까요?",
                        "활동 중 가장 잘 이해된 점과 더 탐구해 보고 싶은 점을 배움 성찰 일지에 적어 친구들과 나누어 봅시다.",
                        f"다음 시간에는 '{unit}'의 심화 탐구 및 표현 프로젝트 활동으로 이어서 배워 볼까요?",
                    ],
                    expected_student_responses=[
                        f"오늘 정리한 기준을 떠올리면 생활 속에서 {topic} 상황을 만났을 때 스스로 바르게 판단하고 실천할 수 있습니다.",
                        "분류 보드로 정례와 비례를 직접 비교해 보니 헷갈렸던 개념이 명확하게 정리되었습니다.",
                        "다음 시간에 우리 모둠의 생각을 작품과 발표로 표현해 보고 싶습니다.",
                    ],
                    materials=["수업 발표자료(정리 화면)", "배움 성찰 일지"],
                    teaching_notes=[
                        "배운 개념을 학생의 실제 삶과 연결하여 지식의 전이와 실천 의지를 높이도록 마무리한다.",
                        "배움 성찰 일지를 확인하여 핵심 기준 이해가 부족한 학생을 파악하고 차시 도입 보충 지도에 활용한다.",
                    ],
                )
            ],
        )

        updated.board_plan = BoardPlan(
            topic_and_order=f"교과/단원: [{subj}] {unit}\n주제: {topic}\n[배움 순서]\n1. 입체 개념 구조 탐색\n2. 정례·비례 분류 토의\n3. 오개념 타파·생활 적용",
            core_board=f"▶ 핵심 원리 ({std_code})\n  ① 개념 요소 간 관계 탐색\n  ② 정례(기준 충족) vs 비례(기준 누락) 대비\n  ③ 생활 속 구체 사례에 근거를 들어 적용",
            auxiliary_board=f"[집중 점검 · 오개념 주의]\n· {miscon[:46]}\n[발표 약속]\n· '~라고 생각합니다. 왜냐하면 ~이기 때문입니다.'",
        )
        updated.assessment_plan = [
            AssessmentCriterion(
                criterion=f"{topic}의 핵심 원리를 근거를 들어 분류·설명하고 생활 사례에 적용할 수 있는가?",
                levels=AssessmentLevels(
                    excellent=f"{unit}의 핵심 기준과 정례·비례의 차이를 구체적 근거와 함께 친구에게 정확히 설명한다.",
                    proficient=f"시각 분류 보드와 안내 발문을 활용해 {topic} 탐구 및 분류 과제를 바르게 해결한다.",
                    needs_support="분류 기준표와 교사의 단계적 발문 도움을 받아 기초 사례를 구분한다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="생활 속 변형 사례 미션 문제를 직접 제작해 짝에게 출제하도록 심화 안내한다.",
                    proficient="정례·비례 카드를 분류한 근거 문장을 교과서 핵심 개념과 대조해 스스로 점검하게 한다.",
                    needs_support="수업 발표자료의 핵심 개념 모형과 분류 힌트 카드를 교사와 함께 짚으며 기준을 재확인한다.",
                ),
                timing_and_method="배움 펼치기(활동 1~2) / 관찰평가 및 활동지 평가",
            ),
            AssessmentCriterion(
                criterion="오개념 점검 및 모둠 토의 과정에서 자신의 생각을 근거와 함께 표현하고 친구의 의견을 존중하는가?",
                levels=AssessmentLevels(
                    excellent="반례를 들어 오개념 교정 이유를 논리적으로 설명하고 모둠원의 다양한 의견을 종합해 합의한다.",
                    proficient="자신의 분류 이유를 말로 설명하며 짝·모둠 미션 활동에 성실하고 협력적으로 참여한다.",
                    needs_support="모둠원의 발표를 경청하고 교사의 도움 질문을 받아 자신의 생각을 한 문장으로 표현한다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="모둠 대표로 실물 화상기를 활용해 학급 전체에 토의 결과를 공유하도록 격려한다.",
                    proficient="친구의 의견에 공감하거나 보충하는 표현을 덧붙여 토의의 깊이를 더하도록 안내한다.",
                    needs_support="발표 문장 틀('~라고 생각합니다. 왜냐하면 ~')을 제공해 자신 있게 말하도록 격려한다.",
                ),
                timing_and_method="배움 펼치기(활동 3)·배움 나누기 / 상호평가 및 성찰일지",
            ),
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
