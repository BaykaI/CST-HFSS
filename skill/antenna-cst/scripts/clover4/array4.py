"""Решётка из 4 клеверов на плате 200x200: каждая антенна в своей ячейке 100x100 со своими параметрами (суффикс _k),
своим FR-4 (εr полосы), своей чашей и симметрирующим стержнем; коаксиалы выведены на общую плоскость портов.
Модель параметрическая: X_k, Y_k — центры ячеек. usage: python array4.py build|run"""
import sys, os, re, json, time
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
import clover
from clover import *

PRJ = os.path.join(ROOT, "clover_array4.cst")
FILES = {1: "pcb_best_A1.json", 2: "pcb_best_A2.json", 3: "pcb_A3.json", 4: "pcb_A4.json"}
POS = {1: (-50.0, 50.0), 2: (50.0, -50.0), 3: (50.0, 50.0), 4: (-50.0, -50.0)}   # А1 и А2 по диагонали
F0 = {1: 1.225, 2: 1.58, 3: 2.4, 4: 5.1}
SKIP = {"units", "params", "port", "frequency", "background", "boundary", "probe", "mesh", "solver"}
TOKENS = ["Lx", "Ly", "Wx", "Wy", "rr", "wr", "w0", "wf", "kap", "rot", "hr", "hw", "Lr", "Lb", "trf", "Lc", "rpin",
          "rd", "ro", "rpad", "rtop", "bal", "db", "wfb", "rbal", "abal", "epsr", "tand", "bx", "by", "trs", "pxr",
          "top", "bot", "coax", "refl", "board", "FR4", "PTFE"]
SHARED = {"tsub", "tcu"}
RX = re.compile(r"\b(" + "|".join(TOKENS) + r")\b")


class Rec:
    """подменный проект: собирает блоки истории, которые строит clover.build"""
    def __init__(self):
        self.blocks = []
        self.model3d = self

    def add_to_history(self, name, vba):
        self.blocks.append((name.split(" ", 1)[1], vba))

    def save(self, *a, **k):
        pass


def load_params():
    out = {}
    for k, fn in FILES.items():
        P = base_params(k)
        P.update(json.load(open(os.path.join(ROOT, fn))))
        P.pop("sc_", None)
        out[k] = {a: float(b) for a, b in P.items()}
        # в решётке каждая ячейка — свой кусок платы и экрана 100x100 с центром на антенне (вместе — 200x200)
        out[k].update(Lb=100.0, Lr=100.0, bx=0.0, by=0.0)
    if all(P.get("noref", 0) > 0 for P in out.values()):   # без экрана: кабели одной длины, порты на одной плоскости
        zb = max(P["Lc"] for P in out.values())
        for P in out.values():
            P["Lc"] = zb
        return out, zb
    zb = max(P["hr"] + P["trf"] + P.get("trs", 0) for P in out.values()) + 30.0   # общая плоскость портов
    for k, P in out.items():
        P["Lc"] = round(zb - P["hr"] - P["trf"] - P.get("trs", 0), 4)
    return out, zb


def ant_blocks(k, P):
    r = Rec()
    clover.build(r, k, P, "", ff=False)
    out = []
    for name, vba in r.blocks:
        if name in SKIP or name.startswith("ff "):
            continue
        out.append((f"A{k} {name}", RX.sub(lambda m: m.group(1) + f"_{k}", vba)))
    return out


