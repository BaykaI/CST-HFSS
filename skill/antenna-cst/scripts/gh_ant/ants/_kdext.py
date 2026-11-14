# -*- coding: utf-8 -*-
"""Расширения ghpkg для плагинов (не плагин: имя с «_»). Сам ghpkg.py НЕ меняется: плагин при загрузке вызывает
install(), и функции генератора оборачиваются в его же пространстве имён (только если в ANT есть ключи ниже —
другие плагины не затрагиваются).

Ключи ANT:
  pcb_skip=[тела]   — исключить из разбора платы (коаксиал/SMA модели): Gerber, чертежи платы — без них;
  cp=True           — круговая поляризация: перед solve2 в расчётный проект добавляются зонды дальнего поля
                      (θ = 0 и кольцо θ = 30°) -> широкополосное осевое отношение; после solve2/ff — комплексные
                      Eθ/Eφ и круговые составляющие CST в сечениях (cp.json); в package — графики КП и текст паспорта;
  cp_probe_th=30    — угол кольца зондов.
Функции плагина (необязательные): drawings_metal(G, A, P, d, logl, product) — свои чертежи металла;
  post_package(G, A, st, PK) — дополнения после сборки папки.
Шаг CLI: `ghpkg.py <id> cp` — только выгрузка КП из готового расчёта."""
import inspect
import json
import math
from pathlib import Path

import numpy as np


def _find_G():
    f = inspect.currentframe()
    while f is not None:
        if f.f_code.co_name == "load_ant" and "step_package" in f.f_globals:
            return f.f_globals
        f = f.f_back
    return None


_G = None


def install():
    global _G
    G = _find_G()
    if G is None:
        return None
    _G = G
    if G.get("_kdext"):
        return G
    G["_kdext"] = True
    o = {k: G[k] for k in ("pcb_geometry", "step_solve1", "step_solve2", "step_ff", "step_package", "drawings_metal")}

    def pcb_geometry(A):
        skip = set(A.get("pcb_skip", ()))
        if not skip:
            return o["pcb_geometry"](A)
        inf0 = G["info"]

        def info2(A2):
            inf = inf0(A2)
            inf["solids"] = {k: v for k, v in inf["solids"].items() if k not in skip}
            return inf
        G["info"] = info2
        try:
            return o["pcb_geometry"](A)
        finally:
            G["info"] = inf0

    def step_solve1(A, force=False):
        if A.get("hist_fix"):
            apply_hist_fix(G, A)
        return o["step_solve1"](A, force)

    def step_solve2(A, force=False):
        if A.get("cp"):
            st = G["load_state"](A)
            if force or not st.get("solve2"):
                add_probes(G, A)
        st = o["step_solve2"](A, force)
        if A.get("cp") and (force or not G["W"](A, "cp.json").exists()):
            cp_extract(G, A)
        return st

    def step_ff(A, force=False):
        st = o["step_ff"](A, force)
        if A.get("cp"):
            cp_extract(G, A)
        return st

    def step_cp(A, force=False):
        cp_extract(G, A)

    def step_lossyff(A, force=False):
        lossy_ff(G, A, force)

    o["plot_vswr"] = G["plot_vswr"]

    def plot_vswr(f, v, B, out, title):
        """Если минимумов больше A['vswr_list_from'] (по умолчанию как у генератора — 5), подписи — списком в рамке:
        отдельные выноски при 4–5 минимумах наезжают друг на друга."""
        A = G.get("_kd_A") or {}
        n = A.get("vswr_list_from")
        if not n or len(B["mins"]) <= n or len(B["mins"]) > 5:
            return o["plot_vswr"](f, v, B, out, title)
        return _plot_vswr_list(G, f, v, B, out, title)

    G["plot_vswr"] = plot_vswr

    def step_package(A, force=False):
        G["_kd_A"] = A
        st = o["step_package"](A, force)
        PK = Path(st["package"]["path"])
        logl = []
        if A.get("cp"):
            cp_package(G, A, st, PK, logl)
        if hasattr(A["mod"], "post_package"):
            A["mod"].post_package(G, A, st, PK)
        if logl:
            p = G["W"](A, "package.log")
            p.write_text(p.read_text(encoding="utf-8") + "\n".join(logl) + "\n", encoding="utf-8")
            G["log"]("\n".join(logl))
        return st

    def drawings_metal(A, P, d, logl, product):
        if hasattr(A["mod"], "drawings_metal"):
            return A["mod"].drawings_metal(G, A, P, d, logl, product)
        return o["drawings_metal"](A, P, d, logl, product)

    o["apply_dims"] = G["apply_dims"]

    def apply_dims(V, dims):
        """+ элементы dict(circle=(u, v), r=радиус модели) — окружность (отверстие), dict(cline=((u1, v1), (u2, v2))) —
        осевая линия, dict(text=(u, v), s='...', dx=мм, dy=мм) — надпись."""
        rest = []
        for it in dims:
            if isinstance(it, dict) and "circle" in it:
                V.S.circle(V.P(*it["circle"]), it["r"] * V.k, lw=it.get("lw", 0.35))
            elif isinstance(it, dict) and "cline" in it:
                V.S.center(V.P(*it["cline"][0]), V.P(*it["cline"][1]))
            elif isinstance(it, dict) and "s" in it and "text" in it:
                x, y = V.P(*it["text"])
                V.S.text(x + it.get("dx", 0), y + it.get("dy", 0), it["s"], ha=it.get("ha", "center"), size=it.get("size", 1.0))
            else:
                rest.append(it)
        return o["apply_dims"](V, rest)

    o["drawings_pcb"] = G["drawings_pcb"]

    def drawings_pcb(A, Gm, P, d, logl, product):
        """Чертежи платы — ghpkg.drawings_pcb (ЕСКД); A['detail_label_bg'] больше не нужен: буква выносного элемента
        стоит на полке выноски с белой подложкой (ghpkg._detail_mark, draw_check)."""
        return o["drawings_pcb"](A, Gm, P, d, logl, product)

    G.update(drawings_pcb=drawings_pcb,pcb_geometry=pcb_geometry, step_solve1=step_solve1, step_solve2=step_solve2, step_ff=step_ff, step_cp=step_cp, step_lossyff=step_lossyff,
             step_package=step_package, drawings_metal=drawings_metal, apply_dims=apply_dims)
    return G


