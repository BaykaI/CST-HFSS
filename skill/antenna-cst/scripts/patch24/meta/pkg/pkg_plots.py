# -*- coding: utf-8 -*-
r"""Графики пакета набора метаповерхностей (МП) к изготовленному патчу 2,45 ГГц с правой КП.

  pkg_plots.py <kit.json> <папка вывода> [--chars характеристики.json] [--log журнал.txt] [--draft]

Числа на графиках (полосы, минимумы, максимумы КЭ, КУ, КНД, 2θ0,5р, выводы) берутся только из словаря характеристик
pkg_mpdata: из файла --chars, если он построен по тем же данным, иначе тот же расчёт в памяти (тогда файл --chars
записывается). Кривые рисуются по данным расчёта (data.npz, metrics.json, cuts.npz). Для каждой МП против патча
без МП, PNG 170 dpi:
  <МП>_1_K_стU.png   K_стU в общем окне набора (сверху шкала f/f0), рабочая полоса закрашена, минимумы подписаны,
                     под графиком таблица: полосы по одному правилу, минимумы всего диапазона расчёта;
  <МП>_2_КЭ.png      КЭ на оси и худший в конусе 45°, порог 0,7, максимумы подписаны, таблица;
  <МП>_3_КУ_КНД.png  КУ G_R и КНД D_R правой КП в зените, у поляризационной МП ещё КУ по обеим поляризациям;
  <МП>_4_ДН.png      ДН на опорных частотах МП, сечения φ = 0° и 90°, декартовы оси θ от -180 до 180°, нормировка
                     к максимуму правой КП, левая КП (кросс) в той же нормировке, линия -3 дБ, ширина 2θ0,5р
                     подписана; сечение полное по cuts.npz, без него область |θ| > 90° заштрихована;
  <МП>_5_ДН_линейный_базис.png   у поляризационной МП: проекции на ось поляризации и поперёк (Людвиг-3);
  Сводный_лист_МП.png  A3: все МП рядом (вид сверху, вывод, ключевые числа, K_стU, КЭ, КУ, ДН).
Код выхода 0; 2 при ошибках сборки набора (тогда файлы не пишутся, с --draft пишутся), тире в подписях или наездах
подписей делений осей (проверка tick_overlaps на каждом листе). Подписи концов кривых КУ ставятся все или никакие.
У МП из двух или трёх плат на сводном листе все платы рядом (снизу вверх), описание каждой в столбце. Высота
сводного листа растёт с объёмом текста столбцов (не меньше A3), строки графиков не сжимаются.
Служебные сведения (теги прогонов, пути, источник чисел) только в журнале --log, на графиках их нет."""
import sys

sys.dont_write_bytecode = True
from pathlib import Path  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.backends.backend_agg import RendererAgg  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Patch, Polygon, Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pkg_mpdata as D  # noqa: E402

DPI = 170
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, AXIS, BANDC = "#e1e0d9", "#b9b7ad", "#ecebe5"
WARN = "#c62828"
GOODC = {"есть": "#1b7f4d", "слабо": "#a86b00", "нет": "#c62828"}
BASEC = D.BASE_COLOR
KSTU = r"$K_{\mathrm{ст}U}$"
W05 = r"$2\theta_{0{,}5\mathrm{р}}$"
DASH = (0, (4.5, 2.2))
DOT = (0, (1.2, 2.0))
FIG_W = 10.0

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.titlesize": 10, "axes.labelsize": 9.5,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "xtick.color": AXIS, "ytick.color": AXIS, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "grid.color": GRID, "grid.linewidth": 0.6,
    "grid.linestyle": "-", "legend.frameon": False, "legend.fontsize": 9, "figure.facecolor": "white",
    "savefig.facecolor": "white", "axes.unicode_minus": True, "hatch.linewidth": 0.6, "hatch.color": "#cfcdc4",
})
fk, fc, fmhz = D.fk, D.fc, D.fmhz


# ------------------------------------------------------------------ оформление
def cfmt(nd=None):
    def f(x, pos=None):
        s = ("%g" % round(x, 6)) if nd is None else ("%.*f" % (nd, x))
        if s.lstrip("-").strip("0.") == "":
            s = s.lstrip("-")
        return s.replace(".", ",").replace("-", "−")
    return FuncFormatter(f)


def style_ax(ax):
    ax.grid(True, which="major")
    ax.set_axisbelow(True)
    ax.tick_params(length=3, width=0.7)


def ff0_label(f0):
    return r"$f/f_0$ ($f_0$ = %s ГГц)" % fc(f0, 2)


def freq_axes(ax, win, f0, top=True, bottom_labels=True, label=True, top_label=True, major=None):
    ax.set_xlim(*win)
    wid = win[1] - win[0]
    major = major or (0.05 if wid <= 0.8 + 1e-9 else 0.1)
    ax.xaxis.set_major_locator(MultipleLocator(major))
    ax.xaxis.set_minor_locator(MultipleLocator(0.01))
    ax.xaxis.set_major_formatter(cfmt(2))
    ax.tick_params(which="minor", length=1.5, width=0.5)
    if bottom_labels and label:
        ax.set_xlabel("Частота f, ГГц")
    if not bottom_labels:
        ax.tick_params(labelbottom=False)
    if top:
        sec = ax.secondary_xaxis("top", functions=(lambda f: np.asarray(f) / f0, lambda r: np.asarray(r) * f0))
        sec.xaxis.set_major_locator(MultipleLocator(0.02 if wid <= 0.8 + 1e-9 else 0.04))
        sec.xaxis.set_major_formatter(cfmt(2))
        sec.tick_params(labelsize=8, length=2.5, width=0.6, color=AXIS, labelcolor=INK2)
        sec.spines["top"].set_color(AXIS)
        if top_label:
            sec.set_xlabel(ff0_label(f0), fontsize=8.5, color=INK2, labelpad=3)
        return sec
    return None


def shade_band(ax, band):
    return ax.axvspan(*band, color=BANDC, lw=0, zorder=0)


def shade_base_band(ax, band):
    return ax.axvspan(*band, facecolor="none", edgecolor="#c9c7bd", hatch="\\\\\\\\", lw=0, zorder=0)


def thr(ax, y, color=MUTED, ls=DOT, lw=0.9):
    """Пороговая (или нулевая) линия: выноски подписей её пересекать могут."""
    ln = ax.axhline(y, color=color, lw=lw, ls=ls, zorder=2)
    ln.set_gid("soft")
    return ln


def head(fig, title, sub, H, x=0.075, warn=None):
    fig.text(x, 1 - 0.14 / H, title, fontsize=13, weight="bold", color=INK, va="top")
    fig.text(x, 1 - 0.46 / H, sub, fontsize=9.2, color=INK2, va="top", linespacing=1.4)
    if warn:
        n = sub.count("\n") + 1
        fig.text(x, 1 - (0.46 + 0.215 * n) / H, warn, fontsize=9.2, color=WARN, va="top", linespacing=1.4)


def mesh_words(c):
    return (c["mesh"] + " сетка") if c["mesh"] != "иная" else "сетка по расчёту"


def calc_text(e):
    """«Расчёт CST Studio Suite 2026 (временная область, мелкая сетка, 2,0-2,9 ГГц): с МП 24.11.2026, без МП
    23.11.2026». Диапазон расчёта у каждого прогона свой, при различии он указан у обоих."""
    a, b = e["ch"]["mp"]["calc"], e["ch"]["base"]["calc"]
    ra, rb = a.get("range_text") or "", b.get("range_text") or ""
    if a["mesh"] == b["mesh"] and ra == rb:
        return "Расчёт CST Studio Suite 2026 (временная область, %s, %s): с МП %s, без МП %s." % (
            mesh_words(a), ra, a["date"], b["date"])
    return "Расчёт CST Studio Suite 2026 (временная область): с МП %s, %s, %s. Без МП %s, %s, %s." % (
        mesh_words(a), ra, a["date"], mesh_words(b), rb, b["date"])


def boards_text(it):
    """«Плата МГТУ.758754.542» или «Платы МГТУ.758754.541 (нижняя) и МГТУ.758754.552 (верхняя)»."""
    bs = it.get("boards") or [it["board"]]
    if len(bs) > 1:
        return "Платы %s" % D.join_and(["%s (%s)" % (b.get("designation") or "-", b["name"]) for b in bs])
    return "Плата %s" % (it["designation"] or "-")


def sub_text(e):
    return "%s. %s" % (boards_text(e["ch"]), calc_text(e))


def warn_text(e):
    errs = e["ch"]["errors"]
    return ("Пробный выпуск, плата не изготавливается: %s." % ". ".join(errs)) if errs else None


# ------------------------------------------------------------------ ширина текста, перенос
_REND = None


def _prop(fs, weight="normal"):
    return FontProperties(family="DejaVu Sans", size=fs, weight=weight)


def text_w_in(s, fs, weight="normal"):
    """Ширина строки в дюймах (по шрифту DejaVu Sans, без фигуры)."""
    global _REND
    if _REND is None:
        _REND = RendererAgg(100, 100, 72)
    return _REND.get_text_width_height_descent(s, _prop(fs, weight), ismath=("$" in s))[0] / 72.0


def wrap_in(text, width_in, fs, weight="normal"):
    """Перенос по словам по реальной ширине строки; явные переводы строк сохраняются."""
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for wd in para.split(" "):
            t = (cur + " " + wd).strip()
            if cur and text_w_in(t, fs, weight) > width_in:
                out.append(cur)
                cur = wd
            else:
                cur = t
        out.append(cur)
    return "\n".join(out)


def text_w(fig, s, fs, weight="normal"):
    return text_w_in(s, fs, weight)


def wrap_px(fig, text, width_in, fs, weight="normal"):
    return wrap_in(text, width_in, fs, weight).split("\n")


