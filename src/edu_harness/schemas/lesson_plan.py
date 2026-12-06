"""Pydantic schemas for Korean elementary '배움중심수업안' lesson plans.

Strictly enforces structural and pedagogical rules from the reference HWP template:
- Cover metadata (세안/약안, 대상, 일시, 장소, 지도교생, 학교명).
- Core idea as a declarative statement (~한다 / ~된다, not ~수 있다).
- 3 competency domains in objectives (지식·이해, 과정·기능, 가치·태도).
- 3 phases totaling 40 minutes (배움 열기, 배움 펼치기, 배움 나누기).
- Lower-grade prompt count strictly in 17~18 range, >=2 student responses & notes per block.
- 3-part board plan (주제·활동 순서 / 핵심 판서 / 보조 판서).
- Process-centered assessment with 3 achievement levels (우수 / 수행 / 노력).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class LearningObjective(BaseModel):
    """Single learning objective categorized by competency domain."""

    domain: Literal["지식·이해", "과정·기능", "가치·태도"]
    statement: str = Field(..., min_length=5)


class LearningActivity(BaseModel):
    """One central learning activity block inside a lesson phase."""

    core_content: str = Field(..., min_length=2, description="중심 내용")
    teacher_prompts: list[str] = Field(
        ..., min_length=1, description="교사의 발문 및 활동 안내"
    )
    expected_student_responses: list[str] = Field(
        ..., min_length=2, description="예상 학생 반응 (최소 2가지 이상)"
    )
    materials: list[str] = Field(
        default_factory=list, description="자료(★) - p5.js 교구 위젯 포함"
    )
    teaching_notes: list[str] = Field(
        ..., min_length=1, description="유의점(※) - 발문/활동당 최소 1개 이상"
    )


class LessonPhase(BaseModel):
    """Lesson stage such as 배움 열기(도입), 배움 펼치기(전개), 배움 나누기(정리)."""

    phase_name: Literal["배움 열기", "배움 펼치기", "배움 나누기"]
    minutes: int = Field(..., ge=1, le=40)
    activities: list[LearningActivity] = Field(..., min_length=1)


class BoardPlan(BaseModel):
    """3-part structured chalkboard plan (판서 계획 3등분)."""

    topic_and_order: str = Field(..., min_length=3, description="주제 및 활동 순서")
    core_board: str = Field(..., min_length=3, description="핵심 판서")
    auxiliary_board: str = Field(..., min_length=2, description="보조 판서")


class AssessmentLevels(BaseModel):
    """3-tier achievement levels (우수 / 수행 / 노력)."""

    excellent: str = Field(..., min_length=5, description="우수")
    proficient: str = Field(..., min_length=5, description="수행")
    needs_support: str = Field(..., min_length=5, description="노력")


class AssessmentCriterion(BaseModel):
    """Process-centered assessment row (배움 확인 계획)."""

    criterion: str = Field(..., min_length=5, description="확인 관점")
    levels: AssessmentLevels
    feedback_by_level: AssessmentLevels
    timing_and_method: str = Field(..., min_length=3, description="확인 시기 및 방법")


class RuleAuditReport(BaseModel):
    """Deterministic HWP template audit summary for Critic & Harness verification."""

    total_minutes: int
    total_teacher_prompts: int
    prompt_count_in_target_range: bool
    has_all_three_phases: bool
    has_all_objective_domains: bool
    every_activity_has_notes: bool
    core_idea_is_declarative: bool
    passed: bool
    warnings: list[str] = Field(default_factory=list)


class LessonPlanSchema(BaseModel):
    """Full structured schema for 초등 1~6학년 전 교과 배움중심수업안."""

    plan_type: Literal["약안", "세안"] = "약안"
    subject: str = "수학"
    grade: int = Field(..., ge=1, le=6)
    unit: str = Field(..., min_length=2, description="단원명")
    topic: str = Field(..., min_length=2, description="배움 주제")
    lesson_number: str = Field(..., min_length=1, description="차시 (예: 2/6)")
    textbook_pages: str = Field(..., min_length=1, description="교과서 쪽수")
    school_name: str = "금부초등학교"
    target_class: str = "제2학년 1반 (남 11, 여 12, 계 23명)"
    lesson_datetime: str = "2026. 12. 03.(목), 2교시 (09:50~10:30)"
    classroom: str = "2학년 1반 교실"
    instructor: str = "이혜준"

    core_idea: str = Field(..., min_length=10, description="단원 핵심 아이디어 (평서문)")
    achievement_standards: list[str] = Field(..., min_length=1, description="2022 개정 성취기준")
    teacher_intent: str = Field(..., min_length=20, description="수업자 의도 (구체적 조작기·EIS 반영)")
    learning_objectives: list[LearningObjective] = Field(..., min_length=2)
    phases: list[LessonPhase] = Field(..., min_length=3)
    board_plan: BoardPlan
    assessment_plan: list[AssessmentCriterion] = Field(..., min_length=1)

    @field_validator("core_idea")
    @classmethod
    def validate_core_idea_declarative(cls, value: str) -> str:
        """Core idea must be a declarative sentence, never ending with '~수 있다'."""
        stripped = value.strip()
        if "수 있다" in stripped:
            raise ValueError(
                "단원 핵심 아이디어는 '~할 수 있다'가 아닌 평서문(~한다/~된다)으로 작성해야 합니다."
            )
        return stripped

    @model_validator(mode="after")
    def validate_phases_order(self) -> "LessonPlanSchema":
        """Ensure all three core lesson phases are present."""
        names = {p.phase_name for p in self.phases}
        required = {"배움 열기", "배움 펼치기", "배움 나누기"}
        if not required.issubset(names):
            missing = sorted(required - names)
            raise ValueError(f"필수 수업 단계가 누락되었습니다: {missing}")
        return self

    def prompt_for_phase(self, phase_idx: int, activity_idx: int = 0, prompt_idx: int = 0) -> str:
        """Safely retrieve a teacher prompt from a given phase and activity."""
        if not self.phases:
            return ""
        phase = self.phases[max(0, min(phase_idx, len(self.phases) - 1))]
        if not phase.activities:
            return ""
        act = phase.activities[max(0, min(activity_idx, len(phase.activities) - 1))]
        if not act.teacher_prompts:
            return ""
        return act.teacher_prompts[max(0, min(prompt_idx, len(act.teacher_prompts) - 1))]

    def audit_rules(self) -> RuleAuditReport:
        """Verify strict HWP template memo rules (40 min, 17~18 prompts, notes, 3 domains)."""
        total_minutes = sum(p.minutes for p in self.phases)
        all_activities = [a for p in self.phases for a in p.activities]
        total_prompts = sum(len(a.teacher_prompts) for a in all_activities)
        has_all_phases = {"배움 열기", "배움 펼치기", "배움 나누기"}.issubset(
            {p.phase_name for p in self.phases}
        )
        obj_domains = {o.domain for o in self.learning_objectives}
        has_all_objs = {"지식·이해", "과정·기능", "가치·태도"}.issubset(obj_domains)
        notes_ok = all(
            len(a.teaching_notes) >= (2 if len(a.teacher_prompts) >= 4 else 1)
            for a in all_activities
        )
        declarative = "수 있다" not in self.core_idea
        in_range = 17 <= total_prompts <= 18

        all_text_parts = [
            self.core_idea,
            self.teacher_intent,
            self.board_plan.topic_and_order,
            self.board_plan.core_board,
            self.board_plan.auxiliary_board,
        ]
        for act in all_activities:
            all_text_parts.append(act.core_content)
            all_text_parts.extend(act.teacher_prompts)
            all_text_parts.extend(act.expected_student_responses)
            all_text_parts.extend(act.materials)
            all_text_parts.extend(act.teaching_notes)
        for item in self.assessment_plan:
            all_text_parts.extend(
                [
                    item.criterion,
                    item.levels.excellent,
                    item.levels.proficient,
                    item.levels.needs_support,
                    item.feedback_by_level.excellent,
                    item.feedback_by_level.proficient,
                    item.feedback_by_level.needs_support,
                ]
            )
        joined_lower = " ".join(all_text_parts).lower()
        forbidden_hits = [tok for tok in ("p5.js", "webgl", "hwp 지침") if tok in joined_lower]
        clean_classroom_terms = not forbidden_hits

        warnings: list[str] = []
        if total_minutes != 40:
            warnings.append(f"총 수업 시간이 40분이 아닙니다 ({total_minutes}분).")
        if not in_range:
            warnings.append(
                f"저학년 권장 발문 수(17~18개)를 벗어났습니다 ({total_prompts}개)."
            )
        if not has_all_objs:
            warnings.append("배움 목표에 지식·이해, 과정·기능, 가치·태도 3영역이 모두 포함되어야 합니다.")
        if not notes_ok:
            warnings.append("중심 내용별 발문/활동 안내에 대응하는 유의점(※) 보강이 필요합니다.")
        if not clean_classroom_terms:
            warnings.append(
                f"수업안 본문에 개발/기술 용어({', '.join(forbidden_hits)})가 포함되었습니다. '수업 발표자료' 등 현장 교실 용어로 대체하세요."
            )

        return RuleAuditReport(
            total_minutes=total_minutes,
            total_teacher_prompts=total_prompts,
            prompt_count_in_target_range=in_range,
            has_all_three_phases=has_all_phases,
            has_all_objective_domains=has_all_objs,
            every_activity_has_notes=notes_ok,
            core_idea_is_declarative=declarative,
            passed=(
                total_minutes == 40
                and in_range
                and has_all_phases
                and has_all_objs
                and notes_ok
                and declarative
                and clean_classroom_terms
            ),
            warnings=warnings,
        )
