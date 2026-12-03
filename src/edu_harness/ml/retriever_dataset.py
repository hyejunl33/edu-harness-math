"""Build contrastive training/evaluation pairs with hard negatives for pedagogy RAG."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from edu_harness.rag.retriever import load_corpus


@dataclass(frozen=True)
class ContrastiveExample:
    """One query paired with target positive chunk id and hard negative chunk ids."""

    query: str
    positive_id: str
    hard_negative_ids: list[str]
    intent_tag: str


_TRAIN_EXAMPLES: list[ContrastiveExample] = [
    ContrastiveExample(
        query="초등 저학년 수업에서 기호나 숫자 식만 먼저 가르치지 말고 실물을 손으로 만져보게 해야 하는 이론적 근거는?",
        positive_id="piaget-01",
        hard_negative_ids=["curr-clock-01", "template-rule-01"],
        intent_tag="pedagogy_foundation",
    ),
    ContrastiveExample(
        query="모형시계 직접 조작에서 색띠 그림을 거쳐 시각 기호 표기로 나아가는 3단계 표상 전환 원리는?",
        positive_id="bruner-01",
        hard_negative_ids=["guide-clock-misconception-01", "curr-clock-01"],
        intent_tag="eis_progression",
    ),
    ContrastiveExample(
        query="같은 시각 개념을 아날로그 시계, 색띠 원판, 수 배열 등 여러 교구 형태로 다양하게 제시해야 하는 이유는?",
        positive_id="dienes-01",
        hard_negative_ids=["vanhiele-01", "curr-pattern-01"],
        intent_tag="perceptual_variability",
    ),
    ContrastiveExample(
        query="분침 숫자에 5를 곱하는 암기 대신 시침과 분침 회전 원리를 연결해 이해시키는 교육학 관점은?",
        positive_id="skemp-01",
        hard_negative_ids=["guide-clock-misconception-02", "curr-clock-01"],
        intent_tag="relational_understanding",
    ),
    ContrastiveExample(
        query="등교 시각이나 급식 시간 같은 학생 생활 경험에서 출발해 수학 개념으로 끌어올리는 수업 설계 원리는?",
        positive_id="freudenthal-01",
        hard_negative_ids=["piaget-01", "guide-pattern-01"],
        intent_tag="realistic_math",
    ),
    ContrastiveExample(
        query="저학년 도형·무늬 수업에서 엄밀한 정의를 외우게 하기보다 정례와 비례를 직관적으로 구별하게 해야 하는 수준 이론은?",
        positive_id="vanhiele-01",
        hard_negative_ids=["guide-shape-01", "curr-pattern-01"],
        intent_tag="geometric_level",
    ),
    ContrastiveExample(
        query="2학년 시각 단원 성취기준과 정각·30분에서 5분·1분 단위로 넘어가는 위계는?",
        positive_id="curr-clock-01",
        hard_negative_ids=["guide-clock-prompt-01", "bruner-01"],
        intent_tag="curriculum_clock",
    ),
    ContrastiveExample(
        query="물체나 수 배열의 반복 마디를 찾고 자신만의 규칙으로 표현하는 교육과정 성취기준은?",
        positive_id="curr-pattern-01",
        hard_negative_ids=["guide-pattern-01", "dienes-01"],
        intent_tag="curriculum_pattern",
    ),
    ContrastiveExample(
        query="짧은바늘이 3 숫자 바로 옆에 있어서 2시 55분을 3시 55분으로 착각하는 아이를 어떻게 지도할까?",
        positive_id="guide-clock-misconception-01",
        hard_negative_ids=["guide-clock-misconception-02", "curr-clock-01"],
        intent_tag="misconception_hour_boundary",
    ),
    ContrastiveExample(
        query="긴바늘이 4를 가리킬 때 20분이 아니라 4분이라고 읽는 학생에게 어떤 시각적 스캐폴딩이 필요한가?",
        positive_id="guide-clock-misconception-02",
        hard_negative_ids=["guide-clock-misconception-01", "skemp-01"],
        intent_tag="misconception_minute_scale",
    ),
    ContrastiveExample(
        query="아이들이 모형시계를 돌리며 바늘 간 관계를 스스로 말로 설명하게 끌어내는 교사 질문 예시는?",
        positive_id="guide-clock-prompt-01",
        hard_negative_ids=["template-rule-01", "piaget-01"],
        intent_tag="prompting_strategy",
    ),
    ContrastiveExample(
        query="규칙 찾기 활동에서 색·모양 반복 다음 단계로 시각 변화나 수 규칙으로 확장할 때 유의점은?",
        positive_id="guide-pattern-01",
        hard_negative_ids=["curr-pattern-01", "vanhiele-01"],
        intent_tag="pattern_scaffolding",
    ),
    ContrastiveExample(
        query="개념학습 모형에서 학생들이 핵심 성질을 스스로 추상화하도록 비례 예시를 배치하는 방법은?",
        positive_id="guide-shape-01",
        hard_negative_ids=["vanhiele-01", "dienes-01"],
        intent_tag="concept_attainment",
    ),
    ContrastiveExample(
        query="금부초 배움중심수업안에서 단원 핵심 아이디어 서술 문체와 저학년 발문 개수, 판서·평가 기준은?",
        positive_id="template-rule-01",
        hard_negative_ids=["curr-clock-01", "freudenthal-01"],
        intent_tag="lesson_plan_rules",
    ),
]

_EVAL_EXAMPLES: list[ContrastiveExample] = [
    ContrastiveExample(
        query="구체적 조작기 아이에게 추상적 수식 대신 만질 수 있는 시계 교구가 먼저 필요한 발달적 이유",
        positive_id="piaget-01",
        hard_negative_ids=["skemp-01", "curr-clock-01"],
        intent_tag="pedagogy_foundation",
    ),
    ContrastiveExample(
        query="실물 모형 조작 → 색띠 시각 모델 → 숫자 표기로 넘어가는 단계적 표상 수업 흐름",
        positive_id="bruner-01",
        hard_negative_ids=["dienes-01", "freudenthal-01"],
        intent_tag="eis_progression",
    ),
    ContrastiveExample(
        query="아동이 2시 50분쯤을 3시 50분으로 잘못 말할 때 시침 이동 궤적으로 교정하는 방법",
        positive_id="guide-clock-misconception-01",
        hard_negative_ids=["guide-clock-misconception-02", "skemp-01"],
        intent_tag="misconception_hour_boundary",
    ),
    ContrastiveExample(
        query="긴바늘이 4에 있는데 몇 시 4분이라고 대답하는 학생에게 5분 뛰어세기 돕기",
        positive_id="guide-clock-misconception-02",
        hard_negative_ids=["guide-clock-misconception-01", "curr-clock-01"],
        intent_tag="misconception_minute_scale",
    ),
    ContrastiveExample(
        query="배움중심수업안 핵심 아이디어에 '~할 수 있다'를 쓰면 안 되는 이유와 판서 3등분 규격",
        positive_id="template-rule-01",
        hard_negative_ids=["guide-clock-prompt-01", "curr-pattern-01"],
        intent_tag="lesson_plan_rules",
    ),
    ContrastiveExample(
        query="반복되는 마디를 찾아 말이나 동작, 15분씩 커지는 시계 배열로 규칙을 확장하는 지도법",
        positive_id="guide-pattern-01",
        hard_negative_ids=["curr-pattern-01", "bruner-01"],
        intent_tag="pattern_scaffolding",
    ),
    ContrastiveExample(
        query="생활 속 등교·급식 시간 이야기로 수평적 수학화를 유도하는 초등 수업 철학",
        positive_id="freudenthal-01",
        hard_negative_ids=["piaget-01", "guide-shape-01"],
        intent_tag="realistic_math",
    ),
    ContrastiveExample(
        query="5를 곱하라고 외우게 하지 않고 시침과 분침의 회전 비례를 깨닫게 하는 관계적 이해",
        positive_id="skemp-01",
        hard_negative_ids=["piaget-01", "guide-clock-misconception-02"],
        intent_tag="relational_understanding",
    ),
]


def build_contrastive_dataset(
    corpus_path: str | Path,
) -> tuple[list[ContrastiveExample], list[ContrastiveExample]]:
    """Build verified train and held-out eval contrastive examples from the corpus."""
    chunk_ids = {c.id for c in load_corpus(corpus_path)}
    for ex in _TRAIN_EXAMPLES + _EVAL_EXAMPLES:
        if ex.positive_id not in chunk_ids:
            raise ValueError(f"Unknown positive_id in dataset spec: {ex.positive_id}")
        unknown_negs = [nid for nid in ex.hard_negative_ids if nid not in chunk_ids]
        if unknown_negs:
            raise ValueError(f"Unknown hard_negative_ids in dataset spec: {unknown_negs}")
    return list(_TRAIN_EXAMPLES), list(_EVAL_EXAMPLES)


def export_contrastive_jsonl(
    corpus_path: str | Path,
    output_dir: str | Path,
) -> tuple[Path, Path]:
    """Export train/eval triples with full passage text for HF LoRA fine-tuning."""
    chunks_by_id = {c.id: c for c in load_corpus(corpus_path)}
    train, eval_set = build_contrastive_dataset(corpus_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    train_path = out / "retriever_train.jsonl"
    eval_path = out / "retriever_eval.jsonl"

    for examples, file_path in ((train, train_path), (eval_set, eval_path)):
        with file_path.open("w", encoding="utf-8") as fh:
            for ex in examples:
                row = {
                    **asdict(ex),
                    "positive_text": chunks_by_id[ex.positive_id].text,
                    "hard_negative_texts": [
                        chunks_by_id[nid].text for nid in ex.hard_negative_ids
                    ],
                }
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return train_path, eval_path
