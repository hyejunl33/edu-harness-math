"""Tests for interactive p5.js slide deck HTML renderer."""

from edu_harness.schemas import (
    Clock3DWidgetConfig,
    ClockWidgetConfig,
    Pattern3DWidgetConfig,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)
from edu_harness.slides.renderer import render_slide_deck_html


def test_render_slide_deck_html_embeds_3d_and_2d_p5_widgets() -> None:
    deck = SlideDeckSchema(
        deck_title="2학년 2학기 시계 보기와 규칙 찾기",
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분 읽기와 시각 규칙",
        slides=[
            Slide(
                slide_number=1,
                slide_kind="activity",
                phase="배움 펼치기",
                badge="[활동 1] 3D 모형시계",
                title="긴바늘과 짧은바늘의 3D 기어 약속",
                teacher_script="3D 모형시계를 마우스로 돌려보며 기어를 관찰합시다.",
                bullet_points=["긴바늘 1바퀴 = 60분", "짧은바늘 1칸 = 1시간"],
                p5_widget=Clock3DWidgetConfig(hour=2, minute=15, show_gears=True, show_5min_bands=True),
            ),
            Slide(
                slide_number=2,
                slide_kind="activity",
                phase="배움 펼치기",
                badge="[활동 2] 시계 미션",
                title="2시 55분과 3시 15분 구분하기",
                teacher_script="긴바늘을 움직여 3시 15분을 만들어 봅시다.",
                p5_widget=ClockWidgetConfig(
                    hour=2,
                    minute=55,
                    gear_coupled=True,
                    show_5min_bands=True,
                    show_digital=False,
                    interactive_mode="set_time",
                    target_hour=3,
                    target_minute=15,
                ),
            ),
            Slide(
                slide_number=3,
                slide_kind="activity",
                phase="배움 펼치기",
                badge="[활동 3] 3D 규칙 찾기",
                title="3D 블록 규칙을 찾아 빈칸을 채워요",
                teacher_script="어떤 규칙으로 입체 블록이 반복되나요?",
                p5_widget=Pattern3DWidgetConfig(
                    sequence=["circle:red", "square:blue", "triangle:yellow", "circle:red"],
                    hidden_indices=[3],
                    options=["circle:red", "square:blue", "triangle:yellow"],
                ),
            ),
            Slide(
                slide_number=4,
                slide_kind="activity",
                phase="배움 펼치기",
                badge="[활동 3] 2D 규칙",
                title="도형 배열 규칙 확인",
                teacher_script="빈칸을 선택해 봅시다.",
                p5_widget=PatternWidgetConfig(
                    pattern_type="shape_color",
                    sequence=["circle:red", "square:blue", "circle:red"],
                    hidden_indices=[2],
                    options=["circle:red", "square:blue"],
                ),
            ),
        ],
    )

    html = render_slide_deck_html(deck)

    assert "<!DOCTYPE html>" in html
    assert "p5.min.js" in html
    assert "#presentation-viewport" in html
    assert '"widget_type": "clock3d"' in html
    assert '"widget_type": "pattern3d"' in html
    assert '"widget_type": "clock"' in html
    assert '"widget_type": "pattern"' in html
    assert "mountWidgetForSlide" in html
