# -*- coding: utf-8 -*-
"""Пакеты «Антенны в продакшн» для пяти излучателей ФАР Ka 34 ГГц проекта reshetca7 (ε 2,4; волновод ⌀6,2 в трубке ⌀7, пластина 30×30×2).
  python make_pkg_r7.py [ключи] [--drawings]      (системный Python 3.12 с cadquery/ezdxf; CST не нужен - проекты уже посчитаны)
Перед первым запуском: python r7_cad.py (STEP/STL/виды в package\\out). Образец - C:\\WORK\\reshetca62\\pkg\\make_pkg_ka.py.
Структура пакета: 01_STEP_STL, 02_CST, 03_Чертежи, 04_Характеристики, ПАСПОРТ.txt."""
import json
import shutil
import sys
from datetime import date

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
for p in (r"C:\WORK\reshetca7\package", r"C:\WORK\rod143", r"C:\WORK\gostlib"):
    sys.path.insert(0, p)
import pkglib as pl  # noqa: E402
import rodpkg as rp  # noqa: E402
import libpath  # noqa: E402
import rod_eskd as RE  # noqa: E402
import r7_eskd  # noqa: E402
import r7_simple  # noqa: E402
from r7_def import RAD, geom, BASE, OUT, RG, WALL, ZF, TP, PS  # noqa: E402

ru = pl.ru
fm = RE.fm
FF = [33.0, 33.5, 34.0, 34.5, 35.0]
BAND = (33.0, 35.0)
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)
RADJ = json.load(open(BASE / "итог" / "radiators.json", encoding="utf-8"))


def commas(ax):
    from matplotlib.ticker import FuncFormatter
    fmt_ = FuncFormatter(lambda x, _: ("%g" % round(x, 4)).replace(".", ",").replace("-", "−"))
    ax.xaxis.set_major_formatter(fmt_); ax.yaxis.set_major_formatter(fmt_)


plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.35})


