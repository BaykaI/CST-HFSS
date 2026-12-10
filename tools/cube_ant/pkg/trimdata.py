# -*- coding: utf-8 -*-
r"""Плата шляпы под подрезку, доля годных и допуски номинала для пакета cube_ant: общие данные генераторов плат,
чертежей, паспорта и сборщика (только numpy, без matplotlib и CST).

Источники только файлы:
  runs\<тег>_trim       расчёт платы шляпы под подрезку до подрезки (кольца перемычек и их окна больше);
  runs\<тег>_trim_cut   расчёт той же платы после выемок по наружной кромке колец (проверка подрезки);
  runs\*                допуски номинала: params.desc «... проверка <тег>: <что>» (как gen_doc.discover);
  доля годных           json суперпозиции одиночных отклонений (fdretune\mc_fz.py пишет mc_fz.json): путь из ключа
                        --yield сборщика или из pkg\trim_sources.json по тегу;
  электростатика        таблица ёмкости перемычки от радиуса кольца при том же зазоре (trim_sources.json, estat);
  порядок подрезки      размер выемки, места и порядок, оценки по электростатике (trim_sources.json, proc).
Обозначение исполнения платы под подрезку: обозначение платы шляпы и SUFFIX (-01). Тегов расчётов в тексты для людей
модуль не пишет.
"""
import json
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNS = ROOT / "runs"
SOURCES = HERE / "trim_sources.json"
SUFFIX = "-01"                                   # исполнение платы шляпы под подрезку
TRIM_DIR = "P2_HAT_под_подрезку"                 # папка в 01_Gerber
TRIM_KEY = "P2_HAT_TRIM"                         # приставка имён файлов
FIG_NAME = "Схема_подрезки.png"
BANDS = (("B8", 0.880, 0.960), ("B3", 1.710, 1.880))
KLIM = 1.5
MODELS = ("lin", "cj", "q")                      # модели подтрава в json доли годных
SRC_NAMES = {"eps": ("ε FR4 4,3", "ε FR4 4,7"), "t": ("платы шляпы и диска 0,69 мм", "платы шляпы и диска 0,84 мм"),
             "g1": ("зазор под платой шляпы -0,2 мм", "зазор под платой шляпы +0,2 мм"),
             "g2": ("зазор под платой диска -0,2 мм", "зазор под платой диска +0,2 мм")}  # стороны пар (-, +) как в
# fdretune\mc_fz.py (QF) и в стандартном наборе допусков gen_doc.TOL_SET
# исполнение на покупных стойках: зазоры задают стойки, перенесённые отклонения зазоров (прежние расчёты ±0,2 мм)
# называются по длине стоек
SRC_NAMES_FS = dict(SRC_NAMES, g1=("стойки под платой шляпы короче на 0,2 мм", "стойки под платой шляпы длиннее на 0,2 мм"),
                    g2=("стойки под платой диска короче на 0,2 мм", "стойки под платой диска длиннее на 0,2 мм"))


# ============================================================================ числа
def nf(v, n=2):
    s = "%.*f" % (n, float(v))
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace(".", ",")


def ng(v, n=3):
    s = ("%.*f" % (n, float(v))).rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "", "-") else s).replace(".", ",")


def pct(v):
    return "%d" % round(100.0 * float(v))


def mhz(f):
    return "%d" % round(1000.0 * float(f))


def plural(n, one, few, many):
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def frac_words(p):
    """0,33 -> «около трети», 0,5 -> «около половины»; иначе «около N %»."""
    for v, w in ((1 / 2, "половины"), (1 / 3, "трети"), (1 / 4, "четверти"), (1 / 5, "пятой части"),
                 (2 / 3, "двух третей"), (3 / 4, "трёх четвертей")):
        if abs(p - v) <= 0.03:
            return "около " + w
    return "около %s %%" % pct(p)


