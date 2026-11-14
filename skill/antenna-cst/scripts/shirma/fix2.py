p=open('p_hybrid.py',encoding='utf-8').read()
def rep(a,b):
    global p
    assert a in p, a[:50]
    p=p.replace(a,b)
rep("link(L2[0], L2[1] - 9, L1[0], L1[1] - 9, 'backup', 80, 80)","link(L2[0], L2[1] - 10, L1[0], L1[1] - 10, 'backup', 66, 70)")
rep("label((L1[0] + L2[0]) / 2, L1[1] - 30, 'резервный маршрут через спутники', 16.5, 'b', '#FFC14D')","label((L1[0] + L2[0]) / 2 + 4, L1[1] - 30, 'резервный маршрут', 17, 'b', '#FFC14D')")
rep("link(SHIP[0] + 60, SHIP[1] - 40, PLT[0] - 50, PLT[1] - 44, 'radio', 0, 0)\n","")
rep("FY = 1352","FY = 1320")
rep("d.path('M%d %d V%d H396' % (GW[0], GND, FY), stroke=TEAL, sw=3.4)\nd.path('M444 %d H%d V%d' % (FY, BS[0], GND), stroke=TEAL, sw=3.4)","d.path('M%d %d V%d H470' % (GW[0], GND, FY), stroke=TEAL, sw=3.4)\nd.path('M514 %d H%d V%d' % (FY, BS[0], GND), stroke=TEAL, sw=3.4)")
rep("bxk = 420","bxk = 492")
rep("d.circle(bxk, FY, 17,","d.circle(bxk, FY, 15,")
for a,b in (("label(GW[0], GND + 30,","label(GW[0], GND + 72,"),("label(432, GND + 30,","label(425, GND + 72,"),("label(BS[0] + 14, GND + 30,","label(BS[0] + 26, GND + 72,"),("label(650, GND + 30,","label(655, GND + 72,")):
    rep(a,b)
rep("label(bxk, FY + 38, 'обрыв ВОЛС', 15, 'b', '#FF8A80')\nlabel(BS[0] + 20, FY + 6, 'ВОЛС', 15, 'b', TEAL, 'l')","label(bxk, GND + 72, 'обрыв', 15.5, 'b', '#FF8A80')")
rep("""    d.text(RX, yy + 6, h, 17.5, 'b', SKY)
    if dly:""","""    if h:
        d.text(RX, yy + 6, h, 17.5, 'b', SKY)
    if dly:""")
rep("tier(1196, 'ЗЕМЛЯ', ['сети 5G, ВОЛС,', 'шлюзы'], 'и МОРЕ', None)","tier(1196, 'ЗЕМЛЯ', ['сети 5G, ВОЛС,', 'шлюзовые станции'], None, None)")
rep("'500…1500 км'","'500…1 500 км'")
rep("('СОО, 8000 км', ms(8000))","('СОО, 8 000 км', ms(8000))")
open('p_hybrid.py','w',encoding='utf-8').write(p)
