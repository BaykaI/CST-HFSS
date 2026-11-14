p=open('p_meas.py',encoding='utf-8').read()
a="note(gx + 6, Y(-3) + 15, ['−3 дБ, половина мощности'], [RED])"
assert a in p
p=p.replace(a,"note(gx + 6, Y(-3) - 5, ['−3 дБ, половина мощности'], [RED])")
open('p_meas.py','w',encoding='utf-8').write(p)
