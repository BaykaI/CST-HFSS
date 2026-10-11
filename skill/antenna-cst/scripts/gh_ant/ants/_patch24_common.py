# -*- coding: utf-8 -*-
"""Общие функции плагинов патчей 24 ГГц на Rogers (patch24_ro3003, sqpatch24_ro3003, circpatch24_ro3003, patch24_ro3006,
patch24_rt5880, patch1x2_24_rt5880). Не плагин (имя с «_») — импортируется плагинами по пути."""


# У автора S-параметры нормированы к волновому сопротивлению линии порта (AutoNormImpedance False): у линий 0,3 мм
# на RO3003 это ≈ 71 Ом, на RT5880 ≈ 81 Ом. Разъём — 50 Ом, поэтому добавляем нормировку к 50 Ом (геометрия не меняется).
NORM50 = [("gh: S-parameters normalized to fixed 50 Ohm",
           'With Solver\n.AutoNormImpedance "True"\n.NormingImpedance "50"\nEnd With')]


def V(name, **kw):
    """Вариант чувствительности с той же нормировкой 50 Ом, что и основной расчёт (проекты с сеткой FIT)."""
    return dict(name=name, hist=NORM50, **kw)


def V0(name, **kw):
    """Вариант без пункта нормировки (проекты RT5880 с сеткой HexTLM: там нормировку делает z_ref в ghpkg)."""
    return dict(name=name, **kw)


def zfix_db(aid, f0):
    """Поправка реализованного усиления к 50 Ом на f0 (ghpkg.zref_gain_fix пишет её в calc\\ff.json), дБ."""
    import json
    try:
        FF = json.load(open(r"C:\WORK\gh_ant\work\%s\calc\ff.json" % aid, encoding="utf-8"))
        return FF["%g" % f0].get("zref_fix_db")
    except Exception:
        return None


