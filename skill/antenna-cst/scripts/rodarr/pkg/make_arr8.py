# -*- coding: utf-8 -*-
"""Пакет: линейная ФАР 1×8 из стержневых излучателей с тороидными ферритовыми ФВ (полная модель CST, луч 0° и 30°)."""
import csv
import json
import re

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

import pkgcore as pc
from pkgcore import dl, fm, ru

NAME = "ФАР_1x8_стержни_ФВ-тороид_скан±30_13.6-15ГГц_14.3ГГц"
TAG = "arr8"
K = pc.Pkg(NAME)
info = json.load(open(pc.WORK / (TAG + "_exp") / "info.json", encoding="utf-8"))
P = {k: v["val"] for k, v in info["params"].items()}
N, dx, a, b, bap = int(P["N"]), P["dx"], P["a"], P["b"], P["bap"]
rb, rt, Lr, Lc, Lfl, hi, zi, ti = P["rb"], P["rt"], P["Lr"], P["Lc"], P["Lfl"], P["hi"], P["zi"], P["ti"]
H = Lc + Lr
bb = info["groups"]["metal"]["bbox"]
X0b, X1b, Y0b, Y1b, Z0b = bb[0], bb[1], bb[2], bb[3], bb[4]
xc = [(-(N - 1) / 2 + i) * dx for i in range(N)]
bs = json.load(open(pc.RES / "array_final_bs.json"))
sc = json.load(open(pc.RES / "array_final_30.json"))
m30 = sc["m"]

# ================================================================ 01
K.step_stl(TAG, {"assembly": "Решётка_сборка", "metal": "Корпус_плита", "ferrite": "Тороиды_8шт", "insert20": "Вкладыши_e20_8шт",
                 "step1": "Трансформаторы1_e4", "step2": "Трансформаторы2_e11", "fill": "Заполнение_каналов_e2.55",
                 "rods": "Стержни_8шт"})
K.readme("01_STEP_STL", f"""
Решётка 1×8, мм. Ось Z — нормаль к раскрыву (z = 0 — лицевая поверхность плиты), ось X — линия решётки (шаг {fm(dx)} мм),
E ∥ y. Корпус_плита — металлический корпус {fm(X1b - X0b)}×{fm(Y1b - Y0b)}×{fm(-Z0b)} мм с 8 каналами 10×5 (Е-рупоры и диафрагмы),
входы каналов — на тыльной грани z = {fm(Z0b)}. В каждом канале — тороидный ФВ (тороид, вкладыш ε 20, трансформаторы ε 4/ε 11,
см. пакет ФВ_тороид_...) и излучатель (вставка ε 2,55 + стержень). STL — двоичные, мм, по одной на группу деталей.
Корпус решётки в модели — сплошной; для изготовления рекомендуется разъём по плоскости x–z (y = 0) или набор из 8 ФВ
(пакет ФВ_тороид_...) в общей плите излучателей.""")

# ================================================================ 02
n = K.cst(pc.ROOT / "ARRAY_1x8_rod_ferritePS_final_30.cst", "Решётка_1x8_луч30", TAG,
          ["1x8 rod array with 8 latching toroid ferrite phase shifters inside (full wave), 14.3 GHz, beam 30 deg",
           "Run in CST 2024: new empty MWS project, Macros -> Run, then Time Domain solver (simultaneous excitation 'equal').",
           "States: mlevN / msignN per channel (N = 1..8)."],
          extra=[(pc.ROOT / "ARRAY_1x8_rod_ferritePS_final_bs.cst", "Решётка_1x8_нормаль")])
K.readme("02_CST", f"""
Решётка_1x8_луч30.cst и Решётка_1x8_нормаль.cst — полные модели CST Studio Suite 2024 с результатами (8 ферритовых ФВ внутри,
одновременное возбуждение всех портов с равной амплитудой и фазой — «equal», решатель во временной области, ≈ 17 млн ячеек,
27–39 мин). Состояния ФВ — параметры mlevN (|m|) и msignN (знак) каналов N = 1…8 (таблица — 04_Характеристики).
Мониторы дальнего поля 13,6; 14,3; 15,0 ГГц.
Решётка_1x8_луч30_CST2024.bas — макрос для CST 2024 ({n} пунктов истории + все параметры): New Project -> Macros -> Run -> Start (TD).""")

