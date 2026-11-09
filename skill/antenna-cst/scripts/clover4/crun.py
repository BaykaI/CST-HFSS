"""Прогон модели клевера: параметры -> расчёт -> КСВН, осевое отношение и RHCP в зените (Python 3.9, без numpy)."""
import sys, os, math, time, json, cmath
sys.path.append(__import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from clover import *

S11 = r"1D Results\S-Parameters\S1,1"


def vba_eval(prj, body, outfile):
    code = ("Sub Main\nDim res As String\n" + body +
            f'\nOpen "{outfile}" For Output As #1\nPrint #1, res\nClose #1\nEnd Sub')
    prj.model3d._execute_vba_code(code, timeout=None)
    with open(outfile) as f:
        return f.read().strip()


def open_prj(path, de=None):
    for pid in cst.interface.running_design_environments():
        d = cst.interface.DesignEnvironment.connect(pid)
        for p in d.list_open_projects():
            if os.path.normcase(p) == os.path.normcase(path):
                return d, d.get_open_project(p)
    lok = os.path.splitext(path)[0] + ".lok"
    if os.path.exists(lok):
        os.remove(lok)
    de = de or cst.interface.DesignEnvironment.new()
    de.set_quiet_mode(True)
    return de, de.open_project(path)


def set_params(prj, P):
    if "Lx" in P:
        fix_dcab(P)
    m = prj.model3d
    body = "\n".join(f'StoreParameter "{k}", "{float(v):.6f}"' for k, v in P.items())
    m._execute_vba_code("Sub Main\n" + body + "\nRebuildOnParametricChange False, True\nEnd Sub", timeout=None)


def tree_items(path):
    pf = cst.results.ProjectFile(path, allow_interactive=True)
    return pf.get_3d().get_tree_items()


def _run_for(m3, treepath, P):
    ids = m3.get_run_ids(treepath)
    for r in sorted(ids, reverse=True):
        pc = m3.get_parameter_combination(r)
        if all(abs(float(pc[k]) - float(v)) < 1e-5 for k, v in P.items() if k in pc):
            return r
    raise RuntimeError("нет прогона с такими параметрами: " + treepath)


def read(path, treepath, P):
    pf = cst.results.ProjectFile(path, allow_interactive=True)
    m3 = pf.get_3d()
    rid = _run_for(m3, treepath, P)
    it = m3.get_result_item(treepath, run_id=rid)
    return list(it.get_xdata()), [complex(v) for v in it.get_ydata()]


def probe_paths(items):
    th = [t for t in items if "Probes" in t and "Farfield" in t and "Theta" in t]
    ph = [t for t in items if "Probes" in t and "Farfield" in t and "Phi" in t]
    return th, ph


def metrics(k, f, s11, fe=None, eth=None, eph=None):
    """КСВН и (если есть) круговые компоненты в зените. E_R = (Eth + j Eph)/sqrt2 при e^{jwt}, phi=0."""
    a = ANT[k]
    vs = [(1 + abs(s)) / (1 - abs(s)) if abs(s) < 0.999 else 999.0 for s in s11]
    inb = [v for ff, v in zip(f, vs) if a["f1"] - 1e-9 <= ff <= a["f2"] + 1e-9]
    out = {"vswr_max": max(inb), "vswr_mean": sum(inb) / len(inb)}
    # минимумы КСВН (локальные) в расчётном диапазоне
    mins = [(f[i], vs[i]) for i in range(1, len(vs) - 1) if vs[i] <= vs[i - 1] and vs[i] <= vs[i + 1]]
    out["minima"] = [(round(x, 4), round(v, 3)) for x, v in mins if v < 2.0]
    if fe is not None:
        ar, er, el = [], [], []
        for ff, t, p in zip(fe, eth, eph):
            R = (t + 1j * p) / math.sqrt(2)
            L = (t - 1j * p) / math.sqrt(2)
            r_, l_ = abs(R), abs(L)
            arr = (r_ + l_) / max(abs(r_ - l_), 1e-30)
            ar.append(20 * math.log10(min(arr, 1e6)))
            er.append(r_)
            el.append(l_)
        inb_ar = [x for ff, x in zip(fe, ar) if a["f1"] <= ff <= a["f2"]]
        out["ar_max"] = max(inb_ar)
        out["ar_mean"] = sum(inb_ar) / len(inb_ar)
        out["rhcp_dominant"] = sum(1 for ff, r_, l_ in zip(fe, er, el) if a["f1"] <= ff <= a["f2"] and r_ > l_) / max(1, len(inb_ar))
        out["_ar"] = ar
    out["_vs"] = vs
    out["_f"] = f
    a_ = ANT[k]; B = a_["f2"] - a_["f1"]
    win = [(ff, v) for ff, v in zip(f, vs) if a_["f1"] - 0.7 * B <= ff <= a_["f2"] + 0.7 * B]
    gm = min(win, key=lambda q: q[1])
    out["gmin"] = (round(gm[0], 4), round(gm[1], 3))
    return out


def solve(prj):
    t0 = time.time()
    prj.model3d.run_solver()
    return time.time() - t0


if __name__ == "__main__":
    k = int(sys.argv[1])
    path = os.path.join(ROOT, f"clover_A{k}.cst")
    de, prj = open_prj(path)
    P = base_params(k)
    if len(sys.argv) > 2:
        P.update(json.loads(sys.argv[2]))
    set_params(prj, P)
    dt = solve(prj)
    prj.save()
    print(f"расчёт {dt:.0f} с", flush=True)
    items = tree_items(path)
    for t in items:
        if "1D Results" in t and ("Probe" in t or "S-Param" in t or "Balance" in t or "Energy" in t):
            print(t)
