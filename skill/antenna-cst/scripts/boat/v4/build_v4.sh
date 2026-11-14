#!/bin/bash
# сборка платы v4: генератор → нормы → DRC → картинки → сводка
cd /c/WORK/boat/v4
KP="/c/Program Files/KiCad/10.0/bin/python.exe"; KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
cat v4_head.py v4_body.py > make_board_v4.py
"$KP" -I make_board_v4.py > gen_log.txt 2>&1; grep -q "^saved" gen_log.txt || { echo "GENERATOR FAILED"; tail -5 gen_log.txt; exit 1; }
python -I fix_pro_v4.py boat_v4.kicad_pro >/dev/null
"$KC" pcb drc --refill-zones --save-board --format json -o drc_v4.json boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export svg --layers "F.Cu,Edge.Cuts,F.SilkS" --page-size-mode 2 --exclude-drawing-sheet -o v4_top.svg boat_v4.kicad_pcb >/dev/null 2>&1
"$KC" pcb export svg --layers "B.Cu,Edge.Cuts" --page-size-mode 2 --exclude-drawing-sheet -o v4_bot.svg boat_v4.kicad_pcb >/dev/null 2>&1
python -I - <<'PY' 2>/dev/null
import fitz
for n in ('v4_top','v4_bot'):
    d=fitz.open(n+'.svg'); d[0].get_pixmap(dpi=220).save(n+'.png')
PY
PYTHONIOENCODING=utf-8 python -I - <<'PY' > drc_list.txt
import json,re,collections
d=json.load(open('drc_v4.json',encoding='utf-8'))
skip=('text_height','text_thickness','solder_mask_bridge','courtyards_overlap','pth_inside_courtyard','starved_thermal','silk_over_copper','silk_overlap')
v=[x for x in d['violations'] if x['type'] not in skip]; u=d.get('unconnected_items',[])
print('violations(all)',len(d['violations']),'relevant',len(v),'unconnected',len(u))
print(collections.Counter(x['type'] for x in d['violations']).most_common())
def short(i):
    s=i.get('description','')
    for a,b in (('Дорожка','Trk'),('Конт. пл.','Pad'),('Перех. отв.','Via'),('на ',''),('длина','L'),('Зона','Zone'),('Отверстие','Hole')):
        s=s.replace(a,b)
    s=re.sub(r'[^\x00-\x7f]','',s); return re.sub(r'\s+',' ',s)[:42]
for x in sorted(v,key=lambda x:(x['type'],x['items'][0]['pos']['y'] if x['items'] else 0)):
    it=x['items']; p=it[0]['pos'] if it else {}
    print('%-18s (%5.1f,%5.1f) %s | %s'%(x['type'][:18],p.get('x',0),p.get('y',0),short(it[0]) if it else '',short(it[1]) if len(it)>1 else ''))
print('--- unconnected:')
for x in u:
    it=x['items']; p=it[0]['pos'] if it else {}
    print('(%5.1f,%5.1f) %s | %s'%(p.get('x',0),p.get('y',0),short(it[0]) if it else '',short(it[1]) if len(it)>1 else ''))
PY
head -3 drc_list.txt
