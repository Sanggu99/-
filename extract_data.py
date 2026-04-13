import csv
import json

data = {
    "Academic (Theory)": [],
    "Academic (Practical)": [],
    "Support (Staff)": [],
    "Support (Student)": [],
    "Admin/Management": [],
    "Annex/Hub": [],
    "Common": [],
    "Exterior": []
}

# Real grouping based on names and parent category
mapping = {
    "교과교실(이론)": "Academic (Theory)",
    "교과교실(실습)": "Academic (Practical)",
    "부속공간": "Annex/Hub",
    "융복합시설(중앙허브)": "Annex/Hub",
    "지원시설(교용)": "Support (Staff)",
    "지원시설(학생용)": "Support (Student)",
    "관리행정시설": "Admin/Management",
    "합계": "Misc"
}

try:
    with open('Haneul5_Space_Program.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row.get('구분', '')
            name = row.get('실명', '')
            area = row.get('면적(㎡)', '0')
            
            if not cat or not name: continue
            
            target_cat = mapping.get(cat, "Misc")
            if target_cat == "Misc":
                if name == "공유면적":
                    data["Common"].append({"name": name, "area": float(area)})
                elif name == "지하주차장":
                    data["Exterior"].append({"name": name, "area": float(area)})
                continue
                
            data[target_cat].append({"name": name, "area": float(area)})

    print(json.dumps(data, indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Error: {e}")
