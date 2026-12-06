"""Format LessonPlanSchema strictly mirroring the reference HWP '배움중심수업안' A4 layout."""

from __future__ import annotations

import html

from edu_harness.schemas.lesson_plan import LearningActivity, LessonPlanSchema


def _interleave_dialogue_html(act: LearningActivity) -> str:
    """Interleave teacher prompts (◦) with paired expected student responses (-) like real HWP plans."""
    esc = html.escape
    blocks: list[str] = []
    prompts = act.teacher_prompts
    resps = act.expected_student_responses
    for i, p in enumerate(prompts):
        blocks.append(f"<div class='prompt-line'>◦ {esc(p)}</div>")
        if i < len(resps):
            blocks.append(f"<div class='resp-line'>– {esc(resps[i])}</div>")
    for extra_r in resps[len(prompts) :]:
        blocks.append(f"<div class='resp-line'>– {esc(extra_r)}</div>")
    return "".join(blocks)


def _render_activity_row(
    phase_name: str,
    phase_minutes: int,
    show_phase: bool,
    rowspan: int,
    act: LearningActivity,
    is_last_row: bool,
) -> str:
    esc = html.escape
    row_cls = "last-row" if is_last_row else "mid-row"
    phase_td = (
        f"<td class='phase-cell' rowspan='{rowspan}'>{esc(phase_name)}<br>({phase_minutes}′)</td>"
        if show_phase
        else ""
    )
    dialogue = _interleave_dialogue_html(act)
    mats = "".join(f"<div class='mat-line'>★ {esc(m)}</div>" for m in act.materials)
    notes = "".join(f"<div class='note-line'>※ {esc(n)}</div>" for n in act.teaching_notes)
    return (
        f"<tr class='{row_cls}'>{phase_td}"
        f"<td class='core-cell'>{esc(act.core_content)}</td>"
        f"<td class='act-cell'>{dialogue}</td>"
        f"<td class='note-cell'>{mats}<div class='mat-sep'></div>{notes}</td></tr>"
    )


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
            pairs = []
            for i, p in enumerate(act.teacher_prompts):
                pairs.append(f"◦ {p}")
                if i < len(act.expected_student_responses):
                    pairs.append(f"- {act.expected_student_responses[i]}")
            activity_col = "<br>".join(pairs)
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
        lines.append(f"| | 수행 | {item.levels.proficient} | {item.feedback_by_level.proficient} | |")
        lines.append(f"| | 노력 | {item.levels.needs_support} | {item.feedback_by_level.needs_support} | |")

    lines.extend(
        [
            "",
            "---",
            f"**수업안 구성 검증**: 총 {audit.total_minutes}분 / 발문 {audit.total_teacher_prompts}개(권장 17~18) / "
            f"준수 여부: {'PASS' if audit.passed else 'CHECK'}",
        ]
    )
    return "\n".join(lines)