def lossy_ff(G, A, force=False):
    """Усиление/КПД для варианта материала A['variants'][A['lossy_var']] (обычно FR4 с потерями вместо «loss free» автора):
    копия исходного проекта + материал + мониторы ДН на f0 (и f1, f2 полосы автора) -> state['lossy_ff']."""
    st = G["load_state"](A)
    if st.get("lossy_ff") and not force:
        G["log"]("lossyff: уже сделан")
        return st
    inf = G["info"](A)
    V = A["variants"][A.get("lossy_var", 0)]
    s2 = st["solve2"]
    fr = sorted({round(s2["f1"], 3), round(A["f0"], 3), round(s2["f2"], 3)})
    path = G["W"](A, "lossy", A["latin"] + ".cst")
    G["copy_project"](G["prj_path"](A), path)
    prj = G["start_de"]().open_project(str(path))
    try:
        H = prj.model3d.add_to_history
        if A.get("freq_range"):
            H("gh: frequency range", 'Solver.FrequencyRange "%g", "%g"' % tuple(A["freq_range"]))
        for mold, mp in V.get("materials", {}).items():
            old = inf["materials"].get(mold, {})
            nm = "gh_" + G["safe"](mold)[:20]
            H("gh: material " + nm,
              'With Material\n.Reset\n.Name "%s"\n.Folder ""\n.FrqType "all"\n.Type "Normal"\n.Epsilon "%s"\n.Mu "1"\n'
              '.TanD "%s"\n.TanDFreq "%g"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.6", "0.8", "0.5"\n'
              '.Create\nEnd With'
              % (nm, mp.get("eps", old.get("eps") or 1), mp.get("tand", old.get("tand") or 0), A["f0"]))
            sols = [n for n, sv in inf["solids"].items() if sv["mat"] == mold]
            H("gh: change material " + nm, "\n".join('Solid.ChangeMaterial "%s", "%s"' % (n, nm) for n in sols))
        for k, val in V.get("params", {}).items():
            G["vba"](prj, 'StoreParameter "%s", "%s"' % (k, val))
        if V.get("params"):
            G["vba"](prj, "RebuildOnParametricChange False, False")
        for x in fr:
            H("gh: farfield monitor %g" % x,
              'With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
              '.MonitorValue "%g"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (x, x))
        prj.save()
        msg, dt = G["solve_local"](prj, path.parent, inf["solver"], A["timeout"])
        prj.save()
        FF = G["farfield_cuts"](prj, A, fr, path.parent / "ff.txt")
        prj.save()
    finally:
        prj.close()
    M = {k: dict(g0=G["pattern_metrics"](v["E"], v["ang"])["g0"], erad=v["erad"], etot=v["etot"]) for k, v in FF.items()}
    st = G["load_state"](A)
    st["lossy_ff"] = dict(name=V["name"], msg=msg, t_min=dt / 60, metrics=M)
    G["save_state"](A, st)
    G["log"]("lossyff: %s %s" % (V["name"], M))
    return st


def f0_warning(A, st, extra=""):
    """ВНИМАНИЕ, если номинал автора вне полосы КСВН ≤ 2 нашего расчёта (КСВН на f0 — из s11.npz)."""
    G = _G
    b = st["solve2"]["band"]
    if b and b[0] <= A["f0"] <= b[1]:
        return ""
    R = np.load(G["W"](A, "s11.npz"))
    v = float(np.interp(A["f0"], R["f"], G["vswr"](R["s11"])))
    mins = st["solve2"]["mins"]
    fmn = min(mins, key=lambda m: m[1])[0] if mins else None
    return ("ВНИМАНИЕ: номинал автора %s ГГц — ВНЕ полосы КСВН ≤ 2 нашего пересчёта (%s–%s ГГц): КСВН на %s ГГц = %s; "
            "минимум КСВН — на %s ГГц (%s %% от номинала).%s\n" % (
                f_(A["f0"], 3), f_(b[0], 3), f_(b[1], 3), f_(A["f0"], 3), f_(v), f_(fmn, 3) if fmn else "—",
                f_(100 * (fmn / A["f0"] - 1), 1) if fmn else "—", (" " + extra) if extra else ""))


def gain_band(st, drop=3.0):
    """Полоса по усилению на оси: где G0 ≥ max − drop (линейная интерполяция по мониторам solve2)."""
    M = st["solve2"]["metrics"]
    ks = sorted(M, key=float)
    f = np.array([float(k) for k in ks])
    g = np.array([M[k]["E"]["g0"] for k in ks])
    j = int(np.argmax(g))
    lim = g[j] - drop
    a = f[0]
    for i in range(j, 0, -1):
        if g[i - 1] < lim:
            a = float(np.interp(lim, [g[i - 1], g[i]], [f[i - 1], f[i]]))
            break
    b = f[-1]
    for i in range(j, len(f) - 1):
        if g[i + 1] < lim:
            b = float(np.interp(lim, [g[i + 1], g[i]], [f[i + 1], f[i]]))
            break
    return float(f[j]), float(g[j]), a, b


def lossy_note(st):
    """Текст для паспорта: усиление/КПД без потерь (модель автора) против варианта с потерями."""
    L = st.get("lossy_ff")
    if not L:
        return ""
    M0 = st["solve2"]["metrics"]
    rows = []
    for k in sorted(L["metrics"], key=float):
        m = L["metrics"][k]
        m0 = M0.get(k) or M0.get("%g" % float(k))
        base = (" (модель автора %s дБи, КПД %s)" % (f_(m0["E"]["g0"]), f_(m0["erad"]))) if m0 else ""
        rows.append("%s ГГц: %s дБи, КПД изл. %s%s" % (f_(float(k), 3), f_(m["g0"]), f_(m["erad"]), base))
    return ("Оценка для реального материала — расчёт CST варианта «%s» (геометрия та же): реализованное усиление по оси "
            "%s.\n" % (L["name"], "; ".join(rows)))


# =====================================================================================================================
# общие куски для патчей с питанием снизу (1,575 ГГц)
# =====================================================================================================================
def f_(x, n=2):
    t = "%.*f" % (n, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    if t in ("-0", ""):
        t = "0"
    return t.replace(".", ",").replace("-", "−")


def patch_dims(P, G, chamfer):
    """Лист 2: квадратный патч по центру платы ground × ground, штырь (0; p); фаски 2·cut на углах (+x+y) и (−x−y)."""
    c = P["ground"] / 2
    a = P["patch"] / 2
    x1, x2, y1, y2 = c - a, c + a, c - a, c + a
    yp = c + P["p"]
    D = [
        ((x1, y2), (x2, y2), 14, None, "h"),
        # цепочка по вертикали — на 20 мм левее патча: между ней и патчем помещается размер среза угла (число 5,4
        # не ложится на размерную линию цепочки)
        ((x1, y1), (x1, y2), ("at", x1, -20), None, "v"),
        ((0, y2), (x1, y2), 14, None, "h"),
        ((x1, 0), (x1, y1), ("at", x1, -20), None, "v"),
        dict(cline=((c, y1 - 4), (c, y2 + 4))), dict(cline=((x1 - 4, c), (x2 + 4, c))),
        dict(circle=(c, yp), r=P["d"] / 2),
        # смещение штыря — посередине поля между патчем и кромкой платы (не вплотную к кромке, при любом масштабе)
        ((c, c), (c, yp), ("at", (x2 + P["ground"]) / 2, 0), None, "v"),
        # полка — над патчем (5 мм над кромкой), выноска круто вверх: не параллельна штриховке 45° и не пересекает
        # выносные линии размера патча
        dict(leader=(c + P["d"] / 2 * 0.7, yp + P["d"] / 2 * 0.7), pos_uv=(c, y2), dx=7, dy=5,
             text="⌀%s металл." % f_(P["d"])),
    ]
    if chamfer:
        L = 2 * P["cut"]
        # срезанные углы — размером фаски «L×45°, 2 фаски» (замечание рецензента 13.11.2026: фаска размером катета)
        D += [dict(chamfer=(x1, y1), e=(1, 0), f=(0, 1), c=L, drop=8, pos=(10, -12), text="%s×45°" % f_(L),
                   count="2 фаски"),
              # срезанные углы: продолжения контура до точки пересечения — от неё идут выносные линии (ГОСТ 2.307)
              dict(thin=((x1 + L, y1), (x1, y1))), dict(thin=((x1, y1 + L), (x1, y1))),
              dict(thin=((x2 - L, y2), (x2, y2))), dict(thin=((x2, y2 - L), (x2, y2)))]
    return D


def patch_notes(P, G, chamfer):
    # 14.11.2026: размер и положение патча, срезы углов и смещение штыря заданы на поле листа 2 — в ТТ не
    # дублируются (замечание рецензента 13.11.2026); окно ⌀dg в земле — в пункте про нижний слой
    s = ["Отверстие ⌀%s — под центральный контакт соединителя коаксиального типа SMA (розетка), пайка к патчу сверху." % f_(P["d"]),
         "Нижний слой — сплошная медь (земля) %s × %s мм с окном ⌀%s под фланцевый SMA." % (
             f_(P["ground"]), f_(P["ground"]), f_(P["dg"]))]
    return s


def backfed_assume(P):
    return ("Питание — волноводный (коаксиальный) порт на торце отрезка коаксиала %s/%s мм с PTFE (≈ 50 Ом, как SMA) "
            "длиной 5 мм под землёй; центральная жила ⌀%s проходит сквозь плату к патчу. Корпус и фланец разъёма, "
            "паяльная маска не моделировались. Подложка — FR-4 (lossy): εr 4,3, tgδ 0,025, толщина %s мм; медь в модели — "
            "идеальный проводник (PEC) толщиной 35 мкм — КПД завышен на доли процента. Плата %s × %s мм (земля = плата)." % (
                f_(P["sma1"]), f_(P["sma2"]), f_(P["d"]), f_(P["thick"]), f_(P["ground"]), f_(P["ground"])))


def var_text(st):
    """Сдвиг минимума КСВН у вариантов относительно модели автора."""
    base = st["solve2"]["mins"]
    if not st.get("variants") or not base:
        return ""
    f0 = st["solve2"]["f0"]
    fb = min(base, key=lambda m: abs(m[0] - f0))[0]           # минимум, ближайший к номиналу
    out = []
    for V in st["variants"]:
        if V["mins"]:
            fv = min(V["mins"], key=lambda m: abs(m[0] - fb))[0]
            out.append("%s — минимум КСВН %s ГГц (%s %%)" % (V["name"], f_(fv, 3), f_(100 * (fv / fb - 1), 1)))
    return "; ".join(out)


def backfed_fab(P, st, cp):
    vt = var_text(st)
    return ("Печатная плата FR4 %s мм (стандартная толщина Резонита), 2 слоя, %s × %s мм — Gerber в 01_Gerber.\n"
            "Разъём — фланцевый SMA (розетка на панель) снизу: центральный штырь ⌀1,27 через отверстие ⌀%s пропаять к "
            "патчу сверху, фланец — к земле (окно в земле ⌀%s вокруг штыря). Крепёжные отверстия фланца в модели нет — "
            "разметить по разъёму вне окна.\n"
            "εr реального FR4 обычно 4,4–4,6 (в модели 4,3). Расчёт (КСВН_чувствительность.png): %s. Патч подгонять по "
            "пробной плате: уменьшение стороны на 1 %% поднимает частоту ≈ на 1 %%%s.\n"
            "Без паяльной маски (маска сдвигает частоту вниз); покрытие ENIG или HASL." % (
                f_(P["thick"]), f_(P["ground"]), f_(P["ground"]), f_(P["d"]), f_(P["dg"]), vt or "—",
                (" (для КП срезы углов масштабировать в той же пропорции — они задают разнос двух мод и центр полосы "
                 "осевого отношения)") if cp else ""))


def cur_A():
    return _G.get("_kd_A") if _G else None


def _plot_vswr_list(G, f, v, B, out, title):
    """КСВН с минимумами списком в рамке (как у генератора при > 5 минимумах), с номерами у маркеров."""
    plt = G["plt_mod"]()
    ru, fp = G["ru"], G["fp"]
    fig, a = plt.subplots(figsize=(10.5, 5.0))
    b = B["band"]
    if b:
        a.axvspan(b[0], b[1], color="#dfe9f7", lw=0)
        a.text((b[0] + b[1]) / 2, 0.985, ru("полоса КСВН ≤ 2: %s–%s ГГц" % (fp(b[0]), fp(b[1]))),
               transform=a.get_xaxis_transform(), ha="center", va="top", fontsize=9, color="#335",
               bbox=dict(fc="white", ec="none", alpha=0.85))
    a.plot(f, v, lw=2.0, color="#1f5fbf", label="КСВН (расчёт CST)")
    a.axhline(2.0, color="#c0392b", ls="--", lw=1.2, label="КСВН 2")
    for k, (fx, vx, inb) in enumerate(B["mins"], 1):
        a.plot([fx], [vx], "v", color="#16a085" if inb else "#e67e22", ms=8)
        a.annotate(str(k), (fx, vx), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=9,
                   color="#0e6655" if inb else "#a04000")
    txt = "Минимумы КСВН:\n" + "\n".join(
        ru("%d) %s ГГц, КСВН %s — %s" % (k, fp(fx, 3), fp(vx), "в полосе" if inb else "ВНЕ полосы"))
        for k, (fx, vx, inb) in enumerate(B["mins"], 1))
    a.text(0.99, 0.80, txt, transform=a.transAxes, ha="right", va="top", fontsize=8.5, multialignment="left",
           bbox=dict(fc="white", ec="#aaa", alpha=0.92))
    a.set_xlim(f.min(), f.max()); a.set_ylim(0.7, 5.0); a.grid(alpha=0.3)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.legend(loc="upper left", fontsize=9, frameon=True, framealpha=0.9)
    G["savefig"](fig, out)


def apply_hist_fix(G, A):
    """Пункты истории A['hist_fix'] = [(caption, code)] — в исходный проект work\\<id>\\prj (один раз), до копий calc/var."""
    path = G["prj_path"](A)
    H = json.load(open(path.with_suffix("") / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    have = {it["caption"] for it in H}
    todo = [(c, s) for c, s in A["hist_fix"] if c not in have]
    if not todo:
        return
    G["unlok"](path.parent)
    prj = G["start_de"]().open_project(str(path))
    try:
        for c, s in todo:
            prj.model3d.add_to_history(c, s)
        prj.save()
    finally:
        prj.close()
    G["log"]("hist_fix: добавлено в prj: %s" % [c for c, _ in todo])


# =====================================================================================================================
# круговая поляризация
# =====================================================================================================================
def probe_list(A):
    t = A.get("cp_probe_th", 30)
    return [(0, 0)] + [(t, p) for p in (0, 90, 180, 270)]


def add_probes(G, A):
    path = G["calc_path"](A)
    H = json.load(open(path.with_suffix("") / "Model" / "3D" / "ModelHistory.json", encoding="utf-8"))
    H = H["history"] if isinstance(H, dict) else H
    if any(it["caption"] == "gh: cp farfield probes" for it in H):
        return
    pr = []
    for k, (t, p) in enumerate(probe_list(A)):
        pr.append('With Probe\n.Reset\n.ID %d\n.AutoLabel 1\n.Field "efarfield"\n.Orientation "all"\n'
                  '.SetCoordinateSystemType "spherical"\n.SetPosition1 "%g"\n.SetPosition2 "%g"\n'
                  '.SetPosition3 "1000"\n.Create\nEnd With' % (101 + k, t, p))
    prj = G["start_de"]().open_project(str(path))
    try:
        prj.model3d.add_to_history("gh: cp farfield probes", "\n".join(pr))
        prj.save()
    finally:
        prj.close()
    G["log"]("cp: зонды дальнего поля добавлены: %s" % probe_list(A))


NAMES = ["Spherical linear theta re", "Spherical linear theta im", "Spherical linear phi re", "Spherical linear phi im",
         "Spherical circular left abs", "Spherical circular right abs"]


def cp_extract(G, A):
    """Комплексные Eθ/Eφ и |E_left|/|E_right| CST в сечениях E/H (те же точки, что farfield_cuts) на всех частотах
    мониторов + широкополосные зонды -> work\\<id>\\cp.json."""
    st = G["load_state"](A)
    f1, f0, f2, fr = G["ff_freqs"](A, st)
    TH = G["th_list"](A)
    ax, p0 = A["axis"], A["phi0"]
    fn = G["W"](A, "calc", "cp.txt")
    setax = ['  FarfieldPlot.SetAxesType "user"', '  FarfieldPlot.Phistart %g, %g, %g' % tuple(p0),
             '  FarfieldPlot.Thetastart %g, %g, %g' % tuple(ax)]
    code = ['  Dim h As Integer, a, i As Long', '  h = FreeFile', '  Open "%s" For Output As #h' % fn,
            '  On Error Resume Next']
    for fq in fr:
        code += ['  SelectTreeItem "Farfields\\farfield (f=%g) [1]"' % fq, '  FarfieldPlot.Reset'] + setax + [
            '  FarfieldPlot.SetPlotMode "efield"', '  FarfieldPlot.SetScaleLinear True',
            '  FarfieldPlot.SetPolarizationType "Circular"']
        for ph in (A["e_phi"], A["e_phi"] + 180, A["e_phi"] + 90, A["e_phi"] + 270):
            code += ['  FarfieldPlot.AddListEvaluationPoint %g, %d, 0, "spherical", "frequency", %g' % (t, ph % 360, fq)
                     for t in TH]
        code.append('  FarfieldPlot.CalculateList ""')
        for k, nm in enumerate(NAMES):
            code += ['  Err.Clear', '  a = Empty', '  a = FarfieldPlot.GetList("%s")' % nm,
                     '  If Err.Number = 0 And Not IsEmpty(a) Then',
                     '    Print #h, "%d %g";' % (k, fq), '    For i = 0 To UBound(a)', '      Print #h, " " & a(i);',
                     '    Next i', '    Print #h, ""', '  End If']
    code += ['  On Error GoTo 0', '  Close #h']
    prj = G["start_de"]().open_project(str(G["calc_path"](A)))
    try:
        G["vba"](prj, "\n".join(code), 3600)
        prj.save()
    finally:
        prj.close()
    n = len(TH)
    raw = {}
    for line in open(fn):
        a = line.replace(",", ".").split()
        if len(a) < 3:
            continue
        raw.setdefault("%g" % float(a[1]), {})[int(a[0])] = np.array([float(x) for x in a[2:]])
    FF = json.loads(G["W"](A, "calc", "ff.json").read_text(encoding="utf-8"))
    out = dict(freqs=[], cuts={}, probes=None)
    chk = []
    for key, d in raw.items():
        if not all(k in d for k in range(4)) or len(d[0]) != 4 * n:
            G["log"]("cp: нет данных на %s (%s)" % (key, {k: len(v) for k, v in d.items()}))
            continue
        Et = d[0] + 1j * d[1]
        Ep = d[2] + 1j * d[3]
        ER = np.abs(Et + 1j * Ep) / math.sqrt(2)          # E_R = (Eθ + jEφ)/√2 (e^{jωt}), сверено с CST ниже
        EL = np.abs(Et - 1j * Ep) / math.sqrt(2)
        if 4 in d and 5 in d and len(d[4]) == 4 * n:
            m = (ER + EL) > 1e-9 * (ER + EL).max()
            chk.append(float(np.max(np.abs(np.r_[ER[m] - d[5][m], EL[m] - d[4][m]])) / (ER + EL).max()))
        cut = {}
        for c, sl in (("E", (slice(0, n), slice(n, 2 * n))), ("H", (slice(2 * n, 3 * n), slice(3 * n, 4 * n)))):
            r1, r2 = ER[sl[0]], ER[sl[1]]
            l1, l2 = EL[sl[0]], EL[sl[1]]
            R = np.r_[r2[::-1], r1[1:]]
            L = np.r_[l2[::-1], l1[1:]]
            gt = np.array(FF[key][c])                       # реализованное усиление (всё), дБи
            fr_R = R ** 2 / np.maximum(R ** 2 + L ** 2, 1e-30)
            cut[c] = dict(R=list(R), L=list(L), AR=list(ar_db(R, L)),
                          GR=list(gt + 10 * np.log10(np.maximum(fr_R, 1e-12))),
                          GL=list(gt + 10 * np.log10(np.maximum(1 - fr_R, 1e-12))))
        cut["ang"] = FF[key]["ang"]
        out["cuts"][key] = cut
        out["freqs"].append(float(key))
    out["freqs"].sort()
    out["cst_check"] = max(chk) if chk else None
    # широкополосные зонды
    try:
        import cst.results as cr
        m3 = cr.ProjectFile(str(G["calc_path"](A)), allow_interactive=True).get_3d()
        items = [x for x in m3.get_tree_items() if "Probes" in x and "Farfield" in x]
        pr = {}
        for t, p in probe_list(A):
            comp = {}
            for c in ("Theta", "Phi"):
                cand = [x for x in items if ("(%g %g 1000)" % (t, p)) in x and ("(%s)" % c) in x]
                if not cand:
                    raise RuntimeError("нет зонда %s %s %s; есть: %s" % (t, p, c, items[:6]))
                it = m3.get_result_item(cand[0], run_id=max(m3.get_run_ids(cand[0])))
                comp["f"] = np.array(it.get_xdata(), float)
                comp[c] = np.array([complex(z) for z in it.get_ydata()])
            R = np.abs(comp["Theta"] + 1j * comp["Phi"]) / math.sqrt(2)
            L = np.abs(comp["Theta"] - 1j * comp["Phi"]) / math.sqrt(2)
            pr["%g %g" % (t, p)] = dict(R=list(R), L=list(L), AR=list(ar_db(R, L)))
            pr["f"] = list(comp["f"])
        out["probes"] = pr
    except Exception as e:
        G["log"]("cp: зонды не прочитаны: %s" % repr(e)[:200])
    G["W"](A, "cp.json").write_text(json.dumps(out), encoding="utf-8")
    G["log"]("cp: частот %d, сверка с CST left/right: %s, зонды: %s" % (
        len(out["freqs"]), out["cst_check"], "есть" if out["probes"] else "НЕТ"))
    return out


def ar_db(R, L):
    R, L = np.asarray(R, float), np.asarray(L, float)
    return 20 * np.log10((R + L) / np.maximum(np.abs(R - L), 1e-12 * (R + L + 1e-30)))


def ar_bands(f, ar, lim=3.0):
    ok = ar <= lim
    out = []
    i = 0
    while i < len(f):
        if ok[i]:
            j = i
            while j + 1 < len(f) and ok[j + 1]:
                j += 1
            a = f[i] if i == 0 else float(np.interp(lim, [ar[i], ar[i - 1]], [f[i], f[i - 1]]))
            b = f[j] if j == len(f) - 1 else float(np.interp(lim, [ar[j], ar[j + 1]], [f[j], f[j + 1]]))
            out.append([float(a), float(b)])
            i = j + 1
        else:
            i += 1
    return out


def sector(ang, ar, lim=3.0):
    """Сектор вокруг оси (θ = 0), где AR ≤ lim: (θ-, θ+) с интерполяцией; None, если на оси AR > lim."""
    ang, ar = np.asarray(ang), np.asarray(ar)
    i0 = int(np.argmin(np.abs(ang)))
    if ar[i0] > lim:
        return None
    r = i0
    while r + 1 < len(ar) and ar[r + 1] <= lim:
        r += 1
    l = i0
    while l - 1 >= 0 and ar[l - 1] <= lim:
        l -= 1
    ar_ = float(np.interp(lim, [ar[r], ar[r + 1]], [ang[r], ang[r + 1]])) if r + 1 < len(ar) else float(ang[r])
    al_ = float(np.interp(lim, [ar[l], ar[l - 1]], [ang[l], ang[l - 1]])) if l > 0 else float(ang[l])
    return al_, ar_


def cp_summary(G, A, st):
    """Сводка КП: направление вращения, осевое отношение, полоса AR ≤ 3 дБ, усиления RHCP/LHCP, секторы."""
    cp = json.loads(G["W"](A, "cp.json").read_text(encoding="utf-8"))
    s2 = st["solve2"]
    f1, f0, f2 = s2["f1"], s2["f0"], s2["f2"]
    S = dict(cp=cp)
    ks = sorted(cp["cuts"], key=float)
    i0 = lambda c: int(np.argmin(np.abs(np.asarray(c["ang"]))))
    S["mon"] = [dict(f=float(k), R=cp["cuts"][k]["E"]["R"][i0(cp["cuts"][k])], L=cp["cuts"][k]["E"]["L"][i0(cp["cuts"][k])],
                     AR=cp["cuts"][k]["E"]["AR"][i0(cp["cuts"][k])], GR=cp["cuts"][k]["E"]["GR"][i0(cp["cuts"][k])],
                     GL=cp["cuts"][k]["E"]["GL"][i0(cp["cuts"][k])]) for k in ks]
    k0 = "%g" % f0
    c0 = cp["cuts"][k0]
    rhcp = c0["E"]["R"][i0(c0)] >= c0["E"]["L"][i0(c0)]
    S["rhcp"] = rhcp
    S["hand_ru"] = "правое (RHCP)" if rhcp else "левое (LHCP)"
    if cp.get("probes"):
        P = cp["probes"]
        f = np.array(P["f"])
        ar = np.array(P["0 0"]["AR"])
        sel = (f >= min(f1, f0) - 0.5 * (f2 - f1)) & (f <= max(f2, f0) + 0.5 * (f2 - f1))
        S["f"], S["ar"] = f, ar
        ring = np.max([np.array(P[k]["AR"]) for k in P if k not in ("f", "0 0")], axis=0)
        S["ring"] = ring
        j = int(np.argmin(np.where(sel, ar, 1e9)))
        S["armin"], S["farmin"] = float(ar[j]), float(f[j])
        bands = ar_bands(f, ar)
        S["arbands"] = bands
        bsel = [b for b in bands if b[0] <= S["farmin"] <= b[1]]
        S["arband"] = bsel[0] if bsel else None
        S["ar_at"] = {x: float(np.interp(x, f, ar)) for x in (f1, f0, f2)}
        S["ring_at"] = {x: float(np.interp(x, f, ring)) for x in (f1, f0, f2)}
        rb = ar_bands(f, ring)
        rsel = [b for b in rb if b[0] <= S["farmin"] <= b[1]]
        S["ringband"] = rsel[0] if rsel else None
    else:                                   # без зондов — по мониторам
        f = np.array([m["f"] for m in S["mon"]])
        ar = np.array([m["AR"] for m in S["mon"]])
        S["f"], S["ar"], S["ring"] = f, ar, None
        j = int(np.argmin(ar))
        S["armin"], S["farmin"] = float(ar[j]), float(f[j])
        S["arbands"] = ar_bands(f, ar)
        bsel = [b for b in S["arbands"] if b[0] <= S["farmin"] <= b[1]]
        S["arband"] = bsel[0] if bsel else None
        S["ar_at"] = {x: float(np.interp(x, f, ar)) for x in (f1, f0, f2)}
        S["ring_at"], S["ringband"] = None, None
    # секторы AR ≤ 3 дБ в сечениях на f0 и на частоте монитора, ближайшей к минимуму AR
    kb = min(ks, key=lambda k: abs(float(k) - S["farmin"]))
    S["kbest"] = kb
    S["sect"] = {kk: {c: sector(cp["cuts"][kk]["ang"], cp["cuts"][kk][c]["AR"]) for c in ("E", "H")} for kk in {k0, kb}}
    return S


def ell(ar_db_):
    return 10 ** (-ar_db_ / 20)


def cp_text(G, A, st):
    """Текст для раздела «Характеристики» паспорта."""
    fm = f_
    s2 = st["solve2"]
    f1, f0, f2 = s2["f1"], s2["f0"], s2["f2"]
    S = cp_summary(G, A, st)
    vb = s2["band"] or [f1, f2]
    L = ["Поляризация — КРУГОВАЯ, направление вращения %s в главном направлении (+z, θ = 0): по оси |E_%s| > |E_%s|; "
         "вращение — по IEEE (RHCP: по часовой стрелке при взгляде вдоль направления распространения; составляющие CST "
         "«circular right/left» совпадают с нашими: расхождение %s)." % (
             S["hand_ru"], "R" if S["rhcp"] else "L", "L" if S["rhcp"] else "R",
             "< 0,01 %" if (S["cp"]["cst_check"] or 0) < 1e-4 else fm(100 * S["cp"]["cst_check"], 2) + " %")]
    src = "зонд дальнего поля на оси, широкополосно" if S["cp"].get("probes") else "мониторы ДН"
    L.append("Осевое отношение (AR) по оси (%s): минимум %s дБ на %s ГГц (коэффициент эллиптичности %s)." % (
        src, fm(S["armin"]), fm(S["farmin"], 3), fm(ell(S["armin"]))))
    if S["arband"]:
        a, b = S["arband"]
        inside = a >= vb[0] - 1e-6 and b <= vb[1] + 1e-6
        ov = max(0.0, min(b, vb[1]) - max(a, vb[0]))
        L.append("Полоса AR ≤ 3 дБ (эллиптичность ≥ 0,71) по оси: %s–%s ГГц (%s МГц, %s %%) — %s полосы КСВН ≤ 2 "
                 "(%s–%s ГГц)%s." % (fm(a, 3), fm(b, 3), fm((b - a) * 1000, 0), fm(100 * (b - a) / A["f0"], 1),
                                     "внутри" if inside else ("частично вне" if ov > 0 else "ВНЕ"),
                                     fm(vb[0], 3), fm(vb[1], 3),
                                     "" if inside else "; общая часть %s МГц" % fm(ov * 1000, 0)))
        if not (a <= A["f0"] <= b):
            L.append("ВНИМАНИЕ: номинал %s ГГц вне полосы AR ≤ 3 дБ (AR на %s ГГц = %s дБ): центр круговой поляризации "
                     "модели — %s ГГц. Чтобы перенести его на номинал, все размеры патча (сторону, срезы углов и "
                     "смещение штыря) уменьшить ≈ на %s %% (частота обратно пропорциональна размеру) и проверить "
                     "расчётом/пробным образцом." % (
                         fm(A["f0"], 3), fm(A["f0"], 3), fm(S["ar_at"][f0]), fm(S["farmin"], 3),
                         fm(100 * (1 - S["farmin"] / A["f0"]), 1)))
    else:
        L.append("ВНИМАНИЕ: AR ≤ 3 дБ по оси не достигается ни на одной частоте диапазона расчёта.")
    L.append("AR по оси на f1 / f0 / f2 (%s / %s / %s ГГц): %s / %s / %s дБ (эллиптичность %s / %s / %s)." % (
        fm(f1, 3), fm(f0, 3), fm(f2, 3), *[fm(S["ar_at"][x]) for x in (f1, f0, f2)],
        *[fm(ell(S["ar_at"][x])) for x in (f1, f0, f2)]))
    if S["ring_at"]:
        L.append("Худшее AR на конусе θ = %d° (4 зонда φ = 0/90/180/270°) на f1 / f0 / f2: %s / %s / %s дБ%s." % (
            A.get("cp_probe_th", 30), *[fm(S["ring_at"][x]) for x in (f1, f0, f2)],
            ("; полоса AR ≤ 3 дБ на конусе %s–%s ГГц" % (fm(S["ringband"][0], 3), fm(S["ringband"][1], 3))) if S["ringband"]
            else "; AR ≤ 3 дБ на конусе не достигается"))
    co, cx = ("R", "L") if S["rhcp"] else ("L", "R")
    L.append("Реализованное усиление по оси, дБи (основная %sHCP / кросс %sHCP / AR, дБ):" % (co, cx))
    for m in S["mon"]:
        L.append("  %s ГГц: %s / %s / %s" % (fm(m["f"], 3), fm(m["G" + co]), fm(m["G" + cx]), fm(m["AR"])))
    for kk in sorted(S["sect"], key=float):
        sct = S["sect"][kk]
        fs = lambda s: ("от %s° до %s°" % (fm(s[0], 0), fm(s[1], 0))) if s else "на оси AR > 3 дБ"
        L.append("Сектор AR ≤ 3 дБ на %s ГГц: %s — %s; %s — %s." % (fm(float(kk), 3), A["e_name"], fs(sct["E"]),
                                                                   A["h_name"], fs(sct["H"])))
    L.append("Графики: Осевое_отношение.png (AR и эллиптичность по частоте), КП_усиление.png, КП_ДН_и_AR_<f>ГГц.png "
             "(круговые составляющие ДН и AR по углу на %s ГГц%s)." % (
                 fm(f0, 3), "" if S["kbest"] == "%g" % f0 else " и %s ГГц" % fm(float(S["kbest"]), 3)))
    return "\n".join(L) + "\n", S


def cp_package(G, A, st, PK, logl):
    plt = G["plt_mod"]()
    fp, fm, ru = G["fp"], G["fm"], G["ru"]
    s2 = st["solve2"]
    f1, f0, f2 = s2["f1"], s2["f0"], s2["f2"]
    txt, S = cp_text(G, A, st)
    H4 = PK / "04_Характеристики"
    vb = s2["band"] or [f1, f2]
    hand = S["hand_ru"]
    # ---- 1. AR и эллиптичность по частоте
    fig, (a, b) = plt.subplots(2, 1, figsize=(10.5, 7.2), sharex=True)
    f, ar = np.asarray(S["f"]), np.asarray(S["ar"])
    span = vb[1] - vb[0]
    lo = max(f.min(), min(vb[0], (S["arband"] or vb)[0]) - 1.5 * span)
    hi = min(f.max(), max(vb[1], (S["arband"] or vb)[1]) + 1.5 * span)
    m = (f >= lo) & (f <= hi)
    for ax_ in (a, b):
        ax_.axvspan(vb[0], vb[1], color="#dfe9f7", lw=0, label="полоса КСВН ≤ 2")
        if S["arband"]:
            ax_.axvspan(S["arband"][0], S["arband"][1], ymin=0, ymax=0.06, color="#2e9e5b", lw=0, alpha=0.8,
                        label="полоса AR ≤ 3 дБ (ось)")
    a.plot(f[m], ar[m], lw=2, color="#1f5fbf", label="AR по оси (θ = 0)")
    if S["ring"] is not None:
        a.plot(f[m], np.asarray(S["ring"])[m], lw=1.4, ls="--", color="#8e44ad",
               label="худшее AR на конусе θ = %d°" % A.get("cp_probe_th", 30))
    mf = [x["f"] for x in S["mon"]]
    a.plot(mf, [x["AR"] for x in S["mon"]], "o", color="#c0392b", ms=5, label="по мониторам ДН (контроль)")
    a.axhline(3, color="#c0392b", ls=":", lw=1.2, label="AR 3 дБ")
    a.plot([S["farmin"]], [S["armin"]], "v", color="#16a085", ms=9)
    a.annotate(ru("минимум AR %s дБ на %s ГГц\n%s" % (fp(S["armin"]), fp(S["farmin"], 3),
                                                    "в полосе КСВН" if vb[0] <= S["farmin"] <= vb[1] else "ВНЕ полосы КСВН")),
               (S["farmin"], S["armin"]), textcoords="axes fraction", xytext=(0.03, 0.80), fontsize=9,
               bbox=dict(fc="white", ec="#bbb"), arrowprops=dict(arrowstyle="-|>", color="#777", lw=0.8))
    a.set_ylim(0, 15); a.set_ylabel("Осевое отношение, дБ"); a.grid(alpha=0.3)
    a.legend(loc="upper right", fontsize=8.5, framealpha=0.9)
    a.set_title("Круговая поляризация: %s вращение — %s" % (hand, A.get("title_ru", "")), fontsize=11)
    b.plot(f[m], ell(ar[m]), lw=2, color="#1f5fbf", label="по оси (θ = 0)")
    if S["ring"] is not None:
        b.plot(f[m], ell(np.asarray(S["ring"])[m]), lw=1.4, ls="--", color="#8e44ad",
               label="худшее на конусе θ = %d°" % A.get("cp_probe_th", 30))
    b.axhline(ell(3), color="#c0392b", ls=":", lw=1.2, label="0,71 (AR 3 дБ)")
    b.set_ylim(0, 1.02); b.set_xlim(lo, hi); b.grid(alpha=0.3)
    b.set_xlabel("Частота, ГГц"); b.set_ylabel("Коэффициент эллиптичности\n(малая / большая ось)")
    b.legend(loc="lower right", fontsize=8.5, framealpha=0.9)
    G["savefig"](fig, H4 / "Осевое_отношение.png")
    # ---- 2. усиление RHCP/LHCP по частоте
    co, cx = ("R", "L") if S["rhcp"] else ("L", "R")
    fig, a = plt.subplots(figsize=(10.5, 4.8))
    a.axvspan(vb[0], vb[1], color="#dfe9f7", lw=0, label="полоса КСВН ≤ 2")
    a.plot(mf, [x["G" + co] for x in S["mon"]], "o-", lw=2, color="#1f5fbf", label="основная поляризация %sHCP" % co)
    a.plot(mf, [x["G" + cx] for x in S["mon"]], "s--", lw=1.5, color="#c0392b", label="кросс-поляризация %sHCP" % cx)
    last = -1e9
    for x in S["mon"]:
        if x["f"] - last < 0.025 * (mf[-1] - mf[0] + 1e-9) * 3:
            continue
        last = x["f"]
        a.annotate(ru("%.1f" % x["G" + co]), (x["f"], x["G" + co]), textcoords="offset points", xytext=(0, 7),
                   ha="center", fontsize=8.5)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("Реализованное усиление по оси, дБи"); a.grid(alpha=0.3)
    a.set_ylim(min(x["G" + cx] for x in S["mon"]) - 3, max(x["G" + co] for x in S["mon"]) + 3)
    a.legend(loc="lower left", fontsize=9, framealpha=0.9)
    a.set_title("Усиление по оси по круговым составляющим (%s вращение)" % hand, fontsize=11)
    G["savefig"](fig, H4 / "КП_усиление.png")
    # ---- 3. ДН RHCP/LHCP и AR по углу: на f0 и на частоте монитора, ближайшей к минимуму AR
    for kk in sorted({"%g" % f0, S["kbest"]}, key=float):
        fq = float(kk)
        cut = S["cp"]["cuts"][kk]
        ang = np.asarray(cut["ang"])
        fig = plt.figure(figsize=(13, 10))
        gm = max(max(cut["E"]["G" + co]), max(cut["H"]["G" + co]))
        top = 5 * math.ceil((gm + 1) / 5)
        bot = top - 40
        for k, (c, nm) in enumerate((("E", A["e_name"]), ("H", A["h_name"]))):
            ax_ = fig.add_subplot(2, 2, k + 1, projection="polar")
            ax_.set_theta_zero_location("N"); ax_.set_theta_direction(-1)
            ax_.plot(np.radians(ang), np.clip(cut[c]["G" + co], bot, None), lw=1.8, color="#1f5fbf",
                     label="%sHCP (основная)" % co)
            ax_.plot(np.radians(ang), np.clip(cut[c]["G" + cx], bot, None), lw=1.4, ls="--", color="#c0392b",
                     label="%sHCP (кросс)" % cx)
            ax_.set_ylim(bot, top)
            tk = list(range(int(top) - 10, int(bot), -10))[::-1]
            ax_.set_yticks(tk); ax_.set_yticklabels([("%d дБи" % t).replace("-", "−") for t in tk], fontsize=8)
            ax_.set_rlabel_position(100); ax_.tick_params(labelsize=8)
            ax_.set_title(nm, fontsize=11, pad=14)
            if k == 0:
                ax_.legend(loc="lower left", bbox_to_anchor=(-0.25, -0.12), fontsize=9, frameon=False)
            b = fig.add_subplot(2, 2, k + 3)
            mm = np.abs(ang) <= 90
            b.plot(ang[mm], np.asarray(cut[c]["AR"])[mm], lw=1.8, color="#1f5fbf")
            b.axhline(3, color="#c0392b", ls=":", lw=1.2)
            sc = sector(ang, cut[c]["AR"])
            if sc:
                b.axvspan(sc[0], sc[1], color="#e3f4e8", lw=0)
                b.text(0, 0.97, ru("AR ≤ 3 дБ: %s…%s°" % (fp(sc[0], 0), fp(sc[1], 0))), transform=b.get_xaxis_transform(),
                       ha="center", va="top", fontsize=9, bbox=dict(fc="white", ec="none", alpha=0.85))
            else:
                b.text(0, 0.97, "на оси AR > 3 дБ", transform=b.get_xaxis_transform(),
                       ha="center", va="top", fontsize=9, bbox=dict(fc="white", ec="none", alpha=0.85))
            b.set_xlim(-90, 90); b.set_ylim(0, 20); b.set_xticks(range(-90, 91, 15)); b.grid(alpha=0.3)
            b.set_xlabel("θ от оси, град (%s)" % nm); b.set_ylabel("Осевое отношение, дБ")
        fig.suptitle(ru("Круговые составляющие реализованного усиления и осевое отношение на %s ГГц%s (%s вращение)" % (
            fp(fq, 3), " (номинал)" if kk == "%g" % f0 else " (у минимума AR)", hand)), fontsize=11)
        fig._rect = (0, 0, 1, 0.96)
        G["savefig"](fig, H4 / ("КП_ДН_и_AR_%sГГц.png" % fp(fq, 3)))
    logl.append("КП: %s; AR мин %s дБ на %s ГГц; полоса AR≤3 %s" % (hand, fm(S["armin"]), fm(S["farmin"], 3), S["arband"]))
