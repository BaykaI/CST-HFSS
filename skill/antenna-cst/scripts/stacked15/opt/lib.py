# -*- coding: utf-8 -*-
"""Подгонка Stacked Patch под 4,9–5,3 ГГц: КСВН <= 1,5, коэф. эллиптичности на оси >= 0,7 (AR <= 3,1 дБ) на 4,9/5,0/5,1."""
import sys, os, time, json, glob
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import numpy as np
import cst.interface as ci, cst.results as cr
P = r"C:\WORK\stacked15\opt\sp.cst"
BASE = dict(SP_Low=26.67, c_bot=3.1, CP_Top=14.418, c_top=2.2, Y_Smesh=-4.9, Low_Sub_H=1.5, High_Sub_H=1.5)
LOG = r"C:\WORK\stacked15\opt\runs.jsonl"

def open_prj():
    for f in glob.glob(r"C:\WORK\stacked15\opt\**\*.lok", recursive=True): os.remove(f)
    de = ci.DesignEnvironment.new(); prj = de.open_project(P); m = prj.model3d
    if "probe axis" not in m.get_history_list() if hasattr(m, "get_history_list") else True:
        pass
    return de, prj

def add_probe(prj):
    prj.model3d.add_to_history("probe axis",
        'With Probe\n.Reset\n.AutoLabel 1\n.Field "efarfield"\n.SetCoordinateSystemType "Spherical"\n'
        '.SetPosition1 "0"\n.SetPosition2 "0"\n.SetPosition3 "100000"\n.Orientation "All"\n.Origin "zero"\n.Create\nEnd With')
    # мониторы ДН оригинала не нужны при подгонке

def run(prj, p):
    q = dict(BASE); q.update(p)
    code = "Sub Main()\n" + "".join('StoreDoubleParameter "%s", %r\n' % kv for kv in q.items()) + "RebuildOnParametricChange False, False\nEnd Sub\n"
    prj.schematic.execute_vba_code(code, timeout=600)
    t0 = time.time()
    try:
        prj.model3d.run_solver()
    except RuntimeError as e:
        if "Template based post-processing" not in str(e): raise
    dt = time.time() - t0
    prj.save()                                   # иначе cst.results читает прошлый прогон
    r = read(q)
    r.update(params=q, t=dt); open(LOG, "a").write(json.dumps({k: v for k, v in r.items() if k not in ("f", "vswr", "fp", "ar")}) + "\n")
    return r

def read(q=None):
    m3 = cr.ProjectFile(P, allow_interactive=True).get_3d()
    def rid(tp):
        ids = m3.get_run_ids(tp)
        if q:
            ok = [i for i in ids if i > 0 and all(abs(float(m3.get_parameter_combination(i).get(k, 1e9)) - v) < 1e-6 for k, v in q.items())]
            if not ok: raise RuntimeError("нет прогона с параметрами %s" % q)
            return max(ok)
        return max(ids)
    def get(tp):
        it = m3.get_result_item(tp, run_id=rid(tp))
        return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])
    f, s = get("1D Results\S-Parameters\S1,1"); a = abs(s); vswr = (1 + a) / (1 - a)
    base = "1D Results\Probes\E-Farfield\E_Field (Farfield) (Spherical) (0 0 100000)(%s) [1]"
    fp, Et = get(base % "Theta"); _, Ep = get(base % "Phi")
    ER, EL = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
    ar = 20 * np.log10((ER + EL) / np.maximum(abs(ER - EL), 1e-30))
    band = (f >= 4.9) & (f <= 5.3); bp = (fp >= 4.9) & (fp <= 5.1)
    arp = {x: float(np.interp(x, fp, ar)) for x in (4.9, 5.0, 5.1)}
    return dict(f=f, vswr=vswr, fp=fp, ar=ar, vmax=float(vswr[band].max()), armax=float(ar[bp].max()), arp=arp,
                sense="L" if np.interp(5.0, fp, EL) > np.interp(5.0, fp, ER) else "R")

def cost(r):  # 0 = всё выполнено
    return max(0, r["vmax"] - 1.5) * 10 + max(0, r["armax"] - 3.1) + 2 * max(0, max(r["arp"].values()) - 3.1)

def add_feedB(prj):
    prj.model3d.add_to_history("feed lower patch",
        'Solid.Delete "component1:Coax_Pin"\n'
        'With Cylinder\n.Reset\n.Name "Coax_Pin"\n.Component "component1"\n.Material "Copper (annealed)"\n.OuterRadius "R_Coax_Pin"\n'
        '.InnerRadius "0.0"\n.Axis "z"\n.Zrange "Length", "GND_H+Low_Sub_H+SP_H"\n.Xcenter "0"\n.Ycenter "Y_Smesh"\n.Segments "0"\n.Create\nEnd With\n'
        'With Cylinder\n.Reset\n.Name "fillCu"\n.Component "component1"\n.Material "Copper (annealed)"\n.OuterRadius "R_Clear"\n'
        '.InnerRadius "0.0"\n.Axis "z"\n.Zrange "GND_H+Low_Sub_H", "GND_H+Low_Sub_H+SP_H"\n.Xcenter "0"\n.Ycenter "Y_Smesh"\n.Segments "0"\n.Create\nEnd With\n'
        'Solid.Add "component1:S_Patch", "component1:fillCu"\n'
        'With Cylinder\n.Reset\n.Name "fillD"\n.Component "component1"\n.Material "FR-4 High Speed 5GHz Rezonit"\n.OuterRadius "R_Coax_Pin"\n'
        '.InnerRadius "0.0"\n.Axis "z"\n.Zrange "GND_H+Low_Sub_H+SP_H", "GND_H+Low_Sub_H+SP_H+High_Sub_H"\n.Xcenter "0"\n.Ycenter "Y_Smesh"\n.Segments "0"\n.Create\nEnd With\n'
        'Solid.Add "component1:High Substract", "component1:fillD"')

def summ(r):
    f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
    m = (f > 3.5) & (f < 7); i = np.argmin(v[m]); mp = (fp > 3.5) & (fp < 7); j = np.argmin(ar[mp])
    return "КСВН min %.2f на %.2f | AR min %.1f на %.2f | в полосе КСВН≤%.2f AR≤%.1f" % (v[m][i], f[m][i], ar[mp][j], fp[mp][j], r["vmax"], r["armax"])
