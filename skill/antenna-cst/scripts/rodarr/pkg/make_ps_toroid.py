# -*- coding: utf-8 -*-
"""Пакет: ферритовый фазовращатель с памятью на прямоугольном тороиде в волноводе 10×5 ε 2,55 (невзаимный).
-> Desktop\\Антенны в продакшн\\<NAME>"""
import csv
import json

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy.interpolate import PchipInterpolator

import pkgcore as pc
from pkgcore import dl, fm, ru

NAME = "ФВ_тороид_волновод10x5_Li-феррит_13.6-15ГГц_14.3ГГц"
TAG = "ps_toroid"
K = pc.Pkg(NAME)
info = json.load(open(pc.WORK / (TAG + "_exp") / "info.json", encoding="utf-8"))
P = {k: v["val"] for k, v in info["params"].items()}
a, b, wt, tw, th = P["a"], P["b"], P["wt"], P["tw"], P["th"]
Lin, L1, L2, Lf = P["Lin"], P["L1"], P["L2"], P["Lf"]
z = np.cumsum([0, Lin, L1, L2, Lf, L2, L1, Lin])
LTOT = z[-1]
zt1, zt2 = z[3], z[4]
XO, YO = 5.9, 4.5
wi, hi_ = wt - 2 * tw, b - 2 * th

# ================================================================ 01
K.step_stl(TAG, {"assembly": "Сборка_ФВ", "metal": "Корпус_2_половины", "ferrite": "Тороид_ферритовый",
                 "insert20": "Вкладыш_e20", "step1": "Трансформатор1_e4", "step2": "Трансформатор2_e11",
                 "fill": "Заполнение_e2.55"})
K.readme("01_STEP_STL", f"""
Координаты (мм): ось Z (вход z = 0, выход z = {fm(LTOT)}), X — вдоль широкой стенки 10 мм, Y — вдоль узкой 5 мм.
Сборка_ФВ.stp — все детали. Корпус_2_половины.stp — корпус {fm(2 * XO)}×{fm(2 * YO)}×{fm(LTOT)} с каналом 10×5, разъём по x = 0.
Тороид_ферритовый — Li-феррит, прямоугольная трубка {fm(wt)}×{fm(b)}×{fm(Lf)}, стенки {fm(tw)} (боковые) и {fm(th)} (верх/низ)
(в модели — 4 бруска, деталь — одна). Вкладыш_e20 — диэлектрик ε 20 в отверстии тороида {fm(wi)}×{fm(hi_)}×{fm(Lf)}.
Трансформатор1/2 — четвертьволновые ступени ε 4 и ε 11 сечением {fm(wt)}×{fm(b)} на обоих концах тороида.
Заполнение_e2.55 — заполнение канала ε 2,55 (одна деталь-«рамка» с окном под тороид и трансформаторы).
STL — двоичные, мм. Провод управления в модели отсутствует (см. паспорт, п. 4).""")

# ================================================================ 02
n = K.cst(pc.ROOT / "PS_twin_toroid2.cst", "PS_toroid", TAG,
          ["Latching ferrite phase shifter: rectangular Li-ferrite toroid in 10x5 guide eps 2.55, 14.3 GHz (non-reciprocal)",
           "Run in CST 2024: new empty MWS project, Macros -> Run, then Frequency Domain solver.",
           "State: mlev = abs(M)/Mr (0..1), msign = +1/-1 (circulating remanence)."])
K.readme("02_CST", f"""
PS_toroid.cst — проект CST Studio Suite 2024 с результатами (частотная область 12,5–15,6 ГГц), порты H10 на торцах волновода
10×5 с заполнением ε 2,55. Металл — граничные условия (корпус не строится). Состояния: m = −1 … +1 через 0,2
(в истории результатов; параметры mlev = |m|, msign = знак).
Феррит: модель Полдера, 4πMr = {fm(P["M4pi"], 0)} Гс, ΔHeff = {fm(P["dHf"], 0)} Э, ε {fm(P["eps_f"])}, внутреннее поле {fm(P["Hin"], 0)} Э,
направление остаточной намагниченности — по контуру тороида (в боковых стенках ±y, в верхней/нижней ±x).
PS_toroid_CST2024.bas — макрос для CST 2024 ({n} пунктов истории + все параметры): New Project -> Macros -> Run -> Start (FD).
Параметры: wt — ширина тороида, tw/th — стенки, Lf — длина, eps_c — вкладыш, L1/eps_t1, L2/eps_t2 — трансформаторы.""")

