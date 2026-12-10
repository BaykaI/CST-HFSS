# -*- coding: utf-8 -*-
"""Финалист FZ_c18 на покупных деталях (приставка FS_): зазоры между платами равны стандартным длинам покупных
шестигранных стоек М3 мама-мама из полиамида ПА66 (нижний зазор 14,0, верхний 5,0), стойки по углам плат на винтах М3.
Нетиповые зазоры финалиста 13,732 / 5,069 здесь не строятся ни в каком виде (make это проверяет).

Варианты в fs_vars.json (тег -> base, gap1, gap2, dg1, dg2, stands, nylon, desc). Словарь P строит fz.make
(fdretune\\fz.py, не правится) для финалиста base с приращениями зазоров dg1, dg2. В генераторе S1 (s1gen.levels)
это ПРИРАЩЕНИЯ к g1 и g2: hb = TCU + g1 + dg1, b3 = h_hat + TCU + g2 + dg2 (TCU = 0,035 в генераторе, медь модели
t_cu = 0,018). Зазор считается от верха меди до низа платы над ней: gap1 = hb - t_cu, gap2 = b3 - h_hat - t_cu.
Штыри шляпы, перемычки, штыри диска и штырь питания меняют длину сами, их высоты генератор берёт из уровней.
Затем постобработка P (fz.make её не знает):
  уровень шляпы: 4 стойки (правильная шестигранная призма под ключ s, две грани параллельны оси x) от верха меди
    нижней платы до низа платы шляпы точно встык, головки винтов (цилиндр) на меди шляпы, отверстия под винт в меди
    шляпы (вырезы cut=1 в группе hat);
  уровень диска: 4 стойки от верха меди шляпы до низа платы диска, головки винтов на верхней стороне платы диска
    (меди там нет);
  стойки и головки - slabs со своими eps/tand (полиамид), стержень винта в плате не моделируется (FR4 остаётся).

  python -B fs.py show ТЕГ                 словарь P (печать)
  python -B fs.py check [ТЕГ ...]          проверки без CST: зазоры, стойки встык, пересечения тел, зеркальность,
                                           отличия P от финалиста
  python -B fs.py heights [ТЕГ ...]        таблица высот z над гранью куба (финалист для сравнения)
  python -B fs.py build ТЕГ [ТЕГ ...] [--force]
                                           сборка без расчёта своим CST как fz.build (P["dry"] = 1, claims\\<тег>,
                                           P_<тег>.json, журнал_FS.log), затем проверка пересечений тел в CST на копии
                                           проекта; свой CST закрывается по своему PID
  python -B fs.py icheck ТЕГ [ТЕГ ...]     только проверка пересечений тел в CST на копии runs\\<тег> (свой CST)
  python -B fs.py fig                      рисунок стойки_схема.png
  python -B fs.py figp ТЕГ [файл.png] ["заголовок"]
                                           рисунок плат любого варианта на стойках по его словарю P (вид сверху на
                                           обе платы, центр плат увеличенно, разрез по диагонали), все числа из P
  python -B fs.py chainargs [ТЕГ ...]      аргументы для fz.py chain (ключи FD финалиста и --ff 1) и их проверка
  python -B fs.py rules ТЕГ [ТЕГ ...]      только правила геометрии серии (стойки, штыри, f1gen.rules), без CST
  python -B fs.py note ТЕГ [ТЕГ ...]       строка "FS-перенастройка: ..." в журнал_FS.log по fdcheck\\<тег>_fd
  python -B fs.py addvar ТЕГ p8,r_d,r_i,r_jr,rp3,g2 сухой|обычный|влажный "что менялось" [--force]
                                           новый вариант на стойках в fs_vars.json (проверки до записи)

Допуски итога (29.11, вечер): вариант с ключом "tol_of" (тег итога) строится тем же кодом, что итог (его p, стойки,
полиамид, зазоры 14,0 / 5,0), плюс отклонение "dev": ключи fz.make etch, eps, t_b, air, notch (передаются в fz.make как
есть), dL1 и dL2 (стойка шляпы или диска длиннее на dL: зазор над медью больше на dL, тело стойки L + dL, покупная длина
L остаётся 14,0 / 5,0, это разброс, а не размер конструкции), dr_jr (кольцо перемычки больше по радиусу, окно с ним,
плата под подрезку). check такого варианта сверяет его с итогом: высоты всех уровней по ожидаемым сдвигам, отличия
словаря P только в том, что даёт отклонение, пары пересечений тел те же.
  python -B fs.py tolvars ТЕГ_ИТОГА [--force]  варианты допусков и подрезки к итогу в fs_vars.json (TOLS_FS, TRIM_FS)
  python -B fs.py tnote ТЕГ [ТЕГ ...]       строка "FS-допуски: ..." в журнал_FS.log по fdcheck\\<тег>_fd
  python -B fs.py tconv ТЕГ [ТЕГ ...] [--force]  перевод fdcheck\\<тег>_fd в runs (тег пакета и описание из "pkg"
                                           варианта, как у допусков прежнего финалиста), строка в журнал_FS.log

Перенастройка меди под стойки (29.11): в варианте необязательный ключ "p" (6 чисел p8, r_d, r_i, r_jr, rp3, g2)
заменяет p базы, g2 менять нельзя (зазоры держат dg1, dg2). Положение стоек диска "xy": "auto" ставит их центр в
(+-c; +-c), c = (полуразмер платы диска) - 3,28; полуразмер платы диска у генератора S1 равен r_d + 2,0, поэтому
c = r_d - 1,28. Числом xy задавать можно, но оно должно совпасть с этим правилом. Правила серии (fs_rules)
проверяются до сборки: стойки шляпы в (+-46; +-46); шестигранник стойки диска (описанный радиус s/корень(3)) не ближе
1,75 к оси штыря шляпы, то есть (c - p8)*корень(2) >= 4,93; стойка диска не ближе 4 мм к кромке медного диска и не
выходит за плату диска; штырь шляпы (его край) не ближе 1,5 мм к кромке диска в плане; f1gen.rules(p) без нарушений.
"""
import copy
import ctypes
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
OUT = ROOT / "fdretune"
VARS_F = OUT / "fs_vars.json"
JL = OUT / "журнал_FS.log"
ICHK = OUT / "_icheck"
FIG = OUT / "стойки_схема.png"
sys.path.insert(0, str(OUT))
import fz  # noqa: E402  (fz добавляет пути генераторов F1, S1, устойчивость и cubelib)
import cubelib as L  # noqa: E402

fz.JL = JL                 # своя серия пишет в свой журнал (функция log из fz.py, сам fz.py не меняется)
log = fz.log
TAGS = ["FS_g", "FS_gsd", "FS_gsw"]
BASE_TAG = "FZ_c18"
SIGNS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
EPS = 1e-6
ROLE_RU = {"st_hat": "стойки уровня шляпы", "head_hat": "головки винтов уровня шляпы",
           "st_disk": "стойки уровня диска", "head_disk": "головки винтов уровня диска",
           "hole_hat": "отверстия под винт в меди шляпы"}
HAT_XY = 46.0         # стойки шляпы по углам платы шляпы (не меняются)
DISK_EDGE = 3.28      # центр стойки диска от края платы диска по x и по y: c = полуразмер платы диска - 3,28
RULE_CP8 = 4.93       # (c - p8)*корень(2) >= 4,93: описанный радиус 3,175 + 1,75 до оси штыря шляпы (место под галтель)
DISK_CLR = 4.0        # стойка диска не ближе 4 мм к кромке медного диска
HATPIN_DISK = 1.5     # край штыря шляпы не ближе 1,5 мм к кромке диска в плане
NAMES = ["p8", "r_d", "r_i", "r_jr", "rp3", "g2"]


def fmt(v, nd=3):
    return "-" if v is None else ("%.*f" % (nd, float(v))).replace(".", ",")


def load_vars():
    return json.load(open(VARS_F, encoding="utf-8"))


# ------------------------------------------------------------------ словарь P
def parts(P):
    """Плата шляпы, плата диска (первые две плиты), медь шляпы и диск (первые тела групп hat и disk)."""
    hs, ds = P["slabs"][0], P["slabs"][1]
    if abs(hs["rect"][1] - P["_geo"]["L2"] / 2) > EPS or abs(ds["rect"][1] - (P["_geo"]["r_d"] + 2.0)) > EPS:
        raise ValueError("порядок плит не тот: ожидались плата шляпы и плата диска")
    hat = [s for s in P["sheets"] if s.get("g") == "hat" and not s.get("cut")][0]
    disk = [s for s in P["sheets"] if s.get("g") == "disk" and not s.get("cut")][0]
    return hs, ds, hat, disk


def gaps(P):
    """Зазоры от верха меди до низа платы над ней: нижний (медь земли - плата шляпы), верхний (медь шляпы - плата диска)."""
    hs, ds, hat, disk = parts(P)
    t = float(P["t_cu"])
    return round(hs["h"] - t, 6), round(ds["h"] - hat["h"] - t, 6)


def hexagon(cx, cy, s):
    """Правильный шестиугольник под ключ s с центром (cx, cy): вершины на прямой y = cy, две грани параллельны оси x."""
    R = s / math.sqrt(3.0)
    return [[round(cx + R * math.cos(math.pi * k / 3.0), 6), round(cy + R * math.sin(math.pi * k / 3.0), 6)]
            for k in range(6)]


def add_stands(P, st, ny):
    hs, ds, hat, disk = parts(P)
    t = float(P["t_cu"])
    e, tg = float(ny["eps"]), float(ny["tand"])
    lv = {"hat": dict(z1=t, z2=hs["h"], zh=hat["h"] + t, name="шляпы"),           # на меди земли, под платой шляпы
          "disk": dict(z1=hat["h"] + t, z2=ds["h"], zh=ds["h"] + ds["t"], name="диска")}  # на меди шляпы, под платой диска
    for k in ("hat", "disk"):
        c, z = st[k], lv[k]
        ls = round(z["z2"] - z["z1"], 6)
        dl = float(c.get("dL", 0.0))             # допуск: стойка длиннее покупной длины L на dL (только в вариантах tol_of)
        if abs(ls - float(c["L"]) - dl) > EPS:
            raise ValueError("уровень %s: зазор %.4f не равен длине покупной стойки %.1f%s" % (
                z["name"], ls, c["L"], (" с отклонением %+.3f" % dl) if dl else ""))
        pts = [(sx * float(c["xy"]), sy * float(c["xy"])) for sx, sy in SIGNS]
        for x, y in pts:
            P["slabs"].append(dict(poly=hexagon(x, y, float(c["s"])), h=round(z["z1"], 6), t=ls, eps=e, tand=tg,
                                   role="st_" + k))
        for x, y in pts:
            P["slabs"].append(dict(circ=[x, y, round(float(c["head_d"]) / 2, 6)], h=round(z["zh"], 6),
                                   t=float(c["head_h"]), eps=e, tand=tg, role="head_" + k))
        if float(c.get("hole_d") or 0) > 0:
            if k != "hat":
                raise ValueError("отверстие под винт предусмотрено только в меди шляпы")
            for x, y in pts:
                P["sheets"].append(dict(circ=[x, y, round(float(c["hole_d"]) / 2, 6)], g="hat", cut=1, role="hole_hat"))
    return P


def p_of(v, b):
    """Размеры p варианта: ключ "p" (6 чисел) заменяет p базы, g2 должен остаться как у базы."""
    if v.get("p") is None:
        return [round(float(x), 4) for x in b["p"]]
    p = [round(float(x), 4) for x in v["p"]]
    if len(p) != 6:
        raise ValueError("p: нужно 6 чисел %s, а дано %d" % (NAMES, len(p)))
    if abs(p[5] - float(b["p"][5])) > 1e-9:
        raise ValueError("g2 менять нельзя: %s вместо %s (зазоры держат dg1, dg2)" % (p[5], b["p"][5]))
    return p


def stands_for(P, st0):
    """Стойки варианта: "auto" у стоек диска -> c = полуразмер платы диска - 3,28; число проверяется по этому правилу,
    стойки шляпы только в (+-46; +-46)."""
    st = copy.deepcopy(st0)
    hs, ds, hat, disk = parts(P)
    c = round(float(ds["rect"][1]) - DISK_EDGE, 6)
    if st["disk"].get("xy") in (None, "auto"):
        st["disk"]["xy"] = c
    elif abs(float(st["disk"]["xy"]) - c) > EPS:
        raise ValueError("стойки диска в %.4f, а по правилу (полуразмер платы диска %.4f - 3,28) нужно %.4f" % (
            float(st["disk"]["xy"]), float(ds["rect"][1]), c))
    if abs(float(st["hat"]["xy"]) - HAT_XY) > EPS:
        raise ValueError("стойки шляпы должны стоять в (+-46; +-46), а заданы в %.4f" % float(st["hat"]["xy"]))
    return st


TOL_FZ = ("etch", "eps", "t_b", "air", "notch")      # отклонения, которые понимает fz.make (передаются как есть)
TOL_DEV = TOL_FZ + ("dL1", "dL2", "dr_jr")            # + стойка шляпы / диска длиннее на dL, кольцо перемычки больше
STD_L = {"hat": 14.0, "disk": 5.0}                    # покупные длины стоек


def resolve_var(V, tag):
    """Вариант fs_vars.json; у варианта-допуска ("tol_of") все размеры, стойки, полиамид и зазоры берутся у итога, свои
    у него только dev (отклонение), desc, what, tol, pkg."""
    v = V[tag]
    if not v.get("tol_of"):
        if v.get("dev"):
            raise ValueError("%s: отклонение dev задаётся только у варианта-допуска с tol_of" % tag)
        return v
    n = V[v["tol_of"]]
    if n.get("tol_of"):
        raise ValueError("%s: допуск от допуска %s не строится" % (tag, v["tol_of"]))
    own = {"tol_of", "dev", "desc", "what", "tol", "pkg"}
    extra = sorted(k for k in v if k not in own)
    if extra:
        raise ValueError("%s: у варианта-допуска лишние ключи %s (размеры, стойки и зазоры берутся у %s)" % (
            tag, extra, v["tol_of"]))
    dev = copy.deepcopy(v.get("dev") or {})
    unk = sorted(k for k in dev if k not in TOL_DEV)
    if unk:
        raise ValueError("%s: неизвестные отклонения %s (можно %s)" % (tag, unk, ", ".join(TOL_DEV)))
    w = copy.deepcopy(n)
    for k in ("desc", "what", "tol", "pkg"):
        if k in v:
            w[k] = copy.deepcopy(v[k])
    w["tol_of"], w["dev"] = v["tol_of"], dev
    return w


