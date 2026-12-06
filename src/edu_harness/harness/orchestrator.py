"""Critic-Guided Refinement Harness: NL Curriculum Resolver -> FT-RAG -> Generator -> FT-Critic -> p5.js."""

from __future__ import annotations

import os
import re

from edu_harness.harness.formatter import format_lesson_plan_html, format_lesson_plan_markdown
from edu_harness.harness.generators import (
    DraftGeneratorProtocol,
    GroundedPedagogicalSynthesizer,
    OpenAICompatibleDraftGenerator,
    OpenCodeGoDraftGenerator,
)
from edu_harness.harness.slide_builder import build_slide_deck
from edu_harness.harness.types import HarnessResult, HarnessTraceStep, LessonOutline, LessonRequest
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.rag.retriever import EduRetriever, RetrievalResult

_SUBJECT_ALIASES: list[tuple[str, tuple[str, ...]]] = [
    ("통합교과", ("통합교과", "즐거운 생활", "바른 생활", "슬기로운 생활", "통합")),
    ("수학", ("수학",)),
    ("국어", ("국어", "독서", "글쓰기", "논설문", "토론")),
    ("과학", ("과학", "실험", "관찰", "식물", "자석", "태양계", "생태")),
    ("사회", ("사회", "문화유산", "민주주의", "고장", "지도", "역사")),
    ("도덕", ("도덕", "공정", "배려", "정직", "약속", "양심")),
    ("영어", ("영어", "english", "알파벳", "파닉스")),
    ("미술", ("미술", "수묵화", "조형", "그리기")),
    ("음악", ("음악", "리듬", "합창", "악기", "장단")),
    ("체육", ("체육", "운동", "체조", "표현 활동")),
    ("실과", ("실과", "소프트웨어", "코딩", "재배", "생활 기술")),
]

_CLOCK_CUES = ("시계", "시각", "몇 시", "분침", "시침", "정각", "30분", "55분", "경과 시간")
_PATTERN_CUES = ("규칙", "패턴", "반복 마디", "무늬", "배열")

_NOISE_PATTERNS = (
    r"초등(?:학교)?\s*[1-6]?\s*학년?",
    r"[1-6]\s*학년",
    r"\d+\s*/\s*\d+\s*차시",
    r"\d+\s*차시",
    r"\d+\s*[~-]\s*\d+\s*쪽",
    r"(?:배움\s*중심\s*)?수업안(?:과|이랑|하고)?",
    r"(?:인터랙티브|3D|2D|발표)?\s*(?:수업\s*)?(?:자료|슬라이드|PPT)(?:를|을|도)?",
    r"(?:만들어\s*줘|만들어줘|작성해\s*줘|작성해줘|설계해\s*줘|설계해줘|짜\s*줘|짜줘|부탁해|해줘|해주세요)",
    r"40분\s*",
)


def _detect_explicit_subject(text: str) -> str | None:
    lowered = text.lower()
    for canonical, keywords in _SUBJECT_ALIASES:
        if any(kw in lowered for kw in keywords):
            return canonical
    return None


def _detect_explicit_grade(text: str) -> int | None:
    m = re.search(r"([1-6])\s*학년", text) or re.search(r"초\s*([1-6])", text)
    return int(m.group(1)) if m else None


def _detect_lesson_number(text: str) -> str | None:
    m = re.search(r"(\d+\s*/\s*\d+)\s*차시", text)
    if m:
        return m.group(1).replace(" ", "")
    m2 = re.search(r"(\d+)\s*차시", text)
    if m2:
        return f"{m2.group(1)}/6"
    return None


def _detect_pages(text: str) -> str | None:
    m = re.search(r"(\d+\s*[~-]\s*\d+\s*쪽)", text)
    return m.group(1).replace(" ", "") if m else None


def _extract_standard_code(text: str) -> str:
    m = re.search(r"\[[0-9][가-힣]{1,2}\d{2}-\d{2}\]", text)
    return m.group(0) if m else ""


def _parse_grade_from_chunk(grade_str: str) -> int:
    m = re.search(r"([1-6])", grade_str)
    if not m:
        return 2
    first = int(m.group(1))
    # For "1-2" default to 2 (matches primary lower-grade anchor), otherwise lower bound
    if grade_str.strip() == "1-2":
        return 2
    return first


def _clean_prompt_to_topic(prompt: str, subject: str | None) -> str:
    cleaned = prompt.strip()
    if subject:
        cleaned = re.sub(rf"{re.escape(subject)}과?\s*", " ", cleaned)
    for pat in _NOISE_PATTERNS:
        cleaned = re.sub(pat, " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .,!?·~:-")
    if len(cleaned) > 48:
        cleaned = cleaned[:48].rstrip()
    return cleaned


