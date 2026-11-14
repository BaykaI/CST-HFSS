# -*- coding: utf-8 -*-
"""Общее для пакетов «Антенны в продакшн» этой работы (ФАР Ku 14,3 ГГц на стержнях с ферритовыми ФВ).
Чертежи 03 — по ЕСКД: draw_rodarr / draw_ps_dual / draw_rad / draw_arrays (рамка и основная надпись — eskd.py из
C:\\WORK\\gostlib или ESKD_LIB), сечения — по групповым STL пакета (01_STEP_STL). DXF 1-1 — по STL из WORK, как раньше.
Пути: RODARR_ROOT (проекты CST), RODARR_LIB (библиотека «Антенны в продакшн») — переменные окружения."""
import glob
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import drawlib as dl  # noqa: E402
import pkglib as pl  # noqa: E402
import stlio  # noqa: E402
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

ROOT = Path(os.environ.get("RODARR_ROOT", r"C:\Users\koste\HFSS\CST_Ku_rod_array"))      # проекты CST (ПК koste)
WORK = ROOT / "pkg" / "work"
RES = ROOT / "results"
LIB = Path(os.environ.get("RODARR_LIB", r"C:\Users\Константин\Desktop\Антенны в продакшн"))   # библиотека пакетов
BAND = (13.6, 15.0)          # 14,3 ГГц ± 5 % (13,585–15,015)
ru = lambda s: s.replace(".", ",")


def fm(x, nd=2):
    t = "%.*f" % (nd, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    return ru(t)


COMMA = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))


def axfmt(a):
    a.xaxis.set_major_formatter(COMMA)
    a.yaxis.set_major_formatter(COMMA)


# ------------------------------------------------------------------ пакет
class Pkg:
    def __init__(self, name):
        self.name = name
        self.root = _libpath.pkg_dir(name, LIB)
        shutil.rmtree(self.root, ignore_errors=True)
        self.d = {k: self.root / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}
        for d in self.d.values():
            d.mkdir(parents=True)
        self.log = []

    def readme(self, sub, text):
        (self.d[sub] / "README.txt").write_text(text.strip() + "\n", encoding="utf-8")

    def passport(self, text):
        (self.root / "ПАСПОРТ.txt").write_text(text.strip() + "\n", encoding="utf-8")

    # ---- 01: STEP по группам + STL (группа -> один STL)
    def step_stl(self, tag, names, stl=True):
        src = WORK / (tag + "_exp")
        for g, nm in names.items():
            f = src / (g + ".stp")
            if g == "assembly":
                shutil.copy2(src / "assembly.stp", self.d["01_STEP_STL"] / (nm + ".stp"))
                continue
            if not f.exists():
                self.log.append("нет STEP группы " + g)
                continue
            shutil.copy2(f, self.d["01_STEP_STL"] / (nm + ".stp"))
            parts = sorted(src.glob(g + "_*.stl"))
            if stl and parts:
                tri = np.concatenate([stlio.read_stl(p) for p in parts])
                stlio.write_stl_mm(tri, self.d["01_STEP_STL"] / (nm + ".stl"), "STL mm " + g)

    # ---- 02: проект CST (с результатами) + макрос 2024
    def cst(self, src_cst, name, info_tag, title_lines, extra=()):
        src_cst = Path(src_cst)
        rp_copy(src_cst, self.d["02_CST"], name)
        for e in extra:
            rp_copy(Path(e[0]), self.d["02_CST"], e[1])
        info = json.load(open(WORK / (info_tag + "_exp") / "info.json", encoding="utf-8"))
        pars = [(k, v["expr"]) for k, v in sorted(info["params"].items())]
        n = pl.make_bas(src_cst.with_suffix(""), self.d["02_CST"] / (name + "_CST2024.bas"), pars, title_lines)
        return n

    def img(self, tag, pairs):
        for src, dst in pairs:
            p = WORK / (tag + "_exp") / src
            if p.exists():
                shutil.copy2(p, self.d["04_Характеристики"] / dst)

    def check_save(self, S, pdf, png):
        bad = S.check()
        self.log.append("%s: %s" % (Path(png).name, "наездов нет" if not bad else "; ".join(bad[:8])))
        S.save(pdf, png)
        return bad


