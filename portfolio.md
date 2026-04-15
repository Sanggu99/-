# Space Galapagos — AI-Driven Architectural Layout Automation

> 건축 설계공모를 위한 Generative Space Planning 시스템 | Incheon Haneul Middle School

---

## 1. Summary & Business Impact

### 한 줄 소개

> *"수십 개 실의 배치를 건축 설계 원칙 기반 Fitness Function으로 정의하고, Genetic Algorithm이 수천 세대에 걸쳐 진화시켜 설계가 수일 걸리는 Space Planning을 10분 안에 자동화한다."*

---

### Problem — 건축 설계공모의 숨겨진 병목

학교 건축 설계공모에서 **Space Planning**은 가장 지식집약적이면서 동시에 가장 비효율적인 단계다. 건축 설계자는 아래 과정을 완전히 수작업으로 반복한다.

| Pain Point | 구체적 상황 |
|---|---|
| **공간 프로그램 분석** | 설계 지침서 PDF에서 수십 개 실의 면적·카테고리를 수동으로 추출 |
| **인접 조건 판단** | 교과교실은 홈베이스 옆에, 관리실은 북서코너에 — 모두 설계자의 암묵지에 의존 |
| **반복적 드래프팅** | CAD/BIM에서 블록을 직접 이동 배치하며 조닝 검토 → 클라이언트 피드백 → 재배치 루프 |
| **대안 비교 불가** | 한 번에 하나의 안만 검토. 수십 가지 대안을 동시에 비교할 수단이 없음 |

특히 **설계공모 특성상 단기간에 다수의 배치 대안을 생성해야 하는 상황**에서, 숙련 건축가도 층당 평면 초안을 잡는 데 **최소 4~8시간**이 소요된다.

---

### Solution — 제약 기반 진화 배치 엔진

이 시스템은 위 병목 전체를 세 레이어로 분해해 자동화한다.

**Layer 1 — Knowledge Encoding (Python)**
설계 지침서의 인접 조건, 층별 프로그램 배분, 카테고리별 위치 규칙을 코드로 명문화. `generate_topology_db.py`가 CSV 한 장에서 nodes + links 구조의 `Space_Topology_DB.json`을 자동 생성.

**Layer 2 — Constraint Definition (Fitness Function)**
남향 채광, 복도 접근성, 수직코어 정렬, 허브-교실 인터리빙 등 건축 설계 원칙 6개를 수치화해 `evaluate()` 함수에 내장. **설계 판단이 코드가 된다.**

**Layer 3 — Search & Evolution (GA)**
Population=20개의 배치안을 동시에 진화. 토너먼트 선택 → 교차 → 돌연변이 → 엘리트 보존 루프를 브라우저에서 실시간으로 수천 세대 실행. 유효한 배치안 Top 5를 자동 저장.

---

### Business Impact

| 태스크 | Before (수작업) | After (Space Galapagos) | 개선율 |
|---|---|---|---|
| 공간 프로그램 DB화 | 2~3시간 (CSV · PDF 수동 정리) | **< 1분** (Python 자동 파싱) | **99% 단축** |
| 층별 배치 초안 1안 | 4~8시간 (CAD 수작업) | **10~15분** (GA 최적화) | **~95% 단축** |
| 배치 대안 5개 비교 | 2~3일 | **1회 실행에서 Top 5 자동 저장** | 기존 대비 **∞** |
| 인접 조건 위반 검토 | 전적으로 설계자 육안 검토 | **Fitness Function 자동 정량화** | 누락 위험 제거 |

---

## 2. Pipeline & Architecture

### 데이터 파이프라인

