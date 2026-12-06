"""Pedagogical Critic combining learned rubric scoring with deterministic HWP rule auditing."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge

from edu_harness.ml.critic_dataset import build_critic_dataset
from edu_harness.schemas.lesson_plan import LessonPlanSchema


@dataclass(frozen=True)
class CriticScores:
    """4-axis pedagogical & format rubric scores (1 to 5)."""

    curriculum_alignment: int
    developmental_appropriateness: int
    eis_progression: int
    lesson_format_compliance: int


@dataclass(frozen=True)
class CriticEvaluation:
    """Structured Critic output driving the Refinement Harness loop."""

    scores: CriticScores
    overall_score: float
    passed: bool
    feedback: list[str]
    model_source: str


_ABSTRACT_PENALTY_TERMS = (
    "공식 암기와",
    "공식을 외우",
    "곱셈식으로 빠르게",
    "구구단을",
    "일반항",
    "각도 계산",
    "받아쓰기 시험",
    "외우세요",
)
_EIS_POSITIVE_TERMS = (
    "모형시계",
    "조작",
    "색띠",
    "기어",
    "구체적 조작기",
    "수업 발표자료",
    "발표자료",
    "실물 교구",
    "입체 모형",
    "패턴 블록",
    "직접",
    "관찰",
    "분류",
    "시각화",
    "탐구 보드",
    "개념 모형",
    "정례",
    "스캐폴딩",
)


def lesson_plan_to_critic_text(plan: LessonPlanSchema) -> str:
    """Serialize all HWP & pedagogical fields of LessonPlanSchema for Critic scoring."""
    activities_text = []
    for phase in plan.phases:
        for act in phase.activities:
            prompts = " / ".join(act.teacher_prompts)
            responses = " / ".join(act.expected_student_responses)
            notes = " / ".join(act.teaching_notes)
            mats = ", ".join(act.materials)
            activities_text.append(
                f"[{phase.phase_name} {phase.minutes}분] {act.core_content} | "
                f"발문({len(act.teacher_prompts)}): {prompts} | 예상반응: {responses} | "
                f"자료: {mats} | 유의점({len(act.teaching_notes)}): {notes}"
            )
    audit = plan.audit_rules()
    board_str = (
        f"판서 3등분(주제:{plan.board_plan.topic_and_order} / "
        f"핵심:{plan.board_plan.core_board} / 보조:{plan.board_plan.auxiliary_board})"
    )
    assess_str = f"배움확인({len(plan.assessment_plan)}관점, 우수·수행·노력)"
    return (
        f"단원: {plan.unit} | 성취기준: {' '.join(plan.achievement_standards)} | "
        f"핵심 아이디어: {plan.core_idea} | 수업자 의도: {plan.teacher_intent} | "
        f"총발문: {audit.total_teacher_prompts}개 | {board_str} | {assess_str} | "
        + " ".join(activities_text)
    )


class PedagogicalCritic:
    """Rubric Critic trained on pedagogical/format pairs with optional QLoRA backend."""

    def __init__(
        self,
        vectorizer: TfidfVectorizer,
        regressors: dict[str, Ridge],
        qlora_backend: object | None = None,
        pass_threshold: float = 4.0,
    ) -> None:
        self._vectorizer = vectorizer
        self._regressors = regressors
        self._qlora_backend = qlora_backend
        self.pass_threshold = pass_threshold

    @classmethod
    def fit_from_dataset(
        cls,
        pass_threshold: float = 4.0,
        qlora_adapter_dir: str | None = None,
    ) -> "PedagogicalCritic":
        """Fit lightweight Ridge rubric scorers over char+word n-grams."""
        examples = build_critic_dataset()
        texts = [ex.lesson_text for ex in examples]
        vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=2048)
        x = vectorizer.fit_transform(texts)

        targets = {
            "curriculum_alignment": np.array([ex.curriculum_alignment for ex in examples], dtype=np.float32),
            "developmental_appropriateness": np.array(
                [ex.developmental_appropriateness for ex in examples], dtype=np.float32
            ),
            "eis_progression": np.array([ex.eis_progression for ex in examples], dtype=np.float32),
            "lesson_format_compliance": np.array(
                [ex.lesson_format_compliance for ex in examples], dtype=np.float32
            ),
        }
        regressors: dict[str, Ridge] = {}
        for key, y in targets.items():
            reg = Ridge(alpha=0.25)
            reg.fit(x, y)
            regressors[key] = reg

        backend = None
        if qlora_adapter_dir is not None:
            from edu_harness.ml.train_critic_qlora import QLoRACriticBackend

            backend = QLoRACriticBackend(qlora_adapter_dir)

        return cls(
            vectorizer=vectorizer,
            regressors=regressors,
            qlora_backend=backend,
            pass_threshold=pass_threshold,
        )

    @staticmethod
    def _clamp_1_5(val: float) -> int:
        return int(max(1, min(5, round(val))))

    def evaluate(self, plan: LessonPlanSchema) -> CriticEvaluation:
        """Score a LessonPlanSchema across 4 pedagogical axes and emit actionable repairs."""
        serialized = lesson_plan_to_critic_text(plan)
        audit = plan.audit_rules()
        if self._qlora_backend is not None:
            ev: CriticEvaluation = self._qlora_backend.score(serialized)  # type: ignore[assignment]
            fmt_score = ev.scores.lesson_format_compliance
            feedback = list(ev.feedback)
            passed = ev.passed
            if not audit.passed:
                fmt_score = min(fmt_score, 2)
                passed = False
                for w in audit.warnings:
                    if w not in feedback:
                        feedback.append(w)
            scores = CriticScores(
                curriculum_alignment=ev.scores.curriculum_alignment,
                developmental_appropriateness=ev.scores.developmental_appropriateness,
                eis_progression=ev.scores.eis_progression,
                lesson_format_compliance=fmt_score,
            )
            overall = round(
                (
                    scores.curriculum_alignment
                    + scores.developmental_appropriateness
                    + scores.eis_progression
                    + scores.lesson_format_compliance
                )
                / 4.0,
                2,
            )
            return CriticEvaluation(
                scores=scores,
                overall_score=overall,
                passed=passed and overall >= self.pass_threshold and audit.passed,
                feedback=feedback,
                model_source=f"{ev.model_source}+hwp_audit",
            )

        x = self._vectorizer.transform([serialized])

        raw_curr = float(self._regressors["curriculum_alignment"].predict(x)[0])
        raw_dev = float(self._regressors["developmental_appropriateness"].predict(x)[0])
        raw_eis = float(self._regressors["eis_progression"].predict(x)[0])
        raw_fmt = float(self._regressors["lesson_format_compliance"].predict(x)[0])

        feedback: list[str] = []
        has_abstract_flaw = any(term in serialized for term in _ABSTRACT_PENALTY_TERMS)
        eis_hits = sum(1 for term in _EIS_POSITIVE_TERMS if term in serialized)

        if has_abstract_flaw:
            raw_dev = min(raw_dev, 2.0)
            raw_eis = min(raw_eis, 2.0)
            feedback.append(
                "구체적 조작기 위반: 공식 암기나 추상적 계산 대신 모형시계·패턴 블록 조작 및 시각 스캐폴딩을 우선 배치하세요."
            )

        if eis_hits < 2:
            raw_eis = min(raw_eis, 2.5)
            feedback.append(
                "브루너 EIS 보완 필요: 작동적(실물·p5.js 교구 조작) → 영상적(5분 색띠) → 상징적(시각 표기) 연결을 명시하세요."
            )

        if not audit.passed:
            raw_fmt = min(raw_fmt, 2.5)
            feedback.extend(audit.warnings)
        else:
            raw_fmt = max(raw_fmt, 4.0)

        if not has_abstract_flaw and eis_hits >= 3:
            raw_dev = max(raw_dev, 4.0)
            raw_eis = max(raw_eis, 4.0)
        if plan.achievement_standards:
            raw_curr = max(raw_curr, 4.0)

        scores = CriticScores(
            curriculum_alignment=self._clamp_1_5(raw_curr),
            developmental_appropriateness=self._clamp_1_5(raw_dev),
            eis_progression=self._clamp_1_5(raw_eis),
            lesson_format_compliance=self._clamp_1_5(raw_fmt),
        )
        overall = round(
            (
                scores.curriculum_alignment
                + scores.developmental_appropriateness
                + scores.eis_progression
                + scores.lesson_format_compliance
            )
            / 4.0,
            2,
        )
        passed = overall >= self.pass_threshold and audit.passed and not has_abstract_flaw and eis_hits >= 2
        if passed and not feedback:
            feedback.append("성취기준·구체적 조작기(EIS)·배움중심수업안 양식 기준을 모두 충족했습니다.")

        return CriticEvaluation(
            scores=scores,
            overall_score=overall,
            passed=passed,
            feedback=feedback,
            model_source="learned_rubric_critic+hwp_audit",
        )
