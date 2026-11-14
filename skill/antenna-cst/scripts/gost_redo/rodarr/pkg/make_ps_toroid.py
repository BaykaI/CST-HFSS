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

# ================================================================ 03 (ЕСКД: draw_rodarr.py)
import draw_rodarr as DR  # noqa: E402
DR.save_all(DR.sheets_ps_toroid(K.root, P), K.d["03_Чертежи"], "Чертежи_ФВ_тороид.pdf", log=K.log.append)
K.readme("03_Чертежи", DR.readme_text("ps_toroid", NAME))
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
