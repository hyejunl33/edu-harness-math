"""Pydantic schemas for interactive 1440x900 pastel slides with universal 3D/2D p5.js widgets."""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field


class ClockWidgetConfig(BaseModel):
    """Configuration for the p5.js 2D gear-coupled model clock widget."""

    widget_type: Literal["clock"] = "clock"
    hour: int = Field(default=3, ge=1, le=12)
    minute: int = Field(default=0, ge=0, le=59)
    gear_coupled: bool = Field(
        default=True, description="분침 회전 시 시침 1:12 기어비 연동 여부"
    )
    show_5min_bands: bool = Field(
        default=True, description="5분 단위 색띠 시각적 스캐폴딩 표시 여부"
    )
    show_digital: bool = Field(
        default=False, description="디지털 시각 표시 여부 (발문용 숨김 지원)"
    )
    interactive_mode: Literal["explore", "set_time", "read_time"] = "explore"
    target_hour: int | None = Field(default=None, ge=1, le=12)
    target_minute: int | None = Field(default=None, ge=0, le=59)


class Clock3DWidgetConfig(BaseModel):
    """Configuration for the p5.js WEBGL 3D gear-coupled model clock."""

    widget_type: Literal["clock3d"] = "clock3d"
    hour: int = Field(default=2, ge=1, le=12)
    minute: int = Field(default=15, ge=0, le=59)
    show_gears: bool = True
    show_5min_bands: bool = True


class PatternWidgetConfig(BaseModel):
    """Configuration for the p5.js 2D pattern-finding block widget."""

    widget_type: Literal["pattern"] = "pattern"
    pattern_type: Literal["shape_color", "number_sequence", "clock_sequence"] = (
        "shape_color"
    )
    sequence: list[str] = Field(
        ..., min_length=3, description="규칙 배열 항목"
    )
    hidden_indices: list[int] = Field(
        default_factory=list, description="학생이 맞출 빈칸 인덱스"
    )
    options: list[str] = Field(
        default_factory=list, description="선택지 목록"
    )


class Pattern3DWidgetConfig(BaseModel):
    """Configuration for the p5.js WEBGL 3D geometric block pattern widget."""

    widget_type: Literal["pattern3d"] = "pattern3d"
    sequence: list[str] = Field(..., min_length=3)
    hidden_indices: list[int] = Field(default_factory=list)
    options: list[str] = Field(default_factory=list)


class Concept3DNode(BaseModel):
    """Single 3D interactive concept node for universal multi-subject p5.js WEBGL prism."""

    label: str = Field(..., min_length=1)
    detail: str = Field(..., min_length=2)
    color: str = "#E56E94"


class Concept3DWidgetConfig(BaseModel):
    """Universal p5.js WEBGL 3D concept constellation/prism widget for any subject."""

    widget_type: Literal["concept3d"] = "concept3d"
    center_label: str = Field(..., min_length=1)
    nodes: list[Concept3DNode] = Field(..., min_length=3)
    auto_spin: bool = True


class InquiryCardItem(BaseModel):
    """Single interactive card item for the 2D universal classroom sorting/inquiry canvas."""

    label: str = Field(..., min_length=1)
    correct_bucket: int = Field(..., ge=0, le=1)
    explanation: str = ""


class InteractiveBoardWidgetConfig(BaseModel):
    """Universal p5.js 2D interactive card classification & inquiry board for any subject."""

    widget_type: Literal["interactive_board"] = "interactive_board"
    title: str = Field(..., min_length=2)
    buckets: list[str] = Field(..., min_length=2, max_length=2)
    items: list[InquiryCardItem] = Field(..., min_length=2)


P5WidgetConfig = Annotated[
    Union[
        ClockWidgetConfig,
        Clock3DWidgetConfig,
        PatternWidgetConfig,
        Pattern3DWidgetConfig,
        Concept3DWidgetConfig,
        InteractiveBoardWidgetConfig,
    ],
    Field(discriminator="widget_type"),
]


class Slide(BaseModel):
    """Single presentation slide aligned with a LessonPlanSchema phase."""

    slide_number: int = Field(..., ge=1)
    slide_kind: Literal["cover", "opener", "objectives", "activity", "summary"] = "activity"
    phase: Literal["표지", "배움 열기", "배움 펼치기", "배움 나누기"]
    badge: str = ""
    title: str = Field(..., min_length=2)
    subtitle: str = ""
    teacher_script: str = Field(..., min_length=5, description="교사 발문/진행 대본")
    bullet_points: list[str] = Field(default_factory=list)
    expected_responses: list[str] = Field(default_factory=list)
    teaching_tip: str = ""
    p5_widget: P5WidgetConfig | None = None


class SlideDeckSchema(BaseModel):
    """Full interactive slide deck generated alongside a LessonPlanSchema."""

    deck_title: str = Field(..., min_length=2)
    subject: str = "수학"
    unit: str = Field(..., min_length=2)
    topic: str = Field(..., min_length=2)
    lesson_number: str = "2/6"
    grade: int = 2
    core_idea: str = ""
    slides: list[Slide] = Field(..., min_length=1)
