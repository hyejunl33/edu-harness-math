# EduHarness Math

초등 1~2학년 수학(핵심 프로토타입 단원: **시계 보기와 규칙 찾기**)을 위한 **교육철학·지도서 특화 FT-RAG + FT-Critic 하네스 기반 배움중심수업안 및 p5.js 인터랙티브 발표자료 생성 에이전트**.

## Core Architecture
1. **Pillar 1 — 교육철학·지도서 특화 Retriever FT**
   - 코퍼스: 피아제 구체적 조작기, 브루너 EIS, 딘즈 수학학습원리, 스켐프 관계적 이해, 프로이덴탈 RME, 반 힐레, 2022 개정 초등 1~2학년 수학 성취기준, 교사용 지도서 오개념·발문 전략, 현장 배움중심수업안 규범 (`data/corpus/pedagogy_math_corpus.jsonl`)
   - Contrastive 학습: `src/edu_harness/ml/train_retriever_lora.py` (`google/embeddinggemma-2` 또는 `BAAI/bge-m3` LoRA + Matryoshka 차원 절단) 및 CPU 로컬 Contrastive Metric Adapter (`src/edu_harness/ml/retriever_eval.py`)
2. **Pillar 2 — 배움중심수업안 & 발달적합성 Critic FT**
   - 현장 배움중심수업안 규칙(단원 핵심 아이디어 평서문, 총 40분, 저학년 발문 17~18개, 예상 반응 2개+, 유의점 1:1 매칭, 판서 3등분, 배움 확인 우수·수행·노력 3단계) + 구체적 조작기·EIS 적합성 채점
   - 학습/추론: `src/edu_harness/ml/train_critic_qlora.py` (`Qwen3-4B` / `Gemma-3-4B` QLoRA) + `PedagogicalCritic`
3. **Pillar 3 — Critic-Guided Refinement Harness & 3-Way Benchmark**
   - `Planner → FT-RAG → Draft Generator → FT-Critic 채점 → Refine Loop → p5.js 슬라이드` (`src/edu_harness/harness/orchestrator.py`)
   - Zero-shot vs Base RAG vs FT-RAG+FT-Critic 3-Way 비교 (`src/edu_harness/harness/benchmark.py`)
4. **Processing (p5.js) 인터랙티브 교구 슬라이드**
   - 기어 연동 모형시계(1:12 시침·분침 연동, 5분 색띠, 디지털 시각 토글, 목표 시각 미션) & 규칙 찾기 패턴 블록 위젯 (`src/edu_harness/slides/static/widgets.js`)

## Quickstart

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 테스트 & 타입/린트 검증
pytest -v
mypy src tests

# ML 정량 벤치마크 실행
python -m edu_harness.ml.run_benchmarks

# 웹 프로토타입 실행
uvicorn edu_harness.web.app:app --reload --port 7860
```

## GPU / Apple Silicon Fine-Tuning (Colab & M-series 32GB)

```bash
pip install -e ".[ml]"

# 1) Retriever LoRA Contrastive FT (google/embeddinggemma-2 / BAAI/bge-m3)
python -m edu_harness.ml.train_retriever_lora \
  --model-name google/embeddinggemma-2 \
  --mrl-dim 256 --epochs 8

# 2) Pedagogical Critic QLoRA FT (Qwen3-4B / Gemma-3-4B)
python -m edu_harness.ml.train_critic_qlora \
  --model-name Qwen/Qwen3-4B-Instruct-2507 \
  --epochs 5
```

## Hugging Face Spaces Deployment
- Docker Space 생성 후 본 레포지토리(`Dockerfile`, `requirements.txt`)를 그대로 푸시하면 포트 `7860`에서 자동 서빙됩니다.
- 선택적으로 `OPENAI_API_KEY` 환경변수를 설정하면 실시간 LLM 생성 모드로 동작하며, 미설정 시에도 RAG 근거 기반 `GroundedPedagogicalSynthesizer`로 전체 하네스와 p5.js 슬라이드를 시연할 수 있습니다.

자세한 기획은 [docs/PRD.md](docs/PRD.md), 현재 구현 현황 및 Mac mini 연동·배포 계획은 [docs/DEPLOYMENT_PLAN.md](docs/DEPLOYMENT_PLAN.md) 참고.
