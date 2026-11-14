# -*- coding: utf-8 -*-
"""Картинки для обновлённой презентации: копии из пакетов + вырезки + график 7 кВ. python prep_imgs.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\pres_claude_cst")
IMG = D / "img_s"
P = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
W = Path(r"C:\WORK")
WG = P / "!Элементы волноводного тракта"


def trim(im, pad=12, bg=(255, 255, 255), tol=12):
    """обрезать поля фона (белого или серого градиента CST — по углу)"""
    rgb = im.convert("RGB")
    ref = Image.new("RGB", rgb.size, rgb.getpixel((2, 2)) if bg is None else bg)
    diff = ImageChops.difference(rgb, ref).convert("L").point(lambda v: 255 if v > tol else 0)
    b = diff.getbbox()
    if not b:
        return rgb
    x0, y0, x1, y1 = b
    return rgb.crop((max(0, x0 - pad), max(0, y0 - pad), min(rgb.width, x1 + pad), min(rgb.height, y1 + pad)))


def put(src, name, crop=None, do_trim=False, bg=(255, 255, 255), maxw=1600):
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop)
    if do_trim:
        im = trim(im, bg=bg)
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(IMG / name)
    print(name, im.size)


DIP = P / "Диполи_и_монополи/Диполь_печатный_B8-B3_128x60_торцевой_SMA_FR4_0.88-0.96_1.71-1.88ГГц"
put(W / "antenna_check/FINAL_antenna/antenna_drawing.png", "gsm_disc_draw.png", do_trim=True)
put(W / "antenna_check/FINAL_antenna/antenna_face.png", "gsm_disc_3d.png", crop=(380, 60, 1100, 760))
put(W / "antenna_check/FINAL_antenna/antenna_vswr.png", "gsm_disc_vswr.png")
put(DIP / "03_Чертежи/Наглядный_лист1.png", "dip_view.png", crop=(770, 150, 1060, 600))   # пробная вырезка
put(DIP / "03_Чертежи/Наглядный_лист1.png", "dip_sheet.png", crop=(0, 0, 1286, 640), do_trim=True)
put(DIP / "04_Характеристики/Характеристики.png", "dip_char.png")
PAT = P / "Патчи/Патч_КП_правая_срезанные_углы_пакет5плат_FR4_Резонит_2.4-2.5ГГц_2.45ГГц"
put(PAT / "04_Характеристики/Характеристики.png", "patch_char.png")
ROD = P / "Диэлектрические/Стержень_ABS_профиль_Цукера_волновод16x8_D16_14.3ГГц"
put(ROD / "04_Характеристики/Модель_перспектива.png", "rod_3d.png", do_trim=True, bg=None, maxw=1400)
put(ROD / "05_Измерения/КСВН_измерение_и_модель.png", "rod_meas.png", crop=(0, 0, 1100, 470), do_trim=True)
REX = P / "Диэлектрические/Излучатель_стержень_сетка12x10_Rexolite_13.6-15ГГц_14.3ГГц"
put(REX / "04_Характеристики/Модель_перспектива.png", "rex_3d.png")
put(W / "viv/img_arr8eA_persp.png", "ku_viv8.png")
put(W / "fps/work/asmC_iso.png", "ku_asm.png")
X48 = P / "Решётки/ФАР_крест48_стержни_ФВ-двухмодовый_вентили_скан±30_13.6-15ГГц_14.3ГГц"
put(X48 / "04_Характеристики/Модель_перспектива.png", "x48_3d.png")
put(X48 / "04_Характеристики/ДН_uv_14.3ГГц.png", "x48_uv.png", do_trim=True)
FV = WG / "ФВ_двухмодовый_стержень3.2_скобы_Li-феррит_13.6-15ГГц_14.3ГГц"
put(FV / "04_Характеристики/Модель_разрез.png", "fv2_cut.png")
put(FV / "04_Характеристики/Фаза_управляющая_характеристика.png", "fv2_phase.png")
T5 = WG / "Тройник_v5_13.6-14.4ГГц_куб35"
put(T5 / "04_Характеристики/Модель_и_деталь.png", "tee5_model.png", do_trim=True)
put(T5 / "04_Характеристики/КСВН.png", "tee5_vswr.png")
U22 = P / "Патчи/Патч_две_U-щели_2платы_стойки8_FR4_KB-6160_2.2-2.9ГГц"
put(U22 / "04_Характеристики/Модель_CST.png", "uslot_model.png", do_trim=True)
put(U22 / "04_Характеристики/Сравнение_с_отчётом.png", "uslot_cmp.png")
GH = [("Вивальди/Вивальди_торцевое_питание_RT5880_22.21-26.58ГГц_24ГГц", "gh_viv.png"),
      ("Рупоры/Рупор_круглый_волноводное_питание_7.76-13.11ГГц_10ГГц", "gh_horn.png"),
      ("Щелевые/Щелевая_бычий_глаз_волноводное_питание_10.26-10.39ГГц_10.3ГГц", "gh_bull.png"),
      ("Решётки/Решётка_патчей_4x4_торцевое_питание_RT5880_23.72-24.3ГГц_24ГГц", "gh_arr44.png"),
      ("Рупоры/Рупор_квадратный_с_линзой_1_волноводное_питание_10.48-14.62ГГц_13ГГц", "gh_lens.png"),
      ("Патчи/Патч_КП_срезанные_углы_питание_снизу_воздух_1.51-1.58ГГц_1.575ГГц", "gh_gps.png")]
for d, n in GH:
    put(P / d / "04_Характеристики/Модель_перспектива.png", n, do_trim=True, bg=None, maxw=900)
AR = W / "array_restore/assembly"
put(AR / "Вариант_4_приём_призма_CST_перспектива.png", "lsc_prism.png", do_trim=True)
put(AR / "Вариант_2_приём_Вивальди_вид_как_на_фото.png", "lsc_v2.png", do_trim=True)
put(W / "array_restore/elem_C_cst_3d.png", "lsc_helix.png", do_trim=True, bg=None)
# 7 кВ: 3D-вид с обложки пакета (вырезка, 220 dpi)
import pymupdf as fitz  # noqa: E402
pdf = W / "viv7kv/parts/Вивальди_7кВ_изготовление_и_сборка_N200P2_8ba9c5d3.pdf"
doc = fitz.open(str(pdf))
pix = doc[0].get_pixmap(dpi=220)
tmp = D / "_v7_cover.png"
pix.save(str(tmp))
k = 220 / 110
put(tmp, "v7_3d.png", crop=(int(1120 * k), int(400 * k), int(1590 * k), int(1075 * k)), do_trim=True)
pix = doc[1].get_pixmap(dpi=160)
pix.save(str(tmp))
k = 160 / 110
put(tmp, "v7_explode.png", crop=(int(420 * k), int(270 * k), int(900 * k), int(1050 * k)), do_trim=True)
tmp.unlink()

# 7 кВ: КСВН итога в стиле презентации
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
plt.rcParams.update({"font.family": "Arial", "font.size": 13})
z = np.load(W / "viv7kv/runs/N200P2_8ba9c5d3/res.npz")
f, s = z["f"], np.abs(z["s50"])
v = (1 + s) / (1 - np.minimum(s, .999))
fig, ax = plt.subplots(figsize=(7.2, 3.3), dpi=200)
ax.axvspan(0.5, 5.0, color="#EAF3F4")
ax.plot(f, v, color="#1B7F86", lw=2.2)
ax.axhline(2, color="#C9783A", lw=1.2, ls="--")
b = (f >= .5) & (f <= 5)
ax.annotate("макс. %.2f" % v[b].max(), (f[b][np.argmax(v[b])], v[b].max()), xytext=(1.6, 2.35),
            arrowprops=dict(arrowstyle="->", color="#4A5A63"), color="#1A2328")
ax.set_xlim(0.3, 5.3)
ax.set_ylim(1, 3)
ax.set_xlabel("Частота, ГГц")
ax.set_ylabel("КСВН")
ax.grid(alpha=.3)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig(IMG / "v7_vswr.png")
print("v7_vswr.png")
