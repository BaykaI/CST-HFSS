# -*- coding: utf-8 -*-
r"""Рисунки и числа микростатьи о патч-антенне 2,45 ГГц правой круговой поляризации с воздушной прослойкой.

  paper_figs.py [--out <папка статьи>] [--dn-dir <папка измеренных ДН>]

Только чтение (ничего не меняет в исходных папках):
  C:\WORK\patch24\thick_fr4\final_air.json      параметры модели (размеры, материал, высоты);
  C:\WORK\patch24\meta\runs\FIN0_xf\            расчёт высокой точности, сверхмелкая гекса-сетка: data.npz (S11,
                                                 зонды КЭ, дальнее поле), metrics.json, cuts.npz (полные сечения ДН),
                                                 cal_ff*.txt (КПД излучения);
  C:\WORK\patch24\meta\runs\b0\                 тот же расчёт на грубой сетке (чувствительность к сетке);
  C:\WORK\patch24\thick_fr4\runs\airF_x9\       расчёт другой серии на промежуточной сетке: в статью не входит
                                                 (другие настройки и время счёта, см. USE_FINE);
  пакет изделия на Рабочем столе: 01_Gerber_Rezonit (геометрия плат), ПАСПОРТ.txt,
                                                 05_Изготовленный_образец (фото, оцифровка K_стU, README.txt).
Пишет в папку статьи (по умолчанию C:\WORK\patch24\paper_air):
  figs\fig1_construction.png   схема: вид сверху и разрез по слоям с размерами и номерами позиций;
  figs\fig2_photos.png         фото образца (вид сверху в ориентации рис. 1, вид сбоку, образец на переходах
                               анализатора), фон вырезан, светлое поле;
  figs\fig3_vswr.png           K_стU: расчёт и измерение, рабочая полоса, требование 1,4, минимумы подписаны;
  figs\fig4_ar_gain.png        а) КЭ на оси и худший в конусе 45°, требование 0,7; б) КУ и КНД правой КП в зените;
  figs\fig5_patterns.png       ДН на f0 в сечениях φ = 0° и 90°: декартовы оси, нормировка к максимуму правой КП,
                               левая КП в той же нормировке, уровень -3 дБ, 2θ0,5р подписана обозначением;
                               в) КЭ от θ в четырёх сечениях, конус и требование;
  figs\fig6_patterns_meas.png  только если есть файлы измеренных ДН (формат в data\МЕРИТЬ_ДН_README.txt):
                               сравнение расчёт/измерение;
  data\facts.json              все числа для текста: значение, единицы, текст с десятичной запятой, источник;
  data\МЕРИТЬ_ДН_README.txt    формат файлов измерений ДН (и необязательных КУ и КЭ);
  data\dn_meas\                папка для файлов измерений.
PNG 300 dpi, подписи по-русски, частота в долях f0 (f/f0), шрифт Times New Roman. Рисунки делаются сразу в размере
вёрстки (поле width_cm в facts.json), поэтому кегль подписей в статье равен заданному здесь (не меньше 7,5 пт). Числа на рисунках и в facts.json
берутся только из данных (ручного ввода чисел нет). Код выхода: 0 - всё в порядке, 1 - замечания (выводятся),
2 - ошибка проверки (знак поляризации, запрещённые символы в подписях, нет данных)."""
import argparse
import datetime
import json
import math
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

# ====================================================================== пути и постоянные
OUT_DEF = Path(r"C:\WORK\patch24\paper_air")
PARAMS = Path(r"C:\WORK\patch24\thick_fr4\final_air.json")
RUN_XF = Path(r"C:\WORK\patch24\meta\runs\FIN0_xf")
RUN_CO = Path(r"C:\WORK\patch24\meta\runs\b0")
RUN_FI = Path(r"C:\WORK\patch24\thick_fr4\runs\airF_x9")
PKG = (Path.home() / "Desktop" / "Антенны в продакшн" / "Патчи" /
       "Патч_КП_правая_срезанные_углы_воздух_2платы_FR4_2.4-2.5ГГц_2.45ГГц")
SAMPLE = PKG / "05_Изготовленный_образец"
MEAS_CSV = SAMPLE / "K_стU_измерение_оцифровка.csv"
PHOTO_DIR = SAMPLE / "Прозрачный_фон"
# (файл, поворот против часовой стрелки, град): вид сверху повёрнут так, чтобы ключевое отверстие было вверху, как на
# рис. 1, а (на исходном фото ключ слева); вид сбоку перевёрнут патчем вверх; третий кадр: образец на переходах
PHOTOS = (("01_Патч_сверху.png", 270), ("03_Вид_сбоку.png", 180), ("05_На_переходах_анализатора_вид_сбоку.png", 0))
GERBER = PKG / "01_Gerber_Rezonit"
PASSPORT = PKG / "ПАСПОРТ.txt"
SAMPLE_README = SAMPLE / "README.txt"
ORDER_README = GERBER / "ЗАКАЗ_README.txt"

F0 = 2.45                    # центральная частота, ГГц
BAND = (2.40, 2.50)          # рабочая полоса, ГГц
K_REQ = 1.4                  # требование к K_стU в рабочей полосе
KE_REQ = 0.7                 # требование к КЭ в конусе
CONE = 45.0                  # полуугол конуса, град
C0 = 299792458.0
ETA0 = 376.730313668         # волновое сопротивление свободного пространства, Ом
MIN_PROM = 0.02              # значимость минимума K_стU (как в пакете)
CHECK_F = (2.40, 2.425, 2.45, 2.475, 2.50)
Z_LINE = 50.0                # волновое сопротивление линии передачи (нормировка порта в модели), Ом
USE_FINE = False             # промежуточная сетка (RUN_FI) из другой серии расчётов (другое время счёта и набор
                             # частот дальнего поля): в сравнение сеток не берётся, сравниваются два расчёта одной серии
FIT_BAND = (2.25, 2.70)      # полоса подгонки схемы входного сопротивления к расчётному Г, ГГц
DPI = 300
TW_IN = 6.5                  # ширина рисунка во всю полосу, дюймы (16,5 см при ширине текста 17 см)
FIG1_IN = 5.2                # ширина рисунка конструкции, дюймы (13,2 см)

# оформление
INK, INK2, MUTED = "#111111", "#454545", "#8a8a8a"
GRIDC, BANDC = "#e2e2e2", "#ebebeb"
C_CALC, C_MEAS, C_X = "#1f4e8c", "#c4441c", "#c4441c"
C_REQ = "#8e1b1b"
FR4C, FR4E = "#e3ebd5", "#6c8a4d"
CU, CUE = "#d8a25a", "#7a4c10"
HID = "#1f4e8c"
DASH = (0, (5.0, 2.4))
DOT = (0, (1.3, 1.9))
KSTU = r"$K_{\mathrm{ст}U}$"
W05 = r"$2\theta_{0{,}5\mathrm{р}}$"
FF0 = r"$f/f_0$"
MINUS = "\u2212"

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 9.0, "axes.labelsize": 9.5, "axes.titlesize": 9.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5, "legend.frameon": False,
    "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7, "xtick.minor.width": 0.5,
    "ytick.minor.width": 0.5, "xtick.direction": "in", "ytick.direction": "in", "xtick.major.size": 3.2,
    "ytick.major.size": 3.2, "xtick.minor.size": 1.8, "ytick.minor.size": 1.8, "axes.edgecolor": "#333333",
    "mathtext.fontset": "custom", "mathtext.rm": "Times New Roman", "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": "Times New Roman:bold", "mathtext.sf": "Times New Roman", "axes.unicode_minus": True,
    "figure.dpi": 100, "savefig.dpi": DPI, "figure.facecolor": "white", "savefig.facecolor": "white",
    "hatch.linewidth": 0.5,
})

NOTES = []                   # замечания (код выхода 1)
ERRORS = []                  # ошибки проверки (код выхода 2)


# ====================================================================== форматирование
def fc(x, nd=2):
    """Число с десятичной запятой, половина округляется вверх (1,125 -> 1,13), минус U+2212; None/nan -> «-»."""
    if x is None:
        return "-"
    try:
        xf = float(x)
    except (TypeError, ValueError):
        return str(x)
    if not math.isfinite(xf):
        return "-"
    q = Decimal(repr(xf)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = format(q, "f")
    if s.lstrip("-").strip("0.") == "":
        s = s.lstrip("-")
    return s.replace(".", ",").replace("-", MINUS)


def rhu(x):
    """Округление половины вверх до целого (2384,5 -> 2385)."""
    return int(math.floor(float(x) + 0.5 + 1e-9))


def tfmt(nd):
    return FuncFormatter(lambda v, p: fc(v, nd))


def ent(v, u="", nd=2, src=None, **kw):
    """Элемент facts.json: v - значение, u - единицы, t - текст для статьи, src - ключ источника из _sources."""
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        d = {"v": None, "u": u, "t": "-"}
    else:
        vv = int(v) if isinstance(v, (int, np.integer)) else round(float(v), 6)
        d = {"v": vv, "u": u, "t": fc(v, nd)}
    if src:
        d["src"] = src
    d.update(kw)
    return d


def mhz(f_ghz):
    return rhu(float(f_ghz) * 1000.0)


def plural(n, forms):
    """Согласование с числом: forms = ("ячейка", "ячейки", "ячеек")."""
    n = abs(int(n)) % 100
    if 11 <= n <= 19:
        return forms[2]
    n %= 10
    return forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]


def fint(n):
    """Целое с неразрывным пробелом между тысячами: 1 461 672."""
    return "{:,}".format(int(n)).replace(",", " ")


# ====================================================================== полосы, минимумы, ширина луча
def _runs_true(ok):
    idx = np.flatnonzero(ok)
    if not len(idx):
        return []
    sp = np.flatnonzero(np.diff(idx) > 1)
    st = np.r_[idx[0], idx[sp + 1]]
    en = np.r_[idx[sp], idx[-1]]
    return list(zip(st.tolist(), en.tolist()))


def _cross(x1, x2, y1, y2, thr):
    return float(x1) if y2 == y1 else float(x1 + (thr - y1) * (x2 - x1) / (y2 - y1))


def band_at(x, y, thr, cond, f0=F0):
    """Связный участок выполнения условия (y <= thr или y >= thr), содержащий f0, края интерполированы; None, если
    на f0 условие не выполнено."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = (y <= thr) if cond == "<=" else (y >= thr)
    n = len(x)
    for a, b in _runs_true(ok):
        lo = _cross(x[a - 1], x[a], y[a - 1], y[a], thr) if a > 0 else float(x[0])
        hi = _cross(x[b], x[b + 1], y[b], y[b + 1], thr) if b < n - 1 else float(x[-1])
        if lo - 1e-9 <= f0 <= hi + 1e-9:
            return dict(lo=lo, hi=hi, lo_open=bool(a == 0), hi_open=bool(b == n - 1))
    return None


def minima_full(x, y, prom=MIN_PROM):
    """Локальные минимумы со значимостью (глубиной относительно меньшего из соседних максимумов) не меньше prom."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    res, n = [], len(y)
    for i in range(1, n - 1):
        if not (y[i] < y[i - 1] and y[i] <= y[i + 1]):
            continue
        j = i
        while j > 0 and y[j - 1] >= y[i]:
            j -= 1
        k = i
        while k < n - 1 and y[k + 1] >= y[i]:
            k += 1
        p = min(y[j:i + 1].max(), y[i:k + 1].max()) - y[i]
        if p >= prom:
            res.append(dict(f=refine_min(x, y, i), y=float(y[i]), prom=float(p)))
    return res


def refine_min(x, y, i):
    """Положение минимума с плоским дном (несколько равных точек, как в оцифровке с шагом 1 МГц): вершина параболы по
    плоскому участку и двум точкам с каждой стороны; если вершина вне участка, середина участка."""
    j = i
    while j + 1 < len(y) and y[j + 1] == y[i]:
        j += 1
    a, b = max(0, i - 2), min(len(y), j + 3)
    if b - a >= 3:
        c2, c1, _ = np.polyfit(x[a:b] - x[i], y[a:b], 2)
        if c2 > 0:
            xv = x[i] - c1 / (2 * c2)
            lo, hi = x[max(i - 1, 0)], x[min(j + 1, len(x) - 1)]
            if lo <= xv <= hi:
                return float(xv)
    return float(0.5 * (x[i] + x[j]))