def make(tag, V=None):
    V = V or load_vars()
    v = resolve_var(V, tag)
    dev = v.get("dev") or {}
    F = json.load(open(fz.VARS_F, encoding="utf-8"))
    b = copy.deepcopy(F[v["base"]])
    for k in ("dg1", "dg2", "etch", "notch", "t_b"):
        if b.get(k):
            raise ValueError("у %s уже задан %s, приращения зазоров сложатся" % (v["base"], k))
    b["p"] = p_of(v, b)
    if dev.get("dr_jr"):                       # плата под подрезку: кольцо перемычки больше, окно идёт с ним (f1gen)
        b["p"][3] = round(b["p"][3] + float(dev["dr_jr"]), 4)
    for k in TOL_FZ:
        if k in dev:
            b[k] = copy.deepcopy(dev[k])
    dL1, dL2 = float(dev.get("dL1", 0.0)), float(dev.get("dL2", 0.0))
    if v.get("tol_of") and (abs(float(v["gap1"]) - STD_L["hat"]) > EPS or abs(float(v["gap2"]) - STD_L["disk"]) > EPS):
        raise ValueError("итог %s не на стандартных зазорах 14,0 / 5,0" % v["tol_of"])
    g10, g20 = gaps(fz.make(v["base"], {v["base"]: copy.deepcopy(b)}))
    t1, t2 = float(v["gap1"]) + dL1, float(v["gap2"]) + dL2
    dg1, dg2 = round(t1 - g10, 4), round(t2 - g20, 4)
    for k, d, dl in (("dg1", dg1, dL1), ("dg2", dg2, dL2)):
        if k in v and abs(float(v[k]) + dl - d) > 1e-9:
            raise ValueError("%s в fs_vars.json %.4f, а для зазоров %.1f / %.1f%s нужно %.4f" % (
                k, v[k], v["gap1"], v["gap2"], (" с отклонением длины стойки %+.3f" % dl) if dl else "", d - dl))
    b.update(desc=v["desc"], dg1=dg1, dg2=dg2)
    P = fz.make(tag, {tag: b})
    g1, g2 = gaps(P)
    if abs(g1 - t1) > EPS or abs(g2 - t2) > EPS:
        raise ValueError("зазоры %.4f / %.4f вместо %.3f / %.3f" % (g1, g2, t1, t2))
    for g, std, dl in ((g1, 14.0, dL1), (g2, 5.0, dL2)):
        if abs(g - std - dl) > EPS:
            raise ValueError("зазор %.4f не равен стандартной длине стойки %.1f%s" % (
                g, std, (" с отклонением %+.3f" % dl) if dl else ""))
    st = None
    if v.get("stands"):
        st = stands_for(P, v["stands"])
        for k, dl in (("hat", dL1), ("disk", dL2)):
            if abs(float(st[k]["L"]) - STD_L[k]) > EPS:
                raise ValueError("стойка %s: покупная длина %s, а не %s" % (k, st[k]["L"], STD_L[k]))
            if dl:
                st[k]["dL"] = round(dl, 4)
        add_stands(P, st, v["nylon"])
    elif dL1 or dL2:
        raise ValueError("отклонение длины стоек у варианта без стоек")
    P["_fs"] = dict(base=v["base"], gap1=g1, gap2=g2, gap1_base=g10, gap2_base=g20, dg1=dg1, dg2=dg2,
                    stands=st, nylon=copy.deepcopy(v.get("nylon")), p=list(b["p"]),
                    p_base=[round(float(x), 4) for x in F[v["base"]]["p"]])
    if v.get("tol_of"):
        P["_fs"].update(tol_of=v["tol_of"], dev=copy.deepcopy(dev), tol=v.get("tol", ""))
    P["x_tol"] = tag
    P["dry"] = 1
    return P


def make_base(p=None):
    """Финалист FZ_c18 (без стоек, его зазоры), при p - с этими размерами меди (для сравнения словарей)."""
    if p is None:
        return fz.make(BASE_TAG)
    F = json.load(open(fz.VARS_F, encoding="utf-8"))
    b = copy.deepcopy(F[BASE_TAG])
    b["p"] = [round(float(x), 4) for x in p]
    return fz.make(BASE_TAG, {BASE_TAG: b})


def fs_rules(P):
    """Правила серии для меди и отверстий при покупных стойках (до сборки). Возвращает (строки, нарушения)."""
    import f1gen
    geo, p = P["_geo"], list(P["x_p"])
    q = math.sqrt(2.0)
    msgs, bad = [], []
    r = f1gen.rules(p)
    msgs.append("f1gen.rules: %s" % ("без нарушений" if not r else "; ".join(r)))
    bad += ["f1gen.rules: %s" % x for x in r]
    hs, ds, hat, disk = parts(P)
    half = float(ds["rect"][1])
    p8, r_d, r8 = float(geo["p8"]), float(geo["r_d"]), float(geo["d8p"]) / 2
    d_pd = abs(p8 * q - r_d) - r8
    msgs.append("край штыря шляпы до кромки диска в плане %s (не меньше %s)" % (fmt(d_pd), fmt(HATPIN_DISK, 1)))
    if d_pd < HATPIN_DISK - 1e-9:
        bad.append("штырь шляпы ближе %s мм к кромке диска (%s)" % (fmt(HATPIN_DISK, 1), fmt(d_pd)))
    st = (P.get("_fs") or {}).get("stands")
    if st:
        ch = float(st["hat"]["xy"])
        if abs(ch - HAT_XY) > EPS:
            bad.append("стойки шляпы не в (+-46; +-46): %s" % fmt(ch))
        c = float(st["disk"]["xy"])
        c_rule = round(half - DISK_EDGE, 6)
        if abs(c - c_rule) > EPS:
            bad.append("стойки диска в %s, по правилу %s" % (fmt(c, 4), fmt(c_rule, 4)))
        hx = hexagon(c, c, float(st["disk"]["s"]))
        R = float(st["disk"]["s"]) / math.sqrt(3.0)
        rule = (c - p8) * q
        d_pin = _pdist((p8, p8), hx)
        d_disk = _pdist((0.0, 0.0), hx) - r_d
        out_x = max(max(abs(x) for x, y in hx), max(abs(y) for x, y in hx)) - half
        msgs.append("стойки диска в (+-%s; +-%s): (c - p8)*корень(2) = %s (не меньше %s), шестигранник до оси штыря "
                    "шляпы %s (описанный радиус %s), до кромки диска %s (не меньше %s), до края платы диска %s" % (
                        fmt(c, 3), fmt(c, 3), fmt(rule, 3), fmt(RULE_CP8, 2), fmt(d_pin, 3), fmt(R, 3), fmt(d_disk, 3),
                        fmt(DISK_CLR, 1), fmt(-out_x, 3)))
        if rule < RULE_CP8 - 1e-9:
            bad.append("стойка диска ближе к штырю шляпы: (c - p8)*корень(2) = %s < %s" % (fmt(rule, 3),
                                                                                    fmt(RULE_CP8, 2)))
        if d_disk < DISK_CLR - 1e-9:
            bad.append("стойка диска ближе %s мм к кромке диска (%s)" % (fmt(DISK_CLR, 1), fmt(d_disk, 3)))
        if out_x > EPS:
            bad.append("стойка диска выходит за плату диска на %s" % fmt(out_x, 3))
    return msgs, bad


# ------------------------------------------------------------------ геометрия для проверок
def _poly_of(it):
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        x1, x2, y1, y2 = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
        return ("poly", [(x1, y1), (x2, y1), (x2, y2), (x1, y2)])
    if "circ" in it:
        c = [float(v) for v in it["circ"]]
        if len(c) > 3 and c[3] > 0:
            raise ValueError("кольцо в проверках не поддержано: %s" % it)
        return ("circ", c[0], c[1], c[2])
    if "poly" in it:
        return ("poly", [(float(x), float(y)) for x, y in it["poly"]])
    raise ValueError("форма не поддержана: %s" % it)


def bodies(P):
    """Тела модели как в cubelib.build: (имя тела CST, роль, форма, z1, z2, вырезы листа), z от грани куба."""
    Q = copy.deepcopy(L.DEFAULT)
    Q.update(copy.deepcopy(P))
    zt, t, tov = L.ztop(Q), float(Q["t_cu"]), L.T_OV
    out = []
    if Q["board"]:
        out.append(("board:Sub", "board", _poly_of(L.rect(-Q["Lp"] / 2, Q["Lp"] / 2, -Q["Wp"] / 2, Q["Wp"] / 2)),
                    Q["g_air"], zt, []))
    for comp, items, zr in (("cu", Q["cu"], lambda it: (zt, zt + t)),
                            ("sh", Q["sheets"], lambda it: (zt + float(it.get("h", 0)),
                                                            zt + float(it.get("h", 0)) + float(it.get("t", t))))):
        grp = {}
        for it in items:
            g = L._san(it.get("g", "gnd" if comp == "cu" else "s"))
            grp.setdefault(g, dict(add=[], cut=[]))["cut" if it.get("cut") else "add"].append(it)
        for g, d in grp.items():
            z1, z2 = zr(d["add"][0])
            holes = [_poly_of(c) for c in d["cut"]]
            for k, it in enumerate(d["add"]):
                a1, a2 = zr(it)
                out.append(("%s:%s" % (comp, g), comp, _poly_of(it), a1, a2, holes))
    for k, it in enumerate(Q["slabs"]):
        z1 = zt + float(it["h"])
        out.append(("slab:D%d" % k, it.get("role", "slab"), _poly_of(it), z1, z1 + float(it["t"]), []))
    for k, it in enumerate(Q["pins"]):
        out.append(("pin:Pin%d" % k, "pin", ("circ", float(it["x"]), float(it["y"]), float(it.get("r", 0.5))),
                    zt + float(it.get("h1", 0)), zt + float(it["h2"]) + tov, []))
    if Q["feed"] in ("pin", "coax"):
        out.append(("feed:FeedPin", "feed", ("circ", float(Q["xf"]), float(Q["yf"]), float(Q["r_f"])),
                    zt + t + float(Q["g_port"]), zt + float(Q["hf"]) + tov, []))
    if Q["cube"]:
        A = Q["a_cube"] / 2
        out.append(("cube:Cube", "cube", _poly_of(L.rect(-A, A, -A, A)), -Q["a_cube"], 0.0,
                    [("circ", 0.0, 0.0, Q["d_h"] / 2)] if Q["d_h"] > 0 else []))
    return out


def _seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 < 1e-30 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - u * dx, py - ay - u * dy)


def _inside_poly(p, pts):
    """Точка внутри выпуклого многоугольника (с допуском EPS) или на границе."""
    n = len(pts)
    sgn = 0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if abs(cr) <= EPS * max(1.0, math.hypot(b[0] - a[0], b[1] - a[1])):
            continue
        s = 1 if cr > 0 else -1
        if sgn == 0:
            sgn = s
        elif s != sgn:
            return False
    return True


def _pdist(p, pts):
    """Расстояние от точки до выпуклого многоугольника (0, если внутри)."""
    if _inside_poly(p, pts):
        return 0.0
    return min(_seg_dist(p, pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))


def xy_gap(A, B):
    """Зазор в плане между выпуклыми фигурами (> 0 - не касаются, 0 - касаются, < 0 - перекрываются, глубина)."""
    if A[0] == "circ" and B[0] == "circ":
        return math.hypot(A[1] - B[1], A[2] - B[2]) - A[3] - B[3]
    if A[0] == "circ" or B[0] == "circ":
        C, Pg = (A, B) if A[0] == "circ" else (B, A)
        pts = Pg[1]
        d = _pdist((C[1], C[2]), pts)
        if d > 0:
            return d - C[3]
        return -min(C[3], min(_seg_dist((C[1], C[2]), pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))) + C[3])
    pa, pb = A[1], B[1]                      # два выпуклых многоугольника: разделяющие оси
    sep = -1e30
    for pts in (pa, pb):
        n = len(pts)
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            nx, ny = by - ay, -(bx - ax)
            ln = math.hypot(nx, ny)
            if ln < 1e-12:
                continue
            nx, ny = nx / ln, ny / ln
            qa = [x * nx + y * ny for x, y in pa]
            qb = [x * nx + y * ny for x, y in pb]
            sep = max(sep, min(qb) - max(qa), min(qa) - max(qb))
    if sep >= 0:
        return min(min(_pdist(p, pb) for p in pa), min(_pdist(p, pa) for p in pb))
    return sep


def contains(A, B, tol=EPS):
    """Фигура B целиком внутри выпуклой фигуры A."""
    if A[0] == "circ":
        if B[0] == "circ":
            return math.hypot(A[1] - B[1], A[2] - B[2]) + B[3] <= A[3] + tol
        return all(math.hypot(x - A[1], y - A[2]) <= A[3] + tol for x, y in B[1])
    pts = A[1]
    if B[0] == "circ":
        if not _inside_poly((B[1], B[2]), pts):
            return False
        return min(_seg_dist((B[1], B[2]), pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))) >= B[3] - tol
    return all(_inside_poly(p, pts) for p in B[1])


def overlaps(P):
    """Пары тел с общим объёмом (перекрытие по z и в плане > 1e-6 мм); тело внутри выреза листа не перекрывает лист."""
    bs = bodies(P)
    res = []
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            a, b = bs[i], bs[j]
            if a[0] == b[0]:
                continue                     # куски одного тела (лист из нескольких примитивов одной группы)
            dz = min(a[4], b[4]) - max(a[3], b[3])
            if dz <= EPS:
                continue
            g = xy_gap(a[2], b[2])
            if g >= -EPS:
                continue
            if any(contains(hh, b[2]) for hh in a[5]) or any(contains(hh, a[2]) for hh in b[5]):
                continue
            res.append((a[0], b[0], round(dz, 4), round(-g, 4)))
    return res


def stand_report(P):
    """Для новых тел (стойки, головки): опора снизу и упор сверху (встык), наименьший зазор в плане до чужих тел
    на тех же высотах. Возвращает (строки, ошибки)."""
    bs = bodies(P)
    new = [b for b in bs if b[1] in ROLE_RU]
    rows, bad = [], []
    for b in new:
        sup = [o for o in bs if o is not b and o[1] not in ROLE_RU and abs(o[4] - b[3]) <= EPS and contains(o[2], b[2])
               and not any(xy_gap(hh, b[2]) < -EPS for hh in o[5] if b[1] != "head_hat")]
        top = [o for o in bs if o is not b and o[1] not in ROLE_RU and abs(o[3] - b[4]) <= EPS and contains(o[2], b[2])]
        clr = []
        for o in bs:
            if o is b or o[0] == b[0]:
                continue
            dz = min(o[4], b[4]) - max(o[3], b[3])
            if dz > EPS:
                clr.append((xy_gap(b[2], o[2]), o[0]))
        cmin = min(clr) if clr else (None, "-")
        rows.append((b[0], b[1], b[3], b[4], [o[0] for o in sup], [o[0] for o in top], cmin))
        if not sup:
            bad.append("%s (%s): снизу нет опоры встык целиком" % (b[0], ROLE_RU[b[1]]))
        if b[1].startswith("st_") and not top:
            bad.append("%s (%s): сверху нет упора встык целиком" % (b[0], ROLE_RU[b[1]]))
        if cmin[0] is not None and cmin[0] < -EPS:
            bad.append("%s перекрывается с %s" % (b[0], cmin[1]))
    return rows, bad


def _canon(kind, it, mx=1.0, my=1.0):
    r = lambda v: round(float(v), 5) + 0.0      # noqa: E731  (+0.0 убирает -0.0)
    skip = {"rect", "circ", "poly", "x", "y", "role"}
    if kind == "sheets" and (not it.get("cut") or str(it.get("g", "")).startswith("jr")):
        skip.add("g")                           # кольца jr0 и jr1 (и выемки подрезки на них) зеркальны в разных группах
    extra = tuple(sorted((k, json.dumps(v, sort_keys=True)) for k, v in it.items() if k not in skip))
    if kind == "pins":
        return ("pin", r(mx * it["x"]), r(my * it["y"])) + extra
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        xs, ys = sorted([mx * x1, mx * x2]), sorted([my * y1, my * y2])
        return ("rect", r(xs[0]), r(xs[1]), r(ys[0]), r(ys[1])) + extra
    if "circ" in it:
        c = list(it["circ"])
        return ("circ", r(mx * c[0]), r(my * c[1])) + tuple(r(v) for v in c[2:]) + extra
    if "poly" in it:
        return ("poly", tuple(sorted((r(mx * x), r(my * y)) for x, y in it["poly"]))) + extra
    raise ValueError(it)


def sym_check(P):
    """Зеркальность по x = 0 и y = 0 (четверть модели с плоскостями симметрии верна): список нарушений."""
    bad = []
    for kind in ("cu", "sheets", "slabs", "pins"):
        S = {}
        for it in P[kind]:
            S[_canon(kind, it)] = S.get(_canon(kind, it), 0) + 1
        for it in P[kind]:
            for mx, my in ((-1.0, 1.0), (1.0, -1.0)):
                if _canon(kind, it, mx, my) not in S:
                    bad.append("%s: нет зеркала (%s) для %s" % (kind, "x" if mx < 0 else "y", json.dumps(it)[:120]))
    if abs(float(P.get("xf", 0))) > EPS or abs(float(P.get("yf", 0))) > EPS:
        bad.append("питание не на оси")
    return bad