def rp_copy(src_cst, dst_dir, name):
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_cst, dst_dir / (name + ".cst"))
    sd = src_cst.with_suffix("")
    if sd.exists():
        shutil.copytree(sd, dst_dir / name, ignore=shutil.ignore_patterns("*.lok", "ModelCache", "*.bak*", "Hex*", "*.dmp",
                                                                          "Temp", "*_exp", "*.stp", "*.stl", "*.hlg"))


# ------------------------------------------------------------------ сечения по STL
def load_tris(tag, group):
    parts = sorted((WORK / (tag + "_exp")).glob(group + "_*.stl"))
    return [stlio.read_stl(p) for p in parts]


def loops(tri, axis, value, uv):
    """Сечение одного тела плоскостью coord[axis] = value -> замкнутые контуры в осях uv (индексы)."""
    segs = pl.slice_tri(tri, axis, value)
    if not segs:
        return []
    pts = []

    def key(p, tol=2e-3):
        u, v = float(p[uv[0]]), float(p[uv[1]])
        for q in pts:
            if abs(q[0] - u) < tol and abs(q[1] - v) < tol:
                return q
        pts.append((u, v))
        return pts[-1]
    adj = {}
    for s in segs:
        a, b = key(s[0]), key(s[1])
        if a == b:
            continue
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    used, out = set(), []
    for st in list(adj):
        for nb in adj[st]:
            e = frozenset((st, nb))
            if e in used:
                continue
            lp, prev, cur = [st], st, nb
            used.add(e)
            while cur != st:
                lp.append(cur)
                nxt = [q for q in adj[cur] if frozenset((cur, q)) not in used]
                if not nxt:
                    break
                used.add(frozenset((cur, nxt[0])))
                prev, cur = cur, nxt[0]
            if len(lp) > 2:
                out.append(simplify(np.array(lp)))
    return out


def simplify(P, tol=1e-3):
    """Убрать точки на прямых (STL дробит грани)."""
    keep = []
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) > tol * max(np.linalg.norm(c - a), 1e-9):
            keep.append(b)
    return np.array(keep) if len(keep) > 2 else P


def section(tag, group, axis, value, uv):
    out = []
    for t in load_tris(tag, group):
        out += loops(t, axis, value, uv)
    return out


def clip_u(L, u0, u1):
    """Сазерленд-Ходжмен по полосе u0 <= u <= u1."""
    P = [tuple(p) for p in L]
    for c, keep in ((u0, lambda p: p[0] >= u0 - 1e-9), (u1, lambda p: p[0] <= u1 + 1e-9)):
        out = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            ia, ib = keep(a), keep(b)
            if ia != ib:
                t = (c - a[0]) / (b[0] - a[0])
                out.append((c, a[1] + t * (b[1] - a[1])))
            if ib:
                out.append(b)
        P = out
        if len(P) < 3:
            return None
    return np.array(P)


