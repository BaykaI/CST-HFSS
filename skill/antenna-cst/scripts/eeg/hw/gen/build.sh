#!/bin/bash
# Схема: генерация -> настройки проекта -> ERC -> сверка нетлиста с design.py -> PDF -> BOM
set -e
cd "$(dirname "$0")/.."
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
export PYTHONIOENCODING=utf-8
python -I gen/make_sch.py .
python -I gen/fix_pro.py eeg_ads1299.kicad_pro >/dev/null
"$KC" sch erc --format json --severity-all -o erc.json eeg_ads1299.kicad_sch >/dev/null 2>&1 || true
python -I - <<'PY'
import json, collections
d = json.load(open('erc.json', encoding='utf-8'))
vs = [x for s in d['sheets'] for x in s['violations']]
print('ERC: нарушений', len(vs), dict(collections.Counter(x['type'] + '/' + x['severity'] for x in vs)))
for x in vs:
    print('   ', x['type'], x['severity'], '|', x['description'][:70], '|', [i['description'][:50] for i in x['items']])
PY
"$KC" sch export netlist --format kicadxml -o netlist.xml eeg_ads1299.kicad_sch >/dev/null 2>&1
python -I gen/check_netlist.py netlist.xml
mkdir -p out
"$KC" sch export pdf -o out/eeg_ads1299_schematic.pdf eeg_ads1299.kicad_sch >/dev/null 2>&1
python -I gen/make_bom.py out
