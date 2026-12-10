# -*- coding: utf-8 -*-
"""Линии гекса-сетки расчётов временной области у кольцевых зазоров 0,3 мм (диагностика).

  python -B hexlines.py тег [тег ...]

Копия проекта runs/<тег> (вместе с результатами, там лежит готовая сетка) в fdcheck/_hex/<тег>/, открытие своим
экземпляром CST, выгрузка линий сетки по x, y, z (Mesh.GetNx/GetXPos...). Если сетки в копии нет, она строится
(Mesh.Update, мешер ограничен 4 потоками). Итог: fdcheck/_hex/<тег>/lines.json и сводка по зазорам.
Оригинал только читается.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdcheck as fc  # noqa: E402

HEX = fc.FD / "_hex"
ZT = 0.6          # верх платы на грани (z_top)


def gaps(meta):
    """Кольцевые зазоры по параметрам: (имя, центр x, y, r внутр., r наруж., z меди)."""
    P = meta["params"]
    g = P["_geo"]
    out = [("ввод (островок в слое диска)", 0.0, 0.0, g["r_i"], g["r_i"] + g["s_f"], ZT + P["_lv"]["hd"])]
    for (x, y) in g["jpos"]:
        out.append(("перемычка (%g, %g) в слое шляпы" % (x, y), x, y, g["r_jr"], g["r_jr"] + g["jwin"],
                    ZT + P["_lv"]["h_hat"]))
    return out


def count(lines, a, b):
    return int(np.sum((lines > a + 1e-6) & (lines < b - 1e-6)))


def cell_at(lines, x):
    i = np.searchsorted(lines, x)
    if i <= 0 or i >= len(lines):
        return None
    return float(lines[i] - lines[i - 1])


def run(tag, de):
    src_cst = fc.RUNS / tag / (tag + ".cst")
    meta = json.load(open(fc.RUNS / tag / "metrics.json", encoding="utf-8"))
    st0 = fc.stamp(src_cst)
    dst = HEX / tag
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    shutil.copy2(src_cst, dst / src_cst.name)
    shutil.copytree(fc.RUNS / tag / tag, dst / tag)
    for lok in dst.rglob("*.lok"):
        lok.unlink()
    prj = de.open_project(str(dst / src_cst.name))
    try:
        f = dst / "_lines.txt"
        code = ('  On Error Resume Next\n  Mesh.SetParallelMesherMode "Hex", "user-defined"\n'
                '  Mesh.SetMaxParallelMesherThreads "Hex", 4\n  On Error GoTo 0\n'
                '  Dim nx As Long, ny As Long, nz As Long, i As Long, h As Integer\n'
                '  nx = Mesh.GetNx\n  If nx < 2 Then\n    Mesh.Update\n    nx = Mesh.GetNx\n  End If\n'
                '  ny = Mesh.GetNy\n  nz = Mesh.GetNz\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  Print #h, "N " & nx & " " & ny & " " & nz & " " & Mesh.GetNumberOfMeshCells\n'
                '  For i = 0 To nx - 1\n    Print #h, "x " & Mesh.GetXPos(i)\n  Next i\n'
                '  For i = 0 To ny - 1\n    Print #h, "y " & Mesh.GetYPos(i * nx)\n  Next i\n'
                '  For i = 0 To nz - 1\n    Print #h, "z " & Mesh.GetZPos(i * nx * ny)\n  Next i\n'
                '  Close #h' % f)
        fc.vba(prj, code, 3600)
        L = [x.split() for x in f.read_text(errors="replace").splitlines() if x.strip()]
        N = [int(v) for v in L[0][1:]]
        xs = np.array(sorted(float(v[1].replace(",", ".")) for v in L if v[0] == "x"))
        ys = np.array(sorted(float(v[1].replace(",", ".")) for v in L if v[0] == "y"))
        zs = np.array(sorted(float(v[1].replace(",", ".")) for v in L if v[0] == "z"))
    finally:
        try:
            prj.close()
        except Exception:
            pass
    res = dict(tag=tag, N=N, orig_unchanged=fc.stamp(src_cst) == st0, gaps=[])
    for nm, xc, yc, r1, r2, zc in gaps(meta):
        d = r2 - r1
        c45 = np.cos(np.pi / 4)
        g = dict(name=nm, r=[r1, r2], width=round(d, 3),
                 # линии сетки внутри зазора на осях (по x через центр по y = yc, по y через центр)
                 x_in_gap=[count(xs, xc - r2, xc - r1), count(xs, xc + r1, xc + r2)],
                 y_in_gap=[count(ys, yc - r2, yc - r1), count(ys, yc + r1, yc + r2)],
                 # ширина ячейки в середине зазора по оси x (на луче вдоль x) и по 45°
                 cell_x_mid=cell_at(xs, xc + 0.5 * (r1 + r2)), cell_y_mid=cell_at(ys, yc + 0.5 * (r1 + r2)),
                 diag_x_in_gap=count(xs, xc + r1 * c45, xc + r2 * c45),
                 diag_y_in_gap=count(ys, yc + r1 * c45, yc + r2 * c45),
                 cell_x_diag=cell_at(xs, xc + 0.5 * (r1 + r2) * c45),
                 cell_y_diag=cell_at(ys, yc + 0.5 * (r1 + r2) * c45),
                 z_cells_near=[round(float(v), 4) for v in zs[(zs > zc - 0.6) & (zs < zc + 0.6)]])
        res["gaps"].append(g)
    np.savez(dst / "lines.npz", x=xs, y=ys, z=zs)
    (dst / "lines.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(dst / tag / "Result", ignore_errors=True)       # копия результатов больше не нужна
    return res


def main():
    HEX.mkdir(parents=True, exist_ok=True)
    fc.below_normal()
    de, pid = fc.start_de()
    fc.below_normal(pid)
    try:
        for tag in sys.argv[1:]:
            r = run(tag, de)
            print("==== %s: Nx Ny Nz ячеек %s, оригинал не изменён %s" % (tag, r["N"], r["orig_unchanged"]))
            for g in r["gaps"]:
                print("  %s, зазор %s: линий x в зазоре %s, y %s; ячейка по оси %s / %s; по 45° линий x %d y %d, "
                      "ячейка %s / %s" % (g["name"], g["width"], g["x_in_gap"], g["y_in_gap"],
                                          g["cell_x_mid"], g["cell_y_mid"], g["diag_x_in_gap"], g["diag_y_in_gap"],
                                          g["cell_x_diag"], g["cell_y_diag"]))
                print("    z у слоя меди: %s" % g["z_cells_near"])
    finally:
        try:
            de.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
