# -*- coding: utf-8 -*-
"""Пакет: двухмодовый (фарадеевский) ферритовый фазовращатель с памятью на металлизированном стержне 3,2×3,2
со скобами-магнитопроводами. -> Desktop\\Антенны в продакшн\\<NAME>"""
import csv
import json

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

import pkgcore as pc
from pkgcore import dl, fm, ru

NAME = "ФВ_двухмодовый_стержень3.2_скобы_Li-феррит_13.6-15ГГц_14.3ГГц"
TAG = "ps_dual"
K = pc.Pkg(NAME)
info = json.load(open(pc.WORK / (TAG + "_exp") / "info.json", encoding="utf-8"))
P = {k: v["val"] for k, v in info["params"].items()}
s, a, b = P["s"], P["a"], P["b"]
Lin, Lh, L1, L2, Lq, Lf, Lt, ts = P["Lin"], P["Lh"], P["L1"], P["L2"], P["Lq"], P["Lf"], P["Lt"], P["ts"]
z = np.cumsum([0, Lin, Lh, L1, L2, Lq, Lf, Lq, L2, L1, Lh, Lin])       # границы участков
LTOT = z[-1]
zf1, zf2 = z[5], z[6]                                                    # феррит
zr1, zr2 = z[4], z[7]                                                    # стержень в сборе
XO, YO = 5.9, 4.5                                                        # корпус

# ================================================================ 01 STEP/STL
K.step_stl(TAG, {"assembly": "Сборка_ФВ", "metal": "Корпус_2_половины", "ferrite": "Стержень_ферритовый",
                 "ceramic15": "Секции_поляризаторов_e15", "plate40": "Пластины_e40", "step1": "Ступень1_e4.4",
                 "step2": "Ступень2_e9", "fill": "Заполнение_e2.55", "yoke": "Скобы", "coil": "Катушка_(габарит)"})
K.readme("01_STEP_STL", f"""
Координаты (мм): ось фазовращателя Z (вход z = 0, выход z = {fm(LTOT)}), X — вдоль широкой стенки 10 мм, Y — вдоль узкой 5 мм.
Сборка_ФВ.stp — все детали в сборе. Корпус_2_половины.stp — корпус, разъём по плоскости x = 0 (середина широкой стенки:
у волны H10 по ней течёт только продольный ток, разъём не излучает); металл со ступенями переходов, клиньями сужения
5 → 3,2 мм и каналом 3,2×3,2 под стержень; в середине — карман 9,2×4,4×{fm(Lf)} под скобы и катушку, отверстие ⌀1,2 под выводы.
Стержень_ферритовый — литиевый феррит 3,2×3,2×{fm(Lf)} (намагничиваемый участок).
Секции_поляризаторов_e15 — керамика ε 15, 3,2×3,2×{fm(Lq)} с диагональным пазом {fm(ts)} мм (2 шт., пазы под +45° и −45°).
Пластины_e40 — пластины λ/4 ε 40 толщиной {fm(ts)} мм с заострёнными концами {fm(Lt)} мм (2 шт.).
Ступень1/Ступень2 — диэлектрические трансформаторы перехода 10×5 → стержень (по 2 шт.).
Заполнение_e2.55 — заполнение подводящих волноводов 10×5 ε 2,55 со скосом под клин сужения (2 шт.).
Скобы — магнитопроводы (тот же Li-феррит), Катушка_(габарит) — габарит обмотки управления (не деталь, для компоновки).
STL — двоичные, мм (по одной на группу деталей). Скобы и катушка находятся снаружи металлизации стержня и в СВЧ-модели не участвуют.""")

# ================================================================ 02 CST
n = K.cst(pc.ROOT / "PS_dual_final.cst", "PS_dual_final", TAG,
          ["Dual-mode (Faraday) latching ferrite phase shifter, metallized Li-ferrite rod 3.2x3.2, 14.3 GHz",
           "Run in CST 2024: new empty MWS project, Macros -> Run, then Frequency Domain solver.",
           "State: mlev = abs(M)/Mr (0..1), msign = +1/-1; ports 1/2 = TE10 of 10x5 guide eps 2.55."],
          extra=[(pc.ROOT / "PS_dual_final_B.cst", "PS_dual_final_B")])