def extreme_in_band(x, y, band=BAND, fun=np.argmax):
    """Наибольшее (наименьшее) значение в полосе: точки внутри и интерполированные значения на краях."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    xs = np.r_[band[0], x[(x > band[0] + 1e-9) & (x < band[1] - 1e-9)], band[1]]
    ys = np.interp(xs, x, y)
    i = int(fun(ys))
    return float(ys[i]), float(xs[i])


def hpbw(th, gdb):
    """Ширина главного лепестка по уровню -3 дБ от максимума сечения (линейная интерполяция). Главный максимум
    это наибольший уровень сечения; при нескольких (в пределах 0,05 дБ) берётся ближайший к зениту."""
    th, gdb = np.asarray(th, float), np.asarray(gdb, float)
    cand = np.flatnonzero(gdb >= gdb.max() - 0.05)
    im = int(cand[np.argmin(np.abs(th[cand]))])
    lvl = float(gdb.max()) - 3.0
    left = right = None
    for i in range(im, 0, -1):
        if gdb[i - 1] < lvl:
            left = _cross(th[i - 1], th[i], gdb[i - 1], gdb[i], lvl)
            break
    for i in range(im, len(gdb) - 1):
        if gdb[i + 1] < lvl:
            right = _cross(th[i], th[i + 1], gdb[i], gdb[i + 1], lvl)
            break
    w = (right - left) if (left is not None and right is not None) else None
    return dict(w=w, left=left, right=right, lvl=lvl, peak=float(gdb[im]), peak_th=float(th[im]))


def db10(p):
    return 10.0 * np.log10(np.maximum(np.asarray(p, float), 1e-30))


# ====================================================================== данные расчёта
class Run:
    """Один расчёт CST: S11, зонды КЭ, дальнее поле, метрики, полные сечения ДН (если есть), КПД из cal_ff*.txt."""

    def __init__(self, d, name):
        self.dir, self.name = Path(d), name
        z = np.load(self.dir / "data.npz")
        self.m = json.loads((self.dir / "metrics.json").read_text(encoding="utf-8"))
        self.f = z["f"].astype(float)
        self.s11 = np.asarray(z["s11"])
        g = np.abs(self.s11)
        self.K = (1 + g) / (1 - np.minimum(g, 0.999))
        self.ffq = z["ff_freqs"].astype(float)
        self.Et, self.Ep = np.asarray(z["Et"]), np.asarray(z["Ep"])
        self.th, self.ph = z["theta"].astype(float), z["phi"].astype(float)
        self.ng = int(z["ng"])
        self.grz = z["grz"].astype(float)
        self.tot = z["tot"].astype(float)
        zz = np.flatnonzero((self.th == 0) & (self.ph % 360 == 0))
        self.i0 = int(zz[0]) if len(zz) else int(np.flatnonzero(self.th == 0)[0])
        self.date = datetime.datetime.fromtimestamp((self.dir / "data.npz").stat().st_mtime)
        mm = re.search(r"cells=(\d+)", str(self.m.get("solver", "")))
        self.cells = int(mm.group(1)) if mm else None
        self.mesh = dict(self.m.get("mesh") or {})
        self.sign = self._cp_sign()
        # зонды: знаковый КЭ (+ правая)
        self.fa = z["probe_0_0_f"].astype(float)
        self.ke_axis = self.sign * z["probe_0_0_r"].astype(float)
        p45 = {}
        for k in z.files:
            m_ = re.match(r"probe_45_([-\d.]+)_r$", k)
            if m_:
                p45[float(m_.group(1))] = self.sign * np.interp(self.fa, z[k[:-2] + "_f"], z[k])
        self.probe45 = dict(sorted(p45.items()))
        self.ke_cone = np.min(np.array(list(self.probe45.values())), axis=0)
        # КПД излучения и полный из cal_ff*.txt
        self.rad = {}
        for p in self.dir.glob("cal_ff*.txt"):
            q = int(re.search(r"cal_ff(\d+)", p.name).group(1)) / 1000.0
            kv = dict(line.strip().split("=", 1) for line in p.read_text(encoding="utf-8", errors="replace").splitlines()
                      if "=" in line)
            if "rad" in kv:
                self.rad[round(q, 4)] = float(kv["rad"].replace(",", "."))
        # полные сечения
        self.cuts = None
        cp = self.dir / "cuts.npz"
        if cp.exists():
            c = np.load(cp)
            self.cuts = dict(freqs=c["freqs"].astype(float), theta=c["theta"].astype(float),
                             phis=c["phis"].astype(float), Et=np.asarray(c["Et"]), Ep=np.asarray(c["Ep"]),
                             cal=c["cal"].astype(float))
        self._checks()

    # --- знак круговой поляризации: E_R = (Eθ + s·jEφ)/√2 сверяется с круговой правой составляющей CST в зените
    def _cp_sign(self):
        votes = []
        for key, v in (self.m.get("cst_check_bs") or {}).items():
            k = self.ffk(float(key))
            if k is None or not isinstance(v, dict) or v.get("cstR") is None:
                continue
            et, ep = complex(self.Et[k, self.i0]), complex(self.Ep[k, self.i0])
            rp, rm = abs(et + 1j * ep) / math.sqrt(2), abs(et - 1j * ep) / math.sqrt(2)
            if abs(rp - rm) < 1e-3 * max(rp, rm, 1e-30):
                continue
            R = float(v["cstR"])
            tol = 1e-3 * max(R, 1e-30)
            votes.append(1 if abs(rp - R) <= tol else -1 if abs(rm - R) <= tol else 0)
        self.sign_votes = votes
        if votes and all(s == 1 for s in votes):
            return 1
        if votes and all(s == -1 for s in votes):
            return -1
        ERRORS.append("%s: знак круговой поляризации не сходится с CST (%s)" % (self.name, votes))
        return 1

    def _checks(self):
        # КЭ в зените по монитору и по зонду
        self.ke_check = []
        for k, q in enumerate(self.ffq):
            a = self.ke_zenith(k)
            b = float(np.interp(q, self.fa, self.ke_axis))
            self.ke_check.append(abs(a - b))
            if abs(a - b) > 0.02:
                NOTES.append("%s: КЭ в зените на %s ГГц по монитору %s, по зонду %s" % (self.name, fc(q, 3), fc(a), fc(b)))
        # КУ правой КП в зените по сечениям против metrics.json
        if self.cuts is not None:
            c = self.cuts
            i0 = int(np.argmin(np.abs(c["theta"])))
            for kf, q in enumerate(c["freqs"]):
                er, _ = self.circ(c["Et"][kf, 0, i0], c["Ep"][kf, 0, i0])
                g = 10 * math.log10(max(abs(er) ** 2 * c["cal"][kf], 1e-30))
                gm = (self.m.get("grhcp_bs_dbi") or {}).get("%.3f" % q)
                if gm is not None and abs(g - gm) > 0.05:
                    NOTES.append("%s: КУ в зените по сечениям %s дБи против %s" % (self.name, fc(g), fc(gm)))

    def ffk(self, q, tol=1e-4):
        k = int(np.argmin(np.abs(self.ffq - q)))
        return k if abs(self.ffq[k] - q) <= tol else None

    def circ(self, Et, Ep):
        return (Et + 1j * self.sign * Ep) / math.sqrt(2), (Et - 1j * self.sign * Ep) / math.sqrt(2)

    def ke_zenith(self, k):
        er, el = self.circ(self.Et[k, self.i0], self.Ep[k, self.i0])
        a, b = abs(er), abs(el)
        return float((a - b) / (a + b + 1e-30))

    def ke_cone_full(self, k):
        """Наименьший КЭ по конусу θ <= 45° (сетка мониторов: θ и φ с шагом 5°) и направление."""
        er, el = self.circ(self.Et[k], self.Ep[k])
        r = (np.abs(er) - np.abs(el)) / (np.abs(er) + np.abs(el) + 1e-30)
        sel = (np.arange(len(self.th)) < self.ng) & (self.th <= CONE + 1e-6)
        i = int(np.flatnonzero(sel)[np.argmin(r[sel])])
        return float(r[i]), float(self.th[i]), float(self.ph[i])

    def gains(self):
        """По мониторам: f, КУ правой КП в зените с учётом рассогласования (реализованный), КНД правой КП, КПД
        излучения, полный КПД (с рассогласованием), КУ правой КП без рассогласования (КПД излучения · КНД)."""
        out = []
        for k, q in enumerate(self.ffq):
            et, ep = self.Et[k, self.i0], self.Ep[k, self.i0]
            cal = self.grz[k] / (abs(et) ** 2 + abs(ep) ** 2)
            er, _ = self.circ(et, ep)
            g_real = cal * abs(er) ** 2
            d_r = g_real / self.tot[k]
            rad = self.rad.get(round(q, 4))
            out.append(dict(f=float(q), G_real=10 * math.log10(g_real), D=10 * math.log10(d_r), tot=float(self.tot[k]),
                            rad=rad, G=(10 * math.log10(d_r * rad) if rad else None)))
        return out

    def cut(self, q, p0):
        """Сечение φ = p0 из cuts.npz: θ, мощности правой и левой КП (в единицах реализованного КУ)."""
        c = self.cuts
        kf = int(np.argmin(np.abs(c["freqs"] - q)))
        if abs(c["freqs"][kf] - q) > 1e-4:
            return None
        jp = int(np.argmin(np.abs(c["phis"] - p0)))
        er, el = self.circ(c["Et"][kf], c["Ep"][kf])
        PR, PL = np.abs(er) ** 2 * c["cal"][kf], np.abs(el) ** 2 * c["cal"][kf]
        return dict(th=c["theta"], R=PR[jp], L=PL[jp], Rmax_all=float(PR.max()), Rall=PR, Lall=PL)

    def mesh_text(self):
        n = int(self.mesh.get("nwl") or 0)
        c = int(self.cells or 0)
        return "%d %s на длину волны, %s %s" % (n, plural(n, ("шаг", "шага", "шагов")), fint(c),
                                              plural(c, ("ячейка", "ячейки", "ячеек")))

    def two_mode_fit(self):
        """Двухмодовая модель поля в зените: E_v/E_u = a·(1 + jQu(f/fu - fu/f))/(1 + jQv(f/fv - fv/f)), где u и v -
        диагонали (x + y)/√2 и (x - y)/√2 (v проходит через срезанные углы). Подгонка по мониторам дальнего поля."""
        from scipy.optimize import least_squares
        et, ep = self.Et[:, self.i0], self.Ep[:, self.i0]        # в зените при φ = 0: E_θ = E_x, E_φ = E_y
        R = (et - ep) / (et + ep)
        f = self.ffq

        def model(p, x):
            fu, fv, qu, qv, a = p
            return a * (1 + 1j * qu * (x / fu - fu / x)) / (1 + 1j * qv * (x / fv - fv / x))

        def res(p):
            r = model(p, f) - R
            return np.r_[r.real, r.imag]
        s = least_squares(res, [F0 * 0.97, F0 * 1.03, 12.0, 12.0, 1.0],
                          bounds=([F0 * 0.85, F0 * 0.85, 2, 2, 0.3], [F0 * 1.15, F0 * 1.15, 80, 80, 3]))
        fu, fv, qu, qv, a = s.x
        ff = np.linspace(f.min(), f.max(), 20001)
        m = model(s.x, ff)
        ph = np.degrees(np.angle(m))
        k1 = int(np.argmin(np.abs(np.abs(m) - 1.0)))
        kp = int(np.argmax(np.abs(ph)))
        dphi = abs(ph[k1])
        return dict(fu=fu, fv=fv, Qu=qu, Qv=qv, a=a, rms=float(np.sqrt(np.mean(s.fun ** 2))),
                    maxerr=float(np.max(np.abs(model(s.x, f) - R))), f_eq=float(ff[k1]), dphi_eq=float(dphi),
                    ke_eq=float(math.tan(math.radians(dphi) / 2)), f_phmax=float(ff[kp]), phmax=float(abs(ph[kp])),
                    data=[(float(q), float(abs(r)), float(np.degrees(np.angle(r)))) for q, r in zip(f, R)])

    def grid2d(self, k):
        """Поля Eθ, Eφ на сетке мониторов (θ × φ) на частоте k."""
        th, ph = self.th[:self.ng], self.ph[:self.ng]
        T, P = np.unique(th), np.unique(ph)
        it, ip = np.searchsorted(T, th), np.searchsorted(P, ph)
        Et = np.zeros((len(T), len(P)), complex)
        Ep = np.zeros((len(T), len(P)), complex)
        Et[it, ip] = self.Et[k, :self.ng]
        Ep[it, ip] = self.Ep[k, :self.ng]
        return T, P, Et, Ep

    def pol_split(self, k):
        """Откуда берётся падение КЭ в конусе. Поле делится на часть, нечётную относительно поворота на 180° вокруг
        оси z (E(θ, φ + 180°) = −E(θ, φ) в сферических составляющих: её дают горизонтальные токи патча, азимутальные
        гармоники с нечётным номером), и чётную часть (вертикальные токи штыря, закоротки, оболочки кабеля,
        синфазная мода патча). Возвращает КЭ на кольце θ = 45° по φ, наименьший КЭ в конусе для полного поля и для
        одной нечётной части, уровень чётной части при θ = 45° относительно полного поля на оси."""
        T, P, Et, Ep = self.grid2d(k)
        if len(P) % 2 or abs((P[len(P) // 2] - P[0]) - 180.0) > 1e-6:
            return None
        half = len(P) // 2
        Et2, Ep2 = np.roll(Et, -half, axis=1), np.roll(Ep, -half, axis=1)       # значения в точке (θ, φ + 180°)
        Eto, Epo, Ete, Epe = (Et - Et2) / 2, (Ep - Ep2) / 2, (Et + Et2) / 2, (Ep + Ep2) / 2

        def ke(a, b):
            r, l_ = self.circ(a, b)
            return (np.abs(r) - np.abs(l_)) / (np.abs(r) + np.abs(l_) + 1e-30)
        sel = T <= CONE + 1e-6
        i45 = int(np.argmin(np.abs(T - CONE)))
        ring = ke(Et, Ep)[i45]
        kf, ko = ke(Et, Ep)[sel], ke(Eto, Epo)[sel]
        zen = math.sqrt(abs(Et[0, 0]) ** 2 + abs(Ep[0, 0]) ** 2)
        ev = np.sqrt(np.abs(Ete[i45]) ** 2 + np.abs(Epe[i45]) ** 2).max() / zen
        return dict(ring_min=float(ring.min()), ring_min_phi=float(P[int(np.argmin(ring))]),
                    ring_max=float(ring.max()), ring_max_phi=float(P[int(np.argmax(ring))]),
                    full_min=float(kf.min()), odd_min=float(ko.min()), even_db=float(20 * math.log10(ev)))

    def feed_fit(self, md, band=None):
        """Схема входного сопротивления (формула (5) статьи): Z2 = R0 + j(ωL − 1/(ωC)) + Ru/(1 + jξu) + Rv/(1 + jξv),
        ξ = Q(f/fр − fр/f); частоты и добротности мод взяты из подгонки поля на оси (md), Г приведён к порту на
        конце кабеля задержкой τ. Подгоняются Ru, Rv, L, C, τ к расчётному комплексному Г в полосе band; два
        варианта: без сопротивления потерь R0 и с ним. Реактивности штыря и диска по отдельности определяются
        неуверенно (сильно связаны), их разность на f0 устойчива: возвращаются обе оценки и разброс."""
        from scipy.optimize import least_squares
        band = band or FIT_BAND
        m = (self.f >= band[0]) & (self.f <= band[1])
        f, s = self.f[m], self.s11[m]
        w0 = 2 * math.pi * F0 * 1e9

        def model(x, withr):
            ru, rv, L, C, tau = x[:5]
            r0 = x[5] if withr else 0.0
            w = 2 * math.pi * f * 1e9
            z = (r0 + 1j * (w * L * 1e-9 - 1.0 / (w * C * 1e-12)) +
                 ru / (1 + 1j * md["Qu"] * (f / md["fu"] - md["fu"] / f)) +
                 rv / (1 + 1j * md["Qv"] * (f / md["fv"] - md["fv"] / f)))
            return (z - Z_LINE) / (z + Z_LINE) * np.exp(-2j * 2 * math.pi * f * tau)
        out = []
        for withr in (False, True):
            best = None
            for tau0 in np.linspace(0.2, 1.6, 29):
                for c0 in (0.6, 1.0, 2.0):
                    x0 = [40, 40, 4, c0, tau0] + ([1.0] if withr else [])
                    lb = [1, 1, 0, 0.1, 0] + ([0.0] if withr else [])
                    ub = [500, 500, 30, 50, 2.5] + ([20.0] if withr else [])

                    def res(x, wr=withr):
                        r = model(x, wr) - s
                        return np.r_[r.real, r.imag]
                    r = least_squares(res, x0, bounds=(lb, ub))
                    if best is None or r.cost < best.cost:
                        best = r
            x = best.x
            xl, xc = w0 * x[2] * 1e-9, 1.0 / (w0 * x[3] * 1e-12)
            out.append(dict(with_r0=withr, Ru=float(x[0]), Rv=float(x[1]), L_nH=float(x[2]), C_pF=float(x[3]),
                            tau_ns=float(x[4]), R0=float(x[5]) if withr else 0.0, XL=float(xl), XC=float(xc),
                            net=float(xl - xc), rms=float(math.sqrt(2 * best.cost / len(f))),
                            maxerr=float(np.abs(model(x, withr) - s).max())))
        return out


def model_ke(fu, fv, qu, qv, a, lo=None, hi=None, thr=None):
    """КЭ на оси по модели двух мод (формулы (2), (3) статьи): максимум, его частота и полоса по уровню thr."""
    x = np.linspace(lo or F0 * 0.9, hi or F0 * 1.1, 40001)
    m = a * (1 + 1j * qu * (x / fu - fu / x)) / (1 + 1j * qv * (x / fv - fv / x))
    rho, dps = np.abs(m), np.angle(m)
    ke = np.tan(0.5 * np.arcsin(np.clip(2 * rho * np.sin(dps) / (1 + rho ** 2), -1, 1)))
    i = int(np.argmax(ke))
    b = band_at(x, ke, thr if thr is not None else KE_REQ, ">=", f0=float(x[i]))
    return dict(peak=float(ke[i]), f_peak=float(x[i]), band=b)


# ====================================================================== измерение K_стU
def read_meas_csv(p):
    f, k = [], []
    lines = Path(p).read_text(encoding="utf-8-sig").splitlines()
    for line in lines[1:]:
        if not line.strip():
            continue
        a, b = line.strip().split(";")[:2]
        f.append(float(a.replace(",", ".")))
        k.append(float(b.replace(",", ".")))
    return np.array(f), np.array(k)


def parse_text_facts():
    """Сведения из README образца и паспорта (без ручного ввода): проверка маркера, точность оцифровки, дата."""
    out = {}
    try:
        t = SAMPLE_README.read_text(encoding="utf-8")
        m = re.search(r"маркеру анализатора:\s*([\d,]+)\s*ГГц,\s*на экране\s*([\d,]+),\s*в оцифровке\s*([\d,]+)", t)
        if m:
            out["marker"] = [float(x.replace(",", ".")) for x in m.groups()]
        m = re.search(r"сошлась не хуже\s*([\d,]+)\s*по K_стU и\s*(\d+)\s*МГц", t)
        if m:
            out["grid_check"] = [float(m.group(1).replace(",", ".")), int(m.group(2))]
    except OSError:
        NOTES.append("нет README.txt образца")
    try:
        t = PASSPORT.read_text(encoding="utf-8")
        m = re.search(r"ИЗМЕРЕНИЕ ИЗГОТОВЛЕННОГО ОБРАЗЦА \((\d\d\.\d\d\.\d{4})\)", t)
        if m:
            out["meas_date"] = m.group(1)
        m = re.search(r"\(точность около\s*([\d,]+)\)", t)
        if m:
            out["accuracy"] = float(m.group(1).replace(",", "."))
        m = re.search(r"допуском по высоте не хуже\s*±([\d,]+)\s*мм", t)
        if m:
            out["standoff_tol"] = float(m.group(1).replace(",", "."))
        m = re.search(r"Какой из трёх вариантов патча \(L ([\d.]+) / ([\d.]+) / ([\d.]+)\) установлен", t)
        out["variant_unknown"] = bool(m)
    except OSError:
        NOTES.append("нет ПАСПОРТ.txt")
    return out


# ====================================================================== геометрия из Gerber
def _gerber_items(path):
    """Простой разбор RS-274X: регионы (G36/G37), вспышки D03 кругов с полярностью; координаты в мм."""
    txt = Path(path).read_text(encoding="utf-8", errors="replace")
    ap, cur, pol, region, regions, flashes = {}, None, "D", None, [], []
    for m in re.finditer(r"%ADD(\d+)C,([\d.]+)\*%", txt):
        ap[int(m.group(1))] = float(m.group(2))
    for raw in re.split(r"\*|\n", txt):
        s = raw.strip().strip("%")
        if not s:
            continue
        if s.startswith("LP"):
            pol = s[2]
            continue
        if s == "G36":
            region = []
            continue
        if s == "G37":
            if region:
                regions.append((pol, region))
            region = None
            continue
        m = re.fullmatch(r"D(\d+)", s)
        if m and int(m.group(1)) >= 10:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])", s)
        if m:
            x, y = int(m.group(1)) / 1e6, int(m.group(2)) / 1e6
            if region is not None:
                region.append((x, y))
            elif m.group(3) == "3" and cur in ap:
                flashes.append((pol, x, y, ap[cur]))
    return regions, flashes


def _drill(path):
    txt = Path(path).read_text(encoding="utf-8", errors="replace")
    tools = {int(m.group(1)): float(m.group(2)) for m in re.finditer(r"T(\d+)C([\d.]+)", txt)}
    out, cur = [], None
    for line in txt.splitlines():
        s = line.strip()
        m = re.fullmatch(r"T(\d+)", s)
        if m:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", s)
        if m and cur in tools:
            out.append((float(m.group(1)), float(m.group(2)), tools[cur]))
    return out


def geometry(F):
    """Размеры по Gerber пакета (центр платы в начале координат) со сверкой с параметрами модели."""
    G = dict(src="gerber")
    try:
        cont, _ = _gerber_items(GERBER / "A_GND" / "A_GND_Contour.gko")
        txt = (GERBER / "A_GND" / "A_GND_Contour.gko").read_text(encoding="utf-8")
        xy = [(int(a) / 1e6, int(b) / 1e6) for a, b in re.findall(r"X(\d+)Y(\d+)D0[12]", txt)]
        B = max(x for x, _ in xy) - min(x for x, _ in xy)
        cx = cy = B / 2.0
        G["board"] = B
        # плата А: медь земли и вырезы
        regs, fl = _gerber_items(GERBER / "A_GND" / "A_GND_Bot.gbl")
        pr = regs[0][1]
        G["gnd_half"] = max(x for x, _ in pr) - cx
        G["gnd_clear"] = [(x - cx, y - cy, d) for p, x, y, d in fl if p == "C"]
        G["gnd_pads"] = [(x - cx, y - cy, d) for p, x, y, d in fl if p == "D"]
        G["drill_A"] = [(x - cx, y - cy, d) for x, y, d in _drill(GERBER / "A_GND" / "A_GND_NPTH.drl")]
        # плата Б, все варианты патча
        var = []
        for dd in sorted(GERBER.glob("B_PATCH_L*")):
            regs, fl = _gerber_items(dd / (dd.name + "_Top.gtl"))
            poly = [(x - cx, y - cy) for x, y in regs[0][1]]
            if len(poly) > 1 and poly[0] == poly[-1]:
                poly = poly[:-1]
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            L = max(xs) - min(xs)
            # срез: длина катета по нижней стороне (от правого края до начала среза)
            ybot = min(ys)
            xb = [x for x, y in poly if abs(y - ybot) < 1e-6]
            c = max(xs) - max(xb)
            botf = [(x - cx, y - cy, d) for p, x, y, d in _gerber_items(dd / (dd.name + "_Bot.gbl"))[1]]
            var.append(dict(name=dd.name, L=round(L, 3), c=round(c, 3), poly=poly, bot=botf,
                            npth=[(x - cx, y - cy, d) for x, y, d in _drill(dd / (dd.name + "_NPTH.drl"))],
                            pth=[(x - cx, y - cy, d) for x, y, d in _drill(dd / (dd.name + "_PTH.drl"))]))
        G["variants"] = var
        nom = min(var, key=lambda v: abs(v["L"] - float(F["Lx"])))
        G["nominal"] = nom
        G["patch"] = nom["poly"]
        G["L"], G["c"] = nom["L"], nom["c"]
        disc = max(nom["bot"], key=lambda t: t[2])
        G["disc"] = disc
        G["pad_d"] = min(nom["bot"], key=lambda t: t[2])[2]
        G["standoffs"] = [(x, y, d) for x, y, d in nom["npth"] if d > 2.0]
        G["key"] = [(x, y, d) for x, y, d in nom["npth"] if d <= 2.0]
        G["pin_hole"] = [(x, y, d) for x, y, d in G["drill_A"] if abs(y) < 1e-6 and x > 1.0]
        G["short_hole_A"] = [(x, y, d) for x, y, d in G["drill_A"] if abs(x) < 1e-6 and abs(y) < 1e-6]
        G["short_hole_B"] = nom["pth"]
        # сверка с моделью
        chk = [("сторона патча", G["L"], float(F["Lx"])), ("срез угла", G["c"], float(F["c"])),
               ("точка питания x", disc[0], float(F["xf"])), ("диаметр диска", disc[2], 2 * float(F["rd"])),
               ("сторона платы", B, float(F["S"]))]
        G["check"] = [(n, a, b) for n, a, b in chk]
        for n, a, b in chk:
            if abs(a - b) > 0.011:
                ERRORS.append("Gerber и модель расходятся: %s %s против %s" % (n, a, b))
    except (OSError, IndexError, ValueError) as e:
        ERRORS.append("не разобраны Gerber пакета: %s" % e)
    return G


# ====================================================================== размещение подписей без наездов
def _seg_rect(x1, y1, x2, y2, bb):
    dx, dy = x2 - x1, y2 - y1
    u0, u1 = 0.0, 1.0
    for p, q in ((-dx, x1 - bb.x0), (dx, bb.x1 - x1), (-dy, y1 - bb.y0), (dy, bb.y1 - y1)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                u0 = max(u0, t)
            else:
                u1 = min(u1, t)
            if u0 > u1:
                return False
    return True


def curve_hits(bb, xy):
    x, y = xy[:, 0], xy[:, 1]
    xa, xb = np.minimum(x[:-1], x[1:]), np.maximum(x[:-1], x[1:])
    ya, yb = np.minimum(y[:-1], y[1:]), np.maximum(y[:-1], y[1:])
    for i in np.flatnonzero((xb >= bb.x0) & (xa <= bb.x1) & (yb >= bb.y0) & (ya <= bb.y1)):
        if _seg_rect(x[i], y[i], x[i + 1], y[i + 1], bb):
            return True
    return False


def dist_to_poly(p, xy):
    """Расстояние от точки до ломаной (экранные координаты)."""
    A, B = xy[:-1], xy[1:]
    AB = B - A
    L2 = np.maximum((AB ** 2).sum(1), 1e-12)
    t = np.clip(((p - A) * AB).sum(1) / L2, 0, 1)
    return float(np.min(np.hypot(*(A + t[:, None] * AB - p).T))) if len(A) else 1e9


def seg_cross_curve(p, q, xy):
    """Пересекает ли отрезок p-q (экранные координаты) ломаную xy."""
    A, B = xy[:-1], xy[1:]

    def orient(a, b, c):
        return (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
    o1, o2 = orient(p, q, A), orient(p, q, B)
    o3, o4 = orient(A, B, p), orient(A, B, q)
    return bool(np.any((o1 * o2 < 0) & (o3 * o4 < 0)))


class Labeler:
    """Подписи точек кривых: перебор положений (в пунктах от точки), первое без наездов на кривые, другие подписи,
    легенду и края осей; выноска, если подпись отнесена далеко. Порядок: над точкой без пересечения выноской чужих
    кривых, сбоку, под точкой; в крайнем случае над точкой с выноской через кривую."""

    def __init__(self, ax):
        self.ax = ax
        ax.figure.canvas.draw()
        self.r = ax.figure.canvas.get_renderer()
        self.curves, self.boxes, self.soft = [], [], []

    def curve(self, x, y, soft=False):
        """soft: пороговая линия, подпись на неё не ложится, а выноска пересекать её может."""
        ok = np.isfinite(x) & np.isfinite(y)
        xy = self.ax.transData.transform(np.column_stack([np.asarray(x)[ok], np.asarray(y)[ok]]))
        (self.soft if soft else self.curves).append(xy)

    def artist(self, a, pad=1.5):
        self.boxes.append(a.get_window_extent(self.r).padded(pad))

    def point(self, x, y, rad=3.0):
        p = self.ax.transData.transform((x, y))
        self.boxes.append(Bbox([[p[0] - rad, p[1] - rad], [p[0] + rad, p[1] + rad]]))

    def free(self, bb):
        axbb = self.ax.get_window_extent(self.r)
        if not (axbb.x0 + 1 <= bb.x0 and bb.x1 <= axbb.x1 - 1 and axbb.y0 + 1 <= bb.y0 and bb.y1 <= axbb.y1 - 1):
            return False
        if any(bb.overlaps(o) for o in self.boxes):
            return False
        return not any(curve_hits(bb, c) for c in self.curves + self.soft)

    def place(self, xy, text, cands, color=INK, fs=8.5, leader_min=10.0, pad=1.5):
        t = self.ax.annotate(text, xy=xy, xytext=(0, 0), textcoords="offset points", fontsize=fs, color=color)
        p = self.ax.transData.transform(xy)
        k_pt = self.ax.figure.dpi / 72.0
        best = None
        for allow_cross in (False, True):
            for dx, dy in cands:
                if allow_cross and dy <= 0:
                    continue
                ha = "center" if abs(dx) < 1e-9 else ("left" if dx > 0 else "right")
                va = "center" if abs(dy) < 1e-9 else ("bottom" if dy > 0 else "top")
                t.set_position((dx, dy))
                t.set_ha(ha)
                t.set_va(va)
                bb = t.get_window_extent(self.r).padded(pad)
                if not self.free(bb):
                    continue
                lead = math.hypot(dx, dy) >= leader_min
                if lead and not allow_cross:
                    c = np.array([(bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2])
                    d = c - p
                    n = math.hypot(*d)
                    hit = False
                    for cc in self.curves:
                        # своя кривая (точка на ней) не считается у самой точки, чужая считается сразу
                        skip = 4.0 * k_pt if dist_to_poly(p, cc) < 1.5 else 0.5
                        p2 = p + d * (min(skip, 0.5 * n) / max(n, 1e-9))
                        if seg_cross_curve(p2, c, cc):
                            hit = True
                            break
                    if hit:
                        continue
                best = (dx, dy, ha, va, bb, lead)
                break
            if best:
                break
        t.remove()
        if best is None:
            NOTES.append("подпись «%s» не нашла места без наезда" % text)
            dx, dy = cands[0]
            best = (dx, dy, "center", "bottom", None, True)
        dx, dy, ha, va, bb, lead = best
        a = self.ax.annotate(text, xy=xy, xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=fs,
                             color=color, zorder=9,
                             arrowprops=(dict(arrowstyle="-", lw=0.5, color=INK2, shrinkA=0.5, shrinkB=2.5)
                                         if lead else None))
        if bb is not None:
            self.boxes.append(bb)
            if lead:
                self.curves.append(np.array([p, [(bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2]]))
        return a

    def legend(self, handles, labels, spots, **kw):
        """Легенда в первом из мест spots [(loc, (x, y))], где она не задевает кривые и подписи."""
        leg = None
        for loc, anchor in spots:
            if leg is not None:
                leg.remove()
            leg = self.ax.legend(handles, labels, loc=loc, bbox_to_anchor=anchor, **kw)
            bb = leg.get_window_extent(self.r).padded(2)
            if self.free(bb):
                self.boxes.append(bb)
                return leg
        NOTES.append("легенда «%s» не нашла места без наезда" % labels[0])
        self.boxes.append(leg.get_window_extent(self.r).padded(2))
        return leg


def cands_label(step=4.0, n=7, side=(0, -10, 10, -18, 18, -26, 26)):
    """Над точкой (по возрастанию высоты), затем сбоку на той же высоте, затем под точкой."""
    out = [(sx, 2.0 + step * k) for k in range(1, n + 1) for sx in side]
    out += [(s * d, 0.0) for d in (7, 12, 18) for s in (1, -1)]
    out += [(sx, -(2.0 + step * k)) for k in range(1, 5) for sx in side]
    return out


def cands_below(step=4.0, side=(0, -10, 10, -18, 18, -26, 26)):
    """Под точкой, затем сбоку, затем над точкой."""
    out = [(sx, -(2.0 + step * k)) for k in range(1, 6) for sx in side]
    out += [(s * d, 0.0) for d in (7, 12, 18) for s in (1, -1)]
    out += [(sx, 2.0 + step * k) for k in range(1, 6) for sx in side]
    return out


# ====================================================================== общие элементы графиков
def style_ax(ax):
    ax.grid(True, which="major", color=GRIDC, lw=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(which="both", top=True, right=True)


def ff0_axis(ax, lo, hi, step, minor=None):
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.xaxis.set_minor_locator(MultipleLocator(minor or step / 2))
    ax.xaxis.set_major_formatter(tfmt(2))
    ax.set_xlabel(FF0 + r" ($f_0$ = %s ГГц)" % fc(F0, 2), labelpad=2)


def shade_band(ax):
    return ax.axvspan(BAND[0] / F0, BAND[1] / F0, color=BANDC, lw=0, zorder=0)


def check_texts(fig, name):
    for t in fig.findobj(Text):
        s = t.get_text()
        if "\u2014" in s:
            ERRORS.append("%s: длинное тире в подписи «%s»" % (name, s))
        if "КСВН" in s:
            ERRORS.append("%s: КСВН в подписи «%s»" % (name, s))
        if re.search(r"\d\.\d", s.replace("$", "")):
            ERRORS.append("%s: десятичная точка в подписи «%s»" % (name, s))


def save(fig, path):
    check_texts(fig, Path(path).name)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def panel_letter(fig, x, y, s, fs=10.0):
    fig.text(x, y, s, ha="center", va="center", fontsize=fs, color=INK)


# ====================================================================== рис. 1: конструкция
def _dim_h(ax, x1, x2, y, text, ext=None, fs=8.0, above=True, lw=0.5):
    """Горизонтальный размер: линия со стрелками, выносные линии от точек ext [(x, y0), (x, y0)]."""
    ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="<|-|>", lw=lw, color=INK,
                                                                  mutation_scale=5, shrinkA=0, shrinkB=0), zorder=7)
    for (xe, ye) in (ext or []):
        ax.plot([xe, xe], [ye, y + (0.8 if y > ye else -0.8)], color=INK, lw=0.35, zorder=6)
    ax.text((x1 + x2) / 2, y + (0.45 if above else -0.45), text, ha="center", va="bottom" if above else "top",
            fontsize=fs, color=INK, zorder=8)


def _dim_v(ax, z1, z2, x, text, ext=None, fs=8.0, side="right", lw=0.5):
    ax.annotate("", xy=(x, z1), xytext=(x, z2), arrowprops=dict(arrowstyle="<|-|>", lw=lw, color=INK,
                                                                  mutation_scale=4.5, shrinkA=0, shrinkB=0), zorder=7)
    for (xe, ze) in (ext or []):
        ax.plot([xe, x + (0.8 if x > xe else -0.8)], [ze, ze], color=INK, lw=0.35, zorder=6)
    ax.text(x + (0.7 if side == "right" else -0.7), (z1 + z2) / 2, text, ha="left" if side == "right" else "right",
            va="center", fontsize=fs, color=INK, zorder=8)


def _pos(ax, n, target, label, fs=8.5, r_lab=1.7):
    """Номер позиции с выноской, оканчивающейся точкой на детали; выноска начинается у края цифры (r_lab, мм)."""
    d = np.array(target, float) - np.array(label, float)
    u = d / max(np.hypot(*d), 1e-9)
    s = np.array(label, float) + u * r_lab
    ax.plot([s[0], target[0]], [s[1], target[1]], color=INK, lw=0.45, zorder=9, solid_capstyle="round")
    ax.plot([target[0]], [target[1]], "o", ms=1.8, color=INK, zorder=10)
    ax.text(label[0], label[1], str(n), ha="center", va="center", fontsize=fs, color=INK, zorder=11)


def fig_construction(path, F, G):
    B = G["board"]
    h2 = B / 2
    L, c = G["L"], G["c"]
    xf, yf, dd = G["disc"]
    rd = dd / 2
    rp = float(F.get("rp", 0.635))
    rsh = float(F["rsh"])
    hb, ga, td, h = float(F["hb"]), float(F["ga"]), float(F["td"]), float(F["h"])
    fl, flt = float(F.get("fl", 12.7)), float(F.get("flt", 1.6))
    W, H = FIG1_IN, FIG1_IN * 2.95 / 6.5
    fig = plt.figure(figsize=(W, H))
    ra, rb = [0.0, 0.085, 0.375, 0.91], [0.39, 0.085, 0.61, 0.91]
    # ---------------- а) вид сверху
    ax = fig.add_axes(ra)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-h2, -h2), B, B, fc=FR4C, ec=FR4E, lw=0.8, zorder=1))
    poly = G["patch"]
    ax.add_patch(Polygon(poly, closed=True, fc=CU, ec=CUE, lw=0.7, zorder=2))
    # срезанные углы: контур недостающих треугольников
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    sq = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
    for qx, qy in sq:
        if not any(abs(qx - px) < 1e-6 and abs(qy - py) < 1e-6 for px, py in poly):
            a1 = (qx - math.copysign(c, qx), qy)
            a2 = (qx, qy - math.copysign(c, qy))
            ax.plot([a1[0], qx, a2[0]], [a1[1], qy, a2[1]], color=CUE, lw=0.45, ls=(0, (2.2, 1.6)), zorder=3)
    # центровые линии, они же оси x и y (начало координат в центре патча, ось z к наблюдателю)
    ext = 7.0
    for (xa, ya, xb, yb, t) in ((-h2 - 2, 0, h2 + ext, 0, "x"), (0, -h2 - 1.5, 0, h2 + ext, "y")):
        ax.plot([xa, xb], [ya, yb], color=INK2, lw=0.35, ls=(0, (9, 2, 1.5, 2)), zorder=4)
        ax.annotate("", xy=(xb, yb), xytext=(xb - (2.5 if t == "x" else 0), yb - (2.5 if t == "y" else 0)),
                    arrowprops=dict(arrowstyle="-|>", lw=0.6, color=INK, mutation_scale=6, shrinkA=0, shrinkB=0),
                    zorder=6)
        ax.text(xb + (0.8 if t == "x" else 1.0), yb + (0.0 if t == "x" else -1.2), t, fontsize=9, style="italic",
                ha="left", va="center" if t == "x" else "top")
    # диагонали патча u (через несрезанные углы) и v (через срезанные): направления поляризации двух мод
    cut_pp = any(not any(abs(q[0] - px) < 1e-6 and abs(q[1] - py) < 1e-6 for px, py in poly)
                 for q in ((max(xs), max(ys)), (min(xs), min(ys))))          # срезаны углы (+;+) и (−;−)?
    su = -1.0 if cut_pp else 1.0                                             # знак наклона диагонали u
    du, dv = 0.37 * L, 0.29 * L
    for (d_, sgn, t) in ((du, su, "u"), (dv, -su, "v")):
        ax.plot([-d_, d_], [-sgn * d_, sgn * d_], color=INK2, lw=0.45, ls=(0, (4.0, 2.0)), zorder=4)
        ex, ey = (d_ + 1.9), sgn * (d_ + 1.9)
        if t == "v":
            ex, ey = -ex, -ey                                                # подпись v у верхнего конца диагонали
        ax.text(ex, ey, t, fontsize=9, style="italic", ha="center", va="center", color=INK, zorder=8)
    # диск связи и штырь (под платой Б, линии невидимого контура)
    ax.add_patch(Circle((xf, yf), rd, fc="none", ec=HID, lw=0.75, ls=(0, (3.0, 1.6)), zorder=5))
    ax.add_patch(Circle((xf, yf), rp, fc="none", ec=HID, lw=0.6, zorder=5))
    # закоротка с площадкой
    ax.add_patch(Circle((0, 0), G["pad_d"] / 2, fc="#c98a3c", ec=CUE, lw=0.4, zorder=5))
    ax.add_patch(Circle((0, 0), rsh, fc="#3a3a3a", ec="none", zorder=6))
    # отверстия стоек и ключ
    for (x, y, d) in G["standoffs"] + G["key"]:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec=INK2, lw=0.55, zorder=5))
    # размеры: патч и плата снизу, катет среза у угла (-x; +y), смещение точки питания
    ybot = min(ys)
    xr_bot = min(y for x, y in poly if abs(x - max(xs)) < 1e-6)     # низ правой стороны патча (над срезом)
    _dim_h(ax, min(xs), max(xs), -h2 - 3.6, fc(L, 1), ext=[(min(xs), ybot), (max(xs), xr_bot)], above=False)
    _dim_h(ax, -h2, h2, -h2 - 10.0, fc(B, 0), ext=[(-h2, -h2), (h2, -h2)], above=False)
    xl_top = max(y for x, y in poly if abs(x - min(xs)) < 1e-6)     # верх левой стороны патча (под срезом)
    _dim_h(ax, min(xs), min(xs) + c, max(ys) + 1.3, fc(c, 1), ext=[], fs=7.5)
    ax.plot([min(xs), min(xs)], [xl_top, max(ys) + 2.1], color=INK, lw=0.35, zorder=6)
    ax.plot([min(xs) + c, min(xs) + c], [max(ys), max(ys) + 2.1], color=INK, lw=0.35, zorder=6)
    _dim_h(ax, 0, xf, -4.6, fc(xf, 0), ext=[(0, 0), (xf, yf - rd)], fs=7.5, above=False)
    ax.text(xf + rd * 0.55, yf + rd + 0.6, "Ø" + fc(dd, 1), fontsize=7.5, ha="left", va="bottom", color=INK, zorder=8)
    # номера позиций (как на разрезе)
    so = max(G["standoffs"], key=lambda t: (t[0], -t[1]))         # стойка (+x, -y)
    xr = h2 + 4.5
    ra_lab = 2.5
    _pos(ax, 1, (8.0, -14.5), (xr, -16.5), r_lab=ra_lab)
    _pos(ax, 3, (xf + rd * 0.72, yf - rd * 0.70), (xr, -7.0), r_lab=ra_lab)
    _pos(ax, 5, (-0.75, 0.35), (-11.0, 4.6), r_lab=ra_lab)
    _pos(ax, 6, (so[0] + so[2] / 2 * 0.7, so[1] + so[2] / 2 * 0.7), (xr, -24.0), r_lab=ra_lab)
    for (kx, ky, kd) in G["key"][:1]:                              # ключевое отверстие платы Б (на оси y)
        _pos(ax, 10, (kx - kd / 2 * 0.7, ky + kd / 2 * 0.7), (-10.0, h2 + 4.6), r_lab=ra_lab + 1.0)
    ax.set_xlim(-h2 - 3.5, h2 + ext + 4.0)
    ax.set_ylim(-h2 - 14.5, h2 + ext + 1.0)
    # ---------------- б) разрез плоскостью xz (y = 0)
    bx = fig.add_axes(rb)
    bx.set_aspect("equal")
    bx.axis("off")
    tc = 0.32                                                    # толщина меди на рисунке (условно)
    gh = G["gnd_half"]
    clr = [t for t in G["gnd_clear"] if abs(t[1]) < 1e-6 and t[0] > 1.0]
    cr = clr[0][2] / 2 if clr else 2.05
    zB = hb + ga
    # плата А и земля
    bx.add_patch(Rectangle((-h2, 0), B, hb, fc=FR4C, ec=FR4E, lw=0.6, zorder=2))
    for (xa, xb_) in ((-gh, xf - cr), (xf + cr, gh)):
        bx.add_patch(Rectangle((xa, -tc), xb_ - xa, tc, fc=CU, ec=CUE, lw=0.35, zorder=3))
    # плата Б, патч, диск, площадка закоротки
    bx.add_patch(Rectangle((-h2, zB), B, td, fc=FR4C, ec=FR4E, lw=0.6, zorder=2))
    bx.add_patch(Rectangle((min(xs), h), L, tc, fc=CU, ec=CUE, lw=0.35, zorder=3))
    bx.add_patch(Rectangle((xf - rd, zB - tc), 2 * rd, tc, fc=CU, ec=CUE, lw=0.35, zorder=3))
    bx.add_patch(Rectangle((-G["pad_d"] / 2, zB - tc), G["pad_d"], tc, fc=CU, ec=CUE, lw=0.35, zorder=3))
    # стойки и винты
    for (x, y, d) in G["standoffs"]:
        if y > 0:
            continue
        bx.add_patch(Rectangle((x - 2.25, hb), 4.5, ga, fc="#4a4a4a", ec="#222222", lw=0.4, zorder=2))
        for zz, hh in ((h + tc, 1.5), (-tc - 1.5, 1.5)):
            bx.add_patch(FancyBboxPatch((x - 2.0, zz), 4.0, hh, boxstyle="round,pad=0,rounding_size=0.5",
                                        fc="#f2f0ea", ec="#8d897c", lw=0.4, zorder=3))
    # штырь питания (жила SMA) и закоротка
    bx.add_patch(Rectangle((xf - rp, -tc - flt), 2 * rp, (zB - tc) - (-tc - flt), fc="#b9b9b9", ec="#555555", lw=0.4,
                           zorder=4))
    bx.add_patch(Rectangle((-rsh, -tc - 0.25), 2 * rsh, h + 2 * tc + 0.25, fc="#c07a30", ec=CUE, lw=0.4, zorder=4))
    # разъём SMA: фланец и корпус
    bx.add_patch(Rectangle((xf - fl / 2, -tc - flt), fl, flt, fc="#cfcfcf", ec="#555555", lw=0.45, zorder=3))
    bx.add_patch(Rectangle((xf - 3.2, -tc - flt - 8.0), 6.4, 8.0, fc="#dedede", ec="#555555", lw=0.45, zorder=3,
                           hatch="-----"))
    # размеры по высоте (справа)
    xd = h2 + 2.5
    _dim_v(bx, 0, hb, xd, fc(hb, 1), ext=[(h2, 0), (h2, hb)], fs=7.5)
    _dim_v(bx, hb, zB, xd, fc(ga, 1), ext=[(h2, zB)], fs=7.5)
    _dim_v(bx, zB, h, xd, fc(td, 1), ext=[(h2, h)], fs=7.5)
    _dim_v(bx, 0, h, xd + 7.0, fc(h, 1), ext=[(xd + 0.3, 0), (xd + 0.3, h)], fs=7.5)
    # ось z (нормаль к патчу)
    bx.annotate("", xy=(0, h + 7.4), xytext=(0, h + 2.4), annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", lw=0.6, color=INK, mutation_scale=6, shrinkA=0, shrinkB=0))
    bx.text(1.0, h + 7.2, "z", fontsize=9, style="italic", ha="left", va="top")
    # номера позиций
    st = [t for t in G["standoffs"] if t[1] < 0]
    sx = min(t[0] for t in st)
    xl = -h2 - 4.0                                               # столбец номеров слева
    rl = 1.6
    _pos(bx, 1, (-12.0, h + tc), (-12.0, h + 5.5), r_lab=rl)
    _pos(bx, 2, (-h2 + 0.6, zB + td * 0.6), (xl, zB + td + 0.9), r_lab=rl)
    _pos(bx, 3, (xf + rd * 0.6, zB - tc), (xf + 8.5, hb + 1.4), r_lab=rl)
    _pos(bx, 4, (xf - rp, hb + 1.2), (xf - 4.5, hb + 1.2), r_lab=rl)
    _pos(bx, 5, (-rsh, hb + ga * 0.62), (-5.0, hb + ga * 0.62), r_lab=rl)
    _pos(bx, 6, (sx - 2.25, hb + ga * 0.45), (xl, hb + ga * 0.45), r_lab=rl)
    _pos(bx, 7, (-h2 + 0.6, hb * 0.6), (xl, hb * 0.6 - 0.2), r_lab=rl)
    _pos(bx, 8, (-gh + 0.6, -tc * 0.5), (xl, -3.4), r_lab=rl)
    _pos(bx, 9, (xf + 3.2, -tc - flt - 4.5), (xf + 9.0, -tc - flt - 4.5), r_lab=rl)
    bx.set_xlim(-h2 - 6.0, h2 + 14.5)
    bx.set_ylim(-13.0, 16.0)
    panel_letter(fig, ra[0] + ra[2] / 2, 0.04, "а)")
    panel_letter(fig, rb[0] + rb[2] / 2, 0.04, "б)")
    return save(fig, path)


# ====================================================================== рис. 2: фото
def fig_photos(path):
    from PIL import Image
    ims = []
    turn = {90: Image.Transpose.ROTATE_90, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_270}
    for name, rot in PHOTOS:
        im = Image.open(PHOTO_DIR / name).convert("RGBA")
        if rot:
            im = im.transpose(turn[int(rot)])
        a = np.asarray(im)[..., 3]
        ys, xs = np.nonzero(a > 8)
        im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        ims.append(bg.convert("RGB"))
    W, gap, lab = TW_IN, 0.22, 0.24
    asp = [im.width / im.height for im in ims]
    hh = 1.36                                            # высота крайних кадров, дюймы; вид сбоку на остальную ширину
    ws = [hh * asp[0], 0.0, hh * asp[2]]
    ws[1] = W - 2 * gap - ws[0] - ws[2]
    hs = [hh, ws[1] / asp[1], hh]
    H = hh + lab
    fig = plt.figure(figsize=(W, H))
    x = 0.0
    letters = "абвг"
    for k, (im, w, h_) in enumerate(zip(ims, ws, hs)):
        tgt = (max(1, int(round(w * DPI))), max(1, int(round(h_ * DPI))))
        imr = im.resize(tgt, Image.LANCZOS)
        ax = fig.add_axes([x / W, (lab + (hh - h_) / 2) / H, w / W, h_ / H])
        ax.imshow(np.asarray(imr), interpolation="none")
        ax.axis("off")
        panel_letter(fig, (x + w / 2) / W, lab * 0.45 / H, letters[k] + ")")
        x += w + gap
    return save(fig, path), [im.size for im in ims]


# ====================================================================== рис. 3: K_стU
def fig_vswr(path, X):
    run, fm, km = X["xf"], X["fm"], X["km"]
    lo = math.floor(fm.min() / F0 * 100 + 1e-9) / 100.0
    hi = math.ceil(fm.max() / F0 * 100 - 1e-9) / 100.0
    W, H = TW_IN, 1.85
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.075, 0.44 / H, 0.905, 1 - 0.44 / H - 0.05 / H])
    style_ax(ax)
    shade_band(ax)
    ax.axhline(K_REQ, color=C_REQ, lw=0.9, ls=(0, (6, 3)), zorder=2)
    sc = (run.f / F0 >= lo - 0.005) & (run.f / F0 <= hi + 0.005)
    ax.plot(run.f[sc] / F0, run.K[sc], color=C_CALC, lw=1.4, ls=DASH, zorder=4)
    ax.plot(fm / F0, km, color=C_MEAS, lw=1.5, zorder=5)
    ff0_axis(ax, lo, hi, 0.01, 0.005)
    ymax = 2.0
    ax.set_ylim(1.0, ymax)
    ax.yaxis.set_major_locator(MultipleLocator(0.1))
    ax.yaxis.set_minor_locator(MultipleLocator(0.05))
    ax.yaxis.set_major_formatter(tfmt(1))
    ax.set_ylabel(KSTU, labelpad=3)
    # подписи
    lab = Labeler(ax)
    lab.curve(run.f[sc] / F0, run.K[sc])
    lab.curve(fm / F0, km)
    lab.curve(np.array([lo, hi]), np.array([K_REQ, K_REQ]), soft=True)
    tb = ax.text(F0 / F0, ymax - 0.03, "рабочая полоса", ha="center", va="top", fontsize=8.5, color=INK2)
    lab.artist(tb)
    hl = [Line2D([], [], color=C_CALC, lw=1.4, ls=DASH), Line2D([], [], color=C_MEAS, lw=1.5),
          Line2D([], [], color=C_REQ, lw=0.9, ls=(0, (6, 3)))]
    lab.legend(hl, ["расчёт", "измерение", "требование " + KSTU + " ≤ " + fc(K_REQ, 1)],
               [("upper left", (x_, 0.985)) for x_ in (0.62, 0.58, 0.66, 0.54, 0.70)] +
               [("upper center", (0.5, 0.86)), ("upper right", (0.99, 0.985))],
               handlelength=2.6, borderaxespad=0.2, labelspacing=0.35)
    pts = []
    for mn in X["meas_min"]:
        pts.append((mn["f"] / F0, mn["y"], fc(mn["y"], 2), C_MEAS))
    for mn in X["calc_min"]:
        pts.append((mn["f"] / F0, mn["y"], fc(mn["y"], 2), C_CALC))
    pts.append((X["meas_max_band"][1] / F0, X["meas_max_band"][0], fc(X["meas_max_band"][0], 2), C_MEAS))
    pts.append((X["calc_max_band"][1] / F0, X["calc_max_band"][0], fc(X["calc_max_band"][0], 2), C_CALC))
    for x, y, _, col in pts:
        ax.plot([x], [y], "o", ms=3.0, color=col, zorder=7)
        lab.point(x, y, rad=2.5)
    for x, y, t, col in pts:
        lab.place((x, y), t, cands_label(), color=col)
    return save(fig, path)


# ====================================================================== рис. 4: КЭ и КУ/КНД
def _panel_ke(ax, X, show_legend=True, outside=False):
    run = X["xf"]
    style_ax(ax)
    shade_band(ax)
    ax.axhline(KE_REQ, color=C_REQ, lw=0.9, ls=(0, (6, 3)), zorder=2)
    lo, hi = 0.94, 1.06
    s = (run.fa / F0 >= lo - 0.005) & (run.fa / F0 <= hi + 0.005)
    ax.plot(run.fa[s] / F0, run.ke_axis[s], color=C_CALC, lw=1.4, zorder=5)
    ax.plot(run.fa[s] / F0, run.ke_cone[s], color=C_CALC, lw=1.2, ls=DASH, zorder=4)
    q = np.array([v["f"] for v in X["ke_full"]])
    r = np.array([v["ke"] for v in X["ke_full"]])
    sel = (q / F0 >= lo - 1e-6) & (q / F0 <= hi + 1e-6)
    ax.plot(q[sel] / F0, r[sel], "o", ms=3.6, mfc="white", mec=C_CALC, mew=0.9, zorder=6)
    if X.get("ke_meas") is not None:
        km = X["ke_meas"]
        ax.plot(km[:, 0] / F0, km[:, 1], "s", ms=3.6, color=C_MEAS, zorder=7)
    ff0_axis(ax, lo, hi, 0.02, 0.01)
    ax.set_ylim(0.0, 1.06)
    ax.yaxis.set_major_locator(MultipleLocator(0.1))
    ax.yaxis.set_major_formatter(tfmt(1))
    ax.set_ylabel("КЭ", labelpad=3)
    lab = Labeler(ax)
    lab.curve(run.fa[s] / F0, run.ke_axis[s])
    lab.curve(run.fa[s] / F0, run.ke_cone[s])
    lab.curve(np.array([lo, hi]), np.array([KE_REQ, KE_REQ]), soft=True)
    for x_, y_ in zip(q[sel] / F0, r[sel]):
        lab.point(x_, y_, rad=3.0)
    if X.get("ke_meas") is not None:
        for x_, y_ in X["ke_meas"]:
            lab.point(x_ / F0, y_, rad=3.5)
    # подпись требования у линии, у края, где нет кривых
    tr = None
    for xx, ha in ((hi - 0.002, "right"), (lo + 0.002, "left")):
        dy = 3.2 / max(ax.get_window_extent(lab.r).height, 1.0) * ax.figure.dpi / 72.0 * 1.06   # 3,2 пт в единицах оси
        tr = ax.text(xx, KE_REQ + dy, "требование", ha=ha, va="bottom", fontsize=8.0, color=C_REQ)
        bb = tr.get_window_extent(lab.r).padded(0.8)
        if lab.free(bb):
            lab.boxes.append(bb)
            break
        tr.remove()
        tr = None
    if tr is None:
        NOTES.append("подпись требования КЭ не нашла места")
    hl = [Line2D([], [], color=C_CALC, lw=1.4), Line2D([], [], color=C_CALC, lw=1.2, ls=DASH),
          Line2D([], [], ls="none", marker="o", ms=3.6, mfc="white", mec=C_CALC, mew=0.9)]
    labs = ["на оси", r"при $\theta$ = 45° (8 направлений)", r"в конусе $\theta$ ≤ 45°"]
    if X.get("ke_meas") is not None:
        hl.append(Line2D([], [], ls="none", marker="s", ms=3.6, color=C_MEAS))
        labs.append("измерение на оси")
    if show_legend and outside:
        ax.legend(hl, labs, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, handlelength=2.0,
                  labelspacing=0.25, borderaxespad=0.2, fontsize=8.0, handletextpad=0.5, columnspacing=1.0)
    elif show_legend:
        lab.legend(hl, labs, [("lower center", (x_, 0.0)) for x_ in (0.51, 0.53, 0.49, 0.55, 0.47)] +
                   [("upper left", (0.0, 1.0)), ("upper right", (1.0, 1.0))],
                   handlelength=1.7, labelspacing=0.15, borderaxespad=0.2, fontsize=7.5, handletextpad=0.5,
                   borderpad=0.1)
    pk = X["ke_axis_peak"]
    ax.plot([pk["f"] / F0], [pk["v"]], "o", ms=2.6, color=C_CALC, zorder=7)
    lab.point(pk["f"] / F0, pk["v"], rad=2.2)
    lab.place((pk["f"] / F0, pk["v"]), fc(pk["v"], 2), cands_label(), color=C_CALC)
    # наименьший КЭ в конусе на f0 (главное число для сравнения с требованием): подпись сбоку от точки
    k0 = int(np.argmin(np.abs(q - F0)))
    side = [(s_ * d_, dy) for dy in (0.0, -4.0, 4.0, -8.0) for d_ in (9, 13, 18, 24) for s_ in (1, -1)]
    lab.place((q[k0] / F0, r[k0]), fc(r[k0], 2), side + cands_below(), color=C_CALC)


def _panel_gain(ax, X, show_legend=True, outside=False):
    gs = X["gains"]
    q = np.array([g["f"] for g in gs]) / F0
    G = np.array([g["G_real"] for g in gs])
    D = np.array([g["D"] for g in gs])
    style_ax(ax)
    shade_band(ax)
    ax.plot(q, D, color=C_CALC, lw=1.2, ls=DASH, marker="o", ms=3.2, mfc="white", mec=C_CALC, mew=0.9, zorder=5)
    ax.plot(q, G, color=C_CALC, lw=1.4, marker="o", ms=3.2, mfc=C_CALC, mec=C_CALC, zorder=6)
    if X.get("ku_meas") is not None:
        km = X["ku_meas"]
        ax.plot(km[:, 0] / F0, km[:, 1], "s", ms=3.6, color=C_MEAS, zorder=7)
    lo = math.floor(q.min() * 100 - 0.5) / 100.0
    hi = math.ceil(q.max() * 100 + 0.5) / 100.0
    ff0_axis(ax, lo, hi, 0.02, 0.01)
    ymin = math.floor(min(G.min(), D.min()) - 0.5)
    ymax = math.ceil(max(G.max(), D.max()) + 0.8)
    ax.set_ylim(ymin, ymax)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_minor_locator(MultipleLocator(0.5))
    ax.yaxis.set_major_formatter(tfmt(0))
    ax.set_ylabel(r"$D_R$, $G_R$, дБи", labelpad=3)
    lab = Labeler(ax)
    lab.curve(q, D)
    lab.curve(q, G)
    for x_, y1, y2 in zip(q, D, G):
        lab.point(x_, y1, rad=3.0)
        lab.point(x_, y2, rad=3.0)
    if X.get("ku_meas") is not None:
        for x_, y_ in X["ku_meas"]:
            lab.point(x_ / F0, y_, rad=3.5)
    hl = [Line2D([], [], color=C_CALC, lw=1.2, ls=DASH, marker="o", ms=3.2, mfc="white", mec=C_CALC, mew=0.9),
          Line2D([], [], color=C_CALC, lw=1.4, marker="o", ms=3.2)]
    labs = [r"КНД $D_R$", r"КУ $G_R$"]
    if X.get("ku_meas") is not None:
        hl.append(Line2D([], [], ls="none", marker="s", ms=3.6, color=C_MEAS))
        labs.append("КУ, измерение")
    if show_legend and outside:
        ax.legend(hl, labs, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, handlelength=2.2,
                  labelspacing=0.25, borderaxespad=0.2, fontsize=8.0, handletextpad=0.5, columnspacing=1.0)
    elif show_legend:
        lab.legend(hl, labs, [("lower center", (0.5, 0.0)), ("lower center", (0.55, 0.0)),
                              ("lower right", (1.0, 0.0)), ("upper right", (1.0, 1.0))],
                   handlelength=2.4, labelspacing=0.25, borderaxespad=0.3, fontsize=8.0)
    gd = X["gain_f0"]
    k0 = int(np.argmin(np.abs(q - 1.0)))
    lab.place((q[k0], D[k0]), fc(gd["D"], 1), cands_label(), color=C_CALC)
    lab.place((q[k0], G[k0]), fc(gd["G_real"], 1), cands_below(), color=C_CALC)


def fig_ar_gain(path, X):
    outside = True                                       # легенды над графиками: внутри при этой высоте места нет
    H0 = 1.9                                             # высота без внешних легенд, дюймы
    W, H = TW_IN, H0 + 0.33
    hgt = (H0 - 0.60 - 0.06) / H
    bot = 0.60 / H
    fig = plt.figure(figsize=(W, H))
    a1 = fig.add_axes([0.075, bot, 0.405, hgt])
    a2 = fig.add_axes([0.585, bot, 0.405, hgt])
    _panel_ke(a1, X, outside=outside)
    _panel_gain(a2, X, outside=outside)
    panel_letter(fig, 0.2775, 0.085 / H, "а)")
    panel_letter(fig, 0.7875, 0.085 / H, "б)")
    return save(fig, path)


# ====================================================================== рис. 5: ДН
def _dn_panel(ax, cut, show_y, title, meas=None, xmaj=60):
    th = cut["th"]
    nrm = cut["Rmax_all"]
    R, Lc = db10(cut["R"] / nrm), db10(cut["L"] / nrm)
    style_ax(ax)
    ax.axhline(-3.0, color=MUTED, lw=0.8, ls=DOT, zorder=2)
    if meas is not None and meas.get("R") is None:
        # измерены только две линейные составляющие без фазы: сравнивается суммарная мощность
        S = db10((cut["R"] + cut["L"]) / (cut["R"] + cut["L"]).max())
        ax.plot(th, S, color=INK, lw=1.3, zorder=5)
        R = S
    else:
        ax.plot(th, R, color=C_CALC, lw=1.4, zorder=5)
        ax.plot(th, Lc, color=C_X, lw=1.1, ls=DASH, zorder=4)
    b = hpbw(th, R)
    if b["w"] is not None:
        ax.annotate("", xy=(b["left"], b["lvl"]), xytext=(b["right"], b["lvl"]), zorder=7,
                    arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=0.7, shrinkA=0, shrinkB=0, mutation_scale=6))
        ax.text(0.5 * (b["left"] + b["right"]), b["lvl"] - 1.4, W05, fontsize=9, ha="center", va="top", color=INK,
                zorder=8, bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"))
    if meas is not None:
        keys = (("R", C_CALC, "o"), ("L", C_X, "^")) if meas.get("R") is not None else (("S", INK, "s"),)
        for key, col, mk in keys:
            ax.plot(meas["th"], meas[key], ls="none", marker=mk, ms=2.6, mfc="white", mec=col, mew=0.7, zorder=6)
    ax.set_xlim(-180, 180)
    ax.xaxis.set_major_locator(MultipleLocator(xmaj))
    ax.xaxis.set_minor_locator(MultipleLocator(15 if xmaj <= 60 else 30))
    ax.xaxis.set_major_formatter(tfmt(0))
    ax.set_ylim(-40, 2)
    ax.yaxis.set_major_locator(MultipleLocator(10))
    ax.yaxis.set_minor_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(tfmt(0))
    ax.text(176, -3.0 + 0.6, MINUS + "3 дБ", ha="right", va="bottom", fontsize=8, color=INK2, zorder=8,
            bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none"))
    ax.set_xlabel(r"$\theta$, град", labelpad=2)
    if show_y:
        ax.set_ylabel(r"$F(\theta)$, дБ", labelpad=2)
    if title:
        ax.set_title(title, fontsize=9, pad=3)
    return b


def ke_cut(run, q, jp):
    """КЭ вдоль сечения jp из cuts.npz на частоте q: θ, КЭ, мощности правой и левой КП (в единицах поля²)."""
    c = run.cuts
    kf = int(np.argmin(np.abs(c["freqs"] - q)))
    er, el = run.circ(c["Et"][kf, jp], c["Ep"][kf, jp])
    a, b = np.abs(er), np.abs(el)
    return c["theta"], (a - b) / (a + b + 1e-30), a ** 2, b ** 2


def _ke_theta_panel(ax, run):
    """КЭ от θ на f0 в четырёх сечениях: конус |θ| ≤ 45° выделен фоном, требование показано линией."""
    c = run.cuts
    style_ax(ax)
    ax.axvspan(-CONE, CONE, color=BANDC, lw=0, zorder=0)
    ax.axhline(KE_REQ, color=C_REQ, lw=0.9, ls=(0, (6, 3)), zorder=2)
    sty = [(C_CALC, "-", 1.4), (C_CALC, DASH, 1.1), (C_X, "-", 1.3), (C_X, DASH, 1.1)]
    hl, labs = [], []
    for jp, p0 in enumerate(c["phis"]):
        th, ke, _, _ = ke_cut(run, F0, jp)
        sel = np.abs(th) <= 90
        col, ls, lw = sty[jp % len(sty)]
        ax.plot(th[sel], ke[sel], color=col, ls=ls, lw=lw, zorder=4 + jp)
        hl.append(Line2D([], [], color=col, ls=ls, lw=lw))
        labs.append(r"$\varphi$ = %d°" % int(round(p0)))
    ax.set_xlim(-90, 90)
    ax.xaxis.set_major_locator(MultipleLocator(45))
    ax.xaxis.set_minor_locator(MultipleLocator(15))
    ax.xaxis.set_major_formatter(tfmt(0))
    ax.set_ylim(0.0, 1.0)
    ax.yaxis.set_major_locator(MultipleLocator(0.2))
    ax.yaxis.set_minor_locator(MultipleLocator(0.1))
    ax.yaxis.set_major_formatter(tfmt(1))
    ax.set_xlabel(r"$\theta$, град", labelpad=2)
    ax.set_ylabel("КЭ", labelpad=2)
    ax.legend(hl, labs, loc="lower center", bbox_to_anchor=(0.55, 0.0), ncol=2, fontsize=8.0, handlelength=1.8,
              columnspacing=0.8, labelspacing=0.2, borderaxespad=0.3, handletextpad=0.5)


def fig_patterns(path, X):
    run = X["xf"]
    W, H = TW_IN, 2.05
    fig = plt.figure(figsize=(W, H))
    bot, top = 0.57 / H, 0.24 / H
    hgt = 1 - bot - top
    pos = ([0.068, bot, 0.255, hgt], [0.378, bot, 0.255, hgt], [0.722, bot, 0.265, hgt])
    for k, (p, p0) in enumerate(zip(pos[:2], (0, 90))):
        ax = fig.add_axes(p)
        _dn_panel(ax, run.cut(F0, p0), k == 0, None, xmaj=90)
        panel_letter(fig, p[0] + p[2] / 2, 0.085 / H, "%s) " % "аб"[k] + r"$\varphi$ = %d°" % p0, fs=9.5)
    ax = fig.add_axes(pos[2])
    _ke_theta_panel(ax, run)
    panel_letter(fig, pos[2][0] + pos[2][2] / 2, 0.085 / H, "в)", fs=9.5)
    hl = [Line2D([], [], color=C_CALC, lw=1.4), Line2D([], [], color=C_X, lw=1.1, ls=DASH)]
    fig.legend(hl, ["правая КП (основная)", "левая КП (кроссполяризационная)"], loc="upper center", ncol=2,
               bbox_to_anchor=((pos[0][0] + pos[1][0] + pos[1][2]) / 2, 1.0), handlelength=2.6, columnspacing=2.0,
               borderaxespad=0.15)
    return save(fig, path)


# ====================================================================== измеренные ДН (резерв)
def _num(s):
    return float(s.strip().replace(",", "."))


def read_dn_file(p):
    """Файл измеренной ДН (формат в МЕРИТЬ_ДН_README.txt): возвращает dict(kind, th, cols)."""
    lines = [ln for ln in Path(p).read_text(encoding="utf-8-sig").splitlines() if ln.strip() and not ln.startswith("#")]
    head = lines[0]
    sep = ";" if ";" in head else ("\t" if "\t" in head else ",")
    hdr = [h.strip().lower() for h in head.split(sep)]
    rows = []
    for ln in lines[1:]:
        parts = ln.split(sep)
        if sep == "," and len(parts) > len(hdr):        # запятая-разделитель с десятичной запятой не допускается
            raise ValueError("%s: при разделителе «,» десятичная запятая недопустима" % Path(p).name)
        rows.append([_num(x) for x in parts[:len(hdr)]])
    a = np.array(rows, float)
    th = a[:, 0]
    th = np.where(th > 180, th - 360, th)
    o = np.argsort(th)
    a, th = a[o], th[o]
    names = hdr[1:]
    if set(names) >= {"r", "l"}:
        kind = "RL"
    elif set(names) >= {"pmax", "pmin"}:
        kind = "PMAXMIN"
    elif set(names) >= {"e1", "e2"}:
        kind = "LIN2"
    else:
        raise ValueError("%s: неизвестные столбцы %s" % (Path(p).name, hdr))
    cols = {n: a[:, 1 + i] for i, n in enumerate(names)}
    return dict(kind=kind, th=th, cols=cols)


def meas_dn_levels(d):
    """Уровни правой и левой КП (или суммы) в дБ к максимуму основной составляющей (или суммы)."""
    c = d["cols"]
    if d["kind"] == "RL":
        R, L = c["r"], c["l"]
    elif d["kind"] == "PMAXMIN":
        a, b = 10 ** (c["pmax"] / 20.0), 10 ** (c["pmin"] / 20.0)
        R, L = 20 * np.log10((a + b) / 2), 20 * np.log10(np.maximum((a - b) / 2, 1e-15))
    else:
        S = 10 * np.log10(10 ** (c["e1"] / 10.0) + 10 ** (c["e2"] / 10.0))
        return dict(th=d["th"], R=None, L=None, S=S - S.max(), kind=d["kind"])
    m = R.max()
    S = 10 * np.log10(10 ** (R / 10.0) + 10 ** (L / 10.0))
    return dict(th=d["th"], R=R - m, L=L - m, S=S - S.max(), kind=d["kind"])


def collect_dn_meas(dn_dir):
    out = []
    for p in sorted(Path(dn_dir).glob("f*_phi*.csv")):
        m = re.fullmatch(r"f(\d+)_phi(\d+)\.csv", p.name, flags=re.I)
        if not m:
            NOTES.append("файл ДН %s: имя не по образцу f<МГц>_phi<град>.csv, пропущен" % p.name)
            continue
        try:
            d = read_dn_file(p)
        except (ValueError, IndexError, OSError) as e:
            NOTES.append("файл ДН %s не прочитан: %s" % (p.name, e))
            continue
        out.append(dict(f=int(m.group(1)) / 1000.0, phi=int(m.group(2)), file=p.name, lv=meas_dn_levels(d)))
    return out


def fig_patterns_meas(path, X, meas):
    run = X["xf"]
    keys = sorted({(m_["f"], m_["phi"]) for m_ in meas})
    fr = sorted({k[0] for k in keys})
    ph = sorted({k[1] for k in keys})
    nr, nc = len(fr), len(ph)
    W = TW_IN
    ph_h = 1.75
    n_leg = (4 if any(m_["lv"].get("R") is not None for m_ in meas) else 0) + \
            (2 if any(m_["lv"].get("R") is None for m_ in meas) else 0)
    H = 0.35 + nr * (ph_h + 0.55) + 0.25 + 0.17 * (math.ceil(n_leg / 4) - 1)
    fig = plt.figure(figsize=(W, H))
    res = []
    lw_ = (1 - 0.08 - 0.012 - (nc - 1) * 0.07) / nc
    for i, q in enumerate(fr):
        for j, p0 in enumerate(ph):
            mm = next((m_ for m_ in meas if m_["f"] == q and m_["phi"] == p0), None)
            if mm is None:
                continue
            y0 = 0.35 + i * (ph_h + 0.55)
            ax = fig.add_axes([0.08 + j * (lw_ + 0.07), 1 - (y0 + ph_h) / H, lw_, ph_h / H])
            cut = run.cut(q, p0) if run.cuts is not None and np.min(np.abs(run.cuts["freqs"] - q)) < 1e-4 else None
            lv = mm["lv"]
            if cut is not None:
                nrm = cut["R"].max()
                cutn = dict(cut)
                cutn["Rmax_all"] = nrm
                _dn_panel(ax, cutn, j == 0, r"%s, $\varphi$ = %d°" % ((FF0 + " = " + fc(q / F0, 3)), p0), meas=lv)
            else:
                style_ax(ax)
                for key, col, mk in (("R", C_CALC, "o"), ("L", C_X, "^"), ("S", INK, "s")):
                    if lv.get(key) is not None:
                        ax.plot(lv["th"], lv[key], ls="none", marker=mk, ms=2.6, mfc="white", mec=col, mew=0.7)
                ax.set_xlim(-180, 180)
                ax.set_ylim(-40, 2)
                ax.set_title(r"%s, $\varphi$ = %d° (нет расчёта)" % (FF0 + " = " + fc(q / F0, 3), p0), fontsize=9)
            main = lv["R"] if lv.get("R") is not None else lv["S"]
            b = hpbw(lv["th"], main)
            calc_main = None
            if cut is not None:
                calc_main = (db10(cut["R"] / cut["R"].max()) if lv.get("R") is not None else
                             db10((cut["R"] + cut["L"]) / (cut["R"] + cut["L"]).max()))
            res.append(dict(f=q, phi=p0, file=mm["file"], kind=lv["kind"], hpbw=b["w"],
                            calc_hpbw=(hpbw(cut["th"], calc_main)["w"] if cut is not None else None),
                            ke0=(None if lv.get("L") is None else _ke_from_rl(lv, 0.0))))
    hl, labs = [], []
    if any(m_["lv"].get("R") is not None for m_ in meas):
        hl += [Line2D([], [], color=C_CALC, lw=1.4), Line2D([], [], color=C_X, lw=1.1, ls=DASH),
               Line2D([], [], ls="none", marker="o", ms=3, mfc="white", mec=C_CALC),
               Line2D([], [], ls="none", marker="^", ms=3, mfc="white", mec=C_X)]
        labs += ["расчёт, правая КП", "расчёт, левая КП", "измерение, правая КП", "измерение, левая КП"]
    if any(m_["lv"].get("R") is None for m_ in meas):
        hl += [Line2D([], [], color=INK, lw=1.3), Line2D([], [], ls="none", marker="s", ms=3, mfc="white", mec=INK)]
        labs += ["расчёт, сумма R + L", "измерение, сумма двух линейных"]
    fig.legend(hl, labs, loc="lower center", ncol=min(4, len(hl)), bbox_to_anchor=(0.5, 0.0), handlelength=2.2,
               columnspacing=1.2, fontsize=8)
    save(fig, path)
    return res


def _ke_from_rl(lv, th0):
    i = int(np.argmin(np.abs(lv["th"] - th0)))
    a, b = 10 ** (lv["R"][i] / 20), 10 ** (lv["L"][i] / 20)
    return float((a - b) / (a + b))


def read_opt_series(p, kind):
    """Необязательные измерения: ku.csv (f_GHz;G_dBi) или ke.csv (f_GHz;KE либо f_GHz;AR_dB)."""
    if not Path(p).exists():
        return None
    lines = [ln for ln in Path(p).read_text(encoding="utf-8-sig").splitlines() if ln.strip() and not ln.startswith("#")]
    sep = ";" if ";" in lines[0] else ("\t" if "\t" in lines[0] else ",")
    hdr = [h.strip().lower() for h in lines[0].split(sep)]
    a = np.array([[_num(x) for x in ln.split(sep)[:2]] for ln in lines[1:]], float)
    if kind == "ke" and len(hdr) > 1 and hdr[1].startswith("ar"):
        a[:, 1] = 10 ** (-np.abs(a[:, 1]) / 20.0)
    return a


# ====================================================================== README измерений ДН
README_DN = """ИЗМЕРЕНИЕ ДИАГРАММ НАПРАВЛЕННОСТИ ДЛЯ СТАТЬИ (формат файлов для paper_figs.py)

