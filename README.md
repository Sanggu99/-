<div align="center">

# SPACE GALAPAGOS
### AI 기반 학교 건축 공간 자동 배치 시스템

**인천하늘중학교 5호 설계공모 프로젝트**

---

[![Version](https://img.shields.io/badge/Latest-v8__GA-6c63ff?style=for-the-badge)]()
[![Algorithm](https://img.shields.io/badge/Algorithm-Genetic_Algorithm-ff6584?style=for-the-badge)]()
[![Stack](https://img.shields.io/badge/Stack-Vanilla_JS-f7df1e?style=for-the-badge&logo=javascript)]()
[![License](https://img.shields.io/badge/Domain-Architecture_AI-43b89c?style=for-the-badge)]()

</div>

---

## 개요

> *"수백 개의 실 배치 조합을 수천 세대에 걸쳐 진화시켜, 건축가가 수작업으로 도달하기 어려운 최적 레이아웃을 자동으로 탐색한다."*

**Space Galapagos**는 인천하늘중학교 설계공모를 위해 개발된 **Generative Design** 시스템입니다. 건축 공간 프로그램(실 목록, 면적, 인접 조건)을 입력하면, 진화 알고리즘이 수천 세대에 걸쳐 실들의 위치를 최적화하여 건축적으로 현실성 있는 배치안을 자동 생성합니다.

단순 배치 자동화가 아닙니다. **복도 접근성**, **존 기반 조닝**, **수직코어 정렬**, **허브·교실 인터리빙**, **남향 채광** 등 실제 건축 설계 원칙이 평가 함수에 내장되어 있습니다.

---

## 버전 히스토리

```
v2  기본 격자 배치 ────────────────────────────────────── ✅
v3  마스크 시스템 (사용자 드로잉 가능 영역 지정) ────────── ✅
v4  Simulated Annealing 첫 도입 ──────────────────────── ✅
v5  복도 레이어 분리 / 복도 미접촉 패널티 ───────────────── ✅
v6  Zone-based Clustering (존 이탈 패널티 + 카테고리 클러스터링) ── ✅
v7  수직코어 정렬 (STAIR_COLS + coreMap UI) ─────────────── ✅
v8  Genetic Algorithm 전환 + 인터리빙 제약 완성 ─────────── ✅ Current
v9  SVG 출력 / 면적표 / BCR·FAR 계산 ────────────────────── ⏳ Next
```

---

## 핵심 기능

### 🗺  마스크 드로잉 시스템
브라우저에서 직접 건물 평면을 그립니다. 마우스로 칠하면 그 영역 안에서만 실이 배치됩니다. **초록 = 실 배치 가능**, **파랑 = 복도**, **주황 = 수직코어(계단·E/V)**.

### 🧬  Genetic Algorithm (v8)
| 파라미터 | 값 |
|---|---|
| 인구 크기 (Population) | 20개 배치안 동시 진화 |
| 엘리트 보존 (Elite) | 상위 20% 다음 세대 직행 |
| 교차 확률 (Crossover) | 55% — 실 단위 50:50 혼합 |
| 돌연변이 확률 (Mutation) | 35% — 소폭이동 / 점프 / 형태변경 |
| 선택 방식 | 토너먼트 선택 (k=3) |

### 📐  건축 평가 함수 (evaluate)
실배치 점수를 결정하는 6개 섹션으로 구성됩니다.

```
Section 1  Density Plotting     — 중첩·마스크 이탈·코어 침범 대형 패널티
Section 2  Corridor Flood Fill  — 복도 단절 공간 패널티 (Flood Fill 알고리즘)
Section 3  Zone Scoring         — 존 이탈 / 남향 보상 / 코어 접근성 / 클러스터링
Section 4  복도 접근성 체크      — 복도 미인접 실 강력 감점 (-15,000)
Section 5  인터리빙 제약         — 포켓허브·교사연구실 주변 교실 2~3개 인접 보상
Section 6  러닝허브 근접 보상    — 분할 유닛별 교실군 독립 배치 유도
```

### 🏙  존 기반 조닝 (Zone-based Zoning)
카테고리별 허용 행/열 범위를 사전 정의하여 탐색 공간을 **약 60~70% 축소**합니다.

| 카테고리 | 건축 근거 | 허용 위치 |
|---|---|---|
| 교과교실(이론) | 남향 채광 필수 | 남측 (row 8~14) |
| 교과교실(실습) | 방수·환기 | 중간층 (row 4~12) |
| 러닝허브 ZONE | 개방형 학습공간 | 중앙 (row 3~9) |
| 관리지원 | 주출입구 접근 | 북서코너 (row 0~5, col 0~8) |

### 🔗  인터리빙 제약 (Interleaving Constraint)
포켓허브·교사연구실이 교실 2~3개 사이에 하나씩 분산 배치되도록 강제합니다.
러닝허브는 면적이 커서 **두 유닛으로 자동 분할**, 각각 독립적으로 교실군에 배치됩니다.

```
포켓허브/교사연구실 — 교실 2~3개 인접 시 +4,000점
                     교실 0개 (고립)  시 −6,000점
                     허브 간 거리 ≤3  시 −3,000점 (분산 강제)

러닝허브(분할)     — 각 유닛 교실 거리 ≤4 시 +800점/실
                     최근접 교실 거리 × −300점 (완전 분리 방지)
```

---

## Pipeline & Architecture

### 데이터 파이프라인

프로젝트는 크게 **오프라인 전처리(Python)** → **온라인 최적화(Browser JS)** 두 단계로 나뉩니다.

**① Input 데이터**

| 파일 | 내용 |
|---|---|
| `Haneul5_Space_Program.csv` | 실명, 카테고리, 면적(㎡) 원본 데이터 |
| `Guidelines/*.pdf` | 설계공모 지침서 — 층별 프로그램, 인접 조건 규정 |

**② Python 전처리 (`generate_topology_db.py`, `extract_data.py`)**

CSV를 읽어 각 실에 **층 배정(FLOOR_RULES)**, **인접 관계(adj)**, **인력 강도(tension)** 를 자동으로 부여합니다. 결과는 `Space_Topology_DB.json`으로 저장됩니다. 이 JSON이 브라우저 시뮬레이터의 유일한 데이터 소스입니다.

```
CSV (실명·면적·카테고리)
    ↓ extract_data.py       — 카테고리 매핑, 면적 파싱
    ↓ generate_topology_db.py — 층 배정, adj 링크, tension 산출
    ↓
Space_Topology_DB.json       — nodes(실목록) + links(인접관계)
```

**③ Browser 최적화 (`Space_Galapagos_v8.html`)**

JSON을 로드한 후, 사용자가 브라우저에서 **마스크(maskMap)·복도(corridorMap)·수직코어(coreMap)** 를 직접 드로잉합니다. 이후 GA가 실행되며, 매 세대마다 `evaluate()` 함수가 배치 점수를 계산하고 엘리트 보존 + 교차 + 돌연변이로 다음 세대를 생성합니다.

**④ Output**

- 브라우저 그리드에 **실시간 배치 시각화** (색상+이름 레이블)
- 우측 History 패널에 **Top 5 최고 배치안** 자동 저장
- *(v9 예정)* SVG 내보내기 + 면적표 + BCR/FAR 계산

---

### System Architecture Diagram

```mermaid
flowchart LR
    classDef input    fill:#1e293b,stroke:#38bdf8,color:#e2e8f0
    classDef process  fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    classDef engine   fill:#1a1a2e,stroke:#c084fc,color:#e2e8f0
    classDef output   fill:#0f2027,stroke:#34d399,color:#e2e8f0
    classDef map      fill:#2d1b1b,stroke:#f87171,color:#e2e8f0

    subgraph IN["① Input"]
        A[/"Haneul5_Space_Program.csv\n실명·면적·카테고리"/]:::input
        B[/"Guidelines PDF\n설계공모 지침서"/]:::input
    end

    subgraph PY["② Python 전처리"]
        C["extract_data.py\n카테고리 매핑·면적 파싱"]:::process
        D["generate_topology_db.py\n층 배정 · adj 링크 · tension"]:::process
        E[("Space_Topology_DB.json\nnodes + links")]:::process
    end

    subgraph UI["③ Browser — 사용자 입력"]
        F["maskMap 드로잉\n초록: 배치 가능 영역"]:::map
        G["corridorMap 드로잉\n파랑: 복도"]:::map
        H["coreMap 드로잉\n주황: 수직코어(계단·E/V)"]:::map
    end

    subgraph GA["④ Genetic Algorithm (v8)"]
        I["Population 초기화\n20개 랜덤 배치안"]:::engine
        J["evaluate()\nSection 1~6 점수 계산"]:::engine
        K["토너먼트 선택 k=3"]:::engine
        L["Crossover 55%\n실 단위 50:50 혼합"]:::engine
        M["Mutation 35%\n이동·점프·형태변경"]:::engine
        N["엘리트 보존 20%\n상위 4개 직행"]:::engine
    end

    subgraph OUT["⑤ Output"]
        O["실시간 그리드 시각화\n(색상 + 이름 레이블)"]:::output
        P["Top 5 History\n최고 배치안 자동 저장"]:::output
        Q["(v9 예정)\nSVG 내보내기 · BCR/FAR"]:::output
    end

    A --> C
    B --> D
    C --> D --> E
    E --> I
    F & G & H --> J

    I --> J --> K --> L --> I
    K --> M --> I
    N --> I
    J --> N

    I --> O
    N --> P
    P --> Q
```

---

## 검증 결과

### Phase별 Best Score 비교 (1,000세대 기준)

| 버전 | Best Score | 비고 |
|---|---|---|
| v5 (SA 기본) | 18,000 | 기준선 |
| v6 (존 클러스터링 추가) | **53,360** | +197% ↑ |
| v7 (수직코어 추가) | 36,830 | 코어 제약 반영, 정상 하락 |
| v8 (GA + 인터리빙) | — | 브라우저 실사용 기준 |

### 인터리빙 제약 런타임 검증 (500 세대, 헤드리스 Node.js)

```
포켓허브 r7   (2.0, 5.0)  주변 교실 2개 ✅
포켓허브 r8   (9.0, 7.0)  주변 교실 2개 ✅
교사연구실 r9 (5.0, 7.0)  주변 교실 2개 ✅
허브 간 거리  9.0          분산됨        ✅
러닝허브 유닛 간 거리 6.0  찢어진 배치   ✅
```

---

## 그리드 스펙

| 항목 | 수치 |
|---|---|
| 그리드 크기 | 16 col × 15 row |
| 기준 모듈 | 8.4m × 7.9m / 셀 |
| 면적 환산 | 1 PPCM = 6 모듈 ≈ 66.36㎡ |
| 마스크 유형 | 초록(실) / 파랑(복도) / 주황(수직코어) |

---

## 실행 방법

```
1. Space_Galapagos_v8.html 을 Chrome / Edge 등 최신 브라우저로 열기
2. 좌측 패널에서 층 선택 (2F / 3F / 4F)
3. [마스크 그리기] 버튼으로 건물 윤곽 드로잉
4. [복도 그리기] 버튼으로 복도 위치 지정
5. [수직코어 그리기] 버튼으로 계단·E/V 위치 지정 (선택)
6. [🚀 최적화 시작] 클릭 → GA 자동 진화 시작
7. 우측 History 패널에서 Best 배치안 선택·저장
```

---

## 파일 구조

```
📁 Incheon Haneul Middle School
 ├── Space_Galapagos_v8.html        ← GA 최적화 (현재 메인)
 ├── Space_Galapagos_v7.html        ← SA + 수직코어 (안정 버전)
 ├── Space_Galapagos_v5~v6.html     ← 이전 버전 (참고용)
 ├── Space_Topology_DB.json         ← 공간 관계 DB
 ├── Haneul5_Space_Program.csv      ← 실면적·프로그램 원본
 ├── generate_galapagos_v5.py       ← 데이터 파이프라인
 ├── dev-log/
 │    └── progress.md               ← 개발 진행 로그
 └── Guidelines/                    ← 설계공모 지침서 (PDF)
```

---

## Tech Stack

| 역할 | 기술 |
|---|---|
| Frontend / UI | Vanilla JS, HTML5, CSS3 Glassmorphism |
| 최적화 알고리즘 | Genetic Algorithm (자체 구현) |
| 데이터 파이프라인 | Python (pandas, json) |
| 데이터 포맷 | JSON, CSV |
| 런타임 (헤드리스 테스트) | Node.js v24 |

---

<div align="center">

**SEOP · 인천하늘중학교 AI 건축 자동화 연구**  
`Generative Design × Architectural Programming × Evolutionary Computation`

</div>