K.readme("02_CST", f"""
PS_dual_final.cst — проект CST Studio Suite 2024 с результатами: частотная область, 12,5–15,6 ГГц, порты — волна H10 волновода
10×5 с заполнением ε 2,55 на торцах (z = 0 и z = {fm(LTOT)}). Металл — граничные условия и PEC-вставки (корпус не строится).
Состояния m = −1; −0,5; 0; 0,5; 1 (параметры mlev = |m|, msign = знак). PS_dual_final_B.cst — то же для m = ±0,25; ±0,75.
Феррит: гиротропная модель Полдера, 4πMr = {fm(P["M4pi"], 0)} Гс, ΔHeff = {fm(P["dHf"], 0)} Э, ε 15, tgδ 3·10⁻⁴, внутреннее поле
{fm(P["Hin"], 0)} Э по оси z (остаточное состояние m·Mr после импульса).
PS_dual_final_CST2024.bas — макрос для CST 2024: строит модель с нуля в пустом проекте ({n} пунктов истории + все параметры).
Порядок: New Project (MW & RF & Optical) -> Home -> Macros -> Run Macro -> .bas -> задать mlev/msign -> Start (FD).
Основные параметры: s — сторона стержня; Lh — сужение по высоте 5 → s; a1/e1/L1 и a2/e2/L2 — ступени перехода;
Lq — секции поляризаторов, Lt — заострение пластин, ts/eps_s — пластины; Lf — намагничиваемый феррит.""")

# ================================================================ 03 чертежи (ЕСКД: draw_ps_dual.py)
import draw_rodarr as DR  # noqa: E402
import draw_ps_dual  # noqa: E402
DR.save_all(draw_ps_dual.sheets_ps_dual(K.root, P), K.d["03_Чертежи"], "Чертежи_ФВ_двухмодовый.pdf", log=K.log.append)
K.readme("03_Чертежи", DR.readme_text("ps_dual", NAME))
w = s * np.sqrt(2) / 2                                                    # развёртка пластины (DXF 1-1 ниже)
hexa = np.array([[0, 0], [Lt, w], [Lq - Lt, w], [Lq, 0], [Lq - Lt, -w], [Lt, -w]])
dPhi = 2 * (P["M4pi"] * 1e-4) * (s * 1e-3) ** 2                           # перепад потока (паспорт)


# DXF: контуры сечений (1:1, мм модели)
def dxf_sections(path, items):
    import ezdxf
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for lay, (g, axis, val, uv, dx, dy) in items.items():
        doc.layers.add(lay)
        for L in pc.section(TAG, g, axis, val, uv):
            msp.add_lwpolyline([(p[0] + dx, p[1] + dy) for p in L], close=True, dxfattribs={"layer": lay})
    doc.saveas(str(path))


dxf_sections(K.d["03_Чертежи"] / "ФВ_разрез_y0_1-1.dxf", {"KORPUS": ("metal", 1, 0.0, (2, 0), 0, 0),
                                                         "FERRIT": ("ferrite", 1, 0.0, (2, 0), 0, 0),
                                                         "POLYARIZ": ("ceramic15", 1, 0.0, (2, 0), 0, 0),
                                                         "STUPEN1": ("step1", 1, 0.0, (2, 0), 0, 0),
                                                         "STUPEN2": ("step2", 1, 0.0, (2, 0), 0, 0),
                                                         "ZAPOLN": ("fill", 1, 0.0, (2, 0), 0, 0),
                                                         "SKOBA": ("yoke", 1, 0.0, (2, 0), 0, 0)})
dxf_sections(K.d["03_Чертежи"] / "ФВ_разрез_x0_1-1.dxf", {"KORPUS": ("metal", 0, 0.02, (2, 1), 0, 0),
                                                         "ZAPOLN": ("fill", 0, 0.02, (2, 1), 0, 0),
                                                         "STUPEN1": ("step1", 0, 0.02, (2, 1), 0, 0),
                                                         "STUPEN2": ("step2", 0, 0.02, (2, 1), 0, 0)})
import ezdxf  # noqa: E402
doc = ezdxf.new("R2010")
doc.layers.add("PLASTINA")
doc.modelspace().add_lwpolyline([tuple(p) for p in hexa], close=True, dxfattribs={"layer": "PLASTINA"})
doc.saveas(str(K.d["03_Чертежи"] / "Пластина_e40_1-1.dxf"))

