# -*- coding: utf-8 -*-
"""Экспорт геометрии изделия из CST 2024 для пакета «в продакшн» (Python 3.9 из Visual Studio).

  python cst_export.py <spec.json> [dump|full]

Работает с КОПИЕЙ проекта (pkg\\work\\<tag>.cst, без Result/ModelCache). Шаги:
  dump : параметры, тела (имя, материал, объём, габарит) -> work\\<tag>\\info.json
  full : + корпус (если задан в spec: металлический брусок минус полость канала, объединение с PEC-вставками),
         раскладка тел по компонентам-группам (metal / ferrite / dielectric / ...), STEP всего и каждой группы,
         STL каждой группы, снимки модели (перспектива, сбоку, сверху, разрез)
Имена файлов внутри CST — латиница; русские имена даёт make_pkg.py."""
import json
import os
import shutil
import sys
import time

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
WORK = os.path.join(ROOT, "pkg", "work")

spec = json.load(open(sys.argv[1], encoding="utf-8"))
mode = sys.argv[2] if len(sys.argv) > 2 else "full"
tag = spec["tag"]
SRC = os.path.join(ROOT, spec["src"])
DST = os.path.join(WORK, tag + ".cst")
OUT = os.path.join(WORK, tag + "_exp")
os.makedirs(OUT, exist_ok=True)

for p in (DST, DST[:-4]):
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
    elif os.path.exists(p):
        os.unlink(p)