# ============================================================================ расчёт
class Calc:
    """Расчёт из runs\\<тег>: metrics.json (params) и s11.npz."""

    def __init__(self, tag):
        d = RUNS / tag
        self.tag = tag
        self.m = json.load(open(d / "metrics.json", encoding="utf-8"))
        self.P = self.m.get("params") or {}
        s = np.load(d / "s11.npz")
        self.f = np.asarray(s["f"], float)
        g = np.abs(np.asarray(s["s11"]))
        self.K = np.asarray(s["K"], float) if "K" in s.files else (1 + g) / (1 - np.minimum(g, 0.9999))

    def kband(self, b1, b2):
        sel = (self.f > b1) & (self.f < b2)
        fx = np.r_[b1, self.f[sel], b2]
        kx = np.r_[np.interp(b1, self.f, self.K), self.K[sel], np.interp(b2, self.f, self.K)]
        i = int(np.argmax(kx))
        return float(kx[i]), float(fx[i])

    def kat(self, f0):
        return float(np.interp(f0, self.f, self.K))

    def minima(self, b1, b2, pad=0.02):
        f, K = self.f, self.K
        return [(float(f[i]), float(K[i])) for i in range(1, len(f) - 1)
                if b1 - pad <= f[i] <= b2 + pad and K[i] < K[i - 1] and K[i] <= K[i + 1]]

    def band_le(self, b1, b2, lim):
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

    def eff(self, f0):
        v = (self.m.get("eff") or {}).get("%.3f" % f0)
        return (float(v[0]), float(v[1])) if v else None

    def summary(self):
        """K_стU в полосах, на краях и в середине B3, наибольший в B3 и его частота, минимумы в B3."""
        (_, a8, b8), (_, a3, b3) = BANDS
        k8, k3 = self.kband(a8, b8), self.kband(a3, b3)
        return dict(k8=k8[0], f8=k8[1], k3=k3[0], f3=k3[1], e3=[self.kat(f) for f in (a3, 0.5 * (a3 + b3), b3)],
                    mins3=self.minima(a3, b3), band3=self.band_le(a3, b3, KLIM), band8=self.band_le(a8, b8, KLIM))


def have(tag):
    return (RUNS / tag / "metrics.json").exists() and (RUNS / tag / "s11.npz").exists()


# ============================================================================ кольца перемычек и выемки
def rings(P):
    """Кольца перемычек по sheets: круг группы jr* (не вырез) и концентричное окно в меди шляпы (вырез группы hat).
    [dict(g, x, y, r, rw)] справа налево."""
    sh = P.get("sheets") or []
    out = []
    for s in sh:
        if "circ" in s and not s.get("cut") and str(s.get("g", "")).startswith("jr"):
            x, y, r = (float(v) for v in s["circ"][:3])
            w = [float(q["circ"][2]) for q in sh if "circ" in q and q.get("cut") and q.get("g") == "hat"
                 and abs(float(q["circ"][0]) - x) < 1e-6 and abs(float(q["circ"][1]) - y) < 1e-6]
            out.append(dict(g=str(s["g"]), x=x, y=y, r=r, rw=max(w) if w else None))
    return sorted(out, key=lambda q: (-q["x"], q["y"]))


def notches(P):
    """Выемки на кольцах (прямоугольные вырезы в группе кольца): {группа: [dict(L, D, ang)]}, L вдоль кромки,
    D вглубь кольца от наружной кромки, ang направление от центра кольца, град."""
    rl = rings(P)
    out = {}
    for q in P.get("sheets") or []:
        if not (q.get("cut") and "rect" in q and str(q.get("g", "")).startswith("jr")):
            continue
        rg = next((r for r in rl if r["g"] == q["g"]), None)
        if rg is None:
            continue
        x1, x2, y1, y2 = (float(v) for v in q["rect"])
        cx, cy = (x1 + x2) / 2 - rg["x"], (y1 + y2) / 2 - rg["y"]
        if abs(cx) >= abs(cy):                       # выемка на оси x кольца: глубина по x, длина по y
            inner, L = min(abs(x1 - rg["x"]), abs(x2 - rg["x"])), abs(y2 - y1)
        else:
            inner, L = min(abs(y1 - rg["y"]), abs(y2 - rg["y"])), abs(x2 - x1)
        out.setdefault(q["g"], []).append(dict(L=L, D=rg["r"] - inner, ang=math.degrees(math.atan2(cy, cx))))
    return out


