import json, sys, csv, collections, re, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\WORK\report_src")
from common import *
MSK=dt.timezone(dt.timedelta(hours=3))
def pts(ts): return dt.datetime.fromisoformat(ts.replace('Z','+00:00'))
def msk(ts): return pts(ts).astimezone(MSK).strftime('%d.%m %H:%M') if ts else ''
def active_hours(tss, gap_h=2.0):
    tss=sorted(tss); tot=0.0
    for a,b in zip(tss,tss[1:]):
        g=(pts(b)-pts(a)).total_seconds()/3600
        if g<gap_h: tot+=g
    return tot
# 1) tool_use recount: all assistant msgs vs with timestamp; sidechain
n_all=0; n_ts=0; n_side=0; msgs_with_tools=0
all_ts=[]; hum_ts=[]
with open(F, encoding='utf-8') as f:
    for line in f:
        d=json.loads(line); t=d.get('type')
        if t=='assistant':
            c=(d.get('message') or {}).get('content')
            if isinstance(c,list):
                k=sum(1 for b in c if isinstance(b,dict) and b.get('type')=='tool_use')
                n_all+=k
                if k: msgs_with_tools+=1
                if d.get('timestamp'): n_ts+=k
                if d.get('isSidechain'): n_side+=k
        if t in ('user','assistant') and d.get('timestamp'):
            all_ts.append(d['timestamp'])
            if t=='user':
                c=(d.get('message') or {}).get('content')
                if isinstance(c,str): txt=c
                elif isinstance(c,list) and not any(b.get('type')=='tool_result' for b in c): txt='\n'.join(b.get('text','') for b in c if b.get('type')=='text')
                else: txt=None
                if txt is not None and not d.get('isMeta') and not d.get('isCompactSummary'):
                    s=txt.lstrip()
                    if not (s.startswith('<task-notification>') or s.startswith('<local-command') or s.startswith('<command-') or s.startswith('[Request interrupted')):
                        hum_ts.append((d['timestamp'],txt))
print('tool_use blocks: all',n_all,'with ts',n_ts,'sidechain',n_side,'assistant msgs with tools',msgs_with_tools)
# 2) status pings
PING=re.compile(r'^\s*(\[image\]\s*)?(как там|что там|как дела|что сейчас|как там расч|что происходит|результаты|проверь кластер|кластер\?|чекним|солвер запустился|сейчас идет расчет|\?|продолж\w*|да|1|делай|пробуем|тести все|выполняй все|согласен)\W*$',re.I)
pings=[t for t,x in hum_ts if PING.match(x.replace('\n',' '))]
print('short status/approval pings:',len(pings),'of',len(hum_ts))
# 3) per-day MSK
byday=collections.defaultdict(list); byday_h=collections.Counter()
for ts in all_ts: byday[pts(ts).astimezone(MSK).strftime('%Y-%m-%d')].append(ts)
for ts,_ in hum_ts: byday_h[pts(ts).astimezone(MSK).strftime('%Y-%m-%d')]+=1
rows=[]
for d in sorted(byday):
    v=byday[d]; rows.append({'день (МСК)':d,'сообщений человека':byday_h[d],'записей всего':len(v),'активных часов':round(active_hours(v),1),'первое':pts(min(v)).astimezone(MSK).strftime('%H:%M'),'последнее':pts(max(v)).astimezone(MSK).strftime('%H:%M')})
with open(OUT+r"\days_msk.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.DictWriter(g,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('\nDAYS (MSK)');
for r in rows: print(r)
# 4) projects in MSK
S=json.load(open(OUT+r"\stats.json",encoding='utf-8'))
P=S['projects']
print('\nPROJECTS (MSK)')
with open(OUT+r"\projects_msk.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g); w.writerow(['код','проект','первое сообщение пользователя (МСК)','последнее сообщение пользователя (МСК)','первая запись','последняя запись','сообщений пользователя','прерываний','ответов ассистента','вызовов инструментов','активных часов (вся активность)','активных часов (по сообщениям человека)','рабочих дней'])
    for p,s in P.items():
        w.writerow([p,s['name'],msk(s.get('first_user')),msk(s.get('last_user')),msk(s['first']),msk(s['last']),s['n_user'],s.get('n_interrupts',''),s['n_asst_text'],s['n_tool_use'],s['active_h_all'],s['active_h_user'],len(s['days'])])
        print(f"{p:4s} user {msk(s.get('first_user'))} -> {msk(s.get('last_user'))} | all {msk(s['first'])} -> {msk(s['last'])} | n_user {s['n_user']:3d} | act_all {s['active_h_all']:5.1f} | act_user {s['active_h_user']:5.1f} | days {len(s['days'])}")
# 5) interventions MSK csv
I=json.load(open(OUT+r"\interventions.json",encoding='utf-8'))
with open(OUT+r"\interventions_msk.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g); w.writerow(['строка jsonl','время (МСК)','проект','категории','цитата (до 120 знаков)'])
    for o in I['items']: w.writerow([o['ln'],msk(o['ts']),o['proj'],o['cats'],o['quote']])
multi=[o for o in I['items'] if len(o['cats'])>1]
print('\ninterventions: items',len(I['items']),'multi-cat',len(multi),'counts',I['counts'])
# 6) cost-state decode
cs=[json.loads(l) for l in open(F,encoding='utf-8') if l.startswith('{"type":"cost-state"')]
if not cs:
    with open(F,encoding='utf-8') as f:
        for l in f:
            if '"cost-state"' in l[:200]:
                d=json.loads(l)
                if d.get('type')=='cost-state': cs.append(d)
for d in cs:
    st=dt.datetime.fromtimestamp(d['startTime']/1000,MSK)
    print('cost-state start',st.strftime('%d.%m %H:%M'),'cost $%.0f'%d['totalCostUSD'],'wall %.1f h'%(d['totalDuration']/3.6e6),'api %.1f h'%(d['totalAPIDuration']/3.6e6),'tools %.1f h'%(d['totalToolDuration']/3.6e6),'lines +%d/-%d'%(d['totalLinesAdded'],d['totalLinesRemoved']),
          {k:(v['outputTokens'],v['thinkingTokens'],v['cacheReadInputTokens'],v.get('webSearchRequests')) for k,v in d['modelUsage'].items()})