def _extract_misconception_from_hits(
    hits: list[RetrievalResult], subject: str, topic: str
) -> str:
    for hit in hits:
        if "대표 오개념" in hit.chunk.text:
            snippet = hit.chunk.text.split("대표 오개념", 1)[1]
            sentence = snippet.split(".", 1)[0].strip(" :()")
            sentence = re.sub(r"\)\s*:\s*", " - ", sentence).lstrip("(): ")
            if len(sentence) >= 8:
                return sentence[:70]
    if subject == "과학":
        return f"{topic}에서 관찰 사실과 단순 추측을 혼동하거나 변인을 통제하지 못하는 오류"
    if subject == "도덕":
        return f"{topic}의 도덕적 가치를 말로만 알고 실제 갈등 상황에 적용하지 못하는 인지-실천 괴리"
    if subject == "국어":
        return f"{topic}에서 핵심 내용(주장)과 뒷받침 근거를 구분하지 못하는 독해·표현 오류"
    if subject == "사회":
        return f"{topic}을 단순 사실 암기로만 접근하고 우리 지역·삶의 맥락과 연결하지 못하는 오류"
    if subject == "영어":
        return f"{topic}의 핵심 표현을 상황 맥락 없이 기계적으로 암기하는 의사소통 오류"
    return f"{topic}의 핵심 원리를 조작·탐구 없이 절차 암기로만 이해하려는 오개념"


