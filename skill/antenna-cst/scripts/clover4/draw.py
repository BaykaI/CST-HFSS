"""Рисунок топологии клевера по тем же формулам, что в clover.py (python3.12)."""
import sys, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NS, NARC = 28, 48


def leaf(P, L, W, ang):
    ss = (1 - np.cos(np.pi * np.arange(NS + 1) / NS)) / 2
    e = np.sqrt(np.clip(1 - (2 * ss - 1) ** 2, 0, None))
    hw = P["w0"] / 2 * (1 - ss) + W / 2 * e
    b = np.radians(P["kap"]) * ss ** 2
    R = P["rr"] + L * ss
    up = np.c_[R * np.cos(b) - hw * np.sin(b), R * np.sin(b) + hw * np.cos(b)]
    lo = np.c_[R * np.cos(b) + hw * np.sin(b), R * np.sin(b) - hw * np.cos(b)][:-1]
    pts = np.r_[up, lo[::-1]]
    return rot(pts, ang)


def rot(pts, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return np.c_[pts[:, 0] * c - pts[:, 1] * s, pts[:, 0] * s + pts[:, 1] * c]


def arc(P, a1, a2, ang):
    th = np.radians(np.linspace(a1, a2, NARC + 1))
    o = (P["rr"] + P["wr"] / 2) * np.c_[np.cos(th), np.sin(th)]
    i = (P["rr"] - P["wr"] / 2) * np.c_[np.cos(th), np.sin(th)]
    return rot(np.r_[o, i[::-1]], ang)


def feed(P, ang, r0):
    w = P["wf"] / 2
    xe = math.sqrt(max(P["rr"] ** 2 - w ** 2, 0.0))   # торец «домиком»: углы на средней линии кольца
    return rot(np.array([[r0, -w], [xe, -w], [P["rr"] + P["wr"] / 4, 0.0], [xe, w], [r0, w]]), ang)


def shapes(P):
    r = P["rot"]
    top = [leaf(P, P["Lx"], P["Wx"], r), leaf(P, P["Ly"], P["Wy"], r + 90), arc(P, 90, 363, r), feed(P, r, 0)]
    bot = [leaf(P, P["Lx"], P["Wx"], r + 180), leaf(P, P["Ly"], P["Wy"], r + 270), arc(P, 270, 543, r),
           feed(P, r + 180, P["rd"] + 0.1)]
    return top, bot


def draw(P, fn, title=""):
    top, bot = shapes(P)
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.5))
    for a, sh, nm, col in ((ax[0], top, "Верхний слой (жила)", "#c8902a"), (ax[1], bot, "Нижний слой (оплётка)", "#2a6ec8")):
        Lb = P["Lb"] / 2
        a.add_patch(plt.Rectangle((-Lb, -Lb), 2 * Lb, 2 * Lb, fc="#cfe3c0", ec="k"))
        for s in sh:
            a.fill(s[:, 0], s[:, 1], fc=col, ec="k", lw=0.5)
        for s in (top if a is ax[1] else bot):
            a.plot(np.r_[s[:, 0], s[0, 0]], np.r_[s[:, 1], s[0, 1]], "k:", lw=0.4)
        a.add_patch(plt.Circle((0, 0), P["ro"], fc="none", ec="r"))
        a.set_aspect("equal"); a.set_title(nm); a.set_xlim(-Lb - 2, Lb + 2); a.set_ylim(-Lb - 2, Lb + 2)
        a.set_xlabel("x, мм"); a.set_ylabel("y, мм"); a.grid(alpha=0.3)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(fn, dpi=110)


if __name__ == "__main__":
    P = json.load(open(sys.argv[1]))
    draw(P, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
