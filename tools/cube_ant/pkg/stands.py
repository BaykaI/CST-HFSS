# -*- coding: utf-8 -*-
r"""Исполнение антенны на покупных стойках М3 (серия FS_, C:\WORK\cube_ant\fdretune\fs.py): общие данные генераторов
пакета (gen_pcb, gen_drw, gen_cst, gen_doc) и сборщика make_package_cube.py. Только params, без CST и matplotlib.

Признак исполнения: в params есть сводка "_fs" (её пишет fs.py). Тогда в slabs, кроме двух плат (без ключа role), лежат
тела стоек и головок винтов с ключом role: st_hat и head_hat (уровень шляпы), st_disk и head_disk (уровень диска), а в
листе меди шляпы (группа hat) вырезы role hole_hat под винты. Стойки и головки в модели из полиамида (ε и tgδ из
_fs.nylon), стержни винтов и отверстия в FR4 под винты в модели не заданы (FR4 сплошной).

Правила производства этого исполнения (их нет в модели, они перечислены в README чертежей и в паспорте):
  * отверстия под винты М3 в платах шляпы и диска ⌀DRILL неметаллизированные (в нижней плате отверстий под стойки нет,
    стойка шляпы стоит торцом на меди нижней платы, стойка диска на меди шляпы);
  * вокруг отверстия под винт медь шляпы отступает от его края на CLR_NPTH (у Резонита отступ элементов топологии от
    неметаллизированного отверстия на всех слоях не меньше 0,2 мм, «Технологические возможности производства»,
    rezonit.ru, 29.11.2026). В модели окно в меди шляпы ⌀DRILL, в изделии ⌀DRILL + 2 CLR_NPTH (pcb_params);
  * винты покупные М3 с цилиндрической головкой из полиамида (SCREW), длина одна на оба уровня, наибольшая из ряда
    SCREW["lengths"], при которой конец винта не доходит до нижнего торца стойки на SCREW_MARGIN и в резьбе стойки
    остаётся не меньше SCREW_ENGAGE_MIN;
  * стойки покупные шестигранные М3 мама-мама из полиамида ПА66 под ключ _fs.stands.*.s (STANDOFF, примеры марок).
Обозначения деталей нового исполнения (DES_FS) и прежнего исполнения на втулках PEEK (DES_PEEK) по ПРАВИЛА_КД.md,
семейство cube_ant; rules_pairs() берёт из строки семейства пары (наименование, код) нужного исполнения.
"""
import copy
import math
import re
from pathlib import Path

KEY = "_fs"
ROLES = ("st_hat", "head_hat", "st_disk", "head_disk")
HOLE_ROLE = "hole_hat"
DRILL = 3.2                 # отверстие под винт М3 в платах шляпы и диска (неметаллизированное)
CLR_NPTH = 0.2              # отступ меди от неметаллизированного отверстия (Резонит, не меньше 0,2 мм)
SCREW = dict(thread="М3", d=3.0, head_d=5.5, head_k=2.0, std="DIN 84 (ISO 1207)", mat="полиамид ПА66",
             lengths=(3, 4, 5, 6, 8, 10, 12, 14, 16, 20))   # винт М3 с цилиндрической головкой, ⌀5,5 × 2,0 наибольшие
SCREW_MARGIN = 0.5          # конец винта не доходит до нижнего торца стойки не меньше чем на 0,5 мм
SCREW_ENGAGE_MIN = 3.0      # длина свинчивания с резьбой стойки не меньше одного диаметра резьбы
STANDOFF = dict(mat="полиамид ПА66", thread="М3", kind="мама-мама",
                example={14.0: "Essentra MTS-14", 5.0: "Essentra CBTS010A"},
                tol_note="допуск длины по документации изготовителя стоек",
                tol_known={14.0: ("серии Essentra MTS", 0.25)})   # длины 5 мм в серии MTS нет, допуск CBTS не найден
NYLON_CST = "Polyamide_PA66"  # имя материала полиамида в макросе CST (в проекте расчёта cubelib назвал его DielN)
RHO_PA = 1.14e-3            # плотность полиамида ПА66, г/мм³ (для массы сборки)
RULES = Path(r"C:\WORK\gostlib\ПРАВИЛА_КД.md")

# обозначения деталей (ПРАВИЛА_КД.md, семейство cube_ant): %d в кодах плат - 6-я цифра по ширине платы
DES_PEEK = {"asm": "МГТУ.464656.561", "bot": "МГТУ.75875%d.562", "hat": "МГТУ.75875%d.563", "disk": "МГТУ.75875%d.564",
            "pin_hat": "МГТУ.715111.565", "pin_disk": "МГТУ.715111.566", "jump": "МГТУ.715111.567",
            "feed": "МГТУ.715111.568", "sl_hat": "МГТУ.713141.569", "sl_disk": "МГТУ.713141.570",
            "film": "МГТУ.754142.571"}
