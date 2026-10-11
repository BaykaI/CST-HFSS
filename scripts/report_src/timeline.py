import json, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
OUT = r"C:\WORK\report_src"
F = r"C:\Users\Константин\.claude\projects\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745.jsonl"
PROJ = {
 'P1_dual': r'824|1990|dualband|двухдиапазон|dual-band|связанн\w* питан|coupled|конус|A34|W125|cone|штыр|пластин|треугольн|T-обр|буквы Т',
 'P2_tee_patent': r'2360335|патент|magic|магич|диафрагм|перегородк|мембран|12\.{0,3}16 ?ггц|тройник',
 'P3_tee_v5': r'денис|tee5|v5|13[.,]6|14[.,]4|14[.,]3|куб 35|35 ?мм|1[.,]1[0-9]? ',
 'P4_viv_array': r'вивальди|vivaldi|фар\b|афар|arr8x|убл|тейлор|решетк|решётк|сканир|паук|ku\b|антенн\w* решет',
 'P5_ferrite': r'феррит|ferrite|фазовращ|фазик|гиротроп|fps|toroid|тороид|2300|намагнич|аттенюатор|фараде',
 'P6_patch24': r'патч|patch|rhcp|lhcp|эллиптич|осев\w* отнош|2[.,]4 ?ггц|круговой поляр|подставк|стойк|юбк',
 'P7_gsm_dipole': r'\bb8\b|\bb3\b|диполь|dipole|gsm80|128[x×]60|100[x×]40|122[x×]40|рукав|lmw|меандр|lc[- ]контур|0402|предел чу|chu|40 ?мм',
 'P8_prod': r'продакшн|production|архив|gerber|гербер|паспорт|u-щел|u-slot|uslot|резонит|чертеж|чертёж|dxf|package',
 'P9_diel': r'стенд|diel|призм|смены образца|диэлектрическ\w* проницаем|\beps\b|epsilon',
 'P10_cluster': r'кластер|cluster|\bdc\b|pish|фронтенд|frontend|контроллер|36904|36906|qqacis',
 'X_other': r'meshtastic|мештастик|esp32|rust|stm32|пробник|wio|lora|l651|модем|usb',
}
RX = {k:re.compile(v,re.I) for k,v in PROJ.items()}
hours = collections.defaultdict(lambda: {'n_asst':0,'n_tool':0,'n_user':0,'hits':collections.Counter(),'heads':[]})
with open(F, encoding='utf-8') as f:
    for ln,line in enumerate(f,1):
        d=json.loads(line); t=d.get('type'); ts=d.get('timestamp')
        if not ts or t not in ('user','assistant'): continue
        m=d.get('message'); c=m.get('content') if isinstance(m,dict) else None
        h=ts[:13]
        texts=[]
        if t=='assistant' and isinstance(c,list):
            for b in c:
                if b.get('type')=='text': texts.append(b['text']); hours[h]['n_asst']+=1; 
                elif b.get('type')=='tool_use':
                    hours[h]['n_tool']+=1
                    inp=b.get('input') or {}
                    texts.append(' '.join(str(v) for k,v in inp.items() if k in ('description','prompt','file_path','command','path','pattern','query','title','url'))[:600])
            if texts and len(hours[h]['heads'])<3:
                for b in c:
                    if b.get('type')=='text' and b['text'].strip():
                        hours[h]['heads'].append(b['text'].strip().split('\n',1)[0][:110]); break
        elif t=='user':
            if isinstance(c,str): txt=c
            elif isinstance(c,list) and not any(b.get('type')=='tool_result' for b in c):
                txt='\n'.join(b.get('text','') for b in c if b.get('type')=='text')
            else: continue
            if txt.lstrip().startswith('<task-notification>') or d.get('isMeta'): 
                texts.append(txt[:600]); continue
            hours[h]['n_user']+=1; texts.append(txt)
        for tx in texts:
            for k,rx in RX.items():
                if rx.search(tx): hours[h]['hits'][k]+=1
rows=[]
for h in sorted(hours):
    v=hours[h]; top=v['hits'].most_common(3)
    rows.append({'hour':h,'n_user':v['n_user'],'n_asst':v['n_asst'],'n_tool':v['n_tool'],'hits':dict(v['hits']),'heads':v['heads']})
    print(h.replace('T',' '), f"u{v['n_user']:2d} a{v['n_asst']:3d} t{v['n_tool']:3d}", ' '.join(f"{k[:8]}:{n}" for k,n in top).ljust(40), '|', ' || '.join(v['heads'][:2]))
with open(OUT+r"\hourly_timeline.jsonl",'w',encoding='utf-8') as g:
    for r in rows: g.write(json.dumps(r,ensure_ascii=False)+'\n')
