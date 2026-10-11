# -*- coding: utf-8 -*-
"""Общие функции плагинов серии 24 ГГц на Rogers (p24_*): габариты тел из info.json, перевод в координаты Gerber,
сводка ДН решётки (ширина луча, УБЛ в передней полусфере, отклонение луча), тексты паспорта и заказа.
Используется только плагинами p24_*.py (этот файл не плагин антенны)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

WORK = Path(r"C:\WORK\gh_ant\work")


def f_(x, n=2):
    t = "%.*f" % (n, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    if t in ("-0", ""):
        t = "0"
    return t.replace(".", ",").replace("-", "−")


def bbs(aid):
    """{имя тела без компонента: (x1, x2, y1, y2)} — модельные координаты, мм."""
    inf = json.loads((WORK / aid / "info.json").read_text(encoding="utf-8"))
    return {n.split(":")[-1]: tuple(s["bb"][:4]) for n, s in inf["solids"].items()}


def to_g(G):
    x0, y0 = G["origin"]
    return lambda x, y: (x - x0, y - y0)


def series_dims(G, aid, patches, chain_extra=()):
    """Размеры линейки патчей вдоль y (листа 2): ширины патчей нижней половины — под платой (уровни −8, −18 …),
    среднего — над платой; цепочка по y справа (край платы, кромки патчей, край платы). Ширины симметричны."""
    g = to_g(G)
    B = bbs(aid)
    Wb, Hb = float(G["outline"][:, 0].max()), float(G["outline"][:, 1].max())
    pp = [B[n] for n in patches]
    n = len(pp)
    D = []
    for i in range(n // 2):
        p = pp[i]
        D.append((g(p[0], p[2]), g(p[1], p[2]), ("at", 0, -8 - 10 * i), None, "h"))
    p = pp[n // 2]
    D.append((g(p[0], p[3]), g(p[1], p[3]), ("at", Hb, 8), None, "h"))
    pts = [(Wb, 0.0)] + [g(*q) for q in chain_extra]
    for p in pp:
        pts += [g(p[1], p[2]), g(p[1], p[3])]
    pts.append((Wb, Hb))
    pts.sort(key=lambda q: q[1])
    for a, b in zip(pts[:-1], pts[1:]):
        if b[1] - a[1] > 1e-6:
            D.append((a, b, ("at", Wb, 8), None, "v"))
    return D


def inset_detail(G, aid, patch, line, gap, ins, scale=(20, 1)):
    """Выносной элемент А: врезка нижнего патча линейки и линия питания."""
    g = to_g(G)
    B = bbs(aid)
    p1, ln = B[patch], B[line]
    x1, y1 = g(-1.1, p1[2] - 0.8)
    x2, y2 = g(1.1, p1[2] + 1.0)
    yb = p1[2]
    return dict(label="А", scale=scale, win=(x1, y1, x2, y2), label_dxy=(-(x2 - x1) * G.get("_k", 5) - 8, -4), dims=[
        (g(ln[0], yb - 0.5), g(ln[1], yb - 0.5), ("at", y1, -8), None, "h"),            # ширина линии
        (g(-gap / 2, yb + ins), g(gap / 2, yb + ins), ("at", y2, 8), None, "h"),          # ширина врезки
        (g(gap / 2, yb), g(gap / 2, yb + ins), ("at", x2, 8), None, "v"),                 # глубина врезки
    ])


# ---------------------------------------------------------------------------------------------------------------------
# ДН решётки
# ---------------------------------------------------------------------------------------------------------------------
def front_metrics(g, ang):
    """Сечение (угол −180…180): максимум и его угол, ширина −3 дБ, УБЛ в передней полусфере |θ| ≤ 90° (дБ относительно
    максимума; None — боковых лепестков нет)."""
    ang = np.asarray(ang, float)
    g = np.asarray(g, float)
    m = np.abs(ang) <= 90 + 1e-9
    a, y = ang[m], g[m]
    im = int(np.argmax(y))
    gm = y[im]
    l = im
    while l > 0 and y[l] > gm - 3:
        l -= 1
    r = im
    while r < len(y) - 1 and y[r] > gm - 3:
        r += 1
    al = np.interp(gm - 3, [y[l], y[l + 1]], [a[l], a[l + 1]]) if l < im else a[0]
    ar = np.interp(gm - 3, [y[r], y[r - 1]], [a[r], a[r - 1]]) if r > im else a[-1]
    i, j = im, im
    while i > 0 and y[i - 1] <= y[i]:
        i -= 1
    while j < len(y) - 1 and y[j + 1] <= y[j]:
        j += 1
    side = np.r_[y[:i], y[j + 1:]]
    # «лепесток» — локальный максимум; монотонный спад к ±90° лепестком не считаем
    sl = []
    for k in list(range(1, i)) + list(range(j + 2, len(y) - 1)):
        if y[k] >= y[k - 1] and y[k] >= y[k + 1]:
            sl.append(y[k])
    return dict(gmax=float(gm), amax=float(a[im]), bw=float(ar - al),
                sll=(float(max(sl) - gm) if sl else None), side_max=(float(side.max() - gm) if len(side) else None))


def ff_summary(aid):
    """Сводка по ff.json и state.json: по частотам — E/H: ширина луча, угол максимума, УБЛ (передняя полусфера)."""
    FF = json.loads((WORK / aid / "calc" / "ff.json").read_text(encoding="utf-8"))
    out = {}
    for k in sorted(FF, key=float):
        d = FF[k]
        out[float(k)] = dict(E=front_metrics(d["E"], d["ang"]), H=front_metrics(d["H"], d["ang"]))
    return out


def db(x):
    return "нет" if x is None else (f_(x, 1) + " дБ")


def char_text(aid, st, e_word="E (вдоль линейки, yz)", h_word="H (поперёк, xz)", extra="",
              squint_why="свойство последовательного питания"):
    S = ff_summary(aid)
    s2 = st["solve2"]
    f0 = s2["f0"]
    rows = []
    for f, m in S.items():
        rows.append("  %-7s E: луч %s°, −3 дБ %s°, УБЛ %s, вне лепестка %s;   H: луч %s°, −3 дБ %s°, УБЛ %s, вне лепестка %s" % (
            f_(f, 3), f_(m["E"]["amax"], 0), f_(m["E"]["bw"], 0), db(m["E"]["sll"]), db(m["E"]["side_max"]),
            f_(m["H"]["amax"], 0), f_(m["H"]["bw"], 0), db(m["H"]["sll"]), db(m["H"]["side_max"])))
    m0 = S[min(S, key=lambda x: abs(x - f0))]
    worstE = [m["E"]["sll"] for m in S.values() if m["E"]["sll"] is not None]
    worstH = [m["H"]["sll"] for m in S.values() if m["H"]["sll"] is not None]
    squint = [m["E"]["amax"] for m in S.values()]
    rng = lambda w: ("нет" if not w else db(w[0]) if abs(max(w) - min(w)) < 0.05 else
                     "от %s до %s" % (db(min(w)), db(max(w))))
    txt = ("ДИАГРАММА РЕШЁТКИ — ширина луча и УБЛ в передней полусфере |θ| ≤ 90° (УБЛ — наибольший боковой лепесток "
           "относительно главного; «нет» — боковых лепестков в передней полусфере нет; строкой выше «уровень боковых "
           "лепестков» считается по всему кругу, т. е. включает заднее излучение; «вне лепестка» — наибольший уровень "
           "в передней полусфере за первыми минимумами главного лепестка, включая «плечи» без явного лепестка):\n"
           "  На f0 = %s ГГц: ширина луча по −3 дБ %s° в плоскости %s и %s° в плоскости %s; УБЛ %s (E) / %s (H); "
           "наибольший уровень вне главного лепестка %s (E) / %s (H).\n"
           "  В полосе: УБЛ E %s, H %s; направление максимума в плоскости E %s°%s.\n"
           "  f, ГГц\n%s\n%s" % (
               f_(f0, 3), f_(m0["E"]["bw"], 0), e_word, f_(m0["H"]["bw"], 0), h_word, db(m0["E"]["sll"]), db(m0["H"]["sll"]),
               db(m0["E"]["side_max"]), db(m0["H"]["side_max"]),
               rng(worstE), rng(worstH),
               f_(min(squint), 0) if f_(min(squint), 0) == f_(max(squint), 0) else
               "%s…%s" % (f_(min(squint), 0), f_(max(squint), 0)),
               (" (луч отклоняется с частотой — %s)" % squint_why if max(squint) - min(squint) > 1.5 else
                " (луч по нормали к плате)" if max(abs(x) for x in squint) <= 2 else " (луч наклонён от нормали)"),
               "\n".join(rows), extra))
    return txt


def plot_vswr(f, v, B, out, title):
    """КСВН с полосой; минимумы — номерами у маркеров и списком справа от графика (вне поля кривой).
    Подменяет ghpkg.plot_vswr для антенн с многими минимумами (подписи-стрелки там накладываются)."""
    gp = sys.modules["__main__"]
    plt = gp.plt_mod()
    fig, a = plt.subplots(figsize=(12.5, 5.0))
    fig._rect = (0, 0, 0.79, 1)
    b = B["band"]
    if b:
        a.axvspan(b[0], b[1], color="#dfe9f7", lw=0)
        a.text((b[0] + b[1]) / 2, 0.985, "полоса КСВН ≤ 2: %s–%s ГГц" % (f_(b[0]), f_(b[1])), transform=a.get_xaxis_transform(),
               ha="center", va="top", fontsize=9, color="#335", bbox=dict(fc="white", ec="none", alpha=0.85))
    a.plot(f, v, lw=2.0, color="#1f5fbf", label="КСВН (расчёт CST)")
    a.axhline(2.0, color="#c0392b", ls="--", lw=1.2, label="КСВН 2")
    lines = []
    for k, (fx, vx, inb) in enumerate(B["mins"], 1):
        c = "#16a085" if inb else "#e67e22"
        a.plot([fx], [vx], "v", color=c, ms=8)
        a.annotate(str(k), (fx, vx), textcoords="offset points", xytext=(9, -2), fontsize=9, color=c, fontweight="bold")
        lines.append("%d) %s ГГц, КСВН %s — %s" % (k, f_(fx, 3), f_(vx), "в полосе" if inb else "ВНЕ полосы"))
    a.text(1.02, 0.98, "Минимумы КСВН:\n" + "\n".join(lines), transform=a.transAxes, ha="left", va="top", fontsize=9,
           bbox=dict(fc="white", ec="#aaa", alpha=0.95))
    a.set_xlim(f.min(), f.max()); a.set_ylim(1, 5); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.legend(loc="lower left", bbox_to_anchor=(1.02, 0.0), fontsize=9, frameon=True, framealpha=0.9)
    gp.savefig(fig, out)


# ---------------------------------------------------------------------------------------------------------------------
# тексты
# ---------------------------------------------------------------------------------------------------------------------
def order_text(product, base, G, mat_full, n_layers_note="", feat="ширина линий 0,3 мм, зазоры врезок 0,2 мм"):
    ol = G["outline"]
    Wb, Hb = float(ol[:, 0].max()), float(ol[:, 1].max())
    return """
