import csv
import math
import os

csv_path = r'c:\Users\SEOP\Desktop\Incheon Haneul Middle School\Haneul5_Space_Program.csv'
output_path = r'c:\Users\SEOP\Desktop\Incheon Haneul Middle School\Haneul5_Space_Program_Diagram.html'

category_colors = {
    '교과교실(이론)': '#e0f2f1', # Teal 50
    '교과교실(실습)': '#ede7f6', # Deep Purple 50
    '부속공간': '#fff3e0',        # Orange 50
    '융복합시설(중앙허브)': '#f1f8e9', # Light Green 50
    '지원시설(교용)': '#fce4ec',    # Pink 50
    '지원시설(학생용)': '#e3f2fd',  # Blue 50
    '관리행정시설': '#fafafa',      # Grey 50
    '합계': '#eeeeee'
}

category_border_colors = {
    '교과교실(이론)': '#00897b',
    '교과교실(실습)': '#5e35b1',
    '부속공간': '#ef6c00',
    '융복합시설(중앙허브)': '#558b2f',
    '지원시설(교용)': '#d81b60',
    '지원시설(학생용)': '#1e88e5',
    '관리행정시설': '#757575',
    '합계': '#212121'
}

data = {}
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cat = row['구분']
        if not cat or cat == '합계': continue
        if cat not in data: data[cat] = []
        try:
            area = float(row['면적(㎡)'])
            data[cat].append({'name': row['실명'], 'area': area})
        except: continue

html_content = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Space Program Diagram</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&family=Noto+Sans+KR:wght@300;400;700&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Outfit', 'Noto Sans KR', sans-serif; background: #f0f2f5; padding: 60px; color: #333; }}
        h1 {{ text-align: left; color: #1a1a1a; margin-bottom: 20px; font-weight: 700; font-size: 2.5rem; letter-spacing: -1.5px; border-left: 10px solid #1a1a1a; padding-left: 20px; }}
        .subtitle {{ margin-bottom: 40px; color: #666; font-size: 1.1rem; }}
        .dashboard {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(450px, 1fr)); gap: 40px; align-items: start; }}
        .category-group {{ background: white; padding: 30px; border-radius: 24px; box-shadow: 0 20px 40px rgba(0,0,0,0.03); border: 1px solid rgba(0,0,0,0.05); transition: transform 0.3s; }}
        .category-group:hover {{ transform: scale(1.02); }}
        .category-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; border-bottom: 3px solid; padding-bottom: 12px; }}
        .category-title {{ font-size: 1.3rem; font-weight: 800; }}
        .category-total {{ font-size: 0.95rem; font-weight: 600; background: rgba(0,0,0,0.05); padding: 4px 12px; border-radius: 20px; }}
        .rooms-grid {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-end; }}
        .room-box {{ 
            display: flex; flex-direction: column; justify-content: center; align-items: center;
            text-align: center; border-radius: 12px; border: 1px solid rgba(0,0,0,0.08);
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1); cursor: pointer;
            box-sizing: border-box; overflow: hidden; padding: 10px;
        }}
        .room-box:hover {{ transform: scale(1.1); box-shadow: 0 15px 30px rgba(0,0,0,0.1); z-index: 50; border-color: rgba(0,0,0,0.2); }}
        .room-name {{ font-size: 0.85rem; font-weight: 700; line-height: 1.25; color: #1a1a1a; filter: drop-shadow(0 0 2px rgba(255,255,255,0.5)); }}
        .room-area {{ font-size: 0.7rem; font-weight: 500; opacity: 0.7; margin-top: 4px; border-top: 1px solid rgba(0,0,0,0.05); padding-top: 2px; }}
        @media print {{ body {{ background: white; }} .category-group {{ box-shadow: none; border: 1px solid #ccc; }} }}
    </style>
</head>
<body>
    <h1>Space Program Visualization</h1>
    <p class="subtitle">인천 하늘5중학교 신축공사 - 각 실별 필요 면적 다이어그램 (Scale 1㎡ ≈ 49px²)</p>
    <div class='dashboard'>
'''

for cat, rooms in data.items():
    total_cat_area = sum(r['area'] for r in rooms)
    color = category_colors.get(cat, '#f5f5f5')
    border = category_border_colors.get(cat, '#333')
    
    html_content += f'''
        <div class='category-group'>
            <div class='category-header' style='border-color: {border}; color: {border};'>
                <span class='category-title'>{cat}</span>
                <span class='category-total'>{total_cat_area:,.1f}㎡</span>
            </div>
            <div class='rooms-grid'>
    '''
    
    # Sort rooms by area descending for better packing appearance
    rooms.sort(key=lambda x: x['area'], reverse=True)
    
    for r in rooms:
        # Scale side length: area S -> pixels are S * 50? 
        # Target side = sqrt(area) * multiplier
        multiplier = 7 # 1m^2 = 49px^2
        side = math.sqrt(r['area']) * multiplier
        
        # Minimum size to ensure text visibility
        box_w = max(side*1.2, 60) # Aspect ratio adjustment
        box_h = side
        
        html_content += f'''
                <div class='room-box' style='background: {color}; width: {box_w}px; height: {box_h}px; border-color: {border}44; border-left: 4px solid {border};'>
                    <span class='room-name'>{r['name']}</span>
                    <span class='room-area'>{r['area']:.1f}㎡</span>
                </div>
        '''
    
    html_content += '''
            </div>
        </div>
    '''

html_content += '''
    </div>
</body>
</html>
'''

# Use manual writing for unicode compatibility
import codecs
with codecs.open(output_path, 'w', 'utf-8') as f:
    f.write(html_content)

print(f'Successfully generated: {output_path}')