```
① RAW INPUT
   Haneul5_Space_Program.csv   — 실명, 카테고리, 면적(㎡), 실수, 비고
   Guidelines/*.pdf            — 층별 프로그램 배분, 인접 조건 규정

② PREPROCESSING  [extract_data.py]
   카테고리 매핑 (교과교실(이론), 부속공간, 관리행정시설 ...)
   면적 파싱 → area_per_room = total_area / count

③ TOPOLOGY BUILD  [generate_topology_db.py]
   FLOOR_RULES  → 각 실에 층(1F~4F) 자동 배정
   assign_tension_and_adj()
     → adj[]  : 인접해야 할 실 이름 목록
     → tension: 인력 강도 (0.5~1.0)
   일반교실·학년교사실: 라운드로빈으로 층간 균등 분배

④ STRUCTURED DATA  [Space_Topology_DB.json]
   nodes[]  : {id, category, name, floor, area, adjacent_to_types, tension_weight}
   links[]  : {source, target, tension}
   → 브라우저의 유일한 데이터 소스

⑤ BROWSER — USER CONTEXT DRAWING
   maskMap    (16×15) → 실 배치 가능 영역 (초록)
   corridorMap(16×15) → 복도 고정 영역 (파랑)
   coreMap    (16×15) → 수직코어 계단·E/V (주황)

⑥ GENETIC ALGORITHM  [Space_Galapagos_v8.html]
   generateValidInitialLayout() → Population 20개 초기화
   evaluate()   → Fitness Score 산출 (6개 섹션)
   step()       → 1세대: 엘리트 보존 → 토너먼트 선택 → 교차/돌연변이
   _updateBest()→ overlaps=0, out=0인 유효 배치만 Best에 저장

⑦ OUTPUT
   실시간 그리드 시각화 (색상 + 이름 레이블)
   Top 5 History 자동 저장 및 클릭 재현
   (v9 예정) SVG 내보내기 · 면적표 · BCR/FAR
```

---

### System Architecture Diagram

```mermaid
flowchart LR
    classDef input   fill:#0f172a,stroke:#38bdf8,color:#e2e8f0
    classDef pyproc  fill:#1e1b4b,stroke:#818cf8,color:#e2e8f0
    classDef db      fill:#14532d,stroke:#4ade80,color:#e2e8f0
    classDef uimap   fill:#431407,stroke:#fb923c,color:#e2e8f0
    classDef ga      fill:#1a0533,stroke:#c084fc,color:#e2e8f0
    classDef out     fill:#0c1a2e,stroke:#34d399,color:#e2e8f0

    subgraph IN["① Raw Input"]
        A[/"CSV\n실·면적·카테고리"/]:::input
        B[/"PDF\n설계공모 지침서"/]:::input
    end

    subgraph PY["② Python Preprocessing"]
        C["extract_data.py\n카테고리 매핑 · 면적 파싱"]:::pyproc
        D["generate_topology_db.py\nFLOOR_RULES · adj · tension"]:::pyproc
    end

    E[("Space_Topology_DB.json\nnodes + links")]:::db

    subgraph CTX["③ Browser — Context Drawing"]
        F["maskMap\n실 배치 가능 영역"]:::uimap
        G["corridorMap\n복도 고정"]:::uimap
        H["coreMap\n수직코어 계단·E/V"]:::uimap
    end

    subgraph GA["④ Genetic Algorithm"]
        I["Population Init\n20개 랜덤 배치안"]:::ga
        J["evaluate()\nSection 1~6 Fitness"]:::ga
        K["Tournament Select\nk=3"]:::ga
        L["Crossover 55%\n실 단위 50:50"]:::ga
        M["Mutation 35%\n이동·점프·형태"]:::ga
        N["Elite Preserve 20%\n상위 4개 직행"]:::ga
    end

    subgraph OUT["⑤ Output"]
        O["실시간 그리드 렌더링"]:::out
        P["Top 5 History 저장"]:::out
        Q["(v9) SVG · BCR/FAR"]:::out
    end

    A --> C --> D --> E
    B --> D
    E --> I
    F & G & H --> J
    I --> J --> K
    K --> L & M
    L & M --> I
    J --> N --> I
    I --> O
    N --> P --> Q
```

---

## 3. AI-Driven Development & Core Logic