def build(de, emb=None, path=PRJ, files=None):
    """emb=k: модель для настройки антенны k в решётке (возбуждается только её порт, только её полоса, зонд в зените)"""
    if files:
        FILES.update(files)
    Ps, zb = load_params()
    prj = de.new_mws()
    m = prj.model3d
    n = [0]

    def h(name, vba):
        n[0] += 1
        m.add_to_history(f"{n[0]:03d} {name}", vba)

    h("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    pars = {"tsub": 1.5, "tcu": 0.035, "tsf_e": 0.7}
    for k, P in Ps.items():
        pars[f"X_{k}"], pars[f"Y_{k}"] = POS[k]
        for a, b in P.items():
            if a not in SHARED:
                pars[f"{a}_{k}"] = b
    h("params", "\n".join(f'MakeSureParameterExists "{a}", "{b}"' for a, b in pars.items()))
    for k, P in Ps.items():
        h(f"A{k} wcs", f'WCS.ActivateWCS "local"\nWCS.SetNormal "0", "0", "1"\nWCS.SetOrigin "X_{k}", "Y_{k}", "0"\n'
                        f'WCS.SetUVector "1", "0", "0"')
        for name, vba in ant_blocks(k, P):
            h(name, vba)
        h(f"A{k} wcs off", 'WCS.ActivateWCS "global"')
        nr = P.get("noref", 0) > 0
        zport = f"-Lc_{k}" if nr else f"-hr_{k}-trf_{k}-trs_{k}-Lc_{k}"
        pr = f"pxr_{k}" if nr else "1.6"
        h(f"A{k} port", f'''With Port
.Reset
.PortNumber "{k}"
.Label "A{k}"
.NumberOfModes "1"
.AdjustPolarization "False"
.PolarizationAngle "0.0"
.ReferencePlaneDistance "0"
.TextSize "50"
.Coordinates "Free"
.Orientation "zmin"
.PortOnBound "True"
.ClipPickedPortToBound "False"
.Xrange "X_{k}-{pr}", "X_{k}+{pr}"
.Yrange "Y_{k}-{pr}", "Y_{k}+{pr}"
.Zrange "{zport}", "{zport}"
.Shield "PEC"
.SingleEnded "False"
.Create
End With''')
    fr = (ANT[emb]["fmin"], ANT[emb]["fmax"]) if emb else (0.9, 5.9)
    h("frequency", f'Solver.FrequencyRange "{fr[0]}", "{fr[1]}"')
    h("background", 'With Background\n.Type "Normal"\n.Epsilon "1"\n.Mu "1"\n'
      '.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    h("boundary", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
      '.Ymax "expanded open"\n.Zmin "open"\n.Zmax "expanded open"\n.ApplyInAllDirections "False"\nEnd With')
    for k, f in F0.items():
        if emb and k != emb:
            continue
        h(f"ff A{k}", f'With Monitor\n.Reset\n.Name "ff_{f:g}"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
          f'.Frequency "{f:g}"\n.Create\nEnd With')
    if emb:
        h("probe", '''With Probe
.Reset
.ID 0
.AutoLabel 1
.Field "efarfield"
.Orientation "All"
.SetCoordinateSystemType "spherical"
.SetPosition1 "0"
.SetPosition2 "0"
.SetPosition3 "10000"
.Origin "zero"
.Create
End With''')
    h("mesh", '''With Mesh
.MeshType "PBA"
.SetCreator "High Frequency"
.AutomeshRefineAtPecLines "True", "4"
.UseRatioLimit "True"
.RatioLimit "20"
.LinesPerWavelength "20"
.MinimumStepNumber "10"
.Automesh "True"
End With''')
    h("solver", f'''With Solver
.Method "Hexahedral"
.CalculationType "TD-S"
.StimulationPort "{emb if emb else 'All'}"
.StimulationMode "All"
.SteadyStateLimit "-35"
.MeshAdaption "False"
.AutoNormImpedance "True"
.NormingImpedance "50"
.SParaSymmetry "False"
.StoreTDResultsInCache "False"
.TimeStepStabilityFactor "tsf_e"
End With''')
    prj.save(path, allow_overwrite=True)
    return prj


if __name__ == "__main__":
    de = cst.interface.DesignEnvironment.new()
    de.set_quiet_mode(True)
    prj = build(de)
    print("построено", PRJ, flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        t0 = time.time()
        prj.model3d.run_solver()
        prj.save()
        print(f"расчёт {time.time() - t0:.0f} с", flush=True)