# ------------------------------------------------------------------ подписи без наездов
class Placer:
    """Перебор положений подписи вокруг точки с проверкой (в пикселях) на линии, маркеры, чужие подписи,
    чужие выноски и границы осей. Линию, к которой относится подпись (порог), можно исключить через ignore.
    Выноска сначала ищется без пересечения кривых (пороговые линии soft пересекать можно), затем без этого."""

    def __init__(self, ax, pad=2.5, soft=()):
        self.ax, self.fig, self.pad = ax, ax.figure, pad
        self.boxes, self.missed, self.extra = [], [], []
        self.soft = tuple(soft) + tuple(ln for ln in ax.get_lines() if ln.get_gid() == "soft")
        self.update()

    def update(self):
        self.fig.canvas.draw()
        self.r = self.fig.canvas.get_renderer()
        self.axbox = self.ax.get_window_extent(self.r)
        self.lpts, self.lcells = [], []
        for ln in self.ax.get_lines():
            if not ln.get_visible():
                continue
            xy = np.asarray(ln.get_xydata(), float)
            if xy.ndim != 2 or not len(xy):
                continue
            d = ln.get_transform().transform(xy)
            d = d[np.all(np.isfinite(d), axis=1)]
            pts = []
            if ln.get_linestyle() not in ("None", "", " ", None):
                for a, b in zip(d[:-1], d[1:]):
                    pts.append(np.linspace(a, b, int(np.hypot(*(b - a)) / 1.5) + 2))
            if ln.get_marker() not in (None, "None", "", " "):
                rad = ln.get_markersize() * self.fig.dpi / 72 / 2 + 1.5
                ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
                for c in d:
                    pts.append(c + rad * np.c_[np.cos(ang), np.sin(ang)])
                    pts.append(c[None, :])
            if pts:
                q = np.vstack(pts)
                self.lpts.append((ln, q))
                self.lcells.append((ln, set(map(tuple, np.floor(q / 2.0).astype(int).tolist()))))
        for t in self.ax.texts:
            if t.get_visible() and t.get_text():
                self.boxes.append(Text.get_window_extent(t, self.r))

    def free(self, bb, ignore=()):
        p = self.pad
        x0, y0, x1, y1 = bb.x0 - p, bb.y0 - p, bb.x1 + p, bb.y1 + p
        a = self.axbox
        if x0 < a.x0 + 1 or x1 > a.x1 - 1 or y0 < a.y0 + 1 or y1 > a.y1 - 1:
            return False
        for ln, q in self.lpts:
            if any(ln is g for g in ignore):
                continue
            if np.any((q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1)):
                return False
        for q in self.extra:
            if np.any((q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1)):
                return False
        for o in self.boxes:
            if not (x1 < o.x0 or x0 > o.x1 or y1 < o.y0 or y0 > o.y1):
                return False
        return True

    @staticmethod
    def _leader_pts(bb, xyd):
        c = np.array([(bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2])
        n = int(np.hypot(*(xyd - c)) / 1.5) + 2
        s = np.linspace(c, xyd, n)
        inside = (s[:, 0] >= bb.x0 - 2) & (s[:, 0] <= bb.x1 + 2) & (s[:, 1] >= bb.y0 - 2) & (s[:, 1] <= bb.y1 + 2)
        near = np.hypot(s[:, 0] - xyd[0], s[:, 1] - xyd[1]) < 6
        return s[~inside & ~near]

    def _leader_ok(self, lp, strict, ignore):
        if not len(lp):
            return True
        for o in self.boxes:
            if np.any((lp[:, 0] >= o.x0 - 1) & (lp[:, 0] <= o.x1 + 1) & (lp[:, 1] >= o.y0 - 1) & (lp[:, 1] <= o.y1 + 1)):
                return False
        c0 = np.floor(lp / 2.0).astype(int)
        cells = {(int(a + i), int(b + j)) for a, b in c0.tolist() for i in (-1, 0, 1) for j in (-1, 0, 1)}
        for q in self.extra:                         # выноски не пересекаются друг с другом (с запасом в клетку)
            if cells & set(map(tuple, np.floor(q / 2.0).astype(int).tolist())):
                return False
        if strict:
            for ln, cs in self.lcells:
                if any(ln is g for g in tuple(ignore) + self.soft):
                    continue
                if cells & cs:
                    return False
        return True

    def place(self, text, xy, cands, leader=None, fontsize=8.5, color=INK, weight="normal", must=True,
              record=True, ignore=()):
        kw = dict(textcoords="offset points", fontsize=fontsize, color=color, weight=weight, zorder=8,
                  annotation_clip=False, linespacing=1.15)
        xyd = self.ax.transData.transform(xy)
        for strict in ((True, False) if leader else (False,)):
            for dx, dy, ha, va in cands:
                ann = self.ax.annotate(text, xy=xy, xytext=(dx, dy), ha=ha, va=va, **kw)
                ann.update_positions(self.r)
                bb = Text.get_window_extent(ann, self.r)
                ok = self.free(bb, ignore)
                lp = None
                if ok and leader and np.hypot(dx, dy) > 7:
                    lp = self._leader_pts(bb, xyd)
                    ok = self._leader_ok(lp, strict, ignore)
                if ok:
                    if lp is not None:
                        ann.remove()
                        ann = self.ax.annotate(text, xy=xy, xytext=(dx, dy), ha=ha, va=va, arrowprops=dict(
                            arrowstyle="-", color=leader, lw=0.7, shrinkA=1.5, shrinkB=3.5), **kw)
                        self.extra.append(lp)
                    self.boxes.append(bb)
                    return ann
                ann.remove()
        if record:
            self.missed.append(text)
        if not must:
            return None
        dx, dy, ha, va = cands[0]
        return self.ax.annotate(text, xy=xy, xytext=(dx, dy), ha=ha, va=va, **kw)

    def place_multi(self, text, options, must=True, record=True, **kw):
        """options: [(xy, cands), ...] - несколько точек привязки, промах фиксируется один раз (record)."""
        for n, (xy, cands) in enumerate(options):
            last = n == len(options) - 1
            ann = self.place(text, xy, cands, must=(must and last), record=(record and last), **kw)
            if ann is not None:
                return ann
        return None


def place_group(pl, labels, max_nodes=40000, all_or_none=False):
    """Группа подписей (минимумы, максимумы): поиск с возвратом по кандидатам положений. Кандидат годен, если
    текст свободен от линий и чужих подписей, а выноска не проходит через подписи и не пересекает другие выноски.
    Сначала ищется расстановка всех подписей с выносками, не пересекающими кривые, затем без этого требования,
    затем с пропуском части подписей (пропуски попадают в pl.missed). labels: dict(text, xy, cands, leader, fontsize).
    all_or_none: подписи ставятся только все сразу; если все не помещаются, не ставится ни одна (кривые подписаны в
    легенде). Возвращает True, если поставлены все подписи."""
    if not labels:
        return True
    pre = []
    for lb in labels:
        xyd = pl.ax.transData.transform(lb["xy"])
        opts = []
        for dx, dy, ha, va in lb["cands"]:
            ann = pl.ax.annotate(lb["text"], xy=lb["xy"], xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                                 fontsize=lb.get("fontsize", 8.5), linespacing=1.15, annotation_clip=False)
            ann.update_positions(pl.r)
            bb = Text.get_window_extent(ann, pl.r)
            ann.remove()
            if not pl.free(bb):
                continue
            lp = pl._leader_pts(bb, xyd) if (lb.get("leader") and np.hypot(dx, dy) > 7) else None
            if lp is not None and not pl._leader_ok(lp, False, ()):
                continue
            strict = lp is None or pl._leader_ok(lp, True, ())
            raw = dil = None
            if lp is not None and len(lp):
                c0 = np.floor(lp / 2.0).astype(int)
                raw = set(map(tuple, c0.tolist()))
                dil = {(int(a + i), int(b + j)) for a, b in c0.tolist() for i in (-1, 0, 1) for j in (-1, 0, 1)}
            opts.append(dict(c=(dx, dy, ha, va), bb=bb, lp=lp, strict=strict, raw=raw, dil=dil))
        pre.append(opts)
    p = pl.pad

    def compatible(a, b):
        A, B = a["bb"], b["bb"]
        if not (A.x1 + p < B.x0 - p or A.x0 - p > B.x1 + p or A.y1 + p < B.y0 - p or A.y0 - p > B.y1 + p):
            return False
        for u, box in ((a, B), (b, A)):
            q = u["lp"]
            if q is not None and len(q) and np.any((q[:, 0] >= box.x0 - 1) & (q[:, 0] <= box.x1 + 1) &
                                                   (q[:, 1] >= box.y0 - 1) & (q[:, 1] <= box.y1 + 1)):
                return False
        if a["dil"] and b["raw"] and (a["dil"] & b["raw"]):
            return False
        return True
    order = sorted(range(len(labels)), key=lambda i: len(pre[i]))
    nodes = [0]

    def dfs(k, chosen, strict_only, allow_skip, best):
        nodes[0] += 1
        if nodes[0] > max_nodes:
            return
        if k == len(order):
            placed = sum(1 for c in chosen.values() if c is not None)
            if best[0] is None or placed > best[0][0]:
                best[0] = (placed, dict(chosen))
            return
        if best[0] is not None and best[0][0] == len(order):
            return
        i = order[k]
        for o in pre[i]:
            if strict_only and not o["strict"]:
                continue
            if all(compatible(o, c) for c in chosen.values() if c is not None):
                chosen[i] = o
                dfs(k + 1, chosen, strict_only, allow_skip, best)
                del chosen[i]
                if best[0] is not None and best[0][0] == len(order):
                    return
        if allow_skip:
            chosen[i] = None
            dfs(k + 1, chosen, strict_only, allow_skip, best)
            del chosen[i]
    result = None
    for strict_only, allow_skip in ((True, False), (False, False), (False, True)):
        if allow_skip and all_or_none:
            break
        best, nodes[0] = [None], 0
        dfs(0, {}, strict_only, allow_skip, best)
        if best[0] is not None and (best[0][0] == len(order) or allow_skip):
            result = best[0][1]
            break
    complete = result is not None and all(result.get(i) is not None for i in range(len(labels)))
    if all_or_none and not complete:
        return False
    for i, lb in enumerate(labels):
        o = (result or {}).get(i)
        if o is None:
            pl.missed.append(lb["text"])
            continue
        dx, dy, ha, va = o["c"]
        kw = dict(textcoords="offset points", fontsize=lb.get("fontsize", 8.5), color=INK, zorder=8,
                  annotation_clip=False, linespacing=1.15)
        if o["lp"] is not None:
            kw["arrowprops"] = dict(arrowstyle="-", color=lb["leader"], lw=0.7, shrinkA=1.5, shrinkB=3.5)
            pl.extra.append(o["lp"])
        pl.ax.annotate(lb["text"], xy=lb["xy"], xytext=(dx, dy), ha=ha, va=va, **kw)
        pl.boxes.append(o["bb"])
    return complete


def grid_cands(dxs=(0, 14, -14, 30, -30, 50, -50, 75, -75, 100, -100), dys=(9, 16, 26, 38, 52, 66, 80),
               below=(-9, -16, -26)):
    """Густая сетка положений подписи (смещения в пунктах), по возрастанию длины выноски."""
    out = []
    for dy in tuple(dys) + tuple(below):
        for dx in dxs:
            ha = "center" if dx == 0 else ("left" if dx > 0 else "right")
            out.append((dx, dy, ha, "bottom" if dy > 0 else "top"))
    return sorted(out, key=lambda c: (np.hypot(c[0], c[1]) + (40 if c[1] < 0 else 0)))


def around(dists=(9, 16, 26, 38, 52), order=("N", "NE", "NW", "E", "W", "S", "SE", "SW")):
    out = []
    for d in dists:
        c = 0.72 * d
        for o in order:
            out.append({"N": (0, d, "center", "bottom"), "S": (0, -d, "center", "top"),
                        "E": (d, 0, "left", "center"), "W": (-d, 0, "right", "center"),
                        "NE": (c, c, "left", "bottom"), "NW": (-c, c, "right", "bottom"),
                        "SE": (c, -c, "left", "top"), "SW": (-c, -c, "right", "top")}[o])
    return out


def thr_label(pl, text, y, line, win, band):
    """Подпись порога у правого края, иначе у левого, иначе у краёв рабочей полосы."""
    r_ = [(-3, 1.5, "right", "bottom"), (-3, -1.5, "right", "top")]
    l_ = [(3, 1.5, "left", "bottom"), (3, -1.5, "left", "top")]
    return pl.place_multi(text, [((win[1], y), r_), ((win[0], y), l_), ((band[1], y), l_),
                                 ((band[0], y), r_)], fontsize=8.5, color=INK2, ignore=(line,))


def curve_label(pl, text, x, y, xs_try, fontsize=8.8, leader=None):
    for xq in xs_try:
        yq = float(np.interp(xq, x, y))
        ann = pl.place(text, (xq, yq), around(dists=(8, 14, 22), order=("NE", "NW", "SE", "SW", "N", "S")),
                       leader=leader, fontsize=fontsize, must=False, record=False)
        if ann is not None:
            return ann
    pl.missed.append(text)
    return None


def xs_try(win):
    return [win[0] + q * (win[1] - win[0]) for q in (0.06, 0.12, 0.94, 0.88, 0.2, 0.8, 0.28, 0.72, 0.36, 0.64)]


# ------------------------------------------------------------------ таблица под графиком
TAB_FS = 8.6


TAB_PITCH = 1.07                 # шаг строк внутри ячейки в долях lh (linespacing 1.3 у DejaVu Sans)


def table_height(rows, fs=TAB_FS):
    lh = fs * 1.42 / 72
    h = 1.2 * lh
    for row in rows:
        nl = max(str(c).count("\n") + 1 for c in row)
        h += lh * (TAB_PITCH * (nl - 1) + 1.0) + 0.32 * lh
    return h


def wrap_rows(rows, col_x, fs=TAB_FS, right=0.975):
    """Перенос ячеек по ширине столбцов (доли ширины листа FIG_W)."""
    edges = list(col_x[1:]) + [right]
    out = []
    for row in rows:
        out.append([wrap_in(c, (edges[j] - col_x[j]) * FIG_W - 0.12, fs) for j, c in enumerate(row)])
    return out


def table(fig, y_top, col_x, header, rows, colors=None, fs=TAB_FS):
    H = fig.get_figheight()
    lh = fs * 1.42 / 72 / H
    y = y_top
    for j, h in enumerate(header):
        if h:
            fig.text(col_x[j], y, h, fontsize=fs, color=INK, weight="bold", va="top")
        if colors and colors[j]:
            yy = y - 0.42 * lh
            fig.add_artist(Line2D([col_x[j] - 0.034, col_x[j] - 0.008], [yy, yy], color=colors[j], lw=2.2,
                                  transform=fig.transFigure, solid_capstyle="butt"))
    y -= 1.2 * lh
    for row in rows:
        nl = max(str(c).count("\n") + 1 for c in row)
        for j, c in enumerate(row):
            fig.text(col_x[j], y, c, fontsize=fs, color=INK2 if j == 0 else INK, va="top", linespacing=1.3)
        y -= lh * (TAB_PITCH * (nl - 1) + 1.0) + 0.32 * lh
    return y


class Std:
    """Лист: заголовок, ось (со шкалой f/f0 сверху), легенда, таблица, примечание; высота по содержимому."""

    def __init__(self, sub_lines, legend_rows, rows, note_lines=0, ax_h=3.7):
        self.top = 0.5 + 0.215 * sub_lines + 0.12
        self.sec = 0.5
        self.ax_h = ax_h
        self.xl = 0.5
        self.leg = 0.24 * legend_rows + 0.3
        self.tab = table_height(rows) + 0.12
        self.note = 0.19 * note_lines + (0.06 if note_lines else 0)
        self.H = self.top + self.sec + ax_h + self.xl + self.leg + self.tab + self.note + 0.12
        self.fig = plt.figure(figsize=(FIG_W, self.H))
        self.ax = self.fig.add_axes([0.075, self.fy(self.top + self.sec + ax_h), 0.895, ax_h / self.H])
        style_ax(self.ax)

    def fy(self, inch):
        return 1 - inch / self.H

    @property
    def legend_y(self):
        return self.fy(self.top + self.sec + self.ax_h + self.xl)

    @property
    def table_y(self):
        return self.fy(self.top + self.sec + self.ax_h + self.xl + self.leg)

    @property
    def note_y(self):
        return self.fy(self.top + self.sec + self.ax_h + self.xl + self.leg + self.tab)


def head_lines(sub, warn, width_in=8.9, fs=9.2):
    """Перенос подзаголовка и строки предупреждения; число строк для высоты шапки."""
    sub = wrap_in(sub, width_in, fs)
    warn = wrap_in(warn, width_in, fs) if warn else None
    return sub, warn, sub.count("\n") + 1 + (warn.count("\n") + 1 if warn else 0)


# ------------------------------------------------------------------ ячейки таблиц (только из характеристик)
def fcn(x, nd=2):
    """Число или «н/д» (нет данных расчёта на этой частоте)."""
    return "н/д" if x is None else fc(x, nd)


def at_cell(dct, ref, nd=2):
    return " / ".join(fcn((dct or {}).get(fk(q)), nd) for q in ref)


def kmax_cell(K):
    return "%s на %s МГц" % (fc(K["max_band"]["K"], 2), fmhz(K["max_band"]["f"]))


def mins_cell(K, band=None):
    out = []
    for m in K["minima"]:
        w = m["where"]
        if band is not None:                       # край рабочей полосы называется прямо (pkg_mpdata.min_place)
            w = D.min_place(m["f"], band)[0].replace("рабочей полосы", "полосы").replace("в рабочей полосе",
                                                                                         "в полосе")
        tags = [w] + (["наименьший"] if m["lowest"] else []) + ([] if m["in_window"] else ["вне графика"])
        out.append("%s на %s МГц (%s)" % (fc(m["K"], 2), fmhz(m["f"]), ", ".join(tags)))
    if out:
        return "\n".join(out)
    g = K["global_min"]
    return "нет, наименьший %s на %s МГц%s" % (fc(g["K"], 2), fmhz(g["f"]), " (край расчёта)" if g["edge"] else "")


def kemax_cell(E):
    m = E["axis_max"]
    return "%s на %s МГц%s" % (fc(m["KE"], 2), fmhz(m["f"]), "" if m["in_window"] else " (вне графика)")


def ref_lab(ref):
    return "%s ГГц" % D.ref_text(ref)


# ------------------------------------------------------------------ K_стU
K_TOP = 4.0                      # верх оси K_стU: область до 2-3 важнее хвостов у краёв окна


def fig_K(e, kit, path):
    ch, r, base = e["ch"], e["run"], kit["base"]
    m, b = ch["mp"]["K"], ch["base"]["K"]
    win, f0, band, ref = kit["ch"]["window"], ch["f0"], ch["band"], ch["ref_freqs"]
    col = ch["color"]
    cx = (0.075, 0.31, 0.655)
    ra, rb = ch["mp"]["calc"]["range"], ch["base"]["calc"]["range"]
    mins_lab = ("Минимумы во всём расчёте\n%s ГГц" % D.range_text(ra)) if ra == rb else \
        ("Минимумы во всём расчёте\n(с МП %s, без МП %s ГГц)" % (D.range_text(ra), D.range_text(rb)))
    jm, jb = ch["mp"].get("joint"), ch["base"].get("joint")
    joint_row = [["Совместная полоса\n(%s ≤ 1,4 и КЭ ≥ 0,7 на оси)" % KSTU, jm["cell"], jb["cell"]]] \
        if (jm and jb and ch["kind"] != "pol") else []
    rows = wrap_rows([["%s ≤ 1,4" % KSTU, m["band_1.4"]["cell"], b["band_1.4"]["cell"]]] + joint_row +
                     [["%s ≤ 2" % KSTU, m["band_2.0"]["cell"], b["band_2.0"]["cell"]],
                      ["Наибольший в %s ГГц" % D.band_text_ghz(band), kmax_cell(m), kmax_cell(b)],
                      ["На %s" % ref_lab(ref), at_cell(m["at"], ref), at_cell(b["at"], ref)],
                      [mins_lab, mins_cell(m, band), mins_cell(b, band)]], cx)
    sub, warn, nsub = head_lines(sub_text(e), warn_text(e))
    n_leg = 4 + (band != list(D.BAND)) + any(mm["in_window"] for K in (m, b) for mm in K["minima"])
    ncol = n_leg if n_leg <= 5 else 3                 # шесть и больше подписей легенды: две строки по три
    note = wrap_in("Полоса это участок, содержащий f₀ = %s ГГц, края по интерполяции. Если такого участка нет, указан "
                   "ближайший и перекрытие с рабочей полосой. Доля полосы от её средней частоты. Минимумы с %s больше "
                   "%s (сильное рассогласование) не приводятся.%s" % (
                       fc(f0, 2), KSTU, fc(D.MIN_SHOW_K, 0),
                       (" Совместная полоса это участок с f₀, где сразу %s ≤ 1,4 и КЭ на оси ≥ 0,7." % KSTU)
                       if joint_row else ""), 8.9, 8.2)
    L = Std(nsub, 1 if n_leg <= 5 else 2, rows, note_lines=note.count("\n") + 1)
    fig, ax = L.fig, L.ax
    head(fig, "%s: %s на входе антенны" % (ch["label"], KSTU), sub, L.H, warn=warn)
    bnd = shade_band(ax, band)
    other = band != list(D.BAND)
    if other:
        shade_base_band(ax, D.BAND)
    lb, = ax.plot(base.f, base.K, color=BASEC, lw=1.3, zorder=3)
    lm, = ax.plot(r.f, r.K, color=col, lw=1.9, zorder=4)
    sb = (base.f >= win[0]) & (base.f <= win[1])
    sr = (r.f >= win[0]) & (r.f <= win[1])
    top = float(np.clip(max(base.K[sb].max(), r.K[sr].max()) * 1.04, 2.3, K_TOP))
    ax.set_ylim(1.0, top)
    ax.yaxis.set_major_locator(MultipleLocator(0.5 if top > 3.2 else 0.2))
    ax.yaxis.set_major_formatter(cfmt(1))
    tl = {t: thr(ax, t) for t in D.K_THR}
    mk = None
    marks = []
    for K, c in ((b, BASEC), (m, col)):
        for mm in K["minima"]:
            if mm["in_window"] and mm["K"] <= top:
                mk, = ax.plot([mm["f"]], [mm["K"]], "o", ms=6.5, mfc=c, mec="white", mew=1.1, zorder=6)
                marks.append((mm, c))
    freq_axes(ax, win, f0)
    ax.set_ylabel(KSTU, fontsize=11)
    pl = Placer(ax)
    for t, ln in tl.items():
        thr_label(pl, fc(t, 1), t, ln, win, band)
    place_group(pl, [dict(text="%s\n%s МГц" % (fc(mm["K"], 2), fmhz(mm["f"])), xy=(mm["f"], mm["K"]),
                          cands=grid_cands(), leader=c, fontsize=8.5) for mm, c in marks[::-1]])
    curve_label(pl, "с %s" % ch["key"], r.f, r.K, xs_try(win), leader=col)
    curve_label(pl, "без МП", base.f, base.K, xs_try(win), leader=BASEC)
    hs = [lm, lb, bnd]
    ls = ["с %s" % ch["key"], "без МП (патч один)", "рабочая полоса %s ГГц" % D.band_text_ghz(band)]
    if other:
        hs.append(Patch(facecolor="none", edgecolor="#c9c7bd", hatch="\\\\\\\\"))
        ls.append("полоса патча %s ГГц" % D.band_text_ghz(D.BAND))
    hs.append(tl[D.K_THR[0]])
    ls.append("пороги 1,4 и 2,0")
    if mk:
        hs.append(mk)
        ls.append("минимумы " + KSTU)
    fig.legend(hs, ls, loc="upper center", bbox_to_anchor=(0.5, L.legend_y), ncol=min(ncol, len(hs)), fontsize=8.8,
               handlelength=2.2, columnspacing=1.4)
    table(fig, L.table_y, cx, ["", "с %s" % ch["key"], "без МП"], rows, colors=(None, col, BASEC))
    fig.text(0.075, L.note_y, note, fontsize=8.2, color=INK2, va="top", linespacing=1.35)
    return save(fig, path, pl.missed)


# ------------------------------------------------------------------ КЭ
def fig_KE(e, kit, path):
    ch, r, base = e["ch"], e["run"], kit["base"]
    m, b = ch["mp"]["KE"], ch["base"]["KE"]
    if r.ke_axis is None or base.ke_axis is None or m is None or b is None:
        return ["нет зондов КЭ в расчёте"], []
    win, f0, band, ref = kit["ch"]["window"], ch["f0"], ch["band"], ch["ref_freqs"]
    col = ch["color"]
    cx = (0.075, 0.36, 0.66)
    rows = [["КЭ ≥ 0,7 на оси", m["band_axis_0.7"]["cell"], b["band_axis_0.7"]["cell"]]]
    jm, jb = ch["mp"].get("joint"), ch["base"].get("joint")
    show_joint = bool(jm and jb and ch["kind"] != "pol")
    if show_joint:
        rows.append(["Совместная полоса\n(%s ≤ 1,4 и КЭ ≥ 0,7 на оси)" % KSTU, jm["cell"], jb["cell"]])
    if ch["kind"] == "pol":
        rows.append(["КЭ ≤ -0,7 на оси (левая КП)", m["band_axisL_0.7"]["cell"], b["band_axisL_0.7"]["cell"]])
    rows += [["КЭ ≥ 0,7 в конусе 45°", m["band_cone_0.7"]["cell"], b["band_cone_0.7"]["cell"]],
             ["КЭ ≥ 0,6 в конусе 45°", m["band_cone_0.6"]["cell"], b["band_cone_0.6"]["cell"]],
             ["На оси, %s" % ref_lab(ref), at_cell(m["axis_at"], ref), at_cell(b["axis_at"], ref)]]
    pol_abs = bool(ch["kind"] == "pol" and m.get("cone_abs_at") and r.ke_cone_abs is not None)
    if pol_abs:      # у линейной поляризации худшим считается наибольший |КЭ| по азимутам, а не наименьший со знаком
        rows += [["Конус 45°, %s\n(с %s наибольший |КЭ|, без МП наименьший КЭ)" % (ref_lab(ref), ch["key"]),
                  at_cell(m["cone_abs_at"], ref), at_cell(b["cone_at"], ref)]]
        rb_ = m.get("axis_range_band") or [0, 0]
        rows += [["Наибольший на оси\n(с %s наибольший |КЭ| в рабочей полосе)" % ch["key"],
                  "%s в %s ГГц" % (fc(max(abs(rb_[0]), abs(rb_[1])), 2), D.band_text_ghz(band)), kemax_cell(b)]]
    else:
        rows += [["Конус 45°, %s" % ref_lab(ref), at_cell(m["cone_at"], ref), at_cell(b["cone_at"], ref)],
                 ["Наибольший на оси", kemax_cell(m), kemax_cell(b)]]
    rows = wrap_rows(rows, cx)
    sub0 = sub_text(e) + "\nКЭ равен отношению малой оси эллипса поляризации к большой (1 у круговой, 0 у линейной), " \
                         "знак плюс у правой КП."
    sub, warn, nsub = head_lines(sub0, warn_text(e))
    other = band != list(D.BAND)
    L = Std(nsub, 3 if (other or show_joint) else 2, rows, note_lines=3 if show_joint else 2)
    fig, ax = L.fig, L.ax
    head(fig, "%s: коэффициент эллиптичности (КЭ)" % ch["label"], sub, L.H, warn=warn)
    bnd = shade_band(ax, band)
    if band != list(D.BAND):
        shade_base_band(ax, D.BAND)
    lba, = ax.plot(base.fa, base.ke_axis, color=BASEC, lw=1.3, zorder=3)
    lbc, = ax.plot(base.fa, base.ke_cone, color=BASEC, lw=1.1, ls=DASH, zorder=3)
    lma, = ax.plot(r.fa, r.ke_axis, color=col, lw=1.9, zorder=4)
    rcone = r.ke_cone_abs if pol_abs else r.ke_cone
    lmc, = ax.plot(r.fa, rcone, color=col, lw=1.5, ls=DASH, zorder=4)
    s1 = (r.fa >= win[0]) & (r.fa <= win[1])
    s2 = (base.fa >= win[0]) & (base.fa <= win[1])
    lo = min(rcone[s1].min(), base.ke_cone[s2].min(), r.ke_axis[s1].min(), base.ke_axis[s2].min())
    ax.set_ylim(max(min(0.0, np.floor(lo * 10) / 10 - 0.05), -1.0), 1.04)
    ax.yaxis.set_major_locator(MultipleLocator(0.1))
    ax.yaxis.set_major_formatter(cfmt(1))
    thr(ax, 0, color=AXIS, ls="-", lw=0.8)
    lt = thr(ax, D.KE_THR)
    marks = []
    for E, c in ((b, BASEC), (m, col)):
        mx = E["axis_max"]
        if pol_abs and E is m:                    # у линейной поляризации максимум КЭ со знаком не показатель
            continue
        if mx["in_window"]:
            ax.plot([mx["f"]], [mx["KE"]], "o", ms=6.5, mfc=c, mec="white", mew=1.1, zorder=6)
            marks.append((mx, c))
    lj = None
    if show_joint:                                 # совместная полоса отрезками у нуля: цветом с МП, серым без МП
        for J, c, yj in ((jm, col, 0.105), (jb, BASEC, 0.05)):
            for sg in J.get("all") or []:
                lj, = ax.plot([max(sg["lo"], win[0]), min(sg["hi"], win[1])], [yj, yj], color=c, lw=4.5,
                              solid_capstyle="butt", zorder=5)
    freq_axes(ax, win, f0)
    ax.set_ylabel("КЭ")
    pl = Placer(ax)
    thr_label(pl, fc(D.KE_THR, 1), D.KE_THR, lt, win, band)
    place_group(pl, [dict(text="макс. %s\n%s МГц" % (fc(mx["KE"], 2), fmhz(mx["f"])), xy=(mx["f"], mx["KE"]),
                          leader=c, fontsize=8.5, cands=around(order=("N", "NE", "NW", "E", "W", "SE", "SW", "S")))
                     for mx, c in marks[::-1]])
    curve_label(pl, "с %s" % ch["key"], r.fa, r.ke_axis, xs_try(win), leader=col)
    curve_label(pl, "без МП", base.fa, base.ke_axis, xs_try(win), leader=BASEC)
    hs = [lma, lmc, lba, lbc, bnd, lt]
    ls = ["с %s, на оси" % ch["key"], ("с %s, наибольший |КЭ| в конусе 45°" if pol_abs else
                                       "с %s, худший в конусе 45°") % ch["key"], "без МП, на оси",
          "без МП, худший в конусе 45°", "рабочая полоса %s ГГц" % D.band_text_ghz(band), "порог 0,7"]
    if other:
        hs.append(Patch(facecolor="none", edgecolor="#c9c7bd", hatch="\\\\\\\\"))
        ls.append("полоса патча %s ГГц" % D.band_text_ghz(D.BAND))
    if lj is not None:
        hs.append(Line2D([], [], color=col, lw=4.5, solid_capstyle="butt"))
        ls.append("совместная полоса (серым без МП)")
    fig.legend(hs, ls, loc="upper center", bbox_to_anchor=(0.5, L.legend_y), ncol=3, fontsize=8.8, handlelength=2.4,
               columnspacing=1.8)
    table(fig, L.table_y, cx, ["", "с %s" % ch["key"], "без МП"], rows, colors=(None, col, BASEC))
    worst = ("Худший в конусе 45° это минимум по 8 зондам дальнего поля при θ = 45° (φ = 0, 45, ..., 315°)." if not
             pol_abs else "В конусе 45° (8 зондов дальнего поля при θ = 45°) у патча без МП худший КЭ это наименьший, а у "
             "%s с линейной поляризацией худшим считается наибольший |КЭ|, его и показывает штриховая кривая." %
             ch["key"])
    fig.text(0.075, L.note_y, wrap_in("%s Полоса это участок, содержащий f₀ = %s ГГц, края по "
                                      "интерполяции. Если такого участка нет, указан ближайший и перекрытие с рабочей "
                                      "полосой.%s" % (worst, fc(f0, 2),
                                                      (" Совместная полоса это участок с f₀, где сразу %s "
                                                       "≤ 1,4 и КЭ на оси ≥ 0,7 (антенна и согласована, и "
                                                       "излучает круговую поляризацию)." % KSTU)
                                                      if show_joint else ""), 8.9, 8.2),
             fontsize=8.2, color=INK2, va="top", linespacing=1.35)
    return save(fig, path, pl.missed)


# ------------------------------------------------------------------ КУ и КНД
def fig_G(e, kit, path):
    ch, r, base = e["ch"], e["run"], kit["base"]
    m, b = ch["mp"]["G"], ch["base"]["G"]
    win, f0, band, ref = kit["ch"]["window"], ch["f0"], ch["band"], ch["ref_freqs"]
    col = ch["color"]
    pol = ch["kind"] == "pol"
    cx = (0.075, 0.40, 0.68)
    rows = [["$G_R$, дБи, %s" % ref_lab(ref), at_cell(m["GR_at"], ref), at_cell(b["GR_at"], ref)],
            ["$D_R$, дБи, %s" % ref_lab(ref), at_cell(m["DR_at"], ref), at_cell(b["DR_at"], ref)]]
    if pol:
        rows.append(["КУ по обеим поляризациям, дБи, %s" % ref_lab(ref), at_cell(m["Gtot_at"], ref),
                     at_cell(b["Gtot_at"], ref)])
    rows.append(["Полный КПД, %s" % ref_lab(ref), at_cell(m["eff_at"], ref), at_cell(b["eff_at"], ref)])
    rows = wrap_rows(rows, cx)
    sub0 = sub_text(e) + "\n$G_R$ это реализованный КУ по правой КП (учтены потери в FR4 и рассогласование), " \
                         "$D_R$ это КНД по правой КП, $D_R$ = $G_R$ / полный КПД."
    sub, warn, nsub = head_lines(sub0, warn_text(e))
    L = Std(nsub, 2 if not pol else 3, rows, note_lines=1)
    fig, ax = L.fig, L.ax
    head(fig, "%s: КУ и КНД правой КП в зените" % ch["label"], sub, L.H, warn=warn)
    bnd = shade_band(ax, band)
    if band != list(D.BAND):
        shade_base_band(ax, D.BAND)
    hs, ls, curves = [], [], []
    for run, c, lw, nm in ((r, col, 1.9, "с %s" % ch["key"]), (base, BASEC, 1.3, "без МП")):
        x, y = run.G_R_series()
        h, = ax.plot(x, y, color=c, lw=lw, marker="o", ms=5, mfc=c, mec="white", mew=0.8, zorder=5)
        hs.append(h)
        ls.append("%s, КУ $G_R$" % nm)
        curves.append((x, y, "$G_R$ %s" % nm, c))
        x, y = run.D_R_series()
        h, = ax.plot(x, y, color=c, lw=lw * 0.8, ls=DASH, marker="s", ms=4.2, mfc="white", mec=c, mew=1.0, zorder=4)
        hs.append(h)
        ls.append("%s, КНД $D_R$" % nm)
        curves.append((x, y, "$D_R$ %s" % nm, c))
        if pol:
            x, y = run.G_tot_series()
            h, = ax.plot(x, y, color=c, lw=lw * 0.8, ls=DOT, marker="^", ms=5, mfc=c, mec="white", mew=0.8,
                         zorder=4)
            hs.append(h)
            ls.append("%s, КУ по обеим поляризациям" % nm)
            curves.append((x, y, "обе пол. %s" % nm, c))
    ally = np.concatenate([c[1] for c in curves])
    ylo, yhi = np.floor(ally.min()) - 0.6, np.ceil(ally.max()) + 0.8
    ax.set_ylim(ylo, yhi)
    ax.yaxis.set_major_locator(MultipleLocator(y_step(ax, ylo, yhi, (0.5, 1.0, 2.0, 5.0))))
    ax.yaxis.set_major_formatter(cfmt(1))
    allx = np.concatenate([c[0] for c in curves])     # окно по мониторам дальнего поля, не шире общего окна
    gwin = [max(win[0], np.floor((min(allx.min(), band[0]) - 0.05) * 20 + 1e-6) / 20),
            min(win[1], np.ceil((max(allx.max(), band[1]) + 0.05) * 20 - 1e-6) / 20)]
    freq_axes(ax, gwin, f0)
    ax.set_ylabel("дБи")
    pl = Placer(ax)
    right = sorted([(dx, dy, "left", "center") for dx in (7, 14, 24, 36) for dy in (0, 6, -6, 12, -12, 18, -18, 26, -26,
                                                                                    36, -36, 48, -48)],
                   key=lambda c: np.hypot(c[0], c[1]))
    place_group(pl, [dict(text=nm, xy=(x[-1], y[-1]), cands=right, leader=c, fontsize=8.2)
                     for x, y, nm, c in curves if len(x)], all_or_none=True)   # у концов кривых все подписи или никакой
    hs.append(bnd)
    ls.append("рабочая полоса %s ГГц" % D.band_text_ghz(band))
    if band != list(D.BAND):
        hs.append(Patch(facecolor="none", edgecolor="#c9c7bd", hatch="\\\\\\\\"))
        ls.append("полоса патча %s ГГц" % D.band_text_ghz(D.BAND))
    while len(hs) % 3:                               # столбцы легенды: с МП, без МП, полоса
        hs.append(Line2D([], [], alpha=0))
        ls.append("")
    fig.legend(hs, ls, loc="upper center", bbox_to_anchor=(0.5, L.legend_y), ncol=3, fontsize=8.8,
               handlelength=2.6, columnspacing=1.8)
    table(fig, L.table_y, cx, ["", "с %s" % ch["key"], "без МП"], rows, colors=(None, col, BASEC))
    gm, gb = m["GR_at"].get(fk(f0)), b["GR_at"].get(fk(f0))
    dm, db = m["DR_at"].get(fk(f0)), b["DR_at"].get(fk(f0))
    if None not in (gm, gb, dm, db):
        # разности по напечатанным значениям таблицы (два знака), как в паспорте и методических указаниях
        note = "На %s ГГц метаповерхность меняет $G_R$ на %s дБ, $D_R$ на %s дБ. " % (
            fc(f0, 2), D.fsign(D.dprint(gm, gb), 2), D.fsign(D.dprint(dm, db), 2))
    else:
        note = "На %s ГГц у патча без МП нет расчёта дальнего поля. " % fc(f0, 2)
    fig.text(0.075, L.note_y, note + "Точки стоят на частотах мониторов дальнего поля расчёта.", fontsize=8.6,
             color=INK, va="top")
    return save(fig, path, pl.missed)


# ------------------------------------------------------------------ ДН
def _beam(c, basis, fq, p0):
    """2θ0,5р из характеристик: правая КП (circ) или Людвиг-3 вдоль τ МП (lin)."""
    if basis == "circ":
        return ((c["DN"]["hpbw_R"].get(fk(fq)) or {}).get(str(p0)))
    hl = (c["DN"].get("hpbw_lin") or {}).get(fk(fq)) or {}
    return (hl.get("cuts") or {}).get(str(p0))


def dn_panel(ax, e, kit, fq, p0, basis, show_xlabel, show_ylabel, compact=False, ybot=-40.0):
    """Панель ДН: МП и патч без МП, основная и кросс, -3 дБ, стрелка ширины у МП (ширины из характеристик)."""
    ch, r, base = e["ch"], e["run"], kit["base"]
    col = ch["color"]
    style_ax(ax)
    tau = 0.0
    if basis == "lin":
        tau = ((ch["mp"]["DN"].get("hpbw_lin") or {}).get(fk(fq)) or {}).get("tau")
        tau = 0.0 if tau is None else tau
    res, hs, full, ymax_data = {}, [], {}, -99.0
    for run, c, lw, nm, cc in ((base, BASEC, 1.3, "b", ch["base"]), (r, col, 1.8, "m", ch["mp"])):
        cut = run.cut(fq, p0, basis, tau)
        if cut is None:
            hs += [Line2D([], [], color=c, lw=lw), Line2D([], [], color=c, lw=lw * 0.75, ls=DASH)]
            full[nm] = None
            continue
        h1, = ax.plot(cut["th"], cut["main"], color=c, lw=lw, zorder=4 if nm == "m" else 3)
        h2, = ax.plot(cut["th"], cut["cross"], color=c, lw=lw * 0.75, ls=DASH, zorder=4 if nm == "m" else 3)
        hs += [h1, h2]
        res[nm] = _beam(cc, basis, fq, p0)
        full[nm] = (180.0 if cut["full"] else float(np.max(np.abs(cut["th"]))))
        ymax_data = max(ymax_data, float(np.max(cut["main"])), float(np.max(cut["cross"])))
    ytop = max(2.0, np.ceil(ymax_data) + 1.5)
    ax.set_xlim(-180, 180)
    ax.set_ylim(ybot, ytop)
    ax.xaxis.set_major_locator(MultipleLocator(30 if not compact else 60))
    ax.yaxis.set_major_locator(MultipleLocator(5 if not compact else 10))
    ax.xaxis.set_major_formatter(cfmt(0))
    ax.yaxis.set_major_formatter(cfmt(0))
    tm, tb = full.get("m"), full.get("b")
    tmax = min(v for v in (tm, tb) if v is not None) if any(v is not None for v in (tm, tb)) else 0.0
    nodata = tmax < 179.0
    if nodata:
        if tm is not None and tb is not None and tm < 179.0 <= tb:
            what = "нет данных\nс МП"
        elif tm is not None and tb is not None and tb < 179.0 <= tm:
            what = "нет данных\nбез МП"
        else:
            what = "нет данных"
        fs_nd = 7.6 if not compact else 7
        spans = ((-180, -tmax), (tmax, 180))
        ys = free_y(ax, spans, ybot, ytop, (what.count("\n") + 1) * fs_nd * 1.25 + 8, extra=(-3.0,))
        for (a, b), yc in zip(spans, ys):
            ax.axvspan(a, b, facecolor="#f6f5f1", edgecolor="#d3d1c8", hatch="////", lw=0, zorder=1)
            if yc is not None:                       # подпись только там, где её не пересекают кривые
                ax.text((a + b) / 2, yc, what, ha="center", va="center", fontsize=fs_nd, color=INK2, zorder=2,
                        linespacing=1.2, bbox=dict(fc="#f6f5f1", ec="none", pad=1.5))
    l3 = thr(ax, -3)
    bm = res.get("m")
    if bm and bm.get("w") is not None:
        ax.annotate("", xy=(bm["left"], bm["lvl"]), xytext=(bm["right"], bm["lvl"]),
                    arrowprops=dict(arrowstyle="<|-|>", color=col, lw=1.0, shrinkA=0, shrinkB=0, mutation_scale=7),
                    zorder=6)
    if show_xlabel:
        ax.set_xlabel("θ, град")
    if show_ylabel:
        ax.set_ylabel(r"$F(\theta)$, дБ")
    return res, hs, nodata, tau, l3, full


def free_y(ax, spans, lo, hi, need_pt, extra=()):
    """Высота подписи в полосах x spans [(a, b), ...]: центр самого широкого общего для всех полос свободного по
    вертикали промежутка (кривые и уровни extra заняты), иначе по каждой полосе отдельно. Список высот (None, если
    подпись высотой need_pt пунктов в полосе не помещается)."""
    g = [_gaps(ax, a, b, lo, hi, need_pt, extra) for a, b in spans]
    common = g[0]
    for gg in g[1:]:
        common = [(max(u, p), min(v, q)) for u, v in common for p, q in gg if min(v, q) > max(u, p)]
    need = need_pt / (ax.get_position().height * ax.figure.get_figheight() * 72.0) * (hi - lo)
    common = [(u, v) for u, v in common if v - u >= need]
    if common:
        u, v = max(common, key=lambda c: c[1] - c[0])
        return [(u + v) / 2] * len(spans)
    return [((max(gg, key=lambda c: c[1] - c[0])[0] + max(gg, key=lambda c: c[1] - c[0])[1]) / 2) if gg else None
            for gg in g]


def _gaps(ax, a, b, lo, hi, need_pt, extra=()):
    """Свободные по вертикали промежутки в полосе x от a до b, куда помещается подпись высотой need_pt пунктов."""
    fig = ax.figure
    span_pt = ax.get_position().height * fig.get_figheight() * 72.0
    need = need_pt / span_pt * (hi - lo)
    pad = 0.6 / span_pt * (hi - lo) * 10
    occ = [(y - pad, y + pad) for y in extra]
    for ln in ax.get_lines():
        if ln.get_gid() == "soft":
            continue
        x, y = np.asarray(ln.get_xdata(), float), np.asarray(ln.get_ydata(), float)
        if x.size < 2:
            continue
        s = (x >= a) & (x <= b) & np.isfinite(y)
        ys = list(y[s])
        for q in (a, b):
            if x.min() <= q <= x.max():
                ys.append(float(np.interp(q, x, y)))
        if ys:
            occ.append((min(ys) - pad, max(ys) + pad))
    occ.sort()
    gaps, cur = [], lo
    for u, v in occ:
        if u > cur:
            gaps.append((cur, u))
        cur = max(cur, v)
    if cur < hi:
        gaps.append((cur, hi))
    return [(u, v) for u, v in gaps if v - u >= need]


def wtxt(b, has=True):
    """2θ0,5р для заголовка панели: «78°», «не определена» (уровень -3 дБ не пересечён), «н/д (нет расчёта)» (на
    этой частоте у антенны нет расчёта дальнего поля, has = False)."""
    if not has:
        return "н/д (нет расчёта)"
    if not b or b.get("w") is None:
        return "не определена"
    return "%s°" % fc(b["w"], 0)


def fig_DN(e, kit, path, basis="circ"):
    ch = e["ch"]
    ref = ch["ref_freqs"]
    nrow = len(ref)
    top_in, ph_in, gap_in = 1.55, 3.05, 1.0
    sub0 = sub_text(e)
    pol = ch["kind"] == "pol"
    if basis == "circ" and pol:
        ttl = "%s: нормированные ДН, правая КП и левая КП" % ch["label"]
        sub0 += ("\nНормировка к максимуму правой КП на каждой частоте, отдельно для каждой антенны, левая КП в той же "
                 "нормировке. Сечение φ, при θ < 0 это сечение φ + 180°. У этой МП поляризация линейная, поэтому правая "
                 "и левая КП близки по уровню и ни одна из них не кросс (левая может быть выше 0 дБ). Основная и "
                 "кроссполяризационная составляющие показаны на листе ДН в линейном базисе.")
        sm_ = ((ch["mp"]["DN"].get("hpbw_S") or {}).get(fk(ch["f0"])) or {})
        ws_ = [(sm_.get(p_) or {}).get("w") for p_ in ("0", "90")]
        dt_ = (ch["mp"]["G"].get("Dtot_at") or {}).get(fk(ch["f0"]))
        if all(w_ is not None for w_ in ws_) and dt_ is not None:
            sub0 += (" Ширина луча правой КП относится к приёму на антенну с правой КП. Луч суммы правой и левой КП "
                     "на %s ГГц %s° / %s° (φ = 0° / 90°), КНД по обеим поляризациям %s дБи." % (
                         fc(ch["f0"], 2), fc(ws_[0], 0), fc(ws_[1], 0), fc(dt_, 1)))
    elif basis == "circ":
        ttl = "%s: нормированные ДН, правая КП (основная) и левая КП (кросс)" % ch["label"]
        sub0 += ("\nНормировка к максимуму правой КП на каждой частоте, отдельно для каждой антенны, левая КП в той же "
                 "нормировке. Сечение φ, при θ < 0 это сечение φ + 180°.")
    else:
        ttl = "%s: нормированные ДН в линейном базисе" % ch["label"]
        sub0 += ("\nПроекции поля (Людвиг-3) на ось поляризации МП в зените (угол τ от оси x к оси y) и поперёк неё. "
                 "Нормировка к максимуму проекции на ось, отдельно для каждой антенны.")
    sub, warn, nsub = head_lines(sub0, warn_text(e), width_in=11.8)
    top_in += 0.215 * max(0, nsub - 2)
    W = 13.0
    H = top_in + nrow * ph_in + (nrow - 1) * gap_in + 0.55 + 0.5 + 0.5 + 0.15
    fig = plt.figure(figsize=(W, H))
    fig.text(0.06, 1 - 0.14 / H, ttl, fontsize=13, weight="bold", color=INK, va="top")
    fig.text(0.06, 1 - 0.46 / H, sub, fontsize=9.2, color=INK2, va="top", linespacing=1.4)
    if warn:
        fig.text(0.06, 1 - (0.46 + 0.215 * (sub.count("\n") + 1)) / H, warn, fontsize=9.2, color=WARN, va="top",
                 linespacing=1.4)
    Lx, Wd, gx_ = 0.06, 0.43, 0.065
    handles, missed, partial, present = None, [], {}, {"m": False, "b": False}
    for i, fq in enumerate(ref):
        for j, p0 in enumerate((0, 90)):
            y_top = top_in + i * (ph_in + gap_in)
            ax = fig.add_axes([Lx + j * (Wd + gx_), 1 - (y_top + ph_in) / H, Wd, ph_in / H])
            res, hs, nodata, tau, l3, full = dn_panel(ax, e, kit, fq, p0, basis, i == nrow - 1, j == 0)
            for nm, v in full.items():
                if v is not None and v < 179.0:
                    partial[nm] = v
                if v is not None:
                    present[nm] = True
                else:
                    present["nd"] = True
            handles = handles or hs
            t2 = "%s ГГц, сечение φ = %d°" % (fc(fq, 2), p0)
            if basis == "lin":
                t2 += ", τ = %s°" % fc(tau, 0)
            ax.set_title("%s\n%s%s с %s %s, без МП %s" % (
                t2, W05, " правой КП" if (pol and basis == "circ") else "", ch["key"],
                wtxt(res.get("m"), full.get("m") is not None), wtxt(res.get("b"), full.get("b") is not None)),
                fontsize=9.6, loc="left", linespacing=1.4)
            pl = Placer(ax)
            r_ = [(-3, 2, "right", "bottom"), (-3, -2, "right", "top")]
            l_ = [(3, 2, "left", "bottom"), (3, -2, "left", "top")]
            pl.place_multi("-3 дБ", [((178, -3), r_), ((-178, -3), l_), ((95, -3), l_), ((-95, -3), r_),
                                     ((150, -3), l_), ((-150, -3), r_)], fontsize=8, color=INK2, ignore=(l3,))
            bm = res.get("m")
            if bm and bm.get("w") is not None:
                xc = (bm["left"] + bm["right"]) / 2
                pl.place(W05, (xc, bm["lvl"]), [(0, -4, "center", "top"), (0, 4, "center", "bottom"),
                                                (0, -14, "center", "top"), (0, 14, "center", "bottom"),
                                                (0, -24, "center", "top"), (0, -34, "center", "top")],
                         fontsize=9.5, must=False, record=False)       # ширина есть в заголовке панели
            missed += pl.missed
    if basis == "circ" and pol:
        labels = ["с %s, правая КП" % ch["key"], "с %s, левая КП" % ch["key"],
                  "без МП, правая КП (основная)", "без МП, левая КП (кросс)"]
    elif basis == "circ":
        labels = ["с %s, правая КП (основная)" % ch["key"], "с %s, левая КП (кросс)" % ch["key"],
                  "без МП, правая КП (основная)", "без МП, левая КП (кросс)"]
    else:
        labels = ["с %s, вдоль оси поляризации (основная)" % ch["key"], "с %s, поперёк оси (кросс)" % ch["key"],
                  "без МП, вдоль оси поляризации МП", "без МП, поперёк оси"]
    y_leg = top_in + nrow * ph_in + (nrow - 1) * gap_in + 0.55
    hl, ll = [], []                                   # в легенде только кривые, которые есть хотя бы на одной панели
    for nm, (a, b), (la, lb) in (("m", (handles[2], handles[3]), (labels[0], labels[1])),
                                 ("b", (handles[0], handles[1]), (labels[2], labels[3]))):
        if present[nm]:
            hl += [a, b]
            ll += [la, lb]
    hl.append(Line2D([], [], color=MUTED, lw=0.9, ls=DOT))
    ll.append("уровень -3 дБ")
    fig.legend(hl, ll, loc="upper center", bbox_to_anchor=(0.5, 1 - y_leg / H), ncol=3,
               fontsize=9, handlelength=2.6, columnspacing=2.0)
    note = "Стрелка на уровне -3 дБ показывает ширину главного лепестка %s%s с МП, ширины обеих антенн даны в " \
           "заголовках панелей." % (W05, " правой КП" if (pol and basis == "circ") else "")
    if partial:
        who = {"m": "с МП", "b": "без МП"}
        names = [who[k] for k in ("m", "b") if k in partial]
        note += "\nРасчёт %s выгружал только верхнюю полусферу (θ от 0 до %d°), заштрихованная область без данных." % (
            " и ".join(names), int(min(partial.values())))
    else:
        note += "\nСечения рассчитаны по θ от -180 до 180° (θ < 0 это сечение φ + 180°)."
    if present.get("nd"):
        note += " Пометка н/д (нет расчёта): на этой частоте у антенны нет расчёта дальнего поля."
    fig.text(0.06, 1 - (y_leg + 0.52) / H, note, fontsize=8.4, color=INK2, va="top", linespacing=1.4)
    return save(fig, path, missed)


# ------------------------------------------------------------------ вид сверху
def draw_board(ax, e, fs=7.5, layer=None, lim=None):
    """Вид сверху: плата патча, патч (штрих), плата МП с кольцами, отверстия стоек, ключ или метка, точка питания.
    layer: одна плата МП из нескольких плат (из e["board"]["layers"]), иначе верхняя (единственная) плата."""
    bi = layer or e["board"]
    P = e["board"]["P"]
    G, Sm = float(P["G"]), bi["Sm"]
    ax.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#eeede8", ec="#b5b3aa", lw=0.6, zorder=1))
    L, c, hd = float(P["Lx"]), float(P["c"]), float(P["hand"])
    pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2),
           (-L / 2, L / 2 - c)]
    ax.add_patch(Polygon([(x, hd * y) for x, y in pts], closed=True, fc="#f6dfbf", ec="#b06d1f", lw=0.7, ls="--",
                         zorder=2))
    ax.add_patch(Rectangle((-Sm / 2, -Sm / 2), Sm, Sm, fc=(0.86, 0.91, 0.82, 0.55), ec="#6c8a4d", lw=0.9, zorder=3))
    for _, o, i, _ in bi["rings"]:
        ax.add_patch(Polygon(o, closed=True, fc="#c98a2b", ec="#7a4c10", lw=0.4, zorder=4))
        if i:
            ax.add_patch(Polygon(i, closed=True, fc="#e3ead9", ec="#7a4c10", lw=0.4, zorder=5))
    kh = bi["keyhole"]
    for x, y in D.mslib.HOLES:
        ax.add_patch(Circle((x, y), kh["corner_d"] / 2, fc="white", ec=INK2, lw=0.6, zorder=6))
    if bi["use_key"]:
        ax.add_patch(Circle(kh["key"], kh["key_d"] / 2, fc="white", ec=INK2, lw=0.6, zorder=6))   # своё место
    elif bi.get("mark") and not bi.get("sym90") and (bi["mark"].get("side") or 1) == 1:
        mx, my = bi["mark"]["xy"]
        a = 3.5
        h = a * np.sqrt(3) / 2
        ax.add_patch(Polygon([(mx - a / 2, my - h / 2), (mx + a / 2, my - h / 2), (mx, my + h / 2)], closed=True,
                             fc=INK2, ec="none", zorder=6))
    ax.add_patch(Circle((float(P["xf"]), 0), 1.2, fc=INK, ec="white", lw=0.4, zorder=6))
    lim = (max(G, Sm) / 2 + 1.5) if lim is None else lim   # общий предел: все виды в одном масштабе
    ax.set_xlim(-lim - 6, lim)
    ax.set_ylim(-lim - 6, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    a0x, a0y = -lim - 4.5, -lim - 4.5
    for dx, dy, t, ha, va in ((10, 0, "x", "left", "center"), (0, 10, "y", "center", "bottom")):
        ax.annotate("", xy=(a0x + dx, a0y + dy), xytext=(a0x, a0y),
                    arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK2, mutation_scale=6), zorder=7)
        ax.text(a0x + dx * 1.15 + (1 if dx else 0), a0y + dy * 1.12, t, fontsize=fs, color=INK2, ha=ha, va=va)