### Harness Prompt — 핵심 로직 생성에 사용했을 구조화된 시스템 프롬프트

```
[PERSONA]
You are a Senior Software Architect with deep expertise in
Computational Design, Generative Algorithms, and AEC (Architecture,
Engineering, Construction) domain knowledge.

[CONTEXT]
I am building an automated school floor plan layout system.
The system must place ~30-50 rooms on a 16×15 grid, respecting
architectural constraints encoded as a multi-objective fitness function.

The room objects have this shape:
{ id, name, cat, mods, adj[] }
where `mods` = number of grid modules (area / 66.36 m²).

[TASK]
Write a JavaScript `evaluate(layout)` function that scores a layout array.
The function must penalize/reward the following, in order of priority:

HARD CONSTRAINTS (massive penalty if violated):
1. Room overlap: -20,000 per overlapping cell
2. Out of mask: -30,000 per cell outside maskMap
3. Vertical core invasion: -30,000 per cell inside coreMap (stairs/elevator fixed positions)

SOFT CONSTRAINTS (gradient descent targets):
4. Corridor flood-fill: run BFS from the first empty cell.
   Disconnected empty cells = -5,000 each (prevents dead-end corridors)
5. Zone preferences by category: south rows for theory classrooms (+1,500×row),
   northwest corner for admin, central for hubs — penalize deviation
6. Vertical core accessibility: distance × -50 per room
7. Category clustering: same category rooms attract (-80×manhattan_distance)
8. Interleaving: each PoketHub/TeacherRoom should have 2~3 classrooms
   within manhattan distance ≤3 (+4,000 if ideal, -6,000 if isolated)
9. Corridor adjacency check: every room must touch at least one corridor cell
   (BFS neighbor check) — -15,000 if no access

[FORMAT]
- Return { score, overlaps, out, fragmentedSpaces }
- Use early exit for structural violations where possible
- Annotate each section with a comment block

[CONSTRAINTS]
- Pure vanilla JavaScript, no dependencies
- Must run in < 5ms per call (called 20×N times per generation, N=500+)
- Do NOT use canvas or DOM inside evaluate()
```

---

### Core Code Snippet — Fitness Function의 심장부

아래는 `evaluate()` 함수 중 **복도 Flood Fill** + **인터리빙 제약** 섹션이다.
이 두 섹션이 "단순 랜덤 배치"와 "건축적으로 의미 있는 배치"를 가르는 핵심 로직이다.

```javascript
// ── Section 2: Corridor Flood Fill ──────────────────────────────
// 빈 마스크 셀들이 모두 연결되어 있는지 BFS로 검증.
// 실들이 복도를 막아 고립 공간(막다른 방)이 생기면 강력 패널티.
let emptyMaskCells = [];
for(let r=0;r<GRID_ROWS;r++) for(let c=0;c<GRID_COLS;c++)
    if(maskMap[r][c]===1 && grid[r][c]===0) emptyMaskCells.push({r,c});

if(emptyMaskCells.length > 0) {
    let visited = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(false));
    let queue = [emptyMaskCells[0]];
    visited[emptyMaskCells[0].r][emptyMaskCells[0].c] = true;
    let connected = 0;
    while(queue.length > 0) {
        let cur = queue.shift(); connected++;
        for(let d of [[0,1],[1,0],[0,-1],[-1,0]]) {
            let nr=cur.r+d[0], nc=cur.c+d[1];
            if(nr>=0&&nr<GRID_ROWS&&nc>=0&&nc<GRID_COLS
               &&maskMap[nr][nc]===1&&grid[nr][nc]===0&&!visited[nr][nc]){
                visited[nr][nc]=true; queue.push({r:nr,c:nc});
            }
        }
    }
    let disconnected = emptyMaskCells.length - connected;
    if(disconnected > 0) { fragmentedSpaces=disconnected; s-=disconnected*5000; }
}

// ── Section 5: Hub-Classroom Interleaving ───────────────────────
// 포켓허브·교사연구실은 교실 2~3개 사이에 하나씩 분산 배치돼야 한다.
// 허브끼리 뭉치면(거리≤3) 서비스 중복 → 분산 패널티.
const hubItems = layout.filter(x=>["포켓허브 ZONE","교사연구실"].includes(x.room.name));
for(let item of hubItems) {
    const p1 = pos[item.id];
    const n = layout.filter(x =>
        ["교과교실(이론)","교과교실(실습)"].includes(x.room.cat) && pos[x.id] &&
        Math.abs(pos[x.id].x-p1.x)+Math.abs(pos[x.id].y-p1.y) <= 3
    ).length;
    if(n>=2&&n<=3) s+=4000; else if(n===1) s+=1500; else if(n===0) s-=6000;
}
for(let i=0;i<hubItems.length;i++) for(let j=i+1;j<hubItems.length;j++) {
    const d = Math.abs(pos[hubItems[i].id].x-pos[hubItems[j].id].x)
            + Math.abs(pos[hubItems[i].id].y-pos[hubItems[j].id].y);
    if(d<=3) s-=3000; // 허브 간 최소 분산 거리 강제
}
```