def flat(o, pre=""):
    if isinstance(o, dict):
        r = {}
        for k, v in o.items():
            r.update(flat(v, "%s.%s" % (pre, k) if pre else str(k)))
        return r
    if isinstance(o, list):
        r = {}
        for i, v in enumerate(o):
            r.update(flat(v, "%s[%d]" % (pre, i)))
        return r
    return {pre: o}


def diff(P0, P):
    """Отличия P от финалиста P0 по классам: z (зазоры и длины вертикальных элементов), new (стойки, головки, вырезы),
    meta (описание, тег, сводка _fs), other (всё прочее, должно быть пусто)."""
    A, B = flat(P0), flat(P)
    n_sl, n_sh = len(P0["slabs"]), len(P0["sheets"])
    out = dict(z=[], new=[], meta=[], other=[])

    def cls(k):
        m = re.match(r"(slabs|sheets)\[(\d+)\]", k)
        if m and int(m.group(2)) >= (n_sl if m.group(1) == "slabs" else n_sh):
            return "new"
        if k.startswith("_fs") or k in ("desc", "x_tol", "_geo.desc"):
            return "meta"
        if re.search(r"\.(h|h1|h2)$", k) or k in ("hf", "_H", "_geo.dg1", "_geo.dg2") or k.startswith("_lv."):
            return "z"
        return "other"
    for k in sorted(set(A) | set(B)):
        a, b = A.get(k, "<нет>"), B.get(k, "<нет>")
        if a != b:
            out[cls(k)].append((k, a, b))
    return out


def diff_text(P0, P, tag):
    d = diff(P0, P)
    s = ["%s против %s:" % (tag, BASE_TAG)]
    dz = {}
    for k, a, b in d["z"]:
        key = re.sub(r"\[\d+\]", "[]", k)
        delta = round(float(b) - float(a), 4) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None
        dz.setdefault((key, delta), []).append(k)
    s.append("  высоты и длины (%d значений):" % len(d["z"]))
    for (key, delta), ks in sorted(dz.items()):
        s.append("    %-12s x%-2d изменение %s" % (key, len(ks), fmt(delta, 4) if delta is not None else "?"))
    newk = sorted({re.match(r"(slabs|sheets)\[(\d+)\]", k).group(0) for k, a, b in d["new"]})
    roles = {}
    for nk in newk:
        m = re.match(r"(slabs|sheets)\[(\d+)\]", nk)
        it = P[m.group(1)][int(m.group(2))]
        roles[it.get("role", "?")] = roles.get(it.get("role", "?"), 0) + 1
    s.append("  новые тела: %s" % (", ".join("%s %d" % (ROLE_RU.get(r, r), n) for r, n in roles.items()) or "нет"))
    s.append("  описание и сводка: %s" % ", ".join(sorted({re.sub(r"\..*", "", k) for k, a, b in d["meta"]})))
    s.append("  прочие отличия: %s" % ("нет" if not d["other"] else "; ".join("%s %s -> %s" % x for x in d["other"])))
    return "\n".join(s), d


# ------------------------------------------------------------------ таблица высот
def zrows(P):
    Q = copy.deepcopy(L.DEFAULT)
    Q.update(copy.deepcopy(P))
    zt, t, tov, gp = L.ztop(Q), float(Q["t_cu"]), L.T_OV, float(Q["g_port"])
    hs, ds, hat, disk = parts(P)
    geo = P["_geo"]
    rows = [("прокладка и нижняя плата одним слоем", Q["g_air"], zt),
            ("медь нижней платы (земля)", zt, zt + t),
            ("плата шляпы FR4", zt + hs["h"], zt + hs["h"] + hs["t"]),
            ("медь шляпы и кольца перемычек", zt + hat["h"], zt + hat["h"] + t),
            ("плата диска FR4", zt + ds["h"], zt + ds["h"] + ds["t"]),
            ("медь диска и островок ввода", zt + disk["h"], zt + disk["h"] + t)]
    for role in ("st_hat", "head_hat", "st_disk", "head_disk"):
        its = [it for it in P["slabs"] if it.get("role") == role]
        if its and len({(it["h"], it["t"]) for it in its}) != 1:
            raise ValueError("%s разной высоты" % role)
        rows.append((ROLE_RU[role], zt + its[0]["h"] if its else None, zt + its[0]["h"] + its[0]["t"] if its else None))
    p8 = {(round(x, 4), round(y, 4)) for x, y in geo["pins8"]}
    jp = {(round(x, 4), round(y, 4)) for x, y in geo["jpos"]}
    grp = {"штыри шляпы (с заходом 0,035 в медь)": [], "штыри диска (с заходом 0,035 в медь)": [],
           "перемычки (с заходом 0,035 в медь)": []}
    for it in P["pins"]:
        xy = (round(it["x"], 4), round(it["y"], 4))
        k = list(grp)[0] if xy in p8 else list(grp)[2] if xy in jp else list(grp)[1]
        grp[k].append(it)
    for k, its in grp.items():
        if len({(it["h1"], it["h2"]) for it in its}) != 1:
            raise ValueError("%s разной длины" % k)
        rows.append((k, zt + its[0]["h1"], zt + its[0]["h2"] + tov))
    rows.append(("порт 50 Ом (дискретный, у основания штыря питания)", zt + t, zt + t + gp))
    rows.append(("штырь питания (с заходом 0,035 в медь островка)", zt + t + gp, zt + float(Q["hf"]) + tov))
    g1, g2 = gaps(P)
    top_m = max(zt + disk["h"] + t, max(zt + it["h2"] + tov for it in P["pins"]), zt + float(Q["hf"]) + tov)
    top_all = max([top_m] + [zt + it["h"] + it["t"] for it in P["slabs"]])
    extra = [("нижний зазор от верха меди нижней платы до платы шляпы", g1),
             ("верхний зазор от верха меди шляпы до платы диска", g2),
             ("верх металла (концы штырей)", top_m), ("верх всей модели (головки винтов диска)", top_all)]
    return rows, extra


def heights(tags):
    tags = list(tags) or TAGS
    cols = [(BASE_TAG, make_base())] + [(t, make(t)) for t in tags]
    data = [(t, zrows(P)) for t, P in cols]
    w = 58
    s = ["z над гранью куба, мм (z_top = %s, верх слоя прокладки и нижней платы); столбцы: низ ... верх" %
         fmt(L.ztop(dict(L.DEFAULT, **cols[0][1])), 3)]
    s.append("%-*s" % (w, "элемент") + "".join("%-22s" % t for t, _ in data))
    for i in range(len(data[0][1][0])):
        name = data[0][1][0][i][0]
        cells = []
        for t, (rows, extra) in data:
            a, b = rows[i][1], rows[i][2]
            cells.append("%-22s" % ("нет" if a is None else "%s ... %s" % (fmt(a), fmt(b))))
        s.append("%-*s" % (w, name) + "".join(cells))
    for i in range(len(data[0][1][1])):
        name = data[0][1][1][i][0]
        s.append("%-*s" % (w, name) + "".join("%-22s" % fmt(extra[i][1]) for t, (rows, extra) in data))
    return "\n".join(s)


# ------------------------------------------------------------------ проверки без CST
def check(tag, P=None, P0=None, quiet=False):
    """P0 - финалист с теми же размерами меди p, что у варианта (иначе все отличия меди попали бы в "прочие").
    У варианта-допуска (tol_of) дополнительно сверка с итогом (tol_check), отличия от финалиста там не ошибка."""
    P = P or make(tag)
    P0 = P0 or make_base(P["_fs"]["p"])
    tv = P["_fs"].get("tol_of")
    dev = P["_fs"].get("dev") or {}
    dL1, dL2 = float(dev.get("dL1", 0.0)), float(dev.get("dL2", 0.0))
    msgs, bad = [], []
    g1, g2 = gaps(P)
    msgs.append("зазоры %s / %s (у финалиста %s / %s)" % (fmt(g1), fmt(g2), *[fmt(x) for x in gaps(P0)]))
    pb, pv = P["_fs"]["p_base"], P["_fs"]["p"]
    dp = ["%s %s -> %s" % (n, fmt(a, 4), fmt(b_, 4)) for n, a, b_ in zip(NAMES, pb, pv) if abs(a - b_) > 1e-9]
    msgs.append("размеры меди p: %s" % ("как у финалиста" if not dp else ", ".join(dp)))
    rm, rb = fs_rules(P)
    msgs += ["правила: " + x for x in rm]
    bad += rb
    if abs(g1 - 14.0 - dL1) > EPS or abs(g2 - 5.0 - dL2) > EPS:
        bad.append("зазоры не равны стандартным 14,0 / 5,0%s" % (
            (" с отклонением длины стоек %+.3f / %+.3f" % (dL1, dL2)) if (dL1 or dL2) else ""))
    ov, ov0 = overlaps(P), overlaps(P0)
    k0 = {(a, b) for a, b, *_ in ov0}
    newov = [x for x in ov if (x[0], x[1]) not in k0]
    msgs.append("пересечения тел (аналитически): %d пар, у финалиста %d пар, новых %d" % (len(ov), len(ov0), len(newov)))
    for x in newov:
        bad.append("новое пересечение %s и %s (по z %s, в плане %s)" % (x[0], x[1], fmt(x[2], 4), fmt(x[3], 4)))
    gone = k0 - {(a, b) for a, b, *_ in ov}
    if gone:
        msgs.append("пропали пересечения финалиста: %s" % sorted(gone))
    rows, sbad = stand_report(P)
    bad += sbad
    for nm, role, z1, z2, sup, top, cmin in rows:
        msgs.append("  %-9s %-28s z %s ... %s, опора %s, упор %s, ближайшее тело на тех же высотах %s в %s мм" % (
            nm, ROLE_RU[role], fmt(z1), fmt(z2), ",".join(sup) or "НЕТ", ",".join(top) or "-",
            cmin[1], fmt(cmin[0], 3) if cmin[0] is not None else "-"))
    sb = sym_check(P)
    msgs.append("зеркальность по x = 0 и y = 0: %s" % ("да" if not sb else "НЕТ (%d)" % len(sb)))
    bad += sb
    dt, d = diff_text(P0, P, tag)
    if tv:
        dt = dt.replace("  прочие отличия:", "  прочие отличия (у допуска это само отклонение, сверка с итогом ниже):", 1)
    msgs.append(dt)
    if d["other"] and not tv:
        bad.append("лишние отличия от финалиста: %s" % d["other"][:5])
    tshort = ""
    if tv:
        tm, tb, tshort = tol_check(make(tv), P, dev, tv)
        msgs += tm
        bad += tb
    try:
        L.prepare(P)
    except ValueError as e:
        bad.append("cubelib.prepare: %s" % e)
    if not quiet:
        print("\n".join(["== %s" % tag] + msgs + (["ОШИБКИ:"] + bad if bad else ["ошибок нет"])))
    short = "%s; %s; %s; %s; %s; прочие отличия от финалиста: %s" % (
        msgs[0], msgs[1], "правила серии: %s" % ("да" if not rb else "НЕТ"),
        [m for m in msgs if m.startswith("пересечения тел")][0], [m for m in msgs if m.startswith("зеркальность")][0],
        ("нет" if not d["other"] else "ЕСТЬ") if not tv else "только отклонение (сверка с итогом)")
    if tv:
        short += "; " + tshort
    return msgs, bad, ov, short


# ------------------------------------------------------------------ варианты-допуски: сверка с итогом
Z_KEYS = r"^((sheets|slabs|pins)\[\d+\]\.(h|h1|h2)|hf|_H|_lv\..+)$"      # высоты и длины в словаре P
META_KEYS = r"^(desc|x_tol|_geo\.desc|_fs\..+)$"
TOL_KEYS = {  # какие ключи словаря P может менять каждое отклонение (после снятия выемок подрезки)
    "etch": [r"^(cu|sheets)\[\d+\]\.(rect\[\d\]|circ\[2\])$"],
    "eps": [r"^(eps|tand)$", r"^_film\.(eps_board|eps_eq|tand_eq|eps_eff_all)$", r"^_geo\.eps$", r"^slabs\[[01]\]\.eps$"],
    "t_b": [Z_KEYS, r"^slabs\[[01]\]\.t$", r"^_geo\.(t_hb|t_db)$"],
    "air": [r"^g_air$", r"^_film\.(air|eps_eff_all)$"],
    "dL1": [Z_KEYS, r"^_geo\.dg1$", r"^slabs\[\d+\]\.t$"],
    "dL2": [Z_KEYS, r"^_geo\.dg2$", r"^slabs\[\d+\]\.t$"],
    "dr_jr": [r"^x_p\[3\]$", r"^_geo\.r_jr$", r"^sheets\[\d+\]\.circ\[2\]$"],
    "notch": [],
}


def z_expect(dev, Pn):
    """Ожидаемые сдвиги (низ, верх) строк таблицы высот zrows и добавок (зазоры, верх металла, верх модели) варианта
    против итога: воздух a под нижней платой, толщина плат шляпы и диска t_b (dt), стойки длиннее на d1 и d2."""
    a = float(dev.get("air", 0.0))
    dt = float(dev["t_b"]) - float(parts(Pn)[0]["t"]) if "t_b" in dev else 0.0
    if "t_b" in dev and abs(float(parts(Pn)[1]["t"]) - float(parts(Pn)[0]["t"])) > EPS:
        raise ValueError("у итога платы шляпы и диска разной толщины")
    d1, d2 = float(dev.get("dL1", 0.0)), float(dev.get("dL2", 0.0))
    h = a + d1 + dt                       # медь шляпы
    t = a + d1 + d2 + 2 * dt              # медь диска
    rows = [(a, a), (a, a), (a + d1, h), (h, h), (h + d2, t), (t, t),
            (a, a + d1), (h, h), (h, h + d2), (t, t),
            (a, h), (a + d1, t), (a, h), (a, a), (a, t)]
    extra = [d1, d2, t, t]
    return rows, extra