# ------------------------------------------------------------------ сводный лист
def key_rows(it):
    """(подпись, с МП, без МП, жирно): ключевые числа столбца из характеристик, жирным строки вывода verdict()."""
    vr = set(it["verdict"]["rows"])
    return [(lab, a, bb, rid in vr) for lab, a, bb, rid in key_rows_ids(it)]


def key_rows_ids(it):
    """(подпись, с МП, без МП, строка вывода verdict) в том же порядке, что key_rows."""
    mp, b, k, f0 = it["mp"], it["base"], it["kind"], it["f0"]
    f0s = fc(f0, 2)

    def bw(c, s, key):
        x = c[s][key]
        return ("%d МГц" % x["mhz"]) if x["mhz"] is not None else "нет"

    def beams(c):
        d = c["DN"]["hpbw_R"].get(fk(f0)) or {}
        ws = [d.get(p) for p in ("0", "90")]
        if not any(ws):
            return "н/д"                              # на f0 нет расчёта дальнего поля
        if not any(w and w.get("w") is not None for w in ws):
            return "не опр."
        return "/".join(fc(w["w"], 0) if (w and w.get("w") is not None) else ("не опр." if w else "н/д")
                        for w in ws) + "°"

    def tau_cell(c):
        t = D.tau_text(c, f0)
        return "н/д" if t.startswith("н/д") else "≈ круг" if t.startswith("не опр") else t

    def g(c, nm, nd=2):
        return fcn((c["G"][nm] or {}).get(fk(f0)), nd)

    def mins(c):
        ms = c["K"].get("minima") or []
        return "\n".join(fmhz(x["f"]) for x in ms) if ms else "нет"

    def jn(c):
        x = c.get("joint") or {}
        return ("%d МГц" % x["mhz"]) if x.get("mhz") is not None else "нет"
    rows = [("Полоса %s ≤ 2" % KSTU, bw(mp, "K", "band_2.0"), bw(b, "K", "band_2.0"), "K_band_2.0"),
            ("Полоса %s ≤ 1,4" % KSTU, bw(mp, "K", "band_1.4"), bw(b, "K", "band_1.4"), "K_band_1.4"),
            ("%s макс. в %s ГГц" % (KSTU, D.band_text_ghz(it["band"])), fc(mp["K"]["max_band"]["K"], 2),
             fc(b["K"]["max_band"]["K"], 2), "K_max_band"),
            ("Минимумы %s, МГц\n(все в окне расчёта)" % KSTU, mins(mp), mins(b), "K_minima"),
            ("Полоса КЭ ≥ 0,7 на оси", bw(mp, "KE", "band_axis_0.7"), bw(b, "KE", "band_axis_0.7"),
             "KE_band_axis_0.7")]
    if k != "pol" and mp.get("joint") and b.get("joint"):
        rows.append(("Совместная полоса\n(%s ≤ 1,4 и КЭ ≥ 0,7)" % KSTU, jn(mp), jn(b), "joint"))
    rows += [("КЭ на оси, %s ГГц" % f0s, fcn(mp["KE"]["axis_at"].get(fk(f0)), 2),
              fcn(b["KE"]["axis_at"].get(fk(f0)), 2), "KE_axis_f0"),
             (("|КЭ| наибольший в конусе 45°,\n%s ГГц (ближе к 0 лучше)" % f0s,   # один показатель у МП и патча
               fcn((mp["KE"].get("cone_abs_at") or {}).get(fk(f0)), 2),
               fcn((b["KE"].get("cone_abs_at") or {}).get(fk(f0)), 2), "KE_cone_abs")
              if (k == "pol" and mp["KE"].get("cone_abs_at") and b["KE"].get("cone_abs_at")) else
              ("КЭ худший в конусе 45°, %s ГГц" % f0s, fcn((mp["KE"].get("cone_at") or {}).get(fk(f0)), 2),
               fcn((b["KE"].get("cone_at") or {}).get(fk(f0)), 2), "KE_cone")),
             ("$G_R$ на %s ГГц, дБи" % f0s, g(mp, "GR_at"), g(b, "GR_at"), "GR_f0"),
             ("%s%s, %s ГГц, φ 0/90°" % (W05, " правой КП" if k == "pol" else "", f0s), beams(mp), beams(b),
              "hpbw_f0")]
    if k == "pol":

        def sbeams(c):
            d = (c["DN"].get("hpbw_S") or {}).get(fk(f0)) or {}
            ws = [(d.get(p) or {}).get("w") for p in ("0", "90")]
            return "н/д" if any(w_ is None for w_ in ws) else "/".join(fc(w_, 0) for w_ in ws) + "°"
        if (mp["DN"].get("hpbw_S") or {}).get(fk(f0)):
            rows.append(("%s суммы правой и левой КП, φ 0/90°" % W05, sbeams(mp), sbeams(b), "hpbw_S"))
        if (mp["G"].get("Dtot_at") or {}).get(fk(f0)) is not None:
            rows.append(("КНД обеих поляризаций, дБи", g(mp, "Dtot_at"), g(b, "Dtot_at"), "Dtot_f0"))
        rng, rb_ = mp["KE"].get("axis_range_band"), b["KE"].get("axis_range_band")
        if rng and rb_:
            rows.append(("Наибольший |КЭ| на оси в раб. полосе", fc(max(abs(rng[0]), abs(rng[1])), 2),
                         fc(max(abs(rb_[0]), abs(rb_[1])), 2), "KE_abs_band"))
        rows.append(("Ось поляризации τ, %s ГГц" % f0s, tau_cell(mp), tau_cell(b), "tau_f0"))
        rows.append(("КУ обеих поляризаций, дБи", g(mp, "Gtot_at"), g(b, "Gtot_at"), "Gtot_f0"))
    if k == "gain":
        rows.insert(len(rows) - 1, ("$D_R$ на %s ГГц, дБи" % f0s, g(mp, "DR_at"), g(b, "DR_at"), "DR_f0"))
    # полный КПД на той опорной частоте, где он сильнее всего ниже, чем у патча (те же два числа, что в выводе)
    pe_ = [(q, mp["G"]["eff_at"].get(fk(q)), b["G"]["eff_at"].get(fk(q))) for q in it["ref_freqs"]]
    pe_ = [x for x in pe_ if x[1] is not None and x[2] is not None]
    if pe_:
        qe_, ea_, eb_ = min(pe_, key=lambda x: x[1] - x[2])
        rows.append(("Полный КПД на %s ГГц\n(наибольшее снижение)" % fc(qe_, 2), fcn(ea_, 2), fcn(eb_, 2), "eff"))
    if k == "tune":
        gm, gb = mp["K"]["global_min"], b["K"]["global_min"]
        rows.insert(0, ("f наименьшего %s, МГц" % KSTU, fmhz(gm["f"]), fmhz(gb["f"]), "K_minima"))
        rows.insert(1, ("f максимума КЭ на оси, МГц", fmhz(mp["KE"]["axis_max"]["f"]),
                        fmhz(b["KE"]["axis_max"]["f"]), "K_minima"))
    return rows


