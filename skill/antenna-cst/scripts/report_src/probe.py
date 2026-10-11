import json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
F = r"C:\Users\Константин\.claude\projects\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745.jsonl"
types = collections.Counter()
ctypes = collections.Counter()  # content kinds for user
tool_names = collections.Counter()
n=0; bad=0
first_ts=None; last_ts=None
keys=collections.Counter()
user_text_n=0; user_toolres_n=0
with open(F, encoding='utf-8') as f:
    for line in f:
        n+=1
        try:
            d=json.loads(line)
        except Exception:
            bad+=1; continue
        t=d.get('type'); types[t]+=1
        for k in d.keys(): keys[k]+=1
        ts=d.get('timestamp')
        if ts:
            if first_ts is None or ts<first_ts: first_ts=ts
            if last_ts is None or ts>last_ts: last_ts=ts
        m=d.get('message')
        if isinstance(m,dict):
            c=m.get('content')
            if t=='user':
                if isinstance(c,str): ctypes['user:str']+=1; user_text_n+=1
                elif isinstance(c,list):
                    kinds=tuple(sorted(set(b.get('type') for b in c if isinstance(b,dict))))
                    ctypes['user:'+','.join(kinds)]+=1
                    if 'tool_result' in kinds: user_toolres_n+=1
                    else: user_text_n+=1
            elif t=='assistant':
                if isinstance(c,list):
                    for b in c:
                        if isinstance(b,dict) and b.get('type')=='tool_use':
                            tool_names[b.get('name')]+=1
                    kinds=tuple(sorted(set(b.get('type') for b in c if isinstance(b,dict))))
                    ctypes['asst:'+','.join(kinds)]+=1
                else:
                    ctypes['asst:'+str(type(c))]+=1
print('lines',n,'bad',bad)
print('types',types.most_common())
print('keys',keys.most_common())
print('first',first_ts,'last',last_ts)
print('user text msgs',user_text_n,'user tool_result msgs',user_toolres_n)
print('content kinds',ctypes.most_common(40))
print('tool names',tool_names.most_common())
