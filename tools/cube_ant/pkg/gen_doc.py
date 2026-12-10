# -*- coding: utf-8 -*-
r"""Пакет антенны B8 + B3 на верхней грани металлического ящика (семейство cube_ant): 04_Характеристики и ПАСПОРТ.txt.

  python gen_doc.py <тег> <папка пакета> [--tol=т1,т2] [--chk=т1,т2] [--no-auto]

Источник чисел только файлы расчёта C:\WORK\cube_ant\runs\<тег>\ (metrics.json с params, s11.npz, ff.npz) и такие же
файлы проверочных расчётов этого тега. Проверочные расчёты находятся сами по params.desc, где после имени тега стоит
двоеточие или пробел:
  «... проверка <тег>: ...»  допуск (соглашение panel\S1\s1tol.py: ε, толщина плат, подтрав, зазоры);
  «... <тег>: ...»           проверка модели, если от номинала отличаются только сетка, питание кабелем, плата
                             управления (ключи MODEL_KEYS);
  описание со словом «галтел» расчёт с галтелями припоя (отдельный раздел паспорта, в разброс допусков не входит);
  остальное не используется.
--tol и --chk добавляют расчёты явно, --no-auto отключает поиск.
Плата шляпы под подрезку (pkg\trimdata.py, trim_tags: runs\<тег>_trim и runs\<тег>_trim_cut, у тега частотного
решателя <основа>_fd также runs\<основа>_trim): раздел «Подгонка» паспорта строится из её расчётов до и после подрезки,
доли годных (json суперпозиции, ключ --yield=<путь> или pkg\trim_sources.json по тегу) и порядка подрезки; сводка и
вывод п. 3.4 говорят долю годных без подстройки и с подрезкой и основу этой оценки. Если расчёта нет, раздел
«Подгонка» как раньше (подстроечные элементы по params). ДН нормируется к максимуму среднего по азимуту, 2θ₀,₅р от
него же; лепесток ниже горизонта выше уровня -3 дБ отмечается.
Обозначения деталей берутся из строки cube_ant таблицы C:\WORK\gostlib\ПРАВИЛА_КД.md, если строка есть, иначе
обозначения из задания (антенна 464656.561, платы 758755.562, 758755.563, 758754.564).
Расчёт частотным решателем (тег сделан pkg\fd2runs.py, в metrics.json "solver": "FD"): в паспорте и подписях графиков
вместо Time Domain и гекса-сетки «частотный решатель на тетраэдрах с адаптацией сетки» (с настройками из ключа fd),
общий график K_стU по диапазону расчёта. Если ДН нет (нет ff.npz), рисунков ДН и КУ нет, разделы КУ и ДН паспорта
говорят, что ДН будет добавлена после расчёта; КПД тогда по балансу мощности из metrics.json (eff), если он есть.
Выход: <папка>\04_Характеристики\*.png и <папка>\ПАСПОРТ.txt. Остальное в папке пакета не трогается. Скрипт лучше
запускать последним: раздел «Файлы пакета» паспорта перечисляет то, что уже лежит в папке. Служебно вне пакета:
pkg\work\<тег>\doc\figs_text_<хэш папки>.json, надписи рисунков этого прогона (сборщик make_package_cube.py сверяет их
с паспортом). Состав в паспорте берётся из таблицы состава сборочного чертежа (gen_drw.comp_rows).
  "C:\Program Files\CST Studio Suite 2026\Python\python.exe" -B gen_doc.py S1_e2 C:\WORK\cube_ant\pkg\S1_e2
"""
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator, NullLocator  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
RUNS = ROOT / "runs"
RULES = Path(r"C:\WORK\gostlib\ПРАВИЛА_КД.md")
ME = Path(__file__).resolve()
if str(ME.parent) not in sys.path:
    sys.path.insert(0, str(ME.parent))
import set_film as SF  # noqa: E402  реальный стек под нижней платой (params.film)
import trimdata as TD  # noqa: E402  плата шляпы под подрезку, доля годных, допуски подтрава и воздуха (только файлы)
import stands as ST  # noqa: E402  исполнение на покупных стойках (params._fs): стойки, винты, отверстия под винты
REPORT_FD = ROOT / "ОТЧЁТ_FD.md"                            # разд. 6.3: воздух под нижней платой и резонанс меди земли
TECH = ROOT / "ТЕХНОЛОГИЧНОСТЬ.md"                          # разд. 10.1: требования к доводке и модели (запас на краях)
BANDS = (("B8", 0.880, 0.960), ("B3", 1.710, 1.880))      # полосы изделия, ГГц
KLIM = 1.5                                                  # требование K_стU
FFREQ = (0.88, 0.92, 0.96, 1.71, 1.795, 1.88)              # частоты ДН, ГГц
COL = {0.88: "#7aa6e0", 0.92: "#1f4e9c", 0.96: "#0b2a5c", 1.71: "#f0a070", 1.795: "#d1531f", 1.88: "#8a2d0a"}
TOLC = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e", "#e6ab02", "#a6761d", "#1f78b4", "#b15928", "#6a3d9a",
        "#33a02c", "#fb9a99"]
# ключи params, отличие в которых не меняет изделие (сетка, питание кабелем, плата управления, служебные)
MODEL_KEYS = {"mesh", "nwl", "nbox", "ratio", "npw", "ss", "equil", "arfilter", "feed", "cable", "board_lossy", "cb", "cb_t",
              "cb_bot", "cb_tcu", "cb_L", "cb_W", "cb_x", "cb_y", "L_cab", "x_cab", "y_cab", "r_co", "ff", "ff_extra",
              "ff_dth", "ff_dph", "timeout", "gpu", "keep", "pics", "desc", "_geo", "x_p", "x_names",
              "film"}                    # описание реального стека (set_film.py) модель не меняет: t_p, eps, tand сверяются
# стандартный набор допусков (ТЕХНОЛОГИЧНОСТЬ.md разд. 10.1 п. 7, panel\S1\s1tol.py): текст в desc -> как писать
TOL_SET = (("eps 4,3", "ε FR4 4,3"), ("eps 4,7", "ε FR4 4,7"),
           ("платы шляпы и диска 0,69", "платы шляпы и диска 0,69 мм"),
           ("платы шляпы и диска 0,84", "платы шляпы и диска 0,84 мм"),
           ("подтрав 0,05", "подтрав 0,05 мм"),
           ("зазор шляпы +0,2", "зазор под платой шляпы +0,2 мм"), ("зазор шляпы -0,2", "зазор под платой шляпы -0,2 мм"),
           ("зазор диска +0,2", "зазор под платой диска +0,2 мм"), ("зазор диска -0,2", "зазор под платой диска -0,2 мм"))
# исполнение на покупных стойках: зазоры задают стойки, вместо допусков зазоров ±0,2 - стойки длиннее (fs.py TOLS_FS)
TOL_SET_FS = (("eps 4,3", "ε FR4 4,3"), ("eps 4,7", "ε FR4 4,7"),
              ("платы шляпы и диска 0,69", "платы шляпы и диска 0,69 мм"),
              ("платы шляпы и диска 0,84", "платы шляпы и диска 0,84 мм"),
              ("подтрав 0,05", "подтрав 0,05 мм по контуру меди"),        # как подпись подтрава 0,02 (fs.py TOLS_FS)
              ("стойки под платой шляпы длиннее на 0,15", "стойки под платой шляпы длиннее на 0,15 мм"),
              ("стойки под платой диска длиннее на 0,15", "стойки под платой диска длиннее на 0,15 мм"))
TOLS = list(TOL_SET)                                        # набор допусков расчёта (main ставит TOL_SET_FS на стойках)
DEF_DES = dict(ant="464656.561", bot="758755.562", hat="758755.563", disk="758754.564")
KST = r"$K_{\mathrm{стU}}$"
FD_TXT = "частотный решатель на тетраэдрах с адаптацией сетки"   # расчёт частотным решателем (fd2runs.py)
FIG_NOTE = {"fd": False}                                    # main: номинал посчитан частотным решателем
plt.rcParams.update({"font.size": 10, "axes.titlesize": 10.5, "legend.fontsize": 9})


# ------------------------------------------------------------------ формат чисел (десятичная запятая)
def nf(v, n=2):
    s = "%.*f" % (n, v)
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",")


def nfs(v, n=0):
    """Число со знаком (+35, -65, 0)."""
    s = "%+.*f" % (n, v)
    if float(s) == 0:
        s = "%.*f" % (n, 0.0)
    return s.replace(".", ",")


def ng(v, n=3):
    """Без лишних нулей: 23,307; 0,5; 100."""
    s = ("%.*f" % (n, v)).rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", ",")


def mhz(f):
    return "%d" % round(f * 1000)


def pct(v):
    return "%d" % round(100 * v)


def rng_txt(a, b, n=0, unit=""):
    """Диапазон: «95-97» для положительных, «от -2,1 до -0,8» если есть минус; одинаковые - одно число."""
    sa, sb = nf(a, n), nf(b, n)
    if sa == sb:
        return sa + unit
    if a < 0 or b < 0:
        return "от %s до %s%s" % (sa, sb, unit)
    return "%s-%s%s" % (sa, sb, unit)


COMMA = FuncFormatter(lambda v, p=None: "0" if abs(v) < 1e-9 else ("%g" % round(v, 6)).replace(".", ","))
FIGTXT = {}         # надписи сохранённых рисунков: сборщик пакета (make_package_cube.py) сверяет их с паспортом


def axfmt(ax):
    ax.xaxis.set_major_formatter(COMMA)
    ax.yaxis.set_major_formatter(COMMA)


def figs_text_name(out_dir):
    """Имя файла надписей рисунков для папки пакета (свой файл у каждой папки, прогоны в разные папки не мешают)."""
    import hashlib
    return "figs_text_%s.json" % hashlib.sha1(str(Path(out_dir).resolve()).lower().encode("utf-8")).hexdigest()[:10]


def save_fig(fig, out, **kw):
    """Сохранить рисунок и запомнить его надписи (заголовки, легенды, подписи) для сверки с паспортом."""
    tx = []
    st = getattr(fig, "_suptitle", None)
    if st is not None and st.get_text():
        tx.append(st.get_text())
    tx += [t.get_text() for t in fig.texts if t.get_text()]
    for lg in fig.legends:
        tx += [t.get_text() for t in lg.get_texts() if t.get_text()]
    for ax in fig.axes:
        for t in (ax.title, getattr(ax, "_left_title", None), getattr(ax, "_right_title", None)):
            if t is not None and t.get_text():
                tx.append(t.get_text())
        tx += [t.get_text() for t in ax.texts if t.get_text()]
        lg = ax.get_legend()
        if lg is not None:
            tx += [t.get_text() for t in lg.get_texts() if t.get_text()]
    FIGTXT[Path(out).name] = tx
    fig.savefig(out, **kw)


# ------------------------------------------------------------------ данные расчёта
class Run:
    def __init__(self, tag):
        d = RUNS / tag
        self.tag = tag
        self.m = json.load(open(d / "metrics.json", encoding="utf-8"))
        if "error" in self.m:
            raise RuntimeError("%s: расчёт с ошибкой: %s" % (tag, self.m["error"]))
        self.P = self.m["params"]
        s = np.load(d / "s11.npz")
        self.f = np.asarray(s["f"], float)
        self.g = np.abs(np.asarray(s["s11"]))
        self.K = np.asarray(s["K"], float) if "K" in s.files else (1 + self.g) / (1 - np.minimum(self.g, 0.9999))
        p = d / "ff.npz"
        self.ff = {k: v for k, v in np.load(p).items()} if p.exists() else None
        self.fd = self.m.get("solver") == "FD"            # частотный решатель (fd2runs.py)
        self.label = ""
        self.text = ""

    def kband(self, b1, b2):
        """Наибольший K_стU в полосе с краями (края интерполяцией) и его частота."""
        sel = (self.f > b1) & (self.f < b2)
        fx = np.r_[b1, self.f[sel], b2]
        kx = np.r_[np.interp(b1, self.f, self.K), self.K[sel], np.interp(b2, self.f, self.K)]
        i = int(np.argmax(kx))
        return float(kx[i]), float(fx[i])

    def kmax(self):
        return max(self.kband(b1, b2)[0] for _, b1, b2 in BANDS)

    def kat(self, f0):
        return float(np.interp(f0, self.f, self.K))

    def band_le(self, b1, b2, lim):
        """Непрерывный участок вокруг середины полосы, где K_стU <= lim: (f1, f2) или None."""
        f, K = self.f, self.K
        i = int(np.argmin(np.abs(f - 0.5 * (b1 + b2))))
        if K[i] > lim:
            return None
        lo, hi = i, i
        while lo > 0 and K[lo - 1] <= lim:
            lo -= 1
        while hi < len(f) - 1 and K[hi + 1] <= lim:
            hi += 1

        def x(a, b):
            return f[a] + (lim - K[a]) * (f[b] - f[a]) / (K[b] - K[a])
        return (f[lo] if lo == 0 else x(lo, lo - 1)), (f[hi] if hi == len(f) - 1 else x(hi, hi + 1))

    def minima(self, b1, b2, pad=0.02):
        """Локальные минимумы K_стU в полосе +- pad: [(f, K)]."""
        f, K = self.f, self.K
        out = []
        for i in range(1, len(f) - 1):
            if b1 - pad <= f[i] <= b2 + pad and K[i] < K[i - 1] and K[i] <= K[i + 1]:
                out.append((float(f[i]), float(K[i])))
        return out

    def eff(self, f0):
        """(КПД излучательный, полный) на частоте ДН или None."""
        e = self.m.get("eff") or {}
        v = e.get("%.3f" % f0)
        return (float(v[0]), float(v[1])) if v else None

    def eff_band(self, b1, b2, k=1):
        v = [self.eff(f)[k] for f in FFREQ if b1 - 1e-6 <= f <= b2 + 1e-6 and self.eff(f)]
        return (min(v), max(v)) if v else None

    def mesh_n(self):
        me = self.m.get("mesh") or {}
        return me.get("nwl")

    def settled(self):
        """None если расчёт установился до порога, иначе достигнутый уровень, дБ."""
        en = self.m.get("energy_db")
        ss = float(self.P.get("ss", -50))
        return None if en is None or float(en) <= ss + 3 else float(en)


def steps_word(n):
    n = int(n)
    a, b = n % 10, n % 100
    if a == 1 and b != 11:
        return "шаг"
    if 2 <= a <= 4 and not 12 <= b <= 14:
        return "шага"
    return "шагов"


def mesh_txt(r):
    if getattr(r, "fd", False):
        return FD_TXT
    n = r.mesh_n()
    return ("сетка %d %s на λ" % (n, steps_word(n))) if n else "сетка"


def calc_note():
    """« (расчёт CST)» в заголовках рисунков, у частотного решателя с его названием."""
    return "(расчёт CST, %s)" % FD_TXT if FIG_NOTE["fd"] else "(расчёт CST)"


def chk_label(r):
    s = mesh_txt(r)
    if getattr(r, "fd", False):          # проверочный расчёт FD: решатель тот же, что у номинала (он в заголовках),
        fdi = r.m.get("fd") or {}        # поэтому в подписи чем расчёт отличается, модель и критерий сходимости
        parts = (["полная модель без симметрии"] if fdi.get("sym") is False else
                 ["четверть модели"] if fdi.get("sym") else [])
        if fdi.get("dS"):
            parts.append("критерий сходимости %s" % ng(float(fdi["dS"])))
        if parts:
            s = ", ".join(parts)
    if r.P.get("feed") == "coax" or r.P.get("cable"):
        s += ", кабель в отверстии ящика" + (" и плата управления" if r.P.get("cb", 1) else "")
    return s


def tol_label(text):
    for key, nice in TOLS:
        if text.strip().startswith(key):
            return nice
    t = text.strip()
    t = re.sub(r"\beps\b", "ε FR4", t)
    t = t.replace("зазор диска", "зазор под платой диска").replace("зазор шляпы", "зазор под платой шляпы")
    t = t.replace("+-", "±")
    if "мм" not in t and re.search(r"(зазор|подтрав|перетрав|недотрав|плат|толщ|штыр)", t):
        t = re.sub(r"(\d+(?:,\d+)?)(?!.*\d)", r"\1 мм", t, count=1)
    return t


def fil_label(r):
    """Подпись расчёта с галтелями: описание из desc без служебных слов, материал цилиндров, сетка."""
    t = re.sub(r"^[+:,\s]+", "", r.text.strip())
    t = re.sub(r"^с\s+галтелями", "галтели", t)
    t = re.sub(r",?\s*на сетке \S+", "", t)
    t = t.replace("PEC", "из металла").replace("медь листа", "медь платы")
    t = re.sub(r"\s*\(\d+(?:,\d+)?\s*[xх×]\s*\d+(?:,\d+)?\)", "", t)    # размер галтели дан строкой выше
    mats = {q.get("mat") for q in r.P.get("pins") or [] if q.get("mat")}
    if "Vacuum" in mats and "вакуум" not in t:
        t += " (цилиндры из вакуума)"
    return t + ", " + mesh_txt(r)


def discover(tag):
    """[(тег, вид, текст после тега)] проверочных расчётов этого тега; вид tol / chk / fil (chk уточняется позже)."""
    pat = re.compile(r"(?:^|\s)%s(:|\s)\s*(.+)$" % re.escape(tag))
    ptol = re.compile(r"проверка\s+%s:" % re.escape(tag))
    out = []
    for d in sorted(RUNS.iterdir()):
        if not d.is_dir() or d.name == tag:
            continue
        p = d / "metrics.json"
        if not p.exists() or not (d / "s11.npz").exists():
            continue
        try:
            m = json.load(open(p, encoding="utf-8"))
        except Exception:                                 # noqa: BLE001  недописанный файл
            continue
        if "error" in m or "K" not in m:
            continue
        P = m.get("params", {})
        if P.get("dry"):
            continue
        desc = str(P.get("desc", ""))
        mm = pat.search(desc)
        if not mm:
            continue
        txt = mm.group(2).strip()
        if "галтел" in desc.lower():
            out.append((d.name, "fil", txt))
        elif ptol.search(desc):
            out.append((d.name, "tol", txt))
        elif mm.group(1) == ":":
            out.append((d.name, "chk?", txt))
    return out


def model_only(P0, P):
    diff = {k for k in set(P0) | set(P) if P0.get(k) != P.get(k)}
    return diff <= MODEL_KEYS


# ------------------------------------------------------------------ геометрия по примитивам модели
def _close(a, b, tol=0.012):
    return abs(float(a) - float(b)) <= tol


def pts_txt(pts):
    """Положения штырей словами: (±a; ±b), на радиусе r по осям, иначе списком."""
    ax = sorted({round(abs(x), 3) for x, y in pts})
    ay = sorted({round(abs(y), 3) for x, y in pts})
    if len(pts) == 4 and len(ax) == 1 and len(ay) == 1 and ax[0] > 0 and ay[0] > 0:
        return "в точках (±%s; ±%s)" % (ng(ax[0]), ng(ay[0]))
    rr = sorted({round(float(np.hypot(x, y)), 3) for x, y in pts})
    on_axes = all(min(abs(x), abs(y)) < 1e-3 for x, y in pts)
    if len(rr) == 1 and on_axes and len(pts) == 4:
        return "на радиусе %s по осям x и y" % ng(rr[0])
    if len(pts) == 2 and len(ax) == 1 and len(ay) == 1 and ay[0] == 0:
        return "в точках (±%s; 0)" % ng(ax[0])
    return "в точках " + ", ".join("(%s; %s)" % (ng(x), ng(y)) for x, y in pts)


def film_gen(F):
    """«из полиимида» по материалу прокладки params.film."""
    mat = str((F or {}).get("mat") or SF.MAT)
    return "из полиимида" if mat == SF.MAT else "из материала %s" % mat


def mats_txt(Gm):
    """Материалы модели словами: «FR4 всех плат ε 4,4, tgδ 0,02» или по платам; при реальном стеке (params.film)
    платы шляпы и диска и слой нижней платы с прокладкой по отдельности."""
    F = Gm.get("film_info")
    STI = Gm.get("st")
    ny = (", стойки и головки винтов из полиамида ПА66 ε %s, tgδ %s (обычная влажность)" % (
        nf(STI["nylon"]["eps"], 1), ng(STI["nylon"]["tand"]))) if STI else ""
    if F:
        return ("FR4 плат шляпы и диска ε %s, tgδ %s, нижняя плата FR4 %s мм (ε %s, tgδ %s) и прокладка %s %s мм "
                "(ε %s, tgδ %s) одним слоем %s мм с ε %s и tgδ %s%s" % (
                    nf(Gm["eps_fr4"], 1), ng(Gm["tand_fr4"]), ng(F["t_board"]), nf(F["eps_board"], 1),
                    ng(F["tand_board"]), film_gen(F), ng(F["t"]), nf(F["eps"], 1), ng(F["tand"]), ng(F["t_eq"]),
                    ng(F["eps_eq"]), ng(F["tand_eq"], 4), ny))
    if Gm.get("same_diel", True):
        return "FR4 всех плат ε %s, tgδ %s" % (nf(Gm["eps"], 1), ng(Gm["tand"]))
    return "FR4 плат шляпы и диска ε %s, tgδ %s, нижней платы ε %s, tgδ %s" % (
        nf(Gm["eps_fr4"], 1), ng(Gm["tand_fr4"]), ng(Gm["eps"]), ng(Gm["tand"], 4))


def film_air_txt(F):
    """Почему под нижней платой не должно быть воздуха (реальный стек, params.film), одна фраза для паспорта."""
    return ("Воздух под нижней платой (пыль, неровность, коробление платы до 0,5 %% без приклейки или прижима) "
            "уменьшает ёмкость слоя под медью земли и возвращает в полосу B3 собственный резонанс меди земли над гранью "
            "ящика, растут потери и K_стU. С прокладкой %s мм без воздуха этот резонанс лежит между полосами "
            "(ОТЧЁТ_FD.md, разд. 6.3)" % ng(F["t"]))


