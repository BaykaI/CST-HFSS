# -*- coding: utf-8 -*-
"""t143 (тройник 14,3 ГГц v3): один свой экземпляр CST, тихий режим.
 1) макрос .bas для CST 2024 из истории итогового проекта (m40_L10);
 2) эталон: копия итоговой модели (Lg = 10) -> объём/габарит полости, число тел/портов; картинка модели;
 3) полость при Lg = 0, перенос в угол куба -> STEP «воздуха», объём; картинка полости;
 4) металлический куб (копия step143/tee143_metal) -> STL (в мм после пересчёта), объём, габарит; картинка куба;
 5) .bas в пустом проекте -> сравнение с эталоном.
Исходные папки C:\\WORK\\tee5 только читаются (всё копируется в C:\\WORK\\tees_pkg\\t143\\cst)."""
import atexit
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import cst.interface as ci

sys.path.insert(0, r"C:\WORK\rod143")
import pkglib as pl
from stlio import read_stl, write_stl_mm

W = Path(r"C:\WORK\tees_pkg\t143\cst")
EXP = Path(r"C:\WORK\tees_pkg\t143\export")
W.mkdir(parents=True, exist_ok=True)
EXP.mkdir(parents=True, exist_ok=True)
FINAL = Path(r"C:\WORK\tee5\final143c\m40_L10.cst")          # итог v3 с результатами сетки 40
METAL = Path(r"C:\WORK\tee5\step143\tee143_metal.cst")       # куб с полостью (из него сделан STEP)
NAME = "Тройник_14.3ГГц_куб35"

UNUSED = {"xV4", "yV4", "zV4", "yd", "td", "wd"}             # в истории не используются


def copy_prj(src, dst):
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(src, dst)
    shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))


# ---------------------------------------------------------------- 1) .bas
P = json.load(open(FINAL.with_suffix("") / "Model" / "Parameters.json", encoding="utf-8"))["parameters"]
pars = [(p["name"], p["expr"]) for p in P if p["name"] not in UNUSED]
BAS = W / (NAME + "_CST2024.bas")
n_items = pl.make_bas(FINAL.with_suffix(""), BAS, pars,
                      ["Double waveguide tee 16x8, 14.3 GHz (13.9-14.7 GHz), cube 35 mm, final version v3",
                       "Model = air (vacuum body 'Vac:Core') inside PEC background; metal posts/block/step are subtracted from air.",
                       "Ports 1..4 (H, E, side -z, side +z) are Lg = 10 mm beyond cube faces (16x8 waveguide stubs).",
                       "Run in CST 2024: File -> New -> MW&RF&Optical (empty MWS project), Macros -> Run -> this file;",
                       "then Simulation -> Mesh: Hexahedral, 20..40 cells per wavelength; start Time Domain solver."])
# сетка в историю (как в итоговом расчёте, но 20 шагов — достаточно, 40 — контрольный)
txt = BAS.read_text(encoding="cp1251")
mesh = ['  s = ""'] + ['  s = s & %s & vbLf' % pl.q(x) for x in
                       ('With MeshSettings', '.SetMeshType "Hex"', '.Set "StepsPerWaveNear", "20"',
                        '.Set "StepsPerWaveFar", "20"', 'End With')] + ['  AddToHistory "mesh hex 20 cells per wavelength", s']
txt = txt.replace("  Plot.ZoomToStructure", "\r\n".join(mesh) + "\r\n  Plot.ZoomToStructure")
BAS.write_text(txt, encoding="cp1251")
print("bas: пунктов истории %d + сетка, параметров %d" % (n_items, len(pars)))

# ---------------------------------------------------------------- CST
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
atexit.register(lambda: de.close())
res = {}


def V(prj, code, t=900):
    return prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


