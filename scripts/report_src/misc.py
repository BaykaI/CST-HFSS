import json, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\WORK\report_src")
from common import *
P9 = re.compile(r'стенд|призм|смены образца|diel[_-]?cell|package_stand', re.I)
XT = re.compile(r'meshtastic|мештастик|esp32|\brust\b|stm32|пробник|\bwio\b|lora|l651|bluepill|\bswd\b|wbmp|baykal', re.I)
ERR = re.compile(r'^(API Error|Failed to authenticate|You.ve hit your session limit|No response requested|Request was aborted|Prompt is too long)', re.I)
p9=[]; xt=[]; errs=collections.Counter(); errday=collections.Counter(); costs=[]; compacts=[]; tryagain=[]
with open(F, encoding='utf-8') as f:
    for ln,line in enumerate(f,1):
        d=json.loads(line); t=d.get('type'); ts=d.get('timestamp') or ''
        if t=='cost-state': costs.append(d); continue
        m=d.get('message'); c=m.get('content') if isinstance(m,dict) else None
        if t not in ('user','assistant') or c is None: continue
        if t=='user':
            if isinstance(c,str): txt=c
            elif any(b.get('type')=='tool_result' for b in c): continue
            else: txt='\n'.join(b.get('text','') for b in c if b.get('type')=='text')
            if d.get('isCompactSummary'): compacts.append((ts,ln,txt)); continue
            if txt.strip()=='Try again': tryagain.append(ts)
            src='user' if not (d.get('isMeta') or txt.lstrip().startswith('<task-notification>')) else 'sys'
        else:
            txt=' '.join(b.get('text','') for b in c if b.get('type')=='text')
            for b in c:
                if b.get('type')=='tool_use':
                    inp=b.get('input') or {}
                    txt+=' '+' '.join(str(v) for k,v in inp.items() if k in ('description','prompt','file_path','command','path','query'))
            src='asst'
            s=txt.strip()
            mm=ERR.match(s)
            if mm: errs[mm.group(1)[:30]]+=1; errday[ts[:10]]+=1
        for rx,lst in ((P9,p9),(XT,xt)):
            for mo in rx.finditer(txt):
                a=max(0,mo.start()-50); lst.append((ts,src,txt[a:mo.end()+60].replace('\n',' ')))
                break
print('=== P9 (стенд/призма/смена образца) hits:',len(p9))
for h in p9[:25]: print(' ',h[0][:16],h[1],'|',h[2])
print('\n=== X topics hits:',len(xt),'by day:',sorted(collections.Counter(h[0][:10] for h in xt).items()))
for h in xt[:60]: print(' ',h[0][:16],h[1],'|',h[2][:150])
print('\n=== assistant error-type texts:',dict(errs),'total',sum(errs.values()))
print(' by day:',sorted(errday.items()))
print('\n=== Try again:',len(tryagain),[t[:16] for t in tryagain])
print('\n=== cost-state entries:',len(costs))
for cs in costs:
    cs2={k:v for k,v in cs.items() if k not in ('type','sessionId')}
    print(json.dumps(cs2,ensure_ascii=False)[:1500])
print('\n=== compact summaries:',len(compacts))
with open(OUT+r"\compact_summaries.txt",'w',encoding='utf-8') as g:
    for ts,ln,txt in compacts:
        g.write(f"\n\n===== {ts} (line {ln}) len={len(txt)} =====\n{txt}")
        print(' ',ts[:16],'line',ln,'len',len(txt),'|',txt[:200].replace('\n',' '))
