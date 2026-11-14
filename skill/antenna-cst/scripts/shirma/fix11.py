def rep(p,a,b):
    assert a in p, a[:70]
    return p.replace(a,b)
p=open('lib.py',encoding='utf-8').read()
p=rep(p,"    d.text(c1, y + 21, 'ГЛАВНЫЙ СПОНСОР', 10.5, 'sb', cap, 'm')\n    d.text(c2, y + 21, 'ЛАБОРАТОРИЯ', 10.5, 'sb', cap, 'm')\n    top = y + 30\n    lh = h - 32",
"    cs = max(10.5, h * 0.105)\n    d.text(c1, y + 10 + cs, 'ГЛАВНЫЙ СПОНСОР', cs, 'sb', cap, 'm')\n    d.text(c2, y + 10 + cs, 'ЛАБОРАТОРИЯ', cs, 'sb', cap, 'm')\n    top = y + 19 + cs\n    lh = h - 21 - cs")
p=rep(p,"    sz = 15.5\n    tmax = max(tw(l, sz, 'b') for l in ls)\n    x0 = c2","    sz = lh * 0.235\n    tmax = max(tw(l, sz, 'b') for l in ls)\n    x0 = c2")
open('lib.py','w',encoding='utf-8').write(p)
p=open('p_hybrid.py',encoding='utf-8').read()
p=rep(p,"footer(d, 1772, 98, dark=True)","footer(d, 1748, 122, dark=True)")
p=rep(p,"BUOY = (772, GND + 30)","BUOY = (757, GND + 32)")
open('p_hybrid.py','w',encoding='utf-8').write(p)