def pattern(S, f):
    """КНД основной поляризации (E ∥ y), дБи - как rad_report.pattern."""
    a = np.loadtxt(S["ff"]["%g" % f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def cut(D, iph):
    j2 = (iph + len(PH) // 2) % len(PH)
    return np.concatenate([D[:91, j2][::-1], D[1:91, iph]])


def width(c):
    x = np.arange(-90, 91)
    pk, i0 = c.max(), int(np.argmax(c))
    lo = hi = i0
    while lo > 0 and c[lo] > pk - 3:
        lo -= 1
    while hi < len(c) - 1 and c[hi] > pk - 3:
        hi += 1
    return float(x[hi] - x[lo])


def chars(key):
    rj = RADJ[key]
    S = json.load(open(BASE / "work" / (RAD[key]["spec"] + "_out") / "summary.json", encoding="utf-8"))
    d = next(v for k, v in S["s"].items() if "S-Parameters" in k)
    f = np.array(d["x"])
    v = pl.vswr(np.array([complex(*z) for z in d["y"]]))
    eff = {}
    for k, vv in S["s"].items():
        if "Efficienc" in k and isinstance(vv, dict):
            for x, y in zip(vv["x"], vv["y"]):
                eff.setdefault("%g" % x, [np.nan, np.nan])[0 if "Rad" in k else 1] = y[0]
    m = {"eff": eff, "cuts": {}}
    for fr in FF:
        D = pattern(S, fr)
        E, H = cut(D, 30), cut(D, 0)
        m["D%g" % fr] = float(D[0, 0])
        m["wE%g" % fr], m["wH%g" % fr] = width(E), width(H)
        m["G%g" % fr] = float(D[0, 0] + 10 * np.log10(eff["%g" % fr][1]))
        m["cuts"][fr] = (E, H)
    for fr in ("33", "34", "35"):                         # сверка с итог\radiators.json
        p = rj["pat"][fr]
        assert abs(p["D"] - m["D" + fr]) < 0.05 and p["wE"] == m["wE" + fr] and p["wH"] == m["wH" + fr], (key, fr)
    assert abs(float(v[(f >= 33) & (f <= 35)].max()) - rj["vswr_max"]) < 1e-3
    mins = [x for x in rj["minima"] if BAND[0] <= x <= BAND[1]]
    return f, v, m, mins


# ---------------------------------------------------------------------------------------------------- графики (ЧБ печать)
def plot_vswr(f, v, mins, out, title):
    fig, a = plt.subplots(figsize=(10, 4.8))
    a.axvspan(*BAND, facecolor="#e8e8e8", edgecolor="#9a9a9a", hatch="//", lw=0, zorder=0)
    sel = (f >= BAND[0]) & (f <= BAND[1])
    a.plot(f, v, "k-", lw=2.0, label=ru("КСВН (CST), макс. в 33–35 ГГц %.2f" % v[sel].max()), zorder=3)
    a.axhline(1.2, color="k", ls="--", lw=1.0, label="КСВН 1,2", zorder=2)
    ytop = max(1.4, min(3.0, float(v.max()) + 0.05))
    a.set_xlim(32, 35); a.set_ylim(1, ytop)
    a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН"); a.set_title(title, fontsize=11)
    a.text(34.0, ytop - 0.012 * (ytop - 1), ru("рабочая полоса 33–35 ГГц"), ha="center", va="top", fontsize=9,
           bbox=dict(fc="white", ec="none", pad=1.5), zorder=4)
    last = None
    for i, fx in enumerate(mins):
        vx = float(np.interp(fx, f, v))
        lvl = 0.30 if (last is None or fx - last > 0.45) else 0.48
        ty = 1 + lvl * (ytop - 1)
        tx = min(max(fx, 33.25), 34.75)
        a.plot([fx], [vx], "ko", ms=5, mfc="white", zorder=5)
        a.annotate(ru("%.2f ГГц\nКСВН %.3f" % (fx, vx)).replace(".", ","), (fx, vx), (tx, ty), ha="center", va="bottom", fontsize=8.5,
                   arrowprops=dict(arrowstyle="-", lw=0.7, color="k", shrinkB=4), bbox=dict(fc="white", ec="0.4", lw=0.5, pad=2), zorder=6)
        last = fx
    a.legend(loc="upper left", fontsize=9, frameon=True, framealpha=1)
    commas(a)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


STY = {33.0: dict(ls="-", lw=1.8, color="k"), 34.0: dict(ls="--", lw=1.6, color="k"), 35.0: dict(ls="-.", lw=1.4, color="0.35")}


def plot_pat(m, out, title):
    x = np.arange(-90, 91)
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.8), sharey=True)
    top = 5 * np.ceil((max(m["D%g" % f] for f in STY) + 1) / 5)
    for j, (ax, nm) in enumerate(zip(axs, ("E-плоскость (yz, φ = 90°)", "H-плоскость (xz, φ = 0°)"))):
        for fr, st in STY.items():
            c = m["cuts"][fr][j]
            ax.plot(x, c, label=ru("%g ГГц: КНД %.1f дБи, −3 дБ %g°" % (fr, c[90], m[("wE" if j == 0 else "wH") + "%g" % fr])), **st)
        ax.set_xlim(-90, 90); ax.set_xticks(range(-90, 91, 15)); ax.set_ylim(top - 40, top)
        ax.set_xlabel("Угол от оси θ, град"); ax.set_title(nm, fontsize=11)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=8.5, frameon=False)
        commas(ax)
    axs[0].set_ylabel("КНД (основная поляризация), дБи")
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


def table_rows(f, v, m):
    rows = [["Частота, ГГц", "КСВН", "КНД, дБи", "Реализ. усиление, дБи", "КПД излучения", "Ширина ДН −3 дБ E, °", "Ширина ДН −3 дБ H, °"]]
    for fr in FF:
        rows.append([ru("%g" % fr), ru("%.3f" % np.interp(fr, f, v)), ru("%.1f" % m["D%g" % fr]), ru("%.1f" % m["G%g" % fr]),
                     ru("%.2f" % m["eff"]["%g" % fr][0]), "%g" % m["wE%g" % fr], "%g" % m["wH%g" % fr]])
    return rows


