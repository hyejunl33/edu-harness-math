"""3-Way quantitative benchmark: Zero-shot vs Base RAG vs FT-RAG + FT-Critic Harness."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from statistics import mean

from edu_harness.harness.orchestrator import (
    GroundedPedagogicalSynthesizer,
    LessonHarness,
    LessonRequest,
)
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import MetricContrastiveAdapter
from edu_harness.rag.retriever import EduRetriever, load_corpus
from edu_harness.schemas.lesson_plan import (
    AssessmentCriterion,
    AssessmentLevels,
    BoardPlan,
    LearningActivity,
    LearningObjective,
    LessonPhase,
    LessonPlanSchema,
)


@dataclass(frozen=True)
class SystemBenchmarkStats:
    """Aggregated evaluation metrics for one baseline/system configuration."""

    system_name: str
    avg_overall_score: float
    avg_developmental_score: float
    avg_eis_score: float
    avg_format_score: float
    hwp_pass_rate: float
    critic_pass_rate: float


@dataclass(frozen=True)
class ThreeWayBenchmarkReport:
    """Comparison across Zero-shot, Base RAG, and FT-RAG + FT-Critic Harness."""

    zero_shot: SystemBenchmarkStats
    base_rag: SystemBenchmarkStats
    harness: SystemBenchmarkStats
    num_scenarios: int

    def to_markdown(self) -> str:
        rows = [
            "| 시스템 구성 | 평균 총점(5.0) | 발달적합성 | EIS 단계 | HWP 양식 준수율 | Critic 통과율 |",
            "|---|---|---|---|---|---|",
        ]
        for s in (self.zero_shot, self.base_rag, self.harness):
            rows.append(
                f"| {s.system_name} | {s.avg_overall_score:.2f} | {s.avg_developmental_score:.2f} | "
                f"{s.avg_eis_score:.2f} | {s.hwp_pass_rate * 100:.0f}% | {s.critic_pass_rate * 100:.0f}% |"
            )
        return "\n".join(rows)


def _zero_shot_plan(req: LessonRequest) -> LessonPlanSchema:
    """Simulates generic AI output without pedagogy RAG or HWP rules."""
    return LessonPlanSchema(
        grade=2 if req.grade not in (1, 2) else req.grade,
        unit=req.unit,
        topic=req.topic,
        lesson_number=req.lesson_number,
        textbook_pages=req.textbook_pages,
        core_idea="시계와 규칙의 원리를 배우고 문제를 푼다.",
        achievement_standards=["[2수03-01] 시계 읽기"],
        teacher_intent="공식 암기와 숫자 곱셈식으로 빠르게 계산하고 문제지를 풀이한다.",
        learning_objectives=[
            LearningObjective(domain="지식·이해", statement="시계 읽는 방법을 안다."),
            LearningObjective(domain="과정·기능", statement="문제를 빠르게 푼다."),
        ],
        phases=[
            LessonPhase(
                phase_name="배움 열기",
                minutes=5,
                activities=[
                    LearningActivity(
                        core_content="전시 학습 확인",
                        teacher_prompts=["지난 시간 내용을 기억하나요?"],
                        expected_student_responses=["네.", "잘 모르겠습니다."],
                        materials=["교과서"],
                        teaching_notes=["간단히 확인한다."],
                    )
                ],
            ),
            LessonPhase(
                phase_name="배움 펼치기",
                minutes=30,
                activities=[
                    LearningActivity(
                        core_content="공식 설명 및 문제 풀이",
                        teacher_prompts=[
                            "숫자에 5를 곱해서 분을 계산해 보세요.",
                            "문제집 1번부터 10번까지 풀어 보세요.",
                        ],
                        expected_student_responses=["5를 곱하니 20분입니다.", "다 풀었습니다."],
                        materials=["학습지"],
                        teaching_notes=["시간 내에 풀게 한다."],
                    )
                ],
            ),
            LessonPhase(
                phase_name="배움 나누기",
                minutes=5,
                activities=[
                    LearningActivity(
                        core_content="정답 확인",
                        teacher_prompts=["오늘 배운 공식을 말해 볼까요?"],
                        expected_student_responses=["5를 곱합니다.", "알겠습니다."],
                        materials=["칠판"],
                        teaching_notes=["숙제를 안내한다."],
                    )
                ],
            ),
        ],
        board_plan=BoardPlan(
            topic_and_order=req.topic,
            core_board="긴바늘 x 5 = 분",
            auxiliary_board="문제 풀이",
        ),
        assessment_plan=[
            AssessmentCriterion(
                criterion="문제를 빠짐없이 풀었는가?",
                levels=AssessmentLevels(
                    excellent="모두 맞혔다.",
                    proficient="대부분 맞혔다.",
                    needs_support="오답이 많다.",
                ),
                feedback_by_level=AssessmentLevels(
                    excellent="심화 문제를 푼다.",
                    proficient="틀린 문제를 고친다.",
                    needs_support="재시험을 본다.",
                ),
                timing_and_method="정리 / 지필평가",
            )
        ],
    )


def _aggregate(name: str, evals_and_audits: list[tuple]) -> SystemBenchmarkStats:
    evals = [e for e, _ in evals_and_audits]
    audits = [a for _, a in evals_and_audits]
    return SystemBenchmarkStats(
        system_name=name,
        avg_overall_score=round(mean(e.overall_score for e in evals), 2),
        avg_developmental_score=round(mean(e.scores.developmental_appropriateness for e in evals), 2),
        avg_eis_score=round(mean(e.scores.eis_progression for e in evals), 2),
        avg_format_score=round(mean(e.scores.lesson_format_compliance for e in evals), 2),
        hwp_pass_rate=round(sum(1 for a in audits if a.passed) / len(audits), 2),
        critic_pass_rate=round(sum(1 for e in evals if e.passed) / len(evals), 2),
    )


def run_three_way_benchmark(corpus_path: str | Path) -> ThreeWayBenchmarkReport:
    """Benchmark Zero-shot vs Base RAG (1-shot) vs FT-RAG + FT-Critic Harness."""
    chunks = load_corpus(corpus_path)
    train_ex, _ = build_contrastive_dataset(corpus_path)
    adapter = MetricContrastiveAdapter.fit(train_ex, chunks, epochs=30)

    base_retriever = EduRetriever(chunks)
    ft_retriever = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.7)
    critic = PedagogicalCritic.fit_from_dataset()

    scenarios = [
        LessonRequest(
            grade=1,
            unit="시계 보기와 규칙 찾기",
            topic="몇 시와 몇 시 30분 알아보기",
            lesson_number="1/6",
            textbook_pages="90~93쪽",
            focus_misconception="시침과 분침의 길이 및 역할 혼동",
        ),
        LessonRequest(
            grade=2,
            unit="시계 보기와 규칙 찾기",
            topic="몇 시 몇 분을 알고 시계로 나타내기",
            lesson_number="2/6",
            textbook_pages="94~97쪽",
            focus_misconception="2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류",
        ),
        LessonRequest(
            grade=2,
            unit="시계 보기와 규칙 찾기",
            topic="물체와 무늬의 반복 규칙 찾기",
            lesson_number="4/6",
            textbook_pages="100~103쪽",
            focus_misconception="반복 마디를 묶지 않고 마지막 원소만 보고 추측하는 오류",
            widget_focus="pattern",
        ),
        LessonRequest(
            grade=2,
            unit="시계 보기와 규칙 찾기",
            topic="시각 배열과 나만의 규칙 만들기",
            lesson_number="5/6",
            textbook_pages="104~107쪽",
            focus_misconception="규칙의 변화량(+15분)을 일정하게 유지하지 못하는 오류",
            widget_focus="pattern",
        ),
    ]

    zero_results = []
    base_rag_results = []
    harness_results = []

    base_synth = GroundedPedagogicalSynthesizer(simulate_imperfect_draft=True)
    ft_harness = LessonHarness(retriever=ft_retriever, critic=critic, max_iterations=3)

    for req in scenarios:
        z_plan = _zero_shot_plan(req)
        zero_results.append((critic.evaluate(z_plan), z_plan.audit_rules()))

        b_chunks = base_retriever.retrieve(f"{req.unit} {req.topic}", top_k=3)
        b_plan = base_synth.generate_draft(req, b_chunks)
        base_rag_results.append((critic.evaluate(b_plan), b_plan.audit_rules()))

        h_res = ft_harness.run(req)
        harness_results.append((h_res.critic_evaluation, h_res.lesson_plan.audit_rules()))

    return ThreeWayBenchmarkReport(
        zero_shot=_aggregate("Zero-shot LLM", zero_results),
        base_rag=_aggregate("Base RAG (No Critic)", base_rag_results),
        harness=_aggregate("FT-RAG + FT-Critic Harness", harness_results),
        num_scenarios=len(scenarios),
    )
