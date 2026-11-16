# -*- coding: utf-8 -*-
"""Третья редакция радиолинии: правки со скана 16.11 и блок шумового расчёта."""
p = open(r'C:\WORK\shirma\p_link.py', encoding='utf-8').read()
a = p.index("def rack(x, y, w, h, name):")
b = p.index("# ================= 4. Пример")
new = open(r'C:\WORK\shirma\fix17_body.txt', encoding='utf-8').read()
p = p[:a] + new + p[b:]
a = p.index("# ================= 4. Пример")
b = p.index("footer(d, 1766, 100)")
ex = open(r'C:\WORK\shirma\fix17_example.txt', encoding='utf-8').read()
p = p[:a] + ex + p[b:]
p = p.replace("footer(d, 1766, 100)", "print('конец карточек', y0 + H5)\nfooter(d, 1780, 88)")
p = p.replace("thr = N + CNreq\n",
              "thr = N + CNreq\nGT = round(Grx - 10 * math.log10(T), 1)\nCN0 = EIRP - L0 - Ladd + GT + 228.6\n"
              "print('G/T', GT, 'C/N0', CN0, 'C/N через C/N0', CN0 - 10 * math.log10(B))\n", 1)
p = p.replace("(0, 990, 900, 910))", "(0, 900, 900, 1000))")
open(r'C:\WORK\shirma\p_link.py', 'w', encoding='utf-8').write(p)
print('ok')