def f(x, n=3):
    t = "%.*f" % (n, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    return t.replace(".", ",")


def T(G, x, y):
    """Координаты модели CST -> координаты Gerber/чертежа (начало — левый нижний угол платы)."""
    return (x - G["origin"][0], y - G["origin"][1])


def rect_patch(P, G, w, l, mw, notch, ins, cx=0.0, cy=0.0, det_scale=(20, 1), board=True):
    """Прямоугольный патч w×l (по x, y) с центром (cx, cy) модели, врезка снизу: вырез шириной notch и глубиной ins,
    линия mw. Возвращает (размеры листа 2, выносной элемент)."""
    x1, x2, y1, y2 = cx - w / 2, cx + w / 2, cy - l / 2, cy + l / 2
    t = lambda x, y: T(G, x, y)
    ox, oy = G["origin"]
    dims = [
        (t(x1, y2), t(x2, y2), 12, None, "h"),                    # ширина патча
        (t(x1, y1), t(x1, y2), ("at", t(x1, 0)[0], -12), None, "v"),    # длина патча (слева, цепочкой; справа — окно А)
    ]
    if board:
        dims += [
            (t(ox, y2), t(x1, y2), ("at", t(0, y2)[1], 12), None, "h"),     # от левого края платы
            (t(x1, oy), t(x1, y1), ("at", t(x1, 0)[0], -12), None, "v"),    # от нижнего края платы
        ]
    # окно — от линии под патчем до верхней кромки патча и правее правой кромки (метка «А» и размеры вне штриховки)
    win = (t(cx - notch / 2 - 0.45, 0)[0], t(0, y1 - 0.55)[1], t(x2 + 0.75, 0)[0], t(0, y2 + 0.3)[1])
    det = dict(label="А", scale=det_scale, win=win, dims=[
        (t(cx - mw / 2, y1 - 0.45), t(cx + mw / 2, y1 - 0.45), -14, None, "h"),          # ширина линии
        (t(cx + mw / 2, y1), t(cx + notch / 2, y1), ("at", t(0, y1)[1], -6), None, "h"),  # зазор врезки (под патчем)
        (t(cx + notch / 2, y1), t(cx + notch / 2, y1 + ins), ("at", t(x2, 0)[0], 9), None, "v"),   # глубина врезки
    ])
    return dims, det


MAT = {
    "RO3003": dict(full="Rogers RO3003", eps="3,00 ± 0,04", design="3,00", tand="0,0010 (10 ГГц)"),
    "RO3006": dict(full="Rogers RO3006", eps="6,15 ± 0,15", design="6,5", tand="0,0020 (10 ГГц)"),
    "RT5880": dict(full="Rogers RT/duroid 5880", eps="2,20 ± 0,02", design="2,20", tand="0,0009 (10 ГГц)"),
}


def passport(P, st, mat, T_mm, cu_um, Wb, Hb, line_w, extra_assume="", extra_fab="", var_note="", zline=50.0,
             native=True, aid=None):
    """native=True — нормировка 50 Ом сделана в CST (пункт истории), False — проект HexTLM, пересчёт в ghpkg (z_ref)."""
    m = MAT[mat]
    znote = "Нормировка к 50 Ом. У автора S-параметры нормированы к волновому сопротивлению линии порта"
    if native:
        znote += (" (AutoNormImpedance False); мы добавили пункт истории «gh: S-parameters normalized to fixed 50 Ohm» "
                  "(геометрия не менялась) — S11 и КСВН в проекте CST и здесь относительно 50 Ом.")
    else:
        znote += (". В этом проекте (сетка HexTLM) фиксированная нормировка решателем CST не применяется (проверено), "
                  "поэтому S11 в проекте CST остаётся к линии порта, как у автора, а КСВН в паспорте и на графиках "
                  "пересчитан к 50 Ом по сопротивлениям порта из результатов CST: Zвх = Zref·(1+S11)/(1−S11), "
                  "Г50 = (Zвх − 50)/(Zвх + 50).")
    znote += (" Реализованное усиление и полный КПД CST считает относительно линии порта — они тоже пересчитаны к 50 Ом "
              "(множитель (1 − |Г50|²)/(1 − |Глинии|²)")
    dz = zfix_db(aid, 24.0) if aid else None
    znote += (", на 24 ГГц %s дБ)." % f(dz, 2).replace("-", "−")) if dz is not None else ")."
    znote += " Волновое сопротивление линии у порта по CST — %s Ом" % f(zline, 1)
    if abs(zline - 50) > 5:
        znote += (": линия НЕ 50-омная, поэтому относительно 50 Ом минимум КСВН выше, чем в модели автора (там — к %s Ом); "
                  "скачок 50 → %s Ом стоит прямо на кромке платы, у разъёма." % (f(zline, 0), f(zline, 0)))
    else:
        znote += " (линия 50-омная, нормировка почти ничего не меняет)."
    assume = ("Разъём не моделировался: питание — волноводный порт на торце микрополоски (%s мм) у края платы; "
              "переход разъём–плата и его рассогласование не учтены. Паяльная маска не моделировалась (на плате её нет). "
              "Подложка — %s из библиотеки CST (параметры в строке «Материалы»), толщина %s мм (0,010\"); медь %s мкм "
              "с обеих сторон, нижний слой — сплошная земля во всю плату. Размер платы и земли — как у автора "
              "(%s × %s мм): малая земля влияет на ДН (заметное излучение назад и вбок)." % (
                  f(line_w), m["full"], f(T_mm), f(cu_um, 0), f(Wb), f(Hb)))
    assume += "\n" + znote
    if extra_assume:
        assume += "\n" + extra_assume
    fab = ("Печатная плата 2 слоя, %s × %s мм, %s %s мм (0,010\"), фольга %s мкм (1 oz) — Gerber в 01_Gerber, "
           "заказ на заводе, работающем с СВЧ-ламинатами Rogers (не Резонит: RO/RT у него не стандартный материал).\n"
           "БЕЗ паяльной маски и маркировки (маска на 24 ГГц заметно сдвигает частоту). Покрытие — иммерсионное золото "
           "(ENIG) или иммерсионное серебро; HASL не применять (неровный слой припоя на 24 ГГц ухудшает повторяемость).\n"
           "Точность травления желательно ±0,02 мм: самые узкие элементы — линия питания и зазоры врезки (см. лист 2, "
           "выносной элемент А). Если завод предлагает только фольгу 18 мкм (½ oz) — допустимо (оценка — «Чувствительность» "
           "в разделе 2).\n"
           "εr материала по паспорту Rogers: %s (расчётное «design Dk» %s); в модели — εr из библиотеки CST.\n"
           "Разъём на 24 ГГц — торцевой (end-launch) 2,92 мм (K) или SMA до 26,5 ГГц, центральный штырь — на микрополоску, "
           "корпус — к нижнему слою (земле); переход разъём–плата в модели не учтён и может потребовать доводки "
           "(ширина площадки, заземление корпуса у кромки)." % (
               f(Wb), f(Hb), m["full"], f(T_mm), f(cu_um, 0), m["eps"], m["design"]))
    if extra_fab:
        fab += "\n" + extra_fab
    return dict(assume=assume, fab=fab)


# ---------------------------------------------------------------------------------------------------------------------
# свои графики (ghpkg вызывает mod.plot_vswr / mod.plot_gain, если они есть в плагине)
# ---------------------------------------------------------------------------------------------------------------------
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _save(fig, out, dpi=130):
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ",").replace("-", "−"))
    for ax in fig.axes:
        ax.xaxis.set_major_formatter(fmt)
        ax.yaxis.set_major_formatter(fmt)
    fig.tight_layout()
    fig.savefig(out, dpi=dpi)
    _plt().close(fig)