**로직 해설**

- **Flood Fill (Section 2)**: 단순 겹침·이탈 체크만으로는 "복도가 살아있는지"를 알 수 없다. BFS로 마스크 내 빈 셀의 연결성을 직접 검증하기 때문에, GA가 복도를 막는 배치를 자연스럽게 회피하게 된다. 이것이 v4(SA 기본) 대비 v5에서 Best Score가 급등한 핵심 원인이다.

- **Interleaving (Section 5)**: 건축 지침의 "포켓허브는 교실 2~3개 사이에 1개씩" 규정을 수치화한 부분이다. 단순히 "가까이 배치"하는 것이 아니라, 교실 카운트가 2~3개일 때만 보상하고 허브끼리의 거리도 제어함으로써 배치의 **질적 다양성**까지 강제한다. 이 제약 없이는 허브들이 교실 밀집 구역에 한 덩어리로 뭉치는 퇴화 해(degenerate solution)가 빈번하게 발생한다.

---

## 4. Demo & Operation

> *아래 각 단계 옆에 스크린샷 또는 GIF를 삽입하세요.*

---

**Step 1 — 층 선택 & 공간 프로그램 로드**

좌측 패널 상단의 드롭다운에서 층(1F~4F)을 선택한다. 선택과 동시에 `Space_Topology_DB.json`에서 해당 층의 실 목록이 자동으로 로드된다. 별도의 데이터 입력이 필요 없다.

`[ 층 선택 드롭다운 스크린샷 ]`

---

**Step 2 — 건물 평면 마스크 드로잉**

그리드 위에서 마우스를 드래그해 건물 윤곽을 직접 그린다.
- 🟩 **초록(실 구역)**: 배치 가능 영역
- 🟦 **파랑(복도)**: 복도 위치 고정
- 🟠 **주황(수직코어)**: 계단·E/V 위치 고정

우측 하단의 프리셋 버튼(편복도 L자 / 중복도 ㄷ자)을 누르면 표준형 마스크가 즉시 적용된다.

`[ 마스크 드로잉 GIF ]`

---

**Step 3 — 최적화 시작 & 실시간 진화 관찰**

`🚀 최적화 시작` 버튼을 클릭하면 GA가 실행된다. 그리드 위에서 실들이 실시간으로 이동하며 배치를 찾아가는 과정이 시각화된다. 상단 스탯 바에서 **세대 수 / 유효 개체 수(N/20) / Best Score**가 실시간 업데이트된다.

`[ GA 실시간 진화 GIF ]`

---

**Step 4 — Best Layout 선택**

우측 History 패널에 유효 배치(overlaps=0, out=0) 중 상위 5개가 점수와 함께 자동 저장된다. 클릭하면 해당 배치로 즉시 전환되며, 언제든 비교 검토가 가능하다.