Заказ платы: {prod}. Одна плата (папка {base}), 2 слоя, {W} × {H} мм.
Для завода с СВЧ-ламинатами (материал {mat} — не FR4; Резонит стандартно такие платы не делает).
Материал {mat}, толщина 0,254 мм (0,010"), фольга 1 oz (35 мкм; допускается 0,5 oz — 18 мкм) с двух сторон,
БЕЗ паяльной маски, без маркировки. Покрытие — иммерсионное серебро или OSP (голая медь); ENIG допустим, но никель
даёт дополнительные потери на 24 ГГц; HASL не применять (неровный слой). Маска и толстое покрытие сдвигают настройку.
Точность травления — не хуже ±0,02 мм ({feat}): на 24 ГГц полоса узкая.
Нижний слой — сплошная земля; переходных отверстий нет. Медь линии питания доходит до края платы (порт модели) —
фрезеровать контур без отступа меди от края; заусенцы удалить.
ВАЖНО: антенна рассчитана на εr подложки из ПАСПОРТ.txt; у реального материала εr может отличаться — см. «Изготовление».
{extra}""".format(prod=product, base=base, W=f_(Wb), H=f_(Hb), mat=mat_full, extra=n_layers_note, feat=feat)


def assume_text(mat_lib, eps_model, tand, cu, conn_note=""):
    return ("Разъём не моделировался: питание — волноводный порт (квази-ТЕМ мода микрополоски) на торце линии у края "
            "платы. Паяльная маска и покрытие меди не моделировались. Подложка — %s из библиотеки CST: εr %s, tgδ %s, "
            "толщина 0,254 мм; медь 35 мкм — %s. Земля — сплошная медь по всей нижней стороне. Граничные условия, "
            "сетка — как у автора.%s" % (mat_lib, eps_model, tand, cu, conn_note))


def eps_note_ro3006(st, l_patch):
    V = (st.get("variants") or [None])[0]
    s = ("εr: в модели 6,15 (библиотека CST, Process Dk). Rogers для расчёта антенн рекомендует Design Dk 6,5 для RO3006 — "
         "реальная плата, скорее всего, настроится НИЖЕ по частоте.")
    if V:
        s += (" Расчёт при εr 6,5: %s; КСВН на 24 ГГц — %s. Если пробная плата подтвердит сдвиг — укоротить патчи "
              "(длина %s мм; уменьшение на 0,025 мм поднимает частоту ≈ на 1 %%) и проверить согласование." % (
                  ("полоса КСВН ≤ 2 %s–%s ГГц" % (f_(V["band"][0]), f_(V["band"][1]))) if V["band"] else "полосы КСВН ≤ 2 нет",
                  f_(V["v_f0"]), f_(l_patch)))
    return s


def eps_note_rt5880():
    return ("εr: в модели 2,2 (библиотека CST) — совпадает с Design Dk RT5880 по Rogers (2,20 ± 0,02), систематического "
            "сдвига не ожидается.")


def tol_note(st, l_patch, mat):
    s2 = st["solve2"]
    df = 24.0 * 0.02 / l_patch * 1000
    de = {"RO3006": "±0,15 — ещё ≈ ±1,2 % (≈ ±290 МГц)", "RT5880": "±0,02 — ≈ ±0,5 % (≈ ±110 МГц)"}[mat]
    return ("Допуски: полоса узкая (%s МГц). Погрешность длины патча ±0,02 мм сдвигает резонанс ≈ на ±%s МГц, разброс εr "
            "%s %s. Для серии — пробная плата и подстройка длины патчей по измерению." % (
                f_((s2["f2"] - s2["f1"]) * 1000, 0), f_(df, 0), mat, de))


def fab_text(mat_full, eps_note, tol_note, conn="торцевой (end-launch) разъём 2,92 мм (K) или 2,4 мм с переходом на "
             "микрополоску 50 Ом"):
    return ("Печатная плата %s 0,254 мм, 2 слоя, без маски — Gerber в 01_Gerber (для завода с СВЧ-ламинатами).\n"
            "%s\n%s\n"
            "Разъём — %s; корпус разъёма — к земле (нижнему слою). В модели разъёма нет: переход разъём–линия "
            "на 24 ГГц вносит своё рассогласование — его надо согласовать/проверить на пробной плате.\n"
            "Покрытие — иммерсионное серебро или OSP; без маски." % (mat_full, eps_note, tol_note, conn))