# ================================================================ 04 характеристики
m, f, s11, s21 = pc.load_ps(["dual_final.json", "dual_final_B.json"])
bd = (f >= 13.585) & (f <= 15.015)
ph = np.unwrap(np.angle(s21 / s21[0]), axis=0)
ph -= ph[0]
i0 = np.argmin(abs(f - 14.3))
adv = np.degrees(ph - ph[np.argmin(ph[:, i0])])
cols = plt.cm.viridis(np.linspace(0, 0.9, len(m)))
i_m0 = list(m).index(0.0)
curves = [(f, pc.vswr(s11[i_m0]), "m = 0", "#1f5fbf", 2.0)] + [
    (f, pc.vswr(s11[i]), ru("m = %+.2f" % m[i]), cols[i], 0.9) for i in range(len(m)) if i != i_m0]
pc.plot_vswr(curves, K.d["04_Характеристики"] / "КСВН.png",
             "КСВН входа двухмодового ФВ во всех состояниях m = M/Mr (расчёт CST, FD)", ylim=1.8, legend_loc="upper right")
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
mm = np.linspace(-1, 1, 201)
from scipy.interpolate import PchipInterpolator  # noqa: E402
for fx, c in ((13.6, "#1f5fbf"), (14.3, "#2e9e5b"), (15.0, "#c0392b")):
    j = np.argmin(abs(f - fx))
    ax[0].plot(mm, PchipInterpolator(m, adv[:, j])(mm), color=c, lw=1.8, label=ru("%g ГГц: диапазон %.0f°" % (fx, adv[:, j].max() - adv[:, j].min())))
    ax[0].plot(m, adv[:, j], "o", color=c, ms=4)
ax[0].axhline(360, color="k", ls=":", lw=1)
ax[0].set_xlabel("m = M/Mr (остаточная продольная намагниченность)")
ax[0].set_ylabel("Вносимый фазовый сдвиг, град")
ax[0].set_title("Управляющая характеристика", fontsize=11)
for i in range(len(m)):
    ax[1].plot(f, adv[i], color=cols[i], lw=1.2, label=ru("m = %+.2f" % m[i]))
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
    a_.plot(f, -20 * np.log10(abs(s21[i])), color=cols[i], lw=1.1, label=ru("m = %+.2f" % m[i]))
