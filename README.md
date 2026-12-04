# EduHarness AI · Sakura Tech Studio

초등 1~6학년 전 교과(수학·과학·도덕·국어·사회·통합교과·영어) 자연어 입력 기반 **2022 개정 교육과정 + AI-Hub #71855 FT-RAG + MLX LoRA Critic 하네스** 배움중심수업안(HWP→A4 PDF) 및 **Processing (`p5.js` 3D WEBGL / 2D)** 인터랙티브 수업 발표자료 생성 스튜디오.

## Core Architecture
1. **Natural-Language-First Stage-0 Curriculum Grounding & 3-Stage Provenance FT-RAG**
   - 고정 드롭다운 없이 교사의 자유 자연어 입력만으로 과목·학년·단원·2022 성취기준 코드·최적 Processing 교구를 자동 매칭 (`src/edu_harness/harness/orchestrator.py`)
   - 코퍼스(48 chunks): 2022 개정 초등 전 교과 성취기준 + 초등 교수학습이론 + **AI-Hub #71855(교과 단계별 교과 데이터, 12 chunks)** + 현장 지도서 오개념
   - **Apple M6 32GB LoRA Contrastive FT (`google/embeddinggemma-2`, 2.09M/746.5M = 0.28% trainable, InfoNCE Loss `3.6948 → 0.5105`)**
2. **HWP 규범 엄격 하네스 & Apple Silicon MLX LoRA Critic + A4 PDF 출력**
   - 현장 HWP 메모 규칙(핵심 아이디어 평서문, 총 40분, 발문 17~18개, 예상 반응 2개+, 유의점 매칭, 판서 3등분, 배움 확인 우수·수행·노력 3단계) 강제 및 A4 PDF 출력 (`POST /api/lesson-plan/pdf`)
   - **Apple M6 32GB MLX LoRA Critic (`mlx-community/Qwen3-4B-Instruct-2507-4bit`, 7.34M/4.02B = 0.182% trainable, 840 tok/s, Val Loss `3.895 → 1.383`)** + 결정론적 HWP 감사 하이브리드
3. **Zero-RAM Distributed LAN Offload (Linux Dev Laptop ↔ Mac mini M6 32GB)**
   - Mac mini M6(`scripts/run_mac_worker.sh`, `:8095`)가 `EmbeddingGemma-2 LoRA`(`/v1/embeddings`)와 `Qwen3-4B MLX LoRA Critic`(`/v1/critic/score`)을 서빙하고, 경량 클라이언트는 HTTP 오프로드(`EDU_MAC_ML_URL`)로 RAM 부담 없이 동작
4. **Universal Processing (`p5.js` 3D WEBGL & 2D) 1440×900 파스텔 수업 발표자료**
   - 표지 → 배움 열기 → 목표·순서 → 활동 1(3D WEBGL 기어 시계 / 3D 패턴 블록 / **전 교과 3D 개념 프리즘**) → 활동 2(2D 정밀 조작 / **전 교과 2D 탐구·분류 보드**) → 활동 3(오개념 타파 미션) → 배움 정리·판서 3등분

## Real Apple M6 32GB Quantitative Experiments (`data/processed/experiments_report.json`)

### Experiment 1 — Contrastive Retriever FT vs Base (48 chunks, Held-out K=5)
| Retriever | Recall@5 | MRR | nDCG@5 |
|---|---|---|---|
| Base Lexical TF-IDF | `0.7500` | `0.6562` | `0.6788` |
| **FT `google/embeddinggemma-2` LoRA (M6 MPS)** | **`1.0000` (+0.250)** | **`0.9375` (+0.281)** | **`0.9539` (+0.275)** |

### Experiment 3 — 3-Way End-to-End Ablation (Scored by Live M6 `Qwen3-4B MLX LoRA Critic + HWP Audit`)
| System | Overall (5.0) | Developmental | EIS | Format | HWP Pass | Critic Pass |
|---|---|---|---|---|---|---|
| Zero-shot LLM | `1.75` | `1.0` | `1.0` | `2.0` | `0%` | `0%` |
| Base RAG (No Critic) | `4.25` | `5.0` | `5.0` | `2.0` | `0%` | `0%` |
| **FT-RAG + FT-Critic Harness** | **`5.00`** | **`5.0`** | **`5.0`** | **`5.0`** | **`100%`** | **`100%`** |

### Experiment 4 — Distributed LAN Latency (Laptop ↔ Mac mini M6)
- FT-RAG Retrieval (`EmbeddingGemma-2 LoRA` over LAN): **`246.87 ms`**
- Full Refinement Harness E2E (2 Critic iterations + 7 slides + HWP HTML): **`7,640.59 ms`**

## Quickstart

```bash
# 1) Mac mini (Apple Silicon 32GB) ML Worker 실행
./scripts/run_mac_worker.sh   # listens on 0.0.0.0:8095

# 2) 웹 스튜디오 실행 (자동으로 .env의 EDU_MAC_ML_URL 연동)
uvicorn edu_harness.web.app:app --host 127.0.0.1 --port 7860

# 3) 4종 실험 일괄 실행
python -m edu_harness.ml.run_experiments
```

## References (AI / ML Literature Only)
- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (NeurIPS)
- Hu et al. (2022), *LoRA: Low-Rank Adaptation of Large Language Models* (ICLR)
- Dettmers et al. (2023), *QLoRA: Efficient Finetuning of Quantized LLMs* (NeurIPS)
- Madaan et al. (2023), *Self-Refine: Iterative Refinement with Self-Feedback* (NeurIPS)
- Karpukhin et al. (2020), *Dense Passage Retrieval for Open-Domain Question Answering* (EMNLP)

자세한 기획은 [docs/PRD.md](docs/PRD.md), Mac mini M6 실측 연동 현황 및 HF Spaces 배포 절차는 [docs/DEPLOYMENT_PLAN.md](docs/DEPLOYMENT_PLAN.md) 참고.
