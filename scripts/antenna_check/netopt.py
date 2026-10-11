# -*- coding: utf-8 -*-
"""Численный подбор согласующей цепи по измеренному импедансу антенны.

Перебираю топологии из 2-3 элементов и оптимизирую номиналы так, чтобы худший
КСВН в ОБЕИХ полосах был минимален. Цепь без потерь, элементы идеальные -
это верхняя оценка того, что даст реальная печатная реализация.
"""
import cmath, math, itertools, random
from cst.results import ProjectFile
Z0 = 50.0
d = ProjectFile(r"C:\WORK\antenna_check\cst_run\lcb.cst", allow_interactive=True)\
    .get_3d().get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
pts = []
for row in d:
    f, S = row[0], row[1]
    if 0.824 <= f <= 0.960 or 1.710 <= f <= 1.990:
        pts.append((f*1e9, Z0*(1+complex(S))/(1-complex(S))))
print("точек в полосах:", len(pts))
def zser(Z, w, kind, val):
    if kind == "L": return Z + 1j*w*val
    if kind == "C": return Z + 1.0/(1j*w*val)
    return Z
def zpar(Z, w, kind, val):
    if kind == "L": Y = 1.0/(1j*w*val)
    else:           Y = 1j*w*val
    return 1.0/(1.0/Z + Y)
def worst(net):
    m = 0.0
    for w_, Z in pts:
        w = 2*math.pi*w_
        z = Z
        for pos, kind, val in net:
            z = zser(z, w, kind, val) if pos == "s" else zpar(z, w, kind, val)
        g = abs((z-Z0)/(z+Z0))
        m = max(m, (1+g)/(1-g))
    return m
print("исходный худший КСВН: %.2f\n" % worst([]))
TOPO = [(("s","L"),), (("s","C"),), (("p","L"),), (("p","C"),),
        (("s","L"),("p","C")), (("s","C"),("p","L")),
        (("p","C"),("s","L")), (("p","L"),("s","C")),
        (("s","L"),("p","C"),("s","L")), (("p","C"),("s","L"),("p","C")),
        (("s","C"),("p","L"),("s","C")), (("p","L"),("s","C"),("p","L"))]
def rnd(kind):
    return 10**random.uniform(-9.7, -7.3) if kind == "L" else 10**random.uniform(-13.3, -10.7)
best = None
random.seed(1)
for topo in TOPO:
    bl = None
    for _ in range(4000):
        net = [(p, k, rnd(k)) for p, k in topo]
        v = worst(net)
        if bl is None or v < bl[0]: bl = (v, net)
    # локальное уточнение
    v, net = bl
    for _ in range(6000):
        i = random.randrange(len(net))
        p, k, val = net[i]
        cand = list(net); cand[i] = (p, k, val*10**random.uniform(-0.15, 0.15))
        vv = worst(cand)
        if vv < v: v, net = vv, cand
    name = "-".join("%s%s" % (p, k) for p, k in topo)
    print("%-22s -> КСВН %.2f   %s" % (name, v,
          "  ".join("%s%s=%.2f%s" % (p, k, val*1e9 if k=="L" else val*1e12,
                                     "нГн" if k=="L" else "пФ") for p,k,val in net)))
    if best is None or v < best[0]: best = (v, net, name)
print("\nЛУЧШАЯ ЦЕПЬ: %s -> КСВН %.2f" % (best[2], best[0]))