DES_FS = {"asm": "МГТУ.464656.572", "bot": "МГТУ.75875%d.573", "hat": "МГТУ.75875%d.574", "disk": "МГТУ.75875%d.575",
          "pin_hat": "МГТУ.715111.576", "pin_disk": "МГТУ.715111.577", "jump": "МГТУ.715111.578",
          "feed": "МГТУ.715111.579", "film": "МГТУ.754142.571"}
# исполнение под колпаком PETG (09.12, блок 581-599): медь и штыри шляпы ⌀2 подстроены под колпак, юбку и воротник;
# колпак, юбка и воротник - отдельные детали, установка на ящик по монтажному чертежу антенны (МЧ)
DES_CAP = {"asm": "МГТУ.464656.581", "bot": "МГТУ.75875%d.582", "hat": "МГТУ.75875%d.583", "disk": "МГТУ.75875%d.584",
           "pin_hat": "МГТУ.715111.585", "pin_disk": "МГТУ.715111.586", "jump": "МГТУ.715111.587",
           "feed": "МГТУ.715111.588", "film": "МГТУ.754142.571", "cap": "МГТУ.468584.589", "skirt": "МГТУ.741124.590",
           "collar": "МГТУ.741124.591"}
# исполнение под колпаком с упорами прижима (09.12, вариант крепления б): колпак с 4 упорами и бамперами прижимает
# антенну к грани, медь подстроена заново; штыри, прокладка, юбка и воротник прежние
DES_CAPS = {k: v for k, v in dict(DES_CAP, asm="МГТУ.464656.592", bot="МГТУ.75875%d.593", hat="МГТУ.75875%d.594",
                                    disk="МГТУ.75875%d.595", cap="МГТУ.468584.596",
                                    frame="МГТУ.741124.597").items() if k != "collar"}   # без воротника (09.12)
REG = {"peek": (562, 563, 564), "fs": (573, 574, 575), "cap": (582, 583, 584), "caps": (593, 594, 595)}   # номера плат нижней, шляпы, диска


def on(P):
    return bool((P or {}).get(KEY))


def _g(v):
    return ("%g" % float(v)).replace(".", ",")


def tol_text(Ls, paren=True):
    """Допуск длины стоек длин Ls для текстов: общая фраза и известный допуск серии (только где он найден).
    paren=False - уточнение через запятую (для фраз, которые уже стоят в скобках)."""
    Ls = [float(L) for L in Ls]
    kn = [(L, STANDOFF["tol_known"][round(L, 3)]) for L in Ls if round(L, 3) in STANDOFF["tol_known"]]
    if not kn:
        return STANDOFF["tol_note"]
    one = len(Ls) == 1
    ks = ", ".join(("у %s ±%s мм" % (s, _g(t))) if one else ("у стоек %s мм %s ±%s мм" % (_g(L), s, _g(t)))
                   for L, (s, t) in kn)
    return STANDOFF["tol_note"] + ((" (%s)" % ks) if paren else (", " + ks))


def tol_known_min(Ls):
    """Наименьший известный допуск длины среди стоек длин Ls, мм (None, если ни у одной не найден)."""
    v = [STANDOFF["tol_known"][round(float(L), 3)][1] for L in Ls if round(float(L), 3) in STANDOFF["tol_known"]]
    return min(v) if v else None


def cap_on(P):
    """Исполнение под колпаком: в params.xb есть тела группы cap (колпак PETG)."""
    return any(it.get("g") == "cap" for it in ((P or {}).get("xb") or []))


def exe(P):
    """Ключ исполнения: cap (под колпаком, на стойках), fs (на стойках), peek (на втулках, устарело)."""
    return "cap" if (on(P) and cap_on(P)) else ("fs" if on(P) else "peek")


def col_on(P):
    """На ящике металлический воротник: в params.xb есть тела группы col."""
    return any(it.get("g") == "col" for it in ((P or {}).get("xb") or []))


def stops_on(P):
    """Колпак с упорами прижима: в params.xb есть тела группы stop."""
    return any(it.get("g") == "stop" for it in ((P or {}).get("xb") or []))


def kind(P):
    """Как exe, но исполнение под колпаком с упорами - caps."""
    e = exe(P)
    return "caps" if (e == "cap" and stops_on(P)) else e


def des_cap(P):
    return DES_CAPS if stops_on(P) else DES_CAP