INFO = '''  Dim h As Integer, i As Long, n As String
  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
  h = FreeFile
  Open "%s" For Output As #h
  Print #h, "nshapes=" & Solid.GetNumberOfShapes
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape n, x0, x1, y0, y1, z0, z1
    Print #h, "shape=" & n & ";" & Solid.GetMaterialNameForShape(n) & ";" & Solid.GetVolume(n) & ";" & x0 & ";" & x1 & ";" & y0 & ";" & y1 & ";" & z0 & ";" & z1
  Next i
  Print #h, "nparams=" & GetNumberOfParameters
  Dim k As Long
  Dim s As String
  k = 0
  Port.StartPortNumberIteration
  For i = 1 To 20
    s = CStr(Port.GetNextPortNumber())
    If s = "" Or s = "-1" Or s = "0" Then Exit For
    k = k + 1
  Next i
  Print #h, "nports=" & k
  Close #h'''


def info(prj, tag):
    fn = W / ("info_%s.txt" % tag)
    V(prj, INFO % fn, 300)
    d = {"shapes": {}}
    for ln in fn.read_text(encoding="cp1251", errors="replace").splitlines():
        k, v = ln.split("=", 1)
        if k == "shape":
            f = v.split(";")
            d["shapes"][f[0]] = dict(mat=f[1], vol=float(f[2].replace(",", ".")),
                                     bb=[float(x.replace(",", ".")) for x in f[3:9]])
        else:
            d[k] = int(v)
    return d


def image(prj, fn, view="Perspective"):
    try:
        V(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n'
               ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100' % (view, fn), 300)
    except Exception as e:
        print("картинка не вышла:", fn, repr(e)[:200])


# 2) эталон (Lg = 10) и картинка
ref = W / "ref.cst"
copy_prj(FINAL, ref)
prj = de.open_project(str(ref))
res["ref"] = info(prj, "ref")
image(prj, EXP / "model_ports.png")
# 3) полость Lg = 0 -> угол куба -> STEP воздуха
V(prj, '  StoreParameter "Lg", "0"\n  RebuildOnParametricChange False, False')
prj.model3d.add_to_history("air to cube corner", '''With Transform
.Reset
.Name "Vac:Core"
.Vector "-(a/2-cube/2)", "-(b/2-cube/2)", "cube/2"
.UsePickedPoints "False"
.InvertPickedPoints "False"
.MultipleObjects "False"
.GroupObjects "False"
.Repetitions "1"
.MultipleSelection "False"
.Transform "Shape", "Translate"
End With''')
res["air"] = info(prj, "air")
air_step = EXP / "air.stp"
if air_step.exists():
    air_step.unlink()
V(prj, '  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % air_step, 900)
V(prj, '  With STL\n  .Reset\n  .FileName "%s"\n  .Component "Vac"\n  .Name "Core"\n  .ScaleToUnit True\n  .Write\n  End With'
  % (EXP / "air_raw.stl"), 300)
image(prj, EXP / "model_air.png")
prj.save()
prj.close()

# 4) металлический куб -> STL
met = W / "metal.cst"
copy_prj(METAL, met)
prj = de.open_project(str(met))
res["metal"] = info(prj, "metal")
V(prj, '  With STL\n  .Reset\n  .FileName "%s"\n  .Component "Metal"\n  .Name "Cube"\n  .ScaleToUnit True\n  .Write\n  End With'
  % (EXP / "metal_raw.stl"), 300)
image(prj, EXP / "model_metal.png")
prj.close()

for nm in ("metal", "air"):
    raw = EXP / (nm + "_raw.stl")
    if raw.exists():
        tri = read_stl(raw)
        write_stl_mm(tri.astype(np.float32), EXP / (nm + ".stl"), "STL mm, tee 14.3 GHz cube 35, " + nm)
        # объём по треугольникам (теорема Гаусса)
        vol = float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6)
        res["stl_" + nm] = dict(ntri=len(tri), vol=vol, mn=tri.reshape(-1, 3).min(0).round(4).tolist(),
                                mx=tri.reshape(-1, 3).max(0).round(4).tolist())

# 5) проверка .bas в пустом проекте
try:
    prj = de.new_mws()
    prj.save(str(W / "bascheck.cst"), allow_overwrite=True)
    prj.schematic.execute_vba_code(BAS.read_text(encoding="cp1251"), timeout=1800)
    prj.save()
    res["bas"] = info(prj, "bas")
    prj.close()
except Exception as e:
    res["bas_error"] = repr(e)[:800]

(W / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=1, ensure_ascii=False))
