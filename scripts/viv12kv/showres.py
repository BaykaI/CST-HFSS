# Сводка результата прогона: максимумы ДН по разрезам, усиление по оси
import sys
import json
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

tag = sys.argv[1]
r = np.load(r"C:\WORK\viv12kv\runs\%s\res.npz" % tag)
TH = np.array(V.TH)
print("f, ГГц | G(ось) | max E-разрез (угол) | max H-разрез (угол) | ШДН E/H по -3 дБ")
for f in V.FF:
    k = ("%g" % f).replace(".", "_")
    e, h = r["p%s_0" % k], r["p%s_90" % k]

    def bw(g):
        g = np.array(g) - g[0]
        i = int(np.argmax(g < -3))
        return 2 * np.interp(-3, [g[i], g[i - 1]], [TH[i], TH[i - 1]]) if i > 0 else float("nan")
    print("%5.2f | %6.2f | %6.2f (%3d) | %6.2f (%3d) | %5.1f / %5.1f" %
          (f, e[0], e.max(), TH[np.argmax(e)], h.max(), TH[np.argmax(h)], bw(e), bw(h)))
m = json.load(open(r"C:\WORK\viv12kv\runs\%s\metrics.json" % tag, encoding="utf-8"))
print("КСВН max %.2f при %.2f ГГц, средний %.2f, доля <=2: %.0f%%, <=1,5: %.0f%%" %
      (m["vswr_max"], m["f_at_max"], m["vswr_mean"], 100 * m["frac_le2"], 100 * m["frac_le15"]))
f = r["f"]
zl = r["zl"]
print("Z линии порта: %.1f Ом (0,5 ГГц) %.1f Ом (2 ГГц) %.1f Ом (4 ГГц)" %
      tuple(np.interp(x, f, zl.real) for x in (0.5, 2, 4)))