def reg(P, sti=True):
    return REG[kind(P) if sti else "peek"]


def des_table(P):
    return {"cap": des_cap(P), "fs": DES_FS, "peek": DES_PEEK}[exe(P)]


def board_slabs(P):
    """Платы (slabs без role) по возрастанию высоты: [(индекс в slabs, slab)]."""
    return sorted([(k, s) for k, s in enumerate((P or {}).get("slabs") or []) if not s.get("role")],
                  key=lambda ks: float(ks[1]["h"]))


def _center(pts):
    a = [(float(x), float(y)) for x, y in pts]
    return sum(p[0] for p in a) / len(a), sum(p[1] for p in a) / len(a)


def _apothem(pts, c):
    a = [(float(x), float(y)) for x, y in pts]
    best = 1e9
    for (x1, y1), (x2, y2) in zip(a, a[1:] + a[:1]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 1e-12:
            best = min(best, abs((x2 - x1) * (y1 - c[1]) - (x1 - c[0]) * (y2 - y1)) / L)
    return best


def hex_halfwidth(pts, u):
    """Расстояние от центра многоугольника до его границы в направлении u (единичный вектор)."""
    c = _center(pts)
    a = [(float(x) - c[0], float(y) - c[1]) for x, y in pts]
    best = None
    for (x1, y1), (x2, y2) in zip(a, a[1:] + a[:1]):
        ex, ey = x2 - x1, y2 - y1
        den = u[0] * ey - u[1] * ex                 # t·u = p1 + s·e по правилу Крамера
        if abs(den) < 1e-12:
            continue
        t = (x1 * ey - y1 * ex) / den
        s = (u[1] * x1 - u[0] * y1) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


def info(P):
    """Сведения исполнения на стойках по params или None. Уровни h от z_top (как в params), позиции стоек и головок,
    отверстия под винты, выбранный винт, проблемы сверки (список problems, пустой - всё сходится)."""
    fs = (P or {}).get(KEY)
    if not fs:
        return None
    pr = []
    tcu = float(P.get("t_cu", 0.035))
    bs = board_slabs(P)
    if len(bs) != 2:
        return dict(problems=["плат в slabs без role %d, ожидались 2 (шляпы и диска)" % len(bs)], fs=fs)
    (kh, hat), (kd, disk) = bs
    hb0, ht = float(hat["h"]), float(hat["t"])
    db0, dt = float(disk["h"]), float(disk["t"])
    gap1, gap2 = hb0 - tcu, db0 - (hb0 + ht + tcu)
    ny = fs.get("nylon") or {}
    out = dict(fs=fs, problems=pr, tcu=tcu, gap1=gap1, gap2=gap2, hat_slab=kh, disk_slab=kd,
               nylon=dict(eps=float(ny.get("eps", 0)), tand=float(ny.get("tand", 0)), state=ny.get("state", "")),
               levels={})
    for nm, g in (("gap1", gap1), ("gap2", gap2)):
        if fs.get(nm) is not None and abs(float(fs[nm]) - g) > 1e-6:
            pr.append("%s по уровням плат %.4f, в _fs %s" % (nm, g, fs[nm]))
    slabs = P.get("slabs") or []
    cut_holes = [s for s in P.get("sheets") or [] if s.get("role") == HOLE_ROLE]
    for key, st_role, hd_role, z_st, z_top, z_head in (
            ("hat", "st_hat", "head_hat", tcu, hb0, hb0 + ht + tcu),
            ("disk", "st_disk", "head_disk", hb0 + ht + tcu, db0, db0 + dt)):
        S = (fs.get("stands") or {}).get(key) or {}
        sts = [(k, s) for k, s in enumerate(slabs) if s.get("role") == st_role]
        hds = [(k, s) for k, s in enumerate(slabs) if s.get("role") == hd_role]
        if len(sts) != 4 or len(hds) != 4:
            pr.append("%s: стоек %d, головок %d, ожидалось по 4" % (key, len(sts), len(hds)))
        xy, afs, Rs, Ls, z0s = [], [], [], [], []
        for k, s in sts:
            if "poly" not in s:
                pr.append("%s: стойка slabs[%d] не многоугольник" % (key, k))
                continue
            c = _center(s["poly"])
            xy.append(c)
            afs.append(2 * _apothem(s["poly"], c))
            Rs.append(max(math.hypot(float(x) - c[0], float(y) - c[1]) for x, y in s["poly"]))
            Ls.append(float(s["t"]))
            z0s.append(float(s["h"]))
            for nm in ("eps", "tand"):
                if abs(float(s.get(nm, -1)) - out["nylon"][nm]) > 1e-9:
                    pr.append("%s: стойка slabs[%d] %s %s, у полиамида _fs %s" % (key, k, nm, s.get(nm),
                                                                                 out["nylon"][nm]))
        hxy, hd, hk, hz = [], [], [], []
        for k, s in hds:
            if "circ" not in s:
                pr.append("%s: головка slabs[%d] не круг" % (key, k))
                continue
            c = [float(v) for v in s["circ"]]
            hxy.append((c[0], c[1]))
            hd.append(2 * c[2])
            hk.append(float(s["t"]))
            hz.append(float(s["h"]))
            for nm in ("eps", "tand"):
                if abs(float(s.get(nm, -1)) - out["nylon"][nm]) > 1e-9:
                    pr.append("%s: головка slabs[%d] %s %s, у полиамида _fs %s" % (key, k, nm, s.get(nm),
                                                                                  out["nylon"][nm]))
        a = float(S.get("xy", 0))
        exp_xy = sorted((sx * a, sy * a) for sx in (-1, 1) for sy in (-1, 1))
        if sorted((round(x, 4), round(y, 4)) for x, y in xy) != sorted((round(x, 4), round(y, 4)) for x, y in exp_xy):
            pr.append("%s: центры стоек %s, по _fs (±%s; ±%s)" % (key, sorted(xy), a, a))
        if sorted((round(x, 4), round(y, 4)) for x, y in hxy) != sorted((round(x, 4), round(y, 4)) for x, y in xy):
            pr.append("%s: головки винтов не над стойками" % key)
        L = Ls[0] if Ls else 0.0
        af = afs[0] if afs else 0.0
        for nm, vals, ref in (("длина стойки", Ls, S.get("L")), ("размер под ключ", afs, S.get("s")),
                              ("⌀ головки", hd, S.get("head_d")), ("высота головки", hk, S.get("head_h"))):
            if not vals or ref is None or max(abs(v - float(ref)) for v in vals) > 1e-4:
                pr.append("%s: %s %s, в _fs %s" % (key, nm, sorted(set(round(v, 4) for v in vals)), ref))
        if z0s and max(abs(z - z_st) for z in z0s) > 1e-6:
            pr.append("%s: низ стоек на %s, ожидался верх меди на %.4f" % (key, sorted(set(z0s)), z_st))
        if Ls and max(abs(z + l - z_top) for z, l in zip(z0s, Ls)) > 1e-6:
            pr.append("%s: верх стоек не на низе платы (%.4f)" % (key, z_top))
        if hz and max(abs(z - z_head) for z in hz) > 1e-6:
            pr.append("%s: головки на %s, ожидалось %.4f" % (key, sorted(set(hz)), z_head))
        gap = gap1 if key == "hat" else gap2
        if abs(L - gap) > 1e-6:
            pr.append("%s: длина стойки %s не равна зазору %.4f" % (key, L, gap))
        plate = (ht + tcu) if key == "hat" else dt       # под головкой: FR4 платы и медь (у платы диска меди там нет)
        hole_cu = None
        if key == "hat":
            hc = sorted((round(float(s["circ"][0]), 4), round(float(s["circ"][1]), 4)) for s in cut_holes)
            if hc != sorted((round(x, 4), round(y, 4)) for x, y in exp_xy):
                pr.append("hat: вырезы меди под винты %s не над стойками" % hc)
            rr = sorted({round(2 * float(s["circ"][2]), 4) for s in cut_holes})
            if len(rr) != 1:
                pr.append("hat: диаметры вырезов меди под винты %s" % rr)
            hole_cu = rr[0] if rr else None
            if hole_cu is not None and S.get("hole_d") and abs(hole_cu - float(S["hole_d"])) > 1e-6:
                pr.append("hat: вырез меди ⌀%s, в _fs %s" % (hole_cu, S["hole_d"]))
        out["levels"][key] = dict(key=key, n=len(sts), xy=sorted(xy, key=lambda q: (-q[1], q[0])), L=L, s=af,
                                  R=max(Rs) if Rs else 0.0, head_d=hd[0] if hd else 0.0, head_k=hk[0] if hk else 0.0,
                                  z0=z_st, z1=z_top, head_z0=z_head, plate=plate, hole_cu=hole_cu,
                                  slabs=[k for k, _ in sts], head_slabs=[k for k, _ in hds],
                                  example=STANDOFF["example"].get(round(L, 3)))
    # винт: одна длина на оба уровня
    lv = out["levels"]
    if len(lv) == 2:
        lim = min(v["L"] + v["plate"] - SCREW_MARGIN for v in lv.values())
        cand = [x for x in SCREW["lengths"] if x <= lim + 1e-9]
        if not cand:
            pr.append("нет винта из ряда длин %s короче %.3f" % (list(SCREW["lengths"]), lim))
            Ls_ = None
        else:
            Ls_ = float(max(cand))
        out["screw"] = dict(SCREW, L=Ls_, n=sum(v["n"] for v in lv.values()), lim=lim)
        for v in lv.values():
            v["engage"] = (Ls_ - v["plate"]) if Ls_ else None
            v["tip_gap"] = (v["L"] - v["engage"]) if Ls_ else None
            if Ls_ and v["engage"] < SCREW_ENGAGE_MIN - 1e-9:
                pr.append("%s: винт М3×%g входит в стойку на %.3f мм, меньше %s" % (v["key"], Ls_, v["engage"],
                                                                                 SCREW_ENGAGE_MIN))
    return out


def problems(P):
    I = info(P)
    return None if I is None else I["problems"]


def pcb_params(P):
    """params для меди изделия: вырезы меди шляпы под винты (role hole_hat) больше на CLR_NPTH по радиусу. -> (P или
    копия, dict(n, d_model, d_cu, area мм² снятой меди всего)). Без исполнения на стойках P без изменений."""
    if not on(P):
        return P, None
    Q = copy.deepcopy(P)
    n, dm, dc = 0, None, None
    for s in Q.get("sheets") or []:
        if s.get("role") == HOLE_ROLE and "circ" in s:
            c = [float(v) for v in s["circ"]]
            dm = 2 * c[2]
            c[2] = c[2] + CLR_NPTH
            dc = 2 * c[2]
            s["circ"] = c
            n += 1
    area = n * math.pi / 4 * (dc ** 2 - dm ** 2) if n else 0.0
    return Q, dict(n=n, d_model=dm, d_cu=dc, area=area)


def hat_copper_area(P):
    """Площадь меди шляпы (прямоугольник группы hat минус её круглые вырезы), мм²; None, если не прямоугольник."""
    items = [s for s in P.get("sheets") or [] if s.get("g") == "hat"]
    rect = next((s["rect"] for s in items if not s.get("cut") and "rect" in s), None)
    if rect is None:
        return None
    x1, x2, y1, y2 = (float(v) for v in rect)
    a = abs(x2 - x1) * abs(y2 - y1)
    for s in items:
        if s.get("cut") and "circ" in s:
            a -= math.pi * float(s["circ"][2]) ** 2
    return a


# ------------------------------------------------------------------ строка семейства в ПРАВИЛА_КД.md
PAIR_RE = re.compile(r"([А-Яа-яЁё][А-Яа-яЁё \-]*?)\s+(\d{6}\.\d{3})")


def rules_segments(path=RULES):
    """Строка cube_ant таблицы правил КД по исполнениям: [[(наименование, код 6.3)]]. Исполнения в строке начинаются
    словом «Исполнение»; строка старого вида (без него) даёт один список."""
    try:
        txt = Path(path).read_text(encoding="utf-8")
    except Exception:                                      # noqa: BLE001
        return []
    row = next((ln for ln in txt.splitlines() if ln.lstrip().startswith("|") and "cube_ant" in ln), None)
    if not row:
        return []
    out = []
    for seg in re.split(r"(?=Исполнение )", row):
        pairs = [(n.strip(), c) for n, c in PAIR_RE.findall(seg)]
        if pairs:
            out.append(pairs)
    return out


def rules_segment_raw(asm, path=RULES):
    """Текст исполнения строки cube_ant, в котором есть антенна asm ('' если исполнений в строке нет или кода нет)."""
    code = str(asm).replace("МГТУ.", "")
    try:
        txt = Path(path).read_text(encoding="utf-8")
    except Exception:                                      # noqa: BLE001
        return ""
    row = next((ln for ln in txt.splitlines() if ln.lstrip().startswith("|") and "cube_ant" in ln), "")
    segs = [s for s in re.split(r"(?=Исполнение )", row) if s.startswith("Исполнение ")]
    return next((s for s in segs if code in [c for _, c in PAIR_RE.findall(s)]), "")


def rules_pairs(asm, path=RULES):
    """Пары (наименование, код) исполнения, в котором есть антенна asm («МГТУ.464656.572» или «464656.572»); если
    исполнений в строке нет, все пары строки; [] если строки нет."""
    code = str(asm).replace("МГТУ.", "")
    segs = rules_segments(path)
    for pairs in segs:
        if any(c == code for _, c in pairs):
            return pairs
    return [p for s in segs for p in s] if len(segs) == 1 else []