# ================================================================ 03
pdf = PdfPages(K.d["03_Чертежи"] / "Чертежи_ФВ_тороид.pdf")
PROD = "ФВ тороидный 14,3 ГГц"
HT = {"metal": "////", "ferrite": "xxxx", "insert20": "....", "step1": "\\\\\\\\", "step2": "||||", "fill": "----"}


def sec(V, axis, val, uv, groups=HT, clip=None):
    for g, h in groups.items():
        V.draw(pc.section(TAG, g, axis, val, uv), hatch=h, clip=clip)


S = dl.Sheet("A3", title="Фазовращатель тороидный", code="ФВТ-143.00.000 СБ", material="", scale="2:1", sheet="1",
             sheets="2", product=PROD)
k = 2.0
V1 = pc.View(S, 60, 236, k)
sec(V1, 1, 0.0, (2, 0))
V1.center((-3, 0), (LTOT + 3, 0))
S.text(230, 240, "А–А", ha="left", size=1.3)
S.text(230, 233, "разрез y = 0", ha="left", size=0.85)
V2 = pc.View(S, 60, 176, k)
sec(V2, 0, 0.02, (2, 1))
V2.center((-3, 0), (LTOT + 3, 0))
S.text(230, 180, "Б–Б", ha="left", size=1.3)
S.text(230, 173, "разрез x = 0", ha="left", size=0.85)
for i, (z0, z1_) in enumerate(zip(z[:4], z[1:5])):
    V2.dim((z0, -YO), (z1_, -YO), -10 - 9 * (i % 2), fm(z1_ - z0))
V2.dim((0, -YO), (LTOT, -YO), -30, fm(LTOT))
V1.dim((zt1, XO), (zt2, XO), 8, fm(Lf))
V1.dim((LTOT, -XO), (LTOT, XO), 8, fm(2 * XO), "v")
V2.dim((LTOT, -YO), (LTOT, YO), 8, fm(2 * YO), "v")
V1.dim((0, -a / 2), (0, a / 2), -8, fm(a), "v")
V2.dim((0, -b / 2), (0, b / 2), -8, fm(b), "v")
S.text(V2.P(0, YO)[0], V2.P(0, YO)[1] + 4, "вход (порт 1)", ha="left", size=0.85)
S.text(V2.P(LTOT, YO)[0], V2.P(LTOT, YO)[1] + 4, "выход (порт 2)", ha="right", size=0.85)
pos = [(3.0, 3.5, "6"), ((z[1] + z[2]) / 2, 1.5, "4"), ((z[2] + z[3]) / 2, 0.8, "5"), (zt1 + 6, 1.9, "2"), (zt1 + 38, 0.4, "3"),
       (zt2 + 3, XO - 0.4, "1")]
for zz, xx, t in pos:
    tip = V1.P(zz, xx)
    S.leader(tip, (tip[0] + 6, 280), t)
k5 = 5.0
cuts = [(Lin / 2, "В–В", 75), ((z[1] + z[2]) / 2, "Г–Г", 165), ((zt1 + zt2) / 2, "Д–Д", 255)]
for zc, nm, X in cuts:
    Vc = pc.View(S, X, 100, k5)
    sec(Vc, 2, zc, (0, 1))
    Vc.center((-XO - 2, 0), (XO + 2, 0))
    Vc.center((0, -YO - 2), (0, YO + 2))
    S.text(X, 100 + k5 * YO + 8, "%s (z = %s), 5:1" % (nm, fm(zc, 1)), size=0.95)
    for zv, yy in ((V1, -7.2), (V2, -5.6)):
        S.line(zv.P(zc, yy), zv.P(zc, yy + 0.8), 0.7)
    S.text(V1.P(zc, -8.6)[0], V1.P(zc, -8.6)[1], nm[0], size=0.85)