def tol_check(Pn, P, dev, tv):
    """Вариант-допуск P против итога Pn: высоты по ожидаемым сдвигам, отличия словаря только в том, что даёт
    отклонение dev (с проверкой значений), пары пересечений тел те же. -> (строки, ошибки, коротко)."""
    import etchP
    msgs, bad = [], []
    A, B = copy.deepcopy(Pn), copy.deepcopy(P)
    # выемки подрезки: сверка с fz.notches по кольцам варианта, затем снимаются, чтобы сравнивать списки по индексам
    if "notch" in dev:
        nb = [s for s in B["sheets"] if s.get("cut") and "rect" in s and str(s.get("g", "")).startswith("jr")]
        rings = [s for s in B["sheets"] if str(s.get("g", "")).startswith("jr") and not s.get("cut")]
        exp = fz.notches({"sheets": copy.deepcopy(rings)}, **dev["notch"])["sheets"][len(rings):]
        js = lambda xs: sorted(json.dumps(x, sort_keys=True) for x in xs)   # noqa: E731
        ok = js(nb) == js(exp)
        msgs.append("сверка с итогом %s: выемки подрезки %d (по %d на каждое из %d колец), как fz.notches %s: %s" % (
            tv, len(nb), len(exp) // max(1, len(rings)), len(rings), json.dumps(dev["notch"], ensure_ascii=False),
            "да" if ok else "НЕТ"))
        if not ok or not nb:
            bad.append("выемки подрезки не как fz.notches")
        B["sheets"] = [s for s in B["sheets"] if s not in nb]
    for kind in ("cu", "sheets", "slabs", "pins"):
        if len(A[kind]) != len(B[kind]):
            bad.append("%s: %d тел у варианта против %d у итога" % (kind, len(B[kind]), len(A[kind])))
    # высоты всех уровней
    rows_n, extra_n = zrows(A)
    rows_v, extra_v = zrows(P)
    er, ee = z_expect(dev, A)
    zbad = []
    for (nm, a1, a2), (_, b1, b2), (e1, e2) in zip(rows_n, rows_v, er):
        if a1 is None and b1 is None:
            continue
        if abs((b1 - a1) - e1) > 1e-6 or abs((b2 - a2) - e2) > 1e-6:
            zbad.append("%s: сдвиг %s / %s вместо %s / %s" % (nm, fmt(b1 - a1, 4), fmt(b2 - a2, 4), fmt(e1, 4),
                                                            fmt(e2, 4)))
    for (nm, a), (_, b_), e in zip(extra_n, extra_v, ee):
        if abs((b_ - a) - e) > 1e-6:
            zbad.append("%s: %s вместо %s" % (nm, fmt(b_ - a, 4), fmt(e, 4)))
    moved = sorted({"%s %s" % (nm, fmt(b2 - a2, 3)) for (nm, a1, a2), (_, b1, b2) in zip(rows_n, rows_v)
                    if a2 is not None and abs(b2 - a2) > 1e-9})
    msgs.append("сверка с итогом %s: высоты %d уровней и 4 добавки по ожидаемым сдвигам: %s%s" % (
        tv, len(rows_n), "да" if not zbad else "НЕТ", "" if not moved else " (верх смещён: %s)" % "; ".join(moved)))
    bad += ["высоты: " + x for x in zbad]
    # отличия словаря
    fa, fb = flat(A), flat(B)
    pats = [re.compile(META_KEYS)] + [re.compile(x) for k in dev for x in TOL_KEYS[k]]
    diffs = [(k, fa.get(k, "<нет>"), fb.get(k, "<нет>")) for k in sorted(set(fa) | set(fb))
             if fa.get(k, "<нет>") != fb.get(k, "<нет>")]
    extra = [x for x in diffs if not any(p.match(x[0]) for p in pats)]
    own = [x for x in diffs if not re.match(META_KEYS, x[0])]
    grp = {}
    for k, a, b_ in own:
        key = re.sub(r"\[\d+\]", "[]", k)
        dlt = round(float(b_) - float(a), 4) if isinstance(a, (int, float)) and isinstance(b_, (int, float)) else None
        grp.setdefault((key, dlt), 0)
        grp[(key, dlt)] += 1
    msgs.append("сверка с итогом %s: отличия словаря P, кроме описания и сводки, %d значений: %s" % (
        tv, len(own), "; ".join("%s x%d %s" % (k, n, fmt(d, 4) if d is not None else "?")
                                for (k, d), n in sorted(grp.items(), key=lambda q: (q[0][0], q[0][1] or 0))) or "нет"))
    for k, a, b_ in extra:
        bad.append("лишнее отличие от итога: %s %s -> %s" % (k, a, b_))
    # значения по видам отклонений
    vchk = []
    if "etch" in dev:
        e = float(dev["etch"])
        nch = 0
        for kind in ("cu", "sheets"):
            for i, (s0, s1) in enumerate(zip(A[kind], B[kind])):
                want = s0 if s0.get("role") == "hole_hat" else etchP.shrink(s0, e, bool(s0.get("cut")))
                if json.dumps(want, sort_keys=True) != json.dumps(s1, sort_keys=True):
                    bad.append("подтрав: %s[%d] %s вместо %s" % (kind, i, s1, want))
                nch += want != s0
        vchk.append("подтрав %s: %d контуров меди меньше и вырезов больше на %s, отверстия под винты (сверлятся) без "
                    "изменения" % (fmt(e, 3), nch, fmt(e, 3)))
    if "eps" in dev:
        e = float(dev["eps"])
        s_ = fz.D_FR / e + fz.D_PI / fz.E_PI
        eq = round((fz.D_FR + fz.D_PI) / s_, 4)
        ok = all(abs(float(B["slabs"][i]["eps"]) - e) < 1e-9 for i in (0, 1)) and abs(float(B["eps"]) - eq) < 1e-9
        ny = [s["eps"] for s in B["slabs"] if s.get("role")]
        ok = ok and all(abs(float(x) - float(P["_fs"]["nylon"]["eps"])) < 1e-9 for x in ny)
        vchk.append("eps FR4 %s: платы шляпы и диска %s, слой нижней платы с полиимидом %s (0,6 / (0,5/%s + 0,1/3,4)), "
                    "стойки и головки %s: %s" % (fmt(e, 2), fmt(e, 2), fmt(eq, 4), fmt(e, 2),
                                                 fmt(P["_fs"]["nylon"]["eps"], 1), "да" if ok else "НЕТ"))
        if not ok:
            bad.append("eps: значения не те")
    if "t_b" in dev:
        tb = float(dev["t_b"])
        ok = all(abs(float(B["slabs"][i]["t"]) - tb) < 1e-9 for i in (0, 1)) and gaps(B) == gaps(A)
        vchk.append("платы шляпы и диска %s, зазоры над медью как у итога %s / %s: %s" % (
            fmt(tb, 3), *[fmt(x) for x in gaps(A)], "да" if ok else "НЕТ"))
        if not ok:
            bad.append("t_b: значения не те")
    if "air" in dev:
        ok = abs(float(B["g_air"]) - float(dev["air"])) < 1e-9 and abs(float(A["g_air"])) < 1e-9
        vchk.append("воздух под нижней платой %s: %s" % (fmt(dev["air"], 3), "да" if ok else "НЕТ"))
        if not ok:
            bad.append("air: значения не те")
    for kk, role, lvl in (("dL1", "st_hat", "hat"), ("dL2", "st_disk", "disk")):
        dl = float(dev.get(kk, 0.0))
        tl = sorted({round(float(s["t"]), 6) for s in B["slabs"] if s.get("role") == role})
        tl0 = sorted({round(float(s["t"]), 6) for s in A["slabs"] if s.get("role") == role})
        changed = [i for i, (s0, s1) in enumerate(zip(A["slabs"], B["slabs"])) if abs(float(s0["t"]) - float(s1["t"])) > 1e-9]
        if dl:
            ok = tl == [round(STD_L[lvl] + dl, 6)] and tl0 == [STD_L[lvl]] and all(
                B["slabs"][i].get("role") == role for i in changed)
            vchk.append("стойки %s длиной %s вместо %s (покупная %s, отклонение %s%s), длина меняется только у них: %s" % (
                "шляпы" if lvl == "hat" else "диска", fmt(tl[0] if tl else 0, 3), fmt(tl0[0] if tl0 else 0, 3),
                fmt(STD_L[lvl], 1), "+" if dl > 0 else "", fmt(dl, 3), "да" if ok else "НЕТ"))
            if not ok:
                bad.append("%s: длины стоек не те" % kk)
    if "dr_jr" in dev:
        dr = float(dev["dr_jr"])
        ga, gb = A["_geo"], B["_geo"]
        jp = [tuple(x) for x in ga["jpos"]]
        ch = []
        for i, (s0, s1) in enumerate(zip(A["sheets"], B["sheets"])):
            if s0 != s1:
                ok_ = ("circ" in s0 and "circ" in s1 and s0["circ"][:2] == s1["circ"][:2]
                       and tuple(s0["circ"][:2]) in jp and abs(s1["circ"][2] - s0["circ"][2] - dr) < 1e-9
                       and (str(s0.get("g", "")).startswith("jr") or (s0.get("g") == "hat" and s0.get("cut"))))
                ch.append(ok_)
        ok = (len(ch) == 2 * len(jp) and all(ch) and abs(B["x_p"][3] - A["x_p"][3] - dr) < 1e-9
              and abs(gb["r_jr"] - ga["r_jr"] - dr) < 1e-9)
        rr = [s for s in B["sheets"] if str(s.get("g", "")).startswith("jr") and not s.get("cut")][0]["circ"][2]
        vchk.append("кольцо перемычки r %s вместо %s, окна в меди шляпы r %s (зазор %s), меняются только %d кольца и %d "
                    "окна: %s" % (fmt(rr, 3), fmt(ga["r_jr"], 3), fmt(rr + gb["jwin"], 3), fmt(gb["jwin"], 2),
                                  len(jp), len(jp), "да" if ok else "НЕТ"))
        if not ok:
            bad.append("dr_jr: кольца и окна не те")
    msgs += ["сверка с итогом %s: %s" % (tv, x) for x in vchk]
    # пары пересечений тел
    on = {(a, b_) for a, b_, *_ in overlaps(A)}
    ov = {(a, b_) for a, b_, *_ in overlaps(P)}
    msgs.append("сверка с итогом %s: пары пересечений тел %d, у итога %d, новых %d, пропавших %d" % (
        tv, len(ov), len(on), len(ov - on), len(on - ov)))
    if ov != on:
        bad.append("пары пересечений тел не те, что у итога: новые %s, пропавшие %s" % (sorted(ov - on), sorted(on - ov)))
    short = "отличия от итога %s только в отклонении %s (%d значений), высоты по ожидаемым сдвигам: %s" % (
        tv, json.dumps(dev, ensure_ascii=False), len(own), "да" if not (extra or zbad) else "НЕТ")
    return msgs, bad, short


# ------------------------------------------------------------------ CST: сборка и проверка пересечений
VBA_ICHK = r'''  Dim n As Long, m As Long, i As Long, j As Long, h As Integer
  Dim p As String, s As String
  Dim nm() As String
  n = Solid.GetNumberOfShapes
  ReDim nm(n + 1)
  h = FreeFile
  Open "%s" For Output As #h
  m = 0
  For i = 0 To n
    s = Solid.GetNameOfShapeFromIndex(i)
    If Len(s) > 0 Then
      nm(m) = s
      m = m + 1
      Print #h, "S|" & s & "|" & Solid.GetMaterialNameForShape(s) & "|" & CStr(Solid.GetVolume(s))
    End If
  Next i
  Print #h, "N|" & n & "|" & m
  For i = 0 To m - 1
    If Solid.CheckIntersectionFor(nm(i)) Then
      p = Solid.GetNextEncounteredIntersection
      While Len(p) > 0
        Print #h, "C|" & nm(i) & "|" & p
        p = Solid.GetNextEncounteredIntersection
      Wend
    End If
    For j = i + 1 To m - 1
      If Solid.DoTheseGeometricallyIntersect(nm(i), nm(j)) Then
        Print #h, "G|" & nm(i) & "|" & nm(j)
      End If
    Next j
  Next i
  Print #h, "END"
  Close #h'''


def start_de():
    import cst.interface as ci
    k32 = ctypes.windll.kernel32
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    pid = de.pid()
    (OUT / ("_my_cst_pid_fs_%d.txt" % os.getpid())).write_text(str(pid))
    return de, pid


def stop_de(de, pid):
    if de is None:
        return
    try:
        de.close()
    except Exception:
        pass
    time.sleep(3)
    out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"], capture_output=True, text=True,
                         encoding="cp866", errors="replace").stdout
    if str(pid) in out:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    log("свой CST закрыт (PID %s)" % pid)


def icheck_cst(de, tag):
    """Пересечения тел в CST (Solid.CheckIntersectionFor и DoTheseGeometricallyIntersect) на копии проекта runs\\<тег>;
    оригинал только копируется. Итог в _icheck_<тег>.json."""
    src = ROOT / "runs" / tag
    dst = ICHK / tag
    st0 = (src / (tag + ".cst")).stat()
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    shutil.copy2(src / (tag + ".cst"), dst / (tag + ".cst"))
    shutil.copytree(src / tag, dst / tag)
    shutil.rmtree(dst / tag / "Result", ignore_errors=True)
    for lok in dst.rglob("*.lok"):
        lok.unlink()
    f = dst / "_ichk.txt"
    prj = de.open_project(str(dst / (tag + ".cst")))
    try:
        prj.schematic.execute_vba_code("Sub Main()\n" + VBA_ICHK % f + "\nEnd Sub\n", timeout=1800)
    finally:
        try:
            prj.close()
        except Exception:
            pass
    shapes, C, G, ok = [], [], [], False
    for ln in f.read_text(encoding="cp1251", errors="replace").splitlines():
        a = ln.strip().split("|")
        if a[0] == "S":
            shapes.append(dict(name=a[1], mat=a[2], vol=float(a[3].replace(",", "."))))
        elif a[0] == "C":
            C.append(sorted([a[1], a[2]]))
        elif a[0] == "G":
            G.append(sorted([a[1], a[2]]))
        elif a[0] == "END":
            ok = True
    st1 = (src / (tag + ".cst")).stat()
    res = dict(tag=tag, complete=ok, shapes=shapes, check=sorted({tuple(x) for x in C}), geom=sorted({tuple(x) for x in G}),
               orig_unchanged=(st0.st_size, st0.st_mtime) == (st1.st_size, st1.st_mtime))
    (OUT / ("_icheck_%s.json" % tag)).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(dst, ignore_errors=True)
    return res


def icheck_summary(res, base):
    """Сравнение пересечений варианта с финалистом: новые тела не должны пересекаться ни с чем, пары остальных тел те же."""
    newb = [s["name"] for s in res["shapes"] if s["name"] not in {b["name"] for b in base["shapes"]}]
    pairs = {tuple(x) for x in res["geom"]} | {tuple(x) for x in res["check"]}
    bpairs = {tuple(x) for x in base["geom"]} | {tuple(x) for x in base["check"]}
    with_new = sorted(p for p in pairs if p[0] in newb or p[1] in newb)
    extra = sorted(p for p in pairs - bpairs if p not in with_new)
    lost = sorted(bpairs - pairs)
    vol = {s["name"]: s["vol"] for s in res["shapes"]}
    bad = []
    if not res["complete"]:
        bad.append("проверка в CST не дошла до конца")
    if with_new:
        bad.append("пересечения новых тел: %s" % with_new)
    if extra:
        bad.append("новые пары пересечений: %s" % extra)
    txt = ("CST: тел %d (новых %d), пересечений у новых тел %d, пар пересечений остальных тел %d (у %s %d), новых пар %d,"
           " пропавших пар %d, оригинал не изменён: %s" % (len(res["shapes"]), len(newb), len(with_new), len(pairs),
                                                         base["tag"], len(bpairs), len(extra), len(lost),
                                                         "да" if res["orig_unchanged"] else "НЕТ"))
    return txt, bad, newb, vol, lost


def claim(tag):
    try:
        fd = os.open(str(ROOT / "claims" / tag), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, ("fdretune fs %s" % time.strftime("%H:%M:%S")).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False


def base_icheck(de):
    p = OUT / ("_icheck_%s.json" % BASE_TAG)
    if p.exists():
        return json.load(open(p, encoding="utf-8"))
    log("проверка пересечений тел финалиста %s в CST (копия проекта, оригинал не меняется)" % BASE_TAG)
    r = icheck_cst(de, BASE_TAG)
    log("  %s: тел %d, пар пересечений %d (геометрических %d, значимых для расчёта %d), до конца: %s" % (
        BASE_TAG, len(r["shapes"]), len({tuple(x) for x in r["geom"]} | {tuple(x) for x in r["check"]}),
        len(r["geom"]), len(r["check"]), "да" if r["complete"] else "НЕТ"))
    return r


def vol_report(P, vol):
    """Объёмы новых тел в CST против расчётных (шестигранник: 3*sqrt(3)/2 * R^2 * L, цилиндр: pi r^2 h)."""
    out, bad = [], []
    for k, it in enumerate(P["slabs"]):
        role = it.get("role")
        if role not in ROLE_RU:
            continue
        nm = "slab:D%d" % k
        if "poly" in it:
            pts = it["poly"]
            a = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                              for i in range(len(pts))))
        else:
            a = math.pi * it["circ"][2] ** 2
        v0 = a * it["t"]
        v = vol.get(nm)
        out.append((nm, role, v0, v))
        if v is None or abs(v - v0) > 1e-3 * v0:
            bad.append("объём %s в CST %s вместо %s" % (nm, v, round(v0, 4)))
    return out, bad