Куда класть. Папка C:\\WORK\\patch24\\paper_air\\data\\dn_meas\\. После того как файлы положены, запустить
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" C:\\WORK\\patch24\\paper_air\\paper_figs.py
Скрипт нарисует figs\\fig6_patterns_meas.png (расчёт и измерение на одних осях) и допишет в data\\facts.json раздел
meas_dn (ширина луча по уровню -3 дБ, КЭ в зените, сравнение с расчётом).

Имя файла. f<частота, МГц>_phi<угол φ, град>.csv, например f2450_phi0.csv, f2450_phi90.csv, f2400_phi0.csv,
f2500_phi90.csv. Расчёт есть для частот 2250, 2300, 2350, 2400, 2425, 2450, 2475, 2500, 2550, 2600, 2650 МГц
и сечений φ = 0, 45, 90, 135°. Обязательный минимум для статьи: 2450 МГц, φ = 0 и 90°. Желательно ещё 2400 и 2500 МГц.

Оси антенны. Начало координат в центре патча, ось z по нормали к патчу (от земли к патчу), ось x от центра к точке
питания (к разъёму SMA, смещение 9 мм), ось y по ключевому отверстию платы. Сечение φ = 0° это плоскость xz,
φ = 90° это плоскость yz. Угол θ отсчитывается от оси z. В файле θ от -180 до 180° (отрицательные θ это
полуплоскость φ + 180°) или от 0 до 360° (скрипт сам переведёт 181...359° в -179...-1°). Шаг любой, лучше 2-5°.

