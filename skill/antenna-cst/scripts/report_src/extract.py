import json, sys, collections, csv, re
sys.stdout.reconfigure(encoding='utf-8')
F = r"C:\Users\Константин\.claude\projects\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745.jsonl"
OUT = r"C:\WORK\report_src"
users=[]; assts=[]; titles=[]; tools=[]; lastprompts=[]
with open(F, encoding='utf-8') as f:
    for ln,line in enumerate(f,1):
        d=json.loads(line)
        t=d.get('type'); ts=d.get('timestamp')
        if t=='custom-title':
            titles.append({'ln':ln,'ts':ts,'title':d.get('customTitle')})
            continue
        if t=='last-prompt':
            lastprompts.append({'ln':ln,'ts':ts,'prompt':(d.get('lastPrompt') or '')[:200]})
            continue
        m=d.get('message')
        if not isinstance(m,dict): continue
        c=m.get('content')
        if t=='user':
            if isinstance(c,str): txt=c
            elif isinstance(c,list):
                if any(isinstance(b,dict) and b.get('type')=='tool_result' for b in c): continue
                txt='\n'.join(b.get('text','') for b in c if isinstance(b,dict) and b.get('type')=='text')
                if any(isinstance(b,dict) and b.get('type')=='image' for b in c): txt='[image] '+txt
            else: continue
            users.append({'ln':ln,'ts':ts,'uuid':d.get('uuid'),'side':bool(d.get('isSidechain')),'meta':bool(d.get('isMeta')),
                          'compact':bool(d.get('isCompactSummary')),'len':len(txt),'text':txt})
        elif t=='assistant' and isinstance(c,list):
            for b in c:
                if not isinstance(b,dict): continue
                if b.get('type')=='tool_use':
                    inp=b.get('input') or {}
                    desc=inp.get('description') or inp.get('prompt') or inp.get('file_path') or inp.get('command') or ''
                    tools.append({'ln':ln,'ts':ts,'side':bool(d.get('isSidechain')),'name':b.get('name'),'desc':str(desc)[:120].replace('\n',' ')})
                elif b.get('type')=='text':
                    txt=b.get('text','').strip()
                    if not txt: continue
                    head=txt.split('\n',1)[0][:160]
                    assts.append({'ln':ln,'ts':ts,'side':bool(d.get('isSidechain')),'len':len(txt),'head':head})
def dump_jsonl(name,rows):
    with open(f"{OUT}\{name}.jsonl",'w',encoding='utf-8') as g:
        for r in rows: g.write(json.dumps(r,ensure_ascii=False)+'\n')
def dump_csv(name,rows,fields):
    with open(f"{OUT}\{name}.csv",'w',encoding='utf-8-sig',newline='') as g:
        w=csv.DictWriter(g,fieldnames=fields,extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({k:(str(r.get(k,''))[:300].replace('\n',' ⏎ ')) for k in fields})
dump_jsonl('user_msgs',users); dump_csv('user_msgs',users,['ln','ts','side','meta','compact','len','text'])
dump_jsonl('asst_heads',assts); dump_csv('asst_heads',assts,['ln','ts','side','len','head'])
dump_jsonl('tool_uses',tools); dump_csv('tool_uses',tools,['ln','ts','side','name','desc'])
dump_jsonl('custom_titles',titles); dump_jsonl('last_prompts',lastprompts)
print('users',len(users),'side',sum(u['side'] for u in users),'meta',sum(u['meta'] for u in users),'compact',sum(u['compact'] for u in users))
print('assts',len(assts),'tools',len(tools),'titles',len(titles))
# patterns of service messages
pat=collections.Counter()
for u in users:
    tx=u['text'].lstrip()
    m=re.match(r'<([a-zA-Z_\-]+)',tx)
    if m: pat['<'+m.group(1)+'>']+=1
    elif tx.startswith('['): pat[tx[:40]]+=1
    else: pat['plain']+=1
print(pat.most_common(30))
# distinct custom titles in order with first ts
seen=[]
for t in titles:
    if not seen or seen[-1]['title']!=t['title']:
        seen.append({'ts':t['ts'],'title':t['title']})
print('distinct title changes',len(seen))
for s in seen[:80]: print(s['ts'],'|',s['title'])