def geometry(P, m):
    """Размеры изделия по примитивам модели. Уровни z от поверхности грани ящика."""
    tcu = float(P.get("t_cu", 0.035))
    g_air = float(P.get("g_air", 0) or 0)
    zt = g_air + float(P["t_p"])
    FI = SF.info(P)                       # реальный стек: в модели нижняя плата и прокладка одним слоем t_p
    if FI and FI.get("problems"):
        print("ВНИМАНИЕ: params.film не сходится с моделью, паспорт по модели: %s" % "; ".join(FI["problems"]))
        FI = None
    G = dict(tcu=tcu, film=FI["t"] if FI else g_air, zt=zt, tp=FI["t_board"] if FI else float(P["t_p"]),
             Lp=float(P["Lp"]), Wp=float(P["Wp"]),
             a_cube=float(P.get("a_cube", 140)), t_w=float(P.get("t_w", 2)), d_h=float(P.get("d_h", 20)),
             cube_mat=P.get("cube_mat", "Al"), eps=float(P.get("eps", 4.4)), tand=float(P.get("tand", 0.02)),
             film_info=FI, g_air=g_air, tp_model=float(P["t_p"]))
    gnd = [c for c in P.get("cu") or [] if "rect" in c and not c.get("cut")]
    if gnd:
        x1, x2, y1, y2 = gnd[0]["rect"]
        G["gnd"] = (x2 - x1, y2 - y1)
    slabs = [s for _, s in ST.board_slabs(P)]           # платы (стойки и головки винтов - slabs с role, не платы)
    G["st"] = ST.info(P)                                  # исполнение на покупных стойках или None
    G["slabs"] = []
    for s in slabs:
        x1, x2, y1, y2 = s["rect"]
        G["slabs"].append(dict(a=x2 - x1, b=y2 - y1, h=float(s["h"]), t=float(s.get("t", 1.5)),
                               z1=zt + float(s["h"]), z2=zt + float(s["h"]) + float(s.get("t", 1.5)),
                               eps=float(s.get("eps", G["eps"])), tand=float(s.get("tand", G["tand"]))))
    # FR4 плат шляпы и диска (по ним tgδ потерь); одна ли ε у всех плат модели
    G["eps_fr4"] = G["slabs"][0]["eps"] if G["slabs"] else G["eps"]
    G["tand_fr4"] = G["slabs"][0]["tand"] if G["slabs"] else G["tand"]
    G["same_diel"] = all(abs(s["eps"] - G["eps"]) < 1e-12 and abs(s["tand"] - G["tand"]) < 1e-12 for s in G["slabs"])
    groups = {}
    for s in P.get("sheets") or []:
        groups.setdefault(s.get("g", "s"), []).append(s)
    glev = {g: next((float(s["h"]) for s in v if "h" in s), None) for g, v in groups.items()}
    hat_lv = slabs[0]["h"] + slabs[0].get("t", 1.5) if slabs else None
    disk_lv = slabs[1]["h"] + slabs[1].get("t", 1.5) if len(slabs) > 1 else None
    G["hat_lv"], G["disk_lv"] = hat_lv, disk_lv
    hat = disk = isl = None
    rings = []
    for g, items in groups.items():
        lv = glev[g]
        solid = [s for s in items if not s.get("cut")]
        cuts = [s["circ"] for s in items if s.get("cut") and "circ" in s]
        if not solid or lv is None:
            continue
        s0 = solid[0]
        if hat_lv is not None and _close(lv, hat_lv):
            if "rect" in s0:
                x1, x2, y1, y2 = s0["rect"]
                hat = dict(a=x2 - x1, b=y2 - y1, win=cuts)
            elif "circ" in s0:
                rings.append(s0["circ"])
        elif disk_lv is not None and _close(lv, disk_lv) and "circ" in s0:
            c = s0["circ"]
            if disk is None or c[2] > disk["r"]:
                if disk is not None:
                    isl = dict(x=disk["x"], y=disk["y"], r=disk["r"])
                disk = dict(x=c[0], y=c[1], r=c[2], win=cuts)
            else:
                isl = dict(x=c[0], y=c[1], r=c[2])
    G["hat"], G["disk"], G["rings"], G["isl"] = hat, disk, rings, isl
    xf, yf = float(P.get("xf", 0)), float(P.get("yf", 0))
    G["hat_feed_win"] = next((w for w in hat["win"] if _close(w[0], xf) and _close(w[1], yf)), None) if hat else None
    G["ring_win"] = [w for w in hat["win"] if any(_close(w[0], r[0]) and _close(w[1], r[1]) for r in rings)] if hat else []
    G["disk_win"] = next((w for w in disk["win"] if _close(w[0], isl["x"]) and _close(w[1], isl["y"])), None) \
        if disk and isl else None
    G["ring_gap"] = (G["ring_win"][0][2] - rings[0][2]) if G["ring_win"] and rings else None
    G["isl_gap"] = (G["disk_win"][2] - isl["r"]) if G["disk_win"] and isl else None
    hp, jp, dp, op = [], [], [], []
    for q in P.get("pins") or []:
        if q.get("mat") not in (None, "PEC"):
            op.append(q)
            continue
        h1, h2 = float(q.get("h1", 0)), float(q["h2"])
        xy = (float(q["x"]), float(q["y"]))
        if hat_lv is not None and _close(h1, 0) and _close(h2, hat_lv):
            if any(_close(xy[0], r[0]) and _close(xy[1], r[1]) for r in rings):
                jp.append(q)
            else:
                hp.append(q)
        elif disk_lv is not None and _close(h2, disk_lv):
            dp.append(q)
        else:
            op.append(q)
    G["hat_pins"], G["jumpers"], G["disk_pins"], G["other_pins"] = hp, jp, dp, op
    G["feed"] = dict(x=xf, y=yf, d=2 * float(P.get("r_f", 0.65)), hf=float(P.get("hf", 0)), kind=P.get("feed", "pin"))
    G["H"] = float(m.get("h_ant") or (zt + (disk_lv or 0) + tcu))
    G["gap1"] = slabs[0]["h"] - tcu if slabs else None
    G["gap2"] = slabs[1]["h"] - (hat_lv + tcu) if len(slabs) > 1 else None
    G["foot"] = (max([G["Lp"]] + [s["a"] for s in G["slabs"]]), max([G["Wp"]] + [s["b"] for s in G["slabs"]]))
    return G


# ------------------------------------------------------------------ ДН
def ff_index(ff, f0):
    fr = np.asarray(ff["freqs"], float)
    i = int(np.argmin(np.abs(fr - f0)))
    return i if abs(fr[i] - f0) < 2e-3 else None


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-30))


def width3(e, v, lev=-3.0):
    """Участок вокруг максимума v(e), где v >= lev (e по возрастанию): (e1, e2, e_max) или None."""
    k = int(np.argmax(v))
    if v[k] < lev:
        return None
    lo, hi = k, k
    while lo > 0 and v[lo - 1] >= lev:
        lo -= 1
    while hi < len(e) - 1 and v[hi + 1] >= lev:
        hi += 1

    def x(a, b):
        return e[a] + (lev - v[a]) * (e[b] - e[a]) / (v[b] - v[a])
    return (e[lo] if lo == 0 else x(lo, lo - 1)), (e[hi] if hi == len(e) - 1 else x(hi, hi + 1)), e[k]


def pstats(ff, i):
    """ДН на частоте i: основная поляризация E_θ (вертикальная), кросс E_φ. Нормировка к максимуму среднего по азимуту
    (самой кривой сечения), от него же 2θ₀,₅р по уровню -3 дБ (беспристрастная проверка 29.11, замечание 7: раньше
    нормировали к максимуму E_θ по всей сфере, и ширина считалась не от максимума кривой). КУ реализованный G (обе
    поляризации) в дБи."""
    th = np.asarray(ff["th"], float)
    ph = np.asarray(ff["ph"], float)
    co = np.abs(ff["Et"][i]) ** 2
    cr = np.abs(ff["Ep"][i]) ** 2
    G = np.asarray(ff["G"][i], float)
    n = co.mean(axis=1).max()
    el = 90.0 - th
    o = np.argsort(el)
    S = dict(f=float(ff["freqs"][i]), e=el[o], th=th, ph=ph)
    S["norm_off"] = float(db(co.max() / n))         # на сколько максимум E_θ по сфере выше максимума среднего
    S["co_mean"] = db(co.mean(axis=1) / n)[o]
    S["co_lo"] = db(co.min(axis=1) / n)[o]
    S["co_hi"] = db(co.max(axis=1) / n)[o]
    S["cr_max"] = db(cr.max(axis=1) / n)[o]
    S["w"] = width3(S["e"], S["co_mean"])
    km = int(np.argmax(S["co_mean"]))
    S["el_max"] = float(S["e"][km])
    k0 = int(np.argmin(np.abs(S["e"])))
    S["hor_rel"] = float(S["co_mean"][k0])
    # лепестки ниже горизонта: локальные максимумы среднего по азимуту при ε < 0
    e, v = S["e"], S["co_mean"]
    loc = [j for j in range(1, len(e) - 1) if e[j] < -1e-6 and v[j] >= v[j - 1] and v[j] >= v[j + 1]]
    if loc:
        j = max(loc, key=lambda q: v[q])
        S["low"] = (float(v[j]), float(e[j]))
    else:
        S["low"] = None
    S["low_above"] = S["low"] is not None and S["low"][0] >= -3.0     # лепесток ниже горизонта выше уровня -3 дБ
    S["xpol_max"] = float(db(cr.max() / n))
    belt = (th >= 60 - 1e-6) & (th <= 90 + 1e-6)
    S["xpol_belt"] = float(db(cr[belt].max() / n))
    # КУ реализованный (обе поляризации)
    im = np.unravel_index(int(np.argmax(G)), G.shape)
    S["gmax"] = float(db(G.max()))
    S["gmax_el"], S["gmax_ph"] = float(90 - th[im[0]]), float(ph[im[1]])
    kh = int(np.argmin(np.abs(th - 90)))
    S["hor_ph"] = ph
    S["hor_g"] = db(G[kh])
    S["hor_mean"] = float(db(G[kh].mean()))
    S["hor_min"], S["hor_max"] = float(S["hor_g"].min()), float(S["hor_g"].max())
    # средний КУ в поясе углов места 0...30° и отношение мощностей верх/низ (с весом телесного угла)
    w = np.sin(np.radians(th))[:, None] * np.ones_like(G)
    S["belt_mean"] = float(db((G * w)[belt].sum() / w[belt].sum()))
    up, dn = th < 90 - 1e-6, th > 90 + 1e-6
    S["updown"] = float(db((G * w)[up].sum() / (G * w)[dn].sum()))
    S["zen_rel"] = float(db(G[int(np.argmin(th))].mean() / G.max()))
    S["rad"], S["tot"] = float(ff["rad"][i]), float(ff["tot"][i])
    S["G3"] = G
    return S


def low_txt(S):
    """Лепесток ниже горизонта для подписи рисунка и паспорта (одинаково, сборщик сверяет их между собой)."""
    if not S["low"]:
        return "ниже горизонта лепестков нет"
    return "ниже горизонта лепесток %s дБ на %s°%s" % (nf(S["low"][0], 1), nfs(S["low"][1]),
                                                      " (выше уровня -3 дБ)" if S.get("low_above") else "")


# ------------------------------------------------------------------ рисунки
def shade_bands(ax, unit=1.0):
    for _, b1, b2 in BANDS:
        ax.axvspan(b1 * unit, b2 * unit, color="#e4e9f1", lw=0, zorder=0)


def fig_kstu(nom, chks, out):
    fig = plt.figure(figsize=(14, 9.6))
    gs = GridSpec(2, 2, figure=fig, height_ratios=(1.0, 1.15), hspace=0.32, wspace=0.16)
    a0 = fig.add_subplot(gs[0, :])
    axb = [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    styles = [("#1f4e9c", "-", 2.4)] + [(c, ls, 1.4) for c, ls in (("#d1531f", "--"), ("#2a9d50", ":"), ("#7a4fb5", "-."),
                                                                  ("#8c564b", (0, (5, 2, 1, 2))))]
    for k, r in enumerate([nom] + chks):
        c, ls, lw = styles[min(k, len(styles) - 1)]
        k8, k3 = r.kband(*BANDS[0][1:]), r.kband(*BANDS[1][1:])
        lab = "%s: B8 до %s, B3 до %s" % (r.label, nf(k8[0]), nf(k3[0]))
        for ax in [a0] + axb:
            ax.plot(r.f * 1000, r.K, color=c, ls=ls, lw=lw, label=lab if ax is a0 else None, zorder=3 + (k == 0))
    lo0 = max(600.0, float(np.ceil(nom.f.min() * 1000 - 1e-6)))     # весь диапазон: не шире данных номинала
    hi0 = min(2200.0, float(np.floor(nom.f.max() * 1000 + 1e-6)))    # (частотный решатель считает 0,8-2 ГГц)
    if hi0 - lo0 < 300:
        lo0, hi0 = 600.0, 2200.0
    for ax, (lo, hi, ymax) in zip([a0] + axb, ((lo0, hi0, 4.0), (800, 1040, 2.0), (1620, 1970, 2.0))):
        shade_bands(ax, 1000)
        ax.axhline(KLIM, color="#b03030", lw=1.2, ls="--", zorder=2)
        ax.set_xlim(lo, hi)
        ax.set_ylim(1.0, ymax)
        ax.grid(True, color="#d8d8d8", lw=0.6)
        ax.set_xlabel("f, МГц")
        ax.set_ylabel(KST)
        axfmt(ax)
    a0.set_title("Весь диапазон расчёта (полосы B8 и B3 закрашены)")
    k8, k3 = nom.kband(*BANDS[0][1:]), nom.kband(*BANDS[1][1:])
    axb[0].set_title("B8 880-960 МГц: номинал до %s" % nf(k8[0]))
    axb[1].set_title("B3 1710-1880 МГц: номинал до %s" % nf(k3[0]))
    axb[0].xaxis.set_major_locator(MultipleLocator(40))
    axb[1].xaxis.set_major_locator(MultipleLocator(50))
    h, lab = a0.get_legend_handles_labels()
    h.append(Line2D([], [], color="#b03030", ls="--", lw=1.2))
    lab.append("требование %s ≤ %s" % (KST, nf(KLIM, 1)))
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("Антенна B8 + B3 на ящике %s мм: %s на входе %s" % (ng(nom.G["a_cube"]), KST, calc_note()), fontsize=12)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.93, bottom=0.17)
    save_fig(fig, out, dpi=130)
    plt.close(fig)


KLIN = 2.0      # шкала K_стU линейная до KLIN, выше плавно сжата (производная непрерывна, излома кривых нет)
KPOW = 1.5
KA = KLIN / KPOW


def _kfwd(y):
    y = np.maximum(np.asarray(y, float), 1e-9)
    return np.where(y <= KLIN, y, KLIN + KA * (1.0 - (KLIN / y) ** KPOW))


def _kinv(u):
    u = np.asarray(u, float)
    q = np.clip((u - KLIN) / KA, 0.0, 1.0 - 1e-9)
    return np.where(u <= KLIN, u, KLIN / (1.0 - q) ** (1.0 / KPOW))


def fig_tol(nom, tols, out):
    fig, axs = plt.subplots(1, 2, figsize=(14, 7.8))
    rows = [(r, TOLC[k % len(TOLC)]) for k, r in enumerate(tols)]
    kall = max([nom.kmax()] + [r.kmax() for r in tols])
    top = float(min(20.0, max(3.0, 1.15 * kall)))
    ticks = [t for t in (1, 1.25, 1.5, 1.75, 2, 2.5, 3, 4, 5, 6, 8, 10, 15, 20) if t <= top + 1e-9]
    for ax, (bn, b1, b2), (lo, hi) in zip(axs, BANDS, ((820, 1020), (1640, 1950))):
        sel = (nom.f * 1000 >= lo - 5) & (nom.f * 1000 <= hi + 5)
        fx = nom.f[sel]
        env = np.array([nom.K[sel]] + [np.interp(fx, r.f, r.K) for r, _ in rows])
        ax.set_yscale("function", functions=(_kfwd, _kinv))
        ax.fill_between(fx * 1000, env.min(axis=0), env.max(axis=0), color="#c9cfd8", alpha=0.6, lw=0, zorder=1)
        for r, c in rows:
            ax.plot(r.f * 1000, r.K, color=c, lw=1.4, zorder=3)
        ax.plot(nom.f * 1000, nom.K, color="k", lw=2.4, zorder=4)
        ax.axvspan(b1 * 1000, b2 * 1000, color="#e4e9f1", lw=0, zorder=0)
        ax.axhline(KLIM, color="#b03030", lw=1.2, ls="--", zorder=2)
        ax.axhline(KLIN, color="#999", lw=0.8, ls=":", zorder=2)
        ax.set_xlim(lo, hi)
        ax.set_ylim(1.0, top)
        ax.set_yticks(ticks)
        ax.yaxis.set_minor_locator(NullLocator())
        ax.grid(True, color="#d8d8d8", lw=0.6)
        ax.set_xlabel("f, МГц")
        ax.set_ylabel(KST)
        axfmt(ax)
        kn = nom.kband(b1, b2)[0]
        kw = max([kn] + [r.kband(b1, b2)[0] for r, _ in rows])
        ax.set_title("%s %s-%s МГц: номинал до %s, при отклонениях до %s" % (bn, mhz(b1), mhz(b2), nf(kn), nf(kw)))
    h = [Line2D([], [], color="k", lw=2.4), Patch(color="#c9cfd8", alpha=0.6),
         Line2D([], [], color="#b03030", ls="--", lw=1.2)]
    lab = ["номинал: B8 до %s, B3 до %s" % (nf(nom.kband(*BANDS[0][1:])[0]), nf(nom.kband(*BANDS[1][1:])[0])),
           "разброс (наименьший и наибольший %s по номиналу и отклонениям)" % KST,
           "требование %s ≤ %s" % (KST, nf(KLIM, 1))]
    for r, c in rows:
        h.append(Line2D([], [], color=c, lw=1.4))
        lab.append("%s: B8 до %s, B3 до %s" % (r.label, nf(r.kband(*BANDS[0][1:])[0]), nf(r.kband(*BANDS[1][1:])[0])))
    nrow = (len(h) + 1) // 2
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("%s при отклонениях изготовления %s" % (KST, calc_note()), fontsize=12)
    fig.text(0.5, 0.935, "Меняется один фактор, остальное как в номинале. Шкала линейная до %s, выше сжата." % nf(KLIN, 0),
             ha="center", fontsize=9.5, color="#333")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.1 + 0.034 * nrow, wspace=0.16)
    save_fig(fig, out, dpi=130)
    plt.close(fig)


def fig_cuts(PS, out):
    fig, axs = plt.subplots(2, 3, figsize=(17, 10.2), sharey=True)
    for ax, f0 in zip(axs.flat, FFREQ):
        S = PS.get(f0)
        if S is None:
            ax.set_visible(False)
            continue
        c = COL.get(f0, "#333")
        e = S["e"]
        ax.fill_between(e, np.maximum(S["co_lo"], -60), S["co_hi"], color=c, alpha=0.2, lw=0, zorder=1)
        ax.plot(e, S["co_mean"], color=c, lw=2.2, zorder=3)
        ax.plot(e, S["cr_max"], color=c, lw=1.2, ls=":", zorder=2)
        ax.axhline(-3, color="#b03030", lw=1.0, ls="--", zorder=2)
        ax.axvline(0, color="#888", lw=0.7, zorder=1)
        w = S["w"]
        if w:
            ax.annotate("", (w[0], -3), (w[1], -3), arrowprops=dict(arrowstyle="<->", color="#b03030", lw=1.1,
                                                                    shrinkA=0, shrinkB=0), zorder=4)
            ax.text(0.5 * (w[0] + w[1]), -4.3, "2θ₀,₅р", ha="center", va="top", fontsize=9, color="#b03030", zorder=4)
        ax.set_xlim(-90, 90)
        ax.set_ylim(-30, 2)
        ax.xaxis.set_major_locator(MultipleLocator(30))
        ax.xaxis.set_minor_locator(MultipleLocator(15))
        ax.grid(True, which="major", color="#d8d8d8", lw=0.6)
        ax.grid(True, which="minor", color="#ececec", lw=0.4)
        axfmt(ax)
        ax.set_xlabel("угол места ε, град (90 зенит, 0 горизонт, -90 надир)")
        if ax in axs[:, 0]:
            ax.set_ylabel("F(ε), дБ")
        t1 = "%s МГц: максимум на %s°" % (mhz(f0), nfs(S["el_max"]))
        if w:
            t1 += ", 2θ₀,₅р = %s° (от %s° до %s°)" % (nf(w[1] - w[0], 0), nfs(w[0]), nfs(w[1]))
        t2 = "у горизонта %s дБ, кросс-поляризация до %s дБ" % (nf(S["hor_rel"], 1), nf(S["xpol_max"], 0))
        t3 = low_txt(S)
        ax.set_title("\n".join((t1, t2, t3)), fontsize=9.5)
    h = [Line2D([], [], color="#444", lw=2.2), Patch(color="#444", alpha=0.2),
         Line2D([], [], color="#444", lw=1.2, ls=":"), Line2D([], [], color="#b03030", lw=1.0, ls="--")]
    lab = ["основная поляризация E_θ (вертикальная), среднее по азимуту", "разброс по азимуту (наименьшее и наибольшее)",
           "кросс-поляризация E_φ, наибольшая по азимуту", "уровень -3 дБ от максимума среднего (2θ₀,₅р главного лепестка)"]
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("ДН антенны на ящике: сечения по углу места, нормировка к максимуму среднего по азимуту основной "
                 "поляризации на каждой частоте (верхний ряд B8, нижний B3)%s" % (
                     ("\n" + calc_note()) if FIG_NOTE["fd"] else ""), fontsize=12)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.87, bottom=0.13, hspace=0.55, wspace=0.08)
    save_fig(fig, out, dpi=130)
    plt.close(fig)


def fig_gain(PS, out):
    fig, axs = plt.subplots(2, 2, figsize=(14, 11.6))
    for col, (bn, b1, b2) in enumerate(BANDS):
        fl = [f0 for f0 in FFREQ if b1 - 1e-6 <= f0 <= b2 + 1e-6 and PS.get(f0)]
        ax = axs[0, col]
        if fl:
            x = np.array(fl) * 1000
            gmx = [PS[f]["gmax"] for f in fl]
            hm = [PS[f]["hor_mean"] for f in fl]
            hlo = [PS[f]["hor_min"] for f in fl]
            hhi = [PS[f]["hor_max"] for f in fl]
            ax.plot(x, gmx, "o-", color="#1f4e9c", lw=2, ms=6, label="в максимуме ДН (подпись: направление максимума)")
            ax.fill_between(x, hlo, hhi, color="#e07b00", alpha=0.22, lw=0, label="у горизонта, разброс по азимуту")
            ax.plot(x, hm, "s-", color="#e07b00", lw=2, ms=6, label="у горизонта, среднее по азимуту")
            for f, xx, g in zip(fl, x, gmx):
                ax.annotate("ε %s°, φ %s°" % (nfs(PS[f]["gmax_el"]), nf(PS[f]["gmax_ph"], 0)), (xx, g), (0, 8),
                            textcoords="offset points", ha="center", fontsize=8.5, color="#1f4e9c")
            ax.set_ylim(np.floor(min(hlo) - 1.5), np.ceil(max(gmx) + 1.8))
            ax.set_xlim(b1 * 1000 - 20, b2 * 1000 + 20)
            ax.set_xticks(x)
            ax.set_title("%s: КУ в максимуме %s дБи, у горизонта в среднем %s дБи" % (
                bn, rng_txt(min(gmx), max(gmx), 1), rng_txt(min(hm), max(hm), 1)))
        ax.grid(True, color="#d8d8d8", lw=0.6)
        ax.set_xlabel("f, МГц (частоты расчёта ДН)")
        ax.set_ylabel("КУ реализованный, дБи")
        axfmt(ax)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=1, frameon=False, fontsize=8.5)
        ax = axs[1, col]
        allg = []
        for f in fl:
            S = PS[f]
            phc = np.r_[S["hor_ph"], S["hor_ph"][0] + 360]
            gc = np.r_[S["hor_g"], S["hor_g"][0]]
            allg += list(gc)
            ax.plot(phc, gc, color=COL.get(f, "#333"), lw=2,
                    label="%s МГц: неравномерность %s дБ" % (mhz(f), nf(S["hor_max"] - S["hor_min"], 1)))
        if allg:
            ax.set_ylim(np.floor(min(allg) - 1.0), np.ceil(max(allg) + 1.0))
        ax.set_xlim(0, 360)
        ax.xaxis.set_major_locator(MultipleLocator(45))
        ax.grid(True, color="#d8d8d8", lw=0.6)
        ax.set_xlabel("азимут φ, град (от оси x модели, на ней стоят перемычки)")
        ax.set_ylabel("КУ у горизонта, дБи")
        axfmt(ax)
        ax.set_title("%s: КУ у горизонта (угол места 0°) по азимуту" % bn)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=1, frameon=False, fontsize=8.5)
    fig.suptitle("КУ реализованный (с потерями и рассогласованием): в максимуме ДН и у горизонта%s" % (
        (" " + calc_note()) if FIG_NOTE["fd"] else ""), fontsize=12)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.93, bottom=0.11, hspace=0.62, wspace=0.18)
    save_fig(fig, out, dpi=130)
    plt.close(fig)