def summary_desc(it):
    """Короткое описание плат МП для столбца сводного листа (у двухслойной обе платы)."""
    bs = it.get("boards") or [it["board"]]
    if len(bs) == 1:
        b = bs[0]
        d = b["text_short"]
        return d[0].upper() + d[1:] + ". Плата %s×%s×%s мм, зазор над патчем %s мм." % (
            D.fg(b["Sm"]), D.fg(b["Sm"]), D.fg(b["tm"]), D.fg(b["gm"]))
    parts = []
    for b in bs:
        d = b["text_short"]
        parts.append("%s плата: %s, низ на %s мм над патчем." % (b["name"].capitalize(), d, D.fg(b["gm"])))
    same = len({(b["Sm"], b["tm"]) for b in bs}) == 1
    tail = (" Платы FR4 %s×%s×%s мм." % (D.fg(bs[0]["Sm"]), D.fg(bs[0]["Sm"]), D.fg(bs[0]["tm"]))) if same else ""
    return " ".join(parts) + tail


def y_step(ax, lo, hi, cands, fs=8.5, k=2.0):
    """Шаг делений оси y: наименьший из cands, при котором подписи стоят не теснее k·fs пунктов (без наездов)."""
    h_pt = ax.get_position().height * ax.figure.get_figheight() * 72.0
    for s in cands:
        if s / max(hi - lo, 1e-9) * h_pt >= k * fs:
            return s
    return cands[-1]


