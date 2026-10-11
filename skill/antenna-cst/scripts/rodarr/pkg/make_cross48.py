# -*- coding: utf-8 -*-
"""Пакет: крестообразная ФАР 48 элементов (плечи по 4 ряда, сетка 12×10) с двухмодовыми ферритовыми ФВ, вентилями и
косинусным спадом; 2D-сканирование ±30°. Характеристики — проверенный каскад (излучатели CST по портам + 2-полюсники)."""
import csv
import json
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
from matplotlib.backends.backend_pdf import PdfPages

import pkgcore as pc
from pkgcore import dl, fm, ru

sys.path.insert(0, str(pc.ROOT / "scripts"))
from cascade import RadArray, PhaseShifter, Channel, beam_stats_true, F0  # noqa: E402

NAME = "ФАР_крест48_стержни_ФВ-двухмодовый_вентили_скан±30_13.6-15ГГц_14.3ГГц"
TAG = "cross48"
K = pc.Pkg(NAME)
info = json.load(open(pc.WORK / (TAG + "_exp") / "info.json", encoding="utf-8"))
P = {k: v["val"] for k, v in info["params"].items()}
dx, dy, a, b, bap, rb, rt, Lr, Lc = P["dx"], P["dy"], P["a"], P["b"], P["bap"], P["rb"], P["rt"], P["Lr"], P["Lc"]
H = Lc + Lr
bb = [s_ for s_ in info["shapes"] if s_["name"] == "metal:housing"][0]["bbox"]
X0b, X1b, Y0b, Y1b, Z0b = bb[:5]

# ================================================================ расчёт каскада (итоговая конфигурация)
arr = RadArray("cross4")
ps0 = PhaseShifter(files=("dual_final.json", "dual_final_B.json"))
ps = Channel(ps0, iso_in={}, iso_out=None)
rx, ry = abs(arr.xy[:, 0]).max() + 6, abs(arr.xy[:, 1]).max() + 5
W = (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 0] / (2 * rx)) ** 2) * (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 1] / (2 * ry)) ** 2)
PSRC = float((W ** 2).sum())
wrap = json.load(open(pc.RES / "wrap_opt_cross4_cos_isoin.json"))
summ = json.load(open(pc.RES / "cross_cross4_isoin_cos_summary.json"))
SCANS = {"0,0": np.ones(arr.N)}
for key in ("30,0", "30,90", "30,45"):
    SCANS[key] = np.array(wrap[key]["m"])
band = (arr.f >= 13.585) & (arr.f <= 15.015)
FR = sorted(arr.E)
R = {}
for key, m in SCANS.items():
    aA, gin = arr.solve(ps, m, W)
    vs = (1 + abs(gin)) / (1 - abs(gin))
    rec = {"m": m, "vs": vs, "G": {}, "st": {}}
    for fr in FR:
        k = int(np.argmin(abs(arr.f - fr)))
        G = arr.pattern(fr, aA[k], PSRC)
        rec["G"][fr] = G
        rec["st"][fr] = beam_stats_true(arr, G)
    R[key] = rec
    print(key, {fr: (round(v["G"], 2), round(v["theta"], 1), round(v["phi"], 0), round(v["SLL"], 1)) for fr, v in rec["st"].items()},
          "КСВН худш. %.2f" % vs[band].max(), flush=True)

# ================================================================ 01
K.step_stl(TAG, {"assembly": "Раскрыв_сборка", "metal": "Плита_излучателей", "fill": "Вставки_рупоров_e2.55_48шт",
                 "rods": "Стержни_48шт"})
K.readme("01_STEP_STL", f"""
Раскрыв креста 48 элементов, мм: плита излучателей {fm(X1b - X0b)}×{fm(Y1b - Y0b)}×{fm(-Z0b)} (z = 0 — лицевая поверхность) с 48
каналами 10×5 → Е-рупор 10×{fm(bap)}, диафрагмами {fm(P['hi'])} мм; вставки ε 2,55 и стержни ⌀{fm(2 * rb)}→⌀{fm(2 * rt)}, высота {fm(H)}.
Сетка {fm(dx)}×{fm(dy)} мм, E ∥ y. Координаты центров элементов — 04_Характеристики\\Элементы_и_состояния.csv.
За плитой к каждому каналу пристыкован двухмодовый ФВ (пакет ФВ_двухмодовый_..., корпус 11,8×9 — помещается в шаг
12×10) и ферритовый вентиль со стороны распределителя (покупной, 0,3 дБ, развязка ≥ 20 дБ, КСВН ≤ 1,2).
STL — двоичные, мм, по одной на группу деталей.""")

