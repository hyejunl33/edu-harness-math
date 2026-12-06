"""Build 7-slide classroom presentation strictly aligned with LessonPlanSchema flow."""

from __future__ import annotations

from typing import Sequence

from edu_harness.harness.types import LessonOutline, LessonRequest
from edu_harness.rag.retriever import RetrievalResult
from edu_harness.schemas.lesson_plan import LessonPlanSchema
from edu_harness.schemas.slide_deck import (
    Clock3DWidgetConfig,
    ClockWidgetConfig,
    Concept3DNode,
    Concept3DWidgetConfig,
    InquiryCardItem,
    InteractiveBoardWidgetConfig,
    Pattern3DWidgetConfig,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)


def _build_universal_widgets(
    outline: LessonOutline,
    plan: LessonPlanSchema,
    retrieved: Sequence[RetrievalResult],
) -> tuple[InteractiveBoardWidgetConfig, Concept3DWidgetConfig, InteractiveBoardWidgetConfig, InteractiveBoardWidgetConfig]:
    """Generate curriculum-grounded 3D/2D Processing widgets for any elementary subject."""
    subj = outline.resolved_subject
    unit = outline.resolved_unit
    topic = outline.resolved_topic
    palette = ["#E56E94", "#635BFF", "#10B981", "#F59E0B", "#0EA5E9"]

    # Extract real evidence snippets from RAG chunks for 3D concept nodes
    ev = [r.chunk for r in retrieved[:4]]
    if subj == "과학":
        c3d_nodes = [
            Concept3DNode(label="관찰·탐구", detail=f"{unit}의 현상을 오감과 관찰 도구로 먼저 살핍니다.", color=palette[0]),
            Concept3DNode(label="변인·조건", detail=ev[0].text[:68] if ev else "조건을 하나씩 다르게 하여 비교합니다.", color=palette[1]),
            Concept3DNode(label="단계 변화", detail="시간·조건에 따른 변화 과정을 순서대로 기록합니다.", color=palette[2]),
            Concept3DNode(label="과학적 설명", detail=f"{topic}의 원리를 근거를 들어 설명합니다.", color=palette[3]),
        ]
        board_open = InteractiveBoardWidgetConfig(
            title=f"[배움 열기] {unit} 관찰 사실 vs 단순 추측 구별하기",
            buckets=["직접 관찰한 사실", "확인이 필요한 추측"],
            items=[
                InquiryCardItem(label="물·온도 조건에 따라 자라는 모습 변화", correct_bucket=0, explanation="직접 측정·관찰 가능한 과학적 사실입니다."),
                InquiryCardItem(label="눈으로 보지 않고 무조건 같을 것이라 단정", correct_bucket=1, explanation="실험·관찰로 검증해야 하는 추측입니다."),
                InquiryCardItem(label="변화 과정을 그림·표로 순서대로 기록", correct_bucket=0, explanation="탐구 근거를 남기는 관찰 기록입니다."),
                InquiryCardItem(label="근거 없이 한 가지 사례로 전체를 일반화", correct_bucket=1, explanation="반례와 대조군 비교가 필요합니다."),
            ],
        )
        board_act2 = InteractiveBoardWidgetConfig(
            title=f"[활동 2] {unit} 핵심 속성·조건 분류 실험 보드",
            buckets=["핵심 조건·정례", "비교 대조·반례"],
            items=[
                InquiryCardItem(label=f"{unit} 변화가 일어나는 필수 조건", correct_bucket=0, explanation="실험군에서 변화가 관찰되는 핵심 조건입니다."),
                InquiryCardItem(label="핵심 조건을 제거한 대조군", correct_bucket=1, explanation="비교를 통해 변인의 역할을 확인합니다."),
                InquiryCardItem(label="관찰 근거와 연결된 현상 설명", correct_bucket=0, explanation="데이터에 기반한 과학적 추론입니다."),
                InquiryCardItem(label="대표 오개념에 치우친 잘못된 예상", correct_bucket=1, explanation="실험 반증으로 오개념을 교정합니다."),
            ],
        )
        board_act3 = InteractiveBoardWidgetConfig(
            title=f"[활동 3] {topic} 오개념 타파 · 생활 적용 판별",
            buckets=["바른 과학적 해석", "교정이 필요한 오개념"],
            items=[
                InquiryCardItem(label="조건 하나만 바꾸어 공정하게 비교하기", correct_bucket=0, explanation="변인 통제의 기본 원리입니다."),
                InquiryCardItem(label="여러 조건을 동시에 바꾸어 결과 단정하기", correct_bucket=1, explanation="어떤 조건이 원인인지 알 수 없게 됩니다."),
                InquiryCardItem(label="관찰 기록을 바탕으로 결론 정리하기", correct_bucket=0, explanation="증거 기반 과학적 의사소통입니다."),
            ],
        )
    elif subj == "도덕":
        c3d_nodes = [
            Concept3DNode(label="공감·이해", detail="상대방의 입장과 마음을 먼저 헤아려 봅니다.", color=palette[0]),
            Concept3DNode(label="공정·배려", detail=ev[0].text[:68] if ev else "모두가 수긍하는 기준과 약자 배려를 찾습니다.", color=palette[1]),
            Concept3DNode(label="도덕적 판단", detail="갈등 상황에서 옳고 그름의 근거를 따져 봅니다.", color=palette[2]),
            Concept3DNode(label="생활 실천", detail=f"{topic}을 학급과 가정에서 꾸준히 실천합니다.", color=palette[3]),
        ]
        board_open = InteractiveBoardWidgetConfig(
            title=f"[배움 열기] 우리 반 일상 속 {unit} 사례 분류",
            buckets=["공정·배려 실천 사례", "개선이 필요한 갈등 사례"],
            items=[
                InquiryCardItem(label="차례를 지키고 친구의 의견을 끝까지 듣기", correct_bucket=0, explanation="상대방을 존중하는 공정과 배려의 태도입니다."),
                InquiryCardItem(label="친한 친구만 먼저 놀이 순서를 정하기", correct_bucket=1, explanation="기회 균등에 어긋나는 불공정한 행동입니다."),
                InquiryCardItem(label="힘들어하는 친구에게 먼저 도움 제안하기", correct_bucket=0, explanation="약자를 살피는 따뜻한 배려입니다."),
                InquiryCardItem(label="약속을 어기고 변명하며 책임 피하기", correct_bucket=1, explanation="정직과 책임이 필요한 상황입니다."),
            ],
        )
        board_act2 = InteractiveBoardWidgetConfig(
            title=f"[활동 2] 딜레마 상황 도덕적 판단 보드 ({unit})",
            buckets=["모두를 존중하는 해결", "갈등을 키우는 대응"],
            items=[
                InquiryCardItem(label="서로의 입장을 말하고 합의 규칙 세우기", correct_bucket=0, explanation="민주적이고 공정한 갈등 해결 방법입니다."),
                InquiryCardItem(label="목소리 큰 사람 뜻대로 밀어붙이기", correct_bucket=1, explanation="소수 의견과 배려가 무시됩니다."),
                InquiryCardItem(label="실수했을 때 솔직히 사과하고 바로잡기", correct_bucket=0, explanation="신뢰를 회복하는 책임 있는 태도입니다."),
                InquiryCardItem(label="내 편이 아니면 규칙을 다르게 적용하기", correct_bucket=1, explanation="공정성의 일관성을 해칩니다."),
            ],
        )
        board_act3 = InteractiveBoardWidgetConfig(
            title=f"[활동 3] {topic} 실천 다짐 신호등",
            buckets=["오늘 바로 실천할 행동", "멈추고 되돌아볼 행동"],
            items=[
                InquiryCardItem(label="놀이 전 모두가 동의하는 공정 규칙 정하기", correct_bucket=0, explanation="생활 속 배려와 공정의 시작입니다."),
                InquiryCardItem(label="아무도 안 본다고 학급 약속 어기기", correct_bucket=1, explanation="스스로 지키는 양심이 중요합니다."),
                InquiryCardItem(label="친구 입장에서 한 번 더 생각하고 말하기", correct_bucket=0, explanation="공감적 소통으로 갈등을 예방합니다."),
            ],
        )
    elif subj == "국어":
        c3d_nodes = [
            Concept3DNode(label="핵심 주장", detail=f"{topic}에서 글쓴이가 전하려는 중심 생각입니다.", color=palette[0]),
            Concept3DNode(label="타당한 근거", detail=ev[0].text[:68] if ev else "사실·통계·구체 경험으로 주장을 뒷받침합니다.", color=palette[1]),
            Concept3DNode(label="이야기·글 구조", detail="처음-가운데-끝(서론-본론-결론) 흐름을 연결합니다.", color=palette[2]),
            Concept3DNode(label="공감·토론", detail="짝과 의견을 나누며 표현의 설득력을 높입니다.", color=palette[3]),
        ]
        board_open = InteractiveBoardWidgetConfig(
            title=f"[배움 열기] {unit} 중심 생각 vs 뒷받침 내용 찾기",
            buckets=["중심 문장·주장", "구체 근거·예시"],
            items=[
                InquiryCardItem(label="글 전체에서 가장 말하고 싶은 핵심 생각", correct_bucket=0, explanation="글이나 문단을 대표하는 중심 생각입니다."),
                InquiryCardItem(label="학급 설문 조사 결과와 실제 경험 사례", correct_bucket=1, explanation="주장을 탄탄하게 받쳐주는 구체 근거입니다."),
                InquiryCardItem(label="독자에게 제안하는 분명한 의견 문장", correct_bucket=0, explanation="주장이 명확히 드러난 문장입니다."),
                InquiryCardItem(label="주장을 설명하기 위한 비유와 사실 자료", correct_bucket=1, explanation="이해를 돕는 뒷받침 자료입니다."),
            ],
        )
        board_act2 = InteractiveBoardWidgetConfig(
            title=f"[활동 2] 타당한 근거 vs 부적절한 근거 판별 보드",
            buckets=["신뢰도 높은 근거", "보완이 필요한 근거"],
            items=[
                InquiryCardItem(label="출처가 분명한 조사 결과와 구체 사례", correct_bucket=0, explanation="주장과 직접 연결되는 타당한 근거입니다."),
                InquiryCardItem(label="근거 없이 '그냥 내 기분이 그래서'", correct_bucket=1, explanation="객관적 설득력이 부족한 감정적 표현입니다."),
                InquiryCardItem(label="상대방의 반론까지 고려한 균형 근거", correct_bucket=0, explanation="설득력을 높이는 성숙한 논증입니다."),
                InquiryCardItem(label="주제와 관련 없는 엉뚱한 이야기", correct_bucket=1, explanation="주장과의 관련성이 떨어집니다."),
            ],
        )
        board_act3 = InteractiveBoardWidgetConfig(
            title=f"[활동 3] {topic} 발표·토론 점검 보드",
            buckets=["설득력 있는 표현", "고쳐 쓰기 대상"],
            items=[
                InquiryCardItem(label="주장과 근거를 알맞은 접속어로 연결하기", correct_bucket=0, explanation="글과 말의 논리적 흐름이 선명해집니다."),
                InquiryCardItem(label="같은 단어만 반복하고 근거를 빠뜨리기", correct_bucket=1, explanation="고쳐 쓰기로 표현을 다듬어야 합니다."),
                InquiryCardItem(label="듣는 이를 배려하며 또박또박 말하기", correct_bucket=0, explanation="효과적인 의사소통 태도입니다."),
            ],
        )
    elif subj == "사회":
        c3d_nodes = [
            Concept3DNode(label="우리 지역·사회", detail=f"{unit}의 현장과 사람들의 삶을 살펴봅니다.", color=palette[0]),
            Concept3DNode(label="유형·제도 가치", detail=ev[0].text[:68] if ev else "역사적·사회적 의미와 규칙을 탐구합니다.", color=palette[1]),
            Concept3DNode(label="민주적 참여", detail="대화·타협·조사 활동으로 공동 문제를 살핍니다.", color=palette[2]),
            Concept3DNode(label="보존·실천", detail=f"{topic}의 가치를 삶 속에서 지키는 방법을 찾습니다.", color=palette[3]),
        ]
        board_open = InteractiveBoardWidgetConfig(
            title=f"[배움 열기] {unit} 사회 자료 분류 탐구",
            buckets=["유형·제도적 요소", "무형·참여적 요소"],
            items=[
                InquiryCardItem(label="눈으로 보고 만질 수 있는 건축·유적·지도", correct_bucket=0, explanation="형태가 남아 있는 유형 자료입니다."),
                InquiryCardItem(label="사람들의 지혜·전통·민주적 대화 문화", correct_bucket=1, explanation="삶과 공동체 속에 이어지는 무형 가치입니다."),
                InquiryCardItem(label="지역을 대표하는 역사 기록과 공적 공간", correct_bucket=0, explanation="공동체가 함께 관리하는 사회적 자산입니다."),
                InquiryCardItem(label="주민과 학생이 함께 의견을 모으는 활동", correct_bucket=1, explanation="참여를 통해 살아 숨 쉬는 민주 시민성입니다."),
            ],
        )
        board_act2 = InteractiveBoardWidgetConfig(
            title=f"[활동 2] {unit} 핵심 가치와 실천 방안 연결",
            buckets=["지속 가능한 보존·참여", "개선이 필요한 행동"],
            items=[
                InquiryCardItem(label="지역 자료를 직접 조사하고 안내 자료 만들기", correct_bucket=0, explanation="가치를 알리고 지키는 주도적 활동입니다."),
                InquiryCardItem(label="관심 없이 훼손하거나 규칙을 무시하기", correct_bucket=1, explanation="공동의 자산을 위협하는 행동입니다."),
                InquiryCardItem(label="서로 다른 의견을 듣고 합의안 도출하기", correct_bucket=0, explanation="민주적 의사결정의 핵심입니다."),
            ],
        )
        board_act3 = InteractiveBoardWidgetConfig(
            title=f"[활동 3] {topic} 시민 실천 미션 점검",
            buckets=["우리 반 실천 다짐", "주의해야 할 점"],
            items=[
                InquiryCardItem(label="조사 출처를 밝히고 정확하게 소개하기", correct_bucket=0, explanation="신뢰할 수 있는 사회 탐구 태도입니다."),
                InquiryCardItem(label="확인되지 않은 소문을 그대로 전달하기", correct_bucket=1, explanation="사실 검증이 필요합니다."),
                InquiryCardItem(label="우리 지역·학급을 아끼는 실천 계획 세우기", correct_bucket=0, explanation="배움을 삶으로 확장하는 마무리입니다."),
            ],
        )
    else:
        # Fully generic universal template for Math (non-clock/pattern: fractions/addition/etc.), English, Art, Music, PE, Integrated
        c3d_nodes = [
            Concept3DNode(label="핵심 개념", detail=f"[{subj}] {unit}의 중심 원리를 살펴보아요.", color=palette[0]),
            Concept3DNode(label="함께 탐구", detail=plan.core_idea[:68], color=palette[1]),
            Concept3DNode(label="주의할 점", detail=outline.resolved_misconception[:68], color=palette[2]),
            Concept3DNode(label="생활 적용", detail=f"{topic}을 우리 생활 속 이야기로 넓혀 보아요.", color=palette[3]),
        ]
        board_open = InteractiveBoardWidgetConfig(
            title=f"[배움 열기] {unit} 정례(핵심 속성 O) vs 비례(속성 X)",
            buckets=["핵심 원리가 맞는 사례", "다시 살펴볼 반례"],
            items=[
                InquiryCardItem(label=f"{topic}의 핵심 조건을 모두 갖춘 사례", correct_bucket=0, explanation="개념의 본질 속성을 정확히 보여줍니다."),
                InquiryCardItem(label="겉모습만 비슷하고 핵심 조건이 빠진 사례", correct_bucket=1, explanation="비례 대비를 통해 개념 경계를 분명히 합니다."),
                InquiryCardItem(label="구체적 조작·시각 자료로 원리가 확인된 사례", correct_bucket=0, explanation="관계적 이해를 돕는 대표 예시입니다."),
                InquiryCardItem(label="원리 이해 없이 절차만 외워 적용한 사례", correct_bucket=1, explanation="오개념이 생기기 쉬운 접근입니다."),
            ],
        )
        board_act2 = InteractiveBoardWidgetConfig(
            title=f"[활동 2] {topic} 관계적 이해 분류 보드",
            buckets=["원리에 맞는 풀이·표현", "오개념 주의 사례"],
            items=[
                InquiryCardItem(label="구체물·그림 표상을 거쳐 기호로 연결하기", correct_bucket=0, explanation="EIS 단계적 표상 전환 원리에 부합합니다."),
                InquiryCardItem(label="뜻을 모른 채 공식·답만 빠르게 외우기", correct_bucket=1, explanation="도구적 암기는 변형 과제에 취약합니다."),
                InquiryCardItem(label="짝에게 '왜 그런지' 자기 말로 설명하기", correct_bucket=0, explanation="언어화를 통해 개념이 내면화됩니다."),
            ],
        )
        board_act3 = InteractiveBoardWidgetConfig(
            title=f"[활동 3] {topic} 오개념 타파 · 생활 연결 보드",
            buckets=["정확한 개념 적용", "흔한 오개념(교정 대상)"],
            items=[
                InquiryCardItem(label="조건과 단위를 끝까지 확인하며 해결하기", correct_bucket=0, explanation="실수를 줄이는 탄탄한 탐구 습관입니다."),
                InquiryCardItem(label="핵심 조건을 건너뛰고 직감으로만 답하기", correct_bucket=1, explanation="근거 확인 습관이 필요합니다."),
                InquiryCardItem(label="생활 속 비슷한 상황을 찾아 새 문제 만들기", correct_bucket=0, explanation="배움을 삶과 연결하는 심화 활동입니다."),
            ],
        )

    concept_3d = Concept3DWidgetConfig(
        center_label=unit,
        nodes=c3d_nodes,
        auto_spin=True,
    )
    return board_open, concept_3d, board_act2, board_act3


