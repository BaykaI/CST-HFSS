#!/bin/bash
# Схема: генерация -> настройки проекта -> ERC -> сверка нетлиста с design.py -> PDF
set -e
cd "$(dirname "$0")/.."
KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
P=watch_nrf52833
python -I -X utf8 gen/make_sch.py .
python -I -X utf8 gen/fix_pro.py $P.kicad_pro >/dev/null
"$KC" sch erc --format json --severity-all -o erc.json $P.kicad_sch >/dev/null 2>&1 || true
python -I -X utf8 - <<'PY'
import json, collections, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
d = json.load(open('erc.json', encoding='utf-8'))
vs = [x for s in d['sheets'] for x in s['violations']]
print('ERC: нарушений', len(vs), dict(collections.Counter(x['type'] + '/' + x['severity'] for x in vs)))
for x in vs:
    print('   ', x['type'], x['severity'], '|', x['description'][:70], '|', [i['description'][:60] for i in x['items']])
PY
"$KC" sch export netlist --format kicadxml -o netlist.xml $P.kicad_sch >/dev/null 2>&1
python -I -X utf8 gen/check_netlist.py netlist.xml
mkdir -p out
"$KC" sch export pdf -o out/${P}_schematic.pdf $P.kicad_sch >/dev/null 2>&1
echo "PDF: out/${P}_schematic.pdf"