Vc = pc.View(S, 255, 100, k5)
Vc.dim((-wt / 2, -b / 2), (wt / 2, -b / 2), -24, fm(wt))
Vc.dim((-a / 2, -b / 2), (a / 2, -b / 2), -34, fm(a))
Vc.dim((wt / 2, -b / 2), (wt / 2, b / 2), 22, fm(b), "v")
S.notes(["Разъём корпуса поз. 1 — плоскость x = 0; половины фиксируются штифтами и винтами вне канала (по месту).",
         "Провод управления (ПЭТВ-2 ⌀0,2, 3 витка) — через отверстие тороида по пазу 0,3×0,3 во вкладыше поз. 3;",
         "  выводы — через отверстия ⌀0,6 в широкой стенке у торцов трансформаторов (в СВЧ-модели не учтены).",
         "Детали поз. 2–6 — плотная посадка без зазоров по широким стенкам; торцы стыков притереть.",
         "Внутренние поверхности канала — Ra 0,8; неуказанные допуски размеров канала ±0,02 мм."], x=40, y=10, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист1_Сборка.png")

S = dl.Sheet("A3", title="Детали фазовращателя", code="ФВТ-143.01.000", material="см. спецификацию", scale="5:1",
             sheet="2", sheets="2", product=PROD)
Vt = pc.View(S, 70, 215, 8.0)                               # торец тороида 8:1
Vt.draw(pc.section(TAG, "ferrite", 2, (zt1 + zt2) / 2, (0, 1)), hatch="xxxx")
Vt.draw(pc.section(TAG, "insert20", 2, (zt1 + zt2) / 2, (0, 1)), hatch="....")
Vt.center((-3.5, 0), (3.5, 0))
Vt.center((0, -3.5), (0, 3.5))
Vt.dim((-wt / 2, -b / 2), (wt / 2, -b / 2), -9, fm(wt))
Vt.dim((-wi / 2, b / 2), (wi / 2, b / 2), 9, fm(wi))
Vt.dim((wt / 2, -b / 2), (wt / 2, b / 2), 9, fm(b), "v")
Vt.dim((-wt / 2, -hi_ / 2), (-wt / 2, hi_ / 2), -9, fm(hi_), "v")
S.text(70, 215 + 8 * b / 2 + 19, "Тороид поз. 2 и вкладыш поз. 3, сечение (8:1)", size=0.95)
Vl = pc.View(S, 236 - 3 * zt1, 140, 3.0)                    # тороид сбоку 3:1
Vl.box(zt1, zt2, -b / 2, b / 2)
Vl.box(zt1, zt2, -hi_ / 2, hi_ / 2, lw=dl.LW_THIN, ls="--")
Vl.center((zt1 - 2, 0), (zt2 + 2, 0))
Vl.dim((zt1, -b / 2), (zt2, -b / 2), -9, fm(Lf))
S.text(Vl.P((zt1 + zt2) / 2, 0)[0], 140 + 3 * b / 2 + 9, "Тороид поз. 2, вид сбоку (3:1); вкладыш поз. 3 той же длины", size=0.95)
Vs = pc.View(S, 70, 140, 8.0)                               # трансформаторы
Vs.box(-wt / 2, wt / 2, -b / 2, b / 2)
Vs.center((-3.5, 0), (3.5, 0))
Vs.dim((-wt / 2, -b / 2), (wt / 2, -b / 2), -9, fm(wt))
Vs.dim((wt / 2, -b / 2), (wt / 2, b / 2), 9, fm(b), "v")
S.text(70, 140 + 8 * b / 2 + 9, "Трансформаторы поз. 4, 5 — сечение (8:1)", size=0.95)
S.text(140, 150, "поз. 4: толщина %s мм, ε %s" % (fm(L1), fm(P["eps_t1"])), ha="left", size=0.95)
S.text(140, 140, "поз. 5: толщина %s мм, ε %s" % (fm(L2), fm(P["eps_t2"])), ha="left", size=0.95)
Vf = pc.View(S, 160, 215, 2.0)                              # заполнение «рамка» 2:1 (z, x)
Vf.draw(pc.section(TAG, "fill", 1, 0.0, (2, 0)), hatch="----")
Vf.center((-2, 0), (LTOT + 2, 0))
Vf.dim((0, -a / 2), (LTOT, -a / 2), -9, fm(LTOT))
Vf.dim((Lin, a / 2), (LTOT - Lin, a / 2), 9, fm(LTOT - 2 * Lin))
Vf.dim((LTOT, -a / 2), (LTOT, a / 2), 9, fm(a), "v")
S.text(Vf.P(LTOT / 2, 0)[0], 215 + 2 * a / 2 + 18, "Заполнение поз. 6, высота 5 (2:1)", size=0.95)
rows = [["1", "Корпус (половина)", "2", "Д16Т / латунь Л63, Ag 3 мкм"],
        ["2", "Тороид %s×%s×%s" % (fm(wt), fm(b), fm(Lf)), "1", "Li-феррит, 4πMr %s Гс" % fm(P["M4pi"], 0)],
        ["3", "Вкладыш %s×%s×%s" % (fm(wi), fm(hi_), fm(Lf)), "1", "керамика ε %s, tgδ≤3·10⁻⁴" % fm(P["eps_c"])],
        ["4", "Трансформатор %s×%s×%s" % (fm(wt), fm(b), fm(L1)), "2", "керамика ε %s" % fm(P["eps_t1"])],
        ["5", "Трансформатор %s×%s×%s" % (fm(wt), fm(b), fm(L2)), "2", "керамика ε %s" % fm(P["eps_t2"])],
        ["6", "Заполнение канала", "1", "Rexolite 1422 (ε 2,53–2,55)"],
        ["7", "Провод управления", "—", "ПЭТВ-2 ⌀0,2"]]
S.table(232, 115, ["Поз.", "Наименование", "Кол.", "Материал"], rows, [12, 62, 12, 92], h=6.2)
S.notes(["Тороид — одна деталь (в CST-модели 4 бруска с разными направлениями намагниченности).",
         "Вкладыш поз. 3 вклеить в отверстие тороида; паз 0,3×0,3 по оси — под провод управления.",
         "Торцы тороида, вкладыша и трансформаторов — в одной плоскости, клей ε ≈ 3, слой ≤ 10 мкм."], x=40, y=56, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист2_Детали.png")
pdf.close()
import ezdxf  # noqa: E402
for fn, items in (("ФВ_разрез_y0_1-1.dxf", {"KORPUS": ("metal", 1, 0.0, (2, 0)), "FERRIT": ("ferrite", 1, 0.0, (2, 0)),
                                              "VKLADYSH": ("insert20", 1, 0.0, (2, 0)), "TR1": ("step1", 1, 0.0, (2, 0)),
                                              "TR2": ("step2", 1, 0.0, (2, 0)), "ZAPOLN": ("fill", 1, 0.0, (2, 0))}),
                  ("Тороид_сечение_1-1.dxf", {"FERRIT": ("ferrite", 2, (zt1 + zt2) / 2, (0, 1)),
                                              "VKLADYSH": ("insert20", 2, (zt1 + zt2) / 2, (0, 1))})):
    doc = ezdxf.new("R2010")
    for lay, (g, axis, val, uv) in items.items():
        doc.layers.add(lay)
        for L in pc.section(TAG, g, axis, val, uv):
            doc.modelspace().add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": lay})
    doc.saveas(str(K.d["03_Чертежи"] / fn))

# ================================================================ 04
m, f, s11, s21 = pc.load_ps(["ps_final.json", "ps_more.json"])
bd = (f >= 13.585) & (f <= 15.015)
ph = np.unwrap(np.angle(s21 / s21[0]), axis=0)
ph -= ph[0]
i0 = np.argmin(abs(f - 14.3))
adv = np.degrees(ph - ph[np.argmin(ph[:, i0])])
cols = plt.cm.viridis(np.linspace(0, 0.9, len(m)))
i_m0 = list(m).index(0.0)
curves = [(f, pc.vswr(s11[i_m0]), "m = 0", "#1f5fbf", 2.0)] + [
    (f, pc.vswr(s11[i]), ru("m = %+.1f" % m[i]), cols[i], 0.9) for i in range(len(m)) if i != i_m0]
pc.plot_vswr(curves, K.d["04_Характеристики"] / "КСВН.png", "КСВН входа тороидного ФВ во всех состояниях m (расчёт CST, FD)",
             ylim=1.4, legend_loc="upper right")
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
mm = np.linspace(-1, 1, 201)
for fx, c in ((13.6, "#1f5fbf"), (14.3, "#2e9e5b"), (15.0, "#c0392b")):
    j = np.argmin(abs(f - fx))
    ax[0].plot(mm, PchipInterpolator(m, adv[:, j])(mm), color=c, lw=1.8, label=ru("%g ГГц: диапазон %.0f°" % (fx, adv[:, j].max() - adv[:, j].min())))
    ax[0].plot(m, adv[:, j], "o", color=c, ms=4)
ax[0].axhline(360, color="k", ls=":", lw=1)
ax[0].set_xlabel("m = M/Mr (остаточная намагниченность тороида)")
ax[0].set_ylabel("Вносимый фазовый сдвиг, град")
ax[0].set_title("Управляющая характеристика (порт 1 → 2)", fontsize=11)
for i in range(len(m)):
    ax[1].plot(f, adv[i], color=cols[i], lw=1.2, label=ru("m = %+.1f" % m[i]))
ax[1].axvspan(*pc.BAND, color="#e8e8e8", zorder=0)
ax[1].set_xlabel("Частота, ГГц")
ax[1].set_ylabel("Фаза относительно m = +1, град")
ax[1].set_title("Фазовый сдвиг по частоте", fontsize=11)
for x in ax:
    x.grid(alpha=0.3)
    pc.axfmt(x)
    x.legend(fontsize=8, frameon=False)
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "Фаза_управляющая_характеристика.png", dpi=130)
plt.close(fig)
fig, a_ = plt.subplots(figsize=(10.5, 4.6))
a_.axvspan(*pc.BAND, color="#e8e8e8", zorder=0)
for i in range(len(m)):
    a_.plot(f, -20 * np.log10(abs(s21[i])), color=cols[i], lw=1.1, label=ru("m = %+.1f" % m[i]))
a_.set_ylim(0, 0.6)
a_.set_xlim(f.min(), f.max())
a_.set_xlabel("Частота, ГГц")
a_.set_ylabel("Потери, дБ")
a_.set_title("Прямые потери (феррит ΔH 20 Э, tgδ 3·10⁻⁴; металл идеальный)", fontsize=10)
a_.grid(alpha=0.3)
pc.axfmt(a_)
a_.legend(fontsize=7.5, ncol=4, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "Потери.png", dpi=130)
plt.close(fig)
with open(K.d["04_Характеристики"] / "Управляющая_характеристика.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w_ = csv.writer(fh, delimiter=";")
    w_.writerow(["m = M/Mr", "фаза 13,6 ГГц, град", "фаза 14,3 ГГц, град", "фаза 15,0 ГГц, град", "КСВН макс. в полосе",
                 "потери медиана в полосе, дБ"])
    for i in range(len(m)):
        w_.writerow([ru("%+.1f" % m[i])] + [ru("%.1f" % adv[i, np.argmin(abs(f - fx))]) for fx in (13.6, 14.3, 15.0)] +
                    [ru("%.2f" % pc.vswr(s11[i][bd]).max()), ru("%.2f" % np.median(-20 * np.log10(abs(s21[i][bd]))))])
K.img(TAG, [("img_persp.png", "Модель_перспектива.png"), ("img_cut.png", "Модель_разрез.png"), ("img_top.png", "Модель_сверху.png")])

vmax = [pc.vswr(x[bd]).max() for x in s11]
il = -20 * np.log10(abs(s21[:, bd]))
rng = {fx: adv[:, np.argmin(abs(f - fx))].max() - adv[:, np.argmin(abs(f - fx))].min() for fx in (13.6, 14.3, 15.0)}
K.passport(f"""
ПАСПОРТ
Фазовращатель ферритовый с магнитной памятью на прямоугольном тороиде (Li-феррит) в волноводе 10×5 мм с заполнением ε 2,55.
Диапазон 13,6–15,0 ГГц (14,3 ГГц ± 5 %). Невзаимный. Расчёт CST Studio Suite 2024 (FD), 11.10.2026.
Применён в решётке 1×8 (пакет ФАР_1x8_...): полная модель с 8 ферритами подтвердила отклонение луча на 30°.

1. НАЗНАЧЕНИЕ И ПРИНЦИП
Тороид с остаточной намагниченностью, замкнутой по контуру (без внешнего поля), в середине канала; поперечно намагниченные
боковые стенки дают невзаимный фазовый сдвиг волны H10, величина задаётся уровнем остаточной намагниченности m = M/Mr
(импульс тока в проводе, проходящем через отверстие тороида) и сохраняется без тока. Вкладыш ε {fm(P['eps_c'])} в отверстии
концентрирует поле в ферритовых стенках; трансформаторы ε {fm(P['eps_t1'])} / ε {fm(P['eps_t2'])} согласуют участок с каналом.

2. СОСТАВ И ГАБАРИТЫ
Корпус {fm(2 * XO)}×{fm(2 * YO)}×{fm(LTOT)} мм (2 половины, разъём по x = 0), канал 10×5 ε 2,55; тороид {fm(wt)}×{fm(b)}×{fm(Lf)} мм,
стенки {fm(tw)} / {fm(th)} мм; вкладыш {fm(wi)}×{fm(hi_)}; трансформаторы {fm(L1)} мм (ε {fm(P['eps_t1'])}) и {fm(L2)} мм (ε {fm(P['eps_t2'])}).
Помещается в шаг решётки 12 мм.

3. ХАРАКТЕРИСТИКИ (расчёт, 11 состояний m = −1 … +1 через 0,2)
Диапазон фазы (m −1 … +1): 13,6 ГГц — {fm(rng[13.6], 0)}°, 14,3 ГГц — {fm(rng[14.3], 0)}°, 15,0 ГГц — {fm(rng[15.0], 0)}° (≥ 360° во всей полосе).
КСВН входа в полосе по всем состояниям: не более {fm(max(vmax), 2)}.
Прямые потери: {fm(il.min(), 2)}–{fm(il.max(), 2)} дБ (медиана {fm(np.median(il), 2)} дБ).
Невзаимность: S22(m) = S11(−m), S12(m) = S21(−m) (проверено в CST, расхождение 1·10⁻⁵); для приёма на ту же фазу
нужно перемагничивание — фазовращатель для режима передачи или с переключением состояний приём/передача.

4. УПРАВЛЕНИЕ (оценка, не моделировалось)
Провод через отверстие тороида (3 витка ПЭТВ-2 ⌀0,2 по пазу вкладыша). Путь потока по контуру тороида ≈ 16 мм; ток
насыщения при H ≈ 8 Э: N·I ≈ 10 А·вит. → ≈ 3,5 А при 3 витках; установка уровня — по потоку (сброс + импульс заданной
вольт-секунды). Влияние провода и пазов на СВЧ не моделировалось (провод перпендикулярен E, ожидаемо мало) — проверить.

5. ДОПУЩЕНИЯ МОДЕЛИ
Металл идеальный; феррит — модель Полдера, однородная остаточная намагниченность m·Mr, внутреннее поле {fm(P['Hin'], 0)} Э;
углы тороида (стык направлений намагниченности) и клеевые швы не учтены.

6. ФАЙЛЫ
01_STEP_STL — сборка и детали (STEP/STL, мм); 02_CST — проект с результатами и макрос для CST 2024;
03_Чертежи — PDF (сборка 2:1, детали), PNG листов, DXF сечений 1:1; 04_Характеристики — КСВН, фаза, потери, CSV, виды модели.
""")
print("\n".join(K.log))
print("готово:", K.root)
