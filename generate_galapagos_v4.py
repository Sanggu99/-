import json

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Galapagos 웹 v4 (Site Context & Floor Plan Optimizer)</title>
    <style>
        body {{ font-family: 'Pretendard', sans-serif; background: #0a0a0a; color: #f0f0f0; margin: 0; display: flex; height: 100vh; overflow: hidden; }}
        #sidebar {{ width: 380px; background: #1a1a1a; padding: 20px; border-right: 1px solid #333; display: flex; flex-direction: column; gap: 10px; overflow-y: auto; box-shadow: 4px 0 15px rgba(0,0,0,0.6); z-index: 10; }}
        #main {{ flex: 1; position: relative; background: #111; display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden; }}
        
        h1 {{ margin: 0; font-size: 18px; color: #4caf50; display: flex; align-items: center; gap: 8px; }}
        .badge {{ background: #333; padding: 2px 6px; border-radius: 4px; font-size: 10px; color: #aaa; }}
        
        .panel {{ background: #222; padding: 12px; border-radius: 8px; border: 1px solid #333; }}
        .label-sm {{ font-size: 11px; color: #888; margin-bottom: 5px; display: block; }}

        button {{ background: #333; color: #fff; border: 1px solid #444; padding: 8px; font-weight: bold; border-radius: 4px; cursor: pointer; transition: 0.2s; }}
        button:hover {{ background: #444; }}
        button.active {{ background: #4caf50; color: #fff; border-color: #81c784; }}
        button.start-btn {{ background: #2e7d32; padding: 15px; font-size: 16px; border: none; width: 100%; margin: 10px 0; }}
        button.stop {{ background: #c62828; }}

        /* Program List Table */
        .prog-table {{ width: 100%; font-size: 11px; border-collapse: collapse; margin-top: 5px; }}
        .prog-table th {{ text-align: left; color: #888; border-bottom: 1px solid #444; padding: 4px; }}
        .prog-table td {{ padding: 4px; border-bottom: 1px solid #333; }}
        .prog-total {{ font-weight: bold; color: #4caf50; border-top: 2px solid #444; }}

        /* Site Context UI */
        #site-wrapper {{ position: relative; border: 2px solid #444; background: #151515; }}
        #grid {{ position: absolute; top: 0; left: 0; border: 1px solid #333; background: #1a1a1a; }}
        .context-label {{ position: absolute; font-size: 12px; font-weight: bold; color: #666; pointer-events: none; text-transform: uppercase; }}
        .entrance-label {{ color: #2196f3; font-weight: 800; }}
        
        .cell {{ position: absolute; border: 1px solid rgba(0,0,0,0.4); box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 9px; font-weight: 900; color: #000; overflow: hidden; pointer-events: none; word-break: break-all; text-align: center; line-height: 1; }}
        .cell-bg {{ position: absolute; border: 0.5px solid #222; box-sizing: border-box; cursor: crosshair; }}
        .cell-bg.masked {{ background: rgba(76, 175, 80, 0.12); border: 1px solid rgba(76, 175, 80, 0.4); }}
        
        #history {{ display: flex; flex-direction: column; gap: 6px; }}
        .history-item {{ background: #252525; padding: 8px 12px; cursor: pointer; font-size: 11px; border-radius: 6px; border: 1px solid #333; display:flex; justify-content: space-between; align-items: center; }}
        .history-item:hover {{ border-color: #4caf50; background: #2a2a2a; }}
        .score-val {{ font-family: monospace; color: #4caf50; font-weight: bold; }}
    </style>
</head>
<body>

<div id="sidebar">
    <h1>Architecture Optimizer <span class="badge">v4</span></h1>
    
    <div class="panel">
        <label class="label-sm">층 선택 (프로그램 자동 변경):</label>
        <select id="floor-select" style="width: 100%; padding: 8px; background: #111; color: #fff; border: 1px solid #444; border-radius: 4px;">
            <option value="1F">1F (공용/지원/관리)</option>
            <option value="2F" selected>2F (1학년/중앙허브)</option>
            <option value="3F">3F (2학년/실습교과)</option>
            <option value="4F">4F (3학년/실습교과)</option>
        </select>
    </div>

    <div class="panel">
        <label class="label-sm">매스 바운더리 설정:</label>
        <div style="display: flex; gap: 5px;">
            <button id="mode-draw" class="active" onclick="setMode('draw')" style="flex:1;">🎨 그리기</button>
            <button id="mode-erase" onclick="setMode('erase')" style="flex:1;">🧽 지우기</button>
        </div>
        <div style="display: flex; gap: 5px; margin-top: 5px;">
            <button onclick="clearMask()" style="flex:1; font-size:11px;">초기화</button>
            <button onclick="fillBasicMask()" style="flex:1; font-size:11px;">기본 배치</button>
        </div>
    </div>

    <button id="btn-toggle" class="start-btn" onclick="toggleOptimization()">🚀 최적화 시작</button>

    <div class="panel" style="flex:1; overflow-y:auto;">
        <label class="label-sm">현재 층 스페이스 프로그램:</label>
        <div id="program-info">
            <table class="prog-table">
                <thead><tr><th>실명</th><th>수</th><th>면적</th></tr></thead>
                <tbody id="prog-list-body"></tbody>
            </table>
        </div>
    </div>

    <div class="panel">
        <label class="label-sm">Top 5 Best Layouts (High Scores Only):</label>
        <div id="history">잠시 후 저장을 시작합니다...</div>
    </div>
</div>

<div id="main">
    <div id="site-wrapper">
        <!-- Grid stays inside site-wrapper -->
        <div id="grid"></div>
        
        <!-- Context Labels -->
        <div class="context-label" style="top: -25px; left: 50%; transform: translateX(-50%);">NORTH: 고층 아파트 (침해 주의)</div>
        <div class="context-label" style="bottom: -25px; left: 50%; transform: translateX(-50%); color: #ffeb3b;">SOUTH: 대로 / <span class="entrance-label">주출입구</span></div>
        <div class="context-label" style="top: 50%; left: -140px; transform: translateY(-50%) rotate(-90deg);">WEST: 고층 아파트</div>
        <div class="context-label" style="top: 50%; right: -140px; transform: translateY(-50%) rotate(90deg); color: #4caf50;">EAST: 공원 / <span class="entrance-label">부출입구</span></div>
    </div>
    
    <div style="margin-top: 40px; font-size: 11px; color: #555; text-align: center;">
        <b>최적화 지표:</b> 1. 교실 남향(South) 선호 | 2. 허브 중심 배치 | 3. 복도 가독성(실간 이격) | 4. 프로그램 인접성<br>
        Generation: <span id="val-gen" style="color:#888;">0</span> | Current Score: <span id="val-score" style="color:#4caf50;">0</span>
    </div>
</div>

<script>
const dbData = {json_data};

// Site Size: 135x124m. Module: 8.4x7.9m.
const SITE_W = 135; 
const SITE_H = 124;
const PPCM = 4.5; // Scale: Pixels per meter

const GRID_COLS = 16; 
const GRID_ROWS = 15;
const CELL_W = 8.4 * PPCM; 
const CELL_H = 7.9 * PPCM; 

const colors = {{
    "교과교실(이론)": "#FF9E80", "교과교실(실습)": "#FFD180", "부속공간": "#FFFF8D",
    "융복합시설(중앙허브)": "#B9F6CA", "지원시설(교용)": "#80D8FF", "지원시설(학생용)": "#B388FF", "관리행정시설": "#CFD8DC"
}};

const SHAPES = {{
    1: [[[0,0]]],
    2: [[[0,0],[1,0]], [[0,0],[0,1]]],
    3: [[[0,0],[1,0],[2,0]], [[0,0],[0,1],[0,2]], [[0,0],[1,0],[0,1]]],
    4: [[[0,0],[1,0],[0,1],[1,1]], [[0,0],[1,0],[2,0],[3,0]], [[0,0],[1,0],[2,0],[0,1]]]
}};

let maskMap = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
let currentMode = 'draw';
let isMouseDown = false;
let optimizer = null;
let isRunning = false;
let topLayouts = [];
let animFrame;

function initUI() {{
    const wrapper = document.getElementById("site-wrapper");
    wrapper.style.width = (SITE_W * PPCM) + "px";
    wrapper.style.height = (SITE_H * PPCM) + "px";

    const gridEl = document.getElementById("grid");
    gridEl.style.width = (GRID_COLS * CELL_W) + "px";
    gridEl.style.height = (GRID_ROWS * CELL_H) + "px";
    gridEl.style.left = ((SITE_W * PPCM - GRID_COLS * CELL_W)/2) + "px";
    gridEl.style.top = ((SITE_H * PPCM - GRID_ROWS * CELL_H)/2) + "px";

    gridEl.addEventListener('mousedown', () => isMouseDown = true);
    document.addEventListener('mouseup', () => isMouseDown = false);
    
    updateProgramInfo();
    drawGrid();
    fillBasicMask();
}}

function updateProgramInfo() {{
    const floor = document.getElementById("floor-select").value;
    const nodes = dbData.nodes.filter(n => n.floor === floor);
    const tbody = document.getElementById("prog-list-body");
    tbody.innerHTML = '';
    
    let totalArea = 0;
    let counts = {{}};
    nodes.forEach(n => {{
        let name = n.name.split('_')[0];
        if(!counts[name]) counts[name] = {{ count: 1, area: n.area, cat: n.category }};
        else counts[name].count++;
        totalArea += n.area;
    }});

    for(let name in counts) {{
        let row = tbody.insertRow();
        row.innerHTML = `<td>${{name}}</td><td>${{counts[name].count}}</td><td>${{Math.round(counts[name].area)}}㎡</td>`;
    }}

    let commonArea = totalArea * 0.4;
    let totalPlusCommon = totalArea + commonArea;

    let totalRow = tbody.insertRow();
    totalRow.className = 'prog-total';
    totalRow.innerHTML = `<td><b>Net Area</b></td><td>-</td><td><b>${{Math.round(totalArea)}}㎡</b></td>`;
    
    let commRow = tbody.insertRow();
    commRow.innerHTML = `<td style="color:#888;">Shared(40%)</td><td>-</td><td style="color:#888;">+${{Math.round(commonArea)}}㎡</td>`;
    
    let sumRow = tbody.insertRow();
    sumRow.innerHTML = `<td><b>Total Floor</b></td><td>-</td><td><b>${{Math.round(totalPlusCommon)}}㎡</b></td>`;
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
            
            const p = () => {{
                if(isRunning) return;
                maskMap[r][c] = (currentMode === 'draw' ? 1 : 0);
                bg.className = "cell-bg" + (maskMap[r][c] ? " masked" : "");
            }};
            bg.addEventListener('mousedown', p);
            bg.addEventListener('mouseover', () => {{ if(isMouseDown) p(); }});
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
    for(let r=3; r<12; r++) {{
        for(let c=3; c<13; c++) {{
            if(r < 5 || c < 5 || c > 10) maskMap[r][c] = 1;
        }}
    }}
    drawGrid();
}}

class Evolutionary {{
    constructor(rooms) {{
        this.rooms = rooms;
        this.generation = 0;
        this.temp = 100;
        this.layout = rooms.map(r => ({{
            id: r.id, 
            x: Math.floor(Math.random()*GRID_COLS), y: Math.floor(Math.random()*GRID_ROWS),
            shape: SHAPES[r.mods] ? SHAPES[r.mods][0] : SHAPES[1][0],
            room: r
        }}));
        this.score = -1e9;
        this.best = null;
    }}

    step() {{
        for(let i=0; i<120; i++) {{
            let next = JSON.parse(JSON.stringify(this.layout));
            let rIdx = Math.floor(Math.random() * next.length);
            
            if(Math.random() < 0.7) {{ // Smooth move
                next[rIdx].x += Math.floor(Math.random()*3)-1;
                next[rIdx].y += Math.floor(Math.random()*3)-1;
            }} else {{
                let m = next[rIdx].room.mods;
                if(SHAPES[m]) next[rIdx].shape = SHAPES[m][Math.floor(Math.random()*SHAPES[m].length)];
            }}

            let s = this.evaluate(next);
            if(s > this.score || Math.random() < Math.exp((s - this.score)/this.temp)) {{
                this.layout = next;
                this.score = s;
                if(!this.best || s > this.best.score) {{
                    if(this.isHealthy(next)) {{
                        this.best = {{ score: s, layout: JSON.parse(JSON.stringify(next)) }};
                        saveTop(this.best);
                    }}
                }}
            }}
        }}
        this.generation++;
        this.temp *= 0.9995;
    }}

    isHealthy(layout) {{
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let overlaps = 0, out = 0;
        for(let item of layout) {{
            for(let c of item.shape) {{
                let gx=item.x+c[0], gy=item.y+c[1];
                if(gx>=0 && gx<GRID_COLS && gy>=0 && gy<GRID_ROWS) {{
                    grid[gy][gx]++; if(grid[gy][gx]>1) overlaps++;
                    if(maskMap[gy][gx]===0) out++;
                }} else out++;
            }}
        }}
        return overlaps === 0 && out === 0;
    }}

    evaluate(layout) {{
        let s = 0;
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let o = 0, out = 0;
        let pos = {{}};

        for(let item of layout) {{
            let cx=0, cy=0;
            for(let c of item.shape) {{
                let gx=item.x+c[0], gy=item.y+c[1];
                if(gx>=0 && gx<GRID_COLS && gy>=0 && gy<GRID_ROWS) {{
                    grid[gy][gx]++; if(grid[gy][gx]>1) o++;
                    if(maskMap[gy][gx]===0) out++;
                }} else out++;
                cx+=gx; cy+=gy;
            }}
            pos[item.id] = {{ x: cx/item.shape.length, y: cy/item.shape.length }};
        }}

        s -= o * 50000;
        s -= out * 80000;

        for(let item of layout) {{
            let p1 = pos[item.id];
            // 1. South Preference for Classrooms
            if(item.room.cat === "교과교실(이론)") {{
                s += (p1.y) * 1500; // Strong South gravity
            }} else if(item.room.cat.includes("관리")) {{
                s -= (p1.y) * 500; // North gravity for admin
            }}

            // 2. Interaction Spacing (Fake Corridors)
            // Penalize too many neighbors to force linear progression (simulated corridor)
            for(let other of layout) {{
                if(other.id === item.id) continue;
                let p2 = pos[other.id];
                let dist = Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
                if(dist < 1.1) s -= 500; // Penalize touching too tight (overcrowding)
            }}

            // 3. Adjacency
            for(let adjName of item.room.adj) {{
                let targets = layout.filter(x => x.room.name === adjName);
                for(let t of targets) {{
                    let p2 = pos[t.id];
                    let dist = Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
                    s -= (dist * 400); // Pull friends together
                }}
            }}
        }}
        return s;
    }}
}}

function saveTop(best) {{
    if(topLayouts.some(t => Math.abs(t.score - best.score) < 100)) return;
    topLayouts.push(best);
    topLayouts.sort((a,b)=>b.score - a.score);
    if(topLayouts.length > 5) topLayouts.pop();
    renderHistory();
}}

function renderHistory() {{
    const h = document.getElementById("history");
    h.innerHTML = '';
    topLayouts.forEach((t, i) => {{
        let d = document.createElement("div");
        d.className = "history-item";
        d.innerHTML = `<span>Option ${{i+1}}</span> <span class="score-val">${{Math.round(t.score)}}</span>`;
        d.onclick = () => {{ if(isRunning) toggleOptimization(); renderLayout(t.layout); }};
        h.appendChild(d);
    }});
}}

function renderLayout(layout) {{
    document.querySelectorAll('.cell').forEach(e => e.remove());
    layout.forEach(item => {{
        item.shape.forEach((c, i) => {{
            let gx=item.x+c[0], gy=item.y+c[1];
            if(gx<0 || gx>=GRID_COLS || gy<0 || gy>=GRID_ROWS) return;
            let div = document.createElement("div");
            div.className = "cell";
            div.style.left = (gx * CELL_W) + "px"; div.style.top = (gy * CELL_H) + "px";
            div.style.width = CELL_W + "px"; div.style.height = CELL_H + "px";
            div.style.backgroundColor = colors[item.room.cat] || "#fff";
            if(i===0) div.innerText = item.room.nm.substring(0,6);
            document.getElementById("grid").appendChild(div);
        }});
    }});
}}

function toggleOptimization() {{
    const btn = document.getElementById("btn-toggle");
    if(!isRunning) {{
        let f = document.getElementById("floor-select").value;
        let p = dbData.nodes.filter(n => n.floor === f).map(n => ({{
            id: n.id, nm: n.name.replace(/_\\d+/,''), cat: n.category,
            mods: Math.max(1, Math.round(n.area/66.36)), adj: n.adjacent_to_types
        }}));
        if(!optimizer || optimizer.rooms[0].id !== p[0].id) optimizer = new Evolutionary(p);
        isRunning = true;
        btn.innerText = "⏸ PAUSE SIMULATION"; btn.className = "start-btn stop";
        loop();
    }} else {{
        isRunning = false;
        btn.innerText = "🚀 RESUME OPTIMIZATION"; btn.className = "start-btn";
        cancelAnimationFrame(animFrame);
    }}
}}

function loop() {{
    if(!isRunning) return;
    optimizer.step();
    renderLayout(optimizer.layout);
    document.getElementById("val-gen").innerText = optimizer.generation;
    document.getElementById("val-score").innerText = Math.round(optimizer.score);
    animFrame = requestAnimationFrame(loop);
}}

document.getElementById("floor-select").addEventListener('change', () => {{
    if(isRunning) toggleOptimization();
    optimizer = null;
    updateProgramInfo();
    drawGrid();
    renderLayout([]);
}});

window.onload = initUI;
</script>
</body>
</html>
"""

with open('Space_Galapagos_v4.html', 'w', encoding='utf-8') as f:
    f.write(html)