def fig_eff(nom, chks, out):
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.4))
    for ax, (bn, b1, b2), (lo, hi) in zip(axs, BANDS, ((840, 1000), (1670, 1920))):
        sel = (nom.f * 1000 >= lo) & (nom.f * 1000 <= hi)
        ax.plot(nom.f[sel] * 1000, 100 * (1 - nom.g[sel] ** 2), color="#888", lw=1.6,
                label="1 - |Г|², доля мощности, принятой антенной (номинал)")
        fl = [f0 for f0 in FFREQ if b1 - 1e-6 <= f0 <= b2 + 1e-6 and nom.eff(f0)]
        if fl:
            x = np.array(fl) * 1000
            ax.plot(x, [100 * nom.eff(f)[0] for f in fl], "o-", color="#2a9d50", lw=2, ms=7, label="КПД излучательный (номинал)")
            ax.plot(x, [100 * nom.eff(f)[1] for f in fl], "s-", color="#1f4e9c", lw=2, ms=7,
                    label="КПД полный, с рассогласованием (номинал)")
        mk = ("D", "^", "v", "P")
        for k, r in enumerate(chks):
            fr = [f0 for f0 in FFREQ if b1 - 1e-6 <= f0 <= b2 + 1e-6 and r.eff(f0)]
            if fr:
                ax.plot(np.array(fr) * 1000, [100 * r.eff(f)[1] for f in fr], mk[k % len(mk)], ms=7, mfc="none",
                        mec="#d1531f", mew=1.5, ls="none", label="КПД полный, %s" % r.label)
        ax.axvspan(b1 * 1000, b2 * 1000, color="#e4e9f1", lw=0, zorder=0)
        ax.set_xlim(lo, hi)
        ax.set_ylim(60, 101)
        ax.grid(True, color="#d8d8d8", lw=0.6)
        ax.set_xlabel("f, МГц (точки КПД по балансу мощности на частотах адаптации сетки)"
                      if nom.m.get("eff_src") == "power" else "f, МГц (точки КПД на частотах расчёта ДН)")
        ax.set_ylabel("%")
        axfmt(ax)
        e = [nom.eff(f) for f in fl]
        if e:
            ax.set_title("%s: КПД излучательный %s %%, полный %s %%" % (
                bn, rng_txt(min(100 * v[0] for v in e), max(100 * v[0] for v in e)),
                rng_txt(min(100 * v[1] for v in e), max(100 * v[1] for v in e))))
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=8.5)
    fig.suptitle("КПД антенны по частоте%s. Полный КПД учитывает потери и рассогласование" % (
        (" " + calc_note()) if FIG_NOTE["fd"] else ""), fontsize=12)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.9, bottom=0.34, wspace=0.16)
    save_fig(fig, out, dpi=130)
    plt.close(fig)


