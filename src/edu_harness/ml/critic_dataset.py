"""Build rubric-scored Critic fine-tuning dataset for elementary math lesson plans."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class CriticTrainingExample:
    """Instruction-tuning example pairing lesson plan text with rubric JSON target."""

    id: str
    lesson_text: str
    curriculum_alignment: int
    developmental_appropriateness: int
    eis_progression: int
    lesson_format_compliance: int
    overall_score: float
    passed: bool
    feedback: list[str]


_CRITIC_EXAMPLES: list[CriticTrainingExample] = [
    CriticTrainingExample(
        id="good-clock-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] 시계를 보고 시각을 '몇 시 몇 분'까지 읽을 수 있다. | "
            "핵심 아이디어: 시계의 짧은바늘과 긴바늘의 관계를 이해하여 시각을 정확히 읽고 생활에 활용한다. | "
            "수업자 의도: 피아제 구체적 조작기 학생이 모형시계를 직접 돌리는 작동적 활동(E)에서 5분 색띠 시각화(I)를 거쳐 시각 표기(S)로 나아간다. "
            "시침 경계 오류(2시 55분)를 기어 연동 관찰로 해결한다. 발문 17개, 유의점 1:1 매칭, 판서 3등분, 배움 확인 우수·수행·노력."
        ),
        curriculum_alignment=5,
        developmental_appropriateness=5,
        eis_progression=5,
        lesson_format_compliance=5,
        overall_score=5.0,
        passed=True,
        feedback=["구체적 조작기·EIS 흐름과 배움중심수업안 양식을 모두 충족함."],
    ),
    CriticTrainingExample(
        id="good-pattern-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수04-01] 물체, 무늬, 수 등의 배열에서 규칙을 찾아 표현할 수 있다. | "
            "핵심 아이디어: 생활 속 배열의 반복 마디를 찾아 규칙을 다양한 방법으로 표현한다. | "
            "수업자 의도: 구체물 패턴 블록 배열(E)과 p5.js 색·모양 시퀀스 탐색(I)으로 마디를 추상화하고 다음 시각 규칙(+15분)으로 연결(S). "
            "발문 18개, 예상 반응 3가지, 판서 3등분, 과정중심평가 3단계 완비."
        ),
        curriculum_alignment=5,
        developmental_appropriateness=5,
        eis_progression=5,
        lesson_format_compliance=5,
        overall_score=5.0,
        passed=True,
        feedback=["반복 마디 탐색에서 시각 규칙 확장이 구체적 조작기 수준에 적합함."],
    ),
    CriticTrainingExample(
        id="good-clock-02",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] | "
            "핵심 아이디어: 긴바늘의 5분 단위 눈금과 짧은바늘의 움직임을 연결하여 시각을 읽는다. | "
            "수업자 의도: 등교·급식 시간 등 실생활 맥락에서 출발(RME)해 모형시계 조작과 5씩 뛰어세기 색띠로 관계적 이해 유도. "
            "발문 16개, 유의점 1:1 대응, 판서 3등분, 우수·수행·노력 피드백 제시."
        ),
        curriculum_alignment=5,
        developmental_appropriateness=4,
        eis_progression=5,
        lesson_format_compliance=4,
        overall_score=4.5,
        passed=True,
        feedback=["생활 맥락과 5분 색띠 연결이 우수함. 발문을 17~18개로 1개 보강하면 더 좋음."],
    ),
    CriticTrainingExample(
        id="good-pattern-02",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수04-02] 자신이 정한 규칙에 따라 물체, 무늬, 수 등을 배열할 수 있다. | "
            "핵심 아이디어: 스스로 정한 규칙에 따라 물체와 수의 배열을 구성하고 설명한다. | "
            "수업자 의도: 정례와 비례(규칙이 깨진 배열)를 비교하고 짝과 손짓·블록으로 규칙을 직접 만들어 맞히는 활동. "
            "발문 17개, 예상 반응 2개 이상, 판서 3등분, 배움 확인 계획 3수준."
        ),
        curriculum_alignment=5,
        developmental_appropriateness=5,
        eis_progression=4,
        lesson_format_compliance=5,
        overall_score=4.75,
        passed=True,
        feedback=["정례/비례 대비 및 학생 주도 규칙 만들기가 구체적 조작기 특성에 부합함."],
    ),
    CriticTrainingExample(
        id="bad-abstract-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 핵심 아이디어: 시계를 읽는다. | "
            "수업자 의도: 추상적 공식 암기와 5의 단 곱셈식으로 빠르게 시각을 계산하게 지도한다. "
            "모형시계 조작 없이 칠판에 5x4=20 공식을 적어 암기시키고 문제지 20문제를 푼다. 발문 5개."
        ),
        curriculum_alignment=3,
        developmental_appropriateness=1,
        eis_progression=1,
        lesson_format_compliance=2,
        overall_score=1.75,
        passed=False,
        feedback=[
            "구체적 조작기 위반: 실물·시각적 조작(Enactive/Iconic) 없이 추상적 곱셈 공식 암기를 선행함.",
            "저학년 권장 발문 수(17~18개)에 크게 미달함(5개).",
        ],
    ),
    CriticTrainingExample(
        id="bad-abstract-02",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] | "
            "핵심 아이디어: 시각의 개념을 이해하고 기호로 빠르게 변환한다. | "
            "수업자 의도: 디지털 시계 숫자 변환과 각도 계산(30도*시+0.5도*분) 원리를 설명한다. "
            "활동1 공식 암기하기. 교사 설명 위주 강의식 진행. 발문 4개."
        ),
        curriculum_alignment=2,
        developmental_appropriateness=1,
        eis_progression=1,
        lesson_format_compliance=2,
        overall_score=1.5,
        passed=False,
        feedback=[
            "발달 부적합: 각도 비례식 등 중등 수준 추상 개념을 초등 2학년에 도입함.",
            "교사 강의 위주 전개로 학생 조작 및 EIS 단계가 누락됨.",
        ],
    ),
    CriticTrainingExample(
        id="bad-misconception-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] | "
            "핵심 아이디어: 아날로그 시계의 긴바늘과 짧은바늘 위치를 확인하여 시각을 읽는다. | "
            "수업자 의도: 정각과 30분 위주로만 기계적 반복 연습을 시키며, 2시 55분처럼 시침이 3에 가까운 경계 사례는 다루지 않는다. "
            "기어 연동 없이 시침과 분침이 따로 움직이는 종이 시계만 사용. 발문 8개."
        ),
        curriculum_alignment=3,
        developmental_appropriateness=2,
        eis_progression=2,
        lesson_format_compliance=2,
        overall_score=2.25,
        passed=False,
        feedback=[
            "시침-분침 1:12 기어 연동 및 시침 경계 오개념(2시 55분 vs 3시 55분) 지도 전략이 누락됨.",
            "저학년 발문 수 부족(8개) 및 시각적 스캐폴딩 미흡.",
        ],
    ),
    CriticTrainingExample(
        id="bad-format-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 핵심 아이디어: 학생들은 시계를 보고 몇 시 몇 분을 읽을 수 있다. | "
            "수업자 의도: 모형시계로 활동한다. 예상 학생 반응 1개만 제시, 유의점 생략, 판서 계획 미작성, 평가 계획 단일 등급."
        ),
        curriculum_alignment=3,
        developmental_appropriateness=3,
        eis_progression=3,
        lesson_format_compliance=1,
        overall_score=2.5,
        passed=False,
        feedback=[
            "배움중심수업안 양식 위반: 핵심 아이디어에 '~할 수 있다' 사용 금지(평서문 필수).",
            "판서 3등분, 유의점 1:1 매칭, 우수·수행·노력 3단계 평가 계획이 누락됨.",
        ],
    ),
    CriticTrainingExample(
        id="bad-eis-skip-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수04-01] | "
            "핵심 아이디어: 수 배열의 규칙을 공식을 통해 빠르게 찾는다. | "
            "수업자 의도: 구체물이나 그림 블록 없이 바로 등차수열 일반항식과 큰 수 뛰어세기 문제집 풀이를 진행한다. 발문 6개."
        ),
        curriculum_alignment=2,
        developmental_appropriateness=1,
        eis_progression=1,
        lesson_format_compliance=2,
        overall_score=1.5,
        passed=False,
        feedback=[
            "브루너 EIS 위반: 작동적(구체물)과 영상적(그림/색 블록) 단계를 건너뛰고 상징적 수식으로 직행함.",
            "교육과정 [2수04-01] 수준을 초과하는 추상적 수열 용어 사용.",
        ],
    ),
    CriticTrainingExample(
        id="bad-prompts-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] | "
            "핵심 아이디어: 모형시계 조작을 통해 몇 시 몇 분을 바르게 읽는다. | "
            "수업자 의도: 모형시계를 돌리고 색띠를 보며 시각을 읽는다. "
            "활동이 1개뿐이고 교사 발문이 '몇 시인가요?' 4개뿐이며 학생 반응과 오개념 피드백이 빈약하다."
        ),
        curriculum_alignment=4,
        developmental_appropriateness=3,
        eis_progression=3,
        lesson_format_compliance=1,
        overall_score=2.75,
        passed=False,
        feedback=[
            "발문 밀도 부족: 저학년 기준 17~18개 발문이 필요하나 4개에 불과함.",
            "학생의 다양한 오개념 예상 반응과 유의점이 불충분함.",
        ],
    ),
    CriticTrainingExample(
        id="bad-rote-01",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 핵심 아이디어: 구구단 5단을 암기하여 분을 계산한다. | "
            "수업자 의도: 5단 구구단을 10번 외운 뒤 시계 숫자에 5를 곱해 답을 적는 받아쓰기 시험만 30분 동안 본다. 발문 3개."
        ),
        curriculum_alignment=2,
        developmental_appropriateness=1,
        eis_progression=1,
        lesson_format_compliance=1,
        overall_score=1.25,
        passed=False,
        feedback=[
            "스켐프의 도구적 이해(기계적 암기)에 치우침. 긴바늘 작은 눈금 5칸 묶기 원리 탐색이 필요함.",
            "배움중심수업안 3단계 구조 및 발문·상호작용 기준 미달.",
        ],
    ),
    CriticTrainingExample(
        id="good-clock-03",
        lesson_text=(
            "단원: 시계 보기와 규칙 찾기 | 성취기준: [2수03-01] | "
            "핵심 아이디어: 모형시계의 바늘 움직임을 관찰하여 몇 시 몇 분을 읽고 시각을 나타낸다. | "
            "수업자 의도: p5.js 기어 연동 모형시계로 2시 55분 시침 경계를 먼저 조작(E)하고 5분 색띠로 5씩 묶어 세기(I) 후 디지털 시각으로 확인(S). "
            "발문 17개, 활동당 예상 반응 2~3개, 유의점 1:1 매칭, 판서 3등분, 배움 확인 우수·수행·노력."
        ),
        curriculum_alignment=5,
        developmental_appropriateness=5,
        eis_progression=5,
        lesson_format_compliance=5,
        overall_score=5.0,
        passed=True,
        feedback=["기어 연동 조작과 5분 색띠 스캐폴딩이 2시 55분 경계 오개념 해결에 효과적임."],
    ),
]


def build_critic_dataset() -> list[CriticTrainingExample]:
    """Return curated exemplar & perturbed lesson-plan rubric training examples."""
    return list(_CRITIC_EXAMPLES)


def export_critic_jsonl(output_path: str | Path) -> Path:
    """Export instruction-tuning JSONL formatted for Qwen3-4B / Gemma-3-4B QLoRA/MLX FT."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    examples = build_critic_dataset()
    with out.open("w", encoding="utf-8") as fh:
        for ex in examples:
            target_json = json.dumps(
                {
                    "scores": {
                        "curriculum_alignment": ex.curriculum_alignment,
                        "developmental_appropriateness": ex.developmental_appropriateness,
                        "eis_progression": ex.eis_progression,
                        "lesson_format_compliance": ex.lesson_format_compliance,
                    },
                    "overall_score": ex.overall_score,
                    "passed": ex.passed,
                    "feedback": ex.feedback,
                },
                ensure_ascii=False,
            )
            record = {
                "id": ex.id,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "당신은 초등 1~2학년 수학과 배움중심수업안 및 구체적 조작기·브루너 EIS "
                            "발달적합성을 평가하는 교육학 Critic 모델이다. JSON으로만 답하라."
                        ),
                    },
                    {"role": "user", "content": ex.lesson_text},
                    {"role": "assistant", "content": target_json},
                ],
                "raw": asdict(ex),
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return out
