def rep(p,a,b):
    assert a in p, a[:60]
    return p.replace(a,b)
p=open('p_link.py',encoding='utf-8').read()
p=rep(p,"cy = yc + 124","cy = yc + 118")
p=rep(p,"ry = yc + 22","ry = yc + 18")
p=rep(p,"d.text(470, cy + 5, 'плотность потока падает как 1/R²', 12.5, 'i', NAVY, 'm')","d.text(452, cy + 70, 'плотность потока падает как 1/R²', 12.5, 'i', NAVY, 'm')")
p=rep(p,"gx, gy, gw, gh = 128, yc + 68, 444, 286","gx, gy, gw, gh = 128, yc + 68, 444, 274")
p=rep(p,"    d.text((xa + xb) / 2, Y(lv) + (16 if i in below else -7), lab, 13, 'b', NAVY, 'm')","    d.text((xa + xb) / 2 + (8 if i == 3 else 0), Y(lv) + (16 if i in below else -7), lab, 13, 'b', NAVY, 'm')")
open('p_link.py','w',encoding='utf-8').write(p)