# ================================================================ 02
n = K.cst(pc.ROOT / "CROSS_cross4.cst", "Крест48_излучатели", TAG,
          ["Cross-shaped 48-element rod radiator array (arms of 4 rows, lattice 12 x 10 mm), 14.3 GHz, radiators only",
           "Run in CST 2024: new empty MWS project, Macros -> Run, then Time Domain solver, excitation of every port.",
           "Phase shifters / isolators / taper are applied in the network cascade (scripts/rodarr/cascade.py)."],
          extra=[(pc.ROOT / "CROSS_cross4_B.cst", "Крест48_излучатели_B")])
K.readme("02_CST", f"""
Крест48_излучатели.cst (+ _B) — CST Studio Suite 2024, решётка излучателей без ФВ, возбуждение каждого порта по очереди
(в проекте A — порты 1–24, в B — 25–48), временная область; результаты: полная S-матрица 48×48 и комплексные встроенные ДН
всех портов на 13,6; 14,3; 15,0 ГГц. ФВ (2-полюсники двухмодового ФВ, 9 состояний m), вентили и спад амплитуд
подключаются каскадом (репозиторий: skill/antenna-cst/scripts/rodarr/cascade.py, analyze_cross.py, wrap_opt.py); каскад проверен
по полной модели 1×8 с ферритами: усиление ±0,07 дБ, луч совпал.
Крест48_излучатели_CST2024.bas — макрос для CST 2024 ({n} пунктов истории + все параметры).""")

# ================================================================ 03 чертежи
pdf = PdfPages(K.d["03_Чертежи"] / "Чертежи_крест48.pdf")
PROD = "ФАР крест 48, 14,3 ГГц"
S = dl.Sheet("A3", title="Крест 48. Раскрыв", code="ФАР48-143.00.000 СБ", material="", scale="1:1", sheet="1", sheets="2",
             product=PROD)
Vt = pc.View(S, 105, 200, 1.0)
Vt.box(X0b, X1b, Y0b, Y1b)
for i, (x, y) in enumerate(arr.xy):
    Vt.box(x - a / 2, x + a / 2, y - bap / 2, y + bap / 2, lw=dl.LW_THIN)
    S.circle(Vt.P(x, y), rb)
    S.text(Vt.P(x, y)[0], Vt.P(x, y)[1], str(i + 1), size=0.55, track=False)
