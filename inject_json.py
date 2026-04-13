import json
import re

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

with open('Floor_Layout_Simulation.html', 'r', encoding='utf-8') as f:
    html = f.read()

replacement = f"""        function loadData() {{
            const data = {json_data};
            initSimulation(data);
        }}"""

# Use regex to replace the existing loadData
html = re.sub(r'async function loadData\(\) \{[\s\S]*?\}\n', replacement + "\n", html)

with open('Floor_Layout_Simulation.html', 'w', encoding='utf-8') as f:
    f.write(html)
