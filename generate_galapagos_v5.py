import json

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Galapagos 웹 v5 (Corridor Connectivity & Smart Mutation)</title>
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

        /* Context UI */
        #site-wrapper {{ position: relative; border: 2px solid #444; background: #151515; }}
        #grid {{ position: absolute; top: 0; left: 0; border: 1px solid #333; background: #1a1a1a; box-shadow: 0 0 20px rgba(0,0,0,0.8); }}
        .context-label {{ position: absolute; font-size: 12px; font-weight: bold; color: #666; pointer-events: none; text-transform: uppercase; }}
        .entrance-label {{ color: #2196f3; font-weight: 800; }}
        
        .cell {{ position: absolute; border: 1px solid rgba(0,0,0,0.4); box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 9px; font-weight: 900; color: #000; overflow: hidden; pointer-events: none; word-break: break-all; text-align: center; line-height: 1; transition: transform 0.1s; }}
        .cell-anchor {{ border: 2px solid #000 !important; z-index: 2; }}
        .cell-bg {{ position: absolute; border: 1px dotted #333; box-sizing: border-box; cursor: crosshair; }}
        .cell-bg.masked {{ background: rgba(76, 175, 80, 0.15); border: 1px solid rgba(76, 175, 80, 0.4); }}
        
        #history {{ display: flex; flex-direction: column; gap: 6px; }}
        .history-item {{ background: #252525; padding: 8px 12px; cursor: pointer; font-size: 11px; border-radius: 6px; border: 1px solid #333; display:flex; justify-content: space-between; align-items: center; }}
        .history-item:hover {{ border-color: #4caf50; background: #2a2a2a; }}
        .score-val {{ font-family: monospace; color: #4caf50; font-weight: bold; }}
    </style>
</head>
<body>

<div id="sidebar">
    <h1>Architecture Optimizer <span class="badge">v5</span></h1>
    <p style="font-size: 11px; color: #aaa; margin: 0 0 10px 0;">복도 끊김(막다른 길) 방지 알고리즘 적용</p>
    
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
        <label class="label-sm">건물 바운더리 마스크:</label>
        <div style="display: flex; gap: 5px;">
            <button id="mode-draw" class="active" onclick="setMode('draw')" style="flex:1;">🎨 그리기</button>
            <button id="mode-erase" onclick="setMode('erase')" style="flex:1;">🧽 지우기</button>
        </div>
        <div style="display: flex; gap: 5px; margin-top: 5px;">
            <button onclick="clearMask()" style="flex:1; font-size:11px;">전체 지우기</button>
            <button onclick="fillBasicMask(2)" style="flex:1; font-size:11px;">편복도(2줄) L자</button>
            <button onclick="fillBasicMask(3)" style="flex:1; font-size:11px;">중복도(3줄) ㄷ자</button>
        </div>
    </div>

    <button id="btn-toggle" class="start-btn" onclick="toggleOptimization()">🚀 최적화 시작</button>

    <div class="panel" style="flex:1; overflow-y:auto;">
        <label class="label-sm">Top 5 Best Layouts (Valid Corridor Only):</label>
        <div id="history">아직 유효한 배치가 없습니다...</div>
    </div>
</div>

<div id="main">
    <div id="site-wrapper">
        <div id="grid"></div>
        <div class="context-label" style="top: -25px; left: 50%; transform: translateX(-50%);">NORTH: 아파트</div>
        <div class="context-label" style="bottom: -25px; left: 50%; transform: translateX(-50%); color: #ffeb3b;">SOUTH: 대로 / <span class="entrance-label">주출입구</span></div>
        <div class="context-label" style="top: 50%; left: -80px; transform: translateY(-50%) rotate(-90deg);">WEST</div>
        <div class="context-label" style="top: 50%; right: -120px; transform: translateY(-50%) rotate(90deg); color: #4caf50;">EAST: 공원</div>
    </div>
    
    <div style="margin-top: 40px; font-size: 11px; color: #555; text-align: center; line-height:1.5;">
        <b>Generation:</b> <span id="val-gen" style="color:#888;">0</span> | <b>Temp:</b> <span id="val-temp" style="color:#888;">0</span> | <b>Best Score:</b> <span id="val-score" style="color:#4caf50;">0</span><br>
        유전 알고리즘 상태: <span id="val-status">대기 중</span>
    </div>
</div>

<script>
const dbData = {json_data};

// Site Size: 135x124m. Module: 8.4x7.9m.
const SITE_W = 135; 
const SITE_H = 124;
const PPCM = 4.5;

const GRID_COLS = 16; 
const GRID_ROWS = 15;
const CELL_W = 8.4 * PPCM; 
const CELL_H = 7.9 * PPCM; 

const colors = {{
    "교과교실(이론)": "#FF9E80", "교과교실(실습)": "#FFD180", "부속공간": "#FFFF8D",
    "융복합시설(중앙허브)": "#B9F6CA", "지원시설(교용)": "#80D8FF", "지원시설(학생용)": "#B388FF", "관리행정시설": "#CFD8DC"
}};

// Shapes up to 5 modules
const SHAPES = {{
    1: [[[0,0]]],
    2: [[[0,0],[1,0]], [[0,0],[0,1]]],
    3: [[[0,0],[1,0],[2,0]], [[0,0],[0,1],[0,2]], [[0,0],[1,0],[0,1]], [[0,0],[0,1],[1,1]], [[0,0],[1,0],[1,1]], [[1,0],[0,1],[1,1]]],
    4: [[[0,0],[1,0],[0,1],[1,1]], [[0,0],[1,0],[2,0],[3,0]], [[0,0],[0,1],[0,2],[0,3]], [[0,0],[1,0],[2,0],[0,1]]],
    5: [[[0,0],[1,0],[2,0],[0,1],[0,2]], [[0,0],[1,0],[2,0],[1,1],[1,2]]] // Complex shapes for large spaces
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
    
    drawGrid();
    fillBasicMask(2);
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
function fillBasicMask(width) {{
    clearMask();
    if(width === 2) {{
        // 2-row L shape (편복도)
        for(let r=2; r<=10; r++) {{ maskMap[r][3] = 1; maskMap[r][4] = 1; }}
        for(let c=5; c<=10; c++) {{ maskMap[9][c] = 1; maskMap[10][c] = 1; }}
    }} else {{
        // 3-row U shape (중복도)
        for(let r=2; r<=12; r++) {{
            for(let c=2; c<=13; c++) {{
                if(r < 5 || c < 5 || c > 10) maskMap[r][c] = 1;
            }}
        }}
    }}
    drawGrid();
}}

function getRandomShape(m) {{
    if(m <= 5 && SHAPES[m]) return SHAPES[m][Math.floor(Math.random()*SHAPES[m].length)];
    let w = Math.ceil(Math.sqrt(m));
    if(w>4) w=4;
    let s = [];
    for(let i=0; i<w; i++) for(let j=0; j<Math.ceil(m/w); j++) if(s.length < m) s.push([i,j]);
    return s;
}}

class Evolutionary {{
    constructor(rooms) {{
        this.rooms = rooms;
        this.generation = 0;
        this.temp = 500; // Start hotter to prevent getting stuck early
        this.layout = this.generateValidInitialLayout(rooms);
        this.score = -1e9;
        this.best = null;
        this.stuckCounter = 0;
    }}

    generateValidInitialLayout(rooms) {{
        // Scatter inside the mask roughly
        return rooms.map(r => {{
            let attempts = 0;
            let nx = 0, ny = 0;
            while(attempts < 50) {{
                nx = Math.floor(Math.random()*GRID_COLS);
                ny = Math.floor(Math.random()*GRID_ROWS);
                if(maskMap[ny][nx] === 1) break;
                attempts++;
            }}
            return {{
                id: r.id, x: nx, y: ny,
                shape: getRandomShape(r.mods),
                room: r
            }};
        }});
    }}

    mutate() {{
        let next = JSON.parse(JSON.stringify(this.layout));
        let type = Math.random();

        if (type < 0.15) {{
            // SWAP MUTATION: Great for escaping stuck corners without increasing density
            let r1 = Math.floor(Math.random() * next.length);
            let r2 = Math.floor(Math.random() * next.length);
            let tempX = next[r1].x; let tempY = next[r1].y;
            next[r1].x = next[r2].x; next[r1].y = next[r2].y;
            next[r2].x = tempX; next[r2].y = tempY;
        }} 
        else if (type < 0.6) {{
            // LOCAL MOVE
            let rIdx = Math.floor(Math.random() * next.length);
            next[rIdx].x += Math.floor(Math.random()*3)-1;
            next[rIdx].y += Math.floor(Math.random()*3)-1;
        }} 
        else if (type < 0.8) {{
            // GLOBAL JUMP TO MASK
            let rIdx = Math.floor(Math.random() * next.length);
            next[rIdx].x = Math.floor(Math.random()*GRID_COLS);
            next[rIdx].y = Math.floor(Math.random()*GRID_ROWS);
        }}
        else {{
            // SHAPE MUTATION
            let rIdx = Math.floor(Math.random() * next.length);
            next[rIdx].shape = getRandomShape(next[rIdx].room.mods);
        }}
        return next;
    }}

    step() {{
        let accepted = false;
        // Batch multiple mutations per frame
        for(let i=0; i<150; i++) {{
            let next = this.mutate();
            let {{ score: s, overlaps, out, fragmentedSpaces }} = this.evaluate(next);
            
            // Annealing Acceptance Probability
            if(s > this.score || Math.random() < Math.exp((s - this.score)/this.temp)) {{
                this.layout = next;
                this.score = s;
                accepted = true;
                
                // Only save to Top 5 if it is perfectly VALID (No overlaps, inside mask, contiguous corridor)
                if(overlaps === 0 && out === 0 && fragmentedSpaces <= 1) {{
                    if(!this.best || s > this.best.score) {{
                        this.best = {{ score: s, layout: JSON.parse(JSON.stringify(next)) }};
                        saveTop(this.best);
                        document.getElementById("val-status").innerText = "새로운 유효 배치 발견!";
                        document.getElementById("val-status").style.color = "#4caf50";
                    }}
                }}
            }}
        }}

        if(!accepted) this.stuckCounter++;
        else this.stuckCounter = 0;

        // Reheat if completely stuck
        if(this.stuckCounter > 100) {{
            this.temp = 300; // Quantum leap
            this.stuckCounter = 0;
            document.getElementById("val-status").innerText = "정체 구간 탈출 중 (Re-heating)...";
            document.getElementById("val-status").style.color = "#ff9800";
        }}

        this.generation++;
        this.temp = Math.max(1, this.temp * 0.999);
    }}

    evaluate(layout) {{
        let s = 0;
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let o = 0, out = 0;
        let pos = {{}};

        // 1. Density Plotting
        for(let item of layout) {{
            let cx=0, cy=0;
            for(let c of item.shape) {{
                let gx=item.x+c[0], gy=item.y+c[1];
                if(gx>=0 && gx<GRID_COLS && gy>=0 && gy<GRID_ROWS) {{
                    grid[gy][gx]++; 
                    if(grid[gy][gx]>1) o++;
                    if(maskMap[gy][gx]===0) out++;
                }} else out++;
                cx+=gx; cy+=gy;
            }}
            pos[item.id] = {{ x: cx/item.shape.length, y: cy/item.shape.length }};
        }}

        // Huge structural penalties, but linear enough that it can gradient descend
        s -= o * 20000;
        s -= out * 30000;

        // 2. CORRIDOR CONNECTIVITY CHECK (The Magic Sauce)
        // Find empty cells inside the mask. If they are fragmented (blocked by rooms), penalize!
        let emptyMaskCells = [];
        for(let r=0; r<GRID_ROWS; r++) {{
            for(let c=0; c<GRID_COLS; c++) {{
                if(maskMap[r][c] === 1 && grid[r][c] === 0) {{
                    emptyMaskCells.push({{r, c}});
                }}
            }}
        }}

        let fragmentedSpaces = 0;
        if(emptyMaskCells.length > 0) {{
            let visited = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(false));
            let start = emptyMaskCells[0];
            let queue = [start];
            visited[start.r][start.c] = true;
            let connectedCount = 0;

            // Flood fill
            while(queue.length > 0) {{
                let curr = queue.shift();
                connectedCount++;
                let dirs = [[0,1],[1,0],[0,-1],[-1,0]];
                for(let d of dirs) {{
                    let nr = curr.r + d[0], nc = curr.c + d[1];
                    if(nr>=0 && nr<GRID_ROWS && nc>=0 && nc<GRID_COLS) {{
                        if(maskMap[nr][nc] === 1 && grid[nr][nc] === 0 && !visited[nr][nc]) {{
                            visited[nr][nc] = true;
                            queue.push({{r:nr, c:nc}});
                        }}
                    }}
                }}
            }}
            
            let disconnected = emptyMaskCells.length - connectedCount;
            if(disconnected > 0) {{
                fragmentedSpaces = disconnected;
                s -= disconnected * 5000; // Strong penalty for blocking the hallway
            }}
        }}

        // 3. Adjacency & Orientation Preferences
        for(let item of layout) {{
            let p1 = pos[item.id];
            
            // South Preference for Classrooms
            if(item.room.cat === "교과교실(이론)") {{
                s += (p1.y) * 500; 
            }}

            // Adjacency springs
            for(let adjName of item.room.adj) {{
                let targets = layout.filter(x => x.room.name === adjName);
                for(let t of targets) {{
                    let p2 = pos[t.id];
                    let dist = Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
                    // Reward closeness, heavy penalty if separated
                    s -= (dist * 300); 
                }}
            }}
        }}

        return {{ score: s, overlaps: o, out: out, fragmentedSpaces }};
    }}
}}

function saveTop(best) {{
    // Only save distinctly different layouts
    if(topLayouts.some(t => Math.abs(t.score - best.score) < 50)) return;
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
        d.innerHTML = `<span>🏆 Option ${{i+1}}</span> <span class="score-val">${{Math.round(t.score)}}</span>`;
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
            if(i===0) div.classList.add("cell-anchor"); // Highlight main unit
            
            div.style.left = (gx * CELL_W) + "px"; div.style.top = (gy * CELL_H) + "px";
            div.style.width = CELL_W + "px"; div.style.height = CELL_H + "px";
            div.style.backgroundColor = colors[item.room.cat] || "#fff";
            
            div.innerText = item.room.nm.substring(0,8);
            document.getElementById("grid").appendChild(div);
        }});
    }});
}}

function toggleOptimization() {{
    const btn = document.getElementById("btn-toggle");
    if(!isRunning) {{
        let f = document.getElementById("floor-select").value;
        let p = dbData.nodes.filter(n => n.floor === f).map(n => {{
            return {{
                id: n.id, nm: n.name.replace(/_\d+/,''), cat: n.category,
                mods: Math.max(1, Math.round(n.area/66.36)), adj: n.adjacent_to_types
            }};
        }});
        
        // Prevent running if no mask is drawn
        let maskCount = maskMap.flat().filter(x=>x).length;
        if(maskCount < p.reduce((sum, r)=>sum+r.mods,0)) {{
            alert("바운더리(마스크) 크기가 선택된 층의 프로그램 면적보다 작습니다!\n\n그리기 도구로 색칠을 더 넓게 해주세요.");
            return;
        }}

        if(!optimizer || optimizer.rooms[0].id !== p[0].id) {{
            optimizer = new Evolutionary(p);
            topLayouts = [];
            renderHistory();
        }}
        
        isRunning = true;
        btn.innerText = "⏸ 시뮬레이션 일시정지"; btn.className = "start-btn stop";
        document.getElementById("val-status").innerText = "연산 중...";
        loop();
    }} else {{
        isRunning = false;
        btn.innerText = "🚀 최적화 시작 (Resume)"; btn.className = "start-btn";
        document.getElementById("val-status").innerText = "일시정지됨";
        cancelAnimationFrame(animFrame);
    }}
}}

function loop() {{
    if(!isRunning) return;
    optimizer.step();
    // Throttle rendering for speed
    if(optimizer.generation % 2 === 0) {{
        renderLayout(optimizer.layout);
        document.getElementById("val-gen").innerText = optimizer.generation;
        document.getElementById("val-temp").innerText = optimizer.temp.toFixed(1);
        document.getElementById("val-score").innerText = Math.round(optimizer.score);
    }}
    animFrame = requestAnimationFrame(loop);
}}

document.getElementById("floor-select").addEventListener('change', () => {{
    if(isRunning) toggleOptimization();
    optimizer = null;
    drawGrid();
    renderLayout([]);
    document.getElementById("history").innerHTML = "아직 유효한 배치가 없습니다...";
}});

window.onload = initUI;
</script>
</body>
</html>
"""

with open('Space_Galapagos_v5.html', 'w', encoding='utf-8') as f:
    f.write(html)