def fig_3d(ff, PS, out, floor=-20.0):
    th, ph = np.asarray(ff["th"], float), np.asarray(ff["ph"], float)
    fsel = []
    for bn, b1, b2 in BANDS:
        fc = 0.5 * (b1 + b2)
        cand = [f for f in FFREQ if PS.get(f) and b1 - 1e-6 <= f <= b2 + 1e-6]
        if cand:
            fsel.append((bn, min(cand, key=lambda f: abs(f - fc))))
    fig = plt.figure(figsize=(13, 6.8))
    for k, (bn, f0) in enumerate(fsel):
        G = PS[f0]["G3"]
        r = np.clip((db(G / G.max()) - floor) / (-floor), 0, 1)
        phc = np.append(ph, ph[0] + 360.0)
        rc = np.concatenate([r, r[:, :1]], axis=1)
        T, Pp = np.meshgrid(np.radians(th), np.radians(phc), indexing="ij")
        X, Y, Z = rc * np.sin(T) * np.cos(Pp), rc * np.sin(T) * np.sin(Pp), rc * np.cos(T)
        ax = fig.add_subplot(1, len(fsel), k + 1, projection="3d")
        ax.plot_surface(X, Y, Z, facecolors=plt.cm.viridis(rc), rstride=1, cstride=1, linewidth=0.2, edgecolor="k",
                        alpha=0.85, shade=False)
        s = 0.55
        h = s / 2
        v = np.array([[-h, -h, -s], [h, -h, -s], [h, h, -s], [-h, h, -s], [-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0]])
        faces = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
        ax.add_collection3d(Poly3DCollection([v[f] for f in faces], facecolor="#9aa0a6", edgecolor="#555", alpha=0.35))
        ax.plot([0, 0], [0, 0], [0, 1.15], color="#d01c1c", lw=1.2)
        ax.text(0, 0, 1.22, "зенит", color="#a01010", fontsize=9, ha="center")
        ax.set_xlim(-1, 1)
        ax.set_ylim(-1, 1)
        ax.set_zlim(-1, 1)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=18, azim=-60)
        ax.set_axis_off()
        ax.set_title("%s, %s МГц: максимум на угле места %s°" % (bn, mhz(f0), nfs(PS[f0]["el_max"])), fontsize=11)
    sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(floor, 0))
    cb = fig.colorbar(sm, ax=fig.axes, shrink=0.55, pad=0.02)
    cb.set_label("уровень, дБ к максимуму")
    cb.ax.yaxis.set_major_formatter(COMMA)
    fig.suptitle("Объёмная ДН антенны на ящике (вид сбоку и чуть сверху): расстояние от центра равно уровню от %s до 0 дБ\n"
                 "к максимуму КУ, ящик показан условно (серый куб, верхняя грань в центре ДН)%s" % (
                     nf(floor, 0), (" " + calc_note()) if FIG_NOTE["fd"] else ""), fontsize=11)
    save_fig(fig, out, dpi=130, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ обозначения из ПРАВИЛА_КД.md
def designations(P=None):
    """Пары (наименование, код) исполнения расчёта из строки cube_ant таблицы правил КД (на втулках или на покупных
    стойках, по антенне из pkg\\stands.py); [] если строки нет."""
    return ST.rules_pairs(ST.des_table(P or {})["asm"], RULES)


def drw_info(tag):
    """Детали по генератору чертежей (pkg\\gen_drw.py, build_geometry): длины штырей, втулки, кабель, прокладка.
    Нужны, чтобы состав и сборка в паспорте совпадали со сборочным чертежом. None, если генератора нет или он упал."""
    try:
        import importlib
        if str(ROOT / "pkg") not in sys.path:
            sys.path.insert(0, str(ROOT / "pkg"))
        D = importlib.import_module("gen_drw")
        m = json.load(open(RUNS / tag / "metrics.json", encoding="utf-8"))
        G = D.build_geometry(m)
        holes = {b.key: [(float(h.x), float(h.y), float(h.d), str(h.role)) for h in b.holes] for b in G["boards"]}
        comp = []                                         # таблица состава сборочного чертежа (лист 2 СБ)
        try:
            key_of = {v: k for k, v in D.POS.items()}
            for r in D.comp_rows(G):
                if str(r[0]).strip():
                    q = str(r[3]).strip()
                    comp.append(dict(pos=int(r[0]), key=key_of.get(int(r[0])), code=str(r[1]).strip(),
                                     name=str(r[2]).strip(), qty=int(q) if q.isdigit() else None, note=str(r[4]).strip()))
        except Exception as e:                            # noqa: BLE001
            print("таблица состава сборочного чертежа недоступна: %s" % e)
            comp = []
        feats = {}                                        # окна в меди с кольцами и островками (выносные элементы плат)
        for b in G["boards"]:
            feats[b.key] = [dict(letter=c["letter"], r=float(c["r"]), isl=(float(c["isl"]) if c["isl"] else None),
                                 n=len(c["xy"])) for c in D.board_feats(b)]
        fs_ = bool(G.get("st"))                           # исполнение на покупных стойках: втулок нет, штыри из проволоки
        sl_mat = {} if fs_ else dict(getattr(D, "SL_MAT", {}) or {})
        tt_sb = D.sb_tt(G) if hasattr(D, "sb_tt") else []
        return dict(parts=G["parts"], H=float(G["H"]), Z=G["Z"], cab=dict(getattr(D, "CAB", {}) or {}),
                    cab_hole=getattr(D, "CAB_HOLE", None),
                    mat_pin=("латунная проволока %s" % D.MAT_WIRE.replace("Проволока ", "").replace("%s ", "")) if fs_
                    else getattr(D, "MAT_BRASS", ""),
                    st=G.get("st"), buy=(D.buy_names(G) if fs_ else {}), pos=dict(D.POS),
                    cu_win=G.get("cu_win"), sb_scale=G.get("sb_scale"),
                    mat_sl=sl_mat.get("name", getattr(D, "MAT_PTFE", "")), sl_mat=sl_mat,
                    sl_tol=dict(getattr(D, "SL_TOL", {}) or {}), sl_par=dict(getattr(D, "SL_PAR", {}) or {}),
                    t_cu=getattr(D, "T_CU", None), prot=getattr(D, "PROT", None), holes=holes, comp=comp,
                    tol=dict(cls=getattr(D, "PCB_CLASS", 4), cu=getattr(D, "CU_TOL", 0.03), gap=getattr(D, "GAP_TOL", 0.03),
                             hole=list(getattr(D, "HOLE_TOL", ()))),
                    fr4={b.key: (D.fr4(b.t) if hasattr(D, "fr4") else None) for b in G["boards"]},
                    board_t={b.key: float(b.t) for b in G["boards"]}, feats=feats,
                    tooling=(D.tooling(G) if hasattr(D, "tooling") else None),
                    tt_sb=tt_sb, mask_keep=getattr(D, "MASK_KEEP", 1.0), film_gauge=getattr(D, "FILM_GAUGE", None))
    except Exception as e:                                # noqa: BLE001
        print("сведения генератора чертежей недоступны: %s" % e)
        return None


def trim_elements(P):
    """Подстроечные элементы по описанию в params (_geo генератора конструкции): гребёнка на кольцах перемычек
    (comb, флаги on: 1 палец есть, 0 срезан, паз остаётся; окно доступа acc_r, acc_f в плате диска) и лепестки
    островка ввода (n_pet, w_pet, l_pet, pet_on). -> ([абзацы паспорта], текст порядка подстройки или None)."""
    g = (P or {}).get("_geo") or {}
    out = []
    comb = g.get("comb") or []
    if comb:
        on = g.get("on") or []
        c0 = comb[0]
        same = all(abs(float(c.get(k, 0)) - float(c0.get(k, 0))) < 1e-9 for c in comb for k in ("l", "w", "s"))
        dims = ("%s × %s мм в пазах меди шляпы с зазором %s мм" % (ng(float(c0["l"])), ng(float(c0["w"])), ng(float(c0["s"])))
                if same else "разных размеров")
        n_on = [sum(1 for v in row if v) for row in on] if on else []
        txt = "Подстроечная гребёнка на каждом кольце перемычки, %d пальцев %s (направления %s°)." % (
            len(comb), dims, ", ".join("%+d" % round(float(c.get("a", 0))) for c in comb))
        if n_on:
            txt += " В номинале на кольцах оставлено пальцев %s, остальные срезаны, паз остаётся." % (
                " и ".join(str(v) for v in n_on))
        if g.get("acc_r"):
            txt += " Доступ к гребёнке после сборки через окно ⌀%s мм в меди диска и отверстие %s × %s мм в плате " \
                   "диска над каждой перемычкой." % (ng(2 * float(g["acc_r"])), ng(2 * float(g.get("acc_f") or 0)),
                                                     ng(2 * float(g.get("acc_f") or 0)))
        txt += " Подгонка срезом пальца скальпелем по кромке кольца с удалением меди, ёмкость перемычки при этом " \
               "уменьшается."
        out.append(txt)
    n_pet = int(g.get("n_pet") or 0)
    if n_pet > 0:
        pon = g.get("pet_on")
        out.append("Отрезаемые лепестки островка ввода, %d шт. %s × %s мм%s. Подгонка срезом лепестка скальпелем с "
                   "удалением меди, ёмкость ввода при этом уменьшается." % (
                       n_pet, ng(float(g.get("w_pet") or 0)), ng(float(g.get("l_pet") or 0)),
                       (", в номинале оставлено %d" % sum(1 for v in pon if v)) if isinstance(pon, list) else ""))
    note = g.get("trim_note") or g.get("cj_note") or None
    return out, (str(note).strip() or None) if note else None


def plural_bush(name):
    """«втулка шляпы» -> «втулки шляпы» (винительный падеж множественного числа)."""
    return re.sub(r"^\s*[Вв]тулка\b", "втулки", name.strip())


def pcb_info(tag):
    """Сводка генератора плат (gen_pcb.py пишет pkg\\work\\<тег>\\pcb\\pcb_geom.json), если она уже есть."""
    p = ROOT / "pkg" / "work" / tag / "pcb" / "pcb_geom.json"
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:                                     # noqa: BLE001
        return None


def des_lookup(pairs, used, *keys, exclude=()):
    for n, c in pairs:
        nl = n.lower()
        if all(k in nl for k in keys) and not any(x in nl for x in exclude):
            used.add(c)
            return c
    return None


# ------------------------------------------------------------------ паспорт
def lst_dir(p, maxn=40):
    if not p.exists():
        return None
    items = sorted(p.iterdir(), key=lambda q: (q.is_file(), q.name.lower()))
    names = [q.name + ("\\" if q.is_dir() else "") for q in items]
    if len(names) > maxn:
        names = names[:maxn] + ["... (всего %d)" % len(names)]
    return names


def wrap(text, width=116, indent="   ", first=None):
    """Перенос абзаца по словам с отступом. Число не отрывается от единицы и от знака «×» (на время переноса
    пробел между ними неразрывный, в файл идёт обычный)."""
    text = re.sub(r"(?<=\d) (?=(дБи|дБ|МГц|ГГц|мм|мкм|%|шт\.|Ом|В|°)(?![А-Яа-яЁё]))", "\xa0", text)
    text = re.sub(r"\b([пП]|поз|разд)\. (?=\d)", "\\1.\xa0", text)     # «п. 12» не разрывается
    text = text.replace(" × ", "\xa0×\xa0")
    words = [w for w in re.split(r"[ \t\n]+", text) if w]
    lines, cur = [], (first if first is not None else indent)
    base = len(cur)
    for w in words:
        if len(cur) + len(w) + (1 if len(cur) > base else 0) > width and len(cur) > base:
            lines.append(cur.rstrip())
            cur = indent + w
            base = len(indent)
        else:
            cur += ("" if len(cur) == base else " ") + w
    if cur.strip():
        lines.append(cur.rstrip())
    return "\n".join(lines).replace("\xa0", " ")


def kv(key, val, w=34, ind="   "):
    """«ключ  значение» с выравниванием; длинный ключ на своей строке, значение под колонкой значений."""
    pad = " " * (len(ind) + w + 1)
    if len(key) > w:
        return wrap(key, indent=ind, first=ind) + "\n" + wrap(val, indent=pad, first=pad)
    first = ind + key.ljust(w) + " "
    return wrap(val, indent=pad, first=first)


def item(k, text):
    return wrap(text, first="   %d) " % k, indent="      ")


def chk_kind(nom, r):
    """Чем проверочный расчёт отличается от номинала, словами (для сводки и заголовка п. 3.3)."""
    k = []
    fdi, fdn = r.m.get("fd") or {}, nom.m.get("fd") or {}
    if r.fd and fdi.get("sym") is False and fdn.get("sym") is not False:
        k.append("полная модель без симметрии")
    elif r.fd and fdi.get("dS") and fdi.get("dS") != fdn.get("dS"):
        k.append("другой критерий сходимости")
    elif not r.fd and r.mesh_n() != nom.mesh_n():
        k.append("другая сетка")
    if r.P.get("feed") == "coax" or r.P.get("cable"):
        k.append("с кабелем")
    return k or ["другая сетка"]


def tech_req():
    """Требование ТЕХНОЛОГИЧНОСТЬ.md разд. 10.1 п. 1 (номинал на краях полос не хуже ...), None если не прочитать."""
    try:
        sec = TECH.read_text(encoding="utf-8").split("### 10.1", 1)[1].split("\n### ", 1)[0]
        mm = re.search(r"\n1\. \*\*Запас по K_стU\.\*\*.*?не хуже (\d+,\d+)", sec, re.S)
        return float(mm.group(1).replace(",", ".")) if mm else None
    except Exception:                                     # noqa: BLE001
        return None


def verdict_txt(k8, k3, yrows, TRI, full=False):
    """Прямой вывод сводки и п. 3.4: номинал по расчёту, доля годных без подстройки словами (первая строка json, меньший
    σ подтрава), нужна ли серии подрезка."""
    r0 = yrows[0]
    ok_nom = max(k8[0], k3[0]) <= KLIM
    s = "%s по расчёту %s%s" % ("Номинал" if full else "номинал", "в норме" if ok_nom else "выше нормы",
                                 (" (K_стU B8 %s, B3 %s)" % (nf(k8[0]), nf(k3[0]))) if full else "")
    s += "%s без подстройки годных %s" % (". Но" if full else ", но", TD.frac_words(r0["no"])) if ok_nom else \
        ", без подстройки годных %s" % TD.frac_words(r0["no"])
    if TRI and r0.get("trim") and r0["trim"] > r0["no"] and r0["no"] < 0.9:
        s += ", серия только с подрезкой кольца перемычки по измерению K_стU (раздел 7)"
    return s


def etch_window_txt(tag, tol_, TRI, s34):
    """Раздел 6, п. 2: допуск чертежа на кольцевой зазор и кольцо против электрического окна по расчётам подтрава
    (файлы runs, «проверка <тег>: подтрав ...»). Начинается с «. », пусто, если расчётов подтрава нет."""
    et = TD.etch_tols(tag)
    if not et:
        return ""
    bad = [q for q in et if max(q["k8"], q["k3"]) > KLIM]
    s = (". Допуск чертежа (±%s мм на кольцевой зазор и ±%s мм на диаметр кольца и островка, возможности изготовителя "
         "по классу точности %s)" % (ng(tol_.get("gap") or 0.03), ng(tol_.get("cu") or 0.03), tol_.get("cls", 4)))
    if bad:
        q = bad[0]
        s += (" шире электрического окна: по расчёту допусков подтрав %s мм по контуру меди (зазоры шире на %s мм) уже "
              "даёт K_стU %s до %s%s (п. 3.%d). Поэтому годность платы по размерам не означает годности антенны по "
              "K_стU, годность %s измерение K_стU (п. 4)%s" % (
                  ng(q["e"]), ng(2 * q["e"]), "B3" if q["k3"] >= q["k8"] else "B8", nf(max(q["k3"], q["k8"])),
                  "".join(", подтрав %s мм до %s" % (ng(r["e"]), nf(max(r["k3"], r["k8"]))) for r in bad[1:]), s34,
                  "решают" if TRI else "решает",
                  " и подрезка платы шляпы под подрезку (раздел 7)" if TRI else ""))
    else:
        s += (": по расчёту допусков подтрав до %s мм по контуру меди оставляет K_стU в норме (п. 3.%d)" % (
            ng(et[-1]["e"]), s34))
    return s


def passport(tag, out_dir, nom, chks, tols, fils, PS, Gm, pairs, figs, checks, yield_path=None):
    P, m = nom.P, nom.m
    TRI = TD.trim_info(tag, yield_path)                   # плата шляпы под подрезку (её расчёты) или None
    YI = TRI["Y"] if TRI else TD.yield_info(tag, yield_path)    # доля годных (json суперпозиции) или None
    yrows = (YI or {}).get("rows") or []
    today = datetime.date.today().strftime("%d.%m.%Y")
    used = set()
    bush = [n for n, c in pairs if "втулк" in n.lower()]
    dw = drw_info(tag)
    dparts = (dw or {}).get("parts") or {}
    pcb = pcb_info(tag) or {}
    FI = Gm.get("film_info")                              # реальный стек под нижней платой (params.film) или None
    STI = Gm.get("st")                                    # исполнение на покупных стойках или None
    CAP = bool(STI) and ST.cap_on(P)                      # исполнение под колпаком PETG с юбкой и воротником
    DC = ST.des_cap(P)
    STOPS = CAP and ST.stops_on(P)                        # колпак с упорами прижима (вариант крепления б)
    COL = CAP and ST.col_on(P)                            # металлический воротник на ящике
    SK50 = CAP and any(it.get("g") == "skirt" and it["mat"]["eps"] < 2.2 for it in P.get("xb") or [])   # юбка 50 %
    if STOPS:
        bumper = next(it for it in P["xb"] if it.get("g", "").startswith("bump") and "cyl" in it)
        bumper_diameter = ng(2 * bumper["cyl"][2])
    pos_film_ = ((dw or {}).get("pos") or {}).get("film", 10)
    n_film_tt = next((i for i, s in enumerate((dw or {}).get("tt_sb") or [], 1)
                      if s.startswith("Прокладку поз. %d " % pos_film_)), None)
    n_br_ = next((i for i, s in enumerate((dw or {}).get("tt_sb") or [], 1)       # мостики припоя, маска и лак
                  if s.startswith("Мостики припоя")), None)
    d_cab = 2 * float(P.get("r_co", 2.5))
    cab_hole = (pcb.get("cable") or {}).get("hole")
    d_ant = des_lookup(pairs, used, "антенн") or DEF_DES["ant"]
    d_bot = des_lookup(pairs, used, "плат", "нижн") or DEF_DES["bot"]
    d_hat = des_lookup(pairs, used, "плат", "шляп") or DEF_DES["hat"]
    d_disk = des_lookup(pairs, used, "плат", "диск") or DEF_DES["disk"]
    L = []
    a = L.append
    b8, b3 = BANDS[0], BANDS[1]
    k8, k3 = nom.kband(*b8[1:]), nom.kband(*b3[1:])
    cube = "%s × %s × %s мм" % (ng(Gm["a_cube"]), ng(Gm["a_cube"]), ng(Gm["a_cube"]))
    sl = Gm["slabs"]
    tcu, zt = Gm["tcu"], Gm["zt"]
    fd = Gm["feed"]
    a("АНТЕННА B8 + B3 (%s-%s / %s-%s МГц) НА ВЕРХНЕЙ ГРАНИ МЕТАЛЛИЧЕСКОГО ЯЩИКА %s мм," % (
        mhz(b8[1]), mhz(b8[2]), mhz(b3[1]), mhz(b3[2]), ng(Gm["a_cube"])))
    if STI:
        a("ТРИ ОДНОСТОРОННИЕ ПЛАТЫ FR4 НА ПОКУПНЫХ СТОЙКАХ М3, ВЫСОТА %s мм, ГАБАРИТ %s × %s мм" % (
            nf(Gm["H"], 1), ng(Gm["foot"][0]), ng(Gm["foot"][1])))
    else:
        a("ТРИ ОДНОСТОРОННИЕ ПЛАТЫ FR4, ВЫСОТА %s мм, ГАБАРИТ %s × %s мм" % (nf(Gm["H"], 1), ng(Gm["foot"][0]),
                                                                           ng(Gm["foot"][1])))
    ant_nm = next((n for n, c in pairs if c == d_ant), "антенна")
    a(wrap("Обозначение МГТУ.%s (%s, сборочный чертёж МГТУ.%sСБ). Платы МГТУ.%s (нижняя), МГТУ.%s (шляпы), МГТУ.%s "
           "(диска)%s. Паспорт составлен %s по расчёту CST Studio Suite 2026 (%s). Образец не изготавливался и не "
           "измерялся.%s" % (d_ant, ant_nm, d_ant, d_bot, d_hat, d_disk,
                             (", исполнение платы шляпы под подрезку МГТУ.%s%s для макетной партии (раздел 7)" % (
                                 d_hat, TD.SUFFIX)) if TRI else "", today, FD_TXT if nom.fd else "Time Domain",
                             (" Исполнение на покупных стойках М3 из полиамида, зазоры между платами равны длинам "
                              "стоек %s и %s мм. Прежнее исполнение на точёных втулках устарело, по нему не "
                              "изготавливать." % (ng(Gm["gap1"]), ng(Gm["gap2"]))) if STI else ""),
           first="", indent=""))
    a("")
    # 1. назначение
    a("1. НАЗНАЧЕНИЕ")
    a(wrap("Антенна сотовой связи диапазонов B8 (%s-%s МГц) и B3 (%s-%s МГц) для металлического ящика %s с платой "
           "управления внутри. Антенна ставится на верхнюю грань ящика по центру, над отверстием ⌀%s мм, через которое из "
           "ящика выходит кабель." % (mhz(b8[1]), mhz(b8[2]), mhz(b3[1]), mhz(b3[2]), cube, ng(Gm["d_h"]))))
    a(wrap("Гальванической связи с ящиком нет. Нижняя плата лежит на грани через изолирующую плёнку %s мм, медь у неё "
           "только сверху. По высокой частоте медь нижней платы связана с гранью ёмкостью, ящик работает противовесом "
           "и излучает вместе с антенной." % nf(Gm["film"], 1)))
    a(wrap("Требование K_стU (КСВН) не более %s в обеих полосах. ДН круговая по азимуту, максимум над горизонтом, в зените "
           "ноль. Поляризация линейная вертикальная." % nf(KLIM, 1)))
    if CAP:
        if not COL:
            a(wrap("Исполнение для ящика без воротника. Антенна работает только под колпаком %s из PETG (124 × 124 × 37 мм) "
                   "с юбкой %s (250 × 250 × 20 мм, две печатные половины). Установка по монтажному чертежу %sМЧ (папка "
                   "05_Колпак_и_установка). Колпак и юбка вошли в расчёт, юбка поднимает усиление у горизонта в B3, без "
                   "них характеристики разд. 3 не выполняются. Металла рядом с антенной нет: изготавливаются только платы "
                   "и печатные детали, остальное покупное. Металлический воротник по краю грани (четвертьволновый "
                   "дроссель) поднял бы усиление у горизонта в B8 ещё примерно на 1,5 дБ (ОТЧЁТ_колпак.md)." % (
                       DC["cap"], DC["skirt"], DC["asm"])))
        if COL:
          a(wrap("Исполнение для ящика с воротником. Антенна работает только под колпаком %s из PETG (124 × 124 × 37 мм) с "
               "юбкой %s (250 × 250 × 20 мм, две печатные половины) на ящике с металлическим воротником %s: фланец лежит на "
               "грани по периметру, стенки опущены на 80 мм вдоль боковых граней с зазором 10 мм. Установка по "
               "монтажному чертежу %sМЧ (папка 05_Колпак_и_установка). Колпак, юбка и воротник подняли ДН к горизонту и "
               "вошли в расчёт, поэтому без них характеристики разд. 3 не выполняются. Металл воротника рядом с "
               "антенной оправдан: он поднимает усиление у горизонта в B8 примерно на 1,5 дБ, без него K_стU не хуже, "
               "но в B8 у горизонта около -1,5 дБи (ОТЧЁТ_колпак.md, вариант без воротника)." % (
                   DC["cap"], DC["skirt"], DC["collar"], DC["asm"])))
        if STOPS:
            bumper_size = "10×3" if bumper_diameter == "10" else bumper_diameter
            a(wrap("Колпак прижимает антенну к грани: 4 упора PETG из крыши колпака через покупные полиуретановые "
                   f"бамперы ⌀{bumper_size} давят на головки винтов стоек 14 мм. Под колпаком на грани лежит плоская рамка PETG "
                   "%s: её центрируют стенки колпака, а она держит нижнюю плату и прокладку, так антенна встаёт под "
                   "упоры. Упоры, бамперы и рамка есть в расчётной модели. Антенна %s отличается от предыдущей антенны "
                   "%s (под колпаком без упоров, с воротником) медью плат и колпаком%s: платы и колпаки "
                   "двух исполнений не взаимозаменяемы; штыри, прокладка%s общие." % (
                       DC.get("frame", ""), DC["asm"], ST.DES_CAP["asm"], "" if COL else ", воротника нет",
                       ", юбка и воротник" if COL else " и юбка")))
    a("")
    # 2. конструкция
    a("2. КОНСТРУКЦИЯ (размеры модели расчёта в мм, x и y от центра грани, высота z от поверхности грани)")
    if STI:
        a(wrap("Три платы FR4 одна над другой на воздушных зазорах, зазоры задают покупные шестигранные стойки М3 мама-мама "
               "из полиамида ПА66 по углам плат. Медь у каждой платы только сверху, отверстия без металлизации. Штыри "
               "проходят сквозь отверстия плат, все пайки сверху на медь своей платы, пока над ней ещё ничего нет. "
               "Стойки крепятся только сверху винтами через верхнюю плату своего уровня, под нижней платой ничего не "
               "выступает."))
    else:
        a(wrap("Три платы FR4 одна над другой на воздушных зазорах. Медь у каждой платы только сверху, отверстия без "
               "металлизации. Штыри проходят сквозь отверстия плат, все пайки сверху на медь своей платы, пока над ней ещё "
               "ничего нет."))
    FI = Gm.get("film_info")
    gx = Gm.get("gnd")
    if FI:                                                # реальный стек: изделие по слоям, модель одним слоем
        a(kv("Прокладка", "%s %s под всей нижней платой (ε %s, tgδ %s), z от 0 до %s, %s" % (
                              str(FI.get("mat") or SF.MAT).capitalize(), ng(FI["t"]), nf(FI["eps"], 1), ng(FI["tand"]),
                              ng(FI["t"]), "не клеится, вместе с нижней платой её держит рамка и прижимает колпак "
                              "упорами" if STOPS else "приклеена или прижата к грани и к нижней плате без воздуха")))
        a(kv("Нижняя плата", "%s × %s, FR4 %s (ε %s, tgδ %s), z от %s до %s, сплошная медь %s сверху (земля антенны)" % (
            ng(Gm["Lp"]), ng(Gm["Wp"]), ng(Gm["tp"]), nf(FI["eps_board"], 1), ng(FI["tand_board"]), ng(Gm["film"]),
            ng(zt), ("%s × %s" % (ng(gx[0]), ng(gx[1]))) if gx else "")))
        a(kv("В модели расчёта", "нижняя плата и прокладка одним слоем %s от 0 до %s с ε %s и tgδ %s (слои соединены "
                                 "последовательно, у слоя та же ёмкость на единицу площади, это точно для поля, "
                                 "нормального к плате, а под медью земли оно почти нормально к плате)" % (
                                     ng(FI["t_eq"]), ng(zt), ng(FI["eps_eq"]), ng(FI["tand_eq"], 4))))
    else:
        a(kv("Плёнка изолирующая", "%s под нижней платой, z от 0 до %s (в модели воздушный зазор)" % (
            nf(Gm["film"], 1), nf(Gm["film"], 1))))
        a(kv("Нижняя плата", "%s × %s, FR4 %s, z от %s до %s, сплошная медь %s сверху (земля антенны)" % (
            ng(Gm["Lp"]), ng(Gm["Wp"]), nf(Gm["tp"], 1), nf(Gm["film"], 1), nf(zt, 1),
            ("%s × %s" % (ng(gx[0]), ng(gx[1]))) if gx else "")))
    pos_ = (dw or {}).get("pos") or {}
    if Gm["gap1"] is not None:
        a(kv("Воздушный зазор 1", "%s (от меди нижней платы до низа платы шляпы%s)" % (
            ng(Gm["gap1"]), (", задают стойки %s мм поз. %s" % (ng(STI["levels"]["hat"]["L"]), pos_.get("st_hat", "-")))
            if STI else "")))
    if sl:
        hat, s0 = Gm["hat"] or {}, sl[0]
        a(kv("Плата шляпы", "%s × %s, диэлектрик FR4 %s, z от %s до %s, медь шляпы %s сверху" % (
            ng(s0["a"]), ng(s0["b"]), ng(s0["t"]), ng(s0["z1"]), ng(s0["z2"]),
            ("%s × %s" % (ng(hat["a"]), ng(hat["b"]))) if hat else "")))
        wf = Gm.get("hat_feed_win")
        if wf:
            a(kv("", "окно в меди шляпы ⌀%s в центре, сквозь него без касания проходит штырь питания" % ng(2 * wf[2])))
        rw = Gm.get("ring_win") or []
        if rw and Gm["rings"]:
            a(kv("", "%d окна ⌀%s %s, в окнах кольца перемычек ⌀%s (кольцевой зазор %s, ёмкость перемычки)" % (
                len(rw), ng(2 * rw[0][2]), pts_txt([(w[0], w[1]) for w in rw]), ng(2 * Gm["rings"][0][2]),
                ng(Gm["ring_gap"]))))
        if STI:                                           # окна в меди шляпы под винты стоек
            cw_ = (dw or {}).get("cu_win") or {}
            a(kv("", "4 отверстия ⌀%s под винты стоек %s, окна в меди шляпы вокруг них ⌀%s (в модели ⌀%s, отступ меди "
                     "от неметаллизированного отверстия %s по требованию изготовителя плат)" % (
                         ng(ST.DRILL), pts_txt(STI["levels"]["hat"]["xy"]), ng(cw_.get("d_cu") or 0),
                         ng(cw_.get("d_model") or 0), ng(ST.CLR_NPTH))))
    if Gm["gap2"] is not None:
        a(kv("Воздушный зазор 2", "%s (от меди шляпы до низа платы диска%s)" % (
            ng(Gm["gap2"]), (", задают стойки %s мм поз. %s" % (ng(STI["levels"]["disk"]["L"]), pos_.get("st_disk", "-")))
            if STI else "")))
    if len(sl) > 1:
        s1, dk = sl[1], Gm["disk"] or {}
        a(kv("Плата диска", "%s × %s, диэлектрик FR4 %s, z от %s до %s, медный диск ⌀%s сверху" % (
            ng(s1["a"]), ng(s1["b"]), ng(s1["t"]), ng(s1["z1"]), ng(s1["z2"]), ng(2 * dk["r"]) if dk else "")))
        if Gm.get("disk_win") and Gm.get("isl"):
            a(kv("", "в центре диска окно ⌀%s, в нём островок ввода ⌀%s (кольцевой зазор %s, ёмкость ввода)" % (
                ng(2 * Gm["disk_win"][2]), ng(2 * Gm["isl"]["r"]), ng(Gm["isl_gap"]))))
        if STI:
            a(kv("", "4 отверстия ⌀%s под винты стоек %s вне меди диска" % (ng(ST.DRILL),
                                                                          pts_txt(STI["levels"]["disk"]["xy"]))))
    if STI:                                               # покупные стойки и винты (есть в модели, полиамид)
        sc_ = (STI.get("screw") or {})
        for lk, nm_, where in (("hat", "Стойки шляпы", "от меди нижней платы до низа платы шляпы, торец на меди нижней "
                                                       "платы"),
                               ("disk", "Стойки диска", "от меди шляпы до низа платы диска, торец на меди шляпы")):
            lv_ = STI["levels"][lk]
            a(kv(nm_, "%d шт. покупные шестигранные М3×%s мама-мама из полиамида ПА66 под ключ %s %s, %s, винт М3×%s "
                      "сверху через плату, головка над платой" % (
                          lv_["n"], ng(lv_["L"]), ng(lv_["s"], 2), pts_txt(lv_["xy"]), where, ng(sc_.get("L") or 0))))
        a(kv("Полиамид в модели", "стойки призмами под ключ %s, головки винтов цилиндрами ⌀%s × %s, ε %s, tgδ %s "
                                  "(обычная влажность), стержней винтов и отверстий под них в FR4 в модели нет" % (
                                      ng(STI["levels"]["hat"]["s"], 2), ng(STI["levels"]["hat"]["head_d"]),
                                      ng(STI["levels"]["hat"]["head_k"]), nf(STI["nylon"]["eps"], 1),
                                      ng(STI["nylon"]["tand"]))))
    for key, nm, txt in (("hat_pins", "Штыри шляпы", "от меди нижней платы до меди шляпы, пайка на обе"),
                         ("jumpers", "Перемычки", "от меди нижней платы до колец в окнах шляпы, пайка на медь нижней "
                                                  "платы и на кольца"),
                         ("disk_pins", "Штыри диска", None)):
        pp = Gm[key]
        if not pp:
            continue
        ds = sorted({round(2 * float(q["r"]), 3) for q in pp})
        if txt is None:
            h1 = float(pp[0]["h1"])
            start = "от низа платы шляпы (торец заподлицо)" if sl and _close(h1, sl[0]["h"]) else (
                "от меди шляпы" if _close(h1, Gm["hat_lv"]) else "с высоты %s" % ng(zt + h1))
            txt = "%s сквозь плату шляпы до диска, пайка на медь шляпы и на диск" % start
        a(kv(nm, "%d шт. ⌀%s %s, %s" % (len(pp), "/".join(ng(d) for d in ds),
                                        pts_txt([(float(q["x"]), float(q["y"])) for q in pp]), txt)))
    a(kv("Штырь питания", "⌀%s в точке (%s; %s), одним куском от кабеля сквозь нижнюю плату и окно шляпы до островка "
                          "ввода, пайка на островок%s" % (
                              ng(fd["d"]), ng(fd["x"]), ng(fd["y"]),
                              (", жила кабеля паяется к его нижнему концу сбоку внахлёст (в модели порт у основания "
                               "штыря)") if STI else "")))
    a(kv("Полная высота", "%s над гранью по модели (медь %s мкм)%s, без галтелей припоя и выступа штырей%s" % (
        nf(Gm["H"], 1), ng(1000 * tcu, 1), (", %s по сборочному чертежу (фольга %s мкм)" % (
            ng(dw["H"], 2), ng(1000 * dw["t_cu"]))) if dw and dw.get("t_cu") else "",
        (", до верха головок винтов на плате диска %s по сборочному чертежу" % ng(
            dw["Z"]["zd1"] + float(((dw.get("parts") or {}).get("screw") or {}).get("head_k") or 0), 2))
        if STI and dw else "")))
    a(kv("Габарит в плане", "%s × %s" % (ng(Gm["foot"][0]), ng(Gm["foot"][1]))))
    a("")
    # 3. характеристики
    a("3. ХАРАКТЕРИСТИКИ (РАСЧЁТ CST STUDIO SUITE 2026, %s)" % (FD_TXT.upper() if nom.fd else "TIME DOMAIN"))
    a(" Сводка")
    a(kv("Полосы", "B8 %s-%s МГц, B3 %s-%s МГц" % (mhz(b8[1]), mhz(b8[2]), mhz(b3[1]), mhz(b3[2]))))
    a(kv("K_стU в полосах, номинал", "B8 %s, B3 %s (требование не более %s)" % (nf(k8[0]), nf(k3[0]), nf(KLIM, 1))))
    kinds = []                                            # чем проверки модели отличаются от номинала (сетка, кабель...)
    for r in chks:
        kinds += [k for k in chk_kind(nom, r) if k not in kinds]
    if chks:
        a(kv("K_стU в проверке модели", "B8 до %s, B3 до %s (%s, п. 3.3)" % (
            nf(max(r.kband(*b8[1:])[0] for r in chks)), nf(max(r.kband(*b3[1:])[0] for r in chks)), ", ".join(kinds))))
    if tols:
        w8 = max(tols, key=lambda r: r.kband(*b8[1:])[0])
        w3 = max(tols, key=lambda r: r.kband(*b3[1:])[0])
        a(kv("K_стU при отклонениях (п. 3.%d)" % (4 if chks else 3), "B8 до %s (%s), B3 до %s (%s)" % (
            nf(w8.kband(*b8[1:])[0]), w8.label, nf(w3.kband(*b3[1:])[0]), w3.label)))
    yph = TD.yield_phrase(YI, trim=bool(TRI))
    if yph:                                               # доля годных из json суперпозиции (числа не в коде)
        a(kv("Доля годных (оценка, п. 3.%d)" % (4 if chks else 3), "%s%s" % (yph, " (раздел 7)" if TRI else "")))
        a(kv("Вывод", verdict_txt(k8, k3, yrows, TRI)))
    elif STI:
        a(kv("Доля годных", "не посчитана%s" % ("" if tols else ", допуски тоже не посчитаны")))
    e8n, e3n = nom.eff_band(*b8[1:]), nom.eff_band(*b3[1:])
    if e8n and e3n:
        lo3 = min([e3n[0]] + [r.eff_band(*b3[1:])[0] for r in chks if r.eff_band(*b3[1:])])
        a(kv("КПД полный", "B8 %s %%, B3 %s %%%s" % (rng_txt(100 * e8n[0], 100 * e8n[1]), rng_txt(100 * e3n[0], 100 * e3n[1]),
                                                    (" (на мелкой сетке от %s %%)" % pct(lo3)) if lo3 < e3n[0] - 0.005 else "")))
    s8 = [PS[f] for f in FFREQ if PS.get(f) and b8[1] - 1e-6 <= f <= b8[2] + 1e-6]
    s3 = [PS[f] for f in FFREQ if PS.get(f) and b3[1] - 1e-6 <= f <= b3[2] + 1e-6]
    if s8 and s3:
        a(kv("КУ в максимуме ДН", "B8 %s дБи, B3 %s дБи" % (rng_txt(min(s["gmax"] for s in s8), max(s["gmax"] for s in s8), 1),
                                                         rng_txt(min(s["gmax"] for s in s3), max(s["gmax"] for s in s3), 1))))
        a(kv("КУ у горизонта, среднее", "B8 %s дБи, B3 %s дБи" % (
            rng_txt(min(s["hor_mean"] for s in s8), max(s["hor_mean"] for s in s8), 1),
            rng_txt(min(s["hor_mean"] for s in s3), max(s["hor_mean"] for s in s3), 1))))
        la = [(bn, [s for s in ss if s.get("low_above")]) for bn, ss in (("B8", s8), ("B3", s3))]
        la = [(bn, ss) for bn, ss in la if ss]
        a(kv("ДН", "круговая по азимуту (у горизонта неравномерность до %s дБ), максимум на угле места от %s° до %s° в "
                   "B8 и от %s° до %s° в B3, в зените ноль%s" % (
                       nf(max(s["hor_max"] - s["hor_min"] for s in s8 + s3), 1),
                       nfs(min(s["el_max"] for s in s8)), nfs(max(s["el_max"] for s in s8)),
                       nfs(min(s["el_max"] for s in s3)), nfs(max(s["el_max"] for s in s3)),
                       "".join(", в %s ниже горизонта лепесток до %s дБ, выше уровня -3 дБ (п. 3.%d)" % (
                           bn, nf(max(s["low"][0] for s in ss), 1), 7 + (1 if chks else 0) + (1 if fils else 0) - 1)
                               for bn, ss in la))))
    elif not PS:
        a(kv("ДН и КУ", "будут добавлены после расчёта с мониторами дальнего поля (в этом расчёте их не было)"))
    a(kv("Поляризация", "линейная вертикальная"))
    a(kv("Высота и габарит", "%s мм над гранью, %s × %s мм в плане" % (nf(Gm["H"], 1), ng(Gm["foot"][0]),
                                                                     ng(Gm["foot"][1]))))
    if nom.fd:                                            # частотный решатель (fd2runs.py): настройки из ключа fd
        fdm = m.get("fd") or {}
        nck = int(fdm.get("checks") or 2)
        a(wrap("3.1 Модель. Ящик %s, %s, стенка %s мм, отверстие ⌀%s мм в центре верхней грани. %s, медь %s мкм. "
               "Порт 50 Ом у основания штыря питания на меди нижней платы (ввод кабеля без самого "
               "кабеля). Расчёт частотным решателем на тетраэдрах второго порядка с адаптацией сетки по S-параметрам на "
               "%s МГц (изменение S-параметров не больше %s %s %s подряд)%s, %s. Решатель во временной области на "
               "гекса-сетке кольцевые зазоры 0,3 мм в меди не разрешает (проверено сравнением с частотным решателем), "
               "поэтому расчёт частотный. Графики в папке 04_Характеристики." % (
                   cube, "алюминий" if Gm["cube_mat"] == "Al" else Gm["cube_mat"], ng(Gm["t_w"]), ng(Gm["d_h"]),
                   mats_txt(Gm), ng(1000 * tcu),
                   ", ".join(mhz(f) for f in (fdm.get("adapt") or FFREQ)), ng(float(fdm.get("dS") or 0.01), 4),
                   {1: "один", 2: "два", 3: "три", 4: "четыре"}.get(nck, str(nck)), steps_word(nck).replace(
                       "шаг", "проход"),
                   (", после адаптации %s тетраэдров" % "{:,}".format(int(fdm["cells"])).replace(",", " "))
                   if fdm.get("cells") else "",
                   "четверть модели с двумя плоскостями симметрии (конструкция и ввод зеркальны по x и по y)"
                   if fdm.get("sym") else "полная модель без плоскостей симметрии"), first=" ", indent="   "))
        if CAP:
            a(wrap(("В модели есть колпак и юбка из PETG (ε 2,6, tgδ 0,01, одним сплошным телом) и воротник из "
                    "идеального проводника с фланцем на грани (контакт по всей площади фланца), размеры по чертежам "
                    "папки 05_Колпак_и_установка." if COL else
                    "В модели есть колпак с упорами, рамка и дно юбки из PETG (ε 2,6, tgδ 0,01), стенки юбки "
                    "(%s) и бамперы (ε 3,5, tgδ 0,05), размеры по чертежам папки 05_Колпак_и_установка; воротника нет."
                    % ("ε 1,8, tgδ 0,006" if SK50 else "ε 2,6, tgδ 0,01")), indent="   "))
    else:
        a(wrap("3.1 Модель. Ящик %s, %s, стенка %s мм, отверстие ⌀%s мм в центре верхней грани. %s, "
               "медь %s мкм. Порт 50 Ом у основания штыря питания на меди нижней платы (ввод кабеля без самого кабеля). "
               "Гекса-сетка %s, установление до %s дБ энергии. Графики в папке 04_Характеристики." % (
                   cube, "алюминий" if Gm["cube_mat"] == "Al" else Gm["cube_mat"], ng(Gm["t_w"]), ng(Gm["d_h"]),
                   mats_txt(Gm), ng(1000 * tcu), mesh_txt(nom).replace("сетка ", ""),
                   nf(float(m.get("energy_db", P.get("ss", -50))), 0)), first=" ", indent="   "))
    a(" 3.2 Согласование, номинал (рисунок K_стU.png)")
    ok = max(k8[0], k3[0]) <= KLIM
    a(kv("K_стU в полосе, наибольший", "B8 %s (на %s МГц), B3 %s (на %s МГц). Требование не более %s %s." % (
        nf(k8[0]), mhz(k8[1]), nf(k3[0]), mhz(k3[1]), nf(KLIM, 1), "выполнено" if ok else "НЕ ВЫПОЛНЕНО")))
    e8 = [nom.kat(f) for f in (b8[1], 0.5 * (b8[1] + b8[2]), b8[2])]
    e3 = [nom.kat(f) for f in (b3[1], 0.5 * (b3[1] + b3[2]), b3[2])]
    a(kv("K_стU на краях и в середине", "B8 %s (%s / %s / %s МГц), B3 %s (%s / %s / %s МГц)" % (
        " / ".join(nf(v) for v in e8), mhz(b8[1]), mhz(0.5 * (b8[1] + b8[2])), mhz(b8[2]),
        " / ".join(nf(v) for v in e3), mhz(b3[1]), mhz(0.5 * (b3[1] + b3[2])), mhz(b3[2]))))
    mins = []
    for bn, b1, b2 in BANDS:
        mm_ = nom.minima(b1, b2)
        if mm_:
            mins.append("%s %s" % (bn, " и ".join("%s на %s МГц" % (nf(k), mhz(f)) for f, k in mm_)))
    if mins:
        a(kv("Минимумы K_стU", ", ".join(mins)))
    for lim in (KLIM, 2.0):
        parts = []
        for bn, b1, b2 in BANDS:
            r_ = nom.band_le(b1, b2, lim)
            parts.append("%s %s" % (bn, ("%s-%s МГц" % (mhz(r_[0]), mhz(r_[1]))) if r_ else "нет"))
        a(kv("Полоса по K_стU ≤ %s" % nf(lim, 1), ", ".join(parts)))
    parts = []
    for bn, b1, b2 in BANDS:
        r_ = nom.band_le(b1, b2, KLIM)
        if r_ and r_[0] <= b1 + 1e-9 and r_[1] >= b2 - 1e-9:
            parts.append("%s %d МГц снизу и %d МГц сверху" % (bn, round(1000 * (b1 - r_[0])), round(1000 * (r_[1] - b2))))
        else:
            parts.append("%s нет (полоса не перекрыта)" % bn)
    a(kv("Запас полосы по K_стU ≤ %s" % nf(KLIM, 1), ", ".join(parts)))
    sec = 3
    if chks:
        a(" 3.%d Проверка модели (то же изделие, %s, рисунки K_стU.png и КПД.png)" % (sec, ", ".join(kinds)))
        for r in chks:
            q8, q3 = r.kband(*b8[1:]), r.kband(*b3[1:])
            e_8, e_3 = r.eff_band(*b8[1:]), r.eff_band(*b3[1:])
            et = (", КПД полный B8 %s %%, B3 %s %%" % (rng_txt(100 * e_8[0], 100 * e_8[1]),
                                                      rng_txt(100 * e_3[0], 100 * e_3[1]))) if e_8 and e_3 else ""
            st = r.settled()
            extra = (". Расчёт установился только до %s дБ при норме %s дБ" % (nf(st, 0), nf(float(r.P.get("ss", -50)), 0))
                     ) if st is not None else ""
            a(kv(r.label, "K_стU B8 до %s, B3 до %s%s%s" % (nf(q8[0]), nf(q3[0]), et, extra)))
        ks8 = [k8[0]] + [r.kband(*b8[1:])[0] for r in chks]
        ks3 = [k3[0]] + [r.kband(*b3[1:])[0] for r in chks]
        d8_, d3_ = max(ks8) - min(ks8), max(ks3) - min(ks3)
        nd_ = 3 if max(d8_, d3_) < 0.01 else 2              # малую разницу видно только третьим знаком
        a(wrap("Наибольший K_стU в полосах отличается от номинала до %s в B8 и до %s в B3, наибольшие значения %s и %s, "
               "%s." % (nf(d8_, nd_), nf(d3_, nd_), nf(max(ks8)), nf(max(ks3)),
                        "в пределах требования" if max(max(ks8), max(ks3)) <= KLIM else "выше требования")))
        for bn, b1, b2 in BANDS:
            eb = [r.eff_band(b1, b2) for r in chks if r.eff_band(b1, b2)]
            en = nom.eff_band(b1, b2)
            if eb and en and min(v[0] for v in eb) < en[0] - 0.03:
                lows = [v[0] for v in eb]
                same = len(lows) > 1 and max(lows) - min(lows) <= 0.03
                a(wrap("На мелких сетках наименьший полный КПД в %s %s %% против %s %% у номинала.%s" % (
                    bn, pct(min(lows)), pct(en[0]),
                    " Мелкие сетки согласуются между собой, поэтому для КПД в %s ближе к истине они." % bn if same else
                    "")))
        sec += 1
    a(" 3.%d Допуски (расчёт, меняется один фактор, остальное как в номинале%s)" % (
        sec, ", рисунок K_стU_допуски.png" if tols else ""))
    if tols:
        good, bad = [], []
        for r in tols:
            q8, q3 = r.kband(*b8[1:]), r.kband(*b3[1:])
            e_8, e_3 = r.eff_band(*b8[1:]), r.eff_band(*b3[1:])
            fine = max(q8[0], q3[0]) <= KLIM
            (good if fine else bad).append(r.label)
            et = (". КПД полный не ниже %s %% в B8 и %s %% в B3" % (pct(e_8[0]), pct(e_3[0]))) if e_8 and e_3 else ""
            a(kv(r.label, "K_стU B8 до %s, B3 до %s, %s%s" % (nf(q8[0]), nf(q3[0]), "в норме" if fine else
                                                             "ВЫШЕ\xa0НОРМЫ", et)))
        if good and not bad:
            a(wrap("Вывод. При всех посчитанных отклонениях K_стU не выше %s." % nf(KLIM, 1)))
        elif bad and not good:
            a(wrap("Вывод. Ни при одном из посчитанных отклонений K_стU не остаётся в пределах %s." % nf(KLIM, 1)))
        else:
            a(wrap("Вывод. K_стU в пределах %s при отклонениях: %s. Выше %s при отклонениях: %s." % (
                nf(KLIM, 1), ", ".join(good), nf(KLIM, 1), ", ".join(bad))))
        air = TD.air_tol(tag) if FI else None             # воздух под прокладкой: K_стU в норме, КПД падает
        if air:
            a(wrap("Воздух %s мм под прокладкой нижней платы %s (B8 до %s, B3 до %s), но снижает полный КПД на %s МГц "
                   "до %s %% (в номинале %s %%, излучательный %s %% против %s %%): мощность уходит в потери нижней платы. "
                   "По K_стU неплотное прилегание не видно, его проверяют щупом (раздел 6, п. 5)." % (
                       ng(air["t"]), "оставляет K_стU в норме" if max(air["k8"], air["k3"]) <= KLIM else
                       "поднимает K_стU выше нормы",
                       nf(air["k8"]), nf(air["k3"]), mhz(air["f"]), pct(air["eff"][1]), pct(air["eff_nom"][1]),
                       pct(air["eff"][0]), pct(air["eff_nom"][0]))))
        miss = [nice for key, nice in TOLS if not any(r.text.startswith(key) for r in tols)]
        trans = TD.transferred_names(YI, stands=bool(STI))   # в доле годных перенесены с предыдущей точки (json)
        rest = [x for x in miss if x not in trans]
        if rest:
            a(wrap(("Для этого исполнения не посчитаны отклонения %s." % ", ".join("«%s»" % x for x in rest)) if STI else
                   "Для этой точки не посчитаны %s." % ", ".join(rest)))
        if yrows:                                         # доля годных: числа из json суперпозиции
            r0 = yrows[0]
            sig_ = (YI or {}).get("sig") or {}            # разбросы оценки (mc_fs.json "sig"), у прежних json их нет
            sg_ = sorted({float(sig_[k_]) for k_ in ("g1", "g2") if k_ in sig_})
            sig_g_ = sg_[0] if len(sg_) == 1 else None    # σ длины стоек, одна на оба уровня
            a(kv("Доля годных по допускам (оценка)", yph + (" (раздел 7)" if TRI else "")))
            on = r0.get("only") or {}
            det = []
            if all(q.get("lo") is not None and q.get("hi") is not None for q in yrows):
                det.append("Без подстройки брак в основном у нижнего края B3 (%s %% образцов, у верхнего края %s %%)" % (
                    " и ".join(pct(q["lo"]) for q in yrows), " и ".join(pct(q["hi"]) for q in yrows)))
            if on.get("e") is not None:
                gq = [on[k_] for k_ in ("g1", "g2") if k_ in on]
                det.append("его даёт подтрав: при одном подтраве годных %s %%%s%s" % (
                    " и ".join(pct((q.get("only") or {}).get("e", 0)) for q in yrows),
                    "".join(", при одном разбросе %s %s %%" % (w_, pct(on[k_])) for k_, w_ in (
                        ("eps", "ε FR4"), ("t", "толщины плат")) if k_ in on),
                    (", разброс %s брака почти не даёт (годных не меньше %s %%)" % (
                        ("длины стоек (σ %s мм на каждый уровень)" % ng(sig_g_)) if STI and sig_g_ else
                        "длины стоек" if STI else "зазоров между платами",
                        pct(float(np.floor(100 * min(gq))) / 100))) if gq and min(gq) >= 0.99 else
                    "".join(", при одном разбросе %s %s %%" % (w_, pct(on[k_])) for k_, w_ in (
                        (("g1", "длины стоек под платой шляпы"), ("g2", "длины стоек под платой диска")) if STI else
                        (("g1", "зазора под платой шляпы"), ("g2", "зазора под платой диска"))) if k_ in on)))
            if det:
                a(wrap(", ".join(det) + "."))
            nm_ = len(r0.get("models") or [])
            sp_ = max(q["spread"] for q in yrows)
            if STI:                                       # на стойках зазоры задают стойки: разброс их длины
                Ls_ = [STI["levels"]["hat"]["L"], STI["levels"]["disk"]["L"]]
                kn_ = [(L_, ST.STANDOFF["tol_known"][round(float(L_), 3)]) for L_ in Ls_
                       if round(float(L_), 3) in ST.STANDOFF["tol_known"]]
                sg_txt = (" В оценке ε FR4 разбросана с σ %s, толщина плат шляпы и диска с σ %s мм, длина стоек "
                          "каждого уровня с σ %s мм." % (ng(sig_["eps"]), ng(sig_["t"]), ng(sig_g_))) \
                    if sig_g_ and "eps" in sig_ and "t" in sig_ else ""
                kn_txt = ("Допуск длины покупных стоек шире этого разброса (%s), больший разброс длины стоек" % ", ".join(
                    "у стоек %s мм %s ±%s мм" % (ng(L_), s_, ng(t_)) for L_, (s_, t_) in kn_)) \
                    if kn_ and sig_g_ and all(3 * sig_g_ < t_ for _, (s_, t_) in kn_) else \
                    "Разброс длины стоек сверх посчитанного"
                a(wrap("Основа оценки. Суперпозиция одиночных отклонений по расчётам частотного решателя: Z(f) образца "
                       "равен Z номинала плюс сумма отклонений Z(f) от ε FR4, толщины плат шляпы и диска, подтрава и длины "
                       "стоек, каждое по своему расчёту, %s %s подтрава расходятся не больше чем на %d %s, в паспорте "
                       "наименьшая оценка.%s Годен образец с K_стU не более %s во всех точках обеих полос.%s Совместные "
                       "отклонения расчётом не проверены. %s, кабель, маска и воздух под прокладкой в оценку не "
                       "входят.%s Поэтому оценки скорее оптимистичны." % (
                           {2: "две", 3: "три", 4: "четыре"}.get(nm_, str(nm_)),
                           "модели" if nm_ in (2, 3, 4) else "моделей",
                           max(1, round(100 * sp_)), TD.plural(max(1, round(100 * sp_)), "пункт", "пункта", "пунктов"),
                           sg_txt, nf(KLIM, 1),
                           (" Отклонения %s для этого исполнения не посчитаны, в оценке они взяты из расчётов прежнего "
                            "варианта антенны." % ", ".join("«%s»" % x for x in trans)) if trans else "",
                           kn_txt,
                           " Подрезка в оценке предполагается точной, на изделиях она не проверена." if TRI else "")))
            else:
                a(wrap("Основа оценки. Суперпозиция одиночных отклонений по расчётам частотного решателя: Z(f) образца "
                       "равен Z номинала плюс сумма отклонений Z(f) от ε FR4, толщины плат шляпы и диска, подтрава и "
                       "зазоров между платами, каждое по своему расчёту, %s %s подтрава расходятся не больше чем на %d %s, "
                       "в паспорте наименьшая оценка. Годен образец с K_стU не более %s во всех точках обеих полос.%s "
                       "Совместные отклонения расчётом не проверены. %s, кабель, маска и воздух под прокладкой в оценку "
                       "не входят.%s Поэтому оценки скорее оптимистичны." % (
                           {2: "две", 3: "три", 4: "четыре"}.get(nm_, str(nm_)),
                           "модели" if nm_ in (2, 3, 4) else "моделей",
                           max(1, round(100 * sp_)), TD.plural(max(1, round(100 * sp_)), "пункт", "пункта", "пунктов"),
                           nf(KLIM, 1),
                           (" Для этой точки не посчитаны %s, в оценке они перенесены с предыдущей точки." % ", ".join(
                               trans)) if trans else "",
                           "Втулки %s" % (((dw or {}).get("sl_mat") or {}).get("short", "") or ""),
                           " Подрезка в оценке предполагается точной, на изделиях она не проверена." if TRI else "")))
            a(wrap("Итог. %s." % verdict_txt(k8, k3, yrows, TRI, full=True)))
    elif STI:
        a(wrap("Не посчитано. Расчётов допусков для этого исполнения пока нет, чувствительность к ε FR4, толщине плат, "
               "подтраву и длине стоек не оценена. Доля годных не посчитана."))
    else:
        a(wrap("Расчётов допусков для этого варианта нет. Чувствительность к ε FR4, толщине плат, подтраву и зазорам не "
               "оценена."))
    if STI and tols and not yrows:
        a(wrap("Доля годных для этого исполнения не посчитана (нет расчёта суперпозиции отклонений)."))
    sec += 1
    if fils:
        a(" 3.%d Расчёты с галтелями припоя (в разброс допусков не входят)" % sec)
        g0 = next((r.P.get("_geo") or {} for r in fils if (r.P.get("_geo") or {}).get("fil")), {})
        if g0:
            a(wrap("Галтель в модели это цилиндр высотой %s мм и на %s мм шире штыря на каждой пайке." % (
                ng(float(g0["fil"])), ng(float(g0.get("fil_w", 0.2))))))
        for r in fils:
            q8, q3 = r.kband(*b8[1:]), r.kband(*b3[1:])
            st = r.settled()
            a(kv(r.label, "K_стU B8 до %s, B3 до %s%s" % (nf(q8[0]), nf(q3[0]), (
                ", установился до %s дБ" % nf(st, 0)) if st is not None else ""), w=12))
        vac = [r for r in fils if "вакуума" in r.label]
        if vac:
            a(wrap("Цилиндры из вакуума физически ничего не меняют, поэтому их результат (K_стU B3 до %s) показывает ошибку "
                   "расчёта у тонких зазоров на сетке с лишними линиями, а не действие припоя. Влияние галтелей на K_стU "
                   "расчётом не установлено. Его надо проверить измерением макета." % nf(
                       max(r.kband(*b3[1:])[0] for r in vac))))
        else:
            a(wrap("Достоверность расчёта с галтелями не проверялась контрольным расчётом без металла. Влияние галтелей "
                   "надо проверить измерением макета."))
        sec += 1
    eff_pw = m.get("eff_src") == "power"                 # КПД без ДН: по балансу мощности (fd2runs.py)
    a(" 3.%d КПД (%s, рисунок КПД.png)" % (sec, "по балансу мощности на частотах адаптации сетки" if eff_pw else
                                            "на частотах расчёта ДН"))
    for bn, b1, b2 in BANDS:
        fl = [f for f in FFREQ if b1 - 1e-6 <= f <= b2 + 1e-6 and nom.eff(f)]
        if fl:
            a(kv("%s, %s МГц" % (bn, " / ".join(mhz(f) for f in fl)), "излучательный %s %%, полный %s %%" % (
                " / ".join(pct(nom.eff(f)[0]) for f in fl), " / ".join(pct(nom.eff(f)[1]) for f in fl))))
    if eff_pw:
        a(wrap("Излучательный КПД это доля принятой антенной мощности, которая не ушла в потери в металле и FR4 (потери "
               "посчитаны решателем по полю на этих частотах), полный КПД отнесён к подведённой мощности и учитывает "
               "рассогласование (1 - |Г|²). Потери в основном в FR4 (tgδ %s)." % ng(Gm["tand_fr4"])))
    elif not any(nom.eff(f) for f in FFREQ):
        a(wrap("КПД в файлах расчёта нет."))
    else:
        a(wrap("Полный КПД учитывает рассогласование (1 - |Г|²). Потери в основном в FR4 (tgδ %s)." % ng(Gm["tand_fr4"])))
    sec += 1
    ff_why = ("В расчёте частотным решателем мониторы дальнего поля не сохранялись." if (m.get("fd") or {}).get(
        "ff_deleted") else "В файлах расчёта ДН нет.")
    if not PS:                                            # частотный решатель без ДН (fd2runs.py: ff_missing)
        a(" 3.%d КУ реализованный, с потерями и рассогласованием" % sec)
        a(wrap("КУ будет добавлен вместе с ДН после расчёта с мониторами дальнего поля. %s" % ff_why))
        sec += 1
        a(" 3.%d ДН" % sec)
        a(wrap("ДН будет добавлена после расчёта с мониторами дальнего поля. %s Рисунков ДН_сечения.png, КУ.png и "
               "ДН_3D.png в пакете пока нет." % ff_why))
    else:
        a(" 3.%d КУ реализованный, с потерями и рассогласованием (рисунок КУ.png)" % sec)
        a("   f, МГц   в максимуме ДН, дБи (направление)   у горизонта, дБи, среднее по азимуту (от ... до)   "
          "неравномерность")
    for f0 in FFREQ:
        S = PS.get(f0)
        if not S:
            continue
        a("   %-8s %-36s %-50s %s дБ" % (mhz(f0), "%s (ε %s°, φ %s°)" % (nf(S["gmax"], 1), nfs(S["gmax_el"]),
                                                                       nf(S["gmax_ph"], 0)),
                                       "%s (от %s до %s)" % (nf(S["hor_mean"], 1), nf(S["hor_min"], 1),
                                                             nf(S["hor_max"], 1)),
                                       nf(S["hor_max"] - S["hor_min"], 1)))
    bm = [float((m.get("ff") or {}).get("%.3f" % f, {}).get("belt_mean", PS[f]["belt_mean"])) for f in FFREQ if PS.get(f)]
    if bm:
        a(wrap("Средний КУ в поясе углов места от 0 до 30° %s дБи (с весом телесного угла). Азимут φ отсчитывается от оси x "
               "модели, на которой стоят перемычки." % rng_txt(min(bm), max(bm), 1)))
    if PS:
        sec += 1
        a(" 3.%d ДН (рисунки ДН_сечения.png, ДН_3D.png)" % sec)
        offs = [PS[f]["norm_off"] for f in FFREQ if PS.get(f)]
        la = {}
        for f in FFREQ:
            if PS.get(f) and PS[f].get("low_above"):
                bn = next(b[0] for b in BANDS if b[1] - 1e-6 <= f <= b[2] + 1e-6)
                la.setdefault(bn, []).append(PS[f])
        txt3 = ("Сечения по углу места ε от -90° (надир) до +90° (зенит), основная поляризация E_θ, среднее по азимуту, "
                "нормировка к максимуму этого среднего на каждой частоте (максимум E_θ по всей сфере выше на %s дБ). "
                "2θ₀,₅р это ширина главного лепестка по уровню -3 дБ от максимума среднего по азимуту." % rng_txt(
                    min(offs), max(offs), 1))
        for bn, ss in la.items():
            hi_ = max(ss, key=lambda s: s["low"][0])
            txt3 += (" В %s лепесток ниже горизонта (до %s дБ на %s°) выше уровня -3 дБ, в 2θ₀,₅р он не входит, потому "
                     "что отделён от главного лепестка провалом у горизонта (ящик излучает вместе с антенной)." % (
                         bn, nf(hi_["low"][0], 1), nfs(hi_["low"][1])))
        a(wrap(txt3))
    for f0 in FFREQ:
        S = PS.get(f0)
        if not S:
            continue
        w = S["w"]
        wt = ("2θ₀,₅р %s° (от %s° до %s°)" % (nf(w[1] - w[0], 0), nfs(w[0]), nfs(w[1]))) if w else "2θ₀,₅р нет"
        low = low_txt(S)
        zen = nf(S["zen_rel"], 0) if S["zen_rel"] > -60 else "ниже -60"
        ud = (m.get("ff") or {}).get("%.3f" % f0, {}).get("updown", S["updown"])   # как в metrics.json расчёта
        a(kv("%s МГц" % mhz(f0), "максимум на %s°, %s, у горизонта %s дБ, %s, в зените ноль (%s дБ), в верхнюю "
                                 "полусферу мощности больше, чем в нижнюю, на %s дБ, кросс-поляризация до %s дБ (в поясе "
                                 "от 0 до 30° до %s дБ)" % (
                                     nfs(S["el_max"]), wt, nf(S["hor_rel"], 1), low, zen, nf(float(ud), 1),
                                     nf(S["xpol_max"], 0), nf(S["xpol_belt"], 0)), w=10))
    sec += 1
    vp = [(m.get("ff") or {}).get("%.3f" % f, {}).get("vpol") for f in FFREQ]
    vp = [v for v in vp if v is not None]
    a(" 3.%d Поляризация, вход, размеры" % sec)
    if vp:
        a(kv("Поляризация", "линейная вертикальная (E_θ), доля E_θ в поясе углов места от 0 до 30° %s %%" % rng_txt(
            100 * min(vp), 100 * max(vp))))
    a(kv("Вход", "50 Ом, коаксиальный кабель снизу через отверстие ⌀%s в грани" % ng(Gm["d_h"])))
    a(kv("Высота над гранью", "%s мм (без галтелей припоя и выступа штырей)" % nf(Gm["H"], 1)))
    a(kv("Габарит в плане", "%s × %s мм" % (ng(Gm["foot"][0]), ng(Gm["foot"][1]))))
    a("")
    # 4. состав: позиции, обозначения, наименования и количества как в таблице состава сборочного чертежа
    comp = (dw or {}).get("comp") or []
    a("4. СОСТАВ (позиции, обозначения и наименования по таблице состава сборочного чертежа МГТУ.%sСБ)" % d_ant)
    mat_pin = (dw or {}).get("mat_pin", "").split(" ГОСТ")[0]
    mat_pin = mat_pin[:1].lower() + mat_pin[1:]
    mat_sl = (dw or {}).get("mat_sl", "").split(" ГОСТ")[0]
    mat_sl = mat_sl[:1].lower() + mat_sl[1:]

    def pin_note(pk, d_model):
        p = dparts.get(pk)
        if not p:
            return "⌀%s" % d_model
        s = "⌀%s × %s%s" % (ng(p["d"]), ng(p["L"], 2), (", " + mat_pin) if mat_pin else "")
        if p.get("cup"):
            s += ", в нижнем торце гнездо ⌀%s × %s под жилу кабеля" % (ng(p["cup"][0]), ng(p["cup"][1]))
        elif pk == "feed" and p.get("lap"):
            s += ", без гнезда, жила кабеля паяется к нижнему концу сбоку внахлёст на %s мм" % ng(p["lap"])
        return s

    def sleeve_note(pk):
        p = dparts.get(pk)
        if not p:
            return "размеры и материал по чертежу"
        return "⌀%s × %s, отверстие ⌀%s%s, на %s" % (ng(p["od"]), ng(p["L"], 2), ng(p["bore"]),
                                                    (", " + mat_sl) if mat_sl else "",
                                                    "штыри шляпы" if pk == "sl_hat" else "штыри диска")

    def pins_d(key):
        return "/".join(ng(d) for d in sorted({round(2 * float(q["r"]), 3) for q in Gm[key]})) or "-"
    fh = (dparts.get("film") or {}).get("hole")
    film_note = "полиимид %s мм под всей нижней платой, %s" % (
        nf(Gm["film"], 1), ("отверстие ⌀%s под кабель" % ng(fh[2])) if fh else "с отверстием под кабель")
    if FI:                                                # реальный стек: ε плёнки и прилегание без воздуха
        film_note = "%s %s мм (ε %s) под всей нижней платой, %s, клеится или прижимается без воздуха" % (
            str(FI.get("mat") or SF.MAT), ng(FI["t"]), nf(FI["eps"], 1),
            ("отверстие ⌀%s под кабель" % ng(fh[2])) if fh else "с отверстием под кабель")
    if dw and dw.get("cab", {}).get("od"):
        cab_txt = "наружный ⌀%s мм (по сборочному чертежу), отверстие нижней платы ⌀%s" % (
            ng(dw["cab"]["od"]), ng(float(dw["cab_hole"])) if dw.get("cab_hole") else "по чертежу")
    else:
        cab_txt = "наружный ⌀%s мм, как экран в проверочном расчёте, отверстие нижней платы%s" % (
            ng(d_cab), (" ⌀%s" % ng(float(cab_hole))) if cab_hole else " по чертежу")
    cab_txt += ", от платы управления через отверстие ⌀%s в грани, тип и длина по согласованию" % ng(Gm["d_h"])
    def fr4_note(key, t):
        """Один вид записи материала для всех плат: толщина с фольгой по ряду изготовителя и диэлектрик."""
        s = ((dw or {}).get("fr4") or {}).get(key)
        if s:
            return "FR4 Tg150 %s мм с фольгой 18 мкм (диэлектрик %s)" % (ng(s["total"]), ng(s["d"]))
        return "FR4, диэлектрик %s мм" % ng(t)
    notes = {"bot": "%s, медь сверху сплошная (земля антенны)" % fr4_note("bot", Gm["tp"]),
             "hat": ("%s, медь шляпы сверху" % fr4_note("hat", sl[0]["t"])) if sl else "FR4, медь сверху",
             "disk": ("%s, медный диск сверху" % fr4_note("disk", sl[1]["t"])) if len(sl) > 1 else
             "FR4, медь сверху",
             "pin_hat": pin_note("pin_hat", pins_d("hat_pins")), "pin_disk": pin_note("pin_disk", pins_d("disk_pins")),
             "jump": pin_note("jump", pins_d("jumpers")), "feed": pin_note("feed", ng(fd["d"])),
             "sl_hat": sleeve_note("sl_hat"), "sl_disk": sleeve_note("sl_disk"), "film": film_note, "cable": cab_txt}
    if STI:                                               # покупные стойки и винты (наименования как в таблице состава)
        buy_ = (dw or {}).get("buy") or {}
        sc_ = dparts.get("screw") or {}
        for k_ in ("st_hat", "st_disk"):
            lv_ = STI["levels"]["hat" if k_ == "st_hat" else "disk"]
            notes[k_] = ("покупные, например %s или аналог, полиамид ПА66 (в расчёте ε %s), %s, на углах платы %s, "
                         "крепление винтами поз. %s сверху" % (
                             (buy_.get(k_) or ("", "-"))[1] or "-", nf(STI["nylon"]["eps"], 1),
                             ST.tol_text([lv_["L"]]), "шляпы" if k_ == "st_hat" else "диска",
                             ((dw or {}).get("pos") or {}).get("screw", "-")))
        notes["screw"] = ("покупные, %s, полиамид ПА66, головка ⌀%s × %s наибольшая (в модели ⌀%s × %s), винт входит в "
                          "резьбу стойки на %s мм (стойка %s мм) и %s мм (стойка %s мм) и не доходит до нижнего торца "
                          "стойки %s мм на %s мм" % (
                              sc_.get("std", "-"), ng(sc_.get("head_d") or 0), ng(sc_.get("head_k") or 0),
                              ng(STI["levels"]["hat"]["head_d"]), ng(STI["levels"]["hat"]["head_k"]),
                              ng(STI["levels"]["hat"]["engage"], 2), ng(STI["levels"]["hat"]["L"]),
                              ng(STI["levels"]["disk"]["engage"], 2), ng(STI["levels"]["disk"]["L"]),
                              ng(STI["levels"]["disk"]["L"]), ng(STI["levels"]["disk"]["tip_gap"], 2)))
    rows = []                                             # (поз., наименование, обозначение, кол., примечание, ключ)
    if comp:
        for r in comp:
            rows.append((r["pos"], r["name"], r["code"] or None, r["qty"], notes.get(r["key"]) or r["note"], r["key"]))
    else:                                                 # без генератора чертежей: по строке правил КД
        old = [("Плата нижняя", d_bot, 1, "bot")]
        if sl:
            old.append(("Плата шляпы", d_hat, 1, "hat"))
        if len(sl) > 1:
            old.append(("Плата диска", d_disk, 1, "disk"))
        for key, pk, nm, keys in (("hat_pins", "pin_hat", "Штырь шляпы", ("штыр", "шляп")),
                                  ("disk_pins", "pin_disk", "Штырь диска", ("штыр", "диск")),
                                  ("jumpers", "jump", "Перемычка", ("перемыч",))):
            if Gm[key]:
                old.append((nm, des_lookup(pairs, used, *keys), len(Gm[key]), pk))
        old.append(("Штырь питания", des_lookup(pairs, used, "штыр", "питан"), 1, "feed"))
        d_film = des_lookup(pairs, used, "плёнк") or des_lookup(pairs, used, "пленк") or des_lookup(pairs, used, "прокладк")
        for nm_, c in pairs:
            if c not in used and c != d_ant:
                used.add(c)
                nl = nm_.lower()
                pk = "sl_hat" if ("втулк" in nl and "шляп" in nl) else "sl_disk" if ("втулк" in nl and "диск" in nl) else None
                old.append((nm_[:1].upper() + nm_[1:], c, int(dparts[pk]["n"]) if pk and dparts.get(pk) else None, pk))
        film_nm = next((n for n, c in pairs if c == d_film), None)
        old.append(((film_nm[:1].upper() + film_nm[1:]) if film_nm else "Плёнка изолирующая", d_film, 1, "film"))
        old.append(("Кабель коаксиальный 50 Ом", None, 1, "cable"))
        for n, (nm_, c, q, key) in enumerate(old, 1):
            rows.append((n, nm_, ("МГТУ." + c) if c else None, q, notes.get(key, "размеры и материал по чертежу"), key))
    wn = max([len(r[1]) for r in rows if len(r[1]) <= 30] or [20])
    for pos_, nm_, c, q, note, key in rows:
        code = c if c else ("покупное" if key in ("cable", "st_hat", "st_disk", "screw") else "-")
        qty = ("%d шт." % q) if q else "-"
        if len(nm_) <= wn:
            head = "   %-2d %-*s %-17s %-7s " % (pos_, wn, nm_, code, qty)
        else:                                             # длинное наименование на своей строке
            a("   %-2d %s" % (pos_, nm_))
            head = "   %-2s %-*s %-17s %-7s " % ("", wn, "", code, qty)
        a(wrap(note or "-", first=head, indent=" " * len(head)))
    pos_of = {r[5]: r[0] for r in rows if r[5]}

    def ps(k, n=None):
        """« (поз. 4, 4 шт.)», « (поз. 4)» или « (4 шт.)», если позиции нет."""
        q = ["поз. %d" % pos_of[k]] if k in pos_of else []
        q += ["%d шт." % n] if n else []
        return (" (%s)" % ", ".join(q)) if q else ""
    if TRI:
        a(wrap("Для макетной партии вместо платы шляпы поз. %d можно ставить её исполнение под подрезку МГТУ.%s%s с "
               "кольцами перемычек ⌀%s (раздел 7, файлы в 01_Gerber\\%s)." % (
                   pos_of.get("hat", 2), d_hat, TD.SUFFIX, ng(2 * TRI["rt"][0]["r"]), TD.TRIM_DIR)))
    a(wrap(("Металлического крепежа у антенны нет (заклёпки и винты в грани держат только колпак%s). " % (
                ", юбку и воротник" if COL else " и юбку")
            if STOPS else "Металлический крепёж в ящик не применяется. ") +
           "Антенна лежит на грани на прокладке%s. %s Толстый вспененный "
           "скотч не применять, он сдвигает моды пластины медь-грань (оценка ТЕХНОЛОГИЧНОСТЬ.md, разд. 6).%s" % (
               ps("film").replace(" (", " ").replace(")", ""),
               ("К грани её прижимает колпак %s: четыре упора PETG от крыши колпака давят через покупные "
                f"полиуретановые бамперы ⌀{bumper_diameter} на головки винтов стоек 14 мм, усилие идёт по стойкам на углы нижней платы "
                "(монтажный чертёж %sМЧ). Упоры и бамперы есть в расчётной модели, медь подстроена с ними." % (
                    DC["cap"], DC["asm"])) if STOPS else
               "Чем она держится на ящике, не определено, варианты в разделе 9 (вопрос заказчику).",
               ((" Прокладка не клеится: вместе с нижней платой её держит в окне рамка, к грани их прижимает колпак "
                 "только по углам, поэтому низ нижней платы после пайки должен быть ровным (на поверочной плите щуп "
                 "0,05 мм не проходит)" if STOPS else
                 " Прокладку приклеить к грани и к нижней плате или прижать их по всей площади") +
                ", воздушная прослойка недопустима (ТТ сборочного чертежа%s). %s." % (
                    (" п. %d" % n_film_tt) if n_film_tt else "", film_air_txt(FI))) if FI else "")))
    if CAP:
        a(wrap("Колпак %s, юбка %s (2 шт.)%s, винты и резьбовые заклёпки установки в состав сборочного "
               "чертежа не входят, их состав в таблице монтажного чертежа %sМЧ (папка 05_Колпак_и_установка)." % (
                   DC["cap"], DC["skirt"], (", воротник %s" % DC["collar"]) if COL else (
                       ", рамка %s, бамперы" % DC.get("frame", "")), DC["asm"])))
    a("")
    # 5. сборка (порядок как в п. 2 ТТ сборочного чертежа и на наглядном листе 1)
    rg = ng(Gm["ring_gap"]) if Gm["ring_gap"] is not None else "-"
    ig = ng(Gm["isl_gap"]) if Gm["isl_gap"] is not None else "-"
    sl_hat = any("шляп" in b.lower() for b in bush)
    sl_disk = any("диск" in b.lower() for b in bush)
    cup = (dparts.get("feed") or {}).get("cup")
    a("5. СБОРКА И ПАЙКА (все пайки сверху на медь своей платы, пайки встык и внутри зазоров не допускаются)")
    tl = (dw or {}).get("tooling")
    if tl:
        a(" Оснастка (размеры от плат и штырей этого изделия, калибров зазоров нет, зазоры задают покупные стойки)"
          if STI else " Оснастка (размеры от плат, штырей и втулок этого изделия)")
        pl = tl["plate"]
        a(kv("Опора плоская", "плита из сплава %s %s × %s × %s мм, неплоскостность рабочей поверхности не более %s мм, "
                              "отверстие ⌀%s мм под кабель против точки питания (%s; %s от центра нижней платы)" % (
                                  pl["mat"].replace("алюминиевый сплав ", ""), ng(pl["a"]), ng(pl["b"]), ng(pl["t"]),
                                  ng(pl["flat"]), ng(pl["hole"]), ng(pl["hx"]), ng(pl["hy"]))))
        for t_ in tl["templates"]:
            nm_ = {"bot": "Шаблон вертикальности штырей нижней платы", "hat": "Шаблон вертикальности штырей платы шляпы"}
            what = {"pin_hat": "штыри шляпы", "jump": "перемычки", "pin_disk": "штыри диска"}
            hl = ", ".join("%d отв. ⌀%s (%s)" % (n_, ng(d_, 2), what.get(r_, r_)) for d_, n_, r_ in t_["holes"])
            a(kv(nm_.get(t_["board"], "Шаблон вертикальности штырей"),
                 "пластина из стеклотекстолита СТЭФ толщиной %s мм, %s × %s мм, %s по координатам таблицы отверстий "
                 "платы, на четырёх стойках по углам, низ шаблона на высоте %s мм над опорой (над медью платы %s мм "
                 "свободно для паяльника)" % (ng(t_["t"]), ng(t_["a"]), ng(t_["b"]), hl, ng(t_["h0"], 1),
                                              ng(t_["clear"], 1))))
        for g_ in tl["gauges"]:
            a(kv("Калибры %s зазора" % ("нижнего" if g_["key"] == "sl_hat" else "верхнего"),
                 "калибры-пробки гладкие ПР ⌀%s и НЕ ⌀%s (по типу %s, %s), зазор %s мм %s проверяется у четырёх углов "
                 "плат, ПР проходит, НЕ не проходит" % (
                     ng(g_["go"], 3), ng(g_["nogo"], 3), tl["gauge_std"], tl["gauge_mat"], ng(g_["gap"], 3),
                     "над медью нижней платы" if g_["key"] == "sl_hat" else "над медью шляпы")))
        a(" Порядок")
    steps = [
        "Входной контроль плат (раздел 6).",
        "Нижнюю плату%s медью вверх положить на плоскую опору с отверстием под кабель. Штыри шляпы%s и перемычки%s "
        "вставить в неметаллизированные отверстия до упора в опору (нижний торец заподлицо с низом платы), выставить "
        "перпендикулярно плате по шаблону и паять сверху на медь нижней платы. Под нижней платой ничего не выступает, "
        "припоя снизу нет." % (ps("bot"), ps("pin_hat", len(Gm["hat_pins"])), ps("jump", len(Gm["jumpers"]))),
        ("Кабель%s. Жилу впаять в гнездо ⌀%s в нижнем торце штыря питания%s, кабель провести снизу в отверстие%s в "
         "центре нижней платы, торец оболочки заподлицо с медью, оплётку распустить и пропаять по кругу на медь нижней "
         "платы. Низ штыря питания на %s мм выше меди, оголённая жила не длиннее 1 мм. Эти пайки делаются до установки "
         "платы шляпы, пока к ним есть доступ сверху." % (
             ps("cable"), ng(cup[0]), ps("feed"), (" ⌀%s" % ng(float(dw["cab_hole"]))) if dw.get("cab_hole") else "",
             ng(dw["Z"]["gport"]))) if cup and dw else
        ("Кабель провести снизу сквозь отверстие в центре нижней платы, оплётку паять сверху на медь нижней платы, жилу "
         "соединить со штырём питания ⌀%s по сборочному чертежу, оголённая жила не длиннее 1 мм. Эти пайки делаются до "
         "установки платы шляпы, пока к ним есть доступ сверху." % ng(fd["d"])),
        "Плату шляпы%s медью вверх положить на плоскую опору. Штыри диска%s вставить в её отверстия до упора в опору "
        "(нижний торец заподлицо с низом платы шляпы), выставить перпендикулярно плате по шаблону и паять сверху на медь "
        "шляпы. Это делается до установки платы шляпы на штыри шляпы, потом упора под ней нет." % (
            ps("hat"), ps("pin_disk", len(Gm["disk_pins"]))),
        "%sПлату шляпы со штырями диска надеть на штыри шляпы и перемычки, штырь питания проходит в центральное окно ⌀%s "
        "без касания. Зазор %s мм над медью нижней платы (номинал модели) задают %s, по краям проверить калибрами в 4 "
        "точках. Паять сверху штыри шляпы на медь шляпы и перемычки на кольца в окнах. Припой не должен перекрывать "
        "кольцевой зазор %s мм вокруг кольца." % (
            ("Надеть %s%s %s расточкой вниз. " % (
                plural_bush(next(b for b in bush if "шляп" in b.lower())),
                ps("sl_hat", dparts["sl_hat"]["n"] if dparts.get("sl_hat") else None),
                "на штыри шляпы" if dparts.get("sl_hat") else "по сборочному чертежу")) if sl_hat else "",
            ng(2 * Gm["hat_feed_win"][2]) if Gm.get("hat_feed_win") else "-", ng(Gm["gap1"]),
            "втулки" if sl_hat else "кондуктор или буртики штырей по сборочному чертежу", rg),
        "%sПлату диска%s надеть на штыри диска и штырь питания. Зазор %s мм над медью шляпы (номинал модели) задают %s. "
        "Паять сверху штыри диска на диск и штырь питания на островок ввода. Кольцевой зазор %s мм вокруг островка "
        "должен остаться чистым." % (
            ("Надеть %s%s %s расточкой вниз. " % (
                plural_bush(next(b for b in bush if "диск" in b.lower())),
                ps("sl_disk", dparts["sl_disk"]["n"] if dparts.get("sl_disk") else None),
                "на штыри диска" if dparts.get("sl_disk") else "по сборочному чертежу")) if sl_disk else "",
            ps("disk"), ng(Gm["gap2"]), "втулки" if sl_disk else "кондуктор или буртики штырей по сборочному чертежу",
            ig),
        ("Концы штырей выступают над медью на %s мм (длины штырей по их чертежам, пределы выступа по сборочному "
         "чертежу). Флюс отмыть." % ng(dw["prot"])
         if dw and dw.get("prot") is not None else
         "Концы штырей над платами подрезать по сборочному чертежу, иначе растёт высота. Флюс отмыть."),
        "Выходной контроль (раздел 6), затем установка на ящик. Прокладка%s под всей нижней платой, её отверстие и "
        "отверстие нижней платы над отверстием ⌀%s в грани, кабель внутрь ящика.%s До подключения кабеля к плате "
        "управления проверить изоляцию между медью нижней платы и ящиком." % (
            ps("film"), ng(Gm["d_h"]), " Прокладку приклеить к грани и плату к прокладке или прижать их по всей "
                                       "площади, воздушной прослойки быть не должно." if FI else ""),
    ]
    if STI and dw:                                        # исполнение на покупных стойках: свой порядок сборки
        lap_ = (dparts.get("feed") or {}).get("lap")
        sc_ = dparts.get("screw") or {}
        steps = [
            steps[0],
            steps[1],
            "Кабель%s провести снизу в отверстие%s в центре нижней платы, торец оболочки и диэлектрика заподлицо с "
            "медью, оплётку распустить и пропаять по кругу на медь нижней платы. Жилу отогнуть к нижнему концу штыря "
            "питания%s и припаять к нему сбоку внахлёст на длине %s мм, низ штыря питания на %s мм выше меди (по "
            "сборочному чертежу, выносной элемент Б). Эти пайки делаются до установки платы шляпы, пока к ним есть "
            "доступ сверху." % (ps("cable"), (" ⌀%s" % ng(float(dw["cab_hole"]))) if dw.get("cab_hole") else "",
                                ps("feed"), ng(lap_ or 0), ng(dw["Z"]["gport"])),
            steps[3],
            "Стойки шляпы%s привернуть винтами%s к плате шляпы по углам, головки винтов сверху на меди шляпы, стойки "
            "внизу. Плату шляпы со штырями диска надеть на штыри шляпы и перемычки до упора всех стоек в медь нижней "
            "платы, штырь питания проходит в центральное окно ⌀%s без касания. Зазор %s мм над медью нижней платы "
            "задают стойки. Паять сверху штыри шляпы на медь шляпы и перемычки на кольца в окнах. Припой не должен "
            "перекрывать кольцевой зазор %s мм вокруг кольца и заходить под торцы стоек диска." % (
                ps("st_hat", STI["levels"]["hat"]["n"]), ps("screw"), ng(2 * Gm["hat_feed_win"][2])
                if Gm.get("hat_feed_win") else "-", ng(Gm["gap1"]), rg),
            "Стойки диска%s привернуть такими же винтами к плате диска%s по углам, головки сверху. Плату диска надеть "
            "на штыри диска и штырь питания до упора всех стоек в медь шляпы. Зазор %s мм над медью шляпы задают "
            "стойки. Паять сверху штыри диска на диск и штырь питания на островок ввода. Кольцевой зазор %s мм вокруг "
            "островка должен остаться чистым." % (ps("st_disk", STI["levels"]["disk"]["n"]), ps("disk"), ng(Gm["gap2"]),
                                                  ig),
            steps[6],
            steps[7],
        ]
        if sc_.get("L"):
            steps[4] = steps[4].replace("привернуть винтами%s" % ps("screw"), "привернуть винтами М3×%s%s" % (
                ng(sc_["L"]), ps("screw")))
    if CAP:
        steps = list(steps) + [
            ("Установить антенну на ящик по монтажному чертежу %sМЧ: резьбовые заклёпки в грани, "
             "рамка %s на грань, антенна в окно рамки (кабель закрепить внутри ящика стяжкой без "
             "натяга), бамперы на торцы упоров колпака, колпак %s (рамка входит внутрь колпака, винты 0,3 Н·м), "
             "затем две половины юбки %s на полиамидных винтах." % (
                 DC["asm"], DC.get("frame", ""), DC["cap"], DC["skirt"])) if STOPS else
            ("Установить антенну на ящик по монтажному чертежу %sМЧ: резьбовые заклёпки в грани, воротник %s на "
             "контакт с гранью, затем колпак %s и две половины юбки %s на полиамидных винтах." % (
                 DC["asm"], DC["collar"], DC["cap"], DC["skirt"]))]
    for k, s in enumerate(steps, 1):
        a(item(k, s))
    a("")
    # 6. контроль
    a("6. КОНТРОЛЬ")
    tol_ = (dw or {}).get("tol") or {}
    cu_t, gap_t = tol_.get("cu"), tol_.get("gap")
    fr_h = ((dw or {}).get("fr4") or {}).get("hat")
    meas = []                                             # что мерить микроскопом: зазоры и диаметры по чертежам плат
    for bk, what in (("hat", "колец перемычек в плате шляпы"), ("disk", "островка ввода в плате диска")):
        for f in ((dw or {}).get("feats") or {}).get(bk, []):
            if f["isl"]:
                meas.append("зазор %s%s мм и ⌀%s%s мм %s" % (
                    ng(f["r"] - f["isl"]), ("±" + ng(gap_t)) if gap_t else "", ng(2 * f["isl"]),
                    ("±" + ng(cu_t)) if cu_t else "", what))
    c6 = [
        "Входной контроль плат. Осмотр, толщина плат шляпы и диска микрометром (диэлектрик %s мм в модели, %s), "
        "плоскостность на плите не хуже 0,5 %%." % (
            ng(sl[0]["t"]) if sl else "-",
            ("по ряду изготовителя %s±%s мм для Tg150, ТЕХНОЛОГИЧНОСТЬ.md, разд. 3" % (ng(fr_h["d"]), ng(fr_h["tol"])))
            if fr_h else "толщину сверить с паспортом материала"),
        "Кольцевые зазоры ёмкостей на каждой плате шляпы и диска. Мерить измерительным микроскопом с ценой деления не "
        "хуже 0,01 мм (типа ММИ-2 или цифровым с поверенной шкалой) ширину зазора у каждого кольца и островка в 4 "
        "точках через 90° и диаметры колец и островка в двух взаимно перпендикулярных направлениях. Плата годна, если "
        "все значения в допусках чертежей плат (%s, класс точности %s). Ёмкость кольца на плате (десятые доли "
        "пикофарады) LCR-метром с нужной точностью не измерить, поэтому плата проверяется по размерам. "
        "Замеры записать, они нужны при подрезке и при разборе брака (раздел 7). Это самые чувствительные размеры "
        "антенны%s." % (
            ", ".join(meas) if meas else "по чертежам", tol_.get("cls", 4), etch_window_txt(tag, tol_, TRI,
                                                                                         4 if chks else 3)),
        "После сборки. Осмотр паек под лупой (галтель по кругу, нет мостиков припоя в кольцевых зазорах), зазоры между "
        "платами калибрами-пробками ПР и НЕ у четырёх углов (оснастка, раздел 5), прозвонка. По постоянному току жила "
        "кабеля разомкнута с землёй (ёмкость ввода), шляпа, диск и кольца перемычек на земле. Мостик в зазоре кольца "
        "перемычки прозвонкой не виден, только осмотром, поэтому кольца перемычек осматривают до установки платы "
        "диска, потом они закрыты.",
        "K_стU в обеих полосах на эталонном ящике %s с отверстием ⌀%s и тем же кабелем, антенна прижата так же, как в "
        "изделии (та же плёнка). Норма K_стU не более %s в %s-%s и %s-%s МГц. Ящик стоит на неметаллическом столе не "
        "ближе 0,5-1 м к металлу (ТЕХНОЛОГИЧНОСТЬ.md, разд. 10.4). Расчётный K_стU отнесён ко входу антенны, на конце "
        "длинного кабеля отсчёт лучше за счёт потерь в кабеле." % (
            cube, ng(Gm["d_h"]), nf(KLIM, 1), mhz(b8[1]), mhz(b8[2]), mhz(b3[1]), mhz(b3[2])),
        "Изоляция между медью нижней платы и ящиком мегаомметром 100 В до подключения кабеля к плате управления, осмотр "
        "низа нижней платы (ничего не выступает).",
    ]
    if STI:                                               # на стойках калибров нет: зазоры задают стойки
        c6[2] = ("После сборки. Осмотр паек под лупой (галтель по кругу, нет мостиков припоя в кольцевых зазорах, нет "
                 "припоя под торцами стоек), все стойки на месте, торцы прилегают к меди без перекоса плат, винты "
                 "затянуты, прозвонка. По постоянному току жила кабеля разомкнута с землёй (ёмкость ввода), шляпа, диск "
                 "и кольца перемычек на земле. Мостик в зазоре кольца перемычки прозвонкой не виден, только осмотром, "
                 "поэтому кольца перемычек осматривают до установки платы диска, потом они закрыты.")
        c6[0] += (" Длину стоек партии (%s мм и %s мм) проверить штангенциркулем на нескольких стойках, %s." % (
            ng(STI["levels"]["hat"]["L"]), ng(STI["levels"]["disk"]["L"]),
            ST.tol_text([STI["levels"]["hat"]["L"], STI["levels"]["disk"]["L"]], paren=False)))
    air = TD.air_tol(tag) if FI else None
    if FI and (dw or {}).get("film_gauge"):               # прилегание прокладки: по K_стU не видно, проверка щупом
        if STOPS:
            c6[4] += " До монтажа проверить низ платы после пайки на поверочной плите. Щуп 0,05 мм под плату не проходит."
        c6[4] += (" После установки на ящик прилегание прокладки к грани и нижней платы к прокладке проверить щупом %s мм "
                  "по всему периметру нижней платы: щуп не проходит." % ng(dw["film_gauge"]))
        if n_film_tt:
            c6[4] += " См. ТТ сборочного чертежа, п. %d." % n_film_tt
        if air:
            c6[4] += (" По расчёту воздух %s мм под прокладкой %s (B3 до %s), но снижает полный КПД на %s МГц до "
                      "%s %% (в номинале %s %%), поэтому по K_стU неплотную сборку не отличить от годной." % (
                          ng(air["t"]), "оставляет K_стU в норме" if max(air["k8"], air["k3"]) <= KLIM else
                          "поднимает K_стU",
                          nf(air["k3"]), mhz(air["f"]), pct(air["eff"][1]), pct(air["eff_nom"][1])))
    # что из посчитанных допусков касается входного контроля (ε, толщина) и сборки (зазоры)
    over = [r for r in tols if r.kmax() > KLIM]
    mat = [r for r in over if r.label.startswith(("ε", "платы"))]
    gap = [r for r in over if "зазор" in r.label]
    if FI:
        c6[0] += (" Толщину прокладки (%s мм) проверить микрометром, складки, надрывы и проколы не допускаются (ε и "
                  "толщина прокладки задают ёмкость нижней платы на грань)." % ng(FI["t"]))
    def tol_k(r):                                         # «при отклонении «...» K_стU B8 до ..., B3 до ...»
        return "при отклонении «%s» K_стU B8 до %s, B3 до %s" % (r.label, nf(r.kband(*b8[1:])[0]),
                                                                 nf(r.kband(*b3[1:])[0]))
    if mat:
        c6[0] += " По расчёту допусков %s. Платы заказа брать из одной партии материала (ТЕХНОЛОГИЧНОСТЬ.md, разд. 10.3)." % \
            ", ".join(tol_k(r) for r in mat)
    if gap:
        c6[2] += " По расчёту допусков %s, поэтому допуск зазоров между платами нужен меньше ±0,2 мм (по сборочному " \
                 "чертежу)." % ", ".join(tol_k(r) for r in gap)
    stl = [r for r in tols if r.label.startswith("стойки")] if STI else []
    if stl:                                               # допуски длины стоек (расчёт трека допусков)
        c6[2] += " По расчёту допусков %s." % ", ".join(tol_k(r) for r in stl)
    for k, s in enumerate(c6, 1):
        a(item(k, s))
    a("")
    # 7. подгонка: из описания подстроечных элементов в params (гребёнка, лепестки); нет их - так и сказано
    a("7. ПОДГОНКА")
    trims, tnote = trim_elements(P)
    worst = sorted([r for r in tols if r.kmax() > KLIM], key=lambda r: -r.kmax())
    worst_txt = ""
    if worst:
        worst_txt = " По расчёту допусков (п. 3.%d) сильнее всего на K_стU действуют %s." % (
            4 if chks else 3, ", затем ".join("%s (B8 до %s, B3 до %s)" % (
                r.label, nf(r.kband(*b8[1:])[0]), nf(r.kband(*b3[1:])[0])) for r in worst[:3]))
    if TRI:                                               # плата шляпы под подрезку: расчёты до и после подрезки, порядок
        rt_, rn_, tr_, ct_, nm_ = TRI["rt"][0], TRI["rn"][0], TRI["trim"], TRI["cut"], TRI["nom"]
        p_hat = pos_of.get("hat", 2)
        a(wrap("Подгонка платой шляпы под подрезку МГТУ.%s%s, это исполнение платы шляпы поз. %d для макетной партии. У "
               "неё кольца перемычек больше на %s мм по радиусу (⌀%s±%s в окнах ⌀%s, кольцевой зазор %s±%s), остальное "
               "как у платы поз. %d. Файлы для изготовления, проверка по правилам изготовления (от основной платы "
               "отличаются только кольца перемычек и их окна) и рисунок мест выемок %s лежат в папке 01_Gerber\\%s. "
               "Отдельного чертежа у исполнения нет, по чертежу платы шляпы меняются только диаметры колец перемычек и "
               "их окон." % (d_hat, TD.SUFFIX, p_hat, ng(TRI["dr"]), ng(2 * rt_["r"]), ng(cu_t or 0.03),
                             ng(2 * rt_["rw"]), ng(rt_["rw"] - rt_["r"]), ng(gap_t or 0.03), p_hat, TD.FIG_NAME,
                             TD.TRIM_DIR)))
        et_ = [q for q in TD.etch_tols(tag) if max(q["k8"], q["k3"]) > KLIM]
        a(wrap("Зачем. Полоса B3 держится на ёмкостях перемычек, подтрав меди их уменьшает и уводит B3 вверх%s. Ёмкость "
               "кольца после изготовления можно только уменьшить. Поэтому у исполнения она заведомо больше%s, B3 до "
               "подрезки сдвинут вниз, а подрезкой колец по измерению K_стU его поднимают до нормы. Так же исправляется "
               "сдвиг B3 вниз от большой ε FR4 и толстых плат." % (
                   (" (п. 3.%d, подтрав %s мм даёт K_стU B3 до %s)" % (4 if chks else 3, ng(et_[0]["e"]), nf(et_[0]["k3"])))
                   if et_ else "", (" (по электростатике около +%s %% ёмкости перемычки)" % ng(100 * TRI["cap"], 1))
                   if TRI.get("cap") else "")))

        def kres(S):
            return "K_стU B8 %s, B3 %s (на %s / %s / %s МГц %s%s), минимумы K_стU в B3 на %s МГц" % (
                nf(S["k8"]), nf(S["k3"]), mhz(b3[1]), mhz(0.5 * (b3[1] + b3[2])), mhz(b3[2]),
                " / ".join(nf(v) for v in S["e3"]),
                (", наибольший на %s МГц" % mhz(S["f3"])) if b3[1] + 0.002 < S["f3"] < b3[2] - 0.002 else "",
                " и ".join(mhz(f) for f, _ in S["mins3"]))
        a(kv("Расчёт с этой платой до подрезки", kres(tr_)))
        if ct_:
            a(kv("После %s %s %s на каждом кольце (расчёт с выемками)" % (
                {1: "одной", 2: "двух", 3: "трёх", 4: "четырёх"}.get(TRI["cut_n"], str(TRI["cut_n"])),
                TD.plural(TRI["cut_n"], "выемки", "выемок", "выемок"), TD.notch_txt(TRI["cut_L"], TRI["cut_D"])),
                kres(ct_) + ", как у платы поз. %d (%s и %s, минимумы на %s МГц)" % (
                    p_hat, nf(nm_["k8"]), nf(nm_["k3"]), " и ".join(mhz(f) for f, _ in nm_["mins3"]))))
        if yph:
            a(kv("Доля годных (оценка, п. 3.%d)" % (4 if chks else 3), yph))
        a(" Порядок подрезки")
        ref = dict(vk="раздел 6, п. 2", sb="раздел 5", meas="раздел 6, п. 4", fix="списку ниже",
                   fig="%s в папке 01_Gerber\\%s" % (TD.FIG_NAME, TD.TRIM_DIR))
        for k, s in enumerate(TD.steps(TRI, ref, hat_pos=p_hat, gap_tol=gap_t or 0.03, cu_tol=cu_t or 0.03,
                                       stands=bool(STI)), 1):
            a(item(k, s))
        a(wrap(TD.origin_txt(TRI)))
        a(" Поиск причин")
    elif STI and not trims:                               # на стойках, расчётов платы под подрезку ещё нет
        a(wrap("Плата шляпы под подрезку (исполнение платы шляпы МГТУ.%s%s) для этого исполнения не посчитана, нет "
               "расчётов этой платы до и после подрезки и доли годных, поэтому её файлов в пакете нет и порядок подрезки "
               "не задан. Раздел будет заполнен после этих расчётов. Подстроечных элементов в конструкции нет. Ёмкости "
               "перемычек и ввода заданы кольцевыми зазорами в меди плат шляпы и диска, годность изделия определяется "
               "входным контролем плат (раздел 6, п. 2) и выходным контролем K_стU (раздел 6, п. 4).%s" % (
                   d_hat, TD.SUFFIX, worst_txt)))
    elif not trims:
        a(wrap("Подстроечных элементов в конструкции нет. Ёмкости перемычек и ввода заданы кольцевыми зазорами в меди "
               "плат шляпы и диска. После сборки кольца перемычек закрыты платой диска, островок ввода занят пайкой "
               "штыря питания, менять ёмкости нечем. Подгонки нет, годность изделия определяется входным контролем плат "
               "(раздел 6, п. 2) и выходным контролем K_стU (раздел 6, п. 4)." + worst_txt))
    else:
        for t_ in trims:
            a(wrap(t_))
        a(wrap("Подгонку делать по измерению K_стU на эталонном ящике (раздел 6, п. 4), по одному шагу на каждой "
               "перемычке поочерёдно, после каждого шага измерять K_стU. Снятую медь не восстанавливать. %s" % (
                   tnote if tnote else "Порядок подстройки (какой элемент снимать при каком отклонении K_стU) "
                                       "по расчёту ещё не задан, его надо внести сюда до выпуска.")))
    a(wrap("Если K_стU выше нормы%s, проверить по порядку." % (" и подрезкой не исправляется" if TRI else
                                                             " и подгонкой не исправляется" if trims else "")))
    c7a = [
        "Стойки. Все стойки на месте, торцы прилегают к меди, винты затянуты, перекоса плат нет, длина стоек в допуске "
        "изготовителя." if STI else
        "Зазоры между платами калибрами-пробками ПР и НЕ у четырёх углов. Втулки сидят до упора, платы прижаты к "
        "втулкам, перекоса нет.",
        "Пайки. Галтель по кругу у штырей шляпы, диска и перемычек, нет холодной пайки, выступ концов штырей по "
        "сборочному чертежу. Припой не заходит в кольцевой зазор у колец и островка (мостик закорачивает ёмкость).",
        "Чистота. Флюс и капли припоя в кольцевых зазорах и на краях окон отмыть и повторить измерение.",
        "Установка на эталонный ящик. Прокладка под всей нижней платой, отверстия соосны отверстию ⌀%s грани, кабель "
        "и его прокладка те же, что при калибровке анализатора, %s.%s" % (
            ng(Gm["d_h"]), (f"антенна в рамке под колпаком с бамперами по монтажному чертежу {DC['asm']}МЧ, с юбкой"
                            + (" и воротником" if COL else "")) if CAP else "плата прижата так же, как в изделии", " Воздуха между гранью, прокладкой и платой нет (воздух под платой поднимает K_стU в B3)."
            if FI else ""),
        "Если всё в норме, а K_стU выше нормы, изделие в изолятор брака. По записи входного контроля сравнить ширину "
        "кольцевых зазоров и диаметры его плат с допуском. Если брак повторяется у нескольких изделий партии, проверить "
        "партию плат (подтрав, толщину, ε по данным изготовителя) и сообщить разработчику с замерами плат и K_стU.",
    ]
    for k, s in enumerate(c7a, 1):
        a(item(k, s))
    a("")
    # 8. условия
    a("8. УСЛОВИЯ УСТАНОВКИ И РАБОТЫ")
    cab_chk = any(r.P.get("feed") == "coax" or r.P.get("cable") for r in chks)   # есть проверочный расчёт с кабелем
    c7 = [
        "Характеристики посчитаны для антенны в центре верхней грани ящика %s из алюминия, ящик в свободном пространстве. "
        "Другой размер ящика, металл рядом с антенной или ящик на металлическом основании меняют ДН и K_стU, потому что "
        "ящик излучает вместе с антенной." % cube,
        ("Над гранью рядом с антенной в модели нет ни металла, ни проводов, кроме воротника по периметру грани.%s"
         if COL else "Над гранью рядом с антенной в модели нет ни металла, ни проводов.%s") % (
            " В проверочном расчёте с кабелем кабель идёт от отверстия прямо вниз к плате управления." if cab_chk else ""),
        ("Расчёт с колпаком %s и юбкой %s из PETG%s. Без колпака%s "
         "антенну этого исполнения не применять. %s Влага на меди под "
         "колпаком сдвигает полосы вниз и в модель не входила. Лак" % (
             DC["cap"], DC["skirt"], (" и воротником %s по периметру грани" % DC["collar"]) if COL else
             ", с упорами, бамперами и рамкой, без воротника", ", юбки или воротника" if COL else " или юбки",
             "Юбка печатается с заполнением 50 %, в модели её стенка с ε 1,8 и tgδ 0,006 (дно 2 мм сплошное); "
             "заполнение и число периметров по чертежу юбки не менять." if SK50 else
             "Юбку печатать с заполнением 100 %: при 50 % (ε около 1,8) усиление у горизонта в B3 ниже на 0,1-0,5 дБ.")
         if CAP else
         "Расчёт для помещения без обтекателя. Обтекатель, лак и влага на меди сдвигают полосы вниз и в модель не входили. "
         "Для улицы и транспорта нужны обтекатель и опоры углов шляпы, их надо внести в модель и пересчитать "
         "(ТЕХНОЛОГИЧНОСТЬ.md, разд. 7). Лак") + " и маска над кольцевыми зазорами плат шляпы и диска и в кольце %s мм вокруг "
        "них запрещены (ТТ плат и сборочного чертежа%s), потому что диэлектрик в зазоре меняет ёмкости перемычек и "
        "ввода на величину порядка окна допуска." % (ng(float((dw or {}).get("mask_keep") or 1.0)),
                                                     (", п. %d" % n_br_) if n_br_ else ""),
        "Гальваническая развязка с ящиком сохраняется, только если земля платы управления не соединена с ящиком, иначе "
        "связь даёт оплётка кабеля.",
    ]
    for k, s in enumerate(c7, 1):
        a(item(k, s))
    a("")
    # 9. отступления от требований технологичности и открытые вопросы
    a("9. ОТСТУПЛЕНИЯ И ОТКРЫТЫЕ ВОПРОСЫ")
    slm = (dw or {}).get("sl_mat") or {}
    n_br = next((i for i, s in enumerate((dw or {}).get("tt_sb") or [], 1) if s.startswith("Мостики припоя")), None)
    a(" Отступления от требований ТЕХНОЛОГИЧНОСТЬ.md, разд. 10 (решение по каждому за заказчиком)")
    c9 = []
    req_ = tech_req()                                     # 10.1 п. 1: номинал на краях полос не хуже ...
    edges = [(f, nom.kat(f)) for _, x1, x2 in BANDS for f in (x1, x2)]
    over_ = [(f, k) for f, k in edges if req_ is not None and k > req_ + 1e-9]
    e43 = next((r for r in tols if r.label == "ε FR4 4,3"), None)
    e47 = next((r for r in tols if r.label == "ε FR4 4,7"), None)
    eps_bad = [(r.label, max(r.kband(*b8[1:])[0], r.kband(*b3[1:])[0])) for r in (e43, e47) if r and r.kmax() > KLIM]
    cab_chk_ = any(r.P.get("feed") == "coax" or r.P.get("cable") for r in chks)
    p101 = []
    if over_:
        p101.append("П. 1 (номинал на краях обеих полос не хуже %s): %s." % (nf(req_), ", ".join(
            "на %s МГц %s" % (mhz(f), nf(k)) for f, k in over_)))
    if eps_bad:
        p101.append("П. 3 (норма на краях рамки ε 4,3-4,7): K_стU до %s." % ", ".join(
            "%s при %s" % (nf(k), lb.replace("ε FR4 ", "ε ")) for lb, k in eps_bad))
    if STI:
        p101.append("П. 5 (всё, что будет в изделии, есть в модели): стойки и головки винтов%s в модели есть, стержни "
                    "винтов и отверстия под них в FR4, %s%sмаска и лак в модель не внесены (разделы 8 и "
                    "11)." % ((", колпак, юбка и воротник" if COL else ", колпак, юбка, рамка и бамперы") if CAP else "", "" if cab_chk_ else "кабель, ",
                              ("крепёж колпака, юбки и воротника, " if COL else "крепёж колпака и юбки, ") if CAP else
                              "обтекатель, "))
    else:
        p101.append("П. 5 (всё, что будет в изделии, есть в модели): втулки, %sобтекатель, маска и лак в модель не внесены "
                    "(разделы 8 и 11)." % ("" if cab_chk_ else "кабель, "))
    if not cab_chk_:
        p101.append("П. 7 (расчёт с кабелем) не выполнен, %s." % (
            ("из проверок модели есть только расчёт «%s» (п. 3.3)" % ", ".join(kinds)) if kinds else
            "проверок модели нет"))
    if over_ or eps_bad:
        c9.append("10.1 (доводка и модель) выполнено не полностью. %s%s" % (" ".join(p101), (
            " Поэтому без подстройки годных %s (п. 3.%d), для серии нужна подрезка (раздел 7)." % (
                TD.frac_words(yrows[0]["no"]), 4 if chks else 3)) if yrows and TRI else ""))
    c9 += [
        "10.2.1 (перемычка и штырь питания в металлизированных отверстиях с пайкой сверху на изолированные кольца) "
        "заменено односторонними платами без металлизации по требованию заказчика. Штыри проходят "
        "неметаллизированные отверстия и паяются сверху на медь своей платы, ёмкости перемычек и ввода сделаны "
        "кольцевыми зазорами в одном слое меди. Пайки встык и пайки внутри зазоров нет.",
        ("10.2.5 (точёные штыри диска с буртиком под платой диска и допуском диаметра ±0,02 мм) не применено по "
         "требованию заказчика (только типовые детали). Штыри и перемычки из стандартной латунной проволоки, диаметр "
         "по материалу, зазоры между платами задают покупные стойки по углам плат.") if STI else
        "10.2.5 (штыри диска с буртиком под платой диска) не применено, допуск диаметра штырей ±0,02 мм выполнен. "
        "Буртик сдвигает B3 примерно на +0,6 %% (оценка ТЕХНОЛОГИЧНОСТЬ.md) и требует второго упора у шляпы, зазоры "
        "задают втулки%s." % ((" из %s" % slm.get("gen", slm["text"])) if slm.get("text") else ""),
        "10.2.8 (паяльная маска вокруг окон у колец) не применено. В расчётной модели маски нет, маска в кольцевом "
        "зазоре меняет ёмкость перемычки и ввода, а окно годных по ёмкости узкое. Поэтому на чертежах плат шляпы и "
        "диска и в ТТ сборочного чертежа маска и влагозащитный лак над кольцевыми зазорами и в кольце %s мм вокруг них "
        "запрещены. Мостики припоя ловятся осмотром (раздел 6, ТТ сборочного чертежа%s)." % (
            ng(float((dw or {}).get("mask_keep") or 1.0)), (" п. %d" % n_br) if n_br else ""),
        ("10.2.7 (стойки и втулки только из PTFE, PEEK или PPS и только у штырей) заменено по требованию заказчика, "
         "стойки покупные из полиамида ПА66 (ε %s, tgδ %s в расчёте, обычная влажность) по углам плат, стойки диска вне "
         "меди диска. Полиамид стоек и головок винтов есть в расчётной модели, номинал посчитан с ним." % (
             nf(STI["nylon"]["eps"], 1), ng(STI["nylon"]["tand"]))) if STI else
        "10.2.7 (втулки только вне меди диска) не выполнено для втулок диска, потому что штыри диска стоят под "
        "диском. Влияние втулок на B3 не посчитано (раздел 11). Если оно недопустимо, остаётся сборка без втулок по "
        "кондуктору с калибрами зазоров.",
    ]
    for k, s in enumerate(c9, 1):
        a(item(k, s))
    a(" Вопросы заказчику")
    c9b = ([] if STOPS else [
        "Крепление антенны к ящику не определено, нужен выбор заказчика. Варианты такие. (а) Прокладка из полиимидной "
        "ленты с клеевым слоем общей толщиной %s±0,02 мм (чертёж прокладки это допускает). Просто, но антенну трудно "
        "снять, а жёсткая заделка FR4 на алюминии нагружает пайки при перепадах температуры (ТЕХНОЛОГИЧНОСТЬ.md, "
        "разд. 6). %s (в) Диэлектрические винты (PEEK) через отверстия "
        "по углам нижней платы с окнами в меди в резьбу грани. Нужны отверстия в грани, изменение платы и расчёт. "
        "Металлический крепёж не применяется ни в одном варианте.%s" % (
            nf(Gm["film"], 1),
            ("(б) Прижим колпаком: колпак уже в модели, но антенне он не упор (внутри 35 мм, антенна 23,2 мм), нужны "
             "диэлектрические упоры от крыши колпака к шляпе, их надо внести в модель и пересчитать." if CAP else
             "(б) Прижим обтекателем с упорами, обтекатель крепится к ящику. Заодно защищает углы шляпы от "
             "нажима, но обтекатель надо внести в модель и пересчитать."), (" В любом варианте прокладка прилегает к грани и к нижней плате по всей площади без "
                                "воздуха (раздел 4), в вариантах (б) и (в) прижим нужен по всей плате, а не только по "
                                "углам.") if FI else "")]) + [
        "Соединена ли земля платы управления с ящиком. Если да, гальваническую связь с ящиком даёт оплётка кабеля "
        "(раздел 8, п. 4).",
    ]
    for k, s in enumerate(c9b, len(c9) + 1):
        a(item(k, s))
    a(" Вопросы к модели (до выпуска)")
    c9c = []
    if slm:
        c9c.append("Втулки шляпы и диска из %s (ε около %s, tgδ около %s на 1-2 ГГц, справочные значения марки) в "
                   "расчётной модели отсутствуют. Это вход для модели, втулки внести в модель с этими ε и tgδ и "
                   "пересчитать номинал и допуски." % (slm.get("gen", slm.get("text", "-")),
                                                       nf(float(slm.get("eps", 0)), 1), ng(float(slm.get("tand", 0)), 4)))
    trans_ = TD.transferred_names(YI)
    trans_fs_ = TD.transferred_names(YI, stands=True)     # те же отклонения по длине стоек (исполнение на стойках)
    if STI:                                               # на стойках: допуски считаются своим треком, данных может не быть
        stl_ = [r for r in tols if r.label.startswith("стойки")]
        Lst_ = [STI["levels"]["hat"]["L"], STI["levels"]["disk"]["L"]]
        dls_ = sorted({float(m_.group(1).replace(",", ".")) for key_, _ in TOLS if key_.startswith("стойки")
                       for m_ in [re.search(r"на (\d+(?:,\d+)?)", key_)] if m_})
        kmin_ = ST.tol_known_min(Lst_)
        miss_ = [nice for key_, nice in TOLS if key_.startswith("стойки") and not any(r.text.startswith(key_)
                                                                                      for r in tols)]
        c9c.append("Длину покупных стоек (%s и %s мм) задаёт изготовитель стоек, %s. %s%s%s Длину стоек партии "
                   "проверить до сборки." % (
                       ng(Lst_[0]), ng(Lst_[1]), ST.tol_text(Lst_),
                       ("Расчётом допусков посчитано %s." % ", ".join(
                           "отклонение «%s» (K_стU B8 до %s, B3 до %s)" % (
                               r.label, nf(r.kband(*b8[1:])[0]), nf(r.kband(*b3[1:])[0])) for r in stl_))
                       if stl_ else "Допуски длины стоек расчётом не проверялись.",
                       (" Не посчитано %s." % ", ".join("«%s»" % x for x in miss_)) if stl_ and miss_ else "",
                       (" Отклонение длины стоек в расчётах допусков %s мм, это меньше известного допуска покупных "
                        "стоек ±%s мм, большее отклонение расчётом не проверено." % (
                            " и ".join(ng(v) for v in dls_), ng(kmin_)))
                       if dls_ and kmin_ is not None and max(dls_) < kmin_ - 1e-9 else ""))
        et_any = TD.etch_tols(tag)

        def tol_todo_():                                  # что из набора допусков ещё не посчитано
            miss_all = [nice for key_, nice in TOLS if not any(r.text.startswith(key_) for r in tols)]
            if not tols:
                return "допуски и "
            return ("недостающие допуски (%s) и " % ", ".join("«%s»" % x for x in miss_all)) if miss_all else ""
        c9c.append("На чертежах допуски изготовления (платы по классу точности %s ГОСТ Р 53429-2009, стойки и винты "
                   "покупные). %s%s" % (
                       tol_.get("cls", 4),
                       ("Электрическое окно уже допуска плат (раздел 6, п. 2)%s. " % (
                           ", это закрывает подрезка платы шляпы под подрезку (раздел 7)" if TRI else
                           ", нужен отбор плат по замерам или плата шляпы под подрезку"))
                       if any(max(q["k8"], q["k3"]) > KLIM for q in et_any) else
                       ("По посчитанным допускам подтрава K_стU в норме. " if et_any else
                        "Допуски подтрава для этого исполнения не посчитаны, соотношение допуска плат и электрического "
                        "окна неизвестно. "),
                       ("До серии проверить долю годных совместными расчётами отклонений%s%s." % (
                           (", посчитать для этого исполнения отклонения %s (в доле годных они взяты из расчётов "
                            "прежнего варианта антенны)" % ", ".join("«%s»" % x for x in trans_fs_)) if trans_fs_ else "",
                           ", а действие выемки и запас кольца под подрезку уточнить по измерениям макетной партии"
                           if TRI else "")) if yrows and not tol_todo_() else
                       "До серии посчитать %sдолю годных этого исполнения%s." % (
                           tol_todo_(),
                           " и уточнить действие выемки и запас кольца под подрезку по измерениям макетной партии"
                           if TRI else "")))
    else:
        c9c.append("На чертежах допуски изготовления (платы по классу точности %s ГОСТ Р 53429-2009, втулки по обычному "
                   "точению), электрическое окно уже допуска плат (раздел 6, п. 2)%s. До серии проверить долю годных "
                   "совместными расчётами отклонений%s%s." % (
                       tol_.get("cls", 4), ", это закрывает подрезка платы шляпы под подрезку (раздел 7)" if TRI else
                       ", нужен отбор плат по замерам или другая конструкция ёмкостей",
                       (", посчитать для этой точки %s (в доле годных они перенесены с предыдущей точки)" %
                        ", ".join(trans_)) if trans_ else "",
                       ", а действие выемки и запас кольца под подрезку уточнить по измерениям макетной партии" if TRI
                       else ""))
    if fr_h and fr_h.get("ml"):
        c9c.append("Материал FR4 Tg150 с диэлектриком %s мм у Резонита есть в перечне материалов многослойных плат, в "
                   "перечне одно- и двусторонних плат толщина 0,8 мм только у Tg135 (±0,1 мм). При заказе плат "
                   "согласовать с изготовителем." % ng(fr_h["d"]))
    for k, s in enumerate(c9c, len(c9) + len(c9b) + 1):
        a(item(k, s))
    a("")
    # 10. файлы
    a("10. ФАЙЛЫ ПАКЕТА")
    desc_dirs = (("01_Gerber", "файлы фотошаблонов и сверловки трёх плат%s с требованиями Резонита и README" % (
        (" и исполнения платы шляпы под подрезку МГТУ.%s%s (папка %s)" % (d_hat, TD.SUFFIX, TD.TRIM_DIR)) if TRI else "")),
                 ("02_CST", "проект CST с результатами и макрос .bas, строящий модель с нуля в CST 2024"),
                 ("03_Чертежи", "комплект ЕСКД (PDF и DXF) и наглядный комплект")) + ((
                 ("05_Колпак_и_установка", ("чертежи колпака, юбки, воротника и монтажный чертёж %sМЧ, модели STL и STEP "
                  "колпака и юбки для печати из PETG" if COL else "чертежи колпака, рамки, юбки и монтажный чертёж %sМЧ, "
                  "модели STL и STEP для печати из PETG") % DC["asm"]),) if CAP else ())
    for pre, dsc in desc_dirs:
        dd = sorted([q for q in out_dir.iterdir() if q.is_dir() and q.name.startswith(pre)]) if out_dir.exists() else []
        if not dd:
            a(kv(pre, dsc + ". К моменту составления паспорта папки нет.", w=20))
            continue
        for q in dd:
            names = lst_dir(q)
            a(kv(q.name, dsc + (". В папке " + ", ".join(names) if names else ". Папка пуста"), w=20))
    a(kv("04_Характеристики", "графики расчёта", w=20))
    for fn, dsc in figs:
        a(kv("", "%s (%s)" % (fn, dsc), w=20))
    mk = ME.parent / "make_package_cube.py"
    a(kv("ПАСПОРТ.txt", "этот файл. Графики и паспорт строит %s по файлам расчёта в %s%s" % (
        ME, RUNS, (". Весь пакет пересобирает %s" % mk) if mk.exists() else ""), w=20))
    refs = [p for p in (ROOT / "ОТЧЁТ_односторонние.md", ROOT / "ТЕХНОЛОГИЧНОСТЬ.md") + ((REPORT_FD,) if FI else ())
            if p.exists()]
    if refs:
        a(kv("Вне пакета", "отчёты, на которые ссылается паспорт, %s" % ", ".join(str(p) for p in refs), w=20))
    a("")
    # 11. допущения
    a("11. ДОПУЩЕНИЯ МОДЕЛИ")
    d9 = [
        ("%s, постоянные по частоте. Реальный FR4 имеет ε 4,3-4,7 (ТЕХНОЛОГИЧНОСТЬ.md, разд. 3)." % mats_txt(Gm))
        if FI or not Gm.get("same_diel", True) else
        "FR4 всех плат ε %s и tgδ %s, постоянные по частоте. Реальный FR4 имеет ε 4,3-4,7 (ТЕХНОЛОГИЧНОСТЬ.md, разд. 3)." % (
            nf(Gm["eps"], 1), ng(Gm["tand"])),
        "Штыри из идеального проводника и кончаются на меди своей платы, отверстий под штыри, галтелей припоя и "
        "выступающих концов штырей в номинале нет. %s" % (
            ("Нижняя плата FR4 %s мм и прокладка %s %s мм заданы одним слоем %s мм с ε %s и tgδ %s (слои соединены "
             "последовательно, та же ёмкость на единицу площади, точно для поля, нормального к плате). Отверстие "
             "прокладки под кабель в модели не вырезано, оно лежит над отверстием ⌀%s грани. Воздуха под платой в "
             "модели нет, в изделии его тоже не должно быть." % (
                 ng(FI["t_board"]), film_gen(FI), ng(FI["t"]), ng(FI["t_eq"]), ng(FI["eps_eq"]), ng(FI["tand_eq"], 4),
                 ng(Gm["d_h"]))) if FI else
            ("Плёнка под нижней платой заменена воздушным зазором %s мм." % nf(Gm["film"], 1)) if Gm["film"] > 1e-9 else
            "Плёнки под нижней платой в модели нет, плата лежит на грани."),
    ]
    if bush:
        r3 = nom.band_le(b3[1], b3[2], KLIM)
        suf = [re.sub(r"^\s*[Вв]тулка\s*", "", b) for b in bush]
        d9.append("Втулок %s в модели нет%s. По оценке ТЕХНОЛОГИЧНОСТЬ.md (разд. 9, для прежней конструкции и "
                  "фторопласта, не сверено) диэлектрические втулки на штырях сдвигают B8 примерно на -0,2 %%, B3 до "
                  "-0,5 %% (около %d МГц)%s, у материала с большей ε сдвиг больше." % (
                      " и ".join(s for s in suf if s) or "",
                      (", их материал %s с ε около %s (вход для модели, раздел 9)" % (
                          slm["text"], nf(float(slm.get("eps", 0)), 1))) if slm.get("text") else "",
                      round(0.005 * 500 * (b3[1] + b3[2])),
                      (", это сравнимо с запасом полосы B3 сверху %d МГц" % round(1000 * (r3[1] - b3[2]))) if r3 else ""))
    if STI:                                               # исполнение на покупных стойках
        cw_ = (dw or {}).get("cu_win") or {}
        d9.append("Стойки и головки винтов в модели из полиамида ПА66 ε %s, tgδ %s (обычная влажность), сухой и влажный "
                  "полиамид не считались по указанию заказчика. Стержней винтов и отверстий ⌀%s под винты в FR4 плат "
                  "шляпы и диска в модели нет, головки винтов в модели ⌀%s × %s. Окна в меди шляпы под винты в модели "
                  "⌀%s, в изделии ⌀%s (отступ меди %s от неметаллизированного отверстия по требованию изготовителя плат, "
                  "меди шляпы меньше на %s мм², расчётом не проверялось)." % (
                      nf(STI["nylon"]["eps"], 1), ng(STI["nylon"]["tand"]), ng(ST.DRILL),
                      ng(STI["levels"]["hat"]["head_d"]), ng(STI["levels"]["hat"]["head_k"]),
                      ng(cw_.get("d_model") or 0), ng(cw_.get("d_cu") or 0), ng(ST.CLR_NPTH), nf(cw_.get("area") or 0, 1)))
        lap_ = (dparts.get("feed") or {}).get("lap")
        d9.append("Жила кабеля в изделии паяется к нижнему концу штыря питания сбоку внахлёст%s, в модели нахлёста нет, "
                  "вместо кабеля порт (п. %d)." % ((" на %s мм" % ng(lap_)) if lap_ else "", len(d9) + 2))
    fe = [f for f in FFREQ if nom.eff(f)]
    d9 += [
        "Порт 50 Ом стоит у основания штыря питания, кабель в номинале не моделировался.%s" % (
            (" В проверочном расчёте с кабелем экран ⌀%s мм идёт до условной платы управления %s × %s мм на глубине %s мм."
             % (ng(2 * float(P.get("r_co", 2.5))), ng(float(P.get("cb_L", 100))), ng(float(P.get("cb_W", 80))),
                ng(float(P.get("L_cab", 60))))) if cab_chk else ""),
        "Ящик %s из алюминия (σ 3,56·10⁷ См/м), стенка %s мм, полый, стоит в свободном пространстве." % (cube, ng(Gm["t_w"])),
        ("ДН и КПД посчитаны на %d частотах (%s МГц), сетка ДН %s° по θ и %s° по φ." % (
            len(PS), ", ".join(mhz(f) for f in FFREQ if PS.get(f)), ng(float(P.get("ff_dth", 5))),
            ng(float(P.get("ff_dph", 10))))) if PS else
        ("ДН в расчёте нет, она будет добавлена после расчёта с мониторами дальнего поля. КПД посчитан%s на %d частотах "
         "(%s МГц)." % (" по балансу мощности" if eff_pw else "", len(fe), ", ".join(mhz(f) for f in fe))) if fe else
        "ДН и КПД в расчёте нет, они будут добавлены после расчёта с мониторами дальнего поля.",
    ]
    for k, s in enumerate(d9, 1):
        a(item(k, s))
    a("")
    # 10. проверки оформления, сверка с генераторами плат и чертежей
    checks = list(checks)
    if dw and pcb.get("boards"):
        hp, hd_ = (pcb.get("cable") or {}).get("hole"), dw.get("cab_hole")
        if hp and hd_:
            checks.append("Отверстие под кабель в нижней плате по файлам фотошаблонов ⌀%s, по чертежам ⌀%s, %s." % (
                ng(float(hp)), ng(float(hd_)), "совпадает" if abs(float(hp) - float(hd_)) < 0.01 else
                "НЕ СОВПАДАЕТ, нужно согласовать"))
        nok, nall, bad = 0, 0, []
        for pb, key in zip(pcb["boards"], ("bot", "hat", "disk")):
            dh = dw["holes"].get(key, [])
            for h in pb.get("holes", []):
                if h.get("role") == "кабель":
                    continue
                nall += 1
                q = next((x for x in dh if abs(x[0] - h["x"]) < 0.01 and abs(x[1] - h["y"]) < 0.01), None)
                if q and abs(q[2] - float(h["d"])) < 0.01:
                    nok += 1
                else:
                    bad.append("%s (%s; %s) ⌀%s / %s" % (key, ng(h["x"]), ng(h["y"]), ng(float(h["d"])),
                                                         ("⌀" + ng(q[2])) if q else "нет"))
            nall += sum(1 for x in dh if x[3] != "cable" and not any(
                abs(x[0] - h["x"]) < 0.01 and abs(x[1] - h["y"]) < 0.01 for h in pb.get("holes", [])))
        checks.append("Отверстия под штыри%s в файлах фотошаблонов и на чертежах плат совпадают по месту и диаметру в %d "
                      "случаях из %d%s." % (" и винты стоек" if STI else "", nok, nall,
                                            (", расходятся " + ", ".join(bad[:6])) if bad else ""))
        cnt = {"pin_hat": len(Gm["hat_pins"]), "jump": len(Gm["jumpers"]), "pin_disk": len(Gm["disk_pins"])}
        diff = [k for k, v in cnt.items() if dparts.get(k) and int(dparts[k]["n"]) != v]
        checks.append("Число штырей каждого вида по модели и по чертежам %s." % (
            "совпадает" if not diff else "НЕ СОВПАДАЕТ (%s)" % ", ".join(diff)))
    elif not dw:
        checks.append("Генератор чертежей недоступен, длины штырей, втулки и кабель в составе не сверены с чертежами.")
    td_ = out_dir / "01_Gerber" / TD.TRIM_DIR / "Проверка_DRC.txt"
    if TRI:
        mm_ = re.search(r"Итог: проверок (\d+), нарушений (\d+)", td_.read_text(encoding="utf-8")) if td_.exists() else None
        checks.append(("Плата шляпы под подрезку проверена генератором плат теми же правилами, растром и в KiCad и "
                       "сверена с основной платой шляпы: проверок %s, нарушений %s%s (01_Gerber\\%s\\Проверка_DRC.txt)." % (
                           mm_.group(1), mm_.group(2), ", отличаются только кольца перемычек и их окна"
                           if mm_.group(2) == "0" else "", TD.TRIM_DIR)) if mm_ else
                      "Плата шляпы под подрезку: файла проверки в 01_Gerber\\%s нет, папка не собрана." % TD.TRIM_DIR)
    a("12. ЧТО ПРОВЕРЕНО ПРИ ОФОРМЛЕНИИ (автоматически, без запуска решателя)")
    for k, s in enumerate(checks, 1):
        a(item(k, s))
    a("")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ главная
def main(argv):
    args = [x for x in argv if not x.startswith("--")]
    opts = {x.split("=")[0]: (x.split("=", 1)[1] if "=" in x else "1") for x in argv if x.startswith("--")}
    if len(args) < 2:
        print(__doc__)
        return 2
    tag, out_dir = args[0], Path(args[1])
    nom = Run(tag)
    FIG_NOTE["fd"] = nom.fd                               # подписи рисунков: частотный решатель
    TOLS[:] = list(TOL_SET_FS if ST.on(nom.P) else TOL_SET)   # набор допусков исполнения (на стойках - длина стоек)
    nom.label = "номинал (%s)" % mesh_txt(nom)
    Gm = geometry(nom.P, nom.m)
    nom.G = Gm
    found = [] if "--no-auto" in opts else discover(tag)
    xt = [t for t in opts.get("--tol", "").split(",") if t]
    xc = [t for t in opts.get("--chk", "").split(",") if t]
    found += [(t, "tol", "") for t in xt] + [(t, "chk", "") for t in xc]
    chks, tols, fils, seen = [], [], [], set()
    for t, kind, txt in found:
        if t in seen or not (RUNS / t / "metrics.json").exists():
            continue
        seen.add(t)
        try:
            r = Run(t)
        except Exception as e:                            # noqa: BLE001
            print("пропущен %s: %s" % (t, e))
            continue
        r.text = txt or str(r.P.get("desc", ""))
        if kind == "chk?":
            if not model_only(nom.P, r.P):
                continue
            kind = "chk"
        if kind == "chk":
            r.label = chk_label(r)
            chks.append(r)
        elif kind == "fil":
            r.label = fil_label(r)
            fils.append(r)
        else:
            r.label = tol_label(r.text)
            tols.append(r)
    chks.sort(key=lambda r: (r.mesh_n() or 0, r.tag))
    order = {nice: k for k, (_, nice) in enumerate(TOLS)}
    tols.sort(key=lambda r: (order.get(r.label, 99), r.label))
    fils.sort(key=lambda r: (r.mesh_n() or 0, r.label))
    PS = {}
    if nom.ff is not None:
        for f0 in FFREQ:
            i = ff_index(nom.ff, f0)
            if i is not None:
                PS[f0] = pstats(nom.ff, i)
    d4 = out_dir / "04_Характеристики"
    d4.mkdir(parents=True, exist_ok=True)
    figs = []
    fig_kstu(nom, chks, d4 / "K_стU.png")
    figs.append(("K_стU.png", "K_стU на входе, весь диапазон и обе полосы, номинал%s" % (
        " и проверки модели" if chks else "")))
    if tols:
        fig_tol(nom, tols, d4 / "K_стU_допуски.png")
        figs.append(("K_стU_допуски.png", "K_стU при отклонениях изготовления по одному фактору и их разброс"))
    elif (d4 / "K_стU_допуски.png").exists():
        (d4 / "K_стU_допуски.png").unlink()
    if PS:
        fig_cuts(PS, d4 / "ДН_сечения.png")
        figs.append(("ДН_сечения.png", "ДН по углу места на 6 частотах, среднее и разброс по азимуту, кросс-поляризация"))
        fig_gain(PS, d4 / "КУ.png")
        figs.append(("КУ.png", "КУ в максимуме ДН и у горизонта по частоте, КУ у горизонта по азимуту"))
        fig_3d(nom.ff, PS, d4 / "ДН_3D.png")
        figs.append(("ДН_3D.png", "объёмная ДН в серединах полос B8 и B3"))
    fig_eff(nom, chks, d4 / "КПД.png")
    figs.append(("КПД.png", "КПД излучательный и полный по частоте"))
    # автоматические проверки
    checks = []
    dk = max(abs(nom.kband(b1, b2)[0] - float(nom.m["K"][bn])) for bn, b1, b2 in BANDS)
    checks.append("Наибольший K_stU в полосах по кривой s11.npz совпадает с metrics.json расчёта (расхождение %s)."
                  .replace("K_stU", "K_стU") % nf(dk, 4))
    ck = [v.get("chk") for v in (nom.m.get("ff") or {}).values() if v.get("chk")]
    if ck:
        checks.append("Интеграл ДН по сфере, делённый на 4π и на полный КПД, равен %s (должен быть около 1), ДН и КПД "
                      "согласованы." % rng_txt(min(ck), max(ck), 3))
    if PS or nom.ff is not None:
        checks.append("Частоты ДН в файле расчёта найдены %d из %d." % (len(PS), len(FFREQ)))
    else:
        checks.append("ДН в файлах расчёта нет, рисунки ДН и КУ не строились, разделы КУ и ДН паспорта говорят, что ДН "
                      "будет добавлена после расчёта.")
    checks.append("Проверочные расчёты найдены по описанию в файлах расчёта. Проверок модели %d, допусков %d, расчётов с "
                  "галтелями %d." % (len(chks), len(tols), len(fils)))
    gl = abs(Gm["zt"] + (Gm["disk_lv"] or 0) + Gm["tcu"] - Gm["H"])
    checks.append("Полная высота по уровням плат (плёнка, нижняя плата, зазоры, платы, медь) совпадает с высотой модели "
                  "(расхождение %s мм)." % nf(gl, 3))
    FIm = Gm.get("film_info")
    if FIm:                                               # реальный стек против слоя модели (set_film.problems)
        de_, dt_ = abs(FIm["eps_eq"] - FIm["model"]["eps"]), abs(FIm["tand_eq"] - FIm["model"]["tand"])
        checks.append("Нижняя плата %s мм и прокладка %s мм сходятся со слоем модели. Воздуха под слоем нет, толщина %s "
                      "мм, ε %s и tgδ %s по последовательному соединению слоёв, в модели %s и %s (%s)." % (
                          ng(FIm["t_board"]), ng(FIm["t"]), ng(FIm["t_eq"]), ng(FIm["eps_eq"], 4),
                          ng(FIm["tand_eq"], 5), ng(FIm["model"]["eps"], 4), ng(FIm["model"]["tand"], 5),
                          "совпадают до округления расчёта" if de_ <= 5e-5 and dt_ <= 5e-6 else
                          "расхождение ε %s, tgδ %s" % (ng(de_, 5), ng(dt_, 6))))
    pairs = designations(nom.P)
    checks.append("Обозначения деталей %s." % ("взяты из строки cube_ant в C:\\WORK\\gostlib\\ПРАВИЛА_КД.md" if pairs else
                                               "по заданию, строки cube_ant в ПРАВИЛА_КД.md на момент составления нет, "
                                               "у штырей обозначения по сборочному чертежу"))
    txt = passport(tag, out_dir, nom, chks, tols, fils, PS, Gm, pairs, figs, checks,
                   yield_path=opts.get("--yield") or None)
    if "—" in txt:
        raise RuntimeError("в паспорте длинное тире")
    body = re.split(r"(?m)^\d+\. ФАЙЛЫ ПАКЕТА", txt)[0]   # имена файлов других генераторов не проверяются
    for bad in sorted({tag, "S1_", "S2_"}):
        if bad in body:
            print("ВНИМАНИЕ: в тексте паспорта код варианта %r" % bad)
    (out_dir / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")
    # надписи рисунков этого прогона для сверки с паспортом (вне пакета, читает make_package_cube.py)
    try:
        wd = ROOT / "pkg" / "work" / tag / "doc"
        wd.mkdir(parents=True, exist_ok=True)
        (wd / figs_text_name(out_dir)).write_text(json.dumps(dict(
            tag=tag, made=datetime.datetime.now().isoformat(timespec="seconds"),
            passport_sha=hashlib.sha256(txt.encode("utf-8")).hexdigest(), figs=FIGTXT,
            runs=dict(chk=[r.tag for r in chks], tol=[r.tag for r in tols], fil=[r.tag for r in fils])),
            ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as e:                                # noqa: BLE001
        print("надписи рисунков не записаны: %s" % e)
    print("тег %s: проверки модели %s, допуски %s, галтели %s" % (tag, [r.tag for r in chks], [r.tag for r in tols],
                                                                 [r.tag for r in fils]))
    print("обозначения из ПРАВИЛА_КД.md: %s" % (pairs or "строки cube_ant нет, взяты обозначения по умолчанию"))
    for fn, _ in figs:
        print(d4 / fn)
    print(out_dir / "ПАСПОРТ.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