def plot_table(rows, out, title):
    fig, a = plt.subplots(figsize=(11, 3.4))
    a.axis("off")
    hdr = ["Частота,\nГГц", "КСВН", "КНД,\nдБи", "Реализ. усиле-\nние, дБи", "КПД\nизлучения", "Ширина ДН\n−3 дБ E, °", "Ширина ДН\n−3 дБ H, °"]
    t = a.table(cellText=rows[1:], colLabels=hdr, loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1, 1.6)
    for (r, c), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#e6e6e6"); cell.set_text_props(weight="bold"); cell.set_height(cell.get_height() * 1.9)
    a.set_title(title, fontsize=11)
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)


# ---------------------------------------------------------------------------------------------------- пакет
def build(key, only_drawings=False):
    rd, g = RAD[key], geom(key)
    PK = libpath.pkg_dir(rd["name"])
    D = {k: PK / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}
    f, v, m, mins = chars(key)
    sel = (f >= BAND[0]) & (f <= BAND[1])
    prof = g["prof"]
    mass_g = RE.rod_volume(prof) * 1.04e-3
    sh = rd["code"]
    vmax = v[sel].max()
    ch = {"mass_g": ru("%.2f" % mass_g), "lines": [
        "Полоса 33–35 ГГц, вход - круглый волновод ⌀6,2 (волна H11)",
        "КСВН в полосе не более %s (34 ГГц - %s)" % (ru("%.2f" % vmax), ru("%.2f" % np.interp(34, f, v))),
        "КНД по оси %s дБи (33 / 34 / 35 ГГц)" % " / ".join(ru("%.1f" % m["D%g" % x]) for x in (33, 34, 35)),
        "Ширина ДН по −3 дБ на 34 ГГц: E %g°, H %g°" % (m["wE34"], m["wH34"]),
        "КПД излучения %s (потери в диэлектрике)" % ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
    ], "notes": [
        "Характеристики - одиночного излучателя на пластине 30×30; в решётке их меняет взаимное влияние.",
        "Цилиндр ⌀6,2 сидит в волноводе без упора - положение выдерживать по чертежу.",
    ]}
    if key == "prof3":
        ch["notes"].append("Этот вариант установлен в решётках проекта.")
    log = []
    if only_drawings:
        n = r7_eskd.drawings(key, D["03_Чертежи"], log) + r7_simple.build(key, ch, D["03_Чертежи"])
        print(key, "перерисовано, замечаний", n)
        return n
    shutil.rmtree(PK, ignore_errors=True)
    for dd in D.values():
        dd.mkdir(parents=True)
    o = OUT / key
    # ---------------- 01 STEP/STL
    shutil.copy2(o / "cad" / "assembly.step", D["01_STEP_STL"] / ("Сборка_излучатель_%s.stp" % sh))
    shutil.copy2(o / "cad" / "rod.step", D["01_STEP_STL"] / ("Стержень_%s.stp" % sh))
    shutil.copy2(o / "stl" / "rod.stl", D["01_STEP_STL"] / ("Стержень_%s.stl" % sh))
    rp.readme(D["01_STEP_STL"] / "README.txt", """
Сборка_излучатель_{s}.stp - стержень, трубка ⌀7/⌀6,2 (z = −34…−2) и пластина 30×30×2 с отверстием ⌀6,2 (z = −2…0) (STEP AP214, CadQuery).
Ось излучателя - Z, излучение в сторону +Z; наружная плоскость пластины - z = 0, вход (волна H11) - снизу трубки, z = −34.
Стержень_{s}.stp / .stl - стержень отдельно (тело вращения из тех же участков, что в модели CST): STEP для CAD и двоичный STL
в миллиметрах для печати.
Печать: ABS (εr 2,4), предварительная сушка, сопло 0,2 мм, 100 % концентрическое заполнение, ось стержня вертикально;
после печати - мелкая шлифовка и контроль посадочного диаметра ⌀6,2 (посадка в волновод без зазора).""".format(s=sh))
    # ---------------- 02 CST
    nm = "Излучатель_%s_34GHz" % sh
    rp.copy_cst(BASE / "work" / (rd["spec"] + ".cst"), D["02_CST"], nm)
    n = pl.make_bas(BASE / "work" / rd["spec"], D["02_CST"] / (nm + "_CST2024.bas"), [],
                    ["Radiator %s (reshetca7): dielectric rod eps 2.4 in D6.2 circular waveguide (tube D7), plate 30x30x2, port H11 at z = -34" % sh,
                     "Run in CST 2024: new MWS project, Macros -> Run, then start TD solver (single port, default excitation)."],
                    skip=("distributed computing", "excitation"))
    rp.readme(D["02_CST"] / "README.txt", """
{nm}.cst - проект CST Studio Suite 2026 с результатами: излучатель {s} ({short}) - стержень εr 2,4, tgδ 0,0055 в волноводе ⌀6,2
(трубка ⌀7, стенка 0,4), пластина 30×30×2; порт - волна H11 в волноводе на z = −34 (поляризация E ∥ y), сетка λ/12,
симметрия x = 0 / y = 0; мониторы дальнего поля 33; 33,5; 34; 34,5; 35 ГГц. В проекте возбуждение задано списком «arr»
(один порт с амплитудой 1) - так считались решётки проекта; результат тот же, что у обычного возбуждения порта.
{nm}_CST2024.bas - макрос для CST 2024: строит модель с нуля ({n} пунктов истории). New Project -> MW & RF & Optical ->
Antennas, затем Home -> Macros -> Run Macro -> выбрать .bas и запустить решатель Time Domain (порт один - возбуждается по умолчанию).
Генератор модели: C:\\WORK\\reshetca7\\gen.py specs\\{spec}.json.""".format(nm=nm, s=sh, short=rd["short"], n=n, spec=rd["spec"]))
    # ---------------- 03 чертежи
    nb = r7_eskd.drawings(key, D["03_Чертежи"], log)
    rp.write_dxf_profile(D["03_Чертежи"] / ("Стержень_%s_1-1.dxf" % sh), [(s, r) for s, r in prof])
    nb += r7_simple.build(key, ch, D["03_Чертежи"])
    # ---------------- 04 характеристики
    H4 = D["04_Характеристики"]
    plot_vswr(f, v, mins, H4 / "КСВН.png", "КСВН излучателя «%s» (одиночный, пластина 30×30), CST 2026" % rd["short"])
    plot_pat(m, H4 / "ДН_E_H_33-34-35ГГц.png", "ДН излучателя «%s»: КНД основной поляризации, θ от оси стержня" % rd["short"])
    rows = table_rows(f, v, m)
    plot_table(rows, H4 / "Таблица_характеристик.png", "Характеристики излучателя «%s» (CST 2026, потери εr 2,4 / tgδ 0,0055 учтены)" % rd["short"])
    (H4 / "Таблица_характеристик.csv").write_text("\n".join(";".join(r) for r in rows) + "\n", encoding="utf-8-sig")
    for fn in ("Модель_перспектива.png", "Модель_разрез.png"):
        shutil.copy2(o / "img" / fn, H4 / fn)
    rp.readme(H4 / "README.txt", """
КСВН.png - КСВН 32–35 ГГц, рабочая полоса 33–35 ГГц заштрихована, минимумы в полосе подписаны.
ДН_E_H_33-34-35ГГц.png - сечения ДН (КНД основной поляризации, дБи) в E- и H-плоскости на 33, 34 и 35 ГГц
(сплошная / штриховая / штрихпунктирная - для чёрно-белой печати).
Таблица_характеристик.png / .csv - КСВН, КНД, реализованное усиление (КНД + 10·lg полного КПД), КПД излучения,
ширина ДН по −3 дБ на 33; 33,5; 34; 34,5; 35 ГГц.
Модель_перспектива.png, Модель_разрез.png - виды 3D-модели (не конструкторские документы).""")
    # ---------------- паспорт
    zb, zc, ztop = g["zb"], g["zc"], g["ztop"]
    br = g["br"]
    segs = []
    for a_, b_ in zip(br[:-1], br[1:]):
        r1 = RE.r_at(prof, a_ + 1e-6)
        r2 = RE.r_at(prof, b_ - 1e-6)
        if g["head"] and a_ >= g["head"][0] - 1e-6:
            segs.append("головка-полуэллипсоид ⌀%s высотой %s мм" % (fm(2 * r1), fm(b_ - a_)))
        elif abs(r1 - r2) < 1e-4:
            segs.append("цилиндр ⌀%s×%s мм" % (fm(2 * r1), fm(b_ - a_)))
        else:
            segs.append("конус ⌀%s→⌀%s длиной %s мм" % (fm(2 * r1), fm(2 * r2), fm(b_ - a_)))
    vtab = "; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.2f" % np.interp(x, f, v))) for x in FF)
    txt = """ПАСПОРТ
Излучатель стержневой {short} ({s}) фазированной антенной решётки Ka-диапазона 34 ГГц: диэлектрический стержень εr 2,4
в круглом волноводе ⌀6,2 (трубка ⌀7, стенка 0,4) с пластиной 30×30×2. Проект reshetca7, пакет собран {dt},
расчёт CST Studio Suite 2026 (одиночный излучатель на пластине).

ОБОЗНАЧЕНИЯ КД (ГОСТ 2.201, код организации МГТУ - условный; блок 401–419 семейства reshetca7)
  {da}      Излучатель стержневой {short} (сборочная единица)
  {da}МЧ    Излучатель стержневой {short}. Монтажный чертёж (03_Чертежи, лист 2 - разрез со стенкой трубки и пластиной)
  {dr}      Стержень диэлектрический (03_Чертежи, лист 1)
  Наглядный чертёж (не ЕСКД): 03_Чертежи\\Наглядный_чертёж.pdf

1. НАЗНАЧЕНИЕ
Излучатель решётки Ka-диапазона, рабочая полоса 33–35 ГГц (средняя частота 34 ГГц), линейная поляризация (E ∥ y).
Вход - круглый волновод ⌀6,2, волна H11. Конструкция: {descr}.{used}

2. ХАРАКТЕРИСТИКИ (расчёт, одиночный излучатель на пластине 30×30; итог\\radiators.json проекта)
КСВН:  {vtab}
КСВН, макс. в 33–35 ГГц: {vmax}; минимумы КСВН в полосе: {mins}
КНД по оси (основная поляризация), дБи: {dtab}
Реализованное усиление по оси (КНД + 10·lg полного КПД), дБи: {gtab}
Ширина ДН по −3 дБ, E / H-плоскость: {wtab}
Уровень ДН под углом 45° на 34 ГГц: E {e45} дБ, H {h45} дБ; под 60°: E {e60} дБ, H {h60} дБ
КПД излучения (потери tgδ 0,0055): {eff}

3. ГЕОМЕТРИЯ И МАТЕРИАЛ
Стержень (поз. 1), снизу вверх: {prof_txt}; общая длина {L} мм.
В волноводе (ниже наружной плоскости пластины) {lin} мм, над пластиной {ztop} мм; {zc_txt}.
Материал - АБС-пластик для 3D-печати, εr 2,4, tgδ 0,0055 (34 ГГц); печать послойным наплавлением, сопло 0,2 мм,
заполнение 100 % концентрическое, ось вертикально; цилиндр ⌀6,2 после печати шлифовать до посадки без зазора.
Масса стержня {mg} г (1,04 г/см³).
Место монтажа (в комплект не входит, в модели - идеальный проводник): трубка ⌀7×0,4 длиной 32 мм (z = −34…−2) -
волновод ⌀6,2; пластина 30×30×2 мм с отверстием ⌀6,2 (z = −2…0), трубка упирается в пластину снизу.

4. СБОРКА
1) Напечатать и отшлифовать стержень (лист 1, {dr}).
2) Вставить стержень сверху через отверстие пластины в волновод {first} вперёд.
3) {pos_txt}
Упора нет: цилиндр ⌀6,2 сидит в волноводе ⌀6,2 по всей длине, глубину задаёт только установочный размер (лист 2).

5. ЗАМЕЧАНИЯ
- В решётке характеристики излучателя меняет взаимное влияние; расчёт решёток - C:\\WORK\\reshetca7 (итог, paper).
{extra}
6. ФАЙЛЫ
01_STEP_STL - сборка (стержень + трубка + пластина) STEP, стержень STEP и STL (мм) для печати;
02_CST - проект CST 2026 с результатами и макрос для CST 2024;
03_Чертежи - PDF ЕСКД (лист 1 - стержень {dr}, {sc}; лист 2 - монтажный чертёж {da}МЧ, разрез, {sc}), PNG и DXF листов,
   DXF контура стержня 1:1, наглядный чертёж (PDF, PNG);
04_Характеристики - КСВН, ДН в E/H на 33/34/35 ГГц, таблица характеристик (PNG, CSV), виды модели.
""".format(
        short=rd["short"], s=sh, dt=date.today().strftime("%d.%m.%Y"), da=rd["d_ant"], dr=rd["d_rod"],
        descr=rd["descr"], used=(" Именно этот вариант установлен в решётках проекта (КНД 14,0 дБи на 34 ГГц)." if key == "prof3" else ""),
        vtab=vtab, vmax=ru("%.2f" % vmax), mins=", ".join(ru("%.2f ГГц" % x) for x in mins) or "нет",
        dtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % m["D%g" % x])) for x in FF),
        gtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % m["G%g" % x])) for x in FF),
        wtab="; ".join("%s ГГц — %g° / %g°" % (ru("%g" % x), m["wE%g" % x], m["wH%g" % x]) for x in FF),
        e45=ru("%.1f" % RADJ[key]["pat"]["34"]["E45"]), h45=ru("%.1f" % RADJ[key]["pat"]["34"]["H45"]),
        e60=ru("%.1f" % RADJ[key]["pat"]["34"]["E60"]), h60=ru("%.1f" % RADJ[key]["pat"]["34"]["H60"]),
        eff=ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
        prof_txt=(("ступень ⌀%s×%s мм - " % (fm(2 * prof[0][1]), fm(br[1]))) + " - ".join(segs[1:])) if prof[0][1] > 0.3 else
        ("внутренний " + " - ".join(segs)).replace("внутренний конус ⌀0,1→", "внутренний конус от острия до "),
        L=fm(prof[-1][0]), lin=fm(-zb), ztop=fm(ztop),
        zc_txt=("цилиндр ⌀6,2 выступает над пластиной на %s мм" % fm(zc)) if zc > 0.01 else "цилиндр ⌀6,2 кончается в плоскости пластины",
        mg=ru("%.2f" % mass_g), first=("ступенью ⌀%s" % fm(2 * prof[0][1])) if prof[0][1] > 0.3 else "внутренним конусом",
        pos_txt=("Выставить выступ цилиндра ⌀6,2 над наружной плоскостью пластины %s мм." % fm(zc)) if zc > 0.01 else
        "Совместить торец цилиндра ⌀6,2 (начало наружного конуса) с наружной плоскостью пластины.",
        extra=("- Вариант установлен в решётках проекта; к 35 ГГц КНД снижается до %s дБи, луч расширяется.\n" % ru("%.1f" % m["D35"]))
        if key == "prof3" else "", sc=r7_eskd.E.scale_str(r7_eskd.scale(g)))
    (PK / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")
    print("\n".join(log))
    print(key, "готово:", PK, "| замечаний чертежей:", nb)
    return nb


if __name__ == "__main__":
    keys = [a for a in sys.argv[1:] if not a.startswith("--")] or list(RAD)
    tot = sum(build(k, "--drawings" in sys.argv) for k in keys)
    print("ИТОГО замечаний check():", tot)
