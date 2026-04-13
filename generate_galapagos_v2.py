import json

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Galapagos 웹 시뮬레이터 (마스크 기반 최적화)</title>
    <style>
        body {{ font-family: 'Pretendard', sans-serif; background: #121212; color: #ddd; margin: 0; display: flex; height: 100vh; overflow: hidden; }}
        #sidebar {{ width: 340px; background: #1e1e1e; padding: 20px; border-right: 1px solid #333; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }}
        #main {{ flex: 1; position: relative; background: #111; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
        
        h1 {{ margin: 0; font-size: 18px; color: #fff; border-bottom: 2px solid #555; padding-bottom: 10px; }}
        .stat-box {{ background: #2a2a2a; padding: 10px; border-radius: 6px; font-size: 13px; font-family: monospace; line-height: 1.5; }}
        
        button {{ background: #007bff; color: #fff; border: none; padding: 8px; font-weight: bold; border-radius: 4px; cursor: pointer; transition: 0.2s; }}
        button:hover {{ background: #0056b3; }}
        button.start-btn {{ background: #4caf50; padding: 12px; font-size: 15px; }}
        button.start-btn:hover {{ background: #388e3c; }}
        button.stop {{ background: #f44336; }}
        button.stop:hover {{ background: #d32f2f; }}
        
        .mode-toggle {{ display: flex; background: #333; border-radius: 4px; overflow: hidden; }}
        .mode-toggle button {{ flex: 1; background: transparent; color: #888; border-radius: 0; }}
        .mode-toggle button.active {{ background: #607d8b; color: #fff; }}
        
        #history {{ display: flex; flex-direction: column; gap: 8px; }}
        .history-item {{ background: #333; padding: 8px; cursor: pointer; font-size: 12px; border-radius: 4px; border: 1px solid transparent; display:flex; justify-content: space-between;}}
        .history-item:hover {{ border-color: #4caf50; }}
        
        /* Grid Canvas */
        #grid {{ position: relative; border: 2px solid #555; background: #1a1a1a; margin-top: 10px; user-select: none; }}
        .cell {{ position: absolute; border: 1px solid rgba(0,0,0,0.5); box-sizing: border-box; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; color: #000; overflow: hidden; text-align: center; pointer-events: none; }}
        .cell-bg {{ position: absolute; border: 1px dotted #333; box-sizing: border-box; cursor: pointer; }}
        .cell-bg:hover {{ background: rgba(255,255,255,0.05); }}
        .cell-bg.masked {{ background: rgba(76, 175, 80, 0.1); border: 1px solid rgba(76, 175, 80, 0.4); }}
        
    </style>
</head>
<body>

<div id="sidebar">
    <h1>매스 바운더리 기반<br><span style="font-size:12px; font-weight:normal; color:#aaa;">Space Layout Optimizer</span></h1>
    
    <div>
        <label style="font-size: 12px">최적화 대상 (층):</label>
        <select id="floor-select" style="width: 100%; padding: 5px; margin-top: 5px; background: #333; color: white; border: 1px solid #444;">
            <option value="1F">1F</option>
            <option value="2F" selected>2F</option>
            <option value="3F">3F</option>
            <option value="4F">4F</option>
        </select>
    </div>

    <div>
        <label style="font-size: 12px; margin-bottom:5px; display:block;">현재 모드 (마우스 조작):</label>
        <div class="mode-toggle">
            <button id="mode-draw" class="active" onclick="setMode('draw')">✏️ 바운더리 그리기</button>
            <button id="mode-erase" onclick="setMode('erase')">🧽 지우기</button>
        </div>
        <div style="font-size:11px; color:#888; margin-top:5px;">그리드 위를 마우스로 드래그하여 시뮬레이션이 허용될 <b>건물 외곽선 영역(마스크)</b>을 지정하세요.</div>
    </div>
    
    <button onclick="clearMask()" style="background:#555;">초기화 (전체 지우기)</button>
    <button onclick="fillBasicMask()" style="background:#555;">기본 ㄷ자 배치 불러오기</button>

    <button id="btn-toggle" class="start-btn" onclick="toggleOptimization()">🚀 최적화 시작</button>
    
    <div class="stat-box">
        <b>세대 (Gen):</b> <span id="val-gen">0</span><br>
        <b>온도 (Temp):</b> <span id="val-temp">100.0</span><br>
        <b>최고 점수:</b> <span id="val-score" style="color:#4caf50">0</span>
    </div>

    <div style="border-top: 1px solid #444; padding-top: 15px; flex:1; overflow-y:auto;">
        <h3 style="margin:0 0 10px 0; font-size: 14px;">저장된 우수 대안 (Top 5)</h3>
        <div id="history">작업을 시작하면 저장됩니다.</div>
    </div>
</div>

<div id="main">
    <div style="color: #666; margin-bottom: 5px; font-weight: bold; font-size:12px;">N (북)</div>
    <div id="grid"></div>
    <div style="color: #666; margin-top: 5px; font-weight: bold; font-size:12px;">S (남)</div>
</div>

<script>
const dbData = {json_data};

const GRID_ROWS = 15; // 124m / 7.9m
const GRID_COLS = 16; // 135m / 8.4m
const CELL_W = 42; 
const CELL_H = 39.5; 

const SHAPES = {{
    1: [ [[0,0]] ],
    2: [ [[0,0],[1,0]], [[0,0],[0,1]] ],
    3: [ [[0,0],[1,0],[2,0]], [[0,0],[0,1],[0,2]], [[0,0],[1,0],[0,1]], [[0,0],[1,0],[1,1]], [[0,0],[0,1],[1,1]], [[1,0],[0,1],[1,1]] ],
    4: [ [[0,0],[1,0],[0,1],[1,1]], [[0,0],[1,0],[2,0],[3,0]], [[0,0],[0,1],[0,2],[0,3]], [[0,0],[1,0],[2,0],[0,1]], [[0,0],[1,0],[2,0],[2,1]], [[0,0],[1,0],[0,1],[0,2]] ]
}};

const colors = {{
    "교과교실(이론)": "#FFb3ba", "교과교실(실습)": "#FFdfba", "부속공간": "#ffffba",
    "융복합시설(중앙허브)": "#baffc9", "지원시설(교용)": "#bae1ff", "지원시설(학생용)": "#d0baff", "관리행정시설": "#ffb3e6"
}};

let maskMap = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
let currentMode = 'draw'; // 'draw' or 'erase'
let isMouseDown = false;

const gridEl = document.getElementById("grid");
let optimizer = null;
let isRunning = false;
let topLayouts = [];
let animFrame;

function initUI() {{
    gridEl.style.width = (GRID_COLS * CELL_W) + "px";
    gridEl.style.height = (GRID_ROWS * CELL_H) + "px";
    
    gridEl.addEventListener('mousedown', () => isMouseDown = true);
    document.addEventListener('mouseup', () => isMouseDown = false);
    
    drawMaskGrid();
    fillBasicMask(); // Load default shape
}}

function drawMaskGrid() {{
    gridEl.innerHTML = '';
    for(let r=0; r<GRID_ROWS; r++) {{
        for(let c=0; c<GRID_COLS; c++) {{
            let bg = document.createElement("div");
            bg.className = "cell-bg" + (maskMap[r][c] ? " masked" : "");
            bg.style.width = CELL_W + "px";
            bg.style.height = CELL_H + "px";
            bg.style.left = (c * CELL_W) + "px";
            bg.style.top = (r * CELL_H) + "px";
            
            // Interaction
            const applyMask = () => {{
                if(isRunning) return; // Prevent painting while running
                maskMap[r][c] = (currentMode === 'draw') ? 1 : 0;
                bg.className = "cell-bg" + (maskMap[r][c] ? " masked" : "");
            }};
            
            bg.addEventListener('mousedown', applyMask);
            bg.addEventListener('mouseover', () => {{ if(isMouseDown) applyMask(); }});
            
            gridEl.appendChild(bg);
        }}
    }}
}}

function setMode(mode) {{
    currentMode = mode;
    document.getElementById("mode-draw").classList.toggle("active", mode === 'draw');
    document.getElementById("mode-erase").classList.toggle("active", mode === 'erase');
}}

function clearMask() {{
    maskMap = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
    drawMaskGrid();
}}

function fillBasicMask() {{
    clearMask();
    // basic U or L shape
    for(let r=3; r<12; r++) {{
        for(let c=3; c<13; c++) {{
            if(r < 6 || c < 6 || c > 10) maskMap[r][c] = 1;
        }}
    }}
    drawMaskGrid();
}}

function processRoomData(floorStr) {{
    let nodes = dbData.nodes.filter(n => n.floor === floorStr);
    return nodes.map(n => {{
        let area = n.area;
        let mods = Math.max(1, Math.round(area / 66.36));
        return {{
            id: n.id,
            name: n.name.replace(/_1|_2|_3|_4|_5|_6|_7|_8/, ''),
            category: n.category,
            modules: mods,
            adj: n.adjacent_to_types
        }};
    }});
}}

function getRandomShape(m) {{
    if(m <= 4 && SHAPES[m]) {{
        let list = SHAPES[m];
        return list[Math.floor(Math.random() * list.length)];
    }}
    let w = Math.ceil(Math.sqrt(m));
    if(w>3) w=3; 
    let s = [];
    for(let i=0; i<w; i++){{
        for(let j=0; j<Math.ceil(m/w); j++){{
            if(s.length < m) s.push([i,j]);
        }}
    }}
    return s;
}}

class Galapagos {{
    constructor(rooms) {{
        this.rooms = rooms;
        this.generation = 0;
        this.temperature = 100.0;
        this.layout = this.createRandomLayout();
        this.score = this.evaluate(this.layout);
        this.bestLayout = JSON.parse(JSON.stringify(this.layout));
        this.bestScore = this.score;
        this.lastRenderTime = 0;
    }}

    createRandomLayout() {{
        return this.rooms.map(r => ({{
            id: r.id,
            x: Math.floor(Math.random() * GRID_COLS),
            y: Math.floor(Math.random() * GRID_ROWS),
            shapeObj: getRandomShape(r.modules),
            room: r
        }}));
    }}

    step() {{
        for(let k=0; k<150; k++) {{ // Increased mutations per frame
            let nextLayout = JSON.parse(JSON.stringify(this.layout));
            let rIdx = Math.floor(Math.random() * nextLayout.length);
            let type = Math.random();
            
            if(type < 0.4) {{
                nextLayout[rIdx].x += Math.floor(Math.random()*3)-1;
                nextLayout[rIdx].y += Math.floor(Math.random()*3)-1;
            }} else if(type < 0.7) {{
                // Jump directly into masked area
                nextLayout[rIdx].x = Math.floor(Math.random() * GRID_COLS);
                nextLayout[rIdx].y = Math.floor(Math.random() * GRID_ROWS);
            }} else {{
                nextLayout[rIdx].shapeObj = getRandomShape(nextLayout[rIdx].room.modules);
            }}

            let nextScore = this.evaluate(nextLayout);
            let diff = nextScore - this.score;
            
            if(diff >= 0 || Math.random() < Math.exp(diff / this.temperature)) {{
                this.layout = nextLayout;
                this.score = nextScore;

                // Stringent check for top saving
                let analysis = this.analyze(this.layout);
                if(this.score > this.bestScore && analysis.overlaps === 0 && analysis.outOfMask === 0) {{
                    this.bestScore = this.score;
                    this.bestLayout = JSON.parse(JSON.stringify(this.layout));
                    checkAndSaveTop(this.score, this.layout, this.generation);
                }}
            }}
        }}
        this.generation++;
        this.temperature = Math.max(0.1, this.temperature * 0.999);
    }}
    
    analyze(layout) {{
        let grid = Array(GRID_ROWS).fill(0).map(()=>Array(GRID_COLS).fill(0));
        let overlaps = 0;
        let outOfMask = 0;
        let positions = {{}};

        for(let item of layout) {{
            let cx = 0, cy = 0;
            for(let cell of item.shapeObj) {{
                let gx = item.x + cell[0];
                let gy = item.y + cell[1];
                if(gx >= 0 && gx < GRID_COLS && gy >= 0 && gy < GRID_ROWS) {{
                    grid[gy][gx]++;
                    if(grid[gy][gx] > 1) overlaps++;
                    if(maskMap[gy][gx] === 0) outOfMask++; // Penalty for hitting unpainted zones
                }} else {{
                    outOfMask++; // Out of bounds entirely
                }}
                cx += gx; cy += gy;
            }}
            positions[item.id] = {{ x: cx / item.shapeObj.length, y: cy / item.shapeObj.length }};
        }}
        return {{ overlaps, outOfMask, positions }};
    }}

    evaluate(layout) {{
        let {{ overlaps, outOfMask, positions }} = this.analyze(layout);
        let score = 0;
        
        score -= overlaps * 10000;      // Huge penalty
        score -= outOfMask * 15000;     // EXTREME penalty for leaving mask

        // Adjacency
        for(let item of layout) {{
            let p1 = positions[item.id];
            
            // South Preference for Classrooms
            if(item.room.category.includes("교과")) {{
                score += (p1.y) * 5; 
            }}
            
            // Force connectivity
            for(let targetStr of item.room.adj) {{
                let targets = layout.filter(x => x.room.name === targetStr);
                for(let t of targets) {{
                    let p2 = positions[t.id];
                    let dist = Math.sqrt(Math.pow(p1.x - p2.x, 2) + Math.pow(p1.y - p2.y, 2));
                    // Heavily penalize distance squared
                    if(dist > 1.5) score -= (Math.pow(dist, 2)) * 100;
                }}
            }}
        }}
        return score;
    }}
}}

function renderLayout(layout) {{
    document.querySelectorAll('.cell').forEach(e => e.remove());
    for(let item of layout) {{
        for(let i=0; i<item.shapeObj.length; i++) {{
            let cell = item.shapeObj[i];
            let gx = item.x + cell[0];
            let gy = item.y + cell[1];
            
            // Don't render out of bounds to avoid breaking CSS
            if(gx < 0 || gx >= GRID_COLS || gy < 0 || gy >= GRID_ROWS) continue;
            
            let div = document.createElement("div");
            div.className = "cell";
            div.style.left = (gx * CELL_W) + "px";
            div.style.top = (gy * CELL_H) + "px";
            div.style.width = CELL_W + "px";
            div.style.height = CELL_H + "px";
            div.style.backgroundColor = colors[item.room.category] || "#aaa";
            
            if(i === 0) div.innerText = item.room.name.substring(0,3);
            gridEl.appendChild(div);
        }}
    }}
}}

function checkAndSaveTop(score, layout, gen) {{
    // Add distinct check
    if (topLayouts.some(t => t.score === score)) return;
    
    topLayouts.push({{score, layout, gen}});
    topLayouts.sort((a,b) => b.score - a.score);
    if(topLayouts.length > 5) topLayouts.pop();
    updateHistoryUI();
}}

function updateHistoryUI() {{
    const historyEl = document.getElementById("history");
    historyEl.innerHTML = '';
    topLayouts.forEach((t, i) => {{
        let d = document.createElement("div");
        d.className = "history-item";
        d.innerHTML = `<span>🏆 대안 ${{i+1}}</span> <span>점수 ${{Math.round(t.score)}}</span>`;
        d.onclick = () => {{
            if(isRunning) toggleOptimization(); 
            renderLayout(t.layout);
            document.getElementById("val-score").innerText = Math.round(t.score);
        }};
        historyEl.appendChild(d);
    }});
}}

function loop(timestamp) {{
    if(!isRunning || !optimizer) return;
    optimizer.step();
    if(timestamp - optimizer.lastRenderTime > 40) {{ 
        renderLayout(optimizer.layout);
        document.getElementById("val-gen").innerText = optimizer.generation;
        document.getElementById("val-temp").innerText = optimizer.temperature.toFixed(2);
        document.getElementById("val-score").innerText = Math.round(optimizer.score);
        optimizer.lastRenderTime = timestamp;
    }}
    animFrame = requestAnimationFrame(loop);
}}

function toggleOptimization() {{
    const btnToggle = document.getElementById("btn-toggle");
    if(!isRunning) {{
        // Validate mask
        let maskCount = maskMap.flat().filter(x=>x).length;
        let floorStr = document.getElementById("floor-select").value;
        let rooms = processRoomData(floorStr);
        let totalMods = rooms.reduce((a,b)=>a+b.modules,0);
        
        if(maskCount < totalMods) {{
            alert(`경고: 칠해진 영역(${{maskCount}}모듈)이 필요한 면적(${{totalMods}}모듈)보다 작습니다! 바운더리를 더 그려주세요.`);
            return;
        }}

        if(!optimizer) {{
            optimizer = new Galapagos(rooms);
            topLayouts = [];
            updateHistoryUI();
        }}
        isRunning = true;
        btnToggle.innerText = "⏸️ 일시정지 (마스크 수정은 중지 후)";
        btnToggle.className = "start-btn stop";
        loop(performance.now());
    }} else {{
        isRunning = false;
        btnToggle.innerText = "🚀 계속하기";
        btnToggle.className = "start-btn";
        cancelAnimationFrame(animFrame);
        if(optimizer && optimizer.bestLayout) renderLayout(optimizer.bestLayout);
    }}
}}

document.getElementById("floor-select").addEventListener('change', () => {{
    if(isRunning) toggleOptimization();
    optimizer = null; 
    initUI();
}});

window.addEventListener('load', initUI);
</script>
</body>
</html>
"""

with open('Space_Galapagos_Masked.html', 'w', encoding='utf-8') as f:
    f.write(html)
