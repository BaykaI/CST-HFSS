# -*- coding: utf-8 -*-
"""Обработка полноволнового расчёта решётки (arr.py run): активные коэффициенты отражения портов и ДН.
  arr_post.py tag [f1,f2,...]
1) Активные S по каждому порту (одновременное возбуждение «beam»): ищутся 1D Results\\S-Parameters\\S<n>,beam
   (или похожие имена) -> активный K_стU по портам на частотах, статистика по решётке, по портам A/B отдельно.
2) ДН: в открытом проекте для каждого монитора ff<МГц> - сечения φ = φ0 и φ0 + 90° (θ от -90 до 90 шаг 0,5°),
   E_θ, E_φ комплексные + реализованный КУ (абс.) -> RHCP/LHCP: E_R = (Eθ + jEφ)/√2 (IEEE, e^{jωt}), AR.
Результат: arr/<tag>/post.json, post_*.png."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

ROOT = Path(r"C:\WORK\starlink_mini\cst\arr")
tag = sys.argv[1]
d = ROOT / tag
info = json.load(open(d / "info.json", encoding="utf-8"))
A = info["A"]
LABEL = info.get("label", "beam")
prj_path = d / (tag + ".cst")


def active_s():
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    out = {}
    for tp in m3.get_tree_items():
        if not tp.startswith("1D Results\\S-Parameters\\"):
            continue
        nm = tp.split("\\")[-1]
        try:
            it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
            out[nm] = (np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()]))
        except Exception:
            pass
    return out


def cuts(prj, freqs, ph0):
    th = np.arange(-90, 90.01, 0.5)
    res = {}
    for f in freqs:
        nm = "ff%d" % int(round(f * 1000))
        pts = []
        for ph in (ph0, ph0 + 90):
            for t in th:
                pts.append((t, ph) if t >= 0 else (-t, ph + 180))
        fn = d / ("cut_%s.txt" % nm)
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (a, b, f)
                        for a, b in pts)
        code = ('  Dim it As String\n  it = Resulttree.GetFirstChildName("Farfields")\n'
                '  Do While it <> "" And Not (InStr(it, "%s") > 0 And InStr(it, "%s") > 0)\n'
                '    it = Resulttree.GetNextItemName(it)\n  Loop\n  SelectTreeItem it\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetAxesType "user"\n  FarfieldPlot.Phistart 1, 0, 0\n'
                '  FarfieldPlot.Thetastart 0, 0, 1\n  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, b, c, e, i As Long, h As Integer\n'
                '  a = FarfieldPlot.GetList("Spherical linear theta re")\n  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
                '  c = FarfieldPlot.GetList("Spherical linear phi re")\n  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
                '  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n%s\n  FarfieldPlot.CalculateList ""\n'
                '  Dim g\n  g = FarfieldPlot.GetList("Spherical abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n'
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i) & " " & g(i)\n  Next i\n'
                '  Close #h' % (nm, LABEL, add, add, fn))
        try:
            prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=3600)
        except Exception as ex:  # noqa: BLE001
            print("ДН", nm, "не выгружена:", str(ex)[-700:])
            continue
        L = [x.strip() for x in open(fn, errors="replace")]
        rad = float(L[0].split("=")[1].replace(",", "."))
        tot = float(L[1].split("=")[1].replace(",", "."))
        arr = np.array([[float(v.replace(",", ".")) for v in x.split()] for x in L[2:] if x])
        Et, Ep, G = arr[:, 0] + 1j * arr[:, 1], arr[:, 2] + 1j * arr[:, 3], arr[:, 4]
        ER, EL = (Et + 1j * Ep) / math.sqrt(2), (Et - 1j * Ep) / math.sqrt(2)
        e2 = np.maximum(abs(Et) ** 2 + abs(Ep) ** 2, 1e-30)
        n = len(th)
        res[nm] = dict(f=f, th=th.tolist(), rad=rad, tot=tot,
                       GR=(G * abs(ER) ** 2 / e2).tolist(), GL=(G * abs(EL) ** 2 / e2).tolist(),
                       AR=(20 * np.log10((abs(ER) + abs(EL)) / np.maximum(abs(abs(ER) - abs(EL)), 1e-12))).tolist(), n=n)
    return res


if __name__ == "__main__":
    S = active_s()
    print("S-кривые:", len(S), "пример:", list(S)[:6])
    out = dict(A=A, n=info["n"])
    # активные: имена с меткой возбуждения
    act = {k: v for k, v in S.items() if k.lower().endswith("," + LABEL.lower())}
    fq = [float(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else [str(A["fref"])])]
    stats = {}
    for f0 in fq:
        vals = []
        for k, (f, s) in act.items():
            i = int(np.argmin(abs(f - f0)))
            g = abs(s[i])
            vals.append((1 + g) / (1 - min(g, 0.999)))
        if vals:
            v = np.array(vals)
            stats["%.3f" % f0] = dict(median=float(np.median(v)), p90=float(np.percentile(v, 90)), max=float(v.max()),
                                      share_le2=float((v <= 2).mean()), share_le3=float((v <= 3).mean()))
    out["active_vswr"] = stats
    (d / "post.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(stats, indent=1, ensure_ascii=False))
    if A.get("ff"):
        de = cell.start_de(clean=False)
        prj = de.open_project(str(prj_path))
        try:
            ph0 = A.get("ph0", 0.0)
            C = cuts(prj, A["ff"], ph0)
        finally:
            prj.close()
        out["cuts"] = C
        for nm, c in C.items():
            G = np.array(c["GR"] if A["pol"] == "R" else c["GL"])
            i = int(np.argmax(G))
            c["peak"] = dict(th=c["th"][i % c["n"]], G_dBi=float(10 * np.log10(G.max())), AR_dB=float(c["AR"][i]))
            print(nm, "КУ %s-КП %.2f дБи на θ %.1f°, AR %.1f дБ, КПД %.2f/%.2f" % (
                A["pol"], c["peak"]["G_dBi"], c["peak"]["th"], c["peak"]["AR_dB"], c["rad"], c["tot"]))
        (d / "post.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
