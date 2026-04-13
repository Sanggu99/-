import json

with open('Space_Topology_DB.json', 'r', encoding='utf-8') as f:
    json_data = f.read()

with open('Space_Galapagos_Web.html', 'r', encoding='utf-8') as f:
    html = f.read()

html = html.replace('/*JSON_DATA_HERE*/ {}', json_data)

with open('Space_Galapagos_Web.html', 'w', encoding='utf-8') as f:
    f.write(html)
