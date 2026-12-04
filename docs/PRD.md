# PRD: 초등 1~2학년 수학 배움중심수업안 & 3D/2D p5.js 발표자료 하네스 에이전트 (`EduHarness Math`)

## 1. 문제 정의 & 배경: 왜 Zero-shot AI로는 불가능한가?
- **Zero-shot AI 생성의 구조적 한계**:
  - 일반 LLM이나 기존 교육용 챗봇(엘리스 헬피챗 등)을 **Zero-shot**으로 호출하면, ① **2022 개정 교육과정 성취기준 해설**, ② **초등교육론·수학교육론(피아제 구체적 조작기, 브루너 EIS, 비고츠키 ZPD, 딘즈, 스켐프, 프로이덴탈 RME, 반 힐레)**, ③ **아동 대표 오개념(예: 2시 55분 시침 경계 오류)**, ④ **현장 HWP 배움중심수업안 양식 메모 규범**에 대한 **RAG 컨텍스트와 도메인 제약이 전혀 주입되지 않는다.**
  - 그 결과 Zero-shot 출력물은 *"시계 숫자에 5를 곱해 분을 계산하세요"*, *"문제집 10문제를 푸세요"* 같은 **도구적·추상적 암기 중심 수업안**이 되거나, 저학년 권장 발문 수(17~18개)·유의점 매칭·핵심 아이디어 평서문·판서 3등분·배움 확인 3단계 등 **현장 수업안 형식을 위반**해 교사가 실수업에 그대로 사용할 수 없는 결과물이 생성된다.
- **해결 전략 (신뢰할 수 있는 데이터셋 RAG + ML 정량 메트릭 + 엄격 HWP 하네스)**:
  1. **신뢰 계층 기반 멀티소스 RAG 코퍼스 구축**: 출처가 불분명한 웹 텍스트 대신, **검증된 1차 원전 교육론(`T1_Pedagogy_Theory`)**, **교육부 2022 개정 수학과 교육과정 고시(`T1_Curriculum_Law`)**, **현장 금부초 배움중심수업안 HWP 메모 규범(`T1_School_Spec`)**, **AI-Hub 71855 「교과 단계별 교과 데이터」(`T2_AIHub_71855`)**, **초등 2학년 교사용 지도서(`T2_Teacher_Guide`)**를 통합 색인한다.
  2. **3-Stage Retrieval 전략 & ML 메트릭 검증**: 단순 키워드 검색의 한계를 극복하기 위해 `Stage 1 메타데이터 게이트(단원·구체적 조작기·EIS) → Stage 2 Contrastive FT Dense + 한국어 char-ngram 하이브리드 스코어링 → Stage 3 출처 신뢰도·카테고리 다양성 리랭킹`을 적용하고, **Held-out 평가셋 기준 `Recall@5`, `MRR`, `nDCG@5` 및 3-Way 루브릭 메트릭**으로 개선 효과를 정량 입증한다.
  3. **HWP 규범 강제 하네스(PDF 출력) + 3D/2D p5.js 파스텔 슬라이드**: 생성된 수업안은 HWP 양식 그대로 **A4 PDF**로 출력되며, 발표자료는 수업안 흐름(표지 → 배움 열기 → 목표·순서 → 활동 1·2·3 → 배움 정리)과 100% 정합적인 **1440×900 파스텔 HTML + Processing(p5.js WEBGL 3D & 2D) 인터랙티브 교구**로 생성된다.
- **프로토타입 집중 범위**: 초등 1~2학년 수학 — 핵심 단원 **「시계 보기와 규칙 찾기」** (확장 가능한 단원/교구 스키마).

---

## 2. 핵심 ML 차별화 아키텍처 & 정량 메트릭 (3-Pillar)

