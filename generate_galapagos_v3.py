import json

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Galapagos 웹 v3 (교실 남향 & 허브 중심 최적화)</title>
    <style>
        body {{ font-family: 'Pretendard', sans-serif; background: #0f0f0f; color: #eee; margin: 0; display: flex; height: 100vh; overflow: hidden; }}
        #sidebar {{ width: 360px; background: #1a1a1a; padding: 20px; border-right: 1px solid #333; display: flex; flex-direction: column; gap: 10px; overflow-y: auto; box-shadow: 2px 0 10px rgba(0,0,0,0.5); }}
        #main {{ flex: 1; position: relative; background: #000; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
        
        h1 {{ margin: 0; font-size: 20px; color: #4caf50; border-bottom: 1px solid #444; padding-bottom: 10px; }}
        .header-desc {{ font-size: 12px; color: #888; margin-bottom: 10px; }}
        
        .stat-box {{ background: #252525; padding: 12px; border-radius: 8px; font-size: 13px; font-family: 'Cascadia Code', monospace; border: 1px solid #333; }}
        .legend {{ display: flex; flex-wrap: wrap; gap: 5px; font-size: 10px; margin-top: 5px; }}
        .legend-item {{ display: flex; align-items: center; gap: 3px; min-width: 80px; }}
        .legend-color {{ width: 10px; height: 10px; border-radius: 2px; }}

        button {{ background: #333; color: #fff; border: 1px solid #444; padding: 8px; font-weight: bold; border-radius: 4px; cursor: pointer; transition: 0.2s; }}
        button:hover {{ background: #444; border-color: #666; }}
        button.active {{ background: #4caf50; color: #fff; border-color: #81c784; }}
        button.start-btn {{ background: #2e7d32; padding: 15px; font-size: 16px; border: none; margin-top: 10px; }}
        button.start-btn:hover {{ background: #388e3c; box-shadow: 0 0 15px rgba(76, 175, 80, 0.4); }}
        button.stop {{ background: #c62828; }}

        .mode-group {{ display: flex; flex-direction: column; gap: 5px; background: #252525; padding: 10px; border-radius: 8px; }}
        .btn-row {{ display: flex; gap: 5px; }}
        .btn-row button {{ flex: 1; }}

        #history {{ display: flex; flex-direction: column; gap: 8px; }}
        .history-item {{ background: #252525; padding: 10px; cursor: pointer; font-size: 12px; border-radius: 6px; border: 1px solid #333; display:flex; justify-content: space-between; align-items: center; transition: 0.2s; }}
        .history-item:hover {{ border-color: #4caf50; background: #2a2a2a; }}
        .score-tag {{ color: #4caf50; font-weight: bold; }}

        #grid {{ position: relative; border: 1px solid #333; background: #111; user-select: none; box-shadow: 0 0 30px rgba(0,0,0,0.8); }}
        .cell {{ position: absolute; border: 1px solid rgba(0,0,0,0.3); box-sizing: border-box; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; color: #000; overflow: hidden; pointer-events: none; transition: transform 0.1s; }}
        .cell-bg {{ position: absolute; border: 0.5px solid #222; box-sizing: border-box; cursor: crosshair; }}
        .cell-bg.masked {{ background: rgba(76, 175, 80, 0.15); border: 1px solid rgba(76, 175, 80, 0.5); }}
        .compass-label {{ color: #555; font-weight: bold; font-size: 14px; position: absolute; }}
    </style>
</head>
<body>

<div id="sidebar">
    <h1>Architecture Optimizer v3</h1>
    <p class="header-desc">매스 바운더리 내 실배치 유전 알고리즘</p>
    
    <div class="stat-box">
        <label style="font-size: 11px; color:#aaa;">층 선택:</label>
        <select id="floor-select" style="width: 100%; padding: 8px; background: #111; color: #fff; border: 1px solid #444; border-radius: 4px; margin-top: 5px;">
            <option value="1F">1F (공용/관리)</option>
            <option value="2F" selected>2F (1학년/허브)</option>
            <option value="3F">3F (2학년/특별)</option>
            <option value="4F">4F (3학년/특별)</option>
        </select>
    </div>

    <div class="mode-group">
        <label style="font-size: 11px; color:#aaa;">그리기 도구:</label>
        <div class="btn-row">
            <button id="mode-draw" class="active" onclick="setMode('draw')">🎨 매스 그리기</button>
            <button id="mode-erase" onclick="setMode('erase')">🧽 지우기</button>
        </div>
        <div class="btn-row" style="margin-top:5px;">
            <button onclick="clearMask()">전체 삭제</button>
            <button onclick="fillBasicMask()">기본 ㄷ자</button>
        </div>
        <p style="font-size:10px; color:#666; margin:5px 0 0 0;">* 초록 영역 안에서만 시뮬레이션이 진행됩니다.</p>
    </div>

    <button id="btn-toggle" class="start-btn" onclick="toggleOptimization()">🚀 최적화 시작</button>
    
    <div class="stat-box">
        <b>Generation:</b> <span id="val-gen">0</span><br>
        <b>Best Score:</b> <span id="val-score" class="score-tag">0</span>
        <div class="legend" id="color-legend"></div>
    </div>

    <div style="flex:1; overflow-y:auto;">
        <h3 style="font-size: 13px; margin-bottom: 10px; color:#888;">Top 5 Alternatives</h3>
        <div id="history"></div>
    </div>
</div>

<div id="main">
    <div class="compass-label" style="top: 10px;">N (북) - 관리/행정 권장</div>
    <div id="grid"></div>
    <div class="compass-label" style="bottom: 10px; color: #ff9800;">S (남) - 일반교실 선호 (일조량 최우선)</div>
</div>

<script>
const dbData = {json_data};

const GRID_ROWS = 15;
const GRID_COLS = 16;
const CELL_W = 42; 
const CELL_H = 39.5; 

const SHAPES = {{
    1: [[[0,0]]],
    2: [[[0,0],[1,0]], [[0,0],[0,1]]],
    3: [
        [[0,0],[1,0],[2,0]], [[0,0],[0,1],[0,2]], // Linear
        [[0,0],[1,0],[0,1]], [[0,0],[1,0],[1,1]], [[1,0],[0,1],[1,1]] // L-shapes
    ],
    4: [
        [[0,0],[1,0],[0,1],[1,1]], // Square
        [[0,0],[1,0],[2,0],[3,0]], [[0,0],[0,1],[0,2],[0,3]], // Linear
        [[0,0],[1,0],[2,0],[1,0],[1,1]], // T-ish
        [[0,0],[1,0],[2,0],[0,1]] // L
    ]
}};

const colors = {{
    "교과교실(이론)": "#FF8A80", 
    "교과교실(실습)": "#FFD180", 
    "부속공간": "#FFFF8D",
    "융복합시설(중앙허브)": "#B9F6CA", 
    "지원시설(교용)": "#80D8FF", 
    "지원시설(학생용)": "#B388FF", 
    "관리행정시설": "#CFD8DC"
}};

let maskMap = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
let currentMode = 'draw';
let isMouseDown = false;
let optimizer = null;
let isRunning = false;
let topLayouts = [];
let animFrame;

function initUI() {{
    const gridEl = document.getElementById("grid");
    gridEl.style.width = (GRID_COLS * CELL_W) + "px";
    gridEl.style.height = (GRID_ROWS * CELL_H) + "px";
    
    gridEl.addEventListener('mousedown', () => isMouseDown = true);
    document.addEventListener('mouseup', () => isMouseDown = false);
    
    // Legend
    const legend = document.getElementById("color-legend");
    Object.keys(colors).forEach(cat => {{
        legend.innerHTML += `<div class="legend-item"><div class="legend-color" style="background:${{colors[cat]}}"></div>${{cat.substring(0,4)}}</div>`;
    }});

    drawGrid();
    fillBasicMask();
}}

function drawGrid() {{
    const gridEl = document.getElementById("grid");
    gridEl.innerHTML = '';
    for(let r=0; r<GRID_ROWS; r++) {{
        for(let c=0; c<GRID_COLS; c++) {{
            let bg = document.createElement("div");
            bg.className = "cell-bg" + (maskMap[r][c] ? " masked" : "");
            bg.style.width = CELL_W + "px";
            bg.style.height = CELL_H + "px";
            bg.style.left = (c * CELL_W) + "px";
            bg.style.top = (r * CELL_H) + "px";
            
            const updateCell = () => {{
                if(isRunning) return;
                maskMap[r][c] = (currentMode === 'draw' ? 1 : 0);
                bg.className = "cell-bg" + (maskMap[r][c] ? " masked" : "");
            }};
            
            bg.addEventListener('mousedown', updateCell);
            bg.addEventListener('mouseover', () => {{ if(isMouseDown) updateCell(); }});
            gridEl.appendChild(bg);
        }}
    }}
}}

function setMode(m) {{
    currentMode = m;
    document.getElementById("mode-draw").className = (m==='draw'?'active':'');
    document.getElementById("mode-erase").className = (m==='erase'?'active':'');
}}

function clearMask() {{ maskMap = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0)); drawGrid(); }}
function fillBasicMask() {{
    clearMask();
    for(let r=2; r<13; r++) {{
        for(let c=2; c<14; c++) {{
            if(r < 5 || c < 5 || c > 10) maskMap[r][c] = 1;
        }}
    }}
    drawGrid();
}}

class Evolution {{
    constructor(rooms) {{
        this.rooms = rooms;
        this.gen = 0;
        this.layout = rooms.map(r => ({{
            id: r.id,
            x: Math.floor(Math.random() * GRID_COLS),
            y: Math.floor(Math.random() * GRID_ROWS),
            shapeObj: SHAPES[r.modules] ? SHAPES[r.modules][0] : SHAPES[1][0],
            room: r
        }}));
        this.score = -Infinity;
        this.best = null;
    }}

    mutate() {{
        let next = JSON.parse(JSON.stringify(this.layout));
        let rIdx = Math.floor(Math.random() * next.length);
        let move = Math.random();
        
        if(move < 0.6) {{ // Position jump (weighted towards mask)
            let trials = 0;
            while(trials < 10) {{
                let nx = Math.floor(Math.random() * GRID_COLS);
                let ny = Math.floor(Math.random() * GRID_ROWS);
                if(maskMap[ny][nx] === 1) {{
                    next[rIdx].x = nx; next[rIdx].y = ny;
                    break;
                }}
                trials++;
            }}
        }} else {{ // Shape change
            let m = next[rIdx].room.modules;
            if(SHAPES[m]) next[rIdx].shapeObj = SHAPES[m][Math.floor(Math.random()*SHAPES[m].length)];
        }}
        return next;
    }}

    evaluate(layout) {{
        let score = 0;
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let overlaps = 0;
        let outOfMask = 0;
        let pos = {{}};

        // Hub/PocketHub IDs for connectivity
        let hubNodes = layout.filter(l => l.room.name.includes("허브") || l.room.name.includes("홈베이스"));

        for(let item of layout) {{
            let cx = 0, cy = 0;
            for(let cell of item.shapeObj) {{
                let gx = item.x + cell[0];
                let gy = item.y + cell[1];
                if(gx >= 0 && gx < GRID_COLS && gy >= 0 && gy < GRID_ROWS) {{
                    grid[gy][gx]++;
                    if(grid[gy][gx] > 1) overlaps++;
                    if(maskMap[gy][gx] === 0) outOfMask++;
                }} else {{ outOfMask++; }}
                cx += gx; cy += gy;
            }}
            pos[item.id] = {{ x: cx / item.shapeObj.length, y: cy / item.shapeObj.length }};
        }}

        score -= overlaps * 5000;
        score -= outOfMask * 10000;

        for(let item of layout) {{
            let p1 = pos[item.id];
            
            // 1. South Orientation for Classrooms
            if(item.room.category === "교과교실(이론)") {{
                score += (p1.y) * 50; // Higher Y is South
            }}

            // 2. Hub-Centricity (Hubs should be central to the masked mass)
            if(item.room.name.includes("허브")) {{
                // Calculate distance to all other rooms on this floor
                for(let other of layout) {{
                    if(other.id === item.id) continue;
                    let p2 = pos[other.id];
                    let d = Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
                    score -= d * 5; // Hubs want to be central to everything
                }}
            }}

            // 3. Adjacency
            for(let targetName of item.room.adj) {{
                let targets = layout.filter(l => l.room.name === targetName);
                for(let t of targets) {{
                    let p2 = pos[t.id];
                    let d = Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
                    score -= (d * 30);
                }}
            }}
        }}
        return score;
    }}

    step() {{
        for(let i=0; i<100; i++) {{
            let next = this.mutate();
            let s = this.evaluate(next);
            if(s > this.score || Math.random() < 0.01) {{
                this.layout = next;
                this.score = s;
                if(!this.best || s > this.best.score) {{
                    let {{overlaps, outOfMask}} = this.getStats(next);
                    if(overlaps === 0 && outOfMask === 0) {{
                        this.best = {{ score: s, layout: JSON.parse(JSON.stringify(next)) }};
                        updateTop(this.best);
                    }}
                }}
            }}
        }}
        this.gen++;
    }}

    getStats(layout) {{
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let overlaps = 0, outOfMask = 0;
        for(let item of layout) {{
            for(let cell of item.shapeObj) {{
                let gx = item.x + cell[0], gy = item.y + cell[1];
                if(gx>=0 && gx<GRID_COLS && gy>=0 && gy<GRID_ROWS) {{
                    grid[gy][gx]++; if(grid[gy][gx]>1) overlaps++;
                    if(maskMap[gy][gx]===0) outOfMask++;
                }} else outOfMask++;
            }}
        }}
        return {{overlaps, outOfMask}};
    }}
}}

function updateTop(best) {{
    if(topLayouts.some(t => t.score === best.score)) return;
    topLayouts.push(best);
    topLayouts.sort((a,b)=>b.score - a.score);
    if(topLayouts.length > 5) topLayouts.pop();
    renderHistory();
}}

function renderHistory() {{
    const h = document.getElementById("history");
    h.innerHTML = '';
    topLayouts.forEach((t, i) => {{
        let div = document.createElement("div");
        div.className = "history-item";
        div.innerHTML = `<span>Alt #${{i+1}}</span><span class="score-tag">${{Math.round(t.score)}}</span>`;
        div.onclick = () => {{ if(isRunning) toggleOptimization(); renderLayout(t.layout); }};
        h.appendChild(div);
    }});
}}

function renderLayout(layout) {{
    document.querySelectorAll('.cell').forEach(e => e.remove());
    layout.forEach(item => {{
        item.shapeObj.forEach((cell, i) => {{
            let gx = item.x + cell[0], gy = item.y + cell[1];
            if(gx<0 || gx>=GRID_COLS || gy<0 || gy>=GRID_ROWS) return;
            let div = document.createElement("div");
            div.className = "cell";
            div.style.left = (gx * CELL_W) + "px";
            div.style.top = (gy * CELL_H) + "px";
            div.style.width = CELL_W + "px";
            div.style.height = CELL_H + "px";
            div.style.backgroundColor = colors[item.room.category] || "#fff";
            if(i === 0) div.innerText = item.room.name.substring(0,4);
            document.getElementById("grid").appendChild(div);
        }});
    }});
}}

function toggleOptimization() {{
    if(!isRunning) {{
        let floor = document.getElementById("floor-select").value;
        let rooms = dbData.nodes.filter(n => n.floor === floor).map(n => ({{
            id: n.id, name: n.name.replace(/_\\d+/g,''), category: n.category, 
            modules: Math.max(1, Math.round(n.area/66.36)), adj: n.adjacent_to_types
        }}));
        if(!optimizer) optimizer = new Evolution(rooms);
        isRunning = true;
        document.getElementById("btn-toggle").innerText = "⏸ 시뮬레이션 일시정지";
        document.getElementById("btn-toggle").className = "start-btn stop";
        loop();
    }} else {{
        isRunning = false;
        document.getElementById("btn-toggle").innerText = "🚀 최적화 시작";
        document.getElementById("btn-toggle").className = "start-btn";
        cancelAnimationFrame(animFrame);
    }}
}}

function loop() {{
    if(!isRunning) return;
    optimizer.step();
    renderLayout(optimizer.layout);
    document.getElementById("val-gen").innerText = optimizer.gen;
    document.getElementById("val-score").innerText = Math.round(optimizer.score);
    animFrame = requestAnimationFrame(loop);
}}

window.onload = initUI;
</script>
</body>
</html>
"""

with open('Space_Galapagos_v3.html', 'w', encoding='utf-8') as f:
    f.write(html)