Содержимое. Первая строка заголовок, дальше числа. Разделитель «;» (тогда десятичная запятая или точка) или
табуляция; при разделителе «,» только десятичная точка. Строки, начинающиеся с #, пропускаются.
Уровни в дБ относительно любого общего опорного уровня внутри файла (скрипт сам нормирует к максимуму).
Возможны три вида записи, вид определяется по заголовку:

1) Две круговые составляющие (вспомогательная антенна правой и левой круговой поляризации или пересчёт):
     theta;R;L
     -180;-21,3;-10,2
     ...
   R это уровень правой КП, L левой КП, дБ.

2) Вращаемая линейная антенна (в каждой точке θ снимается наибольший и наименьший уровень за оборот):
     theta;Pmax;Pmin
   Пересчёт: большая ось a = 10^(Pmax/20), малая b = 10^(Pmin/20), |E_R| = (a + b)/2, |E_L| = (a - b)/2,
   основной считается правая КП (направление вращения амплитудными измерениями не определяется, оно задано
   конструкцией). КЭ = b/a. В задней полусфере, где по расчёту преобладает левая КП, этот пересчёт меняет R и L
   местами, поэтому сравнивать по нему R и L имеет смысл в передней полусфере (|θ| < 90°).

3) Две ортогональные линейные составляющие без фазы (например, вспомогательная антенна в положениях 0 и 90°):
     theta;E1;E2
   По ним сравнивается только суммарная мощность |E_R|^2 + |E_L|^2 (правую и левую КП без фазы не разделить).

