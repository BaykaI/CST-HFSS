"""Решётка 2x2 на плате 200x200 (кабели вдоль лепестков X-, оси расчёта повёрнуты на 45°) — расчёт ПО ПОЛОСАМ:
для каждой антенны k своя модель всей платы (array4.build emb=k): её полоса, сетка msw, возбуждён только её порт,
остальные нагружены на 50 Ом. Из модели k: S_kk, S_jk (развязки в полосе k), зонд в зените (КЭ), ДН RHCP/LHCP на F0.
usage: python array_emb_run.py A1=n2_A1.json ... [msw=30] [only=1,2,3,4] [tag=emb]
-> final/array_<tag>.json"""
import sys, os, json, time, math
sys.path.insert(0, os.environ.get("CLOVER4_ROOT", os.path.dirname(os.path.abspath(__file__))))
from crun import *
import array4

opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
files = {int(a[1]): v for a, v in opts.items() if a in ("A1", "A2", "A3", "A4")}
array4.FILES.update(files)
msw = float(opts.get("msw", 30))
only = [int(x) for x in opts.get("only", "1,2,3,4").split(",")]
tag = opts.get("tag", "emb")
if opts.get("gpu", "0") == "1":   # видеокарта: на большой модели А4 в 7 раз быстрее
    os.environ["CST_HWACC_ALLOW_UNVERIFIED_HARDWARE"] = "1"
    array4.GPU[0] = True
F0 = {1: 1.225, 2: 1.58, 3: 2.4, 4: 5.1}
out_json = os.path.join(ROOT, "final", f"array_{tag}.json")
os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
res = json.load(open(out_json)) if os.path.exists(out_json) else {}
res["files"] = {str(k): v for k, v in array4.FILES.items()}
res["msw"] = msw


def cuts(prj, ff, tmp):
    out = {}
    for phi in (0, 45, 90, 135):
        body = f'''
Dim v As Variant, w As Variant, i As Long, th As Double
SelectTreeItem "Farfields\\{ff}"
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
FarfieldPlot.CalculateList "{ff}"
v = FarfieldPlot.GetList("Spherical circular right abs")
w = FarfieldPlot.GetList("Spherical circular left abs")
res = ""
For i = LBound(v) To UBound(v)
  res = res & CStr(v(i)) & " " & CStr(w(i)) & ";"
Next i'''
        r = vba_eval(prj, body, tmp)
        out[str(phi)] = [[float(x.replace(",", ".")) for x in q.split()] for q in r.split(";") if q.strip()]
    return out


for k in only:
    array4.MSW[k] = msw
    path = os.path.join(ROOT, f"clover_arr_{tag}_{k}.cst")
    de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
    prj = array4.build(de, emb=k, path=path)
    t0 = time.time()
    print(f"А{k}: старт решателя {time.strftime('%H:%M:%S')}", flush=True)
    prj.model3d.run_solver()
    prj.save()
    dt = time.time() - t0
    pf = cst.results.ProjectFile(path, allow_interactive=True)
    m3 = pf.get_3d()
    r = {"t": dt, "S": {}}
    for j in range(1, 5):
        it = m3.get_result_item(f"1D Results\\S-Parameters\\S{j},{k}")
        r["S"][str(j)] = [list(it.get_xdata()), [[complex(v).real, complex(v).imag] for v in it.get_ydata()]]
    items = m3.get_tree_items()
    th = [t for t in items if "Probes" in t and "Farfield" in t and "(Theta)" in t]
    ph = [t for t in items if "Probes" in t and "Farfield" in t and "(Phi)" in t]
    if th and ph:
        a = m3.get_result_item(th[0]); b = m3.get_result_item(ph[0])
        r["probe"] = [list(a.get_xdata()), [[complex(v).real, complex(v).imag] for v in a.get_ydata()],
                      [[complex(v).real, complex(v).imag] for v in b.get_ydata()]]
    try:
        r["cuts"] = cuts(prj, f"ff_{F0[k]:g} [{k}]", os.path.join(ROOT, f"ffcut_{tag}.txt"))
    except Exception as e:
        print("ДН не прочитаны:", e, flush=True)
    f, s = r["S"][str(k)]
    vs = [(1 + abs(complex(*z))) / (1 - abs(complex(*z))) for z in s]
    f1, f2 = ANT[k]["f1"], ANT[k]["f2"]
    inb = [v for ff, v in zip(f, vs) if f1 <= ff <= f2]
    iso = {j: max(20 * math.log10(abs(complex(*z)) + 1e-12) for ff, z in zip(*r["S"][str(j)]) if f1 <= ff <= f2)
           for j in range(1, 5) if j != k}
    res[str(k)] = r
    json.dump(res, open(out_json, "w"))
    print(f"А{k}: КСВН в решётке макс {max(inb):.2f}, развязки (худшие в полосе) "
          + ", ".join(f"А{j} {v:.1f} дБ" for j, v in iso.items()) + f" ({dt:.0f} с)", flush=True)
    try:
        prj.close(); de.close()
    except Exception:
        pass
print("ГОТОВО", flush=True)