def format_lesson_plan_html(plan: LessonPlanSchema) -> str:
    """Render an authentic 4-page Korean HWP A4 portrait HTML (cover + 3 full body pages)."""
    esc = html.escape
    sean_mark = "○" if plan.plan_type == "세안" else "  "
    yakan_mark = "○" if plan.plan_type == "약안" else "  "

    std_items = "".join(f"<div class='std-line'>{esc(s)}</div>" for s in plan.achievement_standards)
    intent_paras = "".join(
        f"<div class='intent-para'>{esc(line.strip())}</div>"
        for line in plan.teacher_intent.splitlines()
        if line.strip()
    )
    obj_items = "".join(
        f"<div class='obj-line'>◦ {esc(o.statement)} ({esc(o.domain)})</div>"
        for o in plan.learning_objectives
    )

    # Split process table cleanly across Page 2 (배움 열기 + 활동 1) and Page 3 (활동 2, 활동 3, 배움 나누기)
    p2_rows: list[str] = []
    p3_rows: list[str] = []

    p0 = plan.phases[0] if len(plan.phases) > 0 else None
    p1 = plan.phases[1] if len(plan.phases) > 1 else None
    p2 = plan.phases[2] if len(plan.phases) > 2 else None

    if p0 is not None:
        for i, act in enumerate(p0.activities):
            p2_rows.append(
                _render_activity_row(
                    p0.phase_name, p0.minutes, i == 0, len(p0.activities), act, is_last_row=False
                )
            )
    if p1 is not None and p1.activities:
        # First activity of 배움 펼치기 on Page 2; remaining activities on Page 3
        p2_rows.append(
            _render_activity_row(
                f"{p1.phase_name}", p1.minutes, True, 1, p1.activities[0], is_last_row=True
            )
        )
        rem_acts = p1.activities[1:]
        for i, act in enumerate(rem_acts):
            p3_rows.append(
                _render_activity_row(
                    f"{p1.phase_name}\n(계속)",
                    p1.minutes,
                    i == 0,
                    len(rem_acts),
                    act,
                    is_last_row=(i == len(rem_acts) - 1 and p2 is None),
                )
            )
    if p2 is not None:
        for i, act in enumerate(p2.activities):
            p3_rows.append(
                _render_activity_row(
                    p2.phase_name,
                    p2.minutes,
                    i == 0,
                    len(p2.activities),
                    act,
                    is_last_row=(i == len(p2.activities) - 1),
                )
            )

    assess_rows = []
    for item in plan.assessment_plan:
        assess_rows.append(
            f"<tr><td rowspan='3' class='crit-cell'>{esc(item.criterion)}</td><td class='lvl-cell'>우수</td>"
            f"<td>{esc(item.levels.excellent)}</td><td>{esc(item.feedback_by_level.excellent)}</td>"
            f"<td rowspan='3' class='timing-cell'>{esc(item.timing_and_method)}</td></tr>"
            f"<tr><td class='lvl-cell'>수행</td><td>{esc(item.levels.proficient)}</td><td>{esc(item.feedback_by_level.proficient)}</td></tr>"
            f"<tr><td class='lvl-cell'>노력</td><td>{esc(item.levels.needs_support)}</td><td>{esc(item.feedback_by_level.needs_support)}</td></tr>"
        )

    proc_header = """
    <tr>
      <th style="width:11%">과정(분)</th>
      <th style="width:15%">중심 내용</th>
      <th style="width:48%">배움 활동 (교사 발문 및 예상 학생 반응)</th>
      <th style="width:26%">자료(★) 및 유의점(※)</th>
    </tr>"""

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>({esc(plan.subject)})과 배움 중심 수업안 - {esc(plan.topic)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  @page {{ size: A4 portrait; margin: 0; }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    background: #DCE2EC;
    color: #111111;
    font-family: 'Noto Serif KR', 'NanumMyeongjo', 'HY신명조', 'Batang', serif;
    font-size: 9.8pt;
    line-height: 1.56;
    word-break: keep-all;
  }}
  .hwp-desk {{
    padding: 22px 16px 36px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 24px;
  }}
  .page-badge-bar {{
    width: 210mm; max-width: 794px;
    display: flex; align-items: center; justify-content: space-between;
    font-family: -apple-system, BlinkMacSystemFont, 'Pretendard', sans-serif;
    font-size: 12px; font-weight: 700; color: #475569;
    padding: 0 4px;
  }}
  .a4-page {{
    width: 210mm;
    max-width: 794px;
    min-height: 297mm;
    background: #FFFFFF;
    padding: 18mm 16mm 15mm 16mm;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.18), 0 1px 4px rgba(15, 23, 42, 0.08);
    border: 1px solid #CBD5E1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    break-after: page;
    page-break-after: always;
  }}
  .a4-page:last-of-type {{
    break-after: auto;
    page-break-after: auto;
  }}
  .a4-body {{
    flex: 1;
    display: flex;
    flex-direction: column;
  }}
  .page-num {{
    text-align: center;
    font-size: 9.2pt;
    color: #475569;
    margin-top: 12px;
    padding-top: 6px;
    flex-shrink: 0;
  }}

  /* Cover Page (Page 1) */
  .cover-wrap {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 8px 6px;
  }}
  .plan-type {{ font-size: 10.8pt; }}
  .cover-title {{
    text-align: center;
    font-size: 24pt;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin: 44px 0 34px;
  }}
  .cover-box {{
    border: 1.5px solid #111111;
    padding: 24px 30px;
    width: 86%;
    margin: 0 auto;
    font-size: 11.2pt;
    line-height: 2.15;
  }}
  .approval-table {{
    width: 46%;
    margin: 44px auto 48px;
    border-collapse: collapse;
    text-align: center;
    font-size: 10.2pt;
  }}
  .approval-table td, .approval-table th {{ border: 1px solid #111111; padding: 8px 10px; }}
  .approval-table th {{ background: #F8FAFC; font-weight: 700; }}
  .school-footer {{
    text-align: center;
    font-size: 19pt;
    font-weight: 700;
    letter-spacing: 5px;
    margin-bottom: 12px;
  }}

  /* Body Pages (Pages 2~4) */
  .body-title {{
    text-align: center;
    font-size: 16.5pt;
    font-weight: 700;
    margin: 0 0 12px;
    letter-spacing: 0.5px;
  }}
  .cont-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1.4px solid #111111;
    padding-bottom: 5px;
    margin-bottom: 10px;
    font-size: 9.5pt;
  }}
  .cont-header strong {{ font-size: 10.5pt; }}
  table.hwp-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 11px;
    font-size: 9.1pt;
    table-layout: fixed;
  }}
  table.hwp-table th, table.hwp-table td {{
    border: 1px solid #111111;
    padding: 5.5px 7px;
    vertical-align: top;
    word-wrap: break-word;
  }}
  table.hwp-table th {{
    background: #F1F5F9;
    text-align: center;
    font-weight: 700;
    vertical-align: middle;
  }}
  table.process-table tr.mid-row td:not(.phase-cell) {{ border-bottom: 1px dotted #475569; }}
  table.process-table tr.last-row td {{ border-bottom: 1.5px solid #111111; }}
  .phase-cell {{ text-align: center; font-weight: 700; vertical-align: middle !important; white-space: pre-line; }}
  .core-cell {{ font-weight: 700; line-height: 1.48; }}
  .act-cell {{ line-height: 1.5; }}
  .note-cell {{ line-height: 1.48; font-size: 8.7pt; }}
  .std-line {{ margin-bottom: 3px; }}
  .std-line:last-child {{ margin-bottom: 0; }}
  .intent-para {{ margin-bottom: 4px; text-align: justify; }}
  .intent-para:last-child {{ margin-bottom: 0; }}
  .obj-line {{ margin-bottom: 2px; }}
  .prompt-line {{ margin-top: 4px; font-weight: 600; color: #0F172A; }}
  .prompt-line:first-child {{ margin-top: 0; }}
  .resp-line {{ padding-left: 11px; color: #334155; margin-bottom: 2px; }}
  .mat-line {{ font-weight: 700; color: #0F172A; margin-bottom: 2px; }}
  .mat-sep {{ height: 4px; }}
  .note-line {{ margin-top: 3px; color: #1E293B; }}

  .section-h3 {{ font-size: 11pt; font-weight: 700; margin: 10px 0 6px; }}
  .board-box td {{
    white-space: pre-line;
    min-height: 140px;
    height: 165px;
    background: #FCFCFD;
    padding: 9px 10px;
    line-height: 1.65;
  }}
  .crit-cell {{ font-weight: 600; vertical-align: middle !important; }}
  .lvl-cell {{ text-align: center; font-weight: 700; width: 9%; vertical-align: middle !important; background: #F8FAFC; }}
  .timing-cell {{ text-align: center; vertical-align: middle !important; width: 16%; }}

  @media print {{
    html, body {{ background: #FFFFFF; }}
    .hwp-desk {{ padding: 0; gap: 0; }}
    .page-badge-bar {{ display: none; }}
    .a4-page {{
      width: 210mm; max-width: none; min-height: 297mm;
      margin: 0; border: none; box-shadow: none;
    }}
  }}
</style>
</head>
<body>
<div class="hwp-desk">
  <div class="page-badge-bar">
    <span>HWP A4 세로 규격 (210 × 297mm) · 총 4쪽 (표지 1쪽 + 본문 3쪽)</span>
    <span>{esc(plan.school_name)} · ({esc(plan.subject)})과 배움 중심 수업안</span>
  </div>

  <!-- PAGE 1: HWP COVER -->
  <section class="a4-page cover-page" data-page="1">
    <div class="cover-wrap">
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
          <tr><td style="height:48px;"></td></tr>
        </table>
      </div>
      <div class="school-footer">{esc(plan.school_name)}</div>
    </div>
    <div class="page-num">- 1 -</div>
  </section>

  <!-- PAGE 2: LESSON OVERVIEW + 배움 열기 + 활동 1 -->
  <section class="a4-page" data-page="2">
    <div class="a4-body">
      <h2 class="body-title">({esc(plan.subject)})과 배움 중심 수업안</h2>
      <table class="hwp-table">
        <tr>
          <th style="width:17%">단원</th>
          <th style="width:51%">배움 주제</th>
          <th style="width:12%">차시</th>
          <th style="width:20%">교과서 쪽수</th>
        </tr>
        <tr>
          <td style="text-align:center;">{esc(plan.unit)}</td>
          <td style="text-align:center;font-weight:600;">{esc(plan.topic)}</td>
          <td style="text-align:center;">{esc(plan.lesson_number)}</td>
          <td style="text-align:center;">{esc(plan.textbook_pages)}</td>
        </tr>
        <tr><th>단원 핵심 아이디어</th><td colspan="3">{esc(plan.core_idea)}</td></tr>
        <tr><th>성취기준</th><td colspan="3">{std_items}</td></tr>
        <tr><th>수업자의도</th><td colspan="3">{intent_paras}</td></tr>
        <tr><th>배움 목표</th><td colspan="3">{obj_items}</td></tr>
      </table>

      <table class="hwp-table process-table">
        {proc_header}
        {"".join(p2_rows)}
      </table>
    </div>
    <div class="page-num">- 2 -</div>
  </section>

  <!-- PAGE 3: 활동 2 + 활동 3 + 배움 나누기 -->
  <section class="a4-page" data-page="3">
    <div class="a4-body">
      <div class="cont-header">
        <strong>({esc(plan.subject)})과 교수·학습 과정안 (계속)</strong>
        <span>단원: {esc(plan.unit)} ({esc(plan.lesson_number)})</span>
      </div>
      <table class="hwp-table process-table">
        {proc_header}
        {"".join(p3_rows)}
      </table>
    </div>
    <div class="page-num">- 3 -</div>
  </section>

  <!-- PAGE 4: 판서 계획 + 배움 확인 계획 -->
  <section class="a4-page" data-page="4">
    <div class="a4-body">
      <div class="cont-header">
        <strong>({esc(plan.subject)})과 판서 및 배움 확인 계획</strong>
        <span>배움 주제: {esc(plan.topic)}</span>
      </div>

      <div class="section-h3">∎ 판서 계획 (칠판 3등분)</div>
      <table class="hwp-table board-box">
        <tr>
          <th style="width:28%">주제 및 활동 순서</th>
          <th style="width:44%">핵심 판서</th>
          <th style="width:28%">보조 판서</th>
        </tr>
        <tr>
          <td>{esc(plan.board_plan.topic_and_order)}</td>
          <td>{esc(plan.board_plan.core_board)}</td>
          <td>{esc(plan.board_plan.auxiliary_board)}</td>
        </tr>
      </table>

      <div class="section-h3" style="margin-top:18px;">∎ 배움 확인 계획</div>
      <table class="hwp-table">
        <tr>
          <th style="width:21%">확인 관점</th>
          <th style="width:9%">성취수준</th>
          <th style="width:27%">도달 기준</th>
          <th style="width:27%">수준별 피드백</th>
          <th style="width:16%">확인 시기 및 방법</th>
        </tr>
        {"".join(assess_rows)}
      </table>
    </div>
    <div class="page-num">- 4 -</div>
  </section>
</div>
</body>
</html>
"""