### Pillar 1: 신뢰도 기반 교육론 · AI-Hub 71855 RAG & Retriever Contrastive FT
- **기반 모델**: `google/embeddinggemma-2` (740M 네이티브 멀티모달 임베딩) 또는 `BAAI/bge-m3` (LoRA Contrastive FT) + CPU 로컬 InfoNCE 대조 어댑터(`MetricContrastiveAdapter`).
- **신뢰할 수 있는 데이터셋 & 출처 계층(Provenance Taxonomy)**:
  - `T1_Curriculum_Law` (신뢰도 1.00): 2022 개정 초등 수학과 성취기준 및 해설 (`[2수03-01]`, `[2수04-01]`, `[2수04-02]`)
  - `T1_School_Spec` (신뢰도 1.00): 현장 배움중심수업안 HWP 작성 지침(`Section1` 메모 규범)
  - `T1_Pedagogy_Theory` (신뢰도 0.96~0.98): 교대 수학교육론·초등교육학 원전(Piaget, Bruner, Vygotsky, Dienes, Skemp, Freudenthal, van Hiele)
  - `T2_Teacher_Guide` (신뢰도 0.90~0.94): 초등 2-2 수학 교사용 지도서 발문 전략 및 대표 오개념 교정 가이드
  - `T2_AIHub_71855` (신뢰도 0.92): **AI-Hub 데이터셋 #71855 「교과 단계별 교과 데이터」** (2022 성취기준 매핑 교과서·참고서 텍스트, 이미지 캡션, QA 페어)
- **3-Stage Retrieval 전략**:
  1. **Metadata Gate**: `unit`, `stage=구체적 조작기`, `eis`, `category` 필터링
  2. **Hybrid Scoring**: Contrastive FT Dense(0.70) + 한국어 char-ngram Lexical TF-IDF(0.30)
  3. **Trust & Diversity Rerank**: 출처 신뢰도 가중치 반영 및 교육론/교육과정/AI-Hub 71855/지도서 카테고리 균형 선택
- **ML 정량 메트릭 개선 (Disjoint Held-out Eval, K=5, AI-Hub 71855 통합 코퍼스 기준)**:
  - Base Lexical Retriever: `Recall@5 = 0.8750`, `MRR = 0.6979`, `nDCG@5 = 0.7413`
  - **Contrastive FT Retriever**: **`Recall@5 = 1.0000`**, **`MRR = 0.9062` (+0.2083)**, **`nDCG@5 = 0.9288` (+0.1875)**

### Pillar 2: 배움중심수업안 & 발달적합성 Critic 모델 Fine-Tuning
- **기반 모델**: `Qwen3-4B` 또는 `Gemma-3-4B` 계열 (Colab 4-bit QLoRA `-100` 프롬프트 마스킹 / Mac mini 32GB MLX LoRA) + `PedagogicalCritic` 하이브리드 감사.
- **평가 루브릭 (HWP 메모 규범 + 교육철학)**:
  1. **양식·문체 준수 (`Audit`)**: 표지(세안/약안·결재란·학교명), 단원 핵심 아이디어 평서문(`~한다`/`~된다`, `~수 있다` 금지), 배움 목표 3영역(지식·이해, 과정·기능, 가치·태도), 40분 구성, 저학년 발문 수 **17~18개**, 예상 학생 반응(`~다.`) 2개+, 발문·활동당 유의점(`※`) 매칭, 판서 3등분, 배움 확인(우수·수행·노력 3단계).
  2. **발달적합성(구체적 조작기·EIS)**: 추상적 곱셈 공식/암기 선행 금지, 작동적(3D/실물 조작) → 영상적(5분 색띠·마디 시각화) → 상징적(시각·기호) 흐름 준수.
  3. **성취기준 정합성**: 2022 개정 교육과정 성취기준 및 AI-Hub 71855 오개념 교정 전략 반영.

### Pillar 3: Critic-Guided Refinement Harness & 3-Way 벤치마크
- **실행 흐름**: `LessonPlanner` → `3-Stage FT-RAG` → `Draft Generator` → `PedagogicalCritic 채점` → `(미달 시 HWP·EIS 피드백 기반 Surgical Refine Loop)` → `HWP A4 PDF + 1440×900 3D/2D p5.js 슬라이드`.
- **3-Way 정량 벤치마크 결과 (초등 1~2학년 시계·규칙 4개 시나리오 평균)**:

| 시스템 구성 | 평균 총점(5.0) | 발달적합성 | EIS 단계 | HWP 양식 준수율 | Critic 통과율 |
|---|---|---|---|---|---|
| **Zero-shot LLM** (RAG/하네스 없음) | `2.50` | `2.00` | `2.00` | `0%` | `0%` |
| **Base RAG (No Critic)** (단순 검색, 교정 없음) | `3.25` | `4.00` | `3.00` | `0%` | `0%` |
| **FT-RAG + FT-Critic Harness (본 시스템)** | **`4.00`** | **`4.00`** | **`4.00`** | **`100%`** | **`100%`** |

---

## 3. Processing (p5.js 3D WEBGL & 2D) + 유려한 슬라이드 설계
- **수업안-슬라이드 100% 정합 흐름 (7장 구성)**:
  1. `표지` (단원·주제·차시·핵심 아이디어·근거 교육론)
  2. `배움 열기` (생활 속 동기 유발 + p5.js 2D 탐색)
  3. `배움 목표 & 활동 순서` (3영역 목표 + `[활동 1] → [활동 2] → [활동 3]` 로드맵)
  4. `[활동 1]` **Processing p5.js `WEBGL` 3D 입체 교구** (3D 1:12 기어 투시 모형시계 / 3D 회전 입체 패턴 블록)
  5. `[활동 2]` **p5.js 2D 정밀 조작** (5분 색띠 뛰어세기·도형 배열 빈칸 예측)
  6. `[활동 3]` **오개념 경계 타파 미션** (2시 55분 시침 경계 `set_time` 미션·`+15분` 미니 시계 배열)
  7. `배움 정리` (3등분 판서 요약·생활 연결 성찰·차시 예고)
- **디자인 시스템**: `1440×900` 자동 스케일링 파스텔 크림(`#fdf2f0`) 레이아웃, `Jua`·`Gowun Dodum`·`Noto Sans KR`, 하단 플로팅 네비게이션(이전/다음/목차 모달/전체화면).

---

## 4. 시스템 아키텍처 & 배포
- **백엔드**: Python + FastAPI (`/api/generate`, `/api/lesson-plan/pdf`, `/api/benchmark`)
- **프론트엔드**: 4-Tab 교사용 워크스페이스 (3D/2D 슬라이드 플레이어 · HWP 양식 미리보기 & A4 PDF 다운로드 · 3-Stage RAG 신뢰도/근거 추적 · ML 정량 벤치마크)
- **배포 및 확장 로드맵**: GitHub (`hyejunl33/edu-harness-math`) + Docker/Hugging Face Spaces 배포 준비 완료. Mac mini(32GB)에서 `google/embeddinggemma-2` 및 `Qwen3-4B` 실제 가중치 FT 후 HF Spaces 최종 배포([DEPLOYMENT_PLAN.md](DEPLOYMENT_PLAN.md)).

---

## 5. 참고문헌 (AI · ML 핵심 문헌)
1. Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS 2020.
2. Oord, A. v. d., Li, Y., & Vinyals, O. (2018). *Representation Learning with Contrastive Predictive Coding (InfoNCE)*. arXiv:1807.03748.
3. Hu, E. J., et al. (2022). *LoRA: Low-Rank Adaptation of Large Language Models*. ICLR 2022.
4. Dettmers, T., et al. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs*. NeurIPS 2023.
5. Kusupati, A., et al. (2022). *Matryoshka Representation Learning*. NeurIPS 2022.
6. Madaan, A., et al. (2023). *Self-Refine: Iterative Refinement with Self-Feedback*. NeurIPS 2023.
7. Google DeepMind (2026). *EmbeddingGemma 2 (`google/embeddinggemma-2`) Multimodal Embedding Model Card*. Hugging Face Hub.
8. Qwen Team (2025). *Qwen3 Technical Report (`Qwen/Qwen3-4B-Instruct`)*. arXiv:2505.09388.
9. AI-Hub (NIA). *교과 단계별 교과 데이터 (`dataSetSn=71855`)*. https://www.aihub.or.kr/aihubdata/data/view.do?dataSetSn=71855