def fig_summary(kit, path):
    ch = kit["ch"]
    items, base = kit["items"], kit["base"]
    n = len(items)
    win = ch["window"]
    W, H = 11.69, 16.54                                   # A3, книжная (высота растёт, если текста много)
    fig = plt.figure(figsize=(W, H))
    geo = {"H": H}
    fy = lambda inch: 1 - inch / geo["H"]                   # noqa: E731
    L0, R0, gap = 0.062, 0.014, 0.03
    w = (1 - L0 - R0 - (n - 1) * gap) / n
    col_in = w * W
    dates = sorted({it["mp"]["calc"]["date"] for it in ch["items"]} | {ch["base"]["chars"]["calc"]["date"]})
    rngs = sorted({it["mp"]["calc"]["range_text"] for it in ch["items"]} | {ch["base"]["chars"]["calc"]["range_text"]})
    lay = [it for it in ch["items"] if it.get("two_layer")]
    flat = [it for it in ch["items"] if not it["mount"]["spacer"]]
    mnt = "платы МП ставятся над ним на полиамидных (нейлон) втулках"
    if flat:
        mnt += " (%s прямо на плате патча)" % D.join_and([it["key"] for it in flat])
    by_n = {}
    for it in lay:
        by_n.setdefault(len(it.get("boards") or [1, 2]), []).append(it["key"])
    if len(by_n) == 1 and len(lay) == len(ch["items"]) and len(lay) > 1:
        mnt += ", у каждой МП %s одна над другой" % D.n_boards_text(next(iter(by_n)))
    elif by_n:
        mnt += ", " + ", ".join("у %s %s%s" % (D.join_and(ks), "по " if len(ks) > 1 else "", D.n_boards_text(nb_))
                                for nb_, ks in sorted(by_n.items())) + " одна над другой"
    mesh_t = D.mesh_text(ch)                              # сетка по расчётам, как в паспорте и на наглядном листе
    cav = D.mesh_caveat(ch).replace("K_стU", KSTU)
    rule = D.mark_rule(ch["items"], KSTU)               # одно правило отметок с наглядным листом и паспортом
    sub = ("Патч %s не меняется, %s. Расчёт CST Studio Suite 2026 (%s, %s, %s). Цветом показан патч с МП, серым "
           "патч без МП. Сплошные линии это КЭ на оси и правая КП, штриховые это худший КЭ в конусе 45° и левая КП "
           "(у поляризационной МП в конусе наибольший |КЭ|, а левая КП не кросс). Полоса это участок, содержащий f₀ "
           "(если его нет, стоит «нет»), совместная полоса это участок, "
           "где сразу %s ≤ 1,4 и КЭ на оси ≥ 0,7. Жирным выделены строки, по которым сделан вывод. Значение с МП "
           "зелёное, если оно лучше, чем у патча, жёлтое, если хуже при выполненном требовании, красное, если "
           "требование не выполнено. Не окрашены отличия не больше порога (%s) и величины, у которых «лучше» и «хуже» "
           "не определены: %s. %s. "
           "Модель патча: %s. На видах сверху (все в одном масштабе) кольца МП (медь), под "
           "ними контур патча (штрих), отверстия стоек, %s и точка питания.%s" % (
               ch["patch"], mnt, mesh_t, " и ".join(rngs), " и ".join(dates), KSTU, rule["thr"], rule["skip"],
               rule["minima"], ch.get("patch_model") or D.PATCH_MODEL,
               "ключ или метка ориентации" if any(b_.get("mark") and not (b_.get("key") or {}).get("use")
                                                  for it_ in ch["items"] for b_ in (it_.get("boards") or [it_["board"]]))
               else "ключ ориентации", (" " + cav + ".") if cav else ""))
    sub_lines = wrap_px(fig, sub, 0.93 * W, 9.2)
    y_head = 0.56 + 0.2 * len(sub_lines) + 0.2
    sk = 1.95 if n <= 3 else 1.6
    # кегли столбцов: при четырёх и более МП столбцы уже, текст мельче, подписи строк таблицы переносятся
    fs_t, fs_h, fs_x = (12.5, 8.4, 8.2) if n <= 3 else (10.5, 7.6, 7.3)
    lh_x = 0.16 * fs_x / 8.2
    vw = 0.61 if n <= 3 else 0.56                        # ширина столбца значения таблицы, дюйм
    lab_w = col_in - 2 * vw - 0.05
    descs, rows_all, verds, heads, titles = [], [], [], [], []
    for e in items:
        it = e["ch"]
        bt = boards_text(it)
        titles.append(wrap_px(fig, it["label"], col_in - 0.2, fs_t, "bold"))
        heads.append(wrap_px(fig, "%s, антенна %s" % (bt[0].lower() + bt[1:], it["assembly_ex"]), col_in - 0.2, fs_h))
        desc = summary_desc(it)
        descs.append(wrap_px(fig, desc, col_in - 0.05, fs_x))
        v = it["verdict"]
        vt = "Вывод по расчёту: свойство %s. %s." % (v.get("status_text") or
                                                    D.VERDICT_WORDS.get(v["status"] or "", v["status"]),
                                                    v["text"][0].upper() + v["text"][1:]) if v["text"] else ""
        if it["errors"]:
            vt += " Пробный выпуск, плата не изготавливается: %s." % ". ".join(it["errors"])
        segs = [(vt, "v")] if vt else []
        for hd_, lst_ in D.verdict_parts(v, short=True):
            segs.append(("%s: %s." % (hd_, ", ".join(lst_)),
                         "cost" if hd_.startswith(("Хуже", "Чувств")) else "same" if hd_.startswith("Сохр") else "v"))
        vl = []
        for tx_, ck_ in segs:
            vl += [(ln_, ck_) for ln_ in wrap_px(fig, tx_.replace("K_стU", KSTU), col_in - 0.05, fs_x)]
        verds.append(vl)
        rows_all.append([(wrap_px(fig, lab, lab_w, fs_x, "bold" if bold else "normal"), a, b, bold)
                         for lab, a, b, bold in key_rows(it)])
    dt = (max(len(t_) for t_ in titles) - 1) * fs_t / 72 * 1.2                 # заголовок МП в две строки
    y_view = y_head + 0.25 + dt + 0.145 * fs_h / 8.4 * max(len(h_) for h_ in heads) + 0.12   # виды плат под шапками
    # виды сверху: один размер и один масштаб у всех плат листа, у МП из нескольких плат виды рядом с подписями
    nl_max = max(len(e_["board"].get("layers") or [e_["board"]]) for e_ in items)
    lim_all = max(max(float(e_["board"]["P"]["G"]), float(l_["Sm"])) for e_ in items
                  for l_ in (e_["board"].get("layers") or [e_["board"]])) / 2 + 1.5
    vgap = 0.12
    sk_one = min(sk - 0.3, (col_in - vgap * (nl_max - 1)) / nl_max) if nl_max > 1 else sk
    cap_fs = 8.0 if nl_max <= 2 else 7.4
    cap_n = 2 if nl_max <= 2 else 3                      # строк подписи под видом платы
    cap_h = cap_n * cap_fs * 1.2 / 72 + 0.02
    y_desc = y_view + ((sk_one + cap_h + 0.06) if nl_max > 1 else sk) + 0.1
    y_verd = y_desc + lh_x * max(len(d) for d in descs) + 0.08
    y_tab = y_verd + lh_x * max(len(d) for d in verds) + 0.12
    RS = 0.168 * fs_x / 8.2
    y_end = y_tab + 0.19 + max(sum(RS * len(lab) + 0.01 for lab, _, _, _ in rr) for rr in rows_all)
    # строки графиков: над осью (заголовок строки, шкала f/f0, заголовок панели), под осью (подписи оси x)
    deco = [0.26 + 0.44, 0.28, 0.28, 0.28 + 0.24]
    below = [0.16, 0.16, 0.46, 0.46]
    AH_MIN = 1.15                                         # высота строки графиков не меньше, дюйм
    H = max(H, y_end + 0.2 + sum(deco) + sum(below) + 4 * AH_MIN + 0.62)
    geo["H"] = H
    fig.set_size_inches(W, H)
    fig.text(0.04, fy(0.22), "Набор метаповерхностей к патчу 2,45 ГГц с правой круговой поляризацией",
             fontsize=16, weight="bold", color=INK, va="top")
    fig.text(0.04, fy(0.56), "\n".join(sub_lines), fontsize=9.2, color=INK2, va="top", linespacing=1.45)
    legend_top = H - 0.62
    t = y_end + 0.2
    ah = (legend_top - t - sum(deco) - sum(below)) / 4
    rows_pos, titles_y = [], []
    for i in range(4):
        titles_y.append(t)
        rows_pos.append((t + deco[i], ah))
        t += deco[i] + ah + below[i]
    rK, rE, rG, rD = rows_pos
    ymaxK = 1.0
    for rr in [e["run"] for e in items] + [base]:
        s = (rr.f >= win[0]) & (rr.f <= win[1])
        ymaxK = max(ymaxK, rr.K[s].max())
    ytopK = float(np.clip(ymaxK * 1.04, 2.3, K_TOP))
    kelo = 0.0
    pol_runs = [e["run"] for e in items if e["ch"]["kind"] == "pol" and e["run"].ke_cone_abs is not None]
    for rr in [e["run"] for e in items] + [base]:
        s = (rr.fa >= win[0]) & (rr.fa <= win[1])
        kelo = min(kelo, rr.ke_cone[s].min() if rr not in pol_runs else rr.ke_cone_abs[s].min(),
                   rr.ke_axis[s].min())
    kelo = max(-1.0, np.floor(kelo * 10) / 10 - 0.05)
    # пределы оси G_R по рабочей полосе с запасом 0,1 ГГц, выбросы вне неё уходят за ось (кривые обрезаются)
    gall, gal2 = [], []
    b0_ = min(e["ch"]["band"][0] for e in items) - 0.1
    b1_ = max(e["ch"]["band"][1] for e in items) + 0.1
    for rr in [e["run"] for e in items] + [base]:
        xs_, ys_ = rr.G_R_series()
        gal2 += list(ys_)
        gall += [y_ for x_, y_ in zip(xs_, ys_) if b0_ - 1e-9 <= x_ <= b1_ + 1e-9]
    if not gall:
        gall = gal2
    glo, ghi = np.floor(min(gall)) - 0.5, np.ceil(max(gall)) + 0.5
    missed = []
    base_seen, base_lost = set(), set()     # минимумы без МП достаточно подписать хотя бы на одной панели

    def axes_at(x0, rt):
        return fig.add_axes([x0, fy(rt[0] + rt[1]), w, rt[1] / H])
    for ci, e in enumerate(items):
        it = e["ch"]
        x0 = L0 + ci * (w + gap)
        r, col, f0, band = e["run"], it["color"], it["f0"], it["band"]
        fig.add_artist(Rectangle((x0, fy(y_head + 0.46 + dt)), 0.007, (0.44 + dt) / H, transform=fig.transFigure,
                                 fc=col, ec="none"))
        fig.text(x0 + 0.013, fy(y_head), "\n".join(titles[ci]), fontsize=fs_t, weight="bold", color=INK, va="top",
                 linespacing=1.1)
        fig.text(x0 + 0.013, fy(y_head + 0.25 + dt), "\n".join(heads[ci]), fontsize=fs_h, color=INK2, va="top",
                 linespacing=1.2)
        layers = e["board"].get("layers") or [e["board"]]
        if len(layers) == 1:
            axs = fig.add_axes([x0 + (w - sk_one / W) / 2, fy(y_view + sk_one), sk_one / W, sk_one / H])
            draw_board(axs, e, lim=lim_all)
        else:                                          # МП из нескольких плат: платы рядом, подпись под видом
            sk2, nl_ = sk_one, len(layers)
            for li, lay_ in enumerate(layers):
                xl = x0 + (w - (nl_ * sk2 + (nl_ - 1) * vgap) / W) / 2 + li * (sk2 + vgap) / W
                axs = fig.add_axes([xl, fy(y_view + sk2), sk2 / W, sk2 / H])
                draw_board(axs, e, fs=7.0 if nl_max <= 2 else 6.4, layer=lay_, lim=lim_all)
                bj = it["boards"][li]
                cap_ = ("%s плата\n%s мм над патчем" if cap_n == 2 else "%s плата\n%s мм\nнад патчем") % (
                    bj["name"], D.fg(bj["gm"]))
                fig.text(xl + sk2 / W / 2, fy(y_view + sk2 + 0.02), cap_, fontsize=cap_fs, color=INK2, ha="center",
                         va="top", linespacing=1.2)
        for k_, ln in enumerate(descs[ci]):
            fig.text(x0, fy(y_desc + lh_x * k_), ln, fontsize=fs_x, color=INK2, va="top")
        vcol = WARN if it["errors"] else GOODC.get(it["verdict"]["status"], INK)
        if not it["errors"] and it["verdict"].get("tone") == "mixed":    # выражено ценой КП или согласования
            vcol = GOODC["слабо"]
        for k_, (ln, ck_) in enumerate(verds[ci]):
            fig.text(x0, fy(y_verd + lh_x * k_), ln, fontsize=fs_x, va="top",
                     color=vcol if ck_ == "v" else GOODC["слабо"] if ck_ == "cost" else INK2)
        cx = (x0, x0 + w - (2 * vw - 0.03) / W, x0 + w - (vw - 0.03) / W)
        fig.text(cx[1], fy(y_tab), "с МП", fontsize=fs_x + 0.1, color=INK, weight="bold", va="top")
        fig.text(cx[2], fy(y_tab), "без МП", fontsize=fs_x + 0.1, color=INK, weight="bold", va="top")
        yk = y_tab + 0.19
        vd_ = it["verdict"]                             # отметки строк: pkg_mpdata.row_mark, как на наглядном листе
        for (lab, a, b, bold), rid in zip(rows_all[ci], [r_[3] for r_ in key_rows_ids(it)]):
            yy = fy(yk)
            wt_ = "bold" if bold else "normal"
            fig.text(cx[0], yy, "\n".join(lab), fontsize=fs_x, color=INK if bold else INK2, weight=wt_, va="top",
                     linespacing=1.15)
            # значение с МП окрашено по своему изменению (лучше зелёным, хуже красным), как на наглядном листе
            acol = {"good": GOODC["есть"], "cost": GOODC["слабо"], "bad": GOODC["нет"]}.get(D.row_mark(vd_, rid), INK)
            fig.text(cx[1], yy, a, fontsize=fs_x, color=acol, weight=wt_, va="top", linespacing=1.15)
            fig.text(cx[2], yy, b, fontsize=fs_x, color=INK2, weight=wt_, va="top", linespacing=1.15)
            yk += RS * len(lab) + 0.01
        # K_стU
        ax = axes_at(x0, rK)
        style_ax(ax)
        shade_band(ax, band)
        ax.plot(base.f, base.K, color=BASEC, lw=1.1, zorder=3)
        ax.plot(r.f, r.K, color=col, lw=1.6, zorder=4)
        for tq in D.K_THR:
            thr(ax, tq)
        marks = []
        for K, c, isb in ((it["base"]["K"], BASEC, True), (it["mp"]["K"], col, False)):
            for mm in K["minima"]:
                if mm["in_window"] and mm["K"] <= ytopK:
                    ax.plot([mm["f"]], [mm["K"]], "o", ms=5, mfc=c, mec="white", mew=0.9, zorder=6)
                    marks.append((mm, c, isb))
        ax.set_ylim(1.0, ytopK)
        ax.yaxis.set_major_locator(MultipleLocator(y_step(ax, 1.0, ytopK, (0.5, 1.0, 2.0))))
        ax.yaxis.set_major_formatter(cfmt(1))
        sec = freq_axes(ax, win, f0, top=True, bottom_labels=False, top_label=True, major=0.1)
        sec.xaxis.set_major_locator(MultipleLocator(0.04))
        if ci == 0:
            ax.set_ylabel(KSTU, fontsize=10.5)
        pl = Placer(ax)

        def min_labels(fmt, sel=None):
            return [dict(text=(fmt % (fc(mm["K"], 2), fmhz(mm["f"]))) if fmt else fc(mm["K"], 2),
                         xy=(mm["f"], mm["K"]), leader=c, fontsize=7.4,
                         cands=grid_cands(dys=(7, 12, 18, 26, 36, 48, 62, 78), below=(-7, -12)))
                    for mm, c, isb in marks[::-1] if sel is None or isb == sel]

        def place_some(labs):
            """Сколько встанет подписей в две строки, остальные одним значением; возвращает не вставшие."""
            m0 = len(pl.missed)
            place_group(pl, labs)
            miss = set(pl.missed[m0:])
            del pl.missed[m0:]
            rest = [lb for lb in labs if lb["text"] in miss]
            place_group(pl, [dict(lb, text=lb["text"].split("\n")[0]) for lb in rest])
            miss = set(pl.missed[m0:])
            del pl.missed[m0:]
            return [lb["text"].replace("\n", " ") for lb in rest if lb["text"].split("\n")[0] in miss]

        def snap():
            return len(ax.texts), len(pl.boxes), len(pl.extra), len(pl.missed)

        def restore(s):
            for t_ in list(ax.texts)[s[0]:]:
                t_.remove()
            del pl.boxes[s[1]:], pl.extra[s[2]:], pl.missed[s[3]:]
        bkeys = ["%s на %s" % (fc(mm["K"], 2), fmhz(mm["f"])) for mm, c, isb in marks if isb]
        if place_group(pl, min_labels("%s на %s"), all_or_none=True) or \
                place_group(pl, min_labels("%s\nна %s"), all_or_none=True):
            base_seen.update(bkeys)
        else:                       # тесно: сначала минимумы с МП, потом без МП (они одни и те же на всех панелях)
            s0 = snap()
            lost = place_some(min_labels("%s\nна %s", False))
            if lost:                # не все с частотой: лучше все минимумы с МП одними значениями
                restore(s0)
                if place_group(pl, min_labels(None, False), all_or_none=True):
                    lost = []
                else:
                    lost = place_some(min_labels("%s\nна %s", False))
            pl.missed += lost
            lost = place_some(min_labels("%s\nна %s", True))
            base_seen.update(k for k in bkeys if k not in lost)
            base_lost.update(lost)
        missed += pl.missed
        # КЭ
        ax = axes_at(x0, rE)
        style_ax(ax)
        shade_band(ax, band)
        ax.plot(base.fa, base.ke_axis, color=BASEC, lw=1.1, zorder=3)
        ax.plot(base.fa, base.ke_cone, color=BASEC, lw=0.9, ls=DASH, zorder=3)
        ax.plot(r.fa, r.ke_axis, color=col, lw=1.6, zorder=4)
        ax.plot(r.fa, r.ke_cone_abs if r in pol_runs else r.ke_cone, color=col, lw=1.2, ls=DASH, zorder=4)
        thr(ax, D.KE_THR)
        thr(ax, 0, color=AXIS, ls="-", lw=0.7)
        ax.set_ylim(kelo, 1.04)
        ax.yaxis.set_major_locator(MultipleLocator(y_step(ax, kelo, 1.04, (0.2, 0.5, 1.0))))
        ax.yaxis.set_major_formatter(cfmt(1))
        freq_axes(ax, win, f0, top=False, bottom_labels=False, major=0.1)
        if ci == 0:
            ax.set_ylabel("КЭ")
        # КУ
        ax = axes_at(x0, rG)
        style_ax(ax)
        shade_band(ax, band)
        for run, c, lw in ((base, BASEC, 1.1), (r, col, 1.6)):
            xg, yg = run.G_R_series()
            ax.plot(xg, yg, color=c, lw=lw, marker="o", ms=3.8, mfc=c, mec="white", mew=0.6, zorder=4)
        st = y_step(ax, glo, ghi, (1.0, 2.0, 5.0, 10.0), k=1.6)
        ghi_ = ghi
        if np.floor(ghi / st) - np.ceil(glo / st) < 1:          # меньше двух делений: верх до следующего деления
            ghi_ = (np.floor(ghi / st) + 1) * st + 0.04 * (ghi - glo)
        ax.set_ylim(glo, ghi_)
        ax.yaxis.set_major_locator(MultipleLocator(st))
        ax.yaxis.set_major_formatter(cfmt(0))
        freq_axes(ax, win, f0, top=False, bottom_labels=True, major=0.1)
        if ci == 0:
            ax.set_ylabel("$G_R$, дБи")
        # ДН на f0, φ = 0
        ax = axes_at(x0, rD)
        res, hs, nodata, tau, l3, full = dn_panel(ax, e, kit, f0, 0, "circ", True, ci == 0, compact=True,
                                                  ybot=-30.0)
        ax.yaxis.set_major_locator(MultipleLocator(10))
        ax.set_title("%s ГГц: %s = %s (без МП %s)" % (fc(f0, 2), W05, wtxt(res.get("m"), full.get("m") is not None),
                                                     wtxt(res.get("b"), full.get("b") is not None)),
                     fontsize=8.8, loc="left")
        pl = Placer(ax)
        bm = res.get("m")
        if bm and bm.get("w") is not None:
            xc = (bm["left"] + bm["right"]) / 2
            pl.place_multi(W05, [((xc, bm["lvl"]), [(0, -3, "center", "top"), (0, 3, "center", "bottom"),
                                                     (0, -11, "center", "top")]),
                                 ((bm["left"], bm["lvl"]), [(-4, 2, "right", "bottom"), (-4, -2, "right", "top")]),
                                 ((bm["right"], bm["lvl"]), [(4, 2, "left", "bottom"), (4, -2, "left", "top")])],
                           fontsize=8.5, must=False, record=False)         # ширина есть в заголовке панели
        missed += pl.missed
    for ty, txt_ in zip(titles_y, ("Согласование, %s" % KSTU, "Поляризация, КЭ на оси и худший в конусе 45°" + (
            " (у %s наибольший |КЭ|)" % D.join_and([e["ch"]["key"] for e in items if e["run"] in pol_runs])
            if pol_runs else ""),
                                   "КУ правой КП в зените $G_R$",
                                   "ДН на f₀, сечение φ = 0°, нормировка к максимуму правой КП")):
        fig.text(L0, fy(ty), txt_, fontsize=10, weight="bold", color=INK, va="top")
    hl = [Line2D([], [], color=e["ch"]["color"], lw=1.6) for e in items] + \
         [Line2D([], [], color=BASEC, lw=1.1), Line2D([], [], color=INK2, lw=1.1, ls=DASH),
          Patch(color=BANDC), Line2D([], [], color=MUTED, lw=0.9, ls=DOT)]
    bands = sorted({D.band_text_ghz(e["ch"]["band"]) for e in items})
    ll = [e["ch"]["label"] for e in items] + ["без МП (патч один)", "конус 45° и левая КП",
                                              "рабочая полоса %s ГГц" % ", ".join(bands),
                                              "пороги %s 1,4 и 2,0, КЭ 0,7, уровень -3 дБ" % KSTU]
    fig.legend(hl, ll, loc="upper center", bbox_to_anchor=(0.5, fy(legend_top + 0.1)), ncol=4, fontsize=8.6,
               handlelength=2.2, columnspacing=1.6)
    missed += sorted(base_lost - base_seen)
    return save(fig, path, missed)


