import csv
import math
import codecs

csv_path = r'c:\Users\SEOP\Desktop\Incheon Haneul Middle School\Haneul5_Space_Program.csv'
output_path = r'c:\Users\SEOP\Desktop\Incheon Haneul Middle School\Space_Program_Unit_Breakdown.html'

category_colors = {
    '교과교실(이론)': '#e0f2f1', '교과교실(실습)': '#ede7f6',
    '부속공간': '#fff3e0', '융복합시설(중앙허브)': '#f1f8e9',
    '지원시설(교용)': '#fce4ec', '지원시설(학생용)': '#e3f2fd',
    '관리행정시설': '#fafafa'
}

category_border_colors = {
    '교과교실(이론)': '#00897b', '교과교실(실습)': '#5e35b1',
    '부속공간': '#ef6c00', '융복합시설(중앙허브)': '#558b2f',
    '지원시설(교용)': '#d81b60', '지원시설(학생용)': '#1e88e5',
    '관리행정시설': '#757575'
}

data = {}
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cat = row['구분']
        if not cat or cat in ['합계']: continue
        if cat not in data: data[cat] = []
        try:
            count = int(row.get('실수', 1)) if row.get('실수') and row['실수'] != '-' else 1
            unit_area = float(row.get('산출근거(㎡)', 0)) if row.get('산출근거(㎡)') and row['산출근거(㎡)'] != '-' else float(row['면적(㎡)'])
            total_area = float(row['면적(㎡)'])
            data[cat].append({
                'name': row['실명'], 
                'count': count, 
                'unit_area': unit_area,
                'total_area': total_area
            })
        except: continue

html_content = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Incheon Haneul 5 MS - Unit Breakdown</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+KR:wght@300;400;700&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Outfit', 'Noto Sans KR', sans-serif; background: #f0f2f5; padding: 60px; color: #333; margin: 0; }}
        .header {{ margin-bottom: 50px; border-left: 12px solid #1a1a1a; padding-left: 25px; }}
        h1 {{ font-size: 2.8rem; font-weight: 800; margin: 0; color: #1a1a1a; letter-spacing: -2px; }}
        .subtitle {{ font-size: 1.15rem; color: #666; margin-top: 10px; }}
        .dashboard {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(500px, 1fr)); gap: 40px; }}
        .category-group {{ background: white; padding: 30px; border-radius: 30px; box-shadow: 0 25px 50px rgba(0,0,0,0.04); border: 1px solid rgba(0,0,0,0.05); }}
        .category-header {{ display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 25px; border-bottom: 4px solid; padding-bottom: 12px; }}
        .category-title {{ font-size: 1.4rem; font-weight: 800; }}
        .category-total {{ font-size: 1rem; font-weight: 600; background: rgba(0,0,0,0.05); padding: 5px 15px; border-radius: 20px; }}
        .rooms-grid {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: flex-start; }}
        .room-type-cluster {{ display: flex; flex-wrap: wrap; gap: 8px; border: 1px dashed rgba(0,0,0,0.1); padding: 10px; border-radius: 12px; margin-bottom: 10px; }}
        .room-box {{ 
            display: flex; flex-direction: column; justify-content: center; align-items: center;
            text-align: center; border-radius: 8px; border: 1px solid rgba(0,0,0,0.08);
            transition: all 0.2s ease; cursor: pointer; position: relative;
        }}
        .room-box:hover {{ transform: scale(1.1); box-shadow: 0 10px 20px rgba(0,0,0,0.1); z-index: 10; }}
        .room-name {{ font-size: 0.7rem; font-weight: 700; color: #1a1a1a; line-height: 1.1; margin-bottom: 2px; overflow: hidden; max-height: 2.2em; }}
        .room-area {{ font-size: 0.6rem; opacity: 0.6; font-weight: 500; }}
        .shared-box {{ background: #eceff1; border: 2px dashed #607d8b; border-radius: 20px; padding: 40px; margin-top: 40px; text-align: center; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Unit Breakdown Dashboard</h1>
        <div class="subtitle">인천 하늘5중학교 신축공사 - 개별 실단위(Unit-based) 스페이스 프로그램 시각화</div>
    </div>
    <div class='dashboard'>
'''

for cat, clusters in data.items():
    total_cat_area = sum(c['total_area'] for c in clusters)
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
    
    for cluster in clusters:
        # Scale for individual units
        side = math.sqrt(cluster['unit_area']) * 7 # Scale factor
        for i in range(cluster['count']):
            html_content += f'''
                <div class='room-box' style='background: {color}; width: {side}px; height: {side}px; border-left: 3px solid {border};'>
                    <span class='room-name'>{cluster['name']}</span>
                    <span class='room-area'>{cluster['unit_area']:.1f}</span>
                </div>
            '''
    
    html_content += '''
            </div>
        </div>
    '''

# Special sections
html_content += f'''
    </div>
    <div class="shared-box" style="margin: 40px">
        <h2 style="margin: 0">Playground & Commons</h2>
        <div style="display: flex; gap: 30px; justify-content: center; align-items: flex-end; margin-top: 30px;">
             <div style="width: 320px; height: 180px; background: #e8f5e9; border: 3px solid #2e7d32; display: flex; flex-direction: column; justify-content: center; border-radius: 15px;">
                <span style="font-weight: 800; font-size: 1.5rem;">운동장</span>
                <span style="opacity: 0.7;">3,230.8㎡</span>
             </div>
             <div style="width: 260px; height: 140px; background: #e1f5fe; border: 3px solid #0288d1; display: flex; flex-direction: column; justify-content: center; border-radius: 15px;">
                <span style="font-weight: 800; font-size: 1.3rem;">지하주차장</span>
                <span style="opacity: 0.7;">2,590.0㎡</span>
             </div>
             <div style="width: 400px; height: 260px; background: #eceff1; border: 4px dashed #607d8b; display: flex; flex-direction: column; justify-content: center; border-radius: 20px;">
                <span style="font-weight: 800; font-size: 1.6rem;">공유면적</span>
                <span style="opacity: 0.7;">5,914.0㎡</span>
             </div>
        </div>
    </div>
</body>
</html>
'''

with codecs.open(output_path, 'w', 'utf-8') as f:
    f.write(html_content)
print(f'Done: {output_path}')
