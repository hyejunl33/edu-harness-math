"""Format LessonPlanSchema strictly mirroring the reference HWP '배움중심수업안' layout."""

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
        f"| {plan.unit} | {plan.topic} | {plan.lesson_number} | {plan.textbook_pages} | {plan.target_class} |",
        "",
        "## 단원 핵심 아이디어",
        f"> {plan.core_idea}",
        "",
        "## 성취기준",
    ]
    for std in plan.achievement_standards:
        lines.append(f"- {std}")

    lines.extend(["", "## 수업자의도", plan.teacher_intent, "", "## 배움 목표"])
    for obj in plan.learning_objectives:
        lines.append(f"- ◦ {obj.statement} ({obj.domain})")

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
            f"**HWP 메모 규범 검증**: 총 {audit.total_minutes}분 / 발문 {audit.total_teacher_prompts}개(권장 17~18) / "
            f"준수 여부: {'PASS' if audit.passed else 'CHECK'}",
        ]
    )
    return "\n".join(lines)


def format_lesson_plan_html(plan: LessonPlanSchema) -> str:
    """Render an exact A4 print/PDF-ready HTML mirroring the reference HWP cover + body."""
    esc = html.escape
    sean_mark = "○" if plan.plan_type == "세안" else "  "
    yakan_mark = "○" if plan.plan_type == "약안" else "  "

    std_items = "".join(f"<div>{esc(s)}</div>" for s in plan.achievement_standards)
    obj_items = "".join(
        f"<div>◦ {esc(o.statement)} ({esc(o.domain)})</div>"
        for o in plan.learning_objectives
    )

    flat_rows = []
    for phase in plan.phases:
        for idx, act in enumerate(phase.activities):
            flat_rows.append((phase, idx, len(phase.activities), act))

    activity_rows_html = []
    for row_i, (phase, idx, span, act) in enumerate(flat_rows):
        is_last_row = row_i == len(flat_rows) - 1
        row_cls = "last-row" if is_last_row else "mid-row"
        phase_td = (
            f"<td class='phase-cell' rowspan='{span}'>{esc(phase.phase_name)}<br>({phase.minutes}′)</td>"
            if idx == 0
            else ""
        )
        prompts = "".join(f"<div class='prompt-line'>◦ {esc(p)}</div>" for p in act.teacher_prompts)
        resps = "".join(f"<div class='resp-line'>- {esc(r)}</div>" for r in act.expected_student_responses)
        mats = "".join(f"<div class='mat-line'>★ {esc(m)}</div>" for m in act.materials)
        notes = "".join(f"<div class='note-line'>※ {esc(n)}</div>" for n in act.teaching_notes)
        activity_rows_html.append(
            f"<tr class='{row_cls}'>{phase_td}"
            f"<td class='core-cell'>{esc(act.core_content)}</td>"
            f"<td>{prompts}{resps}</td>"
            f"<td>{mats}{notes}</td></tr>"
        )

    assess_rows = []
    for item in plan.assessment_plan:
        assess_rows.append(
            f"<tr><td rowspan='3'>{esc(item.criterion)}</td><td class='lvl-cell'>우수</td>"
            f"<td>{esc(item.levels.excellent)}</td><td>{esc(item.feedback_by_level.excellent)}</td>"
            f"<td rowspan='3' class='timing-cell'>{esc(item.timing_and_method)}</td></tr>"
            f"<tr><td class='lvl-cell'>수행</td><td>{esc(item.levels.proficient)}</td><td>{esc(item.feedback_by_level.proficient)}</td></tr>"
            f"<tr><td class='lvl-cell'>노력</td><td>{esc(item.levels.needs_support)}</td><td>{esc(item.feedback_by_level.needs_support)}</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>({esc(plan.subject)})과 배움 중심 수업안 - {esc(plan.topic)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  @page {{ size: A4 portrait; margin: 18mm 16mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Noto Serif KR', 'NanumMyeongjo', 'Batang', serif;
    margin: 0; padding: 24px; color: #111; line-height: 1.55; font-size: 10.5pt;
    background: #fff;
  }}
  .cover-page {{
    min-height: 252mm; display: flex; flex-direction: column; justify-content: space-between;
    page-break-after: always; padding: 12px 10px;
  }}
  .plan-type {{ font-size: 11pt; }}
  .cover-title {{ text-align: center; font-size: 24pt; font-weight: 700; letter-spacing: 1px; margin: 36px 0 28px; }}
  .cover-box {{
    border: 1.4px solid #111; padding: 22px 28px; width: 84%; margin: 0 auto; font-size: 11.5pt; line-height: 2.0;
  }}
  .approval-table {{ width: 44%; margin: 40px auto 60px; border-collapse: collapse; text-align: center; font-size: 10.5pt; }}
  .approval-table td, .approval-table th {{ border: 1px solid #111; padding: 8px 10px; }}
  .school-footer {{ text-align: center; font-size: 18pt; font-weight: 700; letter-spacing: 3px; }}
  .body-title {{ text-align: center; font-size: 18pt; font-weight: 700; margin: 0 0 14px; }}
  table.hwp-table {{ width: 100%; border-collapse: collapse; margin-bottom: 12px; font-size: 9.8pt; }}
  table.hwp-table th, table.hwp-table td {{ border: 1px solid #111; padding: 6px 8px; vertical-align: top; }}
  table.hwp-table th {{ background: #F3F4F6; text-align: center; font-weight: 700; }}
  table.process-table tr.mid-row td:not(.phase-cell) {{ border-bottom: 1px dotted #555; }}
  table.process-table tr.last-row td {{ border-bottom: 1.5px solid #111; }}
  .phase-cell {{ text-align: center; font-weight: 700; vertical-align: middle !important; width: 10%; }}
  .core-cell {{ font-weight: 600; width: 16%; }}
  .prompt-line {{ margin-top: 3px; }}
  .resp-line {{ padding-left: 10px; color: #1E293B; }}
  .mat-line {{ font-weight: 600; }}
  .note-line {{ margin-top: 3px; color: #1E293B; }}
  .section-h3 {{ font-size: 11.5pt; font-weight: 700; margin: 14px 0 6px; }}
  .lvl-cell {{ text-align: center; font-weight: 700; width: 8%; vertical-align: middle !important; }}
  .timing-cell {{ text-align: center; vertical-align: middle !important; width: 15%; }}
</style>
</head>
<body>
  <section class="cover-page">
    <div class="plan-type">세안({sean_mark}), 약안({yakan_mark})</div>
    <div>
      <h1 class="cover-title">{esc(plan.subject)}과 배움 중심 수업안</h1>
      <div class="cover-box">
        <div>◦ 단 &nbsp;&nbsp; 원: {esc(plan.unit)} ({esc(plan.lesson_number)})</div>
        <div>◦ 배움 주제: {esc(plan.topic)}</div>
        <div>◦ 대 &nbsp;&nbsp; 상: {esc(plan.target_class)}</div>
        <div>◦ 일 &nbsp;&nbsp; 시: {esc(plan.lesson_datetime)}</div>
        <div>◦ 장 &nbsp;&nbsp; 소: {esc(plan.classroom)}</div>
        <div>◦ 지도 교생: {esc(plan.instructor)} (인)</div>
      </div>
      <table class="approval-table">
        <tr><th>지도교사</th><th rowspan="2" style="vertical-align:middle;">협의 및 지도</th></tr>
        <tr><td style="height:44px;"></td></tr>
      </table>
    </div>
    <div class="school-footer">{esc(plan.school_name)}</div>
  </section>

  <h2 class="body-title">({esc(plan.subject)})과 배움 수업안</h2>

  <table class="hwp-table">
    <tr>
      <th style="width:16%">단원</th>
      <th style="width:52%">배움 주제</th>
      <th style="width:12%">차시</th>
      <th style="width:20%">교과서 쪽수</th>
    </tr>
    <tr>
      <td style="text-align:center;">{esc(plan.unit)}</td>
      <td style="text-align:center;">{esc(plan.topic)}</td>
      <td style="text-align:center;">{esc(plan.lesson_number)}</td>
      <td style="text-align:center;">{esc(plan.textbook_pages)}</td>
    </tr>
    <tr><th>단원 핵심 아이디어</th><td colspan="3">{esc(plan.core_idea)}</td></tr>
    <tr><th>성취기준</th><td colspan="3">{std_items}</td></tr>
    <tr><th>수업자의도</th><td colspan="3">{esc(plan.teacher_intent)}</td></tr>
    <tr><th>배움 목표</th><td colspan="3">{obj_items}</td></tr>
  </table>

  <table class="hwp-table process-table">
    <tr>
      <th style="width:10%">과정(분)</th>
      <th style="width:16%">중심 내용</th>
      <th style="width:50%">배움 활동</th>
      <th style="width:24%">자료(★) 및 유의점(※)</th>
    </tr>
    {"".join(activity_rows_html)}
  </table>

  <div class="section-h3">∎ 판서 계획</div>
  <table class="hwp-table">
    <tr>
      <th style="width:28%">주제 및 활동 순서</th>
      <th style="width:42%">핵심 판서</th>
      <th style="width:30%">보조 판서</th>
    </tr>
    <tr>
      <td>{esc(plan.board_plan.topic_and_order)}</td>
      <td>{esc(plan.board_plan.core_board)}</td>
      <td>{esc(plan.board_plan.auxiliary_board)}</td>
    </tr>
  </table>

  <div class="section-h3">∎ 배움 확인 계획</div>
  <table class="hwp-table">
    <tr>
      <th style="width:22%">확인 관점</th>
      <th style="width:8%">성취수준</th>
      <th style="width:28%">도달 기준</th>
      <th style="width:27%">피드백</th>
      <th style="width:15%">확인 시기 및 방법</th>
    </tr>
    {"".join(assess_rows)}
  </table>
</body>
</html>"""