# ------------------------------------------------------------------ сохранение, проверки
BAD_DASH = ("\N{EM DASH}", "\N{EN DASH}", " - ")


def dash_check(fig):
    """Тексты листа без длинного и среднего тире и без дефиса с пробелами в роли тире."""
    bad = []
    for t in fig.findobj(match=Text):
        s = t.get_text() or ""
        for ch_ in BAD_DASH:
            if ch_ in s:
                bad.append("%r в «%s»" % (ch_, s.replace("\n", " ")[:80]))
    return bad


def tick_overlaps(fig, pad=1.0):
    """Наезды подписей делений друг на друга на всех осях листа (и на шкалах f/f0 сверху): список описаний."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    axes = []
    for ax in fig.axes:
        axes.append(ax)
        axes += list(getattr(ax, "child_axes", []))
    bad = []
    for ax in axes:
        for nm, axis, lim in (("x", ax.xaxis, ax.get_xlim()), ("y", ax.yaxis, ax.get_ylim())):
            if not axis.get_visible():
                continue
            lo, hi = min(lim), max(lim)
            span = (hi - lo) or 1.0
            bbs = []
            for loc, t in zip(axis.get_majorticklocs(), axis.get_majorticklabels()):
                if not t.get_visible() or not t.get_text() or loc < lo - 1e-9 * span or loc > hi + 1e-9 * span:
                    continue
                bb = t.get_window_extent(r)
                if bb.width > 0 and bb.height > 0:
                    bbs.append((t.get_text(), bb))
            for i in range(len(bbs)):
                for j in range(i + 1, len(bbs)):
                    a, b = bbs[i][1], bbs[j][1]
                    if a.x0 - pad < b.x1 and b.x0 - pad < a.x1 and a.y0 - pad < b.y1 and b.y0 - pad < a.y1:
                        bad.append("наезд подписей делений оси %s: «%s» и «%s»" % (nm, bbs[i][0], bbs[j][0]))
    return bad


def text_overlaps(fig, pad=0.5):
    """Наезды надписей уровня листа (fig.text: шапки, таблицы, описания) друг на друга и выход за край листа."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    bbs = []
    for t in fig.texts:
        if not t.get_visible() or not t.get_text().strip():
            continue
        bb = t.get_window_extent(r)
        bbs.append((t.get_text().replace("\n", " ")[:40], bb))
        if bb.x0 < -0.5 or bb.x1 > W + 0.5 or bb.y0 < -0.5 or bb.y1 > H + 0.5:
            bad_edge = "надпись «%s» за краем листа" % bbs[-1][0]
            bbs[-1] = (bbs[-1][0], bb, bad_edge)
    bad = [x[2] for x in bbs if len(x) > 2]
    for i in range(len(bbs)):
        for j in range(i + 1, len(bbs)):
            a, b = bbs[i][1], bbs[j][1]
            if a.x0 + pad < b.x1 and b.x0 + pad < a.x1 and a.y0 + pad < b.y1 and b.y0 + pad < a.y1:
                bad.append("наезд надписей «%s» и «%s»" % (bbs[i][0], bbs[j][0]))
    return bad