a_.set_ylim(0, 1.5)
a_.set_xlim(f.min(), f.max())
a_.set_xlabel("Частота, ГГц")
a_.set_ylabel("Потери, дБ")
a_.set_title("Прямые потери (феррит ΔH 20 Э, tgδ 3·10⁻⁴; металл идеальный); узкие пики — запертая кросс-поляризация", fontsize=10)
a_.grid(alpha=0.3)
pc.axfmt(a_)
a_.legend(fontsize=7.5, ncol=3, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "Потери.png", dpi=130)
plt.close(fig)
with open(K.d["04_Характеристики"] / "Управляющая_характеристика.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w_ = csv.writer(fh, delimiter=";")
    w_.writerow(["m = M/Mr", "фаза 13,6 ГГц, град", "фаза 14,3 ГГц, град", "фаза 15,0 ГГц, град", "КСВН макс. в полосе",
                 "потери медиана в полосе, дБ"])
    for i in range(len(m)):
        w_.writerow([ru("%+.2f" % m[i])] + [ru("%.1f" % adv[i, np.argmin(abs(f - fx))]) for fx in (13.6, 14.3, 15.0)] +
                    [ru("%.2f" % pc.vswr(s11[i][bd]).max()), ru("%.2f" % np.median(-20 * np.log10(abs(s21[i][bd]))))])
K.img(TAG, [("img_persp.png", "Модель_перспектива.png"), ("img_cut.png", "Модель_разрез.png"), ("img_top.png", "Модель_сверху.png")])

# ================================================================ паспорт
vmax = [pc.vswr(x[bd]).max() for x in s11]
il = -20 * np.log10(abs(s21[:, bd]))
rng = {fx: adv[:, np.argmin(abs(f - fx))].max() - adv[:, np.argmin(abs(f - fx))].min() for fx in (13.6, 14.3, 15.0)}
frac = np.mean(il > 0.6) * 100
K.passport(f"""
ПАСПОРТ
Фазовращатель ферритовый двухмодовый (фарадеевский) с магнитной памятью на металлизированном стержне 3,2×3,2 мм
со скобами-магнитопроводами. Диапазон 13,6–15,0 ГГц (14,3 ГГц ± 5 %). Расчёт CST Studio Suite 2024 (FD), 11.10.2026.
Канал решётки: волновод 10×5 мм с заполнением ε 2,55 (как у излучателей ФАР, шаг 12×10 мм).

1. НАЗНАЧЕНИЕ И ПРИНЦИП
Управляемый фазовый сдвиг в канале ФАР без удерживающего тока. Поляризатор λ/4 (пластина ε 40 по диагонали стержня)
превращает H10 в круговую поляризацию; в продольно намагниченном феррите её фаза зависит от остаточной намагниченности
m = M/Mr (эффект Фарадея для круговой волны); выходной поляризатор (−45°) возвращает линейную поляризацию.
Состояние задаётся импульсом тока в катушке и сохраняется (замкнутая магнитная цепь «стержень + 2 скобы»).

2. СОСТАВ И ГАБАРИТЫ
Корпус {fm(2 * XO)}×{fm(2 * YO)}×{fm(LTOT)} мм из двух половин (разъём по x = 0); переход 10×5 → стержень: сужение по высоте
5 → 3,2 мм на {fm(Lh)} мм + 2 закрытые ступени ({fm(P['a1'])} мм ε {fm(P['e1'])} × {fm(L1)}; {fm(P['a2'])} мм ε {fm(P['e2'])} × {fm(L2)});
стержень в сборе {fm(zr2 - zr1)} мм: поляризатор {fm(Lq)} — феррит {fm(Lf)} — поляризатор {fm(Lq)}; пластины ε 40 толщиной {fm(ts)} мм,
заострения {fm(Lt)} мм. Помещается в шаг решётки 12×10 мм.

3. ХАРАКТЕРИСТИКИ (расчёт, 9 состояний m = −1 … +1 через 0,25)
Диапазон фазы (m −1 … +1): 13,6 ГГц — {fm(rng[13.6], 0)}°, 14,3 ГГц — {fm(rng[14.3], 0)}°, 15,0 ГГц — {fm(rng[15.0], 0)}° (≥ 360° во всей полосе).
КСВН входа, макс. в полосе по состояниям: {', '.join(ru('%+.2f' % mm_) + ' — ' + fm(v, 2) for mm_, v in zip(m, vmax))}.
  КСВН ≤ 1,25 при |m| ≤ 0,5; при |m| = 0,75…1 — узкие пики до 1,47 (запертая кросс-поляризация, {fm(max(np.mean(pc.vswr(x[bd]) > 1.25) for x in s11) * 100, 1)} % полосы).
Прямые потери: медиана {fm(np.median(il), 2)} дБ, в {fm(100 - frac, 0)} % точек полосы ≤ 0,6 дБ; узкие резонансные пики до {fm(il.max(), 1)} дБ.
Взаимность: прибор невзаимный; поворот на 180° вокруг оси y даёт S22(m) = S11(−m). Состояния для луча выбираются по
управляющей характеристике (04_Характеристики\\Управляющая_характеристика.csv), с учётом φ / φ+360°.

4. УПРАВЛЕНИЕ (оценка, не моделировалось)
Катушка 40 витков ПЭТВ-2 ⌀0,2 по металлизации; сброс в −Mr импульсом ≈ 1,2 А (N·I ≈ 48 А·вит.), установка — по потоку
(вольт-секунда до {fm(40 * dPhi * 1e6, 0)} мкВ·с, напр. 18 В × 10 мкс). Скобы — тот же Li-феррит, притёртые площадки.

5. ДОПУЩЕНИЯ МОДЕЛИ
Металл идеальный (реальные потери серебра добавят ≈ 0,1 дБ); феррит — модель Полдера в однородном остаточном состоянии
m·Mr с внутренним полем {fm(P['Hin'], 0)} Э; клеевые швы и неоднородность намагниченности у торцов не учтены;
катушка, скобы и выводы — вне металлизации, на СВЧ не влияют. Допуски не исследовались — рекомендуется подстройка по ВАЦ.

6. ФАЙЛЫ
01_STEP_STL — сборка и детали (STEP/STL, мм); 02_CST — проекты с результатами (2 набора состояний) и макрос для CST 2024;
03_Чертежи — PDF (сборка 2:1, стержень в сборе 4:1, детали 4:1), PNG листов, DXF сечений 1:1;
04_Характеристики — КСВН, фаза и управляющая характеристика, потери, таблица состояний (CSV), виды модели.
""")
print("\n".join(K.log))
print("готово:", K.root)