# ============================================================================ источники
def sources(tag):
    try:
        return dict(json.loads(SOURCES.read_text(encoding="utf-8")).get(tag) or {})
    except Exception:                                  # noqa: BLE001
        return {}


def tol_runs(tag):
    """[(тег, текст после «проверка <тег>:»)] допусков номинала по params.desc (галтели не берутся)."""
    ptol = re.compile(r"проверка\s+%s:\s*(.+)$" % re.escape(tag))
    out = []
    for d in sorted(RUNS.iterdir()):
        p = d / "metrics.json"
        if not d.is_dir() or d.name == tag or not p.exists() or not (d / "s11.npz").exists():
            continue
        try:
            m = json.load(open(p, encoding="utf-8"))
        except Exception:                              # noqa: BLE001
            continue
        P = m.get("params") or {}
        if "error" in m or "K" not in m or P.get("dry"):
            continue
        desc = str(P.get("desc", ""))
        mm = ptol.search(desc)
        if mm and "галтел" not in desc.lower():
            out.append((d.name, mm.group(1).strip()))
    return out


def etch_tols(tag):
    """Допуски подтрава номинала: [dict(e мм, k8, k3)] по возрастанию подтрава."""
    out = []
    for t, txt in tol_runs(tag):
        mm = re.match(r"подтрав\s+(\d+(?:,\d+)?)", txt)
        if mm:
            c = Calc(t)
            out.append(dict(e=float(mm.group(1).replace(",", ".")), k8=c.kband(*BANDS[0][1:])[0],
                            k3=c.kband(*BANDS[1][1:])[0]))
    return sorted(out, key=lambda q: q["e"])


def air_tol(tag):
    """Допуск «воздух ... под прокладкой нижней платы»: dict(t мм, k8, k3, f, eff (изл., полн.), eff_nom) на частоте
    B3 с наибольшим падением полного КПД, или None."""
    nom = Calc(tag)
    for t, txt in tol_runs(tag):
        mm = re.match(r"воздух\s+(\d+(?:,\d+)?)", txt)
        if not mm:
            continue
        c = Calc(t)
        best = None
        for f0 in (1.71, 1.795, 1.88):
            a, b = c.eff(f0), nom.eff(f0)
            if a and b and (best is None or b[1] - a[1] > best[0]):
                best = (b[1] - a[1], f0, a, b)
        if best is None:
            return None
        return dict(t=float(mm.group(1).replace(",", ".")), k8=c.kband(*BANDS[0][1:])[0], k3=c.kband(*BANDS[1][1:])[0],
                    f=best[1], eff=best[2], eff_nom=best[3])
    return None


def yield_info(tag, path=None):
    """Доля годных по json суперпозиции: None, если файла нет. rows по σ подтрава: no (без подстройки, наименьшая из
    моделей подтрава), trim (с платой под подрезку и подрезкой, наименьшая из двух оценок), spread (разброс моделей),
    lo/hi (брак у нижнего и верхнего края B3 по той же модели), only (годных при одном факторе); transferred: отклонения,
    перенесённые с предыдущей точки ([(ключ, 0 минус / 1 плюс)])."""
    src = sources(tag)
    p = Path(path) if path else (Path(src["yield"]) if src.get("yield") else None)
    if p is None or not p.exists():
        return None
    R = json.loads(p.read_text(encoding="utf-8"))
    rows = []
    for k, row in R.items():
        try:
            sig = float(k)
        except ValueError:
            continue
        ms = [m for m in MODELS if m in row]
        if not ms:
            continue
        mw = min(ms, key=lambda m: row[m]["y15"])
        tr = [row[q][0] for q in ("trim_model", "trim_fd") if q in row]
        rows.append(dict(sig=sig, no=row[mw]["y15"], no_hi=max(row[m]["y15"] for m in ms),
                         spread=max(row[m]["y15"] for m in ms) - row[mw]["y15"], models=ms,
                         lo=row[mw].get("fail_lo"), hi=row[mw].get("fail_hi"), b8=row[mw].get("b8"),
                         trim=min(tr) if tr else None, trim_hi=max(tr) if tr else None, only=row.get("only") or {}))
    rows.sort(key=lambda r: r["sig"])
    own = tag.split("_")[0]
    trans = [(k, i) for k, v in (R.get("src") or {}).items() for i, s_ in enumerate(v) if s_ != own]
    return dict(path=p, rows=rows, transferred=trans, et_own=R.get("et_src") == own, tr=bool(R.get("tr")),
                nom=src.get("yield_nom"), sig=dict(R.get("sig") or {}))


