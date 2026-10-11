import json, sys, collections, re, csv
sys.stdout.reconfigure(encoding='utf-8')
OUT = r"C:\WORK\report_src"
rows=[json.loads(l) for l in open(OUT+r"\user_msgs.jsonl",encoding='utf-8')]
human=[]
for u in rows:
    tx=u['text'].lstrip()
    if u['meta'] or u['compact']: continue
    if tx.startswith('<task-notification>') or tx.startswith('<local-command') or tx.startswith('<command-'): continue
    human.append(u)
print('human msgs',len(human),'total chars',sum(u['len'] for u in human))
byday=collections.Counter(u['ts'][:10] for u in human)
for d in sorted(byday): print(d,byday[d])
with open(OUT+r"\human_msgs.jsonl",'w',encoding='utf-8') as g:
    for u in human: g.write(json.dumps(u,ensure_ascii=False)+'\n')
with open(OUT+r"\human_msgs.csv",'w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g); w.writerow(['ln','ts','len','text'])
    for u in human: w.writerow([u['ln'],u['ts'],u['len'],u['text'].replace('\n',' ⏎ ')])
# length distribution
ls=sorted(u['len'] for u in human)
print('len median',ls[len(ls)//2],'p90',ls[int(len(ls)*.9)],'max',ls[-1])
# meta msgs sample
for u in rows:
    if u['meta']: print('META',u['ts'],u['text'][:100].replace('\n',' '))