# ================================================================ 03
pdf = PdfPages(K.d["03_Чертежи"] / "Чертежи_ФАР_1x8.pdf")
PROD = "ФАР 1×8, 14,3 ГГц"
HT = {"metal": "////", "fill": "----", "rods": "....", "ferrite": "xxxx", "insert20": "....", "step1": "\\\\\\\\", "step2": "||||"}
S = dl.Sheet("A3", title="Решётка 1×8. Общий вид", code="ФАР8-143.00.000 СБ", material="", scale="1:1", sheet="1", sheets="2",
             product=PROD)
k = 1.0
Vt = pc.View(S, 120, 236, k)                                   # вид сверху (x, y)
Vt.box(X0b, X1b, Y0b, Y1b)
for x in xc:
    S.circle(Vt.P(x, 0), k * rb)
    Vt.box(x - a / 2, x + a / 2, -bap / 2, bap / 2, lw=dl.LW_THIN)
Vt.center((X0b - 4, 0), (X1b + 4, 0))
Vt.dim((X0b, Y1b), (X1b, Y1b), 8, fm(X1b - X0b))
Vt.dim((xc[0], Y1b), (xc[-1], Y1b), 17, "%d×%s = %s" % (N - 1, fm(dx), fm((N - 1) * dx)))
Vt.dim((X1b, Y0b), (X1b, Y1b), 8, fm(Y1b - Y0b), "v")
for i, x in enumerate(xc):
    S.text(Vt.P(x, -rb - 4)[0], Vt.P(x, -rb - 4)[1], str(i + 1), size=0.85)
S.text(120, 236 - 30 - 8, "Вид сверху (со стороны раскрыва); цифры — номера каналов", size=0.9)
Vs = pc.View(S, 120, 142, k)                                   # разрез y = 0 (x, z)
for g, h in HT.items():
    Vs.draw(pc.section(TAG, g, 1, 0.0, (0, 2)), hatch=h)
