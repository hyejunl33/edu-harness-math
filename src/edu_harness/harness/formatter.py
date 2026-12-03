"""Format LessonPlanSchema into Korean '배움중심수업안' Markdown matching the HWP layout."""

from __future__ import annotations

from edu_harness.schemas.lesson_plan import LessonPlanSchema


def format_lesson_plan_markdown(plan: LessonPlanSchema) -> str:
    """Render a LessonPlanSchema in the HWP 배움중심수업안 layout."""
    audit = plan.audit_rules()
    lines: list[str] = [
        f"# ({plan.subject})과 배움 중심 수업안 ({plan.plan_type})",
        "",
        "| 단원 | 배움 주제 | 차시 | 교과서 쪽수 | 대상 |",
        "|---|---|---|---|---|",
        f"| {plan.unit} | {plan.topic} | {plan.lesson_number} | {plan.textbook_pages} | 초등 {plan.grade}학년 |",
        "",
        "## 단원 핵심 아이디어",
        f"> {plan.core_idea}",
        "",
        "## 성취기준",
    ]
    for std in plan.achievement_standards:
        lines.append(f"- {std}")

    lines.extend(["", "## 수업자 의도", plan.teacher_intent, "", "## 배움 목표"])
    for obj in plan.learning_objectives:
        lines.append(f"- **({obj.domain})** {obj.statement}")

    lines.extend(
        [
            "",
            "## 교수·학습 과정안",
            "| 과정(분) | 중심 내용 | 배움 활동 (교사 발문 및 예상 학생 반응) | 자료(★) · 유의점(※) |",
            "|---|---|---|---|",
        ]
    )
    for phase in plan.phases:
        for idx, act in enumerate(phase.activities):
            phase_col = f"{phase.phase_name} ({phase.minutes}′)" if idx == 0 else ""
            prompts_md = "<br>".join(f"◦ {p}" for p in act.teacher_prompts)
            resp_md = "<br>".join(f"- {r}" for r in act.expected_student_responses)
            activity_col = f"{prompts_md}<br>{resp_md}"
            mat_md = "<br>".join(f"★ {m}" for m in act.materials)
            note_md = "<br>".join(f"※ {n}" for n in act.teaching_notes)
            lines.append(f"| {phase_col} | {act.core_content} | {activity_col} | {mat_md}<br>{note_md} |")

    lines.extend(
        [
            "",
            "## ∎ 판서 계획 (3등분)",
            f"- **주제 및 활동 순서**: {plan.board_plan.topic_and_order}",
            f"- **핵심 판서**: {plan.board_plan.core_board}",
            f"- **보조 판서**: {plan.board_plan.auxiliary_board}",
            "",
            "## ∎ 배움 확인 계획",
            "| 확인 관점 | 성취수준 | 도달 기준 | 피드백 | 확인 시기 및 방법 |",
            "|---|---|---|---|---|",
        ]
    )
    for item in plan.assessment_plan:
        lines.append(
            f"| {item.criterion} | 우수 | {item.levels.excellent} | {item.feedback_by_level.excellent} | {item.timing_and_method} |"
        )
        lines.append(
            f"| | 수행 | {item.levels.proficient} | {item.feedback_by_level.proficient} | |"
        )
        lines.append(
            f"| | 노력 | {item.levels.needs_support} | {item.feedback_by_level.needs_support} | |"
        )

    lines.extend(
        [
            "",
            f"---",
            f"**HWP 양식 자동 검증**: 총 {audit.total_minutes}분 / 발문 {audit.total_teacher_prompts}개 / "
            f"준수 여부: {'PASS' if audit.passed else 'CHECK'}",
        ]
    )
    return "\n".join(lines)
