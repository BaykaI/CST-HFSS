# -*- coding: utf-8 -*-
"""Папка C:\\WORK\\diel\\Изготовление: раскладка деталей стенда 16x8 v5.1 по способу изготовления.
Запускать после plastic5.py (печатные детали, вал, сборка) и drawings5.py (чертежи ЕСКД в mech\\stand5\\drawings_v51)."""
import shutil
from pathlib import Path

import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT = Path(r"C:\WORK\diel\Изготовление")
DRW = Path(r"C:\WORK\diel\cst\mech\stand5\drawings_v51")
PKG = Path(r"C:\WORK\diel\package_stand_v5")


def render(step, png, title, elev=25, azim=-60, color="#5b8fd6", yup=True):
    shp = cq.importers.importStep(str(step))
    tris = []
    for s in shp.solids().vals():
        v, f = s.tessellate(0.05, 0.3)
        V = np.array([(p.x, -p.z, p.y) if yup else (p.x, p.y, p.z) for p in v])
        tris += [V[list(t)] for t in f]
    T = np.array(tris)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    e, a = np.radians(elev), np.radians(azim)
    light = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    sh = 0.35 + 0.65 * np.abs(n @ light)
    base = np.array(matplotlib.colors.to_rgb(color))
    fig = plt.figure(figsize=(4.2, 3.4), dpi=130)
    ax = fig.add_subplot(111, projection="3d")
    ax.add_collection3d(Poly3DCollection(T, facecolors=base[None, :] * sh[:, None], edgecolor="none"))
    mn, mx = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    c, r = (mn + mx) / 2, (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r)
    ax.set_ylim(c[1] - r, c[1] + r)
    ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev, azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=9)
    fig.savefig(png, bbox_inches="tight")
    plt.close(fig)


def cp(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for f in ([src] if isinstance(src, Path) else src):
        shutil.copy2(f, dst / f.name)


def drw(prefix):
    return [f for f in DRW.iterdir() if f.name.startswith(prefix)]


def main():
    # ---- печать металл: порты
    m = OUT / "Печать_металл"
    for n, pre, stp, stl in (("Порт_1", "02_", "02_Порт1_неподвижный.stp", "Порт1_неподвижный.stl"),
                             ("Порт_2", "03_", "05_Порт2_подвижный.stp", "Порт2_подвижный.stl")):
        cp(drw(pre), m / n)
        cp(PKG / "01_STEP" / stp, m / n)
        cp(PKG / "02_STL_мм" / stl, m / n)
    # ---- фрезер (+ ЭЭО): пластины, вставка зуба
    f = OUT / "Фрезер"
    cp(drw("01_"), f / "Пластины_держатель_линия_отражающая")
    for stp in ("03_Вставка_пластина_15мм.stp", "03a_Вставка_Line2_21.7мм.stp", "03b_Вставка_Reflect_15мм.stp"):
        cp(PKG / "01_STEP" / stp, f / "Пластины_держатель_линия_отражающая")
    tooth = cq.importers.importStep(str(PKG / "01_STEP" / "05_Порт2_подвижный.stp")).solids().vals()
    tooth = min(tooth, key=lambda s: s.Volume())
    (f / "Вставка_зуба").mkdir(parents=True, exist_ok=True)
    cq.exporters.export(cq.Workplane().add(tooth), str(f / "Вставка_зуба" / "Вставка_зуба_стальная.step"))
    bb = tooth.BoundingBox()
    (f / "Вставка_зуба" / "размеры.txt").write_text(
        "Вставка зуба порта 2: брусок %.1f × %.1f × %.1f мм, сталь 45 или 40Х, закалка 45…50 HRC, все грани Ra 1,6;\n"
        "вклеивается в гнездо зуба порта 2 (МГТУ.468561.174, п. 5 ТТ). Рабочая грань - со стороны кулачка.\n"
        % (bb.xlen, bb.ylen, bb.zlen), encoding="utf-8")
    # ---- токарка: направляющие, втулки, вал
    t = OUT / "Токарка"
    cp(drw("06_"), t / "Направляющая_2шт")
    cp(PKG / "01_STEP" / "07_Направляющая_D12.stp", t / "Направляющая_2шт")
    cp(drw("07_"), t / "Втулка_бронзовая_2шт")
    cp(PKG / "01_STEP" / "06_Втулки_бронзовые.stp", t / "Втулка_бронзовая_2шт")
    cp(drw("08_"), t / "Вал_с_кулачком")
    # ---- печать пластик: чертежи ЕСКД основания и стойки + превью всех
    p = OUT / "Печать_пластик"
    cp(drw("05_"), p / "Основание")
    cp(drw("04_"), p / "Задняя_стойка")
    for d in sorted(x for x in p.iterdir() if x.is_dir()):
        for stp in sorted(d.glob("*.step")):
            render(stp, d / (stp.stem + "_вид.png"), stp.stem.replace("_", " "), yup=d.name not in ("Корпус_блока_управления", "Оснастка"))
    render(OUT / "Сборка" / "Стенд_16x8_v5.1_сборка.step", OUT / "Сборка" / "Сборка_вид.png", "Стенд 16×8 v5.1",
           elev=28, azim=-125, color="#9aa7b4")
    print("ok")


if __name__ == "__main__":
    main()