class View:
    """Вид на листе: (u, v) модели -> (X0 + k*u, Y0 + k*v)."""

    def __init__(self, S, X0, Y0, k):
        self.S, self.X0, self.Y0, self.k = S, X0, Y0, k

    def P(self, u, v):
        return (self.X0 + self.k * u, self.Y0 + self.k * v)

    def draw(self, lps, hatch=None, lw=dl.LW_MAIN, fill=None, clip=None, clipv=None):
        """clip=(u0, u1): обрезать контуры по u (обрыв вида), кромки обрыва - тонкой линией."""
        if clip:
            lps = [c for c in (clip_u(L, *clip) for L in lps) if c is not None]
        if clipv:
            lps = [c[:, ::-1] for c in (clip_u(L[:, ::-1], *clipv) for L in lps) if c is not None]
        if not lps:
            return
        verts, codes = [], []
        for L in lps:
            pts = [self.P(*p) for p in L]
            verts += pts + [pts[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
            for (p, q), (pm, qm) in zip(zip(pts, pts[1:] + [pts[0]]), zip(L, list(L[1:]) + [L[0]])):
                brk = (clip and any(abs(pm[0] - c) < 1e-6 and abs(qm[0] - c) < 1e-6 for c in clip)) or                       (clipv and any(abs(pm[1] - c) < 1e-6 and abs(qm[1] - c) < 1e-6 for c in clipv))
                if brk:
                    self.S.line(p, q, dl.LW_THIN, ls=(0, (6, 2)), track=False)
                else:
                    self.S.line(p, q, lw)
        if hatch or fill:
            self.S.ax.add_patch(PathPatch(MPath(verts, codes), fc=fill or "none", ec="k" if hatch else "none", hatch=hatch,
                                          lw=0, fill=bool(fill)))

    def box(self, u0, u1, v0, v1, lw=dl.LW_MAIN, ls="-"):
        pts = [self.P(u0, v0), self.P(u1, v0), self.P(u1, v1), self.P(u0, v1)]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            self.S.line(p, q, lw, ls=ls)

    def dim(self, a, b, off, s, orient="h", **kw):
        self.S.dim(self.P(*a), self.P(*b), off, s, orient, **kw)

    def center(self, a, b):
        self.S.center(self.P(*a), self.P(*b))


# ------------------------------------------------------------------ графики
def vswr(s):
    g = np.minimum(np.abs(s), 0.999)
    return (1 + g) / (1 - g)


def minima(f, v, band=BAND, merge=0.12):
    """Минимумы КСВН на сглаженной кривой, близкие (< merge ГГц) объединяются."""
    w = max(3, int(len(f) * 0.006) | 1)
    vs = np.convolve(v, np.ones(w) / w, mode="same")
    idx = [i for i in range(w, len(f) - w) if vs[i] < vs[i - 1] and vs[i] <= vs[i + 1]]
    out = []
    for i in idx:
        if out and f[i] - f[out[-1]] < merge:
            if vs[i] < vs[out[-1]]:
                out[-1] = i
            continue
        out.append(i)
    return [(f[i], v[i]) for i in out]


def plot_vswr(curves, out, title, spec=1.25, ylim=None, band=BAND, label_min=True, legend_loc="upper left", fs=None):
    """curves: [(f, v, label, color, lw)]. Полоса затенена, минимумы основной (первой) кривой подписаны."""
    fig, a = plt.subplots(figsize=fs or (10.5, 5))
    a.axvspan(*band, color="#e8e8e8", lw=0, zorder=0)
    for f, v, lab, c, lw in curves:
        a.plot(f, v, color=c, lw=lw, label=lab)
    if spec:
        a.axhline(spec, color="#c0392b", ls="--", lw=1.1, label=ru("КСВН %g" % spec))
    f0, v0 = curves[0][0], curves[0][1]
    if label_min:
        for fx, vx in minima(f0, v0):
            if band[0] <= fx <= band[1]:
                a.plot([fx], [vx], "v", color=curves[0][3], ms=6)
                a.annotate(ru("%.2f" % fx), (fx, vx), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8,
                           color=curves[0][3])
    a.set_xlim(min(c[0].min() for c in curves), max(c[0].max() for c in curves))
    top = ylim or max(1.6, min(3.0, max(float(np.max(c[1][(c[0] >= band[0]) & (c[0] <= band[1])])) for c in curves) + 0.15))
    a.set_ylim(1, top)
    a.text(sum(band) / 2, top - 0.01 * (top - 1), ru("рабочая полоса %g–%g ГГц" % band), ha="center", va="top", fontsize=9,
           color="#555")
    a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц")
    a.set_ylabel("КСВН")
    a.set_title(title, fontsize=11)
    axfmt(a)
    a.legend(loc=legend_loc, fontsize=8.5, frameon=False)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def load_ps(files):
    """Данные ФВ {m: {f, s11, s21}} -> (m отсорт., f, S11[m,f], S21[m,f])."""
    D = {}
    for fn in files:
        for k, v in json.load(open(RES / fn)).items():
            if isinstance(v, dict) and "s21" in v:
                D[float(k)] = v
    m = np.array(sorted(D))
    f = np.array(D[m[0]]["f"])
    s11 = np.array([[complex(*z) for z in D[x]["s11"]] for x in m])
    s21 = np.array([[complex(*z) for z in D[x]["s21"]] for x in m])
    return m, f, s11, s21