Необязательные файлы в той же папке:
   ku.csv   f_GHz;G_dBi      КУ правой КП в зените (например, методом замещения), точки ложатся на график КУ и КНД
                             (figs\\fig4_ar_gain.png, панель б);
   ke.csv   f_GHz;KE         КЭ на оси, точки ложатся на график КЭ (figs\\fig4_ar_gain.png, панель а); вместо КЭ можно
                             дать осевое отношение a/b в дБ: заголовок f_GHz;AR_dB, пересчёт КЭ = 10^(-AR/20).

Рекомендации к измерению. Дальняя зона: расстояние не меньше 2L²/λ (L это наибольший размер раскрыва) и нескольких
длин волн; для рупора с раскрывом 150 мм на 2,45 ГГц это около 0,4 м, с учётом размера исследуемой антенны лучше
1 м и больше. Кабель от разъёма SMA отводить вниз, по оси z, ферритовая защёлка на кабель у разъёма (как в расчёте
с кабелем 150 мм). Отметить в файле (строкой с #) вспомогательную антенну, расстояние, дату.
"""


# ====================================================================== числа для текста
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT_DEF))
    ap.add_argument("--dn-dir", default=None, help="папка измеренных ДН (по умолчанию <out>\\data\\dn_meas)")
    args = ap.parse_args()
    out = Path(args.out)
    figd, datd = out / "figs", out / "data"
    figd.mkdir(parents=True, exist_ok=True)
    datd.mkdir(parents=True, exist_ok=True)
    dn_dir = Path(args.dn_dir) if args.dn_dir else datd / "dn_meas"
    dn_dir.mkdir(parents=True, exist_ok=True)
    (datd / "МЕРИТЬ_ДН_README.txt").write_text(README_DN, encoding="utf-8")

    F = json.loads(PARAMS.read_text(encoding="utf-8"))
    xf = Run(RUN_XF, "расчёт, сверхмелкая сетка")
    co = Run(RUN_CO, "расчёт, грубая сетка")
    fi = Run(RUN_FI, "расчёт, мелкая сетка") if (USE_FINE and (RUN_FI / "data.npz").exists()) else None
    for k in ("h", "hb", "ga", "td", "G", "S", "rsh", "eps", "tand", "xf", "rd", "Lx", "Ly", "c", "fl", "Lcx", "hand"):
        for r in (xf, co) + ((fi,) if fi else ()):
            pv = r.m.get("params", {}).get(k)
            if pv is not None and abs(float(pv) - float(F[k])) > 1e-9:
                ERRORS.append("%s: параметр %s = %s, в final_air.json %s" % (r.name, k, pv, F[k]))
    G = geometry(F)
    fm, km = read_meas_csv(MEAS_CSV)
    tf = parse_text_facts()
    S = {}
    S["model"] = "Параметры модели и изделия: %s" % PARAMS
    S["gerber"] = "Фотошаблоны платы пакета изделия (01_Gerber_Rezonit), центр платы в начале координат: %s" % GERBER
    S["calc"] = ("Расчёт CST Studio Suite 2026, временная область, гекса-сетка %s (сверхмелкая), модель с разъёмом SMA "
                 "и коаксиальным кабелем 150 мм, порт на конце кабеля; FR4 ε = %s, tgδ = %s; расчёт %s: %s" % (
                     xf.mesh_text(), fc(F["eps"], 1), fc(F["tand"], 3), xf.date.strftime("%d.%m.%Y"), RUN_XF))
    S["calc_coarse"] = "Тот же расчёт на грубой сетке (%s): %s" % (co.mesh_text(), RUN_CO)
    if fi:
        S["calc_fine"] = "Тот же расчёт на мелкой сетке (%s): %s" % (fi.mesh_text(), RUN_FI)
    S["meas"] = ("Измерение K_стU изготовленного образца векторным анализатором цепей (%s), кривая оцифрована с "
                 "фотографии экрана, шаг 1 МГц: %s" % (tf.get("meas_date", "дата не найдена"), MEAS_CSV))
    S["passport"] = "Паспорт изделия: %s" % PASSPORT
    S["readme"] = "Описание измерения: %s" % SAMPLE_README
    S["derived"] = "Вычислено этим скриптом из величин выше (формула в поле note)"

    lam0 = C0 / (F0 * 1e9) * 1000.0
    hb, ga, td, h = float(F["hb"]), float(F["ga"]), float(F["td"]), float(F["h"])
    eps = float(F["eps"])
    eps_eq = h / (hb / eps + ga / 1.0 + td / eps)
    facts = {}
    facts["_info"] = {
        "script": str(Path(__file__).resolve()), "generated": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
        "legend": ("Каждое число: v – значение, u – единицы, t – готовый текст (десятичная запятая, половина "
                   "округляется вверх, минус U+2212), src – ключ источника из _sources, note – пояснение. "
                   "Частоты даны и в ГГц/МГц, и в долях f0 (поля *_ff0): на графиках только f/f0."),
        "rules": ("В тексте статьи не упоминать имена прогонов и пути; коэффициент стоячей волны обозначать K_стU; "
                  "без длинного тире; числа брать из t."),
    }
    facts["_sources"] = S
    facts["f0"] = ent(F0, "ГГц", 2, "model", note="центральная частота рабочей полосы")
    facts["lambda0"] = ent(lam0, "мм", 1, "derived", note="λ0 = c/f0")
    facts["band"] = {"lo": ent(BAND[0], "ГГц", 2, "passport"), "hi": ent(BAND[1], "ГГц", 2, "passport"),
                     "lo_ff0": ent(BAND[0] / F0, "", 3, "derived"), "hi_ff0": ent(BAND[1] / F0, "", 3, "derived"),
                     "width_mhz": ent(mhz(BAND[1]) - mhz(BAND[0]), "МГц", 0, "passport"),
                     "width_pct": ent(100 * (BAND[1] - BAND[0]) / F0, "%", 1, "derived", note="от f0")}
    facts["z_line"] = ent(Z_LINE, "Ом", 0, "model", note="волновое сопротивление линии передачи (нормировка порта)")
    facts["f0_step_mhz"] = ent(F0 * 10.0, "МГц", 1, "derived", note="0,01·f0: цена деления оси f/f0 на графиках")
    facts["req"] = {"kstu_max": ent(K_REQ, "", 1, "passport", note="K_стU в рабочей полосе не более"),
                    "ke_min": ent(KE_REQ, "", 1, "passport",
                                  note="КЭ не менее 0,6-0,7 в конусе ±45° (взят верхний порог 0,7)"),
                    "ke_min_ar_db": ent(-20 * math.log10(KE_REQ), "дБ", 1, "derived",
                                        note="осевое отношение (большая ось к малой), отвечающее порогу КЭ"),
                    "ke_min_low": ent(0.6, "", 1, "passport", note="нижний порог требования к КЭ"),
                    "cone_deg": ent(CONE, "град", 0, "passport", note="полуугол конуса для КЭ")}
    # --- геометрия
    var = G.get("variants", [])
    so = G.get("standoffs", [])
    geo = {
        "board_side": ent(G.get("board", F["S"]), "мм", 0, "gerber", note="платы А и Б квадратные"),
        "ground_copper_side": ent(2 * G.get("gnd_half", F["G"] / 2), "мм", 1, "gerber",
                                  note="медь земли на нижней стороне платы А, отступ от края 0,3 мм; в модели земля 55×55"),
        "patch_side": ent(G.get("L", F["Lx"]), "мм", 1, "gerber"),
        "corner_leg": ent(G.get("c", F["c"]), "мм", 1, "gerber", note="катет срезанного угла"),
        "corner_area_ratio": ent(G.get("c", F["c"]) ** 2 / G.get("L", F["Lx"]) ** 2, "", 4, "derived",
                                 note="ΔS/S = 2·(c²/2)/L², доля срезанной площади"),
        "feed_x": ent(G.get("disc", (F["xf"],))[0], "мм", 0, "gerber", note="смещение точки питания от центра по оси x"),
        "disc_d": ent(G.get("disc", (0, 0, 2 * F["rd"]))[2], "мм", 1, "gerber",
                      note="диск ёмкостной связи на нижней стороне платы Б, без отверстия в патче"),
        "pin_d": ent(2 * float(F.get("rp", 0.635)), "мм", 2, "model", note="штырь питания (жила SMA) в модели"),
        "pin_height": ent(hb + ga, "мм", 1, "model", note="высота штыря над землёй до диска"),
        "short_d": ent(2 * float(F["rsh"]), "мм", 1, "model", note="центральная закоротка, медный провод"),
        "board_t": ent(hb, "мм", 1, "model", note="толщина плат А и Б (FR4 Tg135)"),
        "air_gap": ent(ga, "мм", 1, "model", note="воздушный зазор, нейлоновые стойки М2,5"),
        "height": ent(h, "мм", 1, "model", note="от земли до патча"),
        "standoff_offset": ent(max(abs(x) for x, _, _ in so) if so else None, "мм", 1, "gerber",
                               note="стойки по углам в точках (±a; ±a) от центра"),
        "standoff_spacing": ent(2 * max(abs(x) for x, _, _ in so) if so else None, "мм", 0, "gerber"),
        "standoff_hole_d": ent(so[0][2] if so else None, "мм", 1, "gerber"),
        "standoff_tol": ent(tf.get("standoff_tol"), "мм", 1, "passport", note="допуск высоты стоек ±"),
        "key_hole_d": ent(G["key"][0][2] if G.get("key") else None, "мм", 1, "gerber", note="ключ на оси y"),
        "gnd_clearance_d": ent(next((d for x, y, d in G.get("gnd_clear", []) if abs(y) < 1e-6 and x > 1), None), "мм", 1,
                               "gerber", note="вырез меди земли вокруг жилы SMA"),
        "sma_flange": ent(float(F.get("fl", 12.7)), "мм", 1, "model", note="фланец SMA 12,7×12,7"),
        "cable_len": ent(float(F["Lcx"]), "мм", 0, "model", note="кабель в модели до порта"),
        "eps": ent(eps, "", 1, "model", note="FR4 Tg135 (Резонит), ε на 2,45 ГГц принята 4,5"),
        "tand": ent(float(F["tand"]), "", 3, "model"),
        "eps_eq_series": ent(eps_eq, "", 2, "derived",
                             note="ε_экв = h/(h_А/ε + h_возд + h_Б/ε): слои под патчем как последовательные конденсаторы"),
        "patch_lambda": ent(G.get("L", F["Lx"]) / lam0, "", 3, "derived", note="L/λ0"),
        "height_lambda": ent(h / lam0, "", 4, "derived", note="h/λ0"),
        "board_lambda": ent(G.get("board", F["S"]) / lam0, "", 3, "derived", note="сторона земли/λ0"),
        "patch_variants": [ent(v["L"], "мм", 2, "gerber", corner=ent(v["c"], "мм", 2, "gerber")) for v in var],
        "variant_step_mm": ent(round(max(abs(v["L"] - G.get("L", F["Lx"])) for v in var), 3) if var else None, "мм", 1,
                               "gerber", note="шаг стороны патча между вариантами плат"),
        "variant_step_pct": ent(round(100 * max(abs(v["L"] / G.get("L", F["Lx"]) - 1) for v in var), 3) if var else None,
                                "%", 0, "gerber"),
        "variant_step_mhz": ent(5.0 * math.floor(F0 * 1000.0 * max(abs(v["L"] / G.get("L", F["Lx"]) - 1) for v in var)
                                                 / 5.0 + 0.5) if var else None, "МГц", 0, "derived",
                                note="сдвиг частот мод при шаге стороны (той же доли f0, округление до 5 МГц)"),
        "fr4_energy_share_pct": ent(100.0 * (hb / eps + td / eps) / (hb / eps + ga + td / eps), "%", 0, "derived",
                                    note="доля энергии электрического поля под патчем в слоях FR4 по модели "
                                         "последовательных конденсаторов (как формула для ε_экв)"),
        "eps_sens_mhz_per_0_1": ent(F0 * 1000.0 * 0.5 * ((h / ((hb + td) / (eps + 0.1) + ga)) / eps_eq - 1.0), "МГц", 0,
                                    "derived", note="сдвиг частоты вниз при росте ε на 0,1 (f ~ 1/√ε_экв, без краевого поля)"),
        "standoff_to_corner_mm": ent(round(math.sqrt(2.0) * (max(abs(x) for x, _, _ in so) - G.get("L", F["Lx"]) / 2), 3)
                                     if so else None, "мм", 1, "gerber",
                                     note="от оси стойки до ближайшего (несрезанного) угла патча, по диагонали"),
        "standoffs_in_model": False,
        "variant_note": ("Изготовлены три варианта платы патча (масштаб 0,99, 1,00, 1,01); какой установлен в измеренном "
                         "образце, по фото не определить" if tf.get("variant_unknown") else ""),
        "hand": "правая КП: срезаны углы (+x; -y) и (-x; +y), питание на оси x; поворот платы Б на 90° даёт левую",
        "gerber_vs_model": [{"what": n, "gerber": a, "model": b} for n, a, b in G.get("check", [])],
    }
    facts["geom"] = geo
    # --- метод расчёта
    facts["calc_method"] = {
        "solver": "CST Studio Suite 2026, временная область (метод конечного интегрирования), гекса-сетка",
        "cells": ent(xf.cells, "", 0, "calc"), "steps_per_lambda": ent(xf.mesh.get("nwl"), "", 0, "calc"),
        "cells_coarse": ent(co.cells, "", 0, "calc_coarse"), "steps_coarse": ent(co.mesh.get("nwl"), "", 0, "calc_coarse"),
        "cells_fine": ent(fi.cells if fi else None, "", 0, "calc_fine"),
        "steps_fine": ent(fi.mesh.get("nwl") if fi else None, "", 0, "calc_fine"),
        "solver_min": ent(xf.m.get("t_min"), "мин", 1, "calc", note="время решателя (видеокарта)"),
        "freq_range": [ent(float(xf.f[0]), "ГГц", 1, "calc"), ent(float(xf.f[-1]), "ГГц", 1, "calc")],
        "ff_freqs": [ent(q, "ГГц", 3, "calc") for q in xf.ffq],
        "model_parts": ("две платы FR4 на воздушном зазоре, патч со срезанными углами, диск ёмкостной связи, штырь "
                        "питания, центральная закоротка, фланец SMA и коаксиальный кабель 150 мм с портом на конце; "
                        "медь σ = 5,8·10^7 См/м; открытые границы с запасом пространства"),
        "pol_convention": ("e^{jωt}; E_R = (E_θ + jE_φ)/√2, E_L = (E_θ − jE_φ)/√2; КЭ = (|E_R| − |E_L|)/(|E_R| + |E_L|), "
                           "плюс у правой"),
        "pol_check": ("правая составляющая по формуле совпала с круговой правой составляющей CST в зените на всех "
                      "%d частотах дальнего поля (знак %+d)" % (len(xf.sign_votes), xf.sign)),
        "ke_monitor_vs_probe_max": ent(max(xf.ke_check), "", 4, "calc", note="расхождение КЭ в зените: монитор и зонд"),
        "probes": "КЭ по частоте: зонды дальнего поля на оси и при θ = 45° через 45° по φ (8 направлений)",
        "cone_full": "КЭ по конусу θ ≤ 45° с шагом 5° по θ и φ на частотах мониторов дальнего поля",
        "not_in_model": "нейлоновые стойки и винты, отверстия плат, припой, реальная форма пайки диска и закоротки",
    }
    # --- K_стU расчёт и измерение
    X = dict(xf=xf, fm=fm, km=km)

    def kblock(f, K, src, minima_prom=MIN_PROM):
        b14 = band_at(f, K, K_REQ, "<=")
        b2 = band_at(f, K, 2.0, "<=")
        mx = extreme_in_band(f, K, BAND, np.argmax)
        mins = minima_full(f, K, minima_prom)
        return dict(b14=b14, b2=b2, mx=mx, mins=mins,
                    at={("%.3f" % q): float(np.interp(q, f, K)) for q in CHECK_F})

    kc = kblock(xf.f, xf.K, "calc")
    kco = kblock(co.f, co.K, "calc_coarse")
    kfi = kblock(fi.f, fi.K, "calc_fine") if fi else None
    kmb = kblock(fm, km, "meas")
    for kb in (kc, kco, kfi):                                    # минимумы расчёта в диапазоне измерения
        if kb:
            kb["mins"] = [mn for mn in kb["mins"] if fm.min() <= mn["f"] <= fm.max()]
    X["calc_min"] = kc["mins"]
    X["meas_min"] = kmb["mins"]
    X["calc_max_band"] = kc["mx"]
    X["meas_max_band"] = kmb["mx"]

    def band_ent(b, src):
        if b is None:
            return {"exists": False, "t": "нет"}
        LO, HI = mhz(b["lo"]), mhz(b["hi"])
        return {"exists": True, "lo_ghz": ent(b["lo"], "ГГц", 4, src), "hi_ghz": ent(b["hi"], "ГГц", 4, src),
                "lo_mhz": ent(LO, "МГц", 0, src), "hi_mhz": ent(HI, "МГц", 0, src),
                "width_mhz": ent(HI - LO, "МГц", 0, src, note="разность округлённых границ"),
                "width_pct": ent(100.0 * (HI - LO) / (F0 * 1000.0), "%", 1, src,
                                 note="от f0, по округлённой ширине (границы, ширина и доля согласованы между собой)"),
                "width_exact_mhz": ent((b["hi"] - b["lo"]) * 1000.0, "МГц", 1, src),
                "lo_ff0": ent(b["lo"] / F0, "", 3, src), "hi_ff0": ent(b["hi"] / F0, "", 3, src),
                "t": "%d-%d МГц" % (LO, HI), "t_ff0": "%s-%s" % (fc(b["lo"] / F0, 3), fc(b["hi"] / F0, 3)),
                "edge_of_data": bool(b["lo_open"] or b["hi_open"])}

    def kfacts(kb, src):
        return {"band_le_1_4": band_ent(kb["b14"], src), "band_le_2": band_ent(kb["b2"], src),
                "max_in_band": ent(kb["mx"][0], "", 2, src, f_mhz=ent(mhz(kb["mx"][1]), "МГц", 0, src),
                                   f_ff0=ent(kb["mx"][1] / F0, "", 3, src)),
                "margin_to_req": ent(K_REQ - kb["mx"][0], "", 2, src, note="1,4 минус наибольший K_стU в полосе"),
                "at": {k: ent(v, "", 2, src, f_mhz=mhz(float(k))) for k, v in kb["at"].items()},
                "minima": [ent(mn["y"], "", 2, src, f_mhz=ent(mhz(mn["f"]), "МГц", 0, src),
                               f_ff0=ent(mn["f"] / F0, "", 3, src)) for mn in kb["mins"]]}

    facts["kstu"] = {"calc": kfacts(kc, "calc"), "meas": kfacts(kmb, "meas"),
                     "meas_range": [ent(float(fm.min()), "ГГц", 3, "meas"), ent(float(fm.max()), "ГГц", 3, "meas")],
                     "meas_points": ent(len(fm), "", 0, "meas"),
                     "meas_accuracy": ent(tf.get("accuracy"), "", 2, "passport", note="точность оцифровки по K_стU"),
                     "meas_marker": ({"f_ghz": ent(tf["marker"][0], "ГГц", 4, "readme"),
                                      "screen": ent(tf["marker"][1], "", 3, "readme"),
                                      "digitized": ent(tf["marker"][2], "", 3, "readme"),
                                      "digitized_now": ent(float(np.interp(tf["marker"][0], fm, km)), "", 3, "derived",
                                                           note="интерполяция оцифровки в точке маркера")}
                                     if tf.get("marker") else None),
                     "meas_grid_check": ({"dk": ent(tf["grid_check"][0], "", 3, "readme"),
                                          "df_mhz": ent(tf["grid_check"][1], "МГц", 0, "readme")}
                                         if tf.get("grid_check") else None)}
    # сдвиг измерения относительно расчёта
    b_c, b_m = kc["b14"], kmb["b14"]
    d_lo, d_hi = (b_m["lo"] - b_c["lo"]) * 1000, (b_m["hi"] - b_c["hi"]) * 1000
    shifts = np.arange(-400, 401) * 1e-4                         # шаг 0,1 МГц
    rms = np.array([math.sqrt(np.mean((np.interp(fm - s, xf.f, xf.K) - km) ** 2)) for s in shifts])
    ib = int(np.argmin(rms))
    i0 = int(np.argmin(np.abs(shifts)))
    lsq_mhz = rhu(abs(shifts[ib]) * 1000) * (-1 if shifts[ib] < 0 else 1)
    g_meas = (kmb["mx"][0] - 1.0) / (kmb["mx"][0] + 1.0)
    facts["kstu"]["shift"] = {
        "lo_edge_mhz": ent(d_lo, "МГц", 0, "derived", note="нижний край полосы K_стU ≤ 1,4: измерение минус расчёт"),
        "hi_edge_mhz": ent(d_hi, "МГц", 0, "derived", note="верхний край: измерение минус расчёт"),
        "mean_edges_mhz": ent((d_lo + d_hi) / 2, "МГц", 0, "derived"),
        "mean_edges_pct": ent((d_lo + d_hi) / 2 / (F0 * 1000) * 100, "%", 2, "derived", note="от f0"),
        "width_diff_mhz": ent((b_m["hi"] - b_m["lo"] - (b_c["hi"] - b_c["lo"])) * 1000, "МГц", 0, "derived",
                              note="ширина полосы: измерение минус расчёт"),
        "lsq_mhz": ent(lsq_mhz, "МГц", 0, "derived", exact=round(float(shifts[ib] * 1000), 1),
                       note="сдвиг s, при котором расчётная кривая K(f − s) ближе всего к измерению (СКО по всему "
                            "диапазону оцифровки; величина зависит от окна подбора)"),
        "lsq_pct": ent(lsq_mhz / (F0 * 1000.0) * 100, "%", 2, "derived", note="от f0, по округлённому сдвигу"),
        "abs_lo_edge_mhz": ent(abs(d_lo), "МГц", 0, "derived", note="модуль сдвига нижнего края"),
        "abs_hi_edge_mhz": ent(abs(d_hi), "МГц", 0, "derived", note="модуль сдвига верхнего края"),
        "gamma_meas_max_in_band": ent(g_meas, "", 2, "derived",
                                      note="|Г| = (K − 1)/(K + 1) при наибольшем измеренном K_стU в рабочей полосе"),
        "hump": ent(float(km[(fm > min(m_["f"] for m_ in kmb["mins"])) & (fm < max(m_["f"] for m_ in kmb["mins"]))].max())
                    if len(kmb["mins"]) >= 2 else None, "", 2, "meas",
                    note="наибольший измеренный K_стU между двумя минимумами"),
        "rms_before": ent(float(rms[i0]), "", 3, "derived", note="СКО расхождения K_стU без сдвига"),
        "rms_after": ent(float(rms[ib]), "", 3, "derived", note="СКО после сдвига"),
    }
    # --- КЭ
    def keblock(r):
        pk_i = int(np.argmax(r.ke_axis))
        pc_i = int(np.argmax(r.ke_cone))
        out = dict(axis_peak=dict(f=float(r.fa[pk_i]), v=float(r.ke_axis[pk_i])),
                   cone_peak=dict(f=float(r.fa[pc_i]), v=float(r.ke_cone[pc_i])),
                   ax07=band_at(r.fa, r.ke_axis, 0.7, ">="), ax06=band_at(r.fa, r.ke_axis, 0.6, ">="),
                   co07=band_at(r.fa, r.ke_cone, 0.7, ">="), co06=band_at(r.fa, r.ke_cone, 0.6, ">="),
                   co05=band_at(r.fa, r.ke_cone, 0.5, ">="),
                   axis_at={("%.3f" % q): float(np.interp(q, r.fa, r.ke_axis)) for q in CHECK_F},
                   cone_at={("%.3f" % q): float(np.interp(q, r.fa, r.ke_cone)) for q in CHECK_F},
                   ax_min_band=extreme_in_band(r.fa, r.ke_axis, BAND, np.argmin),
                   co_min_band=extreme_in_band(r.fa, r.ke_cone, BAND, np.argmin))
        full = []
        for k, q in enumerate(r.ffq):
            v, t_, p_ = r.ke_cone_full(k)
            full.append(dict(f=float(q), ke=v, th=t_, ph=p_, zen=r.ke_zenith(k)))
        out["full"] = full
        return out

    ke = keblock(xf)
    keco = keblock(co)
    kefi = keblock(fi) if fi else None
    X["ke_axis_peak"], X["ke_cone_peak"], X["ke_full"] = ke["axis_peak"], ke["cone_peak"], ke["full"]

    def kefacts(kb, src):
        return {
            "axis_peak": ent(kb["axis_peak"]["v"], "", 2, src, f_mhz=ent(mhz(kb["axis_peak"]["f"]), "МГц", 0, src),
                             f_ff0=ent(kb["axis_peak"]["f"] / F0, "", 3, src)),
            "cone45_peak": ent(kb["cone_peak"]["v"], "", 2, src, f_mhz=ent(mhz(kb["cone_peak"]["f"]), "МГц", 0, src),
                               f_ff0=ent(kb["cone_peak"]["f"] / F0, "", 3, src),
                               note="худший из 8 направлений θ = 45° (через 45° по φ)"),
            "axis_ge_0_7": band_ent(kb["ax07"], src), "axis_ge_0_6": band_ent(kb["ax06"], src),
            "cone45_ge_0_7": band_ent(kb["co07"], src), "cone45_ge_0_6": band_ent(kb["co06"], src),
            "cone45_ge_0_5": band_ent(kb["co05"], src),
            "axis_min_in_band": ent(kb["ax_min_band"][0], "", 2, src, f_mhz=mhz(kb["ax_min_band"][1])),
            "cone45_min_in_band": ent(kb["co_min_band"][0], "", 2, src, f_mhz=mhz(kb["co_min_band"][1])),
            "axis_at": {k: ent(v, "", 2, src, f_mhz=mhz(float(k))) for k, v in kb["axis_at"].items()},
            "cone45_at": {k: ent(v, "", 2, src, f_mhz=mhz(float(k))) for k, v in kb["cone_at"].items()},
            "cone_full": [ent(v["ke"], "", 2, src, f_mhz=mhz(v["f"]), f_ff0=ent(v["f"] / F0, "", 3, src),
                              worst_dir={"theta": v["th"], "phi": v["ph"]}, zenith=ent(v["zen"], "", 2, src))
                          for v in kb["full"]],
        }

    facts["ke"] = {"calc": kefacts(ke, "calc"),
                   "req_met_in_cone": bool(ke["co07"] is not None and ke["co07"]["lo"] <= BAND[0] and
                                           ke["co07"]["hi"] >= BAND[1]),
                   "note": ("КЭ = b/a (малая ось к большой) = (|E_R| − |E_L|)/(|E_R| + |E_L|); "
                            "кроссполяризация в зените L/R = 20lg((1 − КЭ)/(1 + КЭ)) дБ"),
                   "xpol_zenith_f0_db": ent(20 * math.log10((1 - ke["full"][int(np.argmin(np.abs(xf.ffq - F0)))]["zen"]) /
                                                            (1 + ke["full"][int(np.argmin(np.abs(xf.ffq - F0)))]["zen"])),
                                            "дБ", 1, "derived", note="левая КП относительно правой в зените на f0")}
    # КЭ в конусе в рабочей полосе (полный просмотр на частотах дальнего поля) и на кольце θ = 45°
    kf0 = int(np.argmin(np.abs(xf.ffq - F0)))
    full_in = [v for v in ke["full"] if BAND[0] - 1e-6 <= v["f"] <= BAND[1] + 1e-6]
    full_f0 = ke["full"][kf0]
    ps = xf.pol_split(kf0)
    c0 = xf.cuts
    jz = int(np.argmin(np.abs(c0["theta"])))
    ja, jb = int(np.argmin(np.abs(c0["theta"] - CONE))), int(np.argmin(np.abs(c0["theta"] + CONE)))
    kcf = int(np.argmin(np.abs(c0["freqs"] - F0)))
    et0, ep0 = c0["Et"][kcf, 0], c0["Ep"][kcf, 0]                 # сечение φ = 0°
    facts["ke"]["cone"] = {
        "note": ("наименьший КЭ по всему конусу θ ≤ 45° (сетка 5° по θ и φ) на частотах дальнего поля: главное число "
                 "для сравнения с требованием; кривая по восьми зондам пропускает худшее направление"),
        "f0": ent(full_f0["ke"], "", 2, "calc", theta=ent(full_f0["th"], "град", 0, "calc"),
                  phi=ent(full_f0["ph"], "град", 0, "calc")),
        "band_min": ent(min(v["ke"] for v in full_in), "", 2, "calc"),
        "band_max": ent(max(v["ke"] for v in full_in), "", 2, "calc"),
        "at_lo": ent(next(v["ke"] for v in full_in if abs(v["f"] - BAND[0]) < 1e-6), "", 2, "calc"),
        "at_hi": ent(next(v["ke"] for v in full_in if abs(v["f"] - BAND[1]) < 1e-6), "", 2, "calc"),
        "n_freqs_in_band": len(full_in),
        "ring45_min": ent(ps["ring_min"], "", 2, "calc", phi=ent(ps["ring_min_phi"], "град", 0, "calc"),
                          note="КЭ на кольце θ = 45° на f0: наименьший по φ"),
        "ring45_max": ent(ps["ring_max"], "", 2, "calc", phi=ent(ps["ring_max_phi"], "град", 0, "calc")),
        "odd_only_min": ent(ps["odd_min"], "", 2, "derived",
                            note="наименьший КЭ в конусе на f0, если оставить часть поля, нечётную относительно "
                                 "поворота на 180° вокруг оси z (горизонтальные токи патча)"),
        "even_level_db": ent(ps["even_db"], "дБ", 0, "derived",
                             note="наибольший при θ = 45° уровень чётной части поля (вертикальные токи) относительно "
                                  "полного поля на оси"),
        "cut0_Et_plus": ent(abs(et0[ja]) / abs(et0[jz]), "", 2, "calc", note="|Eθ(θ = +45°)|/|Eθ(0)| в сечении φ = 0°"),
        "cut0_Et_minus": ent(abs(et0[jb]) / abs(et0[jz]), "", 2, "calc", note="|Eθ(θ = −45°)|/|Eθ(0)|"),
        "cut0_Ep_plus": ent(abs(ep0[ja]) / abs(ep0[jz]), "", 2, "calc", note="|Eφ(θ = +45°)|/|Eφ(0)|"),
        "cut0_Ep_minus": ent(abs(ep0[jb]) / abs(ep0[jz]), "", 2, "calc"),
    }
    if abs(ps["full_min"] - full_f0["ke"]) > 1e-6:
        ERRORS.append("разложение поля в конусе: наименьший КЭ %s против %s" % (fc(ps["full_min"], 3),
                                                                             fc(full_f0["ke"], 3)))
    # ожидаемый КЭ образца на оси, если его моды смещены так же, как края полосы согласования (оценка, не измерение)
    ax07 = ke["ax07"]
    pr = sorted([float(np.interp(BAND[1] - d_ / 1000.0, xf.fa, xf.ke_axis)) for d_ in (d_lo, d_hi)])
    facts["ke"]["sample_estimate"] = {
        "note": ("оценка для образца: расчётная кривая КЭ на оси, сдвинутая на величину сдвига краёв полосы K_стU ≤ 1,4 "
                 "(полоса при общем сдвиге по подбору кривой, КЭ на верхней частоте рабочей полосы при сдвигах "
                 "нижнего и верхнего краёв); КЭ образца не измерялся"),
        "band_lo_mhz": ent(mhz(ax07["lo"] + lsq_mhz / 1000.0), "МГц", 0, "derived"),
        "band_hi_mhz": ent(mhz(ax07["hi"] + lsq_mhz / 1000.0), "МГц", 0, "derived"),
        "axis_at_hi_min": ent(pr[0], "", 2, "derived"), "axis_at_hi_max": ent(pr[1], "", 2, "derived"),
    } if ax07 else None
    # --- две ортогональные моды (подгонка поля в зените)
    md = xf.two_mode_fit()
    if md["maxerr"] > 0.05:
        NOTES.append("двухмодовая модель описывает поле в зените с ошибкой %s" % fc(md["maxerr"], 3))
    facts["modes"] = {
        "note": ("Подгонка отношения проекций поля в зените на диагонали патча E_v/E_u (диагональ v проходит через "
                 "срезанные углы) моделью двух резонансов:E_v/E_u = a·(1 + jQ_u(f/f_u − f_u/f))/(1 + jQ_v(f/f_v − f_v/f)); "
                 "круговая поляризация при |E_v/E_u| = 1 и сдвиге фаз 90°, КЭ на оси = tg(Δψ/2) при равных амплитудах"),
        "f_u": ent(md["fu"], "ГГц", 3, "calc", f_mhz=ent(mhz(md["fu"]), "МГц", 0, "calc"),
                   f_ff0=ent(md["fu"] / F0, "", 3, "calc"), note="мода вдоль диагонали без срезов"),
        "f_v": ent(md["fv"], "ГГц", 3, "calc", f_mhz=ent(mhz(md["fv"]), "МГц", 0, "calc"),
                   f_ff0=ent(md["fv"] / F0, "", 3, "calc"), note="мода вдоль диагонали со срезами (укорочена)"),
        "split_pct": ent(100 * (md["fv"] - md["fu"]) / F0, "%", 1, "calc", note="(f_v − f_u)/f0"),
        "Q_u": ent(md["Qu"], "", 1, "calc", note="нагруженная добротность"),
        "Q_v": ent(md["Qv"], "", 1, "calc"),
        "amp_ratio": ent(md["a"], "", 3, "calc", note="множитель a модели"),
        "f_equal_amp": ent(md["f_eq"], "ГГц", 4, "calc", f_mhz=ent(mhz(md["f_eq"]), "МГц", 0, "calc"),
                           f_ff0=ent(md["f_eq"] / F0, "", 3, "calc"), note="частота равных амплитуд мод"),
        "dphase_equal_amp": ent(md["dphi_eq"], "град", 0, "calc", note="сдвиг фаз мод на этой частоте (нужно 90°)"),
        "ke_equal_amp": ent(md["ke_eq"], "", 2, "derived", note="tg(Δψ/2): КЭ на оси, который даёт этот сдвиг фаз"),
        "dphase_max": ent(md["phmax"], "град", 0, "calc", f_mhz=ent(mhz(md["f_phmax"]), "МГц", 0, "calc")),
        "fit_rms": ent(md["rms"], "", 3, "derived", note="СКО подгонки (комплексное отношение)"),
        "fit_maxerr": ent(md["maxerr"], "", 3, "derived"),
        "data": [{"f_mhz": mhz(q), "abs": ent(a_, "", 3, "calc"), "arg_deg": ent(p_, "град", 1, "calc")}
                 for q, a_, p_ in md["data"]],
    }
    facts["modes"]["Q_u"]["note"] = "полная (собственная) добротность моды с учётом излучения и потерь"
    # резерв по срезу: по модели двух мод расщепление увеличено до условия КП 1/√(Qu·Qv) при той же средней частоте
    qg = math.sqrt(md["Qu"] * md["Qv"])
    fc_ = 0.5 * (md["fu"] + md["fv"])
    need = F0 / qg
    mk_now = model_ke(md["fu"], md["fv"], md["Qu"], md["Qv"], md["a"])
    mk_opt = model_ke(fc_ - need / 2, fc_ + need / 2, md["Qu"], md["Qv"], md["a"])
    facts["modes"]["split_need_pct"] = ent(100.0 / qg, "%", 1, "derived", note="условие КП: 1/√(Q_u·Q_v)")
    facts["modes"]["half_inv_q_pct"] = ent(50.0 / qg, "%", 1, "derived",
                                           note="1/(2√(Q_u·Q_v)): доля срезанной площади по классическому условию")
    facts["modes"]["corner_area_pct"] = ent(100.0 * geo["corner_area_ratio"]["v"], "%", 1, "derived",
                                            note="доля срезанной площади патча ΔS/S")
    facts["modes"]["model_now"] = {
        "peak": ent(mk_now["peak"], "", 2, "derived"),
        "width_07_mhz": ent((mk_now["band"]["hi"] - mk_now["band"]["lo"]) * 1000 if mk_now["band"] else None, "МГц", 0,
                            "derived", note="полоса КЭ ≥ 0,7 на оси по модели двух мод при найденных параметрах")}
    facts["modes"]["model_opt_split"] = {
        "note": "та же модель при расщеплении, равном условию КП (резерв увеличения среза)",
        "peak": ent(mk_opt["peak"], "", 2, "derived"),
        "width_07_mhz": ent((mk_opt["band"]["hi"] - mk_opt["band"]["lo"]) * 1000 if mk_opt["band"] else None, "МГц", 0,
                            "derived")}
    # --- схема входного сопротивления: штырь, диск, два контура (подгонка к расчётному комплексному Г)
    ffit = xf.feed_fit(md)
    c_flat = 8.8541878128e-12 * eps * math.pi * (2 * float(F["rd"]) * 1e-3) ** 2 / 4.0 / (td * 1e-3)
    xc_flat = 1.0 / (2 * math.pi * F0 * 1e9 * c_flat)
    facts["feed"] = {
        "note": ("Z2 = R0 + j(ωL − 1/(ωC)) + R_u/(1 + jξ_u) + R_v/(1 + jξ_v), частоты и добротности мод из подгонки поля "
                 "на оси; подгонка к расчётному Г в полосе %s-%s ГГц без R0 и с R0. Реактивности штыря и диска по "
                 "отдельности определяются неуверенно (разброс между вариантами), их разность на f0 устойчива"
                 % (fc(FIT_BAND[0], 2), fc(FIT_BAND[1], 2))),
        "variants": [{"with_r0": v["with_r0"], "L_nH": ent(v["L_nH"], "нГн", 1, "derived"),
                      "C_pF": ent(v["C_pF"], "пФ", 2, "derived"), "X_pin": ent(v["XL"], "Ом", 0, "derived"),
                      "X_disc": ent(v["XC"], "Ом", 0, "derived"), "X_net": ent(v["net"], "Ом", 0, "derived"),
                      "R0": ent(v["R0"], "Ом", 1, "derived"), "tau_ns": ent(v["tau_ns"], "нс", 3, "derived"),
                      "rms": ent(v["rms"], "", 3, "derived"), "maxerr": ent(v["maxerr"], "", 3, "derived")}
                     for v in ffit],
        "X_pin_min": ent(min(v["XL"] for v in ffit), "Ом", 0, "derived"),
        "X_pin_max": ent(max(v["XL"] for v in ffit), "Ом", 0, "derived"),
        "X_disc_min": ent(min(v["XC"] for v in ffit), "Ом", 0, "derived"),
        "X_disc_max": ent(max(v["XC"] for v in ffit), "Ом", 0, "derived"),
        "X_net": ent(float(np.mean([v["net"] for v in ffit])), "Ом", 0, "derived",
                     note="остаточная реактивность X_ш − 1/(ωC_д) на f0, среднее двух вариантов"),
        "rms_max": ent(max(v["rms"] for v in ffit), "", 3, "derived"),
        "C_flat_pF": ent(c_flat * 1e12, "пФ", 2, "derived", note="плоский конденсатор диск-патч через плату Б"),
        "X_flat": ent(xc_flat, "Ом", 0, "derived"),
        "R_loss_disc": ent(float(F["tand"]) * xc_flat, "Ом", 1, "derived",
                           note="последовательное сопротивление потерь конденсатора диска tgδ/(ωC_д)"),
        "P_loss_disc_pct": ent(100.0 * float(F["tand"]) * xc_flat / Z_LINE, "%", 0, "derived",
                               note="доля мощности в этом сопротивлении при согласовании на линию"),
    }
    if abs(ffit[0]["net"] - ffit[1]["net"]) > 3.0:
        NOTES.append("остаточная реактивность питания по двум вариантам схемы расходится: %s и %s Ом"
                     % (fc(ffit[0]["net"], 1), fc(ffit[1]["net"], 1)))
    # --- КУ, КНД, КПД
    gs = xf.gains()
    X["gains"] = gs
    g0 = next(g for g in gs if abs(g["f"] - F0) < 1e-4)
    X["gain_f0"] = g0
    inb = [g for g in gs if BAND[0] - 1e-6 <= g["f"] <= BAND[1] + 1e-6]
    facts["gain"] = {
        "note": ("G_R – КУ правой КП в зените с учётом рассогласования (реализованный), D_R – КНД правой КП в зените, "
                 "η – КПД излучения (потери в FR4 и меди), η_полн – с учётом рассогласования, G_R = η_полн·D_R"),
        "per_freq": [{"f_mhz": mhz(g["f"]), "f_ff0": ent(g["f"] / F0, "", 3, "calc"),
                      "G_R": ent(g["G_real"], "дБи", 2, "calc"), "D_R": ent(g["D"], "дБи", 2, "calc"),
                      "G_R_no_mismatch": ent(g["G"], "дБи", 2, "calc"),
                      "eta_rad": ent(g["rad"], "", 3, "calc"), "eta_tot": ent(g["tot"], "", 3, "calc")} for g in gs],
        "G_R_f0": ent(g0["G_real"], "дБи", 1, "calc"), "D_R_f0": ent(g0["D"], "дБи", 1, "calc"),
        "eta_rad_f0": ent(g0["rad"], "", 2, "calc"), "eta_tot_f0": ent(g0["tot"], "", 2, "calc"),
        "G_R_band_min": ent(min(g["G_real"] for g in inb), "дБи", 1, "calc"),
        "G_R_band_max": ent(max(g["G_real"] for g in inb), "дБи", 1, "calc"),
        "D_R_band_min": ent(min(g["D"] for g in inb), "дБи", 1, "calc"),
        "D_R_band_max": ent(max(g["D"] for g in inb), "дБи", 1, "calc"),
        "eta_rad_band": [ent(min(g["rad"] for g in inb), "", 2, "calc"), ent(max(g["rad"] for g in inb), "", 2, "calc")],
        "eta_tot_band": [ent(min(g["tot"] for g in inb), "", 2, "calc"), ent(max(g["tot"] for g in inb), "", 2, "calc")],
        "loss_db_f0": ent(-10 * math.log10(g0["rad"]), "дБ", 2, "derived", note="потери в материалах на f0, -10lg(η)"),
        "G_R_f0_2": ent(g0["G_real"], "дБи", 2, "calc"), "D_R_f0_2": ent(g0["D"], "дБи", 2, "calc"),
        "G_R_band_min_2": ent(min(g["G_real"] for g in inb), "дБи", 2, "calc"),
        "G_R_band_max_2": ent(max(g["G_real"] for g in inb), "дБи", 2, "calc"),
        "mismatch_db_f0": ent(-10 * math.log10(g0["tot"] / g0["rad"]), "дБ", 2, "derived",
                              note="потери на рассогласование на f0: -10lg(η_полн/η)"),
        "mismatch_db_band_max": ent(max(-10 * math.log10(g["tot"] / g["rad"]) for g in inb), "дБ", 2, "derived",
                                    note="наибольшие в рабочей полосе по частотам дальнего поля"),
    }
    chk8 = g0["G_real"] - (g0["D"] + 10 * math.log10(g0["tot"]))
    if abs(chk8) > 0.02:
        NOTES.append("соотношение G_R = η_полн·D_R на f0 расходится на %s дБ" % fc(chk8, 2))
    # --- ДН
    dn = {}
    for q in (2.40, F0, 2.50):
        cut_all = {}
        for p0 in (0, 45, 90, 135):
            c_ = xf.cut(q, p0)
            nrm = c_["Rmax_all"]
            R, Lc = db10(c_["R"] / nrm), db10(c_["L"] / nrm)
            b = hpbw(c_["th"], R)
            inn = np.abs(c_["th"]) <= CONE + 1e-6
            cut_all[str(p0)] = dict(w=b["w"], left=b["left"], right=b["right"], peak=b["peak"],
                                    xmax45=float(Lc[inn].max()),
                                    back_R=float(R[np.abs(c_["th"]) >= 179.5].mean()),
                                    back_L=float(Lc[np.abs(c_["th"]) >= 179.5].mean()))
        c0 = xf.cut(q, 0)
        PR, PL = c0["Rall"], c0["Lall"]
        th = c0["th"]
        i0z = int(np.argmin(np.abs(th)))
        ibk = np.abs(th) >= 179.5
        tot = PR + PL
        fb = 10 * math.log10(tot[:, i0z].mean() / tot[:, ibk].mean())
        back = np.abs(th) > 90
        dn["%.3f" % q] = dict(cuts=cut_all, fb=fb, back_max_tot=float(db10(tot[:, back].max() / tot.max())),
                              back_max_R=float(db10(PR[:, back].max() / PR.max())))
    f0k = "%.3f" % F0
    w_all = [dn[f0k]["cuts"][p]["w"] for p in ("0", "45", "90", "135")]
    facts["dn"] = {
        "note": ("ДН по полным сечениям θ от −180 до 180° (θ < 0 соответствует полуплоскости φ + 180°), нормировка к максимуму "
                 "правой КП по всем сечениям частоты, левая КП в той же нормировке; 2θ0,5р по правой КП по уровню "
                 "-3 дБ от максимума сечения"),
        "per_freq": {k: {"f_ff0": ent(float(k) / F0, "", 3, "calc"),
                         "hpbw": {p: ent(v["w"], "град", 0, "calc") for p, v in d_["cuts"].items()},
                         "xpol_max_cone45_db": {p: ent(v["xmax45"], "дБ", 1, "calc") for p, v in d_["cuts"].items()},
                         "fb_db": ent(d_["fb"], "дБ", 1, "calc", note="полная мощность: зенит к надиру"),
                         "back_max_tot_db": ent(d_["back_max_tot"], "дБ", 1, "calc",
                                                note="наибольший уровень полной мощности в задней полусфере"),
                         "back_max_R_db": ent(d_["back_max_R"], "дБ", 1, "calc",
                                              note="наибольший уровень правой КП в задней полусфере")}
                     for k, d_ in dn.items()},
        "hpbw_f0_min": ent(min(w_all), "град", 0, "calc"), "hpbw_f0_max": ent(max(w_all), "град", 0, "calc"),
        "hpbw_f0_phi0": ent(dn[f0k]["cuts"]["0"]["w"], "град", 0, "calc"),
        "hpbw_f0_phi90": ent(dn[f0k]["cuts"]["90"]["w"], "град", 0, "calc"),
        "hpbw_band_min": ent(min(dn[k]["cuts"][p]["w"] for k in dn for p in dn[k]["cuts"]), "град", 0, "calc",
                             note="по 2,40, 2,45 и 2,50 ГГц и сечениям 0, 45, 90, 135°"),
        "hpbw_band_max": ent(max(dn[k]["cuts"][p]["w"] for k in dn for p in dn[k]["cuts"]), "град", 0, "calc"),
        "xpol_f0_phi0_cone": ent(dn[f0k]["cuts"]["0"]["xmax45"], "дБ", 1, "calc",
                                 note="наибольший уровень левой КП при |θ| ≤ 45° в сечении φ = 0°"),
        "xpol_f0_phi90_cone": ent(dn[f0k]["cuts"]["90"]["xmax45"], "дБ", 1, "calc"),
        "fb_f0": ent(dn[f0k]["fb"], "дБ", 1, "calc", note="отношение вперёд-назад по полной мощности"),
        "back_max_tot_f0": ent(dn[f0k]["back_max_tot"], "дБ", 1, "calc"),
        "back_max_R_f0": ent(dn[f0k]["back_max_R"], "дБ", 1, "calc"),
        "meas_available": False,
    }
    # наклон луча, несимметрия и КЭ вдоль сечений на f0 (для рисунка 5, в и текста)
    cx = xf.cut(F0, 0)
    bx0 = hpbw(cx["th"], db10(cx["R"] / cx["Rmax_all"]))
    bx0["peak_th"] = 0.5 * (bx0["left"] + bx0["right"])           # ось лепестка: середина по уровню половинной мощности
    R0db = db10(cx["R"] / cx["Rmax_all"])
    ia, ib_ = int(np.argmin(np.abs(cx["th"] - CONE))), int(np.argmin(np.abs(cx["th"] + CONE)))
    ke_cuts = {}
    for jp, p0 in enumerate(xf.cuts["phis"]):
        th_, ke_, pr_, pl_ = ke_cut(xf, F0, jp)
        inn = np.abs(th_) <= CONE + 1e-6
        i_ = int(np.flatnonzero(inn)[np.argmin(ke_[inn])])
        ke_cuts[str(int(round(p0)))] = ent(float(ke_[i_]), "", 2, "calc", theta=ent(float(th_[i_]), "град", 0, "calc"))
    th_, ke_, pr_, pl_ = ke_cut(xf, F0, int(np.argmin(np.abs(xf.cuts["phis"] - 90))))
    inn = np.flatnonzero(np.abs(th_) <= CONE + 1e-6)
    ix = int(inn[np.argmax(pl_[inn])])                           # точка наибольшей левой КП в конусе, сечение φ = 90°
    c90 = xf.cut(F0, 90)
    facts["dn"].update({
        "tilt_phi0_deg": ent(abs(bx0["peak_th"]), "град", 0, "calc",
                             note="отклонение оси главного лепестка правой КП (середина по уровню половинной "
                                  "мощности) от оси z в сечении φ = 0° (плоскость xz)"),
        "asym_phi0_45_db": ent(abs(float(R0db[ia] - R0db[ib_])), "дБ", 1, "calc",
                               note="разность уровней правой КП при θ = +45° и −45° в сечении φ = 0°"),
        "ke_cut_min_cone": ke_cuts,
        "xpol_point_phi90": {
            "note": "точка наибольшей левой КП при |θ| ≤ 45° в сечении φ = 90°: уровень правой КП и КЭ в ней",
            "theta": ent(float(th_[ix]), "град", 0, "calc"),
            "R_db": ent(float(db10(c90["R"][ix] / c90["Rmax_all"])), "дБ", 1, "calc"),
            "R_drop_db": ent(abs(float(db10(c90["R"][ix] / c90["Rmax_all"]))), "дБ", 1, "calc"),
            "L_db": ent(float(db10(c90["L"][ix] / c90["Rmax_all"])), "дБ", 1, "calc"),
            "ke": ent(float(ke_[ix]), "", 2, "calc")},
    })
    # --- сравнение сеток
    runs = [("грубая", co, kco, keco), ("мелкая", fi, kfi, kefi), ("сверхмелкая", xf, kc, ke)]
    runs = [r for r in runs if r[1] is not None]
    mc = {"meshes": [{"name": n, "steps_per_lambda": r.mesh.get("nwl"), "cells": r.cells} for n, r, _, _ in runs]}

    def g_at(r, q):
        for g in r.gains():
            if abs(g["f"] - q) < 1e-4:
                return g
        return None
    rows = {}
    for n, r, kb, kb2 in runs:
        g = g_at(r, F0)
        hp = (r.m.get("hpbw") or {}).get(f0k, {})
        rows[n] = dict(k14_lo=mhz(kb["b14"]["lo"]), k14_hi=mhz(kb["b14"]["hi"]), kmax=kb["mx"][0], kmax_f=mhz(kb["mx"][1]),
                       ke_ax_pk_f=mhz(kb2["axis_peak"]["f"]), ke_ax_pk=kb2["axis_peak"]["v"],
                       ke_co_pk_f=mhz(kb2["cone_peak"]["f"]), ke_co_pk=kb2["cone_peak"]["v"],
                       G=g["G_real"] if g else None, D=g["D"] if g else None,
                       hp0=hp.get("0"), hp90=hp.get("90"))
    mc["table"] = {n: {k: (ent(v, "МГц", 0, "calc") if k.endswith(("_lo", "_hi", "_f")) else
                          ent(v, "дБи" if k in ("G", "D") else ("град" if k.startswith("hp") else ""),
                              (0 if k.startswith("hp") else 2), "calc"))
                       for k, v in row.items()} for n, row in rows.items()}
    ref = rows["сверхмелкая"]

    def delta(a):
        o = {}
        for k in ("k14_lo", "k14_hi", "kmax_f", "ke_ax_pk_f", "ke_co_pk_f"):
            o[k + "_mhz"] = ent(ref[k] - a[k], "МГц", 0, "derived")
        for k in ("kmax", "ke_ax_pk", "ke_co_pk"):
            o[k] = ent(ref[k] - a[k], "", 3, "derived")
        for k in ("G", "D"):
            o[k + "_db"] = ent((ref[k] - a[k]) if (ref[k] is not None and a[k] is not None) else None, "дБ", 2, "derived")
        for k in ("hp0", "hp90"):
            o[k + "_deg"] = ent((ref[k] - a[k]) if (ref[k] is not None and a[k] is not None) else None, "град", 1,
                                "derived")
        return o
    mc["delta_coarse_to_xf"] = delta(rows["грубая"])
    if "мелкая" in rows:
        mc["delta_fine_to_xf"] = delta(rows["мелкая"])
    fr_keys = ("k14_lo", "k14_hi", "ke_ax_pk_f", "ke_co_pk_f")
    mc["max_freq_change_coarse_mhz"] = ent(max(abs(ref[k] - rows["грубая"][k]) for k in fr_keys), "МГц", 0, "derived",
                                           note="наибольшее изменение частот (края полосы K_стU ≤ 1,4, пики КЭ) "
                                                "при переходе с грубой на сверхмелкую сетку")
    if "мелкая" in rows:
        mc["max_freq_change_fine_mhz"] = ent(max(abs(ref[k] - rows["мелкая"][k]) for k in fr_keys), "МГц", 0,
                                             "derived", note="то же с мелкой на сверхмелкую сетку")
    hp_ch = [abs(ref[k] - rows["грубая"][k]) for k in ("hp0", "hp90")
             if ref[k] is not None and rows["грубая"][k] is not None]
    mc["change"] = {
        "note": ("изменение величин при сгущении сетки с грубой до сверхмелкой (один и тот же расчёт, меняется только "
                 "сетка); это чувствительность к сетке, а не граница погрешности: сходимость двумя сетками не доказана"),
        "lo_edge_mhz": ent((kc["b14"]["lo"] - kco["b14"]["lo"]) * 1000, "МГц", 0, "derived",
                           note="нижний край полосы K_стU ≤ 1,4, по неокруглённым границам"),
        "hi_edge_mhz": ent((kc["b14"]["hi"] - kco["b14"]["hi"]) * 1000, "МГц", 0, "derived"),
        "kmax": ent(kc["mx"][0] - kco["mx"][0], "", 2, "derived", note="наибольший K_стU в рабочей полосе"),
        "ke_ax_pk": ent(ke["axis_peak"]["v"] - keco["axis_peak"]["v"], "", 2, "derived"),
        "ke_ax_pk_f_mhz": ent((ke["axis_peak"]["f"] - keco["axis_peak"]["f"]) * 1000, "МГц", 0, "derived"),
        "ke_co_pk_f_mhz": ent((ke["cone_peak"]["f"] - keco["cone_peak"]["f"]) * 1000, "МГц", 0, "derived"),
        "G_db": ent(abs(ref["G"] - rows["грубая"]["G"]), "дБ", 2, "derived"),
        "hpbw_deg": ent(max(hp_ch) if hp_ch else None, "град", 0, "derived"),
        "upward": bool(kc["b14"]["lo"] > kco["b14"]["lo"] and kc["b14"]["hi"] > kco["b14"]["hi"] and
                       ke["axis_peak"]["f"] > keco["axis_peak"]["f"]),
    }
    same = {k: v for k, v in xf.m.get("params", {}).items() if k not in ("mesh_xf", "cuts")}
    diff = [k for k, v in same.items() if co.m.get("params", {}).get(k, v) != v]
    if diff:
        ERRORS.append("расчёты на двух сетках различаются не только сеткой: %s" % ", ".join(diff))
    mc["note"] = ("Чувствительность расчёта к сетке: два расчёта одной серии, различаются только настройками сетки. "
                  "Промежуточная сетка из другой серии расчётов в сравнение не входит (USE_FINE)")
    facts["mesh_cmp"] = mc
    # --- измеренные ДН (резерв) и необязательные измерения КУ/КЭ
    X["ku_meas"] = read_opt_series(dn_dir / "ku.csv", "ku")
    X["ke_meas"] = read_opt_series(dn_dir / "ke.csv", "ke")
    dm = collect_dn_meas(dn_dir)
    figs = []
    p1 = fig_construction(figd / "fig1_construction.png", F, G)
    p2, psz = fig_photos(figd / "fig2_photos.png")
    p3 = fig_vswr(figd / "fig3_vswr.png", X)
    p4 = fig_ar_gain(figd / "fig4_ar_gain.png", X)
    p5 = fig_patterns(figd / "fig5_patterns.png", X)
    pos_legend = ("1 – патч, 2 и 7 – платы Б и А, 3 – диск ёмкостной связи, 4 – штырь питания, 5 – закоротка, "
                  "6 – стойка, 8 – земля, 9 – разъём SMA, 10 – ключевое отверстие")
    w_full, w_fig1 = round(TW_IN * 2.54, 1), round(FIG1_IN * 2.54, 1)
    figs.append(dict(id="fig1", file=str(p1), width_cm=w_fig1,
                     title="Конструкция исследуемой антенны",
                     caption=("Конструкция антенны: а) вид сверху, б) разрез плоскостью xz; " + pos_legend +
                              ", u и v – диагонали патча. Размеры в миллиметрах"),
                     positions=pos_legend))
    figs.append(dict(id="fig2", file=str(p2), width_cm=w_full, title="Изготовленный образец",
                     caption=("Образец: а) вид сверху в ориентации рисунка 1, а, б) вид сбоку, в) на коаксиальных "
                              "переходах при измерении"),
                     photos=[n for n, _ in PHOTOS], photo_px=psz))
    figs.append(dict(id="fig3", file=str(p3), width_cm=w_full, title="K_стU: расчёт и измерение",
                     caption=("K_стU исследуемой антенны: расчёт и измерение (серым выделена рабочая полоса, подписаны "
                              "минимумы и наибольшие значения в ней)")))
    figs.append(dict(id="fig4", file=str(p4), width_cm=w_full, title="КЭ, КУ и КНД",
                     caption=("Расчёт: а) КЭ на оси, наименьший из восьми направлений θ = 45° и наименьший во всём "
                              "конусе θ ≤ 45° (на частотах дальнего поля), б) КНД D_R и КУ G_R правой КП на оси, КУ "
                              "с учётом рассогласования")))
    figs.append(dict(id="fig5", file=str(p5), width_cm=w_full, title="ДН на f0",
                     caption=("Расчёт на частоте f0: а), б) нормированные ДН в плоскостях xz и yz (левая КП в той же "
                              "нормировке, 2θ0,5р – ширина главного лепестка), в) КЭ в четырёх сечениях (фон – конус "
                              "|θ| ≤ %s°, штриховая линия – требование %s)"
                              % (fc(CONE, 0), fc(KE_REQ, 1)))))
    if dm:
        p6 = figd / "fig6_patterns_meas.png"
        res = fig_patterns_meas(p6, X, dm)
        facts["dn"]["meas_available"] = True
        facts["meas_dn"] = [{"f_mhz": mhz(r["f"]), "phi": r["phi"], "file": r["file"], "kind": r["kind"],
                             "hpbw": ent(r["hpbw"], "град", 0, "meas"), "hpbw_calc": ent(r["calc_hpbw"], "град", 0, "calc"),
                             "ke_zenith": ent(r["ke0"], "", 2, "meas")} for r in res]
        figs.append(dict(id="fig6", file=str(p6), width_cm=16.5, title="ДН: расчёт и измерение",
                         caption="Диаграммы направленности: расчёт (линии) и измерение (точки)"))
    else:
        old = figd / "fig6_patterns_meas.png"
        if old.exists():
            old.unlink()
    if X.get("ku_meas") is not None:
        facts["meas_ku"] = [{"f_ghz": ent(a, "ГГц", 3, "meas"), "G": ent(b, "дБи", 1, "meas")} for a, b in X["ku_meas"]]
    if X.get("ke_meas") is not None:
        facts["meas_ke"] = [{"f_ghz": ent(a, "ГГц", 3, "meas"), "ke": ent(b, "", 2, "meas")} for a, b in X["ke_meas"]]
    facts["figures"] = figs
    # --- сводка ключевых чисел (строки собраны из полей выше)
    K_, KE_, GN, DN_, MD = facts["kstu"], facts["ke"]["calc"], facts["gain"], facts["dn"], facts["modes"]

    def bt(b):
        return "%s (%s МГц, %s %%)" % (b["t"], b["width_mhz"]["t"], b["width_pct"]["t"]) if b.get("exists") else "нет"
    full_f0 = next(e for e in KE_["cone_full"] if abs(e["f_mhz"] - mhz(F0)) < 1)
    facts["key"] = [
        {"what": "K_стU в рабочей полосе, наибольший: измерение / расчёт (требование не более %s)" % fc(K_REQ, 1),
         "t": "%s на %s МГц / %s на %s МГц" % (K_["meas"]["max_in_band"]["t"], K_["meas"]["max_in_band"]["f_mhz"]["t"],
                                            K_["calc"]["max_in_band"]["t"], K_["calc"]["max_in_band"]["f_mhz"]["t"])},
        {"what": "Полоса K_стU ≤ 1,4: измерение", "t": bt(K_["meas"]["band_le_1_4"])},
        {"what": "Полоса K_стU ≤ 1,4: расчёт", "t": bt(K_["calc"]["band_le_1_4"])},
        {"what": "Сдвиг измерения относительно расчёта",
         "t": "%s и %s МГц по краям полосы, %s МГц по подбору кривой (%s %% от f0)" % (
             K_["shift"]["lo_edge_mhz"]["t"], K_["shift"]["hi_edge_mhz"]["t"], K_["shift"]["lsq_mhz"]["t"],
             K_["shift"]["lsq_pct"]["t"])},
        {"what": "Минимумы K_стU: измерение",
         "t": " и ".join("%s на %s МГц" % (m_["t"], m_["f_mhz"]["t"]) for m_ in K_["meas"]["minima"])},
        {"what": "Минимумы K_стU: расчёт (в диапазоне измерения)",
         "t": " и ".join("%s на %s МГц" % (m_["t"], m_["f_mhz"]["t"]) for m_ in K_["calc"]["minima"])},
        {"what": "КЭ на оси: наибольший; полоса КЭ ≥ 0,7",
         "t": "%s на %s МГц; %s" % (KE_["axis_peak"]["t"], KE_["axis_peak"]["f_mhz"]["t"], bt(KE_["axis_ge_0_7"]))},
        {"what": "КЭ в конусе 45° (требование не менее %s): наименьший по всему конусу на f0; в рабочей полосе; "
                 "по 8 направлениям (максимум кривой)" % fc(KE_REQ, 1),
         "t": "%s; %s-%s; %s на %s МГц" % (full_f0["t"], facts["ke"]["cone"]["band_min"]["t"],
                                         facts["ke"]["cone"]["band_max"]["t"], KE_["cone45_peak"]["t"],
                                         KE_["cone45_peak"]["f_mhz"]["t"])},
        {"what": "КУ G_R / КНД D_R правой КП в зените на f0", "t": "%s / %s дБи" % (GN["G_R_f0"]["t"], GN["D_R_f0"]["t"])},
        {"what": "КУ G_R в рабочей полосе", "t": "%s-%s дБи" % (GN["G_R_band_min"]["t"], GN["G_R_band_max"]["t"])},
        {"what": "КПД излучения на f0", "t": GN["eta_rad_f0"]["t"]},
        {"what": "2θ0,5р на f0 (сечения 0, 45, 90, 135°)", "t": "%s-%s°" % (DN_["hpbw_f0_min"]["t"], DN_["hpbw_f0_max"]["t"])},
        {"what": "Отношение вперёд-назад на f0", "t": "%s дБ" % DN_["fb_f0"]["t"]},
        {"what": "Левая КП в зените на f0 относительно правой", "t": "%s дБ" % facts["ke"]["xpol_zenith_f0_db"]["t"]},
        {"what": "Изменение частот при сгущении сетки (чувствительность к сетке, не граница погрешности)",
         "t": "до %s МГц" % facts["mesh_cmp"]["max_freq_change_coarse_mhz"]["t"]},
        {"what": "Две ортогональные моды: частоты, добротности, сдвиг фаз при равных амплитудах",
         "t": "%s и %s МГц, Q %s и %s, %s°" % (MD["f_u"]["f_mhz"]["t"], MD["f_v"]["f_mhz"]["t"], MD["Q_u"]["t"],
                                              MD["Q_v"]["t"], MD["dphase_equal_amp"]["t"])},
    ]
    facts["notes"] = list(NOTES)
    txt = json.dumps(facts, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    if "\u2014" in txt:
        ERRORS.append("facts.json: длинное тире")
    if "КСВН" in txt:
        ERRORS.append("facts.json: «КСВН»")
    (datd / "facts.json").write_text(txt, encoding="utf-8")
    # --- сводка
    print("рисунки:", ", ".join(Path(f["file"]).name for f in figs))
    print("K_стU расчёт: полоса %s, макс. в полосе %s; измерение: полоса %s, макс. %s" % (
        facts["kstu"]["calc"]["band_le_1_4"]["t"], facts["kstu"]["calc"]["max_in_band"]["t"],
        facts["kstu"]["meas"]["band_le_1_4"]["t"], facts["kstu"]["meas"]["max_in_band"]["t"]))
    print("сдвиг: края %s/%s МГц, СКО-подбор %s МГц" % (facts["kstu"]["shift"]["lo_edge_mhz"]["t"],
                                                         facts["kstu"]["shift"]["hi_edge_mhz"]["t"],
                                                         facts["kstu"]["shift"]["lsq_mhz"]["t"]))
    print("КЭ: ось пик %s, конус пик %s; КУ %s дБи, КНД %s дБи; 2θ0,5р на f0 %s-%s°" % (
        facts["ke"]["calc"]["axis_peak"]["t"], facts["ke"]["calc"]["cone45_peak"]["t"], facts["gain"]["G_R_f0"]["t"],
        facts["gain"]["D_R_f0"]["t"], facts["dn"]["hpbw_f0_min"]["t"], facts["dn"]["hpbw_f0_max"]["t"]))
    for n in NOTES:
        print("ЗАМЕЧАНИЕ:", n)
    for e in ERRORS:
        print("ОШИБКА:", e)
    return 2 if ERRORS else (1 if NOTES else 0)


if __name__ == "__main__":
    sys.exit(main())
