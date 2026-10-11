# -*- coding: utf-8 -*-
"""Итоговая проверка согласованного тройника: полная матрица, фазы, баланс энергии."""
import time
from pathlib import Path

import cst.interface as ci

PRJ = Path(r"C:\WORK\tee\magic_tee_cap.cst")
OUT = PRJ.parent / "final"
OUT.mkdir(exist_ok=True)
BAND = (12.0, 16.0)
SPOTS = [12.0, 13.0, 14.0, 15.0, 16.0]

BEST = dict(s1=6.8987, l1=0.7322, w1=1.4520, h=1.6944, t7=0.5129,
            w7=1.0046, s3=4.6052, l2=1.0594, w2=1.5241, l3=3.0, N_rows=1)

PAIRS = [("3,3", "Н-плечо, согласование"), ("4,4", "Е-плечо, согласование"),
         ("1,1", "боковое, согласование"), ("1,3", "Н -> боковое 1"),
         ("2,3", "Н -> боковое 2"), ("1,4", "Е -> боковое 1"),
         ("2,4", "Е -> боковое 2"), ("4,3", "развязка Е и Н"),
         ("2,1", "развязка боковых")]


def load(p):
    d = []
    for line in Path(p).read_text(errors="replace").splitlines():
        t = line.replace(",", ".").split()
        if len(t) >= 2:
            try:
                d.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    return d


def at(d, f):
    return min(d, key=lambda r: abs(r[0] - f))[1]


def vswr(s):
    g = 10 ** (s / 20.0)
    return 99.0 if g >= 0.999 else (1 + g) / (1 - g)


for f in ci.running_design_environments():
    try:
        ci.DesignEnvironment.connect(f).close()
    except Exception:
        pass
time.sleep(3)
de = ci.DesignEnvironment()
prj = de.open_project(str(PRJ))
V = lambda code, t=10800: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

V("\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in BEST.items()) +
  "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
  "  RebuildOnParametricChange False, False")
t0 = time.time()
V("  Dim ok As Boolean\n  ok = Solver.Start")
print("решено за %.1f мин\n" % ((time.time() - t0) / 60), flush=True)

mag, pha = {}, {}
for sp, _ in PAIRS:
    for view, store in (("magnitudedb", mag), ("phase", pha)):
        fn = OUT / ("%s_S%s.txt" % (view, sp.replace(",", "_")))
        V('  SelectTreeItem("1D Results\\S-Parameters\\S%s")\n'
          '  Plot1D.PlotView "%s"\n'
          '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
          '    .FileName "%s"\n    .Execute\n  End With' % (sp, view, fn), 900)
        store[sp] = load(fn)
de.close()

head = "S-параметр  " + "".join("%8.0f" % f for f in SPOTS) + "   описание"
print(head)
print("-" * len(head))
for sp, desc in PAIRS:
    print("S%-10s%s   %s" % (sp, "".join("%8.2f" % at(mag[sp], f) for f in SPOTS), desc))
print("\n(в дБ на 12 / 13 / 14 / 15 / 16 ГГц)\n")

print("КСВН по полосе 12-16 ГГц:")
for sp, d in (("3,3", "Н-плечо"), ("4,4", "Е-плечо"), ("1,1", "боковое")):
    b = [(f, s) for f, s in mag[sp] if BAND[0] <= f <= BAND[1]]
    w, m = max(b, key=lambda r: r[1]), min(b, key=lambda r: r[1])
    print("  %-10s худший %5.2f (%.1f ГГц)   лучший %5.2f (%.1f ГГц)"
          % (d, vswr(w[1]), w[0], vswr(m[1]), m[0]))

print("\nМагические свойства:")
band = [f for f, _ in mag["1,3"] if BAND[0] <= f <= BAND[1]]
for src, a, b in (("из Н-плеча", "1,3", "2,3"), ("из Е-плеча", "1,4", "2,4")):
    amp = max(abs(at(mag[a], f) - at(mag[b], f)) for f in band)
    ph = [abs(at(pha[a], f) - at(pha[b], f)) for f in band]
    print("  %-11s разбаланс %.4f дБ, разность фаз %.1f...%.1f град"
          % (src, amp, min(ph), max(ph)))
for sp, d in (("4,3", "развязка Е и Н"), ("2,1", "развязка боковых")):
    b = [(f, s) for f, s in mag[sp] if BAND[0] <= f <= BAND[1]]
    w = max(b, key=lambda r: r[1])
    print("  %-16s худшая %.1f дБ на %.2f ГГц" % (d, w[1], w[0]))