class LessonPlanner:
    """Resolves free-form natural language into 2022 curriculum metadata via Stage-0 RAG."""

    def plan(
        self,
        request: LessonRequest,
        retriever: EduRetriever | None = None,
    ) -> LessonOutline:
        raw_prompt = request.prompt.strip()
        structured_present = any([request.subject, request.unit, request.topic])

        # Default fallback when caller passes empty LessonRequest()
        if not raw_prompt and not structured_present:
            raw_prompt = "초등 2학년 수학 시계 보기와 규칙 찾기 몇 시 몇 분을 알고 시계로 나타내기"

        # 1) Parse explicit signals from prompt & structured overrides
        explicit_subject = request.subject or _detect_explicit_subject(raw_prompt)
        explicit_grade = request.grade or _detect_explicit_grade(raw_prompt)
        explicit_lesson_no = request.lesson_number or _detect_lesson_number(raw_prompt)
        explicit_pages = request.textbook_pages or _detect_pages(raw_prompt)

        # 2) Stage-0 Curriculum RAG directly from natural language
        probe_query = " ".join(
            part for part in (raw_prompt, request.subject or "", request.unit or "", request.topic or "") if part
        ).strip()
        stage0_hits: list[RetrievalResult] = []
        if retriever is not None and probe_query:
            stage0_hits = retriever.retrieve(
                probe_query,
                top_k=10,
                subject=explicit_subject,
                categories={"curriculum", "aihub_71855", "teacher_guide"},
                diversify_categories=True,
            )

        best_curr: RetrievalResult | None = None
        for h in stage0_hits:
            if h.chunk.category == "curriculum" and h.chunk.unit != "공통" and _extract_standard_code(h.chunk.text):
                best_curr = h
                break
        if best_curr is None:
            for h in stage0_hits:
                if h.chunk.category == "curriculum" and h.chunk.unit != "공통":
                    best_curr = h
                    break
        if best_curr is None:
            for h in stage0_hits:
                if h.chunk.unit != "공통":
                    best_curr = h
                    break

        has_strong_curr_match = (
            best_curr is not None
            and best_curr.score >= 0.05
            and (explicit_subject is None or best_curr.chunk.subject == explicit_subject)
        )

        resolved_subject = (
            explicit_subject
            or (best_curr.chunk.subject if has_strong_curr_match and best_curr and best_curr.chunk.subject != "공통" else None)
            or "수학"
        )
        resolved_grade = (
            explicit_grade
            or (_parse_grade_from_chunk(best_curr.chunk.grade) if has_strong_curr_match and best_curr else 2)
        )

        cleaned_topic = _clean_prompt_to_topic(raw_prompt, resolved_subject) if raw_prompt else ""
        resolved_unit = (
            request.unit
            or (best_curr.chunk.unit if has_strong_curr_match and best_curr else None)
            or (cleaned_topic[:24] if cleaned_topic else "생활 속 탐구 단원")
        )
        resolved_topic = (
            request.topic
            or (cleaned_topic if len(cleaned_topic) >= 4 else f"{resolved_unit} 핵심 원리 탐구하기")
        )
        resolved_lesson_number = explicit_lesson_no or "2/6"
        resolved_textbook_pages = explicit_pages or "교과서 해당 단원"
        resolved_misconception = (
            request.focus_misconception
            or _extract_misconception_from_hits(stage0_hits, resolved_subject, resolved_topic)
        )
        matched_code = (
            _extract_standard_code(best_curr.chunk.text)
            if has_strong_curr_match and best_curr is not None
            else ""
        )
        curr_confidence = round(best_curr.score, 4) if has_strong_curr_match and best_curr else 0.0

        # 3) Auto-select Processing (p5.js) manipulative mode from subject & semantics
        combined_text = f"{raw_prompt} {resolved_unit} {resolved_topic}"
        if request.widget_focus == "clock":
            widget_mode = "clock"
        elif request.widget_focus == "pattern":
            widget_mode = "pattern"
        elif request.widget_focus == "concept3d":
            widget_mode = "universal"
        else:
            has_clock = any(c in combined_text for c in _CLOCK_CUES)
            has_pattern = any(c in combined_text for c in _PATTERN_CUES)
            if resolved_subject == "수학" and has_pattern and not (has_clock and "시계" in resolved_topic):
                # Honor pure pattern topics even when unit is "시계 보기와 규칙 찾기"
                if "규칙" in resolved_topic or "패턴" in resolved_topic or not has_clock:
                    widget_mode = "pattern"
                else:
                    widget_mode = "clock"
            elif resolved_subject == "수학" and has_clock:
                widget_mode = "clock"
            else:
                widget_mode = "universal"

        is_pattern = widget_mode == "pattern"

        if widget_mode == "pattern":
            enactive = "실물·수업 발표자료 입체 패턴 블록 직접 배열 및 반복 마디 묶기"
            iconic = "도형·색·시각 변화 시퀀스 시각화"
            symbolic = "말·기호·시각(+15분) 규칙 표현"
        elif widget_mode == "clock":
            enactive = "1:12 기어 연동 실물·수업 발표자료 모형시계 직접 돌리기"
            iconic = "5분 단위 색띠 스캐폴딩 및 시침 궤적 관찰"
            symbolic = "몇 시 몇 분(디지털 시각) 표기 연결"
        else:
            enactive = f"수업 발표자료 입체 개념 모형 탐색 및 {resolved_subject} 구체 사례 조작"
            iconic = f"수업 발표자료 분류·탐구 보드에서 {resolved_unit} 핵심 속성 시각화"
            symbolic = f"{resolved_topic}의 원리를 자기 언어로 구조화하고 생활 맥락에 적용"

        query = (
            f"초등 {resolved_grade}학년 {resolved_subject} {resolved_unit} {resolved_topic} "
            f"{resolved_misconception} {raw_prompt} 2022 개정 교육과정 배움중심수업안"
        ).strip()

        return LessonOutline(
            is_pattern_focus=is_pattern,
            enactive_goal=enactive,
            iconic_goal=iconic,
            symbolic_goal=symbolic,
            retrieval_query=query,
            resolved_subject=resolved_subject,
            resolved_grade=resolved_grade,
            resolved_unit=resolved_unit,
            resolved_topic=resolved_topic,
            resolved_lesson_number=resolved_lesson_number,
            resolved_textbook_pages=resolved_textbook_pages,
            resolved_misconception=resolved_misconception,
            widget_mode=widget_mode,
            matched_standard_code=matched_code,
            curriculum_confidence=curr_confidence,
            raw_prompt=raw_prompt,
        )


class LessonHarness:
    """Orchestrates NL Resolver -> FT-RAG -> Generator -> FT-Critic Refinement -> p5.js Slides."""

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
            opencode_model = os.getenv("EDU_OPENCODE_MODEL", "").strip()
            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
            model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
            if opencode_model:
                self.generator = OpenCodeGoDraftGenerator(model=opencode_model)
            elif api_key:
                self.generator = OpenAICompatibleDraftGenerator(
                    api_key=api_key, model=model_name, base_url=base_url
                )
            else:
                self.generator = GroundedPedagogicalSynthesizer(simulate_imperfect_draft=True)

    def run(self, request: LessonRequest) -> HarnessResult:
        """Execute NL Curriculum Resolver -> FT-RAG -> Critic Refinement -> LessonPlan + Slides."""
        outline = self.planner.plan(request, retriever=self.retriever)
        retrieved = self.retriever.retrieve(
            outline.retrieval_query,
            top_k=6,
            subject=outline.resolved_subject,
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
