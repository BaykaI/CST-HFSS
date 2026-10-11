import json, sys, collections, csv, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\WORK\report_src")
from common import *
def pts(ts): return dt.datetime.fromisoformat(ts.replace('Z','+00:00'))
def active_hours(tss, gap_h=2.0):
    tss=sorted(tss); tot=0.0
    for a,b in zip(tss,tss[1:]):
        g=(pts(b)-pts(a)).total_seconds()/3600
        if g<gap_h: tot+=g
    return tot
recs=[]  # (ts, kind, proj, text, ln)
toolnames=collections.Counter(); toolproj=collections.defaultdict(collections.Counter)
with open(F, encoding='utf-8') as f:
    for ln,line in enumerate(f,1):
        d=json.loads(line); t=d.get('type'); ts=d.get('timestamp')
        if not ts or t not in ('user','assistant'): continue
        m=d.get('message'); c=m.get('content') if isinstance(m,dict) else None
        if t=='user':
            if isinstance(c,str): txt=c; kind='human'
            elif isinstance(c,list):
                if any(b.get('type')=='tool_result' for b in c): txt=''; kind='toolres'
                else: txt='\n'.join(b.get('text','') for b in c if b.get('type')=='text'); kind='human'
            else: continue
            s=txt.lstrip()
            if kind=='human':
                if d.get('isMeta') or d.get('isCompactSummary') or s.startswith('<local-command') or s.startswith('<command-'): kind='other'
                elif s.startswith('<task-notification>'): kind='tasknote'
                elif s.startswith('[Request interrupted'): kind='interrupt'
            p=assign(ts, txt if kind=='human' else '')
            recs.append((ts,kind,p,txt,ln))
        else:
            if not isinstance(c,list): continue
            txt=' '.join(b.get('text','') for b in c if b.get('type')=='text')
            tools=[b for b in c if b.get('type')=='tool_use']
            tooltxt=' '.join(' '.join(str(v) for k,v in (b.get('input') or {}).items() if k in ('description','prompt','file_path','command','path','query','title')) for b in tools)
            p=assign(ts, (txt+' '+tooltxt).strip())
            if txt.strip(): recs.append((ts,'asst_text',p,txt,ln))
            for b in tools:
                recs.append((ts,'tool_use',p,b.get('name'),ln)); toolnames[b.get('name')]+=1; toolproj[p][b.get('name')]+=1
            if not txt.strip() and not tools: recs.append((ts,'asst_other',p,'',ln))
proj_stats={}
for p in list(NAMES):
    rs=[r for r in recs if r[2]==p]
    if not rs: continue
    hum=[r for r in rs if r[1]=='human']
    allts=[r[0] for r in rs]
    proj_stats[p]={'name':NAMES[p],'first':min(allts),'last':max(allts),
        'first_user':min((r[0] for r in hum),default=None),'last_user':max((r[0] for r in hum),default=None),
        'n_user':len(hum),'n_interrupts':sum(1 for r in rs if r[1]=='interrupt'),
        'n_asst_text':sum(1 for r in rs if r[1]=='asst_text'),'n_tool_use':sum(1 for r in rs if r[1]=='tool_use'),
        'n_tasknote':sum(1 for r in rs if r[1]=='tasknote'),
        'active_h_all':round(active_hours(allts),1),'active_h_user':round(active_hours([r[0] for r in hum]),1),
        'days':sorted(set(r[0][:10] for r in rs)),
        'tools_top':toolproj[p].most_common(8)}
cl=[r for r in recs if r[3] and r[1] in ('human','asst_text') and CLUSTER_RX.search(r[3])]
clh=[r for r in cl if r[1]=='human']
proj_stats['P10']={'name':NAMES['P10'],'first':min(r[0] for r in cl),'last':max(r[0] for r in cl),
   'first_user':min(r[0] for r in clh),'last_user':max(r[0] for r in clh),'n_user':len(clh),
   'n_asst_text':sum(1 for r in cl if r[1]=='asst_text'),'n_tool_use':None,
   'active_h_all':round(active_hours([r[0] for r in cl]),1),'active_h_user':round(active_hours([r[0] for r in clh]),1),
   'days':sorted(set(r[0][:10] for r in cl)),'episodes':collections.Counter(r[0][:13] for r in cl).most_common(14)}
