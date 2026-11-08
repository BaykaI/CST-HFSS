"""Финальный расчёт антенны: проект с мониторами дальнего поля, S11, зонд в зените, сечения ДН RHCP/LHCP,
КПД — всё в одной сессии CST (иначе CalculateList не работает).
usage: python final.py <k> <tag> <params.json>  -> final/<tag>.json + проект clover_A<k>_<tag>.cst"""
import sys, os, json
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from opt import *
import opt as O

k = int(sys.argv[1]); tag = sys.argv[2]
P = base_params(k); P.update(json.load(open(sys.argv[3])))
P.pop("sc_", None)
P = {a: round(float(b), 4) for a, b in P.items()}
os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
path = os.path.join(ROOT, f"clover_A{k}_{tag}.cst")
if os.path.exists(path):
    de, prj = open_prj(path)
else:
    de, prj, path = new_project(k, P, tag="_" + tag, ff=True)
m = evaluate(k, prj, path, P)
prj.save()
a = ANT[k]
f, s = read(path, S11, P)
fe, eth = read(path, O.PROBE_T, P)
_, eph = read(path, O.PROBE_P, P)
res = {"P": P, "m": {x: y for x, y in m.items() if not x.startswith("_")},
       "f": f, "s11": [[z.real, z.imag] for z in s], "fe": fe,
       "eth": [[z.real, z.imag] for z in eth], "eph": [[z.real, z.imag] for z in eph], "cuts": {}, "eff": {}}
for nm in ("Rad. Efficiency", "Tot. Efficiency"):
    try:
        x, y = read(path, "1D Results\\Efficiencies\\" + nm + " [1]", P)
        res["eff"][nm] = [x, [v.real for v in y]]
    except Exception as e:
        print("КПД:", e)
tmp = os.path.join(ROOT, f"ffcut_{tag}.txt")
fc = 0.5 * (a["f1"] + a["f2"])
for fr in (a["f1"], fc, a["f2"]):
    ff = f"{fr:g}"
    for phi in (0, 45, 90, 135):
        body = f'''
Dim v As Variant, w As Variant, i As Long, th As Double
SelectTreeItem "Farfields\\ff_{ff} [1]"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Realized Gain"
FarfieldPlot.SetScaleLinear "False"
For th = -180 To 180 Step 2
  If th < 0 Then
    FarfieldPlot.AddListEvaluationPoint -th, {phi}+180, 0, "spherical", "frequency", "-1"
  Else
    FarfieldPlot.AddListEvaluationPoint th, {phi}, 0, "spherical", "frequency", "-1"
  End If
Next th
FarfieldPlot.CalculateList "ff_{ff} [1]"
v = FarfieldPlot.GetList("Spherical circular right abs")
w = FarfieldPlot.GetList("Spherical circular left abs")
res = ""
For i = LBound(v) To UBound(v)
  res = res & CStr(v(i)) & " " & CStr(w(i)) & ";"
Next i'''
        r = vba_eval(prj, body, tmp)
        res["cuts"][f"{ff}_{phi}"] = [[float(x.replace(",", ".")) for x in q.split()] for q in r.split(";") if q.strip()]
json.dump(res, open(os.path.join(ROOT, "final", tag + ".json"), "w"))
print("ГОТОВО", tag, res["m"], flush=True)
for key, vals in res["cuts"].items():
    i0 = len(vals) // 2
    print(key, "RHCP зенит %.2f дБи, LHCP %.2f, назад RHCP %.2f LHCP %.2f" % (vals[i0][0], vals[i0][1], vals[0][0], vals[0][1]))