def plot_vswr(fr, v, B, out, title):
    """КСВН: полоса — заливка, подпись полосы — в легенде (не наезжает на кривую); минимумы — маркер и подпись в одну
    строку сбоку, стрелка проходит ПОД кривой (подпись на уровне минимума)."""
    import numpy as np
    from matplotlib.patches import Patch
    plt = _plt()
    fig, a = plt.subplots(figsize=(10.5, 5.0))
    b = B["band"]
    h = []
    if b:
        a.axvspan(b[0], b[1], color="#dfe9f7", lw=0)
        h.append(Patch(color="#dfe9f7", label="полоса КСВН ≤ 2: %s–%s ГГц" % (f(b[0], 2), f(b[1], 2))))
    ln, = a.plot(fr, v, lw=2.0, color="#1f5fbf", label="КСВН (расчёт CST, 50 Ом)")
    l2 = a.axhline(2.0, color="#c0392b", ls="--", lw=1.2, label="КСВН 2")
    span = fr.max() - fr.min()
    for k, (fx, vx, inb) in enumerate(B["mins"]):
        col = "#0e6655" if inb else "#a04000"
        a.plot([fx], [vx], "v", color="#16a085" if inb else "#e67e22", ms=8, zorder=5)
        right = (fx - fr.min()) < 0.5 * span
        tx = fx + (0.10 if right else -0.10) * span
        ty = max(vx, 1.13) + 0.25 * k
        a.annotate("минимум КСВН %s на %s ГГц — %s" % (f(vx, 2), f(fx, 3), "в полосе" if inb else "ВНЕ полосы"),
                   (fx, vx), xytext=(tx, ty), textcoords="data", ha="left" if right else "right", va="center",
                   fontsize=9, color=col, bbox=dict(fc="white", ec="#bbb", alpha=0.95),
                   arrowprops=dict(arrowstyle="-|>", color="#777", lw=0.8))
    a.set_xlim(fr.min(), fr.max()); a.set_ylim(1, 5); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.legend(handles=[ln, l2] + h, loc="upper right", fontsize=9, frameon=True, framealpha=0.95)
    _save(fig, out)


def plot_polar(FF, freqs, A, out, title):
    """Как ghpkg.plot_polar, но уровни колец — в заголовке (подписи внутри диаграммы перечёркивались кривыми)."""
    import math
    import numpy as np
    plt = _plt()
    cols = ["#1f5fbf", "#2e9e5b", "#c0392b", "#e67e22", "#8e44ad"]
    fig = plt.figure(figsize=(13, 7.2))
    gm = max(max(FF["%g" % fr]["E"] + FF["%g" % fr]["H"]) for fr in freqs)
    top = 5 * math.ceil((gm + 1) / 5)
    bot = top - 40
    for k, (cut, name) in enumerate((("E", A["e_name"] or "E-плоскость"), ("H", A["h_name"] or "H-плоскость"))):
        ax = fig.add_subplot(1, 2, k + 1, projection="polar")
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
        for fr, col in zip(freqs, cols):
            g = np.array(FF["%g" % fr][cut])
            ax.plot(np.radians(FF["%g" % fr]["ang"]), np.clip(g, bot, None), lw=1.7, color=col,
                    label="%s ГГц" % f(fr, 3))
        ax.set_ylim(bot, top)
        tk = list(range(int(top) - 10, int(bot), -10))[::-1]
        ax.set_yticks(tk)
        ax.set_yticklabels([])                       # уровни колец — в заголовке (подписи внутри перечёркивались кривыми)
        ax.tick_params(labelsize=8)
        ax.set_title(name, fontsize=11, pad=14)
    fig.suptitle(title + ("\nшкала: центр %d дБи, кольца через 10 дБи, внешний край %d дБи" % (bot, top)).replace("-", "−"),
                 fontsize=11)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=10, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 0.93)); fig.savefig(out, dpi=120); plt.close(fig)