allts=[r[0] for r in recs]; humts=[r[0] for r in recs if r[1]=='human']
glob={'n_records':len(recs),'n_human':len(humts),'n_interrupts':sum(1 for r in recs if r[1]=='interrupt'),
      'n_tasknote':sum(1 for r in recs if r[1]=='tasknote'),'n_toolres':sum(1 for r in recs if r[1]=='toolres'),
      'n_asst_text':sum(1 for r in recs if r[1]=='asst_text'),'n_tool_use':sum(toolnames.values()),
      'first':min(allts),'last':max(allts),'active_h_all':round(active_hours(allts),1),'active_h_user':round(active_hours(humts),1),
      'span_days':(pts(max(allts))-pts(min(allts))).days+1,'active_days':len(set(r[0][:10] for r in recs))}
byday=collections.defaultdict(list)
for r in recs: byday[r[0][:10]].append(r[0])
day_rows=[{'day':d,'n_msgs':len(v),'n_user':sum(1 for r in recs if r[0][:10]==d and r[1]=='human'),'active_h':round(active_hours(v),1),'first':min(v)[11:16],'last':max(v)[11:16]} for d,v in sorted(byday.items())]
groups={'Bash':['Bash'],'PowerShell':['PowerShell'],'Edit':['Edit'],'Write':['Write'],'Read':['Read'],'Agent':['Agent'],'Monitor':['Monitor']}
tool_summary={'total':sum(toolnames.values()),'by_name':toolnames.most_common(),
  'groups':{g:sum(toolnames[n] for n in ns) for g,ns in groups.items()},
  'browser':sum(v for k,v in toolnames.items() if 'Browser' in k),'mcp_total':sum(v for k,v in toolnames.items() if k.startswith('mcp__'))}
json.dump({'projects':proj_stats,'global':glob,'days':day_rows,'tools':tool_summary,'windows':WINDOWS},open(OUT+r"\stats.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
with open(OUT+r"\projects.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g); w.writerow(['код','проект','первое упоминание','последнее','сообщений пользователя','прерываний','ответов ассистента','вызовов инструментов','активных часов (все сообщения)','активных часов (по сообщениям человека)','дни'])
    for p,s in proj_stats.items(): w.writerow([p,s['name'],s['first'],s['last'],s['n_user'],s.get('n_interrupts',''),s['n_asst_text'],s['n_tool_use'],s['active_h_all'],s['active_h_user'],' '.join(d[5:] for d in s['days'])])
with open(OUT+r"\days.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.DictWriter(g,fieldnames=list(day_rows[0])); w.writeheader(); w.writerows(day_rows)
with open(OUT+r"\human_msgs_by_project.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g); w.writerow(['ln','ts','проект','тип','текст'])
    for r in recs:
        if r[1] in ('human','interrupt'): w.writerow([r[4],r[0],r[2],r[1],r[3].replace('\n',' / ')[:500]])
print('GLOBAL',json.dumps(glob,ensure_ascii=False))
print('\nPROJECTS')
for p,s in proj_stats.items():
    print(f"{p:4s} {s['first'][:16]} -> {s['last'][:16]} | user {s['n_user']:3d} | asst {s['n_asst_text']:4d} | tools {s['n_tool_use']} | act_all {s['active_h_all']:6.1f} h | act_user {s['active_h_user']:5.1f} h | days {len(s['days'])} | {s['name']}")
    if p=='P10': print('   cluster-heavy hours:',s['episodes'])
    else: print('   tools:',s['tools_top'])
print('\nDAYS')
for r in day_rows: print(r)
print('\nTOOLS',json.dumps(tool_summary,ensure_ascii=False))
print('\nX-window human msgs:')
for r in recs:
    if r[2]=='X' and r[1]=='human': print(' ',r[0][:16],r[3].replace('\n',' ')[:100])
