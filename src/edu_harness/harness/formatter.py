"""Format LessonPlanSchema into HWP-style Korean '배움중심수업안' Markdown and HTML."""

from __future__ import annotations

import html

from edu_harness.schemas.lesson_plan import LessonPlanSchema


def format_lesson_plan_markdown(plan: LessonPlanSchema) -> str:
    """Render a LessonPlanSchema in the HWP 배움중심수업안 Markdown layout."""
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
            "---",
            f"**HWP 양식 자동 검증**: 총 {audit.total_minutes}분 / 발문 {audit.total_teacher_prompts}개 / "
            f"준수 여부: {'PASS' if audit.passed else 'CHECK'}",
        ]
    )
    return "\n".join(lines)


def format_lesson_plan_html(plan: LessonPlanSchema) -> str:
    """Render a printable HTML '배움중심수업안' mirroring the HWP table layout."""
    esc = html.escape
    std_items = "".join(f"<li>{esc(s)}</li>" for s in plan.achievement_standards)
    obj_items = "".join(
        f"<li><strong>({esc(o.domain)})</strong> {esc(o.statement)}</li>"
        for o in plan.learning_objectives
    )

    activity_rows = []
    for phase in plan.phases:
        for idx, act in enumerate(phase.activities):
            p_cell = f"{esc(phase.phase_name)}<br>({phase.minutes}′)" if idx == 0 else ""
            prompts = "<br>".join(f"◦ {esc(p)}" for p in act.teacher_prompts)
            resps = "<br>".join(f"- {esc(r)}" for r in act.expected_student_responses)
            mats = "<br>".join(f"★ {esc(m)}" for m in act.materials)
            notes = "<br>".join(f"※ {esc(n)}" for n in act.teaching_notes)
            activity_rows.append(
                f"<tr><td>{p_cell}</td><td>{esc(act.core_content)}</td>"
                f"<td>{prompts}<br>{resps}</td><td>{mats}<br>{notes}</td></tr>"
            )

    assess_rows = []
    for item in plan.assessment_plan:
        assess_rows.append(
            f"<tr><td rowspan='3'>{esc(item.criterion)}</td><td>우수</td>"
            f"<td>{esc(item.levels.excellent)}</td><td>{esc(item.feedback_by_level.excellent)}</td>"
            f"<td rowspan='3'>{esc(item.timing_and_method)}</td></tr>"
            f"<tr><td>수행</td><td>{esc(item.levels.proficient)}</td><td>{esc(item.feedback_by_level.proficient)}</td></tr>"
            f"<tr><td>노력</td><td>{esc(item.levels.needs_support)}</td><td>{esc(item.feedback_by_level.needs_support)}</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>{esc(plan.subject)}과 배움 중심 수업안 - {esc(plan.topic)}</title>
<style>
  body {{ font-family: 'NanumMyeongjo', 'Batang', serif; margin: 32px; color: #111; line-height: 1.55; }}
  h1 {{ text-align: center; font-size: 22px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #333; padding: 8px; vertical-align: top; }}
  th {{ background: #F1F5F9; }}
</style>
</head>
<body>
  <h1>({esc(plan.subject)})과 배움 중심 수업안 ({esc(plan.plan_type)})</h1>
  <table>
    <tr><th>단원</th><td>{esc(plan.unit)}</td><th>배움 주제</th><td>{esc(plan.topic)}</td><th>차시</th><td>{esc(plan.lesson_number)} ({esc(plan.textbook_pages)})</td></tr>
    <tr><th>단원 핵심 아이디어</th><td colspan="5">{esc(plan.core_idea)}</td></tr>
    <tr><th>성취기준</th><td colspan="5"><ul>{std_items}</ul></td></tr>
    <tr><th>수업자 의도</th><td colspan="5">{esc(plan.teacher_intent)}</td></tr>
    <tr><th>배움 목표</th><td colspan="5"><ul>{obj_items}</ul></td></tr>
  </table>
  <table>
    <tr><th style="width:11%">과정(분)</th><th style="width:16%">중심 내용</th><th>배움 활동</th><th style="width:24%">자료(★) · 유의점(※)</th></tr>
    {"".join(activity_rows)}
  </table>
  <h3>∎ 판서 계획 (3등분)</h3>
  <table>
    <tr><th>주제 및 활동 순서</th><th>핵심 판서</th><th>보조 판서</th></tr>
    <tr><td>{esc(plan.board_plan.topic_and_order)}</td><td>{esc(plan.board_plan.core_board)}</td><td>{esc(plan.board_plan.auxiliary_board)}</td></tr>
  </table>
  <h3>∎ 배움 확인 계획</h3>
  <table>
    <tr><th>확인 관점</th><th>성취수준</th><th>도달 기준</th><th>피드백</th><th>확인 시기 및 방법</th></tr>
    {"".join(assess_rows)}
  </table>
</body>
</html>"""
