p=open('p_hybrid.py',encoding='utf-8').read()
def rep(a,b):
    global p
    assert a in p, a[:50]
    p=p.replace(a,b)
rep("link(*MEO, GW[0] + 30, GW[1] - 52, 'radio', 52, 8)","link(*MEO, GW[0] + 23, GW[1] - 43, 'radio', 52, 5)")
rep("link(L1[0] - 6, L1[1], GW[0] + 8, GW[1] - 66, 'backup', 58, 6)","link(L1[0] - 6, L1[1], GW[0] + 21, GW[1] - 45, 'backup', 58, 5)")
rep("label(HAPS[0] - 6, HAPS[1] - 44, 'Стратосферная платформа', 17)","label(HAPS[0] + 40, HAPS[1] - 44, 'Стратосферная платформа', 17)")
rep("render(fn, r'C:\WORK\shirma\out\prev_hybrid_b.png', W, H, 1.6, (0, 850, 1100, 1050))","render(fn, r'C:\WORK\shirma\out\prev_hybrid_b.png', W, H, 1.6, (0, 850, 1100, 1050))\nrender(fn, r'C:\WORK\shirma\out\prev_hybrid_c.png', W, H, 2.4, (230, 600, 870, 720))")
open('p_hybrid.py','w',encoding='utf-8').write(p)