def plot_gain(M, out, title):
    """Усиление (сверху) и КПД (снизу) на разных панелях — подписи значений не наезжают на кривые КПД."""
    plt = _plt()
    ks = sorted(M, key=float)
    ff = [float(k) for k in ks]
    G0 = [M[k]["E"]["g0"] for k in ks]
    Gm = [max(M[k]["E"]["gmax"], M[k]["H"]["gmax"]) for k in ks]
    er = [100 * M[k]["erad"] for k in ks]
    et = [100 * M[k]["etot"] for k in ks]
    fig, (a, b) = plt.subplots(2, 1, figsize=(10.5, 6.4), sharex=True, gridspec_kw=dict(height_ratios=[1.25, 1]))
    a.plot(ff, G0, "o-", lw=2, color="#1f5fbf", label="реализованное усиление по оси (θ = 0), дБи")
    if max(abs(x - y) for x, y in zip(G0, Gm)) > 0.3:
        a.plot(ff, Gm, "^--", lw=1.4, color="#5d6d7e", label="максимум в сечениях E/H, дБи")
    span = max(ff) - min(ff) or 1.0
    last = None
    for x, y in zip(ff, G0):
        if last is not None and x - last < 0.05 * span:          # близкие частоты (f0 рядом с точкой сетки) — без подписи
            continue
        a.annotate(("%.1f" % y).replace(".", ","), (x, y), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=9)
        last = x
    lo, hi = min(G0), max(Gm)
    a.set_ylim(lo - 1.0, hi + 1.0)
    a.set_ylabel("Усиление, дБи"); a.grid(alpha=0.3)
    a.legend(loc="lower center", fontsize=9, frameon=True, framealpha=0.95)
    a.set_title(title, fontsize=11)
    b.plot(ff, er, "s--", color="#2e9e5b", lw=1.5, label="КПД излучения, %")
    b.plot(ff, et, "d:", color="#e67e22", lw=1.5, label="полный КПД (с рассогласованием к 50 Ом), %")
    b.set_ylim(0, 105); b.set_ylabel("КПД, %"); b.grid(alpha=0.3)
    b.set_xlabel("Частота, ГГц")
    b.legend(loc="lower center", fontsize=9, frameon=True, framealpha=0.95, ncol=2)
    _save(fig, out)


def var_summary(st, f0=24.0):
    """Короткий текст по вариантам (если посчитаны)."""
    V = st.get("variants") or []
    if not V:
        return ""
    out = []
    for v in V:
        b = v["band"]
        mins = ", ".join(f(a, 3) for a, _, _ in v["mins"]) or "—"
        out.append("%s: полоса %s, минимум КСВН %s ГГц, КСВН на %s ГГц — %s" % (
            v["name"], ("%s–%s ГГц" % (f(b[0], 2), f(b[1], 2))) if b else "нет", mins, f(f0, 3), f(v["v_f0"], 2)))
    return "Оценка по расчёту (см. 04_Характеристики\\КСВН_чувствительность.png):\n  " + "\n  ".join(out)

def order_note(G):
    """ЗАКАЗ_README (ghpkg подставляет {prod} {base} {W} {H} {mat} {Tord} {cu} {fab} {edge})."""
    return """
Заказ платы: {prod}. Одна плата (папка {base}), 2 слоя, {W} × {H} мм; отверстий нет.
{fab}
Материал {mat}, толщина {Tord}, фольга {cu} мкм с двух сторон (допустима 18 мкм — см. ПАСПОРТ, раздел 2 «Чувствительность»).
БЕЗ паяльной маски, без маркировки. Покрытие — иммерсионное золото (ENIG) или иммерсионное серебро; HASL не применять
(на 24 ГГц неровный припой и маска сдвигают настройку).
Точность травления ±0,02 мм: линия питания и зазоры врезки — см. 03_Чертежи, лист 2 (выносной элемент А).
ВАЖНО: антенна рассчитана на εr подложки из ПАСПОРТ.txt; у реального материала εr в пределах допуска Rogers —
см. ПАСПОРТ, разделы 2 и 4.
{edge}"""


NOTE_TOL ="Линии питания и зазоры врезки — с отклонением не более ±0,02 мм (24 ГГц)."