def transferred_names(Y, stands=False):
    names = SRC_NAMES_FS if stands else SRC_NAMES
    return [names[k][i] for k, i in (Y or {}).get("transferred", []) if k in names]


def estat_cap(tag, r0, r1):
    """Изменение ёмкости перемычки от кольца r0 к кольцу r1 при том же зазоре по таблице электростатики, доля, или
    None."""
    p = sources(tag).get("estat")
    try:
        T = json.loads(Path(p).read_text(encoding="utf-8"))
        rj, cj = np.asarray(T["RJ"], float), np.asarray(T["CJ"], float)
        if not (rj.min() - 1e-9 <= min(r0, r1) and max(r0, r1) <= rj.max() + 1e-9):
            return None
        return float(np.interp(r1, rj, cj) / np.interp(r0, rj, cj) - 1.0)
    except Exception:                                  # noqa: BLE001
        return None


def trim_tags(tag):
    """Расчёты платы под подрезку для тега пакета: runs\\<тег>_trim и runs\\<тег>_trim_cut, у тега частотного
    решателя <основа>_fd (pkg\\fd2runs.py) также runs\\<основа>_trim и runs\\<основа>_trim_cut. Берутся, только если в
    params.desc расчёта стоит тег пакета и слово «подрезк». -> (тег до подрезки или None, тег после подрезки или None)."""
    base = tag[:-3] if tag.endswith("_fd") else tag

    def ok(t):
        if not have(t):
            return False
        try:
            d = str((json.load(open(RUNS / t / "metrics.json", encoding="utf-8")).get("params") or {}).get("desc", ""))
        except Exception:                              # noqa: BLE001
            return False
        return re.search(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(tag), d) is not None and "подрезк" in d
    for b in dict.fromkeys((tag, base)):
        if ok(b + "_trim"):
            return b + "_trim", (b + "_trim_cut") if ok(b + "_trim_cut") else None
    return None, None


def trim_info(tag, yield_path=None):
    """Плата шляпы под подрезку: None, если нет её расчёта (trim_tags). Числа только из файлов (см. заголовок)."""
    tt, tc = trim_tags(tag)
    if tt is None:
        return None
    nom, tr = Calc(tag), Calc(tt)
    cut = Calc(tc) if tc else None
    rn, rt = rings(nom.P), rings(tr.P)
    if not rn or len(rn) != len(rt) or any(a["rw"] is None or b["rw"] is None for a, b in zip(rn, rt)):
        raise ValueError("кольца перемычек номинала и платы под подрезку не сопоставляются")
    src = sources(tag)
    proc = dict(src.get("proc") or {})
    T = dict(nom=nom.summary(), trim=tr.summary(), cut=cut.summary() if cut else None, rn=rn, rt=rt,
             dr=rt[0]["r"] - rn[0]["r"], gap=rt[0]["rw"] - rt[0]["r"], gap_nom=rn[0]["rw"] - rn[0]["r"],
             cap=estat_cap(tag, rn[0]["r"], rt[0]["r"]), notches=notches(cut.P) if cut else {},
             proc=proc, Y=yield_info(tag, yield_path), n_disk_pins=0, tags=(tag, tt, tc if cut else None))
    T["n_disk_pins"] = sum(1 for q in nom.P.get("pins") or [] if abs(float(q.get("h1", 0))) > 0.02)
    # размер и места выемок порядка подрезки: из trim_sources.json (proc), а если их там нет, из расчёта с выемками
    # (размер и места тех выемок, что посчитаны; оценки по электростатике тогда нет и тексты её не упоминают)
    T["pr"] = dict(proc)
    T["pr_src"] = "proc" if all(k in proc for k in ("notch_l", "notch_d")) else None
    if T["pr_src"] is None and cut and T["notches"]:
        rr_ = rings(cut.P)                               # справа налево: первое кольцо правое (x > 0)
        ns_ = T["notches"].get(rr_[0]["g"]) if rr_ else None
        ns_ = ns_ or list(T["notches"].values())[0]
        T["pr"].update(notch_l=ns_[0]["L"], notch_d=ns_[0]["D"], order=[int(round(q["ang"])) % 360 for q in ns_])
        T["pr_src"] = "cut"
    # сдвиг нижнего минимума K_стU в B3 одной выемкой расчёта с выемками и выемкой порядка подрезки
    if cut and T["notches"]:
        ns = list(T["notches"].values())
        n1 = len(ns[0])
        T["cut_n"] = n1
        T["cut_L"], T["cut_D"] = ns[0][0]["L"], ns[0][0]["D"]
        T["cut_same"] = all(len(v) == n1 and all(abs(q["L"] - ns[0][0]["L"]) < 1e-6 and abs(q["D"] - ns[0][0]["D"]) < 1e-6
                                                 for q in v) for v in ns)
        m0, m1 = T["trim"]["mins3"], T["cut"]["mins3"]
        if m0 and m1:
            T["df_cut"] = (m1[0][0] - m0[0][0]) * 1000.0 / n1          # МГц на одну выемку расчёта
            if proc.get("c_notch_pct") and proc.get("c_cut_estat_pct"):
                T["df_notch"] = T["df_cut"] * float(proc["c_notch_pct"]) / float(proc["c_cut_estat_pct"])
    return T


