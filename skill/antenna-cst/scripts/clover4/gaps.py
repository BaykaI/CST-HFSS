"""Проверка топологии на нормы Резонита (2 слоя, фольга 35 мкм): зазоры между фигурами меди на каждом слое,
минимальные ширины, поясок у отверстия под жилу, отступ от края платы. python3.12 gaps.py nf_A1.json ..."""
import sys, json, math
import numpy as np
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from draw import leaf, arc, rot

GAP_BASE, GAP_ADV, EDGE, RING_PAD = 0.20, 0.15, 0.25, 0.20
POS = {1: (-50, 50), 2: (50, -50), 3: (50, 50), 4: (-50, -50)}


def circle(r, n=96):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[r * np.cos(t), r * np.sin(t)]


def feed(P, ang, r0):
    w = P["wf"] / 2
    xe = math.sqrt(max(P["rr"] ** 2 - w ** 2, 0.0))
    return rot(np.array([[r0, -w], [xe, -w], [P["rr"] + P["wr"] / 4, 0.0], [xe, w], [r0, w]]), ang)


def densify(p, step=0.05):
    out = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n = max(1, int(np.hypot(*(b - a)) / step))
        out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
    return np.vstack(out)


def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-15) + x1:
            c = not c
    return c


def pdist(A, B):
    """минимальное расстояние между контурами (0 — если пересекаются/касаются)"""
    da, db = densify(A), densify(B)
    if any(inside(p, B) for p in A[::3]) or any(inside(p, A) for p in B[::3]):
        return 0.0
    d = np.min(np.hypot(da[:, None, 0] - db[None, :, 0], da[:, None, 1] - db[None, :, 1]))
    return float(d)


def layers(P):
    r = P["rot"] - P.get("brot", 0.0)   # в осях платы
    top = {"лепесток X": leaf(P, P["Lx"], P["Wx"], r), "лепесток Y": leaf(P, P["Ly"], P["Wy"], r + 90),
           "кольцо": arc(P, 90, 363, r), "полоска": feed(P, r, 0), "площадка жилы": circle(P["rtop"])}
    pad_b = np.r_[circle(P["rpad"]), circle(P["rd"])[::-1]]  # кольцевая площадка оплётки (контур — внешний, отверстие отдельно)
    bot = {"лепесток X": leaf(P, P["Lx"], P["Wx"], r + 180), "лепесток Y": leaf(P, P["Ly"], P["Wy"], r + 270),
           "кольцо": arc(P, 270, 543, r), "полоска": feed(P, r + 180, P["rd"] + 0.1), "площадка оплётки": circle(P["rpad"])}
    return top, bot


def check(k, P):
    rep = []
    for lname, L in zip(("верх", "низ"), layers(P)):
        names = list(L)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                d = pdist(L[names[i]], L[names[j]])
                if 0 < d < 1.0:
                    rep.append((lname, f"{names[i]} – {names[j]}", d))
    widths = {"ширина кольца wr": P["wr"], "полоска питания wf": P["wf"], "шейка лепестка w0": P["w0"]}
    hole = 0.6   # сверло под жилу Ø0,51 мм RG405 (металлизация не нужна: жила паяется к верхней площадке)
    ring_top = P["rtop"] - hole / 2
    antipad = P["rd"] - hole / 2   # от края отверстия до меди низа (оплётка), отверстие неметаллизированное
    ext = max(np.max(np.abs(np.vstack(list(layers(P)[0].values()) + list(layers(P)[1].values()))), axis=0))
    return rep, widths, ring_top, antipad, 50 - ext


if __name__ == "__main__":
    for fn in sys.argv[1:]:
        k = int(fn.split("_A")[1][0])
        P = json.load(open(fn))
        rep, widths, ring_top, antipad, edge = check(k, P)
        print(f"== А{k} ({fn})")
        for n, v in widths.items():
            flag = "НАРУШЕНИЕ" if v < GAP_ADV else ("только «продвинутый» 0,15" if v < GAP_BASE else "ок")
            print(f"  {n}: {v:.3f} мм — {flag}")
        print(f"  поясок площадки жилы (отв. Ø0,6): {ring_top:.3f} мм — {'ок' if ring_top >= RING_PAD else 'НАРУШЕНИЕ'}")
        print(f"  отверстие – медь низа (антипад): {antipad:.3f} мм — {'ок' if antipad >= 0.2 else 'НАРУШЕНИЕ'}")
        print(f"  до края ячейки 100×100 (= до края платы у угловых сторон): {edge:.2f} мм — {'ок' if edge >= EDGE else 'НАРУШЕНИЕ'}")
        if not rep:
            print("  зазоров < 1 мм между фигурами нет")
        for lname, pair, d in sorted(rep, key=lambda x: x[2]):
            flag = "НАРУШЕНИЕ" if d < GAP_ADV else ("только «продвинутый» 0,15" if d < GAP_BASE else "ок")
            print(f"  {lname}: {pair}: {d:.3f} мм — {flag}")
