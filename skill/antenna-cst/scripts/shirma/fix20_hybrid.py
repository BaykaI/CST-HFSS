# -*- coding: utf-8 -*-
"""Гибридная сеть: подпись HAPS, безэкипажный катер (БЭК) со связями."""
p = open(r'C:\WORK\shirma\p_hybrid.py', encoding='utf-8').read()
rep = [
    ("BUOY = (757, GND + 32)", "BUOY = (757, GND + 32)\nBEK = (905, 1398)"),
    ("def buoy(x, y):", '''def bek(x, y):
    """Безэкипажный катер, нос слева, (x, y) на ватерлинии."""
    for i in range(3):
        d.path('M%.2f %.2f q8 -3 16 0' % (x + 34 + i * 12, y - 2 + i * 2.5), stroke='#9FD6FF', sw=1.3, op=0.8 - i * 0.2)
    d.poly([(x - 34, y - 14), (x + 30, y - 14), (x + 30, y - 1), (x - 22, y - 1)], fill=SOFT)
    d.rect(x - 30, y - 10, 58, 2.6, fill='#1F7FE0')
    d.poly([(x - 8, y - 14), (x - 2, y - 25), (x + 20, y - 25), (x + 20, y - 14)], fill='#BFE3FF')
    d.rect(x + 1, y - 22, 6, 4, 1, fill='#1F7FE0')
    d.rect(x + 10, y - 22, 6, 4, 1, fill='#1F7FE0')
    d.line(x + 12, y - 25, x + 12, y - 38, stroke=SOFT, sw=2)
    d.circle(x + 12, y - 42, 4.5, fill=SOFT)
    d.circle(x + 12, y - 42, 1.8, fill=CYAN)


def buoy(x, y):'''),
    ("link(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'radio', 52, 4)",
     "link(L3[0], L3[1], BUOY[0], BUOY[1] - 40, 'radio', 52, 4)\n"
     "link(L3[0], L3[1], BEK[0] + 12, BEK[1] - 47, 'radio', 52, 3)\n"
     "link(BEK[0] + 12, BEK[1] - 47, SHIP[0] - 37, SHIP[1] - 80, 'radio', 3, 3)"),
    ("buoy(*BUOY)", "buoy(*BUOY)\nbek(*BEK)"),
    ("label(HAPS[0] + 5, HAPS[1] - 44, 'Стратосферная платформа', 17)",
     "label(HAPS[0] + 5, HAPS[1] - 44, 'Стратосферная платформа (HAPS)', 17)"),
    ("label(BUOY[0], GND + 100, 'Буй', 15.5)", "label(BUOY[0], GND + 72, 'Буй', 15.5)\n"
     "label(BEK[0] + 44, BEK[1] - 14, 'Безэкипажный', 15.5, anchor='l')\n"
     "label(BEK[0] + 44, BEK[1] + 4, 'катер (БЭК)', 15.5, anchor='l')"),
    ("    if GND + 52 < wy < GND + 84 or (GND + 84 <= wy < GND + 108 and wx < 800):",
     "    if GND + 52 < wy < GND + 84 or (GND + 84 <= wy and wx < 1080):"),
    ("tier(900, 'ВОЗДУХ', ['стратосфера,', 'авиация, БПЛА'], 'до 20 км', 'задержка < 0,1 мс')",
     "tier(900, 'ВОЗДУХ', ['стратосфера (HAPS),', 'авиация, БПЛА'], 'до 20 км', 'задержка < 0,1 мс')"),
]
for a, b in rep:
    assert a in p, a[:80]
    p = p.replace(a, b)
p = p.replace("render(fn, r'C:\\WORK\\shirma\\out\\prev_hybrid_c.png'",
              "render(fn, r'C:\\WORK\\shirma\\out\\prev_sea.png', W, H, 2.0, (700, 1150, 400, 262))\n"
              "render(fn, r'C:\\WORK\\shirma\\out\\prev_hybrid_c.png'")
open(r'C:\WORK\shirma\p_hybrid.py', 'w', encoding='utf-8').write(p)
print('ok')