def build(tags, force=False):
    de, pid = None, None
    try:
        for tag in tags:
            d = ROOT / "runs" / tag
            if force:
                try:
                    (ROOT / "claims" / tag).unlink()
                except FileNotFoundError:
                    pass
            elif (d / "metrics.json").exists():
                log("сборка %s: уже есть" % tag)
                continue
            P = make(tag)
            msgs, bad, ov, short = check(tag, P, make_base(P["_fs"]["p"]), quiet=True)
            if bad:
                log("сборка %s: ОТМЕНА, проверки без CST не прошли: %s" % (tag, "; ".join(bad)))
                continue
            log("проверки %s без CST: %s" % (tag, short))
            if not claim(tag):
                log("сборка %s: тег захвачен, пропуск" % tag)
                continue
            (OUT / ("P_%s.json" % tag)).write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8")
            if de is None:
                de, pid = start_de()
            t0 = time.time()
            try:
                m = L.run(de, P, tag, log=lambda *a: None)
                log("сборка %s своим CST (PID %s): %s мин, %s" % (tag, pid, fmt((time.time() - t0) / 60, 1), L.line(m)))
            except Exception as e:
                d.mkdir(parents=True, exist_ok=True)
                (d / "error.txt").write_text(repr(e)[:3000], encoding="utf-8")
                log("сборка %s: ОШИБКА %r" % (tag, e))
                continue
            try:
                base = base_icheck(de)
                res = icheck_cst(de, tag)
                txt, ibad, newb, vol, lost = icheck_summary(res, base)
                vr, vbad = vol_report(P, vol)
                ana = {tuple(sorted([a, b])) for a, b, *_ in ov}
                cstp = {tuple(x) for x in res["geom"]} | {tuple(x) for x in res["check"]}
                if ana != cstp:
                    vbad.append("пары пересечений аналитики и CST разные: только аналитика %s, только CST %s" % (
                        sorted(ana - cstp), sorted(cstp - ana)))
                log("  %s %s; пары пересечений аналитики и CST совпали: %s; объёмы новых тел в CST совпали с расчётом: %s"
                    % (tag, txt, "да" if ana == cstp else "НЕТ", "да" if not vbad else "НЕТ"))
                for x in ibad + vbad:
                    log("  %s: ОШИБКА %s" % (tag, x))
            except Exception as e:
                log("  %s: проверка пересечений в CST не выполнена: %r" % (tag, e))
    finally:
        stop_de(de, pid)


def icheck_cmd(tags):
    de, pid = start_de()
    try:
        base = base_icheck(de)
        for tag in tags:
            res = icheck_cst(de, tag)
            txt, ibad, newb, vol, lost = icheck_summary(res, base)
            log("  %s %s%s" % (tag, txt, "" if not ibad else "; ОШИБКИ: " + "; ".join(ibad)))
    finally:
        stop_de(de, pid)


# ------------------------------------------------------------------ аргументы цепочки FD
def chainargs(tags=None, noff=False):
    """Спецификаторы для fz.py chain и проверка: разбор как в fz.chain и fdq.py, ключи fdcheck.py как у финалиста.
    noff: без ДН (допуски), ключи дальнего поля в сравнении не участвуют."""
    specs = [("%s:%s_fd" if noff else "%s:%s_fd:--ff,1") % (t, t) for t in (tags or TAGS)]
    info = json.load(open(ROOT / "fdcheck" / "FZ_c18_fd" / "info.json", encoding="utf-8"))
    sys.path.insert(0, str(ROOT / "fdcheck"))
    import fdcheck as FC
    got = {}
    FC.cmd_run = lambda a: got.__setitem__("a", a)
    bad = []
    for spec in specs:
        p = spec.split(":")
        tag, out = p[0], p[1]
        extra = (p[2].split(";") if ";" in p[2] else p[2].split(",")) if len(p) > 2 and p[2] else []
        if "--sym" not in extra:
            extra = ["--sym", "1"] + extra                       # как fz.chain
        args = ["run", tag, "--out", out] + extra
        if "--threads" not in args:
            args += ["--threads", "16"]                          # как fdq.py
        argv = sys.argv
        sys.argv = ["fdcheck.py"] + args
        try:
            FC.main()
        finally:
            sys.argv = argv
        a = got["a"]
        cmpk = dict(sym=(bool(a.sym), info["sym"]), dS=(a.dS, info["dS"]), checks=(a.checks, info["checks"]),
                    minp=(a.minp, info["minp"]), maxp=(a.maxp, info["maxp"]), adapt=(a.adapt, info["adapt"]),
                    f1=(a.f1, info["f1"]), f2=(a.f2, info["f2"]), cpw=(a.cpw, info["cpw"]), cpb=(a.cpb, info["cpb"]),
                    threads=(a.threads, info["threads"]), bc=(a.bc, info["bc"]),
                    ff_freqs=(FC.ff_list(a), info.get("ff_freqs")), ff_dth=(a.ff_dth, info.get("ff_dth")),
                    ff_dph=(a.ff_dph, info.get("ff_dph")))
        if noff:
            cmpk = {k: v for k, v in cmpk.items() if not k.startswith("ff_")}
            if int(a.ff):
                bad.append("%s: ключ --ff задан, а нужен расчёт без ДН" % spec)
        diffk = {k: v for k, v in cmpk.items() if v[0] != v[1]}
        d = ROOT / "runs" / tag
        have = dict(cst=(d / (tag + ".cst")).is_file(), metrics=(d / "metrics.json").is_file(), folder=(d / tag).is_dir())
        print("%s -> fdcheck.py %s | отличия ключей от FZ_c18_fd: %s | проект %s, metrics.json %s, папка проекта %s" % (
            spec, " ".join(args), diffk or "нет", *["есть" if have[k] else "НЕТ" for k in ("cst", "metrics", "folder")]))
        if diffk:
            bad.append("%s: ключи отличаются %s" % (spec, diffk))
        if not all(have.values()):
            bad.append("%s: fz.chain не найдёт проект (%s)" % (spec, have))
        if (ROOT / "fdcheck" / out).exists():
            bad.append("%s: папка fdcheck\\%s уже есть, fdcheck её перепишет" % (spec, out))
    print("fz.py chain " + " ".join(specs))
    print("ошибок нет" if not bad else "ОШИБКИ: " + "; ".join(bad))
    return specs, bad


# ------------------------------------------------------------------ новые варианты перенастройки
NYLON = {"сухой": dict(eps=3.0, tand=0.015, state="сухой"),
         "обычный": dict(eps=3.4, tand=0.03, state="обычная влажность"),
         "влажный": dict(eps=4.0, tand=0.06, state="влажный")}
STANDS_AUTO = {"hat": {"xy": HAT_XY, "L": 14.0, "s": 5.5, "head_d": 5.5, "head_h": 2.1, "hole_d": 3.2},
               "disk": {"xy": "auto", "L": 5.0, "s": 5.5, "head_d": 5.5, "head_h": 2.1, "hole_d": 0.0}}


def addvar(tag, p, ny, what, force=False):
    """Вариант перенастройки в fs_vars.json: зазоры 14,0 / 5,0, стойки как у FS_gsd (стойки диска по правилу "auto"),
    полиамид сухой / обычный / влажный, размеры меди p. Перед записью вариант собирается словарём и проверяется."""
    V = load_vars()
    if tag in V and not force:
        raise ValueError("вариант %s уже есть" % tag)
    ns = NYLON[ny]
    v = dict(desc="перенастройка меди под стойки: %s; p = [%s]; стойки М3 14 и 5 мм, полиамид ПА66 %s (eps %s, tgd %s)"
                  % (what, ", ".join(fmt(x, 4) for x in p), ns["state"], fmt(ns["eps"], 1), fmt(ns["tand"], 3)),
             what=what, base=BASE_TAG, gap1=14.0, gap2=5.0, dg1=0.268, dg2=-0.069,
             p=[round(float(x), 4) for x in p], stands=copy.deepcopy(STANDS_AUTO), nylon=copy.deepcopy(ns))
    V[tag] = v
    P = make(tag, V)
    msgs, bad, ov, short = check(tag, P, quiet=True)
    if bad:
        raise ValueError("%s не записан: %s" % (tag, "; ".join(bad)))
    VARS_F.write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding="utf-8")
    print("записан %s: %s" % (tag, short))
    return v


# ------------------------------------------------------------------ строка журнала после расчёта FD
def fd_line(tag, out=None):
    """Итог расчёта fdcheck\\<out> одной строкой: K_стU, края, минимумы, полосы K <= 1,5, КПД полный, сходимость."""
    out = out or tag + "_fd"
    mp = ROOT / "fdcheck" / out / "metrics.json"
    if not mp.exists():
        return None, "нет fdcheck\\%s\\metrics.json" % out
    m = json.load(open(mp, encoding="utf-8"))
    mm = m["metrics"]
    conv = any("All broadband sweep convergence" in s for s in m.get("log", {}).get("summary", {}).get("conv_lines", []))
    part = []
    for b in ("B8", "B3"):
        x = mm[b]
        mins = "; ".join("%d (%s)" % (round(f * 1000), fmt(k, 3)) for f, k in x["mins"]) or "нет"
        bd = x["band15"]
        part.append("%s %s (края %s / %s, минимумы %s МГц, K <= 1,5 %s)" % (
            b, fmt(x["kmax"], 3), fmt(x["kedge"][0], 3), fmt(x["kedge"][1], 3), mins,
            "%d...%d МГц" % (round(bd[0] * 1000), round(bd[1] * 1000)) if bd else "нет"))
    s = "K_стU " + ", ".join(part)
    if m.get("eff"):
        e = m["eff"]
        s += ", КПД полный %s" % ", ".join("%d %s" % (round(float(k) * 1000), fmt(v[1], 3)) for k, v in e.items())
    s += ", тетраэдров %s, развёртка %s" % (m["log"]["passes"][-1].get("cells") if m["log"].get("passes") else "?",
                                           "сошлась" if conv else "НЕ СОШЛАСЬ")
    return m, s


def note(tags):
    V = load_vars()
    for t in tags:
        m, s = fd_line(t)
        what = V.get(t, {}).get("what") or V.get(t, {}).get("desc", "")
        log("FS-перенастройка: %s %s: %s" % (t, what, s))


# ------------------------------------------------------------------ допуски итога: варианты, журнал, перевод в runs
TOLS_FS = [  # суффикс, отклонение, подпись допуска (поле tol; после «проверка <тег номинала>:» в описании перевода)
    ("et", dict(etch=0.05), "подтрав 0,05 по контуру меди"),
    ("et20", dict(etch=0.02), "подтрав 0,02 по контуру меди"),
    ("e43", dict(eps=4.3), "eps 4,3"),
    ("e47", dict(eps=4.7), "eps 4,7"),
    ("t69", dict(t_b=0.69), "платы шляпы и диска 0,69"),
    ("t84", dict(t_b=0.84), "платы шляпы и диска 0,84"),
    ("ga05", dict(air=0.05), "воздух 0,05 мм под прокладкой нижней платы"),
    ("s1p", dict(dL1=0.15), "стойки под платой шляпы длиннее на 0,15 мм"),
    ("s2p", dict(dL2=0.15), "стойки под платой диска длиннее на 0,15 мм"),
]
NOTCH_FS = dict(depth=0.2, length=1.0, where=["out", "up", "down"])       # как у прежнего финалиста (fz_vars FZ_c18_trn)
TRIM_FS = [  # плата шляпы под подрезку к итогу: суффикс, отклонение
    ("tr", dict(dr_jr=0.1)),
    ("trn", dict(dr_jr=0.1, notch=NOTCH_FS)),
]
NUM_W = {1: "одной", 2: "две", 3: "три", 4: "четыре", 5: "пять", 6: "шесть"}


def trim_texts(nom, dev):
    """(что для журнала, desc сборки, тег пакета, описание перевода, с проектом) платы под подрезку по её отклонению."""
    dr = fmt(dev["dr_jr"], 3).rstrip("0").rstrip(",")
    nfd = nom + "_fd"
    if not dev.get("notch"):
        return ("плата шляпы под подрезку: кольцо перемычки больше на %s по радиусу (окно тоже, зазор 0,3), до подрезки"
                % dr,
                "%s под подрезку: кольцо перемычки больше на %s по радиусу (окно тоже, зазор 0,3), до подрезки" % (nom, dr),
                nom + "_trim",
                "вариант платы шляпы под подрезку к %s: кольцо перемычки больше на %s мм по радиусу (окно тоже, зазор "
                "0,3), до подрезки" % (nfd, dr), True)
    n = dev["notch"]
    k = len(n.get("where") or [])
    sz = "%s x %s" % (fmt(n["length"], 3).rstrip("0").rstrip(","), fmt(n["depth"], 3).rstrip("0").rstrip(","))
    return ("плата шляпы под подрезку после подрезки: кольцо перемычки +%s, по %s выемки %s по наружной кромке каждого "
            "кольца" % (dr, NUM_W.get(k, str(k)), sz),
            "%s под подрезку после подрезки: кольцо перемычки +%s, по %s выемки %s по наружной кромке каждого кольца" % (
                nom, dr, NUM_W.get(k, str(k)), sz),
            nom + "_trim_cut",
            "плата под подрезку к %s после подрезки: по %s выемки %s мм по наружной кромке каждого кольца перемычки" % (
                nfd, NUM_W.get(k, str(k)), sz), False)


def tolvars(nom, force=False):
    """Варианты допусков (TOLS_FS) и платы под подрезку (TRIM_FS) к итогу nom в fs_vars.json. Каждый вариант до записи
    собирается словарём и проходит check (сверка с итогом), иначе ничего не пишется."""
    V = load_vars()
    if V[nom].get("tol_of"):
        raise ValueError("%s сам допуск" % nom)
    new = {}
    nfd = nom + "_fd"
    for suf, dev, tol in TOLS_FS:
        new["%s_%s" % (nom, suf)] = dict(
            tol_of=nom, dev=copy.deepcopy(dev), tol=tol, what="допуск: %s" % tol, desc="допуск %s: %s" % (nom, tol),
            pkg=dict(tag="%s_%s" % (nfd, suf), desc="проверка %s: %s" % (nfd, tol), project=False))
    for suf, dev in TRIM_FS:
        what, desc, ptag, pdesc, prj = trim_texts(nom, dev)
        new["%s_%s" % (nom, suf)] = dict(tol_of=nom, dev=copy.deepcopy(dev), what=what, desc=desc,
                                         pkg=dict(tag=ptag, desc=pdesc, project=prj))
    have = [t for t in new if t in V]
    if have and not force:
        raise ValueError("варианты уже есть: %s (--force перезапишет)" % ", ".join(have))
    W = copy.deepcopy(V)
    W.update(new)
    P0 = make(nom, W)
    errs = []
    for t in new:
        P = make(t, W)
        msgs, bad, ov, short = check(t, P, quiet=True)
        if bad:
            errs.append("%s: %s" % (t, "; ".join(bad)))
        else:
            print("%s: %s" % (t, short))
    if errs:
        raise ValueError("не записано, ошибки проверок:\n" + "\n".join(errs))
    VARS_F.write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding="utf-8")
    print("записано в %s: %s (итог %s не изменился: %s)" % (VARS_F.name, ", ".join(new), nom,
                                                           "да" if make(nom) == P0 else "НЕТ"))


def tnote(tags):
    """Строка «FS-допуски: <тег> <отклонение>: K_стU ...» в журнал_FS.log по расчёту fdcheck\\<тег>_fd."""
    V = load_vars()
    for t in tags:
        v = V.get(t, {})
        m, s = fd_line(t)
        log("FS-допуски: %s %s: %s" % (t, v.get("tol") or v.get("what") or v.get("desc", ""), s))


