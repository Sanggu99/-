import csv
import json
import uuid

# Define rules for floor assignment and relationships
FLOOR_RULES = {
    '1F': ['식당', '조리실', '다목적강당', '보건실', '교장실', '행정실', '방송실', '인쇄실', '문서(보관)실', '전산(성적처리)실', '다목적실', '관리실', '청소원휴게실', '학부모 커뮤니티실', '학교지킴이실', '시청각ZONE', '특수학급'],
    '2F': ['도서/열람 ZONE', '러닝허브 ZONE', '교무센터', '교사연구실', '교직원휴게실', 'Wee클래스(상담실)'],
    '3F': ['과학 실험실습실', '과학교실', '미술실', '음악실', '홈베이스 ZONE', '동아리ZONE'],
    '4F': ['기술가정 실험실습실', '기술가정교실', '정보실습실', '정보이론(지원)실', '정보교실', '선택교과교실', '창체교실', '예술교실', '다목적실(대)', '다목적실(중)', '하이브리드실', '학생자치실', '교육복지활동실']
}

# The remaining general classrooms (국어, 영어, 수학, 사회/도덕) and 학년교사실 will be distributed across 2F, 3F, 4F

def get_floor(room_name):
    for floor, rooms in FLOOR_RULES.items():
        if room_name in rooms:
            return floor
    return None

def assign_tension_and_adj(room_category, room_name, current_floor):
    adj = []
    tension = 0.5 # Default tension
    
    if "허브" in room_name or "홈베이스" in room_name or room_name == "다목적강당" or room_name == "도서/열람 ZONE":
        tension = 1.0 # Core spaces have high tension to lock them centrally
        
    if "교과교실" in room_category:
        adj.append("홈베이스 ZONE")
        adj.append("러닝허브 ZONE")
        adj.append("학년교사실")
        tension = 0.8 # Classrooms strongly pulled to hubs
    elif "행정" in room_category or "교용" in room_category:
        adj.append("교무센터")
        adj.append("교장실")
        tension = 0.7
    elif "학생용" in room_category:
        adj.append("러닝허브 ZONE")
        adj.append("식당")
        tension = 0.6
        
    if room_name == "식당":
        adj.append("조리실")
        tension = 0.9
    elif room_name == "조리실":
        adj.append("식당")
        tension = 0.9
    elif room_name == "도서/열람 ZONE":
        adj.append("러닝허브 ZONE")
        tension = 0.8
        
    return adj, tension

rooms_db = []
nodes = []
links = []

general_classrooms = ['국어교실', '영어교실', '수학교실', '사회/도덕교실']
general_class_distribution = ['2F', '3F', '4F']
class_counts = { '2F': 0, '3F': 0, '4F': 0 }

teachers_office_dist = ['2F', '3F', '4F']
to_count = 0

with open('Haneul5_Space_Program.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row.get('구분') == '합계' or row.get('구분') == '구분':
            continue
            
        category = row['구분']
        name = row['실명']
        try:
            count = int(row['실수'])
            area = float(row['면적(㎡)'])
        except ValueError:
            continue
            
        area_per_room = area / count if count > 0 else 0
        
        for i in range(count):
            room_id = f"{name}_{i+1}"
            
            # Floor assignment logic
            floor = get_floor(name)
            if not floor:
                if name in general_classrooms:
                    # Distribute evenly
                    idx = (class_counts['2F'] + class_counts['3F'] + class_counts['4F']) % 3
                    floor = general_class_distribution[idx]
                    class_counts[floor] += 1
                elif name == '학년교사실':
                    floor = teachers_office_dist[to_count % 3]
                    to_count += 1
                elif name == '포켓허브 ZONE':
                    # Distribute pocket hubs everywhere
                    floor = f"{min((i % 4) + 1, 4)}F"
                else:
                    floor = "2F" # Fallback
            
            # Relations
            adj, tension = assign_tension_and_adj(category, name, floor)
            
            node = {
                "id": room_id,
                "category": category,
                "name": name,
                "floor": floor,
                "area": area_per_room,
                "width": 8.4,
                "depth": 7.9 if area_per_room <= 66.36 else (7.9 * 2), # Simplified grid mapping
                "adjacent_to_types": adj,
                "tension_weight": tension,
                "remarks": row.get('비고', '')
            }
            nodes.append(node)

# Create explicit links based on adjacent_to_types
for node in nodes:
    for target_type in node['adjacent_to_types']:
        # Find all nodes of the target_type
        targets = [n for n in nodes if n['name'] == target_type]
        if targets:
            # Try to link to a target on the same floor, else just link to the first one
            same_floor_targets = [t for t in targets if t['floor'] == node['floor']]
            target = same_floor_targets[0] if same_floor_targets else targets[0]
            
            links.append({
                "source": node['id'],
                "target": target['id'],
                "tension": node['tension_weight']
            })

db = {
    "nodes": nodes,
    "links": links
}

with open('Space_Topology_DB.json', 'w', encoding='utf-8') as f:
    json.dump(db, f, indent=2, ensure_ascii=False)

print("Created Space_Topology_DB.json with", len(nodes), "nodes and", len(links), "links.")