def build_slide_deck(
    request: LessonRequest,
    outline: LessonOutline,
    plan: LessonPlanSchema,
    retrieved: Sequence[RetrievalResult],
) -> SlideDeckSchema:
    """Build slides in exact classroom order: 표지 -> 배움 열기 -> 목표/순서 -> 활동1~3 -> 배움 정리."""
    mode = outline.widget_mode
    theory_refs = list(dict.fromkeys(r.chunk.source for r in retrieved[:3]))
    act1_prompts = plan.phases[1].activities[0].teacher_prompts
    act2_prompts = plan.phases[1].activities[1].teacher_prompts
    act3_prompts = plan.phases[1].activities[-1].teacher_prompts

    if mode == "universal":
        w_open, w_act1, w_act2, w_act3 = _build_universal_widgets(outline, plan, retrieved)
        opener_title = f"생활 속 {plan.unit} 이야기를 만나 보아요"
    elif mode == "pattern":
        opener_title = "생활 속 무늬와 반복 규칙을 찾아보아요"
        w_open = PatternWidgetConfig(
            pattern_type="shape_color",
            sequence=["circle:red", "square:blue", "circle:red", "square:blue", "circle:red"],
            hidden_indices=[4],
            options=["circle:red", "square:blue", "triangle:yellow"],
        )
        w_act1 = Pattern3DWidgetConfig(
            sequence=["circle:red", "square:blue", "triangle:yellow", "circle:red", "square:blue"],
            hidden_indices=[4],
            options=["circle:red", "square:blue", "triangle:yellow"],
        )
        w_act2 = PatternWidgetConfig(
            pattern_type="shape_color",
            sequence=[
                "circle:red",
                "triangle:yellow",
                "square:blue",
                "circle:red",
                "triangle:yellow",
                "square:blue",
            ],
            hidden_indices=[2, 5],
            options=["circle:red", "triangle:yellow", "square:blue"],
        )
        w_act3 = PatternWidgetConfig(
            pattern_type="clock_sequence",
            sequence=["1:00", "1:15", "1:30", "1:45", "2:00"],
            hidden_indices=[3],
            options=["1:40", "1:45", "2:15"],
        )
    else:
        opener_title = "생활 속 시계와 시각을 찾아보아요"
        w_open = ClockWidgetConfig(
            hour=8,
            minute=30,
            gear_coupled=True,
            show_5min_bands=False,
            show_digital=False,
            interactive_mode="read_time",
        )
        w_act1 = Clock3DWidgetConfig(
            hour=2,
            minute=15,
            show_gears=True,
            show_5min_bands=True,
        )
        w_act2 = ClockWidgetConfig(
            hour=2,
            minute=20,
            gear_coupled=True,
            show_5min_bands=True,
            show_digital=False,
            interactive_mode="explore",
        )
        w_act3 = ClockWidgetConfig(
            hour=2,
            minute=55,
            gear_coupled=True,
            show_5min_bands=True,
            show_digital=False,
            interactive_mode="set_time",
            target_hour=3,
            target_minute=15,
        )

    slides: list[Slide] = [
        Slide(
            slide_number=1,
            slide_kind="cover",
            phase="표지",
            badge=f"{plan.subject} · {plan.grade}학년",
            title=plan.unit,
            subtitle=plan.topic,
            teacher_script=f"{plan.target_class} · {plan.lesson_number}차시",
            bullet_points=[
                f"{plan.lesson_datetime}",
                f"{plan.school_name} · 지도교생 {plan.instructor}",
            ],
            teaching_tip="",
        ),
        Slide(
            slide_number=2,
            slide_kind="opener",
            phase="배움 열기",
            badge="생각 열기",
            title=opener_title,
            subtitle="화면을 직접 눌러 보거나 움직이며 생각한 것을 친구와 이야기해 보아요.",
            teacher_script=plan.prompt_for_phase(0, 0, 0),
            bullet_points=[],
            expected_responses=[],
            teaching_tip="",
            p5_widget=w_open,
        ),
        Slide(
            slide_number=3,
            slide_kind="objectives",
            phase="배움 열기",
            badge="배움 주제 · 배움 순서",
            title=plan.topic,
            subtitle="오늘 우리가 함께 해 볼 세 가지 활동을 살펴보아요.",
            teacher_script=f"오늘 배움 주제: {plan.topic}",
            bullet_points=[
                act.core_content for act in plan.phases[1].activities
            ],
            expected_responses=[],
            teaching_tip="",
        ),
        Slide(
            slide_number=4,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="활동 1 안내",
            title=plan.phases[1].activities[0].core_content,
            subtitle="입체 모형을 직접 돌려 보며 어떤 특징이 있는지 찾아보아요.",
            teacher_script="화면을 마우스로 천천히 움직이며 관찰해 보세요.",
            bullet_points=[
                "모형을 돌려 보며 눈여겨볼 특징을 찾아 활동지에 적어 봅시다.",
                "내가 발견한 내용을 짝에게 손으로 짚으며 설명해 봅시다.",
            ],
            expected_responses=[],
            teaching_tip="활동지와 화면을 함께 보며 짝이나 모둠 친구와 이야기해 보세요.",
            p5_widget=w_act1,
        ),
        Slide(
            slide_number=5,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="활동 2 안내",
            title=plan.phases[1].activities[1].core_content,
            subtitle="화면을 직접 조작하며 알맞은 답과 까닭을 찾아보아요.",
            teacher_script="규칙과 기준을 생각하며 차근차근 해결해 보세요.",
            bullet_points=[
                "화면에서 직접 옮기거나 맞춰 보며 원리를 확인해 봅시다.",
                "왜 그렇게 생각했는지 까닭을 활동지에 정리해 봅시다.",
            ],
            expected_responses=[],
            teaching_tip="어려운 부분이 있으면 모둠 친구와 머리를 맞대고 함께 해결해 보세요.",
            p5_widget=w_act2,
        ),
        Slide(
            slide_number=6,
            slide_kind="activity",
            phase="배움 펼치기",
            badge="활동 3 안내",
            title=plan.phases[1].activities[-1].core_content,
            subtitle="짝과 함께 문제를 만들고 서로 맞히며 배운 내용을 다져 보아요.",
            teacher_script="5분 동안 짝과 번갈아 문제를 내고 맞혀 보세요.",
            bullet_points=[
                "배운 내용을 활용해 나만의 문제를 하나 만들어 짝에게 출제해 봅시다.",
                "친구가 낸 문제를 해결하고 어떻게 풀었는지 서로 이야기해 봅시다.",
            ],
            expected_responses=[],
            teaching_tip="친구의 풀이를 끝까지 듣고 따뜻하게 격려해 주세요.",
            p5_widget=w_act3,
        ),
        Slide(
            slide_number=7,
            slide_kind="summary",
            phase="배움 나누기",
            badge="자기점검 · 생각 나누기",
            title="오늘 배운 내용을 되돌아보아요",
            subtitle="스스로 잘 실천했는지 점검하고 느낀 점을 나누어 보아요.",
            teacher_script="이 시간 배움을 통해 새롭게 알게 된 점이나 느낀 점을 친구들에게 이야기해 보세요.",
            bullet_points=[
                f"{plan.topic}의 핵심 내용을 친구에게 설명할 수 있나요?",
                "짝·모둠 활동에 즐겁게 참여하고 친구의 이야기를 잘 들었나요?",
            ],
            expected_responses=[],
            teaching_tip=f"다음 시간에는 '{plan.unit}' 단원의 다음 활동을 이어서 탐구해 보아요.",
        ),
    ]
    return SlideDeckSchema(
        deck_title=f"[{plan.subject}] {plan.unit} - {plan.topic}",
        subject=plan.subject,
        unit=plan.unit,
        topic=plan.topic,
        lesson_number=plan.lesson_number,
        grade=plan.grade,
        core_idea=plan.core_idea,
        slides=slides,
    )
