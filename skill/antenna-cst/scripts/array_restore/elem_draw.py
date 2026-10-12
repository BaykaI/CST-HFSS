# -*- coding: utf-8 -*-
"""Картинки-сечения элементов glass/boob C,S,L по параметрам dump/params.json (извлечены из STEP).
Сечения строятся по точной функции принадлежности тела (стенки, дно, гнездо, отверстия, конус, паз-спираль).
Выход: elem_C.png, elem_S.png, elem_L.png, elem_overview.png. Запуск: python -I elem_draw.py"""
import os
import sys
import json
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "dump", "params.json"), encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "hatch.linewidth": 0.5})


def f(v, n=2):
    s = ("%." + str(n) + "f") % v
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return s.replace(".", ",")


def helix_dist(p, x, y, z):
    h = p["helix"]
    R, z0, pitch, N = h["R_axis"], h["z_start"], h["pitch"], h["turns"]
    ph0 = math.radians(h["phi_start_deg"])
    k = pitch / (2 * math.pi)
    T = 2 * math.pi * N
    php = np.arctan2(y, x)
    base = np.mod(php - ph0, 2 * math.pi)
    best_d = np.full(x.shape, np.inf)
    best_t = np.zeros(x.shape)
    for m in range(-1, int(N) + 2):
        t = base + 2 * math.pi * m
        for _ in range(4):  # Ньютон: (H-P).H' = 0
            c, s = np.cos(ph0 + t), np.sin(ph0 + t)
            hx, hy, hz = R * c, R * s, z0 + k * t
            dx, dy, dz = hx - x, hy - y, hz - z
            d1 = (-R * s, R * c, k)
            fv = dx * d1[0] + dy * d1[1] + dz * d1[2]
            fp = R * R + k * k + dx * (-R * c) + dy * (-R * s)
            t = t - fv / fp
        c, s = np.cos(ph0 + t), np.sin(ph0 + t)
        d = np.sqrt((R * c - x) ** 2 + (R * s - y) ** 2 + (z0 + k * t - z) ** 2)
        ok = (t >= 0) & (t <= T)
        d = np.where(ok, d, np.inf)
        sel = d < best_d
        best_d = np.where(sel, d, best_d)
        best_t = np.where(sel, t, best_t)
    return best_d


def inside(p, x, y, z, kind):
    R, H = p["R_out"], p["H"]
    r = np.hypot(x, y)
    sol = (r <= R) & (z >= 0) & (z <= H)
    if kind == "glass":
        sol &= ~((r < p["R_in"]) & (z > 5.0))
    q = p["pocket"]
    sol &= ~((x >= q["x0"]) & (x <= q["x1"]) & (y >= q["y0"]) & (y <= q["y1"]) & (z < q["z1"]))
    for hh in p["holes"]:
        sol &= ~((np.hypot(x - hh["x"], y - hh["y"]) < hh["R"]) & (z < hh["z1"]))
    c = p["cone"]
    rc = c["R_top"] + (c["z_top"] - z) * math.tan(math.radians(c["half_angle"]))
    sol &= ~((np.hypot(x - c["x"], y - c["y"]) < rc) & (z <= c["z_top"]) & (z >= 0))
    h = p["helix"]
    near = sol & (np.abs(r - R) < h["r_groove"] + 0.05)
    if near.any():
        d = np.full(x.shape, np.inf)
        d[near] = helix_dist(p, x[near], y[near], z[near])
        sol &= ~(d < h["r_groove"])
    return sol


def draw_field(ax, X, Y, M, hatch="////", fc="#d9d9d9"):
    ax.contourf(X, Y, M.astype(float), levels=[0.5, 1.5], colors=[fc], hatches=[hatch])
    ax.contour(X, Y, M.astype(float), levels=[0.5], colors="k", linewidths=0.8)


def dim_h(ax, x0, x1, y, txt, off=0.0, fs=8):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2 + off, y, txt, ha="center", va="bottom", fontsize=fs)


