import re
p=open('p_meas.py',encoding='utf-8').read()
a="fnum(-10 * math.log10(1 - g * g), 2)])"
assert a in p
p=p.replace(a,"fnum(abs(-10 * math.log10(1 - g * g)), 2)])")
open('p_meas.py','w',encoding='utf-8').write(p)
p=open('p_hybrid.py',encoding='utf-8').read()
n0=p.count(", 6)\n")
p=re.sub(r"(linklabel\(.*), 6\)\n", r"\1, 10)\n", p)
p=re.sub(r"(linklabel\(.*), -17\)\n", r"\1, -20)\n", p)
open('p_hybrid.py','w',encoding='utf-8').write(p)