def tconv(tags, force=False):
    """Перевод fdcheck\\<тег>_fd в runs\\<тег пакета> (pkg\\fd2runs.py через fz.conv) с описанием, по которому gen_doc и
    trimdata находят допуск или плату под подрезку; итог перевода в журнал_FS.log."""
    V = load_vars()
    rc_all = 0
    for t in tags:
        pk = V[t].get("pkg")
        if not pk:
            log("перевод %s: у варианта нет pkg (тег пакета и описание), пропуск" % t)
            rc_all = 1
            continue
        if not (ROOT / "fdcheck" / (t + "_fd") / "res.npz").exists():
            log("перевод %s: нет fdcheck\\%s_fd\\res.npz, пропуск" % (t, t))
            rc_all = 1
            continue
        rc = fz.conv(t + "_fd", pk["tag"], pk["desc"], project=bool(pk.get("project")), force=force)
        rc_all = rc_all or rc
    return rc_all


# ------------------------------------------------------------------ рисунок
def fig(path=FIG):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, Patch, Polygon, Rectangle
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
    P = make("FS_gsd")
    geo, st = P["_geo"], P["_fs"]["stands"]
    zt, t, tov = L.ztop(dict(L.DEFAULT, **P)), float(P["t_cu"]), L.T_OV
    hs, ds, hat, disk = parts(P)
    C_FR, E_FR = "#d4e6c3", "#5f7f4c"
    C_CU, E_CU = "#e2a35e", "#9c5a22"
    C_NY, E_NY = "#f3ead0", "#7a6a3a"
    C_P8, C_P3, C_PF = "#3c3c3c", "#1f4e9a", "#c0392b"
    C_AL = "#b8bdc5"
    com = FuncFormatter(lambda x, pos=None: ("%g" % x).replace(".", ",").replace("-", "\u2212"))

    fig_ = plt.figure(figsize=(15, 15.2))
    gs = fig_.add_gridspec(2, 2, height_ratios=[1.0, 0.82], hspace=0.30, wspace=0.08, left=0.05, right=0.98,
                           top=0.93, bottom=0.05)
    axa, axb, axc = fig_.add_subplot(gs[0, 0]), fig_.add_subplot(gs[0, 1]), fig_.add_subplot(gs[1, :])
    fig_.suptitle("Платы антенны на покупных стойках М3 из полиамида ПА66, зазоры между платами 14,0 и 5,0 мм",
                  fontsize=13.5, y=0.985)

    def pins_top(ax, which):
        for x, y in geo["pins8"]:
            if "8" in which:
                ax.add_patch(Circle((x, y), geo["d8p"] / 2, fc=C_P8, ec="none", zorder=6))
        for it in P["pins"]:
            xy = (round(it["x"], 4), round(it["y"], 4))
            if abs(it["r"] - geo["d3p"] / 2) < EPS and it["h1"] > 0 and "3" in which:
                ax.add_patch(Circle(xy, it["r"], fc=C_P3, ec="none", zorder=6))
        if "j" in which:
            for x, y in geo["jpos"]:
                ax.add_patch(Circle((x, y), geo["dj"] / 2, fc=C_P8, ec="none", zorder=7))
        ax.add_patch(Circle((0, 0), P["r_f"], fc=C_PF, ec="none", zorder=7))

    def hexes(ax, lvl, hidden):
        c = st[lvl]
        for sx, sy in SIGNS:
            pts = hexagon(sx * c["xy"], sy * c["xy"], c["s"])
            if hidden:
                ax.add_patch(Polygon(pts, closed=True, fill=False, ec=E_NY, lw=1.1, ls=(0, (3, 2)), zorder=4))
            else:
                ax.add_patch(Polygon(pts, closed=True, fc=C_NY, ec=E_NY, lw=1.1, zorder=5))

    def heads(ax, lvl, hole):
        c = st[lvl]
        for sx, sy in SIGNS:
            x, y = sx * c["xy"], sy * c["xy"]
            ax.add_patch(Circle((x, y), c["head_d"] / 2, fc=C_NY, ec=E_NY, lw=1.1, alpha=0.9, zorder=8))
            if hole:
                ax.add_patch(Circle((x, y), c["hole_d"] / 2, fill=False, ec="k", lw=0.9, ls=(0, (1.2, 1.2)), zorder=9))

    def frame(ax, title):
        ax.set_xlim(-56, 56)
        ax.set_ylim(-56, 56)
        ax.set_aspect("equal")
        ax.xaxis.set_major_formatter(com)
        ax.yaxis.set_major_formatter(com)
        ax.set_xlabel("x, мм")
        ax.set_ylabel("y, мм")
        ax.set_title(title, fontsize=11)
        ax.grid(True, lw=0.3, alpha=0.4)

    # --- (а) плата шляпы
    ax = axa
    frame(ax, "Плата шляпы 100 × 100, вид сверху (плата диска снята)")
    ax.add_patch(Rectangle((-50, -50), 100, 100, fc=C_FR, ec=E_FR, lw=1.0, zorder=1))
    a8 = geo["a8"] / 2
    ax.add_patch(Rectangle((-a8, -a8), 2 * a8, 2 * a8, fc=C_CU, ec=E_CU, lw=0.8, zorder=2))
    ax.add_patch(Circle((0, 0), geo["r_hs"], fc=C_FR, ec=E_CU, lw=0.6, zorder=3))
    for x, y in geo["jpos"]:
        ax.add_patch(Circle((x, y), geo["r_jr"] + geo["jwin"], fc=C_FR, ec=E_CU, lw=0.6, zorder=3))
        ax.add_patch(Circle((x, y), geo["r_jr"], fc=C_CU, ec=E_CU, lw=0.6, zorder=4))
    hexes(ax, "hat", hidden=True)
    hexes(ax, "disk", hidden=False)
    pins_top(ax, "83j")
    heads(ax, "hat", hole=True)
    L3 = ds["rect"][1]
    ax.add_patch(Rectangle((-L3, -L3), 2 * L3, 2 * L3, fill=False, ec="#4a4a4a", lw=1.0, ls=(0, (6, 3)), zorder=6))
    ax.annotate("(±46; ±46)", (46, 46), (41.0, 38.2), ha="center", va="top", fontsize=9)
    ax.annotate("(±27; ±27)", (-27, -27), (-27, -33.2), ha="center", va="top", fontsize=9)
    ax.annotate("(±23,485; ±23,485)", (23.485, -23.485), (14.5, -17.6), ha="center", va="center", fontsize=9,
                arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkA=2, shrinkB=1))
    ax.annotate("r 14,11", (0, 14.11), (1.6, 16.2), ha="left", va="bottom", fontsize=9)
    ax.annotate("(±7; 0)", (7, 0), (7, -3.2), ha="center", va="top", fontsize=9)
    ax.text(-48.0, 51.3, "контур платы диска 60,56 × 60,56 штрихом", fontsize=8.5, ha="left", va="bottom")

    # --- (б) плата диска
    ax = axb
    frame(ax, "Плата диска 60,56 × 60,56, вид сверху")
    ax.add_patch(Rectangle((-50, -50), 100, 100, fill=False, ec="#4a4a4a", lw=1.0, ls=(0, (6, 3)), zorder=1))
    ax.add_patch(Rectangle((-L3, -L3), 2 * L3, 2 * L3, fc=C_FR, ec=E_FR, lw=1.0, zorder=2))
    ax.add_patch(Circle((0, 0), geo["r_d"], fc=C_CU, ec=E_CU, lw=0.8, zorder=3))
    ax.add_patch(Circle((0, 0), geo["r_i"] + geo["s_f"], fc=C_FR, ec=E_CU, lw=0.6, zorder=4))
    ax.add_patch(Circle((0, 0), geo["r_i"], fc=C_CU, ec=E_CU, lw=0.6, zorder=5))
    hexes(ax, "disk", hidden=True)
    pins_top(ax, "3")
    heads(ax, "disk", hole=False)
    ax.annotate("(±27; ±27)", (27, 27), (31.4, 34.0), ha="left", va="bottom", fontsize=9,
                arrowprops=dict(arrowstyle="-", lw=0.7, color="k"))
    ax.annotate("островок ⌀%s\nв окне ⌀%s" % (fmt(2 * geo["r_i"], 3), fmt(2 * (geo["r_i"] + geo["s_f"]), 3)),
                (-3.9, -3.9), (-14.5, -9.0), ha="center", va="center", fontsize=8.5,
                arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkA=3, shrinkB=0))
    ax.text(0, 31.6, "диск ⌀%s" % fmt(2 * geo["r_d"], 2), ha="center", va="bottom", fontsize=9)
    ax.text(-48.0, 51.3, "контур платы шляпы 100 × 100 штрихом", fontsize=8.5, ha="left", va="bottom")

    hnd = [Patch(fc=C_FR, ec=E_FR, label="FR4 платы"),
           Patch(fc=C_CU, ec=E_CU, label="медь 18 мкм"),
           Patch(fc=C_NY, ec=E_NY, label="стойка М3 под ключ 5,5 (полиамид) на этой плате"),
           Patch(fill=False, ec=E_NY, ls=(0, (3, 2)), label="стойка под этой платой"),
           Line2D([], [], ls="", marker="o", ms=11, mfc=C_NY, mec=E_NY, label="головка винта М3 ⌀5,5 × 2,1"),
           Patch(fill=False, ec="k", ls=(0, (1.2, 1.2)), label="отверстие ⌀3,2 в меди шляпы под винт"),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_P8, mec=C_P8, label="штыри шляпы ⌀1,5 и перемычки ⌀0,8"),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_P3, mec=C_P3, label="штыри диска ⌀1,5"),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_PF, mec=C_PF, label="штырь питания ⌀1,3"),
           Line2D([], [], ls=(0, (6, 3)), color="#4a4a4a", label="контур другой платы")]
    fig_.legend(handles=hnd, loc="center", bbox_to_anchor=(0.5, 0.468), ncol=5, fontsize=9, frameon=False,
                handlelength=2.2, columnspacing=1.6)

    # --- (в) разрез по диагонали
    ax = axc
    q = math.sqrt(2.0)

    def chord(pts, cx, cy):
        """Полухорда шестиугольника вдоль диагонали (1, 1) через его центр."""
        u = (1 / q, 1 / q)
        best = None
        n = len(pts)
        for i in range(n):
            ax_, ay_ = pts[i][0] - cx, pts[i][1] - cy
            bx_, by_ = pts[(i + 1) % n][0] - cx, pts[(i + 1) % n][1] - cy
            dx, dy = bx_ - ax_, by_ - ay_
            den = u[0] * dy - u[1] * dx
            if abs(den) < 1e-12:
                continue
            tt = (ax_ * dy - ay_ * dx) / den
            ss = (ax_ * u[1] - ay_ * u[0]) / den
            if tt > 0 and -1e-9 <= ss <= 1 + 1e-9:
                best = tt if best is None else min(best, tt)
        return best

    def zz(h):
        return zt + h

    ax.set_aspect("equal")
    ax.set_xlim(-2.5, 84)
    ax.set_ylim(-5.0, 33.5)
    ax.xaxis.set_major_formatter(com)
    ax.yaxis.set_major_formatter(com)
    ax.set_xlabel("расстояние от центра по диагонали x = y, мм")
    ax.set_ylabel("z над гранью куба, мм")
    ax.set_title("Разрез по диагонали от центра к углу (масштаб по осям одинаковый, медь показана утолщённой линией)",
                 fontsize=11)
    ax.grid(True, lw=0.3, alpha=0.35)
    ax.add_patch(Rectangle((L.DEFAULT["d_h"] / 2, -2.0), 84, 2.0, fc=C_AL, ec="#6b717a", lw=0.8, zorder=1))
    ax.text(47, -1.0, "грань куба, Al 2, в центре отверстие ⌀20", ha="center", va="center", fontsize=8.5, zorder=2)
    sb = 50 * q
    ax.add_patch(Rectangle((-2.5, 0), sb + 2.5, zt, fc="#c9d7e8", ec="#5b6f8a", lw=0.8, zorder=2))
    scu = geo["gnd"] / 2 * q
    ax.plot([-2.5, scu], [zt + t / 2] * 2, color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    ax.add_patch(Rectangle((-2.5, zz(hs["h"])), sb + 2.5, hs["t"], fc=C_FR, ec=E_FR, lw=0.8, zorder=2))
    zc = zz(hat["h"]) + t / 2
    r_hole, s_sh = st["hat"]["hole_d"] / 2, st["hat"]["xy"] * q
    for a_, b_ in ((geo["r_hs"], s_sh - r_hole), (s_sh + r_hole, geo["a8"] / 2 * q)):
        ax.plot([a_, b_], [zc, zc], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    ax.plot([-2.5, -geo["r_hs"]], [zc, zc], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    sd = ds["rect"][1] * q
    ax.add_patch(Rectangle((-2.5, zz(ds["h"])), sd + 2.5, ds["t"], fc=C_FR, ec=E_FR, lw=0.8, zorder=2))
    zd = zz(disk["h"]) + t / 2
    ri, rw, rd = geo["r_i"], geo["r_i"] + geo["s_f"], geo["r_d"]
    for a_, b_ in ((-2.5, -rw), (-ri, ri), (rw, rd)):
        ax.plot([a_, b_], [zd, zd], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    s8, r8 = geo["p8"] * q, geo["d8p"] / 2
    ax.add_patch(Rectangle((s8 - r8, zt), 2 * r8, hat["h"] + tov, fc=C_P8, ec="none", zorder=4))
    ax.add_patch(Rectangle((-P["r_f"], zt + t + 0.5), 2 * P["r_f"], P["hf"] + tov - t - 0.5, fc=C_PF, ec="none", zorder=4))
    ax.plot([0, 0], [zt + t, zt + t + 0.5], color=C_PF, lw=1.0, ls=(0, (1, 1)), zorder=4)
    for lvl, z1, z2, zh in (("hat", zt + t, zz(hs["h"]), zz(hat["h"]) + t), ("disk", zz(hat["h"]) + t, zz(ds["h"]), zz(ds["h"] + ds["t"]))):
        c = st[lvl]
        cxy = c["xy"]
        sc = cxy * q
        w = chord(hexagon(cxy, cxy, c["s"]), cxy, cxy)
        ax.add_patch(Rectangle((sc - w, z1), 2 * w, z2 - z1, fc=C_NY, ec=E_NY, lw=1.0, hatch="////", zorder=4))
        ax.add_patch(Rectangle((sc - c["head_d"] / 2, zh), c["head_d"], c["head_h"], fc=C_NY, ec=E_NY, lw=1.0, zorder=4))

    def dim(x, z1, z2, txt, ext=()):
        ax.annotate("", (x, z1), (x, z2), arrowprops=dict(arrowstyle="<|-|>", lw=0.9, color="k", shrinkA=0, shrinkB=0,
                                                          mutation_scale=9))
        for xa, za in ext:
            ax.plot([xa, x + 0.8], [za, za], color="k", lw=0.6)
        ax.text(x + 0.9, 0.5 * (z1 + z2), txt, rotation=90, ha="left", va="center", fontsize=10.5, fontweight="bold")

    g1, g2 = gaps(P)
    dim(74.0, zt + t, zz(hs["h"]), fmt(g1, 1), ext=((scu, zt + t), (sb, zz(hs["h"]))))
    dim(46.0, zz(hat["h"]) + t, zz(ds["h"]), fmt(g2, 1), ext=((sd, zz(ds["h"])),))
    hz = zz(ds["h"] + ds["t"]) + st["disk"]["head_h"]

    def lab(txt, xy, xyt, ha="left", va="center"):
        ax.annotate(txt, xy, xyt, ha=ha, va=va, fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkA=2, shrinkB=0))

    lab("плата диска FR4 0,8 (60,56 × 60,56), сверху диск ⌀56,56", (16.0, zz(ds["h"]) + 0.4), (1.0, 29.0))
    lab("винты М3, головки ⌀5,5 × 2,1\n(под винтом на уровне шляпы отверстие ⌀3,2 в меди)",
        (st["disk"]["xy"] * q, hz), (53.0, 29.2), ha="center")
    ax.annotate("", (s_sh, zz(hat["h"]) + t + st["hat"]["head_h"]), (57.0, 27.6),
                arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkA=0, shrinkB=0))
    lab("плата шляпы FR4 0,8 (100 × 100),\nсверху медь шляпы 99 × 99", (20.0, zz(hs["h"])), (3.0, 12.3))
    lab("стойка М3 × 5 мама-мама, под ключ 5,5", (st["disk"]["xy"] * q - 2.0, 17.9), (5.0, 17.9))
    lab("стойка М3 × 14 мама-мама, под ключ 5,5", (s_sh - 2.2, 9.5), (37.5, 9.5))
    lab("штырь питания ⌀1,3", (0.5, 9.0), (3.0, 9.0))
    lab("штырь шляпы ⌀1,5", (s8 - 0.6, 6.6), (16.0, 6.6))
    lab("нижняя плата FR4 0,5 и прокладка 0,1 (в модели слой 0,6),\nсверху медь земли 99 × 99",
        (24.0, zt * 0.5), (3.0, 3.9))
    ax.text(0.98, 0.985, "верх меди диска z = %s, верх головок винтов z = %s" % (
        fmt(zz(disk["h"]) + t, 3), fmt(hz, 3)), transform=ax.transAxes, ha="right", va="top", fontsize=8.5)
    fig_.savefig(path, dpi=130)
    plt.close(fig_)
    print("рисунок:", path)


def _num(v):
    """Число без лишних нулей с десятичной запятой: 57,86; 10,222; 46; минус как в типографике."""
    s = ("%.3f" % float(v)).rstrip("0").rstrip(".")
    return s.replace(".", ",").replace("-", "−")


def geom_of(P):
    """Размеры меди, штырей, плат и стоек прямо по словарю P (листы, штыри, плиты) со сверкой с P["_geo"]."""
    geo, st = P["_geo"], P["_fs"]["stands"]
    hs, ds, hat, disk = parts(P)
    t = float(P["t_cu"])
    cuts = [s for s in P["sheets"] if s.get("g") == "hat" and s.get("cut")]
    win_f = [s["circ"][2] for s in cuts if abs(s["circ"][0]) < EPS and abs(s["circ"][1]) < EPS]
    win_j = sorted({round(s["circ"][2], 6) for s in cuts if s.get("role") != "hole_hat" and abs(s["circ"][0]) > EPS})
    holes = [s for s in cuts if s.get("role") == "hole_hat"]
    rings = [s for s in P["sheets"] if str(s.get("g", "")).startswith("jr") and not s.get("cut")]
    isl = [s for s in P["sheets"] if s.get("g") == "fIs" and not s.get("cut")]
    dwin = [s for s in P["sheets"] if s.get("g") == "disk" and s.get("cut")]
    pins8 = [it for it in P["pins"] if it["h1"] < EPS and abs(abs(it["x"]) - abs(it["y"])) < EPS and abs(it["x"]) > EPS]
    jump = [it for it in P["pins"] if it["h1"] < EPS and abs(it["y"]) < EPS]
    pins3 = [it for it in P["pins"] if it["h1"] > EPS]
    g = dict(L2=hs["rect"][1], L3=ds["rect"][1], t_hb=hs["t"], t_db=ds["t"], a8=hat["rect"][1],
             gnd=P["cu"][0]["rect"][1], r_hs=win_f[0], r_jwin=win_j[0], hole_r=holes[0]["circ"][2] if holes else 0.0,
             r_jr=rings[0]["circ"][2], jxy=sorted({(round(s["circ"][0], 6), round(s["circ"][1], 6)) for s in rings}),
             r_d=disk["circ"][2], r_i=isl[0]["circ"][2], r_iw=dwin[0]["circ"][2],
             p8=abs(pins8[0]["x"]), r8=pins8[0]["r"], rj=jump[0]["r"], rp3=math.hypot(pins3[0]["x"], pins3[0]["y"]),
             r3=pins3[0]["r"], n3=len(pins3), r_f=float(P["r_f"]), c_hat=float(st["hat"]["xy"]),
             c_disk=float(st["disk"]["xy"]), t_cu=t)
    chk = dict(L2=geo["L2"] / 2, a8=geo["a8"] / 2, gnd=geo["gnd"] / 2, r_hs=geo["r_hs"],
               r_jwin=geo["r_jr"] + geo["jwin"], r_jr=geo["r_jr"], r_d=geo["r_d"], r_i=geo["r_i"],
               r_iw=geo["r_i"] + geo["s_f"], p8=geo["p8"], r8=geo["d8p"] / 2, rj=geo["dj"] / 2, rp3=geo["rp3"],
               r3=geo["d3p"] / 2, L3=geo["r_d"] + 2.0, n3=geo["n3"])
    bad = ["%s: в P %s, в _geo %s" % (k, g[k], v) for k, v in chk.items() if abs(float(g[k]) - float(v)) > 1e-6]
    if len(pins8) != 4 or len(jump) != len(geo["jpos"]) or abs(g["hole_r"] * 2 - float(st["hat"]["hole_d"])) > 1e-6:
        bad.append("число штырей, перемычек или отверстий под винт не то")
    if bad:
        raise ValueError("размеры P и _geo расходятся: " + "; ".join(bad))
    return g


def figp(tag, path=None, title=None):
    """Рисунок плат варианта на стойках по его словарю P (по образцу fig): вид сверху на плату шляпы и на плату диска
    с размерами меди, положениями штырей и стоек, центр обеих плат увеличенно, разрез по диагонали с зазорами.
    Все числа на рисунке берутся из P (geom_of, gaps, уровни листов и плит)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, Patch, Polygon, Rectangle
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
    path = Path(path) if path else OUT / ("стойки_схема_%s.png" % tag)
    P = make(tag)
    st = P["_fs"]["stands"]
    if not st:
        raise ValueError("у варианта %s нет стоек" % tag)
    G = geom_of(P)
    Q = dict(L.DEFAULT, **P)
    zt, t, tov = L.ztop(Q), float(P["t_cu"]), L.T_OV
    hs, ds, hat, disk = parts(P)
    film = P.get("_film") or {}
    q = math.sqrt(2.0)
    n = _num
    C_FR, E_FR = "#d4e6c3", "#5f7f4c"
    C_CU, E_CU = "#e2a35e", "#9c5a22"
    C_NY, E_NY = "#f3ead0", "#7a6a3a"
    C_P8, C_P3, C_PF = "#3c3c3c", "#1f4e9a", "#c0392b"
    C_AL = "#b8bdc5"
    com = FuncFormatter(lambda x, pos=None: ("%g" % x).replace(".", ",").replace("-", "−"))
    arr = dict(arrowstyle="-", lw=0.7, color="k", shrinkA=2, shrinkB=0)

    fig_ = plt.figure(figsize=(17.5, 17.0))
    gs = fig_.add_gridspec(2, 3, width_ratios=[1.0, 1.0, 0.62], height_ratios=[1.0, 1.13], hspace=0.30,
                           wspace=0.17, left=0.045, right=0.99, top=0.95, bottom=0.035)
    axa, axb = fig_.add_subplot(gs[0, 0]), fig_.add_subplot(gs[0, 1])
    gd = gs[0, 2].subgridspec(2, 1, height_ratios=[12.0, 15.0], hspace=0.30)
    axd1, axd2 = fig_.add_subplot(gd[0]), fig_.add_subplot(gd[1])
    axc = fig_.add_subplot(gs[1, :])
    g1, g2 = gaps(P)
    fig_.suptitle(title or "Платы антенны на покупных стойках М3 из полиамида ПА66, зазоры между платами %s и %s мм"
                  % (fmt(g1, 1), fmt(g2, 1)), fontsize=14, y=0.985)

    pins8 = [(sx * G["p8"], sy * G["p8"]) for sx, sy in SIGNS]
    pins3 = [(it["x"], it["y"]) for it in P["pins"] if it["h1"] > EPS]

    def pins_top(ax, which):
        if "8" in which:
            for x, y in pins8:
                ax.add_patch(Circle((x, y), G["r8"], fc=C_P8, ec="none", zorder=6))
        if "3" in which:
            for x, y in pins3:
                ax.add_patch(Circle((x, y), G["r3"], fc=C_P3, ec="none", zorder=6))
        if "j" in which:
            for x, y in G["jxy"]:
                ax.add_patch(Circle((x, y), G["rj"], fc=C_P8, ec="none", zorder=7))
        ax.add_patch(Circle((0, 0), G["r_f"], fc=C_PF, ec="none", zorder=7))

    def hexes(ax, lvl, hidden):
        c = st[lvl]
        for sx, sy in SIGNS:
            pts = hexagon(sx * c["xy"], sy * c["xy"], c["s"])
            if hidden:
                ax.add_patch(Polygon(pts, closed=True, fill=False, ec=E_NY, lw=1.1, ls=(0, (3, 2)), zorder=4))
            else:
                ax.add_patch(Polygon(pts, closed=True, fc=C_NY, ec=E_NY, lw=1.1, zorder=5))

    def heads(ax, lvl, hole):
        c = st[lvl]
        for sx, sy in SIGNS:
            x, y = sx * c["xy"], sy * c["xy"]
            ax.add_patch(Circle((x, y), c["head_d"] / 2, fc=C_NY, ec=E_NY, lw=1.1, alpha=0.9, zorder=8))
            if hole:
                ax.add_patch(Circle((x, y), c["hole_d"] / 2, fill=False, ec="k", lw=0.9, ls=(0, (1.2, 1.2)), zorder=9))

    def frame(ax, title_, lim=56):
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        ax.xaxis.set_major_formatter(com)
        ax.yaxis.set_major_formatter(com)
        ax.set_xlabel("x, мм")
        ax.set_ylabel("y, мм")
        ax.set_title(title_, fontsize=11.5)
        ax.grid(True, lw=0.3, alpha=0.4)

    L2, L3 = G["L2"], G["L3"]
    # --- (а) плата шляпы
    ax = axa
    frame(ax, "Плата шляпы %s × %s, вид сверху (плата диска снята)" % (n(2 * L2), n(2 * L2)))
    ax.add_patch(Rectangle((-L2, -L2), 2 * L2, 2 * L2, fc=C_FR, ec=E_FR, lw=1.0, zorder=1))
    a8 = G["a8"]
    ax.add_patch(Rectangle((-a8, -a8), 2 * a8, 2 * a8, fc=C_CU, ec=E_CU, lw=0.8, zorder=2))
    ax.add_patch(Circle((0, 0), G["r_hs"], fc=C_FR, ec=E_CU, lw=0.6, zorder=3))
    for x, y in G["jxy"]:
        ax.add_patch(Circle((x, y), G["r_jwin"], fc=C_FR, ec=E_CU, lw=0.6, zorder=3))
        ax.add_patch(Circle((x, y), G["r_jr"], fc=C_CU, ec=E_CU, lw=0.6, zorder=4))
    hexes(ax, "hat", hidden=True)
    hexes(ax, "disk", hidden=False)
    pins_top(ax, "83j")
    heads(ax, "hat", hole=True)
    ax.add_patch(Rectangle((-L3, -L3), 2 * L3, 2 * L3, fill=False, ec="#4a4a4a", lw=1.0, ls=(0, (6, 3)), zorder=6))
    ch, cd, p8, rp3 = G["c_hat"], G["c_disk"], G["p8"], G["rp3"]
    ax.annotate("стойки 14 под платой\n(±%s; ±%s)" % (n(ch), n(ch)), (ch, ch), (ch - 13.0, ch - 7.4), ha="center",
                va="top", fontsize=9, arrowprops=dict(arr, shrinkB=9))
    ax.annotate("стойки 5 на меди шляпы\n(±%s; ±%s)" % (n(cd), n(cd)), (-cd, -cd), (-cd, -cd - 3.9), ha="center",
                va="top", fontsize=9)
    ax.annotate("штыри шляпы ⌀%s\n(±%s; ±%s)" % (n(2 * G["r8"]), n(p8), n(p8)), (p8, -p8), (4.5, -p8 + 2.5),
                ha="center", va="center", fontsize=9, arrowprops=dict(arr, shrinkB=1))
    ax.annotate("штыри диска на r %s" % n(rp3), (0, rp3), (1.6, rp3 + 2.1), ha="left", va="bottom", fontsize=9)
    ax.annotate("кольца (±7; 0)" if [round(abs(x), 6) for x, y in G["jxy"]] == [7.0, 7.0] else "кольца",
                (G["jxy"][-1][0], 0), (G["jxy"][-1][0], -G["r_jwin"] - 1.2), ha="center", va="top", fontsize=9)
    ax.text(0, -a8 + 3.0, "медь шляпы %s × %s, отверстия под винты ⌀%s" % (n(2 * a8), n(2 * a8),
                                                                       n(st["hat"]["hole_d"])),
            ha="center", va="bottom", fontsize=9)
    ax.text(-48.0, L2 + 1.3, "контур платы диска %s × %s штрихом" % (n(2 * L3), n(2 * L3)), fontsize=9, ha="left",
            va="bottom")

    # --- (б) плата диска
    ax = axb
    frame(ax, "Плата диска %s × %s, вид сверху" % (n(2 * L3), n(2 * L3)))
    ax.add_patch(Rectangle((-L2, -L2), 2 * L2, 2 * L2, fill=False, ec="#4a4a4a", lw=1.0, ls=(0, (6, 3)), zorder=1))
    ax.add_patch(Rectangle((-L3, -L3), 2 * L3, 2 * L3, fc=C_FR, ec=E_FR, lw=1.0, zorder=2))
    ax.add_patch(Circle((0, 0), G["r_d"], fc=C_CU, ec=E_CU, lw=0.8, zorder=3))
    ax.add_patch(Circle((0, 0), G["r_iw"], fc=C_FR, ec=E_CU, lw=0.6, zorder=4))
    ax.add_patch(Circle((0, 0), G["r_i"], fc=C_CU, ec=E_CU, lw=0.6, zorder=5))
    hexes(ax, "disk", hidden=True)
    pins_top(ax, "3")
    heads(ax, "disk", hole=False)
    ax.annotate("стойки 5 под платой\n(±%s; ±%s)" % (n(cd), n(cd)), (cd, cd), (cd + 6.0, cd + 9.5), ha="center",
                va="bottom", fontsize=9, arrowprops=dict(arr, shrinkB=3))
    ax.annotate("островок ⌀%s\nв окне ⌀%s" % (n(2 * G["r_i"]), n(2 * G["r_iw"])),
                (-G["r_i"] / q, -G["r_i"] / q), (-15.5, -12.0), ha="center", va="center", fontsize=9,
                arrowprops=dict(arr, shrinkA=3))
    ax.text(0, L3 + 0.8, "диск ⌀%s" % n(2 * G["r_d"]), ha="center", va="bottom", fontsize=9.5)
    ax.annotate("штыри диска ⌀%s на r %s" % (n(2 * G["r3"]), n(rp3)), (0, rp3), (1.6, rp3 + 2.1), ha="left",
                va="bottom", fontsize=9)
    ax.text(-48.0, L2 + 1.3, "контур платы шляпы %s × %s штрихом" % (n(2 * L2), n(2 * L2)), fontsize=9, ha="left",
            va="bottom")

    # --- центр плат увеличенно
    def dframe(ax, title_, ylim):
        ax.set_xlim(-10.5, 10.5)
        ax.set_ylim(-ylim, ylim)
        ax.set_aspect("equal")
        ax.xaxis.set_major_formatter(com)
        ax.yaxis.set_major_formatter(com)
        ax.set_title(title_, fontsize=10.5)
        ax.tick_params(labelsize=8)
        ax.grid(True, lw=0.3, alpha=0.4)

    ax = axd1
    dframe(ax, "Центр платы шляпы, увеличено", 6.0)
    ax.add_patch(Rectangle((-12, -8), 24, 16, fc=C_CU, ec="none", zorder=1))
    ax.add_patch(Circle((0, 0), G["r_hs"], fc=C_FR, ec=E_CU, lw=0.7, zorder=3))
    for x, y in G["jxy"]:
        ax.add_patch(Circle((x, y), G["r_jwin"], fc=C_FR, ec=E_CU, lw=0.7, zorder=3))
        ax.add_patch(Circle((x, y), G["r_jr"], fc=C_CU, ec=E_CU, lw=0.7, zorder=4))
        ax.add_patch(Circle((x, y), G["rj"], fc=C_P8, ec="none", zorder=5))
    ax.add_patch(Circle((0, 0), G["r_f"], fc=C_PF, ec="none", zorder=5))
    xr = G["jxy"][-1][0]
    dk = dict(fontsize=8.5, arrowprops=dict(arr, lw=0.6))
    ax.annotate("окно ⌀%s" % n(2 * G["r_hs"]), (0, G["r_hs"]), (0, 4.4), ha="center", va="center", **dk)
    ax.annotate("штырь питания ⌀%s" % n(2 * G["r_f"]), (0, -G["r_f"]), (0, -5.0), ha="center", va="center", **dk)
    ax.annotate("кольцо ⌀%s\nв окне ⌀%s" % (n(2 * G["r_jr"]), n(2 * G["r_jwin"])),
                (xr + G["r_jr"] * 0.5, G["r_jr"] * 0.866), (xr, 4.2), ha="center", va="center", **dk)
    ax.annotate("перемычка ⌀%s" % n(2 * G["rj"]), (xr, -G["rj"]), (xr, -3.7), ha="center", va="center", **dk)
    ax.annotate("кольца в (±%s; 0)" % n(xr), (-xr, -G["r_jwin"]), (-xr, -3.7), ha="center", va="center", **dk)

    ax = axd2
    dframe(ax, "Центр платы диска, увеличено", 7.5)
    ax.add_patch(Rectangle((-12, -9), 24, 18, fc=C_CU, ec="none", zorder=1))
    ax.add_patch(Circle((0, 0), G["r_iw"], fc=C_FR, ec=E_CU, lw=0.7, zorder=3))
    ax.add_patch(Circle((0, 0), G["r_i"], fc=C_CU, ec=E_CU, lw=0.7, zorder=4))
    ax.add_patch(Circle((0, 0), G["r_f"], fc=C_PF, ec="none", zorder=5))
    gap_w = G["r_iw"] - G["r_i"]
    ax.annotate("окно ⌀%s, зазор %s" % (n(2 * G["r_iw"]), n(gap_w)), (G["r_i"] * 0.5 + gap_w * 0.25,
                                                                     (G["r_i"] + gap_w * 0.5) * 0.866),
                (2.0, 6.6), ha="center", va="center", **dk)
    ax.text(0, 2.6, "островок ⌀%s" % n(2 * G["r_i"]), ha="center", va="center", fontsize=8.5, zorder=6)
    ax.annotate("штырь питания ⌀%s,\nпайка на островок" % n(2 * G["r_f"]), (0, -G["r_f"]), (0, -2.5),
                ha="center", va="center", zorder=6, **dk)
    ax.text(0, -6.6, "медь диска вокруг", ha="center", va="center", fontsize=8.5, zorder=6)

    hnd = [Patch(fc=C_FR, ec=E_FR, label="FR4 платы"),
           Patch(fc=C_CU, ec=E_CU, label="медь %s мкм" % n(1000 * t)),
           Patch(fc=C_NY, ec=E_NY, label="стойка М3 под ключ %s (полиамид) на этой плате" % n(st["disk"]["s"])),
           Patch(fill=False, ec=E_NY, ls=(0, (3, 2)), label="стойка под этой платой"),
           Line2D([], [], ls="", marker="o", ms=11, mfc=C_NY, mec=E_NY,
                  label="головка винта М3 ⌀%s × %s" % (n(st["hat"]["head_d"]), n(st["hat"]["head_h"]))),
           Patch(fill=False, ec="k", ls=(0, (1.2, 1.2)), label="отверстие ⌀%s в меди шляпы под винт" %
                 n(st["hat"]["hole_d"])),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_P8, mec=C_P8,
                  label="штыри шляпы ⌀%s и перемычки ⌀%s" % (n(2 * G["r8"]), n(2 * G["rj"]))),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_P3, mec=C_P3, label="штыри диска ⌀%s" % n(2 * G["r3"])),
           Line2D([], [], ls="", marker="o", ms=6, mfc=C_PF, mec=C_PF, label="штырь питания ⌀%s" % n(2 * G["r_f"])),
           Line2D([], [], ls=(0, (6, 3)), color="#4a4a4a", label="контур другой платы")]

    # --- (в) разрез по диагонали
    ax = axc

    def chord(pts, cx, cy):
        """Полухорда шестиугольника вдоль диагонали (1, 1) через его центр."""
        u = (1 / q, 1 / q)
        best = None
        m = len(pts)
        for i in range(m):
            ax_, ay_ = pts[i][0] - cx, pts[i][1] - cy
            bx_, by_ = pts[(i + 1) % m][0] - cx, pts[(i + 1) % m][1] - cy
            dx, dy = bx_ - ax_, by_ - ay_
            den = u[0] * dy - u[1] * dx
            if abs(den) < 1e-12:
                continue
            tt = (ax_ * dy - ay_ * dx) / den
            ss = (ax_ * u[1] - ay_ * u[0]) / den
            if tt > 0 and -1e-9 <= ss <= 1 + 1e-9:
                best = tt if best is None else min(best, tt)
        return best

    def zz(h):
        return zt + h

    ax.set_aspect("equal")
    ax.set_xlim(-2.5, 84)
    ax.set_ylim(-5.0, 33.5)
    ax.xaxis.set_major_formatter(com)
    ax.yaxis.set_major_formatter(com)
    ax.set_xlabel("расстояние от центра по диагонали x = y, мм")
    ax.set_ylabel("z над гранью куба, мм")
    ax.set_title("Разрез по диагонали от центра к углу (масштаб по осям одинаковый, медь показана утолщённой линией)",
                 fontsize=11.5)
    ax.grid(True, lw=0.3, alpha=0.35)
    ax.add_patch(Rectangle((Q["d_h"] / 2, -Q["t_w"]), 84, Q["t_w"], fc=C_AL, ec="#6b717a", lw=0.8, zorder=1))
    ax.text(47, -Q["t_w"] / 2, "грань куба, %s %s, в центре отверстие ⌀%s" % (Q["cube_mat"], n(Q["t_w"]), n(Q["d_h"])),
            ha="center", va="center", fontsize=9, zorder=2)
    sb = float(Q["Lp"]) / 2 * q
    ax.add_patch(Rectangle((-2.5, 0), sb + 2.5, zt, fc="#c9d7e8", ec="#5b6f8a", lw=0.8, zorder=2))
    scu = G["gnd"] * q
    ax.plot([-2.5, scu], [zt + t / 2] * 2, color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    ax.add_patch(Rectangle((-2.5, zz(hs["h"])), L2 * q + 2.5, hs["t"], fc=C_FR, ec=E_FR, lw=0.8, zorder=2))
    zc = zz(hat["h"]) + t / 2
    r_hole, s_sh = st["hat"]["hole_d"] / 2, ch * q
    for a_, b_ in ((G["r_hs"], s_sh - r_hole), (s_sh + r_hole, a8 * q)):
        ax.plot([a_, b_], [zc, zc], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    ax.plot([-2.5, -G["r_hs"]], [zc, zc], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    sd = L3 * q
    ax.add_patch(Rectangle((-2.5, zz(ds["h"])), sd + 2.5, ds["t"], fc=C_FR, ec=E_FR, lw=0.8, zorder=2))
    zd = zz(disk["h"]) + t / 2
    ri, rw, rd = G["r_i"], G["r_iw"], G["r_d"]
    for a_, b_ in ((-2.5, -rw), (-ri, ri), (rw, rd)):
        ax.plot([a_, b_], [zd, zd], color=E_CU, lw=2.4, solid_capstyle="butt", zorder=3)
    s8, r8 = p8 * q, G["r8"]
    it8 = [it for it in P["pins"] if it["h1"] < EPS and abs(abs(it["x"]) - abs(it["y"])) < EPS and abs(it["x"]) > EPS][0]
    ax.add_patch(Rectangle((s8 - r8, zz(it8["h1"])), 2 * r8, it8["h2"] - it8["h1"] + tov, fc=C_P8, ec="none",
                           zorder=4))
    zp = zt + t + float(Q["g_port"])
    ax.add_patch(Rectangle((-G["r_f"], zp), 2 * G["r_f"], zt + P["hf"] + tov - zp, fc=C_PF, ec="none", zorder=4))
    ax.plot([0, 0], [zt + t, zp], color=C_PF, lw=1.0, ls=(0, (1, 1)), zorder=4)
    for lvl, z1, z2, zh in (("hat", zt + t, zz(hs["h"]), zz(hat["h"]) + t),
                            ("disk", zz(hat["h"]) + t, zz(ds["h"]), zz(ds["h"] + ds["t"]))):
        c = st[lvl]
        cxy = c["xy"]
        sc = cxy * q
        w = chord(hexagon(cxy, cxy, c["s"]), cxy, cxy)
        ax.add_patch(Rectangle((sc - w, z1), 2 * w, z2 - z1, fc=C_NY, ec=E_NY, lw=1.0, hatch="////", zorder=4))
        ax.add_patch(Rectangle((sc - c["head_d"] / 2, zh), c["head_d"], c["head_h"], fc=C_NY, ec=E_NY, lw=1.0, zorder=4))

    def dim(x, z1, z2, txt, ext=()):
        ax.annotate("", (x, z1), (x, z2), arrowprops=dict(arrowstyle="<|-|>", lw=0.9, color="k", shrinkA=0, shrinkB=0,
                                                          mutation_scale=9))
        for xa, za in ext:
            ax.plot([xa, x + 0.8], [za, za], color="k", lw=0.6)
        ax.text(x + 0.9, 0.5 * (z1 + z2), txt, rotation=90, ha="left", va="center", fontsize=11, fontweight="bold")

    dim(74.0, zt + t, zz(hs["h"]), fmt(g1, 1), ext=((scu, zt + t), (L2 * q, zz(hs["h"]))))
    dim(cd * q + 7.0, zz(hat["h"]) + t, zz(ds["h"]), fmt(g2, 1), ext=((sd, zz(ds["h"])),))
    hz = zz(ds["h"] + ds["t"]) + st["disk"]["head_h"]

    def lab(txt, xy, xyt, ha="left", va="center"):
        ax.annotate(txt, xy, xyt, ha=ha, va=va, fontsize=9.5, arrowprops=arr)

    lab("плата диска FR4 %s (%s × %s), сверху диск ⌀%s" % (n(ds["t"]), n(2 * L3), n(2 * L3), n(2 * rd)),
        (16.0, zz(ds["h"]) + 0.4), (1.0, 29.0))
    lab("винты М3, головки ⌀%s × %s\n(под винтом на уровне шляпы отверстие ⌀%s в меди)" % (
        n(st["disk"]["head_d"]), n(st["disk"]["head_h"]), n(st["hat"]["hole_d"])), (cd * q, hz), (55.0, 29.2),
        ha="center")
    ax.annotate("", (s_sh, zz(hat["h"]) + t + st["hat"]["head_h"]), (59.0, 27.6),
                arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkA=0, shrinkB=0))
    lab("плата шляпы FR4 %s (%s × %s),\nсверху медь шляпы %s × %s" % (n(hs["t"]), n(2 * L2), n(2 * L2), n(2 * a8),
                                                                    n(2 * a8)), (20.0, zz(hs["h"])), (3.0, 12.3))
    lab("стойка М3 × %s мама-мама, под ключ %s" % (n(st["disk"]["L"]), n(st["disk"]["s"])),
        (cd * q - 2.0, 17.9), (5.0, 17.9))
    lab("стойка М3 × %s мама-мама, под ключ %s" % (n(st["hat"]["L"]), n(st["hat"]["s"])), (s_sh - 2.2, 9.5),
        (37.5, 9.5))
    lab("штырь питания ⌀%s" % n(2 * G["r_f"]), (0.5, 9.0), (3.0, 9.0))
    lab("штырь шляпы ⌀%s в (±%s; ±%s)" % (n(2 * r8), n(p8), n(p8)), (s8 - 0.6, 6.6), (12.5, 6.6))
    lab("нижняя плата FR4 %s и прокладка %s (в модели слой %s),\nсверху медь земли %s × %s" % (
        n(film.get("t_board", 0.5)), n(film.get("t_film", 0.1)), n(P["t_p"]), n(2 * G["gnd"]), n(2 * G["gnd"])),
        (24.0, zt * 0.5), (3.0, 3.9))
    ax.text(0.985, 0.985, "верх меди диска z = %s, верх штырей z = %s, верх головок винтов z = %s" % (
        fmt(zz(disk["h"]) + t, 3), fmt(zt + max(it["h2"] for it in P["pins"]) + tov, 3), fmt(hz, 3)),
        transform=ax.transAxes, ha="right", va="top", fontsize=9)
    for a_ in (axa, axb, axd1, axd2, axc):
        a_.apply_aspect()
    ya = min(axa.get_position().y0, axb.get_position().y0, axd2.get_position().y0)
    yc = axc.get_position().y1
    fig_.legend(handles=hnd, loc="center", bbox_to_anchor=(0.5, 0.5 * ((ya - 0.03) + (yc + 0.02))), ncol=5,
                fontsize=9.5, frameon=False, handlelength=2.2, columnspacing=1.6)
    fig_.savefig(path, dpi=120)
    plt.close(fig_)
    print("рисунок:", path)
    return G


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    if cmd == "show":
        print(json.dumps(make(args[0]), ensure_ascii=False, indent=1))
    elif cmd == "check":     # финалист для сравнения с теми же размерами меди p, что у варианта (как в build)
        nb = 0
        for tg in args or TAGS:
            nb += len(check(tg)[1])
        sys.exit(1 if nb else 0)
    elif cmd == "tolvars":   # tolvars ТЕГ_ИТОГА [--force]
        tolvars(args[0], force="--force" in sys.argv)
    elif cmd == "tnote":
        tnote(args)
    elif cmd == "tconv":
        sys.exit(tconv(args, force="--force" in sys.argv))
    elif cmd == "heights":
        print(heights(args))
    elif cmd == "build":
        build(args, force="--force" in sys.argv)
    elif cmd == "icheck":
        icheck_cmd(args)
    elif cmd == "fig":
        fig()
    elif cmd == "figp":       # figp ТЕГ [файл.png] ["заголовок"]
        figp(args[0], args[1] if len(args) > 1 else None, args[2] if len(args) > 2 else None)
    elif cmd == "chainargs":  # chainargs [ТЕГ ...] [--noff]
        sys.exit(1 if chainargs(args or None, noff="--noff" in sys.argv)[1] else 0)
    elif cmd == "rules":
        nb = 0
        for tg in args:
            P = make(tg)
            rm, rb = fs_rules(P)
            print("== %s p = %s" % (tg, P["_fs"]["p"]))
            print("\n".join("  " + x for x in rm))
            print("  НАРУШЕНИЯ: " + "; ".join(rb) if rb else "  нарушений нет")
            nb += len(rb)
        sys.exit(1 if nb else 0)
    elif cmd == "note":
        note(args)
    elif cmd == "addvar":     # addvar ТЕГ p8,r_d,r_i,r_jr,rp3,g2 сухой|обычный|влажный "что менялось" [--force]
        addvar(args[0], [float(x) for x in args[1].split(",")], args[2], args[3], force="--force" in sys.argv)
    else:
        print(__doc__)