Vt.center((X0b - 4, 0), (X1b + 4, 0))
Vt.center((0, Y0b - 4), (0, Y1b + 4))
Vt.dim((X0b, Y1b), (X1b, Y1b), 8, fm(X1b - X0b))
Vt.dim((X1b, Y0b), (X1b, Y1b), 8, fm(Y1b - Y0b), "v")
xs = sorted({round(x, 3) for x, y in arr.xy})
ys = sorted({round(y, 3) for x, y in arr.xy})
Vt.dim((xs[0], Y0b), (xs[1], Y0b), -8, fm(dx))
Vt.dim((X0b, ys[0]), (X0b, ys[1]), -8, fm(dy), "v")
S.text(105, 200 + Y1b + 20, "Вид со стороны раскрыва (номера каналов — в центрах стержней)", size=0.9)
Vs = pc.View(S, 300, 220, 1.0)                            # разрез x = 0? -> разрез y = центр ряда: (x, z)
yrow = ys[len(ys) // 2]
for g, h in (("metal", "////"), ("fill", "----"), ("rods", "....")):
    Vs.draw(pc.section(TAG, g, 1, yrow, (0, 2)), hatch=h, clip=(-60, 60))
Vs.dim((X1b if X1b < 60 else 60, Z0b), (X1b if X1b < 60 else 60, 0), 8, fm(-Z0b), "v")
Vs.dim((xs[-1], 0), (xs[-1], H), 18, fm(H), "v")
S.text(300, 220 + H + 9, "Разрез по ряду y = %s (средняя часть, 1:1)" % fm(yrow, 1), size=0.9)
S.notes(["Сетка %s×%s мм; плечи креста по 4 ряда; 48 каналов; поляризация E ∥ y." % (fm(dx), fm(dy)),
         "Канал: распределитель (спад) → вентиль → двухмодовый ФВ (пакет ФВ_двухмодовый_...) → излучатель.",
         "Излучатель — пакет Излучатель_стержень_сетка12x10_... (те же размеры).",
         "Плита — Д16Т с серебрением 3 мкм; вставки и стержни — Rexolite 1422 (ε 2,53–2,55)."], x=230, y=75, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист1_Раскрыв.png")

S = dl.Sheet("A3", title="Крест 48. Схема канала и спад", code="ФАР48-143.00.000 Э", material="", scale="—", sheet="2",
             sheets="2", product=PROD)
x0, y0 = 50, 235
blocks = [("Распределитель 1:48\n(спад амплитуд)", 48), ("Вентиль\n0,3 дБ / 20 дБ", 36), ("ФВ двухмодовый\n(память, m)", 44),
          ("Излучатель\n(стержень)", 36)]
xx = x0
for t, w in blocks:
    S.rect(xx, y0, w, 18)
    for j, ln in enumerate(t.split("\n")):
        S.text(xx + w / 2, y0 + 12 - j * 6, ln, size=0.8)
    xx += w + 16
    if t != blocks[-1][0]:
        S.line((xx - 16, y0 + 9), (xx, y0 + 9))
        S.arrow((xx, y0 + 9), (1, 0))
S.text(x0, y0 + 26, "Схема одного канала (48 одинаковых каналов)", ha="left", size=0.95)
Vt = pc.View(S, 120, 125, 1.0)
Vt.box(X0b, X1b, Y0b, Y1b, lw=dl.LW_THIN)
for i, (x, y) in enumerate(arr.xy):
    S.text(Vt.P(x, y)[0], Vt.P(x, y)[1], ru("%.2f" % W[i]), size=0.6, track=False)
    Vt.box(x - 5.6, x + 5.6, y - 4.6, y + 4.6, lw=dl.LW_THIN)
S.text(120, 125 + Y1b + 8, "Амплитуды распределителя (относительные, косинус на пьедестале 0,35 по x и y)", size=0.9)
S.notes(["Амплитуда канала w = (0,35 + 0,65·cos²(πx/2Rx))·(0,35 + 0,65·cos²(πy/2Ry)), Rx = %s, Ry = %s мм." % (fm(rx, 1), fm(ry, 1)),
         "Состояния ФВ для лучей — 04_Характеристики\\Элементы_и_состояния.csv (m = M/Mr).",
         "Вентили обязательны: без них КСВН слабых краевых каналов при спаде доходит до 5 (отражения соседей)."], x=230, y=110, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист2_Схема_и_спад.png")
pdf.close()
import ezdxf  # noqa: E402
doc = ezdxf.new("R2010")
doc.layers.add("PLITA")
doc.layers.add("KANALY")
doc.layers.add("STERZHNI")
msp = doc.modelspace()
msp.add_lwpolyline([(X0b, Y0b), (X1b, Y0b), (X1b, Y1b), (X0b, Y1b)], close=True, dxfattribs={"layer": "PLITA"})
for x, y in arr.xy:
    msp.add_lwpolyline([(x - a / 2, y - b / 2), (x + a / 2, y - b / 2), (x + a / 2, y + b / 2), (x - a / 2, y + b / 2)], close=True,
                       dxfattribs={"layer": "KANALY"})
    msp.add_circle((x, y), rb, dxfattribs={"layer": "STERZHNI"})
doc.saveas(str(K.d["03_Чертежи"] / "Раскрыв_разметка_1-1.dxf"))

# ================================================================ 04 характеристики
th, ph = np.radians(arr.th), np.radians(arr.ph)
TT, PP = np.meshgrid(th, ph, indexing="ij")
sel = TT <= np.radians(90)
U, V = (np.sin(TT) * np.cos(PP))[sel], (np.sin(TT) * np.sin(PP))[sel]
tri = Triangulation(U, V)
fig, axs = plt.subplots(1, 4, figsize=(21, 5.4))
fig.subplots_adjust(wspace=0.38)
for a_, key in zip(axs, SCANS):
    G = R[key]["G"][F0]
    c = a_.tricontourf(tri, np.maximum(G - G.max(), -35)[sel], levels=np.arange(-35, 1, 2.5), cmap="viridis")
    st = R[key]["st"][F0]
    t0, p0 = key.split(",")
    a_.set_title("цель θ %s°, φ %s°\nмакс.: θ %s°%s; %s дБи; УБЛ %s дБ" % (
        t0, p0, fm(st["theta"], 0), "" if st["theta"] < 1 else ", φ %s°" % fm(st["phi"], 0), fm(st["G"], 1), fm(st["SLL"], 1)),
                 fontsize=10)
    a_.set_aspect("equal")
    a_.set_xlabel("u = sinθ·cosφ")
    a_.set_ylabel("v = sinθ·sinφ")
    pc.axfmt(a_)
    t = np.linspace(0, 2 * np.pi, 200)
    a_.plot(np.cos(t), np.sin(t), "w", lw=0.8)
cb = fig.colorbar(c, ax=axs, shrink=0.8, label="нормированное усиление, дБ")
fig.suptitle("Крест 48, 14,3 ГГц: ДН в координатах u–v (каскад: излучатели CST + двухмодовые ФВ + вентили, косинусный спад)", fontsize=11)
fig.savefig(K.d["04_Характеристики"] / "ДН_uv_14.3ГГц.png", dpi=110, bbox_inches="tight")
plt.close(fig)
cols = {13.6: "#1f5fbf", 14.3: "#2e9e5b", 15.0: "#c0392b"}
fig, axs = plt.subplots(1, 3, figsize=(17, 5))
for a_, (key, phic) in zip(axs, (("30,0", 0), ("30,90", 90), ("30,45", 45))):
    ip = int(round(phic / arr.dph))
    ipo = int(round(((phic + 180) % 360) / arr.dph))
    xg = np.concatenate([-arr.th[::-1][arr.th[::-1] <= 90], arr.th[arr.th <= 90]])
    for fr in FR:
        G = R[key]["G"][fr]
        st = R[key]["st"][fr]
        y = np.concatenate([G[:, ipo][::-1][arr.th[::-1] <= 90], G[:, ip][arr.th <= 90]])
        a_.plot(xg, y, color=cols[fr], lw=1.6, label=ru("%.1f ГГц: %.1f дБи, УБЛ %.1f" % (fr, st["G"], st["SLL"])))
    G0 = R["0,0"]["G"][F0]
    a_.plot(xg, np.concatenate([G0[:, ipo][::-1][arr.th[::-1] <= 90], G0[:, ip][arr.th <= 90]]), "k:", lw=1, label="нормаль, 14,3 ГГц")
    a_.axvline(30, color="#888", ls=":", lw=1)
    a_.set_xlim(-90, 90)
    a_.set_ylim(-15, 25)
    a_.grid(alpha=0.3)
    pc.axfmt(a_)
    a_.set_xlabel("θ, град (сечение φ = %d°)" % phic)
    a_.set_ylabel("Реализованное усиление, дБи")
    a_.set_title("Луч 30° в плоскости φ = %d°" % phic, fontsize=11)
    a_.legend(fontsize=8, frameon=True, framealpha=0.9, loc="upper left")
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "ДН_сечения_луч30.png", dpi=120)
plt.close(fig)
cs = []
for key, c in zip(SCANS, ("#1f5fbf", "#2e9e5b", "#c0392b", "#e67e22")):
    vs = R[key]["vs"]
    t0, p0 = key.split(",")
    cs.append((arr.f, vs.max(axis=1), "θ %s°, φ %s°: худший канал, макс. %s" % (t0, p0, fm(vs[band].max(), 2)), c, 1.6))
pc.plot_vswr(cs, K.d["04_Характеристики"] / "КСВН_входов_каналов.png",
             "Активный КСВН на входах каналов (перед вентилем), худший из 48 каналов — каскад", ylim=1.6, label_min=False)
K.img(TAG, [("img_persp.png", "Модель_перспектива.png"), ("img_top.png", "Модель_раскрыв.png"), ("img_cut.png", "Модель_разрез.png")])
for src in ("cross48_persp_perspective.png", "cross48_top_top.png"):
    p = pc.RES / "img" / src
    if p.exists():
        import shutil
        shutil.copy2(p, K.d["04_Характеристики"] / ("Снимок_" + src))
with open(K.d["04_Характеристики"] / "Элементы_и_состояния.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w_ = csv.writer(fh, delimiter=";")
    w_.writerow(["канал", "x, мм", "y, мм", "амплитуда w"] + ["m луч θ %s° φ %s°" % tuple(k.split(",")) for k in SCANS])
    for i, (x, y) in enumerate(arr.xy):
        w_.writerow([i + 1, fm(x, 1), fm(y, 1), ru("%.3f" % W[i])] + [ru("%+.4f" % SCANS[k][i]) for k in SCANS])
tab = []
for key in SCANS:
    t0, p0 = key.split(",")
    for fr in FR:
        st = R[key]["st"][fr]
        tab.append("  θ %s° φ %s°, %s ГГц: усиление %s дБи, луч θ %s° φ %s°, УБЛ %s дБ" % (
            t0, p0, fm(fr, 1), fm(st["G"], 1), fm(st["theta"], 0), fm(st["phi"], 0), fm(st["SLL"], 1)))
    tab.append("     активный КСВН входов: худший канал %s, медиана по каналам %s" % (
        fm(R[key]["vs"][band].max(), 2), fm(np.median(R[key]["vs"][band].max(axis=0)), 2)))
K.passport(f"""
ПАСПОРТ
ФАР крестообразная, 48 диэлектрических стержневых излучателей (плечи по 4 ряда, сетка {fm(dx)}×{fm(dy)} мм), 2D-сканирование ±30°,
ферритовые двухмодовые фазовращатели с магнитной памятью, вентили на входах каналов, косинусный спад амплитуд.
Диапазон 13,6–15,0 ГГц (14,3 ГГц ± 5 %). Расчёт: решётка излучателей — CST Studio Suite 2024 (возбуждение каждого порта,
S-матрица 48×48 + встроенные ДН), ФВ — CST (9 состояний), каскад — проверенная сетевая модель (11.10.2026).

1. СОСТАВ
Плита излучателей {fm(X1b - X0b)}×{fm(Y1b - Y0b)}×{fm(-Z0b)} мм, 48 каналов 10×5 ε 2,55 с Е-рупорами 10×{fm(bap)} и диафрагмами;
стержни ⌀{fm(2 * rb)}→⌀{fm(2 * rt)}, высота {fm(H)} мм (пакет Излучатель_стержень_сетка12x10_...).
За каждым каналом: двухмодовый ФВ 11,8×9×117,7 мм (пакет ФВ_двухмодовый_...) и вентиль; распределитель 1:48 со спадом
(амплитуды — 04_Характеристики\\Элементы_и_состояния.csv, лист 2 чертежей).

2. ХАРАКТЕРИСТИКИ (каскад, итоговые состояния ФВ с выбором общей фазы и φ / φ+360°)
{chr(10).join(tab)}
Требование КСВН ≤ 1,25 на входах каналов: выполняется по нормали; при 30° худшие каналы до {fm(max(R[k]['vs'][band].max() for k in SCANS), 2)}
(медиана ≈ 1,25). Без вентилей КСВН слабых краевых каналов при спаде доходил до 5,2.
Коррекция команды луча 1–3° (спад ДН элемента) уже учтена в состояниях.

3. ОГРАНИЧЕНИЯ И ДОПУЩЕНИЯ
Расчёт каскадом (точность проверена на полной модели 1×8 с ферритами); металл идеальный; вентиль — 0,3 дБ, развязка 20 дБ,
КСВН 1,2 (модель); распределитель идеальный. Сектор ±45° этой сеткой не обеспечивается (ослепление) — для ±45° см. пакет
Излучатель_стержень_треуг-сетка11x9_±45°_... (треугольный крест не досчитан).

4. ФАЙЛЫ
01_STEP_STL — раскрыв (плита, вставки, стержни; STEP/STL, мм); 02_CST — проекты решётки излучателей (2 половины портов) с
результатами и макрос CST 2024; 03_Чертежи — PDF (раскрыв 1:1, схема канала и спад), PNG, DXF разметки;
04_Характеристики — ДН u–v, сечения, КСВН каналов, таблица элементов, амплитуд и состояний ФВ, виды модели.
""")
print("\n".join(K.log))
print("готово:", K.root)