# ============================================================================ тексты (общие для паспорта и README)
def yield_phrase(Y, trim=True):
    """«без подстройки около 33 % при σ подтрава 0,0125 мм и около 19 % при 0,025 мм, с платой шляпы под подрезку и
    подрезкой около 87 % и 61 %»."""
    if not Y or not Y["rows"]:
        return None
    r = Y["rows"]
    s = "без подстройки " + " и ".join("около %s %% %s" % (pct(q["no"]), ("при σ подтрава %s мм" % ng(q["sig"], 4))
                                                         if i == 0 else "при %s мм" % ng(q["sig"], 4))
                                       for i, q in enumerate(r))
    if trim and all(q["trim"] is not None for q in r):
        s += ", с платой шляпы под подрезку и подрезкой " + " и ".join("около %s %%" % pct(q["trim"]) if i == 0 else
                                                                       "%s %%" % pct(q["trim"]) for i, q in enumerate(r))
    return s


def notch_txt(L, D):
    return "%s x %s мм" % (ng(L, 2), ng(D, 2))


def steps(T, ref, hat_pos=2, gap_tol=0.03, cu_tol=0.03, stands=False):
    """Порядок подрезки платы шляпы под подрезку (пункты без номеров). ref: ссылки на разделы паспорта
    (vk входной контроль, sb сборка, meas измерение K_стU, fix поиск причин, fig рисунок). stands: исполнение на
    покупных стойках (стойки диска привёрнуты к плате диска и снимаются вместе с ней)."""
    pr = T.get("pr") or T["proc"]
    rt, nm = T["rt"][0], T["nom"]
    L, D, D2 = float(pr.get("notch_l", 1.0)), float(pr.get("notch_d", 0.1)), float(pr.get("notch_d_max", 0.2))
    nplaces = len(pr.get("order") or [])
    from_cut = T.get("pr_src") == "cut"                  # размер и места выемок из расчёта с выемками
    a3, b3 = BANDS[1][1], BANDS[1][2]
    span = pr.get("meas_ghz")
    s = []
    s.append("Входной контроль как у платы шляпы основного комплекта (%s), но диаметр колец перемычек ⌀%s±%s мм в окнах "
             "⌀%s, кольцевые зазоры %s±%s мм. Замеры записать. Собрать антенну с этой платой вместо платы шляпы поз. %d "
             "(%s)." % (ref["vk"], ng(2 * rt["r"]), ng(cu_tol), ng(2 * rt["rw"]), ng(rt["rw"] - rt["r"]), ng(gap_tol),
                        hat_pos, ref["sb"]))
    s.append("Измерить K_стU в B8 и %s на эталонном ящике (%s). Записать K_стU на %s, %s и %s МГц и частоту нижнего "
             "минимума K_стU в B3." % (("в диапазоне %s-%s ГГц" % (nf(span[0], 1), nf(span[1], 1))) if span else "в B3",
                                      ref["meas"], mhz(a3), mhz(0.5 * (a3 + b3)), mhz(b3)))
    s.append("K_стU не больше %s во всей полосе B3 (%s-%s МГц) и в B8. Подрезка не нужна, антенна годна." % (
        nf(KLIM, 1), mhz(a3), mhz(b3)))
    s.append("На нижнем краю B3 (%s МГц) K_стU больше %s. Плата не годится: ёмкость перемычек уже мала, подрезка её "
             "только уменьшает и уводит B3 ещё выше. Нужна плата шляпы с меньшим подтравом, сообщить разработчику с "
             "замерами колец." % (mhz(a3), nf(KLIM, 1)))
    s.append(("K_стU больше %s в середине или у верхнего края B3, а на %s МГц не больше %s. Подрезать кольца. Кольца "
              "перемычек закрыты платой диска, поэтому плату диска снять: отпаять сверху %d %s диска и штырь питания, "
              + ("стойки диска снимаются вместе с платой диска (они привёрнуты к ней). " if stands else
                 "втулки диска остаются на штырях. ") +
              "Сделать по одной выемке %s (%s мм вдоль кромки, %s мм вглубь кольца по "
              "всей длине) на наружной кромке каждого кольца перемычки, на обоих кольцах одинаково, места и порядок по "
              "рисунку %s. Резать скальпелем под микроскопом, медь в выемке снять до FR4. В кольцевом зазоре не должно "
              "остаться меди и стружки, кромку окна в меди шляпы и пайку перемычки не трогать. Отмыть спиртом, "
              "поставить плату диска, паять, измерить K_стU в B3.") % (
                 nf(KLIM, 1), mhz(a3), nf(KLIM, 1), T["n_disk_pins"], plural(T["n_disk_pins"], "штырь", "штыря",
                                                                             "штырей"),
                 notch_txt(L, D), ng(L, 2), ng(D, 2), ref["fig"]))
    s.append("Повторять предыдущий пункт по одной выемке на кольцо и измерять K_стU в B3 после каждого шага, пока K_стU "
             "не станет не больше %s во всей B3. Если после выемки K_стU на %s МГц стал больше %s (вышел нижний край "
             "B3), плата не годится, снятую медь не восстановить." % (nf(KLIM, 1), mhz(a3), nf(KLIM, 1)))
    if from_cut and T.get("cut"):                        # без оценки по электростатике: только расчёт с выемками
        n_ = T.get("cut_n", nplaces)
        s.append("По расчёту с выемками %s %s %s на каждом кольце (места 1-%d по рисунку) снижают K_стU этой платы в B3 "
                 "с %s до %s (у основной платы %s)%s. Действие одной выемки по электростатике не оценивалось, больше "
                 "%s %s на кольце расчётом не проверялось, поэтому после каждой выемки измерять K_стU." % (
                     {1: "одна", 2: "две", 3: "три", 4: "четыре"}.get(n_, str(n_)),
                     plural(n_, "выемка", "выемки", "выемок"), notch_txt(L, D), n_, nf(T["trim"]["k3"]),
                     nf(T["cut"]["k3"]), nf(nm["k3"]),
                     (", нижний минимум K_стU в B3 поднимается примерно на %d МГц на выемку" % round(T["df_cut"]))
                     if T.get("df_cut") else "", {1: "одной", 2: "двух", 3: "трёх", 4: "четырёх"}.get(n_, str(n_)),
                     plural(n_, "выемки", "выемок", "выемок")))
    if T.get("df_notch") and nm["mins3"] and T["trim"]["mins3"]:
        dfn = round(T["df_notch"], 2)                    # без хвоста округления (6,0000000000000045 -> 6, не «6-7»)
        lo_, hi_ = int(math.floor(dfn)), int(math.ceil(dfn))
        f_nom, f_tr = 1000 * nm["mins3"][0][0], 1000 * T["trim"]["mins3"][0][0]
        n_to = (f_nom - f_tr) / dfn
        s.append("По оценке выемка %s снимает около %s %% ёмкости перемычки и поднимает нижний минимум K_стU в B3 "
                 "примерно на %s МГц. До номинала нужно около %d выемок на каждом кольце (у основной платы нижний "
                 "минимум на %d МГц, у этой платы до подрезки по расчёту на %d МГц). Чтобы реже снимать плату диска, "
                 "число выемок на первый раз можно оценить как (%d - f) / %d, где f частота нижнего минимума в МГц, и "
                 "сделать на одну-две выемки меньше оценки.%s" % (
                     notch_txt(L, D), ng(pr.get("c_notch_pct", 1.0), 1), ("%d-%d" % (lo_, hi_)) if lo_ != hi_ else
                     "%d" % lo_, round(n_to), round(f_nom), round(f_tr), round(f_nom), hi_,
                     (" Если %d мест на кольце не хватило, выемки углублять в том же порядке до %s мм (около %s %% "
                      "ёмкости каждая)." % (nplaces, ng(D2, 2), ng(pr.get("c_deep_pct", 0.7), 1))) if nplaces else ""))
    s.append("Если K_стU выше %s в B8, подрезка не поможет, причину искать по %s." % (nf(KLIM, 1), ref["fix"]))
    s.append("Для каждой антенны записать замеры колец, число выемок на кольцо и K_стU после каждого шага. По этим "
             "данным уточняются действие выемки и запас кольца для серии.")
    return s


