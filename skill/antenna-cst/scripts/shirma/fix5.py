def rep(p,a,b):
    assert a in p, a[:60]
    return p.replace(a,b)
p=open('p_hybrid.py',encoding='utf-8').read()
p=rep(p,"'Задержка сигнала в одну сторону', 19, 'b', WHITE)","'Задержка в одну сторону', 19, 'b', WHITE)")
open('p_hybrid.py','w',encoding='utf-8').write(p)
p=open('p_meas.py',encoding='utf-8').read()
p=rep(p,"b1, b2 = 150, 248","b1, b2 = 168, 258")
p=rep(p,"zy0 + 18, 'ближняя зона', 11","zy0 + 18, 'ближняя зона', 11.5")
open('p_meas.py','w',encoding='utf-8').write(p)
