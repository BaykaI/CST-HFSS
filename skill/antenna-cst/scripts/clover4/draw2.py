"""Топология клевера по параметрам (python3.12): верх, низ, центр крупно + таблица размеров + проверка зазоров.
usage: python draw2.py <params.json> <out.png> <заголовок>"""
import sys, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from draw import leaf, arc, feed, rot


def comma(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1)
    return np.linalg.norm(p - (a + t * ab))


def poly_dist(p, poly):
    """расстояние от точки до контура (0, если внутри)"""
    x, y = p; inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-15) + x1:
            inside = not inside
    if inside:
        return 0.0
    return min(seg_dist(np.array(p), np.array(poly[i]), np.array(poly[(i + 1) % n])) for i in range(n))


def layers(P):
    r = P["rot"]
    top = [leaf(P, P["Lx"], P["Wx"], r), leaf(P, P["Ly"], P["Wy"], r + 90), arc(P, 90, 363, r), feed(P, r, 0)]
    bot = [leaf(P, P["Lx"], P["Wx"], r + 180), leaf(P, P["Ly"], P["Wy"], r + 270), arc(P, 270, 543, r),
           feed(P, r + 180, P["rd"] + 0.1)]
    rod = None
    if P.get("bal", 0) > 0:
        a = math.radians(r + P.get("abal", 240.0))
        rod = (P["db"] * math.cos(a), P["db"] * math.sin(a), P.get("rbal", 1.1))
        w = P.get("wfb", 1.0) / 2
        top.append(rot(np.array([[0, -w], [P["db"], -w], [P["db"], w], [0, w]]), r + P.get("abal", 240.0)))
    return top, bot, rod


def clearances(P):
    top, bot, rod = layers(P)
    out = {}
    if rod:
        c = np.array(rod[:2])
        out["стержень – медь низа"] = min(poly_dist(c, s) for s in bot) - rod[2]
        out["стержень – площадка"] = np.linalg.norm(c) - rod[2] - P["rpad"]
    # зазор между кольцом и площадкой/полоской жилы на верхнем слое не нужен (они соединены); низ: площадка до кольца
    out["площадка – кольцо низа"] = P["rr"] - P["wr"] / 2 - P["rpad"]
    out["антипад – жила"] = P["rd"] - P["rpin"]
    return out


def draw(P, fn, title):
    top, bot, rod = layers(P)
    fig = plt.figure(figsize=(17.5, 6.4))
    gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 0.8, 0.95])
    Lb = P["Lb"] / 2
    for i, (sh, other, nm, col) in enumerate(((top, bot, "Верхний слой (жила)", "#c8902a"),
                                             (bot, top, "Нижний слой (оплётка)", "#2a6ec8"))):
        a = fig.add_subplot(gs[i])
        a.add_patch(plt.Rectangle((-Lb, -Lb), 2 * Lb, 2 * Lb, fc="#cfe3c0", ec="k"))
        for s in sh:
            a.fill(s[:, 0], s[:, 1], fc=col, ec="k", lw=0.5)
        for s in other:
            a.plot(np.r_[s[:, 0], s[0, 0]], np.r_[s[:, 1], s[0, 1]], "k:", lw=0.4)
        a.set_aspect("equal"); a.set_title(nm); a.set_xlim(-Lb - 2, Lb + 2); a.set_ylim(-Lb - 2, Lb + 2)
        a.set_xlabel("x, мм"); a.set_ylabel("y, мм"); a.grid(alpha=0.3)
    a = fig.add_subplot(gs[2])
    R = P["rr"] + P["wr"] + 3
    for s in bot:
        a.fill(s[:, 0], s[:, 1], fc="#2a6ec8", ec="k", lw=0.5, alpha=0.6)
    for s in top:
        a.fill(s[:, 0], s[:, 1], fc="#c8902a", ec="k", lw=0.5, alpha=0.7)
    a.add_patch(plt.Circle((0, 0), P["rpad"], fc="#2a6ec8", ec="k", alpha=0.6))
    a.add_patch(plt.Circle((0, 0), P["rd"], fc="w", ec="k"))
    a.add_patch(plt.Circle((0, 0), P["rtop"], fc="#c8902a", ec="k"))
    a.add_patch(plt.Circle((0, 0), P["rpin"], fc="k"))
    if rod:
        a.add_patch(plt.Circle(rod[:2], rod[2], fc="#888", ec="k"))
        a.annotate("стержень", rod[:2], xytext=(rod[0] - 0.5 * R, rod[1] - 0.35 * R), fontsize=8,
                   arrowprops=dict(arrowstyle="-", lw=0.6))
    a.set_aspect("equal"); a.set_xlim(-R, R); a.set_ylim(-R, R); a.grid(alpha=0.3)
    a.set_title("Центр (оба слоя), крупно"); a.set_xlabel("x, мм")
    a = fig.add_subplot(gs[3]); a.axis("off")
    rows = [("Плечо X / Y, мм", f"{comma(P['Lx'])} / {comma(P['Ly'])}"),
            ("Лепесток W X / Y, мм", f"{comma(P['Wx'])} / {comma(P['Wy'])}"),
            ("Шейка w0, мм", comma(P["w0"])), ("Радиус кольца rr, мм", comma(P["rr"])),
            ("Ширина кольца wr, мм", comma(P["wr"])), ("Полоска питания wf, мм", comma(P["wf"])),
            ("Изгиб лепестка, град", comma(P["kap"], 1)), ("Отражатель hr, мм", comma(P["hr"], 1)),
            ("Бортик чаши hw, мм", comma(P.get("hw", 0), 1)), ("Плата / отражатель, мм", f"{P['Lb']:.0f}×{P['Lb']:.0f}"),
            ("FR-4, мм / εr", f"{comma(P['tsub'])} / {comma(P['epsr'])}")]
    if rod:
        rows += [("Стержень r / от центра, мм", f"{comma(P['rbal'])} / {comma(P['db'])}"),
                 ("Стержень: угол, град", f"{P.get('abal', 240):.0f}")]
    cl = clearances(P)
    rows += [("— зазоры —", "")] + [(k, comma(v)) for k, v in cl.items()]
    for i, (k, v) in enumerate(rows):
        y = 1 - i * 0.056
        a.text(0.0, y, k, fontsize=9, va="top")
        a.text(1.0, y, v, fontsize=9, va="top", ha="right", color=("r" if (k in cl and cl[k] < 0.3) else "k"))
    a.set_title("Основные размеры")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(fn, dpi=110)
    plt.close(fig)
    return cl


if __name__ == "__main__":
    P = json.load(open(sys.argv[1]))
    print(draw(P, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""))