def origin_txt(T):
    """Откуда числа подрезки (одна фраза-абзац)."""
    pr, c = T.get("pr") or T["proc"], T.get("cut")
    if not c:
        if T.get("pr_src") is None and not T["proc"]:
            return ("Размер выемки и её действие не заданы: нет ни расчёта с выемками, ни оценки по электростатике. "
                    "На изделиях подрезка не проверялась.")
        return ("Действие выемки оценено по электростатике, расчётом с выемками подрезка не проверялась. На изделиях "
                "подрезка не проверялась.")
    L, D = float(pr.get("notch_l", 1.0)), float(pr.get("notch_d", 0.1))
    s = ("%s Подрезка проверена расчётом частотным решателем с %s "
         "прямоугольными выемками %s на наружной кромке каждого кольца: K_стU B8 %s, B3 %s против %s и %s у основной "
         "платы" % (("Размер и места выемок взяты из этого расчёта, оценки действия выемки по электростатике для этого "
                     "исполнения нет.") if T.get("pr_src") == "cut" else
                    "Действие выемки %s оценено по электростатике." % notch_txt(L, D),
                    {1: "одной", 2: "двумя", 3: "тремя", 4: "четырьмя"}.get(T.get("cut_n", 0), str(T.get("cut_n", 0))),
                    notch_txt(T.get("cut_L", 0), T.get("cut_D", 0)), nf(c["k8"]), nf(c["k3"]), nf(T["nom"]["k8"]),
                    nf(T["nom"]["k3"])))
    if T.get("df_cut"):
        s += (", нижний минимум K_стU в B3 поднялся с %d до %d МГц (около %d МГц на выемку)" % (
            round(1000 * T["trim"]["mins3"][0][0]), round(1000 * c["mins3"][0][0]), round(T["df_cut"])))
    fd_, es_ = pr.get("c_cut_fd_pct"), pr.get("c_cut_estat_pct")
    if fd_ and es_:
        s += (". Одна такая выемка сняла около %s %% ёмкости перемычки, немного меньше оценки по электростатике "
              "(%s %%), поэтому подрезать по одному шагу с измерением" % (
                  "-".join(ng(v, 1) for v in fd_) if isinstance(fd_, list) else ng(fd_, 1), ng(es_, 1)))
    return s + ". Расчёт без кабеля, обтекателя, маски и лака, на изделиях подрезка не проверялась."