def save(fig, path, missed):
    bad = dash_check(fig) + tick_overlaps(fig) + text_overlaps(fig)
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return missed, bad


# ------------------------------------------------------------------ main
def main(argv):
    pos, opt = D.parse_args(argv)
    if pos is None:
        print(__doc__)
        return 2
    try:
        kit, ch, src = D.prepare(pos[0], opt["--chars"])
    except Exception as ex:                      # noqa: BLE001
        print("ОШИБКА: %s: %s" % (type(ex).__name__, ex))
        D.write_log(opt["--log"], ["pkg_plots: ОШИБКА %s: %s" % (type(ex).__name__, ex)])
        return 2
    log = ["pkg_plots: характеристики: %s" % src]
    for x in ch["errors"]:
        print("ОШИБКА СБОРКИ %s" % x)
    if ch["errors"] and not opt["--draft"]:
        print("графики не построены: ошибки сборки (для просмотра пробного набора ключ --draft)")
        D.write_log(opt["--log"], log + ["графики не построены"] + D.service_lines(kit, ch))
        return 2
    if opt["--chars"] and not src.startswith("файл"):
        D.write_chars(ch, opt["--chars"])
        log.append("записан %s" % opt["--chars"])
    out = Path(pos[1])
    out.mkdir(parents=True, exist_ok=True)
    names = dict(D.plot_files(ch))
    made, problems, dashes = [], [], []
    for e in kit["items"]:
        k = D.safe_name(e["key"])
        jobs = [("%s_1_K_стU.png" % k, fig_K, {}), ("%s_2_КЭ.png" % k, fig_KE, {}),
                ("%s_3_КУ_КНД.png" % k, fig_G, {}), ("%s_4_ДН.png" % k, fig_DN, {})]
        if e["kind"] == "pol":
            jobs.append(("%s_5_ДН_линейный_базис.png" % k, fig_DN, {"basis": "lin"}))
        for fn, func, kw in jobs:
            miss, bad = func(e, kit, out / fn, **kw)
            made.append(fn)
            if miss:
                problems.append((fn, miss))
            if bad:
                dashes.append((fn, bad))
    miss, bad = fig_summary(kit, out / "Сводный_лист_МП.png")
    made.append("Сводный_лист_МП.png")
    if miss:
        problems.append(("Сводный_лист_МП.png", miss))
    if bad:
        dashes.append(("Сводный_лист_МП.png", bad))
    for fn in made:
        print("  %s  (%s)" % (fn, names.get(fn, "")))
    for fn, miss in problems:
        t = "подписи без свободного места (%s): %s" % (fn, "; ".join(m.replace("\n", " ") for m in miss))
        print("  ВНИМАНИЕ " + t)
        log.append(t)
    for fn, bad in dashes:
        t = "оформление (%s): %s" % (fn, "; ".join(bad))
        print("  ОШИБКА " + t)
        log.append(t)
    print("ok: %d файлов в %s%s" % (len(made), out, ", пробный выпуск с ошибками" if ch["errors"] else ""))
    D.write_log(opt["--log"], log + ["построено %d файлов в %s" % (len(made), out)] + D.service_lines(kit, ch))
    return 2 if (ch["errors"] or dashes) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
