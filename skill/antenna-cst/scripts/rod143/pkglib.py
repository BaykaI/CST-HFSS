# -*- coding: utf-8 -*-
"""Общее для архивов стержневых антенн: сечения STL, графики, макрос CST 2024, чтение результатов."""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ru = lambda s: s.replace(".", ",")


def slice_tri(tri, axis, value):
    """Сечение треугольной сетки плоскостью coord[axis] = value -> список отрезков (каждый 2x3)."""
    d = tri[:, :, axis] - value
    segs = []
    for t, s in zip(tri, d):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (s[i] > 0) != (s[j] > 0):
                u = s[i] / (s[i] - s[j])
                pts.append(t[i] + u * (t[j] - t[i]))
        if len(pts) == 2:
            segs.append(np.array(pts))
    return segs


def vswr(s11):
    g = np.abs(s11)
    return (1 + g) / (1 - np.minimum(g, 0.999))


def plot_vswr(f, v, band, out, title, extra=()):
    fig, a = plt.subplots(figsize=(10, 4.8))
    a.axvspan(*band, color="#e6e6e6", lw=0)
    for (fx, vx, lab, st) in extra:
        a.plot(fx, vx, st, label=lab, color="#c0392b", lw=1.6, ms=6)
    sel = (f >= band[0]) & (f <= band[1])
    a.plot(f, v, lw=2.2, color="#1f5fbf", label=ru("расчёт CST: макс. в полосе %.2f" % v[sel].max()))
    a.axhline(1.2, color="#7f8c8d", ls="--", lw=1.0, label="КСВН 1,2")
    a.set_xlim(f.min(), f.max()); a.set_ylim(1, max(1.6, min(3.0, float(v.max()) + 0.05))); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.text(sum(band) / 2, a.get_ylim()[1] * 0.985, ru("рабочая полоса %g–%g ГГц" % band), ha="center", va="top", fontsize=9, color="#555")
    a.legend(loc="upper left", fontsize=9, frameon=False)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


def plot_polar(R, ff, out, title, cuts=((90, "E-плоскость (yz)"), (0, "H-плоскость (xz)"))):
    th = np.array(R["th"], float)
    cols = ["#1f5fbf", "#16a085", "#2e9e5b", "#e67e22", "#c0392b"]
    fig = plt.figure(figsize=(13, 7.2))
    for k, (ph, name) in enumerate(cuts):
        ax = fig.add_subplot(1, 2, k + 1, projection="polar")
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        for fr, col in zip(ff, cols):
            gg = np.array(R["p%s_%d" % (("%g" % fr).replace(".", "_"), ph)])
            ang = np.r_[-th[::-1], th[1:]]; val = np.r_[gg[::-1], gg[1:]]
            ax.plot(np.radians(ang), np.clip(val, -25, 25), lw=1.6, color=col, label=ru("%g ГГц: %.1f дБи" % (fr, gg[0])))
        top = 5 * np.ceil((max(np.array(R["p%s_%d" % (("%g" % f).replace(".", "_"), ph)])[0] for f in ff) + 1) / 5)
        ax.set_ylim(-25, top); ax.set_yticks([-20, -10, 0, 10]); ax.set_yticklabels(["−20", "−10", "0", "10 дБи"], fontsize=8)
        ax.set_rlabel_position(100); ax.tick_params(labelsize=8)
        ax.set_title(name, fontsize=11, pad=14)
    fig.suptitle(title, fontsize=11)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, [x.split(":")[0] for x in l], loc="lower center", ncol=len(l), fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(out, dpi=120); plt.close(fig)


def plot_cart(R, f0, out, title, cuts=((90, "E-плоскость (yz)"), (0, "H-плоскость (xz)"))):
    th = np.array(R["th"], float)
    fig, a = plt.subplots(figsize=(10, 4.8))
    for (ph, name), col in zip(cuts, ("#1f5fbf", "#c0392b")):
        gg = np.array(R["p%s_%d" % (("%g" % f0).replace(".", "_"), ph)])
        a.plot(np.r_[-th[::-1], th[1:]], np.r_[gg[::-1], gg[1:]] - gg[0], lw=1.8, color=col, label=name)
    a.axhline(-3, color="#7f8c8d", ls=":", lw=1); a.axhline(-20, color="#7f8c8d", ls="--", lw=1)
    a.set_xlim(-180, 180); a.set_ylim(-40, 1); a.set_xticks(range(-180, 181, 30)); a.grid(alpha=0.3)
    a.set_xlabel("Угол от оси антенны θ, град"); a.set_ylabel("Нормированная ДН, дБ")
    a.set_title(title, fontsize=11); a.legend(loc="upper right", fontsize=9, frameon=False)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


def plot_gain(m, ff, out, title):
    G = [m["G%g" % f] for f in ff]
    er = [m["eff"]["%g" % f][0] * 100 for f in ff]
    fig, a = plt.subplots(figsize=(10, 4.4))
    a.plot(ff, G, "o-", lw=2, color="#1f5fbf", label="реализованное усиление по оси, дБи")
    for x, y in zip(ff, G):
        a.annotate(ru("%.1f" % y), (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("Усиление, дБи"); a.grid(alpha=0.3)
    a.set_ylim(min(G) - 3, max(G) + 2)
    b = a.twinx(); b.plot(ff, er, "s--", color="#2e9e5b", lw=1.6, label="излучательный КПД, %"); b.set_ylabel("КПД, %"); b.set_ylim(50, 100)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = b.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, loc="lower center", fontsize=9, frameon=False)
    a.set_title(title, fontsize=11)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


def q(s):
    return '"' + s.replace('"', '""') + '"'


def make_bas(prj_dir, out_bas, params, title_lines, skip=("distributed computing",)):
    """Макрос для CST 2024 из ModelHistory.json проекта (скрытые пункты пропускаются)."""
    H = json.load(open(Path(prj_dir) / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    L = ["' " + t for t in title_lines] + ["Option Explicit", "", "Sub Main()", "  Dim s As String"]
    for k, v in params:
        L.append("  StoreParameter %s, %s" % (q(k), q(v)))
    n = 0
    for it in H:
        cap, code = it["caption"], it["code"]
        code = code if isinstance(code, list) else code.split("\n")
        if it.get("hidden") or any(x in cap for x in skip) or "(for backward compatibility)" in cap:
            continue
        L.append('  s = ""')
        L += ["  s = s & " + q(ln) + " & vbLf" for ln in code]
        L.append("  AddToHistory " + q(cap) + ", s")
        n += 1
    L += ["  Plot.ZoomToStructure", "End Sub"]
    txt = "\r\n".join(L) + "\r\n"
    Path(out_bas).write_text(txt, encoding="cp1251")          # VBA CST — cp1251 (кириллица в истории допустима)
    return n


def outline(segs, a, b):
    """Отрезки сечения -> список (2x2) в координатах (a, b) для чертежа."""
    return [np.array([[s[0][a], s[0][b]], [s[1][a], s[1][b]]]) for s in segs]