shutil.copy2(SRC, DST)
shutil.copytree(SRC[:-4], DST[:-4], ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(DST)
TMP = os.path.join(OUT, "_vba_out.txt")


def V(code, t=1800):
    prj.model3d._execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


def E(body):
    """VBA с переменной res -> строка."""
    if os.path.exists(TMP):
        os.unlink(TMP)
    V("  Dim res As String\n" + body + '\n  Dim hh As Integer\n  hh = FreeFile\n  Open "%s" For Output As #hh\n'
      '  Print #hh, res\n  Close #hh' % TMP)
    return open(TMP, encoding="cp1251", errors="replace").read().strip()


def num(s):
    return float(s.replace(",", "."))


def shapes():
    raw = E('''  Dim i As Long, nm As String, x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
  res = ""
  For i = 0 To Solid.GetNumberOfShapes - 1
    nm = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape nm, x0, x1, y0, y1, z0, z1
    res = res & nm & "|" & Solid.GetMaterialNameForShape(nm) & "|" & CStr(Solid.GetVolume(nm)) & "|" & _
      CStr(x0) & ";" & CStr(x1) & ";" & CStr(y0) & ";" & CStr(y1) & ";" & CStr(z0) & ";" & CStr(z1) & vbLf
  Next i''')
    out = []
    for ln in raw.splitlines():
        if "|" not in ln:
            continue
        nm, mat, vol, bb = ln.split("|")
        out.append({"name": nm, "mat": mat, "vol": num(vol), "bbox": [num(x) for x in bb.split(";")]})
    return out


params = {}
raw = E('''  Dim i As Long
  res = ""
  For i = 0 To GetNumberOfParameters - 1
    res = res & GetParameterName(i) & "|" & GetParameterSValue(i) & "|" & CStr(GetParameterNValue(i)) & vbLf
  Next i''')
for ln in raw.splitlines():
    if ln.count("|") == 2:
        k, sv, nv = ln.split("|")
        params[k] = {"expr": sv, "val": num(nv)}
for k, v in spec.get("set", {}).items():                       # напр. Lin = 0 (убрать подводящие отрезки)
    V('  StoreParameter "%s", "%s"' % (k, v))
if spec.get("set"):
    V("  RebuildOnParametricChange False, False", 3600)
info = {"params": params, "shapes_model": shapes()}
json.dump(info, open(os.path.join(OUT, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("params", len(params), "shapes", len(info["shapes_model"]), flush=True)
if mode == "dump":
    prj.close()
    de.close()
    sys.exit(0)

# ---------------- корпус: брусок минус полость, + все PEC-тела
H = spec.get("housing")
if H:
    prj.model3d.add_to_history("pkg housing", '''Component.New "metal"
With Brick
.Reset
.Name "housing"
.Component "metal"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "%s", "%s"
.Zrange "%s", "%s"
.Create
End With
With Brick
.Reset
.Name "cavity"
.Component "metal"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "%s", "%s"
.Zrange "%s", "%s"
.Create
End With
Solid.Subtract "metal:housing", "metal:cavity"''' % tuple(H["outer"] + H["cavity"]))
    pec = [s["name"] for s in shapes() if s["mat"] == "PEC" and s["name"] != "metal:housing"]
    if H.get("merge_pec", True) and pec:
        prj.model3d.add_to_history("pkg merge metal", "\n".join('Solid.Add "metal:housing", "%s"' % n for n in pec))

# ---------------- доработки конструкции (карманы, разъём, скобы, катушка) - вне СВЧ-модели
for i, code in enumerate(spec.get("post", [])):
    prj.model3d.add_to_history("pkg post %d" % i, code)

# ---------------- группы по материалам
G = spec["groups"]          # {"metal": ["PEC"], "ferrite": ["fer"], ...} - префиксы имён материалов
def grp(mat):
    for g, pref in G.items():
        if any(mat == p or mat.startswith(p) for p in pref):
            return g
    return "other"


sh = shapes()
have = {x["name"].split(":")[0] for x in sh}
need = {grp(x["mat"]) for x in sh}
code = ["Component.New \"%s\"" % g for g in sorted(need - have)]
for s in sh:
    g = grp(s["mat"])
    if s["name"].split(":")[0] != g:
        code.append('Solid.ChangeComponent "%s", "%s"' % (s["name"], g))
prj.model3d.add_to_history("pkg groups", "\n".join(code))
sh = shapes()
info["shapes"] = sh
info["groups"] = {}
for s in sh:
    g = s["name"].split(":")[0]
    d = info["groups"].setdefault(g, {"n": 0, "vol": 0.0, "bbox": [1e9, -1e9, 1e9, -1e9, 1e9, -1e9], "mats": []})
    d["n"] += 1
    d["vol"] += s["vol"]
    for i in range(6):
        d["bbox"][i] = min(d["bbox"][i], s["bbox"][i]) if i % 2 == 0 else max(d["bbox"][i], s["bbox"][i])
    if s["mat"] not in d["mats"]:
        d["mats"].append(s["mat"])
json.dump(info, open(os.path.join(OUT, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- STEP / STL
def step_all(fn):
    if os.path.exists(fn):
        os.unlink(fn)
    V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % fn, 1800)


step_all(os.path.join(OUT, "assembly.stp"))
for g in info["groups"]:
    fn = os.path.join(OUT, "%s.stp" % g)
    if os.path.exists(fn):
        os.unlink(fn)
    V('  SelectTreeItem "Components\\%s"\n  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteSelectedSolids\n  End With'
      % (g, fn), 1800)
    if spec.get("stl", True):
        for k, s in enumerate(x for x in sh if x["name"].split(":")[0] == g):
            V('  With STL\n    .Reset\n    .FileName "%s"\n    .Name "%s"\n    .Component "%s"\n    .ExportFileUnits "mm"\n'
              '    .Write\n  End With' % (os.path.join(OUT, "%s_%02d.stl" % (g, k)), s["name"].split(":", 1)[1], g), 900)

# ---------------- снимки
views = spec.get("views", [["persp", "Perspective", [], ""], ["side", "Left", [], ""], ["top", "Top", [], ""]])
for nm, v, rot, cut in views:
    f = os.path.join(OUT, "img_%s.png" % nm)
    cc = "Plot.ShowCutPlane False\n"
    if cut:
        nrm, ratio = cut.split(":")
        cc = 'Plot.CutPlaneNormal "%s"\nPlot.CutPlaneRatio %s\nPlot.AbovePlaneMode "hide"\nPlot.ShowCutPlane True\n' % (nrm, ratio)
    V('SelectTreeItem "Components"\nPlot.DrawBox False\n' + cc + 'Plot.RestoreView "%s"\n' % v +
      "".join('Plot.Rotate "%s"\n' % r for r in rot) + 'Plot.ZoomToStructure\nPlot.Update\nPlot.ExportImage "%s", 1600, 1000' % f)
prj.save()
prj.close()
de.close()
time.sleep(1)
print("готово", OUT, json.dumps({g: (d["n"], round(d["vol"], 2)) for g, d in info["groups"].items()}, ensure_ascii=False))