def dim_v(ax, x, y0, y1, txt, fs=8, side="left"):
    ax.annotate("", xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(x + (-0.6 if side == "left" else 0.6), (y0 + y1) / 2, txt, ha="right" if side == "left" else "left",
            va="center", fontsize=fs, rotation=90)


def section_xz(p, kind, step):
    R, H = p["R_out"], p["H"]
    xs = np.arange(-R - 1.5, R + 1.5, step)
    zs = np.arange(-1.0, H + 1.5, step)
    X, Z = np.meshgrid(xs, zs)
    M = inside(p, X, np.zeros_like(X), Z, kind)
    return X, Z, M


def section_xy(p, kind, zcut, step):
    R = p["R_out"]
    xs = np.arange(-R - 1.5, R + 1.5, step)
    X, Y = np.meshgrid(xs, xs)
    M = inside(p, X, Y, np.full_like(X, zcut), kind)
    return X, Y, M


def wire_marks(ax, p):
    """Предполагаемый провод в пазу (сечение плоскостью y=0): эллипсы ~ r_g x r_g/cos(alpha)."""
    h = p["helix"]
    R, z0, pitch, N, rg = h["R_axis"], h["z_start"], h["pitch"], int(h["turns"]), h["r_groove"]
    ca = math.cos(math.radians(h["pitch_angle_deg"]))
    pts = [(-R, z0 + k * pitch) for k in range(1, N)] + [(R, z0 + (k + 0.5) * pitch) for k in range(N)]
    for (x, z) in pts:
        e = matplotlib.patches.Ellipse((x, z), 2 * rg * 0.98, 2 * rg / ca * 0.98, fc="#d9822b", ec="#8a4b10", lw=0.5, alpha=0.9)
        ax.add_patch(e)
    # вертикальный вывод к основанию (через конус) — предположение
    ax.add_patch(Rectangle((-R - rg * 0.98, -1.0), 2 * rg * 0.98, z0 + 1.0, fc="#d9822b", ec="#8a4b10", lw=0.5, alpha=0.6))


def side_view(ax, p):
    R, H = p["R_out"], p["H"]
    h = p["helix"]
    z0, pitch, N, rg = h["z_start"], h["pitch"], h["turns"], h["r_groove"]
    ph0 = math.radians(h["phi_start_deg"])
    ax.add_patch(Rectangle((-R, 0), 2 * R, H, fc="#eeeeee", ec="k", lw=0.8))
    t = np.linspace(0, 2 * math.pi * N, 2000)
    xh = R * np.cos(ph0 + t)
    yh = R * np.sin(ph0 + t)
    zh = z0 + pitch * t / (2 * math.pi)
    vis = yh < 0  # наблюдатель со стороны -y
    ca = math.cos(math.radians(h["pitch_angle_deg"]))
    for sgn in (-1, 1):
        zz = zh + sgn * rg / ca
        ax.plot(np.where(vis, xh, np.nan), np.where(vis, zz, np.nan), "k", lw=0.6)
        ax.plot(np.where(~vis, xh, np.nan), np.where(~vis, zh + sgn * rg / ca, np.nan), color="0.5", lw=0.5, ls="--")
    ax.plot(np.where(vis, xh, np.nan), np.where(vis, zh, np.nan), color="#d9822b", lw=1.6)
    ax.plot([-R, -R], [-1, z0], color="#d9822b", lw=1.6)
    ax.plot([-R - 3, R + 3], [0, 0], color="k", lw=1.2)
    ax.plot(-R, z0, "o", ms=3, color="r")
    ax.text(-R - 0.8, z0 + 0.3, "начало\nвитка", ha="right", va="bottom", fontsize=7, color="r")
    # размеры
    dim_h(ax, -R, R, H + 0.06 * H, "Ø" + f(2 * R) + " (ось провода)")
    dim_v(ax, R + 0.22 * R + 2, 0, H, f(H), side="right")
    zA = z0 + 0.5 * pitch
    dim_v(ax, R + 0.10 * R + 1, zA, zA + pitch, "шаг " + f(pitch), side="right")
    dim_v(ax, -R - 0.22 * R - 2, 0, z0, f(z0), side="left")
    dim_v(ax, -R - 0.22 * R - 2, h["z_end"], H, f(H - h["z_end"]), side="left")
    ax.text(0, -0.10 * H, "N = %s витка, α = %s°, правая навивка" % (f(N, 1), f(h["pitch_angle_deg"], 2)),
            ha="center", va="top", fontsize=8)


def make(band):
    pg, pb = P["glass_" + band], P["boob_" + band]
    R, H = pg["R_out"], pg["H"]
    h = pg["helix"]
    step = {"C": 0.02, "S": 0.04, "L": 0.05}[band]
    fig, axs = plt.subplots(1, 4, figsize=(17, 7.2), gridspec_kw={"width_ratios": [1.15, 1, 1, 1.15]})
    # (а) сечение Б-Б z=1
    ax = axs[0]
    X, Y, M = section_xy(pg, "glass", 1.0, step)
    draw_field(ax, X, Y, M)
    ax.add_patch(Circle((0, 0), h["R_axis"], fill=False, ls="-.", lw=0.6, color="#d9822b"))
    if pg["R_in"]:
        ax.add_patch(Circle((0, 0), pg["R_in"], fill=False, ls="--", lw=0.6, color="0.4"))
    q = pg["pocket"]
    ax.text(q["cx"], q["cy"], "гнездо\n%s×%s\nглуб. 5" % (f(q["a"]), f(q["b"])), ha="center", va="center", fontsize=7)
    for hh in pg["holes"]:
        ax.text(hh["x"], hh["y"] + hh["R"] + 0.04 * R, "Ø" + f(2 * hh["R"]), ha="center", va="bottom", fontsize=7)
    c = pg["cone"]
    ax.annotate("конус-заход Ø%s→Ø%s\n(z 0…2), вывод провода" % (f(2 * c["R_bot"]), f(2 * c["R_top"])),
                xy=(c["x"], c["y"]), xytext=(-R * 0.55, -R * 1.25), fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.add_patch(FancyArrowPatch((-R * 0.80, -R * 0.35), (-R * 0.35, -R * 0.80), connectionstyle="arc3,rad=0.35",
                                 arrowstyle="->", mutation_scale=10, color="#d9822b", lw=1.0))
    ax.text(-R * 0.45, -R * 0.45, "подъём\nвитка", fontsize=7, color="#a05a10", ha="center", va="center")
    ax.plot([-R * 1.15, R * 1.15], [0, 0], "k-.", lw=0.4)
    ax.text(R * 1.12, 0.6, "А", fontsize=10, ha="right")
    ax.text(-R * 1.12, 0.6, "А", fontsize=10, ha="left")
    ax.set_title("Б-Б (z = 1 мм, вид сверху), glass/boob одинаково", fontsize=9)
    ax.set_xlim(-R * 1.3, R * 1.3)
    ax.set_ylim(-R * 1.4, R * 1.3)
    # (б) А-А glass
    for ax, pp, kind, ttl in ((axs[1], pg, "glass", "А-А glass (полый, «стакан»)"),
                              (axs[2], pb, "boob", "А-А boob (сплошной)")):
        X, Z, M = section_xz(pp, kind, step)
        draw_field(ax, X, Z, M)
        ax.plot([-R * 1.6, R * 1.6], [0, 0], color="0.3", lw=1.0)
        ax.set_title(ttl, fontsize=9)
        ax.set_xlim(-R * 1.6, R * 1.6)
        ax.set_ylim(-0.15 * H, H * 1.12)
        dim_h(ax, -R, R, H + 0.04 * H, "Ø" + f(2 * R))
        if kind == "glass":
            wire_marks(ax, pp)
            dim_h(ax, -pp["R_in"], pp["R_in"], H * 0.80, "Ø" + f(2 * pp["R_in"]))
            ax.text(0, 5 + 0.02 * H, "дно 5", ha="center", va="bottom", fontsize=7)
            ax.text(0, H * 0.55, "стенка %s\n(без паза)" % f(R - pp["R_in"], 3), ha="center", fontsize=7)
            ax.text(0, -0.08 * H, "оранжевое — провод Ø%s (предположение)" % f(2 * h["r_groove"]), ha="center",
                    fontsize=7, color="#a05a10")
        else:
            ax.text(0, -0.08 * H, "паз R%s, глубина %s" % (f(h["r_groove"]), f(h["r_groove"])), ha="center", fontsize=7)
        dim_v(ax, -R * 1.35, 0, H, f(H))
        dim_v(ax, R * 1.30, 0, 5, "5", side="right")
    # (г) вид сбоку
    ax = axs[3]
    side_view(ax, pg)
    ax.set_xlim(-R * 1.65, R * 1.75)
    ax.set_ylim(-0.18 * H, H * 1.15)
    ax.set_title("Вид сбоку (с −y): спираль паза", fontsize=9)
    for ax in axs:
        ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.15)
    fig.suptitle("Элемент %s (файлы glass/boob_%s): каркас спиральной антенны — разбор STEP, размеры, мм" %
                 (band, "С" if band == "C" else band), fontsize=11)
    fig.tight_layout()
    out = os.path.join(HERE, "elem_%s.png" % band)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("->", out)


def overview():
    fig, ax = plt.subplots(figsize=(14, 6.5))
    x0 = 0
    for band in ("C", "S", "L"):
        p = P["glass_" + band]
        R, H = p["R_out"], p["H"]
        h = p["helix"]
        step = {"C": 0.05, "S": 0.08, "L": 0.1}[band]
        X, Z, M = section_xz(p, "glass", step)
        draw_field(ax, X + x0 + R, Z, M)
        Cc = 2 * math.pi * h["R_axis"]
        f1 = 299.792458 / Cc
        ax.text(x0 + R, H + 4, "%s: Ø%s×%s\nN=%s, шаг %s, α=%s°\nC=πD=%s мм → f(C=λ)=%s ГГц" %
                (band, f(2 * R), f(H), f(h["turns"], 0), f(h["pitch"]), f(h["pitch_angle_deg"], 1), f(Cc, 1), f(f1, 2)),
                ha="center", va="bottom", fontsize=8)
        x0 += 2 * R + 25
    ax.plot([-5, x0 - 20], [0, 0], color="0.3", lw=1)
    ax.set_aspect("equal")
    ax.set_ylim(-5, 125)
    ax.set_title("Каркасы glass C/S/L в одном масштабе (сечение по плоскости начала витка y=0), мм", fontsize=10)
    ax.grid(alpha=0.15)
    fig.tight_layout()
    out = os.path.join(HERE, "elem_overview.png")
    fig.savefig(out, dpi=140)
    plt.close(fig)
    print("->", out)


if __name__ == "__main__":
    which = sys.argv[1:] or ["C", "S", "L", "ov"]
    for b in which:
        if b == "ov":
            overview()
        else:
            make(b)