Vs.dim((X0b, Z0b), (X1b, Z0b), -8, fm(X1b - X0b))
Vs.dim((X1b, Z0b), (X1b, 0), 8, fm(-Z0b), "v")
Vs.dim((X1b, 0), (X1b, H), 8, fm(H), "v")
S.text(120, 142 + H + 8, "Разрез y = 0 (все детали каналов; ФВ — тороиды в средней части)", size=0.9)
S.leader(Vs.P(xc[0] - 3, -45), (Vs.P(X0b, 0)[0] - 4, Vs.P(0, -20)[1]), "ФВ", ha="right")
S.leader(Vs.P(xc[0], 10), (Vs.P(X0b, 0)[0] - 4, Vs.P(0, 15)[1]), "стержень", ha="right")
S.text(Vs.P(0, Z0b)[0], Vs.P(0, Z0b)[1] - 18, "входы каналов 10×5 (ε 2,55) — от распределителя", size=0.85)
rows = [[str(i + 1), "+1,00", ru("%+.4f" % m30[i])] for i in range(N)]
S.table(300, 205, ["Канал", "m (0°)", "m (30°)"], rows, [22, 30, 30], h=6.2)
S.text(341, 212, "Состояния ФВ m = M/Mr", size=0.9)
S.notes(["Раскрыв: 8 стержневых излучателей в линию, шаг %s мм; сканирование в плоскости x–z (H-плоскость)." % fm(dx),
         "Каналы: волновод 10×5 ε 2,55 — тороидный ФВ (пакет ФВ_тороид_...) — диафрагма — Е-рупор — стержень.",
         "Фаза луча задаётся только состояниями памяти ФВ; распределитель — синфазный, равноамплитудный.",
         "Металл — Д16Т/латунь с серебрением 3 мкм; разъём корпуса — по месту (см. 01_STEP_STL\\README)."], x=40, y=12, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист1_Общий_вид.png")

S = dl.Sheet("A3", title="Канал решётки (разрезы)", code="ФАР8-143.01.000", material="", scale="2:1", sheet="2", sheets="2",
             product=PROD)
k = 2.0
xs = xc[N // 2]
V1 = pc.View(S, 70 - k * Z0b, 215, k)                          # разрез y = 0: (z, x) вокруг канала xs
for g, h in HT.items():
    V1.draw([L - np.array([0, xs]) for L in pc.section(TAG, g, 1, 0.0, (2, 0))], hatch=h, clipv=(-dx / 2, dx / 2))
V1.center((Z0b - 3, 0), (H + 3, 0))
S.text(V1.P((Z0b + H) / 2, 0)[0], 215 + k * dx / 2 + 22, "Канал %d, разрез y = 0 (2:1); обрыв по середине стенок между каналами" % (N // 2 + 1), size=0.9)
V2 = pc.View(S, 70 - k * Z0b, 130, k)                          # разрез x = xs: (z, y)
for g, h in HT.items():
    V2.draw(pc.section(TAG, g, 0, xs + 0.01, (2, 1)), hatch=h, clipv=(-8, 8))
V2.center((Z0b - 3, 0), (H + 3, 0))
S.text(V2.P((Z0b + H) / 2, 0)[0], 130 + k * 8 + 8, "Тот же канал, разрез x = %s (Е-плоскость), 2:1" % fm(xs + 0.0), size=0.9)
zz = sorted({round(v, 3) for s_ in info["shapes"] if s_["name"].endswith(str(N // 2 + 1)) for v in (s_["bbox"][4], s_["bbox"][5])})
V2.dim((Z0b, -8), (0, -8), -10, fm(-Z0b))
V2.dim((-zi, -8), (0, -8), -20, fm(zi))
V2.dim((0, -8), (H, -8), -10, fm(H))
V1.dim((-69, dx / 2), (-21, dx / 2), 8, "48 (тороид)")
V2.dim((-Lfl, b / 2), (0, bap / 2), 0.001, "") if False else None
S.notes(["Тороидный ФВ — детали и характеристики в пакете ФВ_тороид_волновод10x5_...",
         "Излучатель линейной решётки: стержень ⌀%s→⌀%s, L %s (+%s цилиндр), раскрыв 10×%s, диафрагма %s×%s на %s мм." % (
             fm(2 * rb), fm(2 * rt), fm(Lr), fm(Lc), fm(bap), fm(hi), fm(ti), fm(zi)),
         "Ячейка бесконечной линейки (шаг 12): КСВН ≤ 1,18 (0°) и 1,19 (30° H) в 13,6–15 ГГц (CST, unit cell)."], x=40, y=40, w=200)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист2_Канал.png")
pdf.close()
import ezdxf  # noqa: E402
doc = ezdxf.new("R2010")
for lay, g in {"KORPUS": "metal", "ZAPOLN": "fill", "STERZHNI": "rods", "FERRIT": "ferrite", "VKLADYSH": "insert20",
               "TR1": "step1", "TR2": "step2"}.items():
    doc.layers.add(lay)
    for L in pc.section(TAG, g, 1, 0.0, (0, 2)):
        doc.modelspace().add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": lay})
doc.saveas(str(K.d["03_Чертежи"] / "Решётка_разрез_y0_1-1.dxf"))


# ================================================================ 04
def fkey(n):
    return float(re.search(r"f=([\d.]+)", n).group(1))


def cut(d, ff, phi="0"):
    p = np.array(d["ff"][ff][phi])
    s = (p[:, 0] >= -90) & (p[:, 0] <= 90)
    return p[s, 0], p[s, 1]


def stats(th, g):
    i = int(np.argmax(g))
    dth = 0
    if 0 < i < len(g) - 1:
        a_, b_, c_ = g[i - 1], g[i], g[i + 1]
        dth = 0.5 * (a_ - c_) / (a_ - 2 * b_ + c_) * (th[1] - th[0])
    gm = g[i]
    j = i
    while j > 0 and g[j] > gm - 3:
        j -= 1
    k_ = i
    while k_ < len(g) - 1 and g[k_] > gm - 3:
        k_ += 1
    l_, r_ = j, k_
    while l_ > 0 and g[l_ - 1] < g[l_]:
        l_ -= 1
    while r_ < len(g) - 1 and g[r_ + 1] < g[r_]:
        r_ += 1
    side = np.concatenate([g[:l_], g[r_ + 1:]])
    return th[i] + dth, gm, th[k_] - th[j], side.max() - gm


rows_p = []
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
cols = {"13.6": "#1f5fbf", "14.3": "#2e9e5b", "15.0": "#c0392b"}
for d, nm, a_ in ((bs, "Луч по нормали (все ФВ m = +1)", ax[0]), (sc, "Луч 30° (состояния памяти, таблица)", ax[1])):
    for ff in sorted(d["ff"], key=fkey):
        th, g = cut(d, ff)
        st = stats(th, g)
        rows_p.append((nm.split(" (")[0], fkey(ff)) + st)
        a_.plot(th, g, lw=1.6, color=cols["%.1f" % fkey(ff)], label=ru("%.1f ГГц: %.1f дБи, θ %.1f°" % (fkey(ff), st[1], st[0])))
    a_.set_title(nm, fontsize=11)
    a_.set_xlim(-90, 90)
    a_.set_ylim(-20, 20)
    a_.grid(alpha=0.3)
    a_.set_xlabel("θ, град (плоскость сканирования x–z, φ = 0°)")
    a_.set_ylabel("Реализованное усиление, дБи")
    a_.axvline(30 if a_ is ax[1] else 0, color="k", ls=":", lw=1)
    pc.axfmt(a_)
    a_.legend(fontsize=8.5, frameon=False, loc="lower center")
fig.suptitle("Решётка 1×8 с ферритовыми ФВ внутри — полная модель CST (потери феррита и диэлектриков учтены)", fontsize=11)
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "ДН_нормаль_и_30.png", dpi=130)
plt.close(fig)
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for d, nm, a_ in ((bs, "нормаль", ax[0]), (sc, "30°", ax[1])):
    for ff in sorted(d["ff"], key=fkey):
        th, g = cut(d, ff, "90")
        a_.plot(th, g, lw=1.6, color=cols["%.1f" % fkey(ff)], label=ru("%.1f ГГц" % fkey(ff)))
    a_.set_title("Е-плоскость (y–z), луч " + nm, fontsize=11)
    a_.set_xlim(-90, 90)
    a_.set_ylim(-20, 20)
    a_.grid(alpha=0.3)
    a_.set_xlabel("θ, град (φ = 90°)")
    a_.set_ylabel("Реализованное усиление, дБи")
    pc.axfmt(a_)
    a_.legend(fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(K.d["04_Характеристики"] / "ДН_E-плоскость.png", dpi=130)
plt.close(fig)
vmax = {}
for d, nm, fn in ((bs, "нормаль", "КСВН_каналов_нормаль.png"), (sc, "луч 30°", "КСВН_каналов_30.png")):
    cs = []
    vmax[nm] = []
    cc = plt.cm.tab10(np.arange(8))
    for i in range(N):
        r = d["s"]["1D Results\\S-Parameters\\S%d,equal" % (i + 1)]
        f = np.array(r["f"])
        v = pc.vswr(np.array([complex(*z) for z in r["y"]]))
        bd = (f >= 13.585) & (f <= 15.015)
        vmax[nm].append(v[bd].max())
        cs.append((f, v, "канал %d: макс. %s" % (i + 1, fm(v[bd].max(), 2)), cc[i], 1.2))
    pc.plot_vswr(cs, K.d["04_Характеристики"] / fn, "Активный КСВН на входах ФВ, %s (полная модель CST)" % nm, ylim=1.8,
                 legend_loc="upper right", label_min=False)
K.img(TAG, [("img_persp.png", "Модель_перспектива.png"), ("img_cut.png", "Модель_разрез.png"), ("img_top.png", "Модель_сверху.png")])
for src, dst in (("cross48_persp.png", None),):
    pass
with open(K.d["04_Характеристики"] / "Состояния_ФВ.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w_ = csv.writer(fh, delimiter=";")
    w_.writerow(["канал", "x, мм", "m (нормаль)", "m (луч 30°)"])
    for i in range(N):
        w_.writerow([i + 1, fm(xc[i], 1), "+1,0000", ru("%+.4f" % m30[i])])
tab = "\n".join("  %-16s %s ГГц: θ макс. %s°, усиление %s дБи, ширина луча %s°, УБЛ %s дБ" % (
    r[0], fm(r[1], 1), fm(r[2], 1), fm(r[3], 1), fm(r[4], 1), fm(r[5], 1)) for r in rows_p)
K.passport(f"""
ПАСПОРТ
Линейная ФАР 1×8 из диэлектрических стержневых излучателей с ферритовыми фазовращателями с магнитной памятью (тороид).
Диапазон 13,6–15,0 ГГц (14,3 ГГц ± 5 %), сканирование в плоскости решётки ±30°. Полная модель CST Studio Suite 2024
(8 ферритов внутри, одновременное возбуждение), 11.10.2026.

1. СОСТАВ
Корпус {fm(X1b - X0b)}×{fm(Y1b - Y0b)}×{fm(-Z0b)} мм с 8 каналами (шаг {fm(dx)} мм): волновод 10×5 ε 2,55 → тороидный ФВ ({fm(P['Lf'])} мм)
→ диафрагма {fm(hi)} мм на {fm(zi)} мм от раскрыва → Е-рупор 5 → {fm(bap)} → стержень ⌀{fm(2 * rb)}→⌀{fm(2 * rt)}, высота {fm(H)} мм.
Распределитель (вне модели) — синфазный равноамплитудный, к входам каналов на тыльной грани.

2. ХАРАКТЕРИСТИКИ (расчёт, плоскость сканирования x–z)
{tab}
Луч 30° получен ТОЛЬКО состояниями памяти ФВ (таблица Состояния_ФВ.csv): отклонение 30,2° / 29,2° / 28,0° на
13,6 / 14,3 / 15,0 ГГц (дисперсия фазы ФВ и спад ДН элемента; при необходимости — коррекция команды по частоте).
Активный КСВН на входах ФВ, макс. по каналам: нормаль {fm(max(vmax['нормаль']), 2)}, луч 30° {fm(max(vmax['луч 30°']), 2)}
(по каналам: нормаль {', '.join(fm(v, 2) for v in vmax['нормаль'])}; 30° {', '.join(fm(v, 2) for v in vmax['луч 30°'])}).
Излучатель в бесконечной линейке: КСВН ≤ 1,18 (0°) и ≤ 1,19 (30°).

3. ДОПУЩЕНИЯ МОДЕЛИ
Металл идеальный; феррит — модель Полдера в остаточном состоянии; управление ФВ (провода) не моделировалось;
распределитель идеальный. Каскадная модель (решётка излучателей + 2-полюсники ФВ) совпала с полной моделью по усилению
±0,07 дБ и по направлению луча — ей рассчитаны крестообразные решётки.

4. ФАЙЛЫ
01_STEP_STL — сборка и группы деталей (STEP/STL, мм); 02_CST — 2 полные модели с результатами (нормаль, 30°) и макрос CST 2024;
03_Чертежи — PDF (общий вид 1:1, канал 2:1), PNG, DXF разреза; 04_Характеристики — ДН, активный КСВН каналов, состояния ФВ, виды модели.
""")
print("\n".join(K.log))
print("готово:", K.root)
