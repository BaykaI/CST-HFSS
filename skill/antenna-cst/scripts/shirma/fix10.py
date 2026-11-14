def rep(p,a,b):
    assert a in p, a[:70]
    return p.replace(a,b)
p=open('p_hybrid.py',encoding='utf-8').read()
p=rep(p,"HAPS = (478, 892)","HAPS = (500, 892)\nMEO2 = (985, orb(985, *ORB['meo']))\nVIL = (150, GND)\nBUOY = (772, GND + 30)")
p=rep(p,"label(HAPS[0] + 40, HAPS[1] - 44, 'Стратосферная платформа', 17)","label(HAPS[0] + 5, HAPS[1] - 44, 'Стратосферная платформа', 17)")
p=rep(p,"dish(d, GW[0], GW[1], 46, -62, col=SOFT, col2='#BFE3FF', mh=62)","dish(d, GW[0], GW[1], 46, -62, col='#8FB8E8', col2='#D6E9FF', mh=62, rim=SOFT)")
p=rep(p,"link(*MEO, GW[0] + 23, GW[1] - 43, 'radio', 52, 5)","link(*MEO, GW[0] + 19, GW[1] - 36, 'radio', 52, 5)")
p=rep(p,"link(L1[0] - 6, L1[1], GW[0] + 21, GW[1] - 45, 'backup', 58, 5)","link(L1[0] - 6, L1[1], GW[0] + 19, GW[1] - 36, 'backup', 58, 5)")
p=rep(p,"# резервный маршрут: базовая станция, спутник, спутник, шлюз","""# дополнительные связи
link(HAPS[0] - 30, HAPS[1] + 30, GW[0] + 19, GW[1] - 36, 'radio', 6, 6)
link(HAPS[0] + 86, HAPS[1] + 6, PLN[0] - 62, PLN[1] - 16, 'radio', 4, 4)
link(BS[0] + 12, BS[1] - 118, 632, GND - 32, 'radio', 10, 2)
link(L1[0], L1[1], VIL[0] + 22, GND - 44, 'radio', 56, 4)
link(BUOY[0], BUOY[1] - 40, SHIP[0] - 80, SHIP[1] - 22, 'radio', 3, 3)
link(SHIP[0] + 72, SHIP[1] - 30, PLT[0] - 54, PLT[1] - 40, 'radio', 0, 0)
link(*GEO, *MEO2, 'isl', 100, 62)
link(*MEO2, *L3, 'isl', 58, 54)
# резервный маршрут: базовая станция, спутник, спутник, шлюз""")
p=rep(p,"sat(*MEO, 1.15, 14)","sat(*MEO, 1.15, 14)\nsat(*MEO2, 1.0, -12)")
p=rep(p,"buildings(372, GND)","buildings(372, GND)\nvillage(*VIL)\nbuoy(*BUOY)")
p=rep(p,"def link(x1, y1, x2, y2, kind='radio', p1=0, p2=0):","""def village(x, y):
    for hx_, w_, h_ in ((x - 34, 30, 20), (x + 2, 38, 25)):
        d.rect(hx_, y - h_, w_, h_, 1, fill='#0A2350', stroke='#9FD0FF', sw=1.2)
        d.poly([(hx_ - 4, y - h_), (hx_ + w_ + 4, y - h_), (hx_ + w_ / 2, y - h_ - 14)], fill=SOFT)
        d.rect(hx_ + 6, y - h_ + 6, 7, 8, 0.8, fill='#9FE0FF')
        d.rect(hx_ + w_ - 12, y - h_ + 6, 6, h_ - 6, 0.8, fill='#5FA8EC')
    d.line(x + 22, y - 32, x + 22, y - 42, stroke=SOFT, sw=1.8)
    d.path('M%.2f %.2f Q%.2f %.2f %.2f %.2f Z' % (x + 13, y - 48, x + 26, y - 34, x + 31, y - 48), fill=SOFT)
    d.circle(x + 22, y - 49, 1.8, fill=CYAN)


def buoy(x, y):
    d.poly([(x - 13, y), (x + 13, y), (x + 8, y - 17), (x - 8, y - 17)], fill='#FFC14D')
    d.rect(x - 8, y - 11, 16, 4, fill=SOFT)
    d.line(x, y - 17, x, y - 36, stroke=SOFT, sw=2)
    d.circle(x, y - 39, 3.2, fill=CYAN)
    d.path('M%.2f %.2f q7 -4 14 0 q7 4 14 0' % (x - 21, y + 3), stroke='#9FD6FF', sw=1.4)


def link(x1, y1, x2, y2, kind='radio', p1=0, p2=0):""")
p=rep(p,"label(L3[0] - 10, L3[1] - 46, 'НОО', 20, 'b', SKY, 'm')","label(L3[0] - 64, L3[1] - 46, 'НОО', 20, 'b', SKY, 'm')")
p=rep(p,"label(GW[0], GND + 72, 'Шлюзовая станция', 15.5)","label(GW[0], GND + 72, 'Шлюзовая станция', 15.5)\nlabel(VIL[0] + 2, GND + 72, 'Посёлок', 15.5)\nlabel(BUOY[0], GND + 100, 'Буй', 15.5)")
p=rep(p,"tier(1196, 'ЗЕМЛЯ', ['сети 5G, ВОЛС,', 'шлюзовые станции'], None, None)","tier(1128, 'ЗЕМЛЯ', ['сети 5G, ВОЛС'], None, None)")
p=rep(p,"    if GND + 52 < wy < GND + 84:\n        continue\n","    if GND + 52 < wy < GND + 84 or (GND + 84 <= wy < GND + 108 and wx < 800):\n        continue\n")
open('p_hybrid.py','w',encoding='utf-8').write(p)