`[ History 패널 + 배치 전환 스크린샷 ]`

---

## 5. Retrospective & Next Step

### 현재 코드의 한계점 — 솔직한 분석

**① 면적-모듈 변환의 정밀도 문제**
현재 `mods = Math.round(area / 66.36)`으로 면적을 정수 모듈 수로 단순화한다. 이 과정에서 이산화 오차가 발생해, 실제 면적(㎡)과 시뮬레이션상 면적 간 최대 ±33㎡의 괴리가 생긴다. 설계공모 제출 수준의 면적 정합성에는 부족하다.

**② 단일 층 한계 — 수직 통합 미지원**
현재 GA는 층별로 독립 실행된다. 수직코어(계단·E/V) 위치는 사용자가 동일하게 직접 그려야 하며, 층간 면적 밸런스·구조 그리드 일치·수직 레조닝(같은 카테고리 실의 수직 스태킹) 등은 자동화되지 않는다.

**③ Fitness Function의 가중치 수동 튜닝 의존**
`s -= disconnected * 5000`처럼 모든 패널티 계수가 하드코딩되어 있다. 건물 유형이나 설계 지침이 바뀌면 계수 전체를 수동으로 재조정해야 한다. 가중치 자동 학습(메타-최적화) 구조가 없다.

**④ Shape 다양성의 한계**
`SHAPES` 딕셔너리가 mods 1~5까지만 사전 정의되어 있고, 6 이상은 직사각형 그리드 방식으로 폴백된다. L자·U자 등 복잡한 비정형 실(복도형 홈베이스, ㄷ자 도서관 등)은 표현이 불가능하다.

**⑤ 런타임 환경의 싱글스레드 제약**
Vanilla JS는 싱글스레드이므로, Population을 키우거나(>50) 그리드를 확대하면 메인 스레드를 점유해 인터페이스가 버벅인다. Web Worker 분리가 미적용 상태다.

---

### Next Step — 상용 B2B SaaS / BIM 연동 로드맵

**Phase D (v9) — 즉시 실행 가능한 출력 파이프라인**
- Best Layout → SVG 1:100 도면 자동 내보내기
- 실별 면적표 자동 생성 (계획면적 vs 기준면적 대비율)
- BCR / FAR 실시간 계산 및 법정 한도 초과 경고

**Phase E — 멀티플로어 수직 통합 GA**
- 4개 층을 단일 인구로 동시 진화: `evaluate(layout1F, layout2F, layout3F, layout4F)`
- 층간 수직코어 위치 일치 강제 + 카테고리별 수직 스태킹 보상
- 구조 그리드 연속성 체크 (기둥·보 위치 상하 일치)

**Phase F — Adaptive Fitness Weights (강화학습 적용)**
- 설계자가 Best/Worst 배치에 피드백을 주면 패널티 계수를 자동 업데이트
- PPO(Proximal Policy Optimization) 또는 Bayesian Optimization으로 가중치 탐색
- 건물 유형(학교/병원/오피스)별 Preset 가중치 프로파일 자동 생성

**Phase G — Revit API 양방향 연동**
- Best Layout JSON → Revit API로 실 블록(Room) 자동 생성 및 BIM 속성 주입
- Revit에서 수정한 배치 → JSON으로 역export → 재최적화 루프
- Rhino.Inside.Revit을 활용하면 Grasshopper 파라메트릭 형태와의 통합도 가능

**Phase H — SaaS Product 전환**
- 현재 단일 HTML → Next.js + FastAPI 서버 아키텍처로 전환
- GA 연산을 Web Worker / Node.js Cluster로 병렬화 (현재 대비 5~10× 속도)
- 멀티 유저 협업: 설계자 A가 마스크를 그리면 설계자 B가 결과 실시간 확인
- 프로젝트별 히스토리 저장 + 배치안 버전 관리 (Git-like branching)

---

*Built by SEOP · AEC × AI Product Design*
`Generative Design  ×  Architectural Programming  ×  Evolutionary Computation`
