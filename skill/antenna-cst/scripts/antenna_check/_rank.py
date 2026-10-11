import json
d=json.load(open(r'C:\WORK\antenna_check\results.json',encoding='utf-8'))
print('entries:',len(d))
rows=sorted(d,key=lambda r:r.get('objective',1e9))
for r in rows[:8]:
    b=r['bands']
    print('%-14s %-40s obj=%.3f  low=%.3f high=%.3f' % (r['name'],r['stage'][:38],r['objective'],b[0]['worst_vswr'],b[1]['worst_vswr']))
print('--- A34 / W125 ---')
for r in d:
    if 'A34' in r['name'] or 'W125' in r['name']:
        print(r['name'],'|',r['stage'],'|',r['source'],'|',[(round(x['worst_vswr'],3),x['minimum_db'],x['minimum_MHz']) for x in r['bands']])
