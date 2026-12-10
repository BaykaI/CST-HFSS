# -*- coding: utf-8 -*-
r"""Перенастройка меди FS_c3 под окружение «кольца-гофры + воротник» (серия I) по линейной модели fs_lin.
Производные dZ/dp из fdretune (база FS_n0), опора - FD кандидата C24I_c0 (размеры FS_c3), уточнение Бройдена по
каждому новому кандидату. Только обычная влажность полиамида (сухой/влажный не считаем по указанию заказчика).
  python -B retune.py check                  сборка FS_c3 через fs.make совпадает с P_FS_c3.json
  python -B retune.py opt [--tr 1.5]         подбор по модели (опора + кандидаты из cands.json), печать прогноза
  python -B retune.py enq ТЕГ p8,rd,ri,rj,rp3   поставить проект dry/keep в очередь q24 и записать в cands.json
Кандидаты: c24\cands.json {тег: [p8, r_d, r_i, r_jr, rp3]}, FD в fdcheck\<тег>_fd."""
import copy, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(r"C:\WORK\cube_ant")
for p in (ROOT, ROOT / "c24", ROOT / "fdretune", ROOT / "panel" / "F1", ROOT / "panel" / "S1"):
    sys.path.insert(0, str(p))
import fs, fs_lin
import cubelib as L
from gen_k import XB_ST
from gen_p import XB_PCB
from gen_s import cap as _cap
import gen_v as _gv
import gen_w as _gw
from gen_l import hatpins
import os
ENV = os.environ.get("RT_ENV", "st_r10")

CF = ROOT / "c24" / ("cands_%s.json" % ENV)
P_C3 = [23.994, 28.93, 5.111, 1.779, 15.088, 5.052]
REF = {"st_r10": "C24N_st_r10", "pcb_r10": "C24P_pcb_r10", "cap": "C24S_capD", "cap35": "C24S_capW35D", "c35col": "C24V_c35col", "c35sk": "C24V_c35sk", "c35sk_r10": "C24V_c35sk_r10", "skn": "C24W_skn", "skn_r10": "C24W_skn_r10", "skn62": "C24W_skn62", "c35st": "C24V_sst_c3", "c35sb": "C24V_ssb_c3", "c35sf": "C24V_ssf_c5", "c35sn": "C24W_sfn_c6", "c35sh": "C24W_sfh_c7"}[ENV]
XBF = {"st_r10": XB_ST, "pcb_r10": XB_PCB, "cap": _cap, "cap35": lambda: _cap(ci=60.0, zin=35.0), "c35col": _gv.XB_C35COL, "c35sk": _gv.XB_C35SK, "c35sk_r10": _gv.XB_C35SK, "skn": _gw.XB_SKN, "skn_r10": _gw.XB_SKN, "skn62": lambda: _gw.XB_SKN(62.0), "c35st": _gv.XB_C35ST, "c35sb": _gv.XB_C35SB, "c35sf": _gv.XB_C35SF, "c35sn": _gv.XB_C35SN, "c35sh": _gv.XB_C35SH}[ENV]
P_REF = {"c35st": [24.329, 29.343, 4.687, 1.782, 16.228], "c35sb": [24.329, 29.343, 4.687, 1.782, 16.228],
         "c35sf": [24.492, 29.506, 4.634, 1.774, 16.699], "c35sn": [24.755, 29.769, 4.716, 1.758, 17.449],
         "c35sh": [24.744, 29.758, 4.450, 1.742, 17.912]}   # медь опоры
RPIN = {"cap": 0.75, "cap35": 0.75, "c35col": 0.75, "c35sk": 0.75, "skn": 0.75, "skn62": 0.75}.get(ENV, 1.0)


def build(tag, p5, xb=True):
    V = fs.load_vars()
    V[tag] = copy.deepcopy(V["FS_c3"])
    V[tag]["p"] = [round(float(x), 4) for x in p5] + [P_C3[5]]
    V[tag]["desc"] = "FS_c3 перенастройка под кольца+воротник"
    P = fs.make(tag, V)
    for k in [k for k in P if k.startswith("_") or k.startswith("x_")]:
        P.pop(k)
    P.update(dry=1, keep=1, gpu=1, mesh="std", pics=0)
    if xb:
        P["xb"] = XBF()
        P = hatpins(P, r=RPIN)
    return P


def build_tol(tag, p5, dev):
    """Вариант-допуск: номинал с размерами p5 и отклонением dev (ключи fs.TOL_DEV: eps, etch, dL1, dL2 ...)."""
    V = fs.load_vars()
    V["_NOM"] = copy.deepcopy(V["FS_c3"])
    V["_NOM"]["p"] = [round(float(x), 4) for x in p5] + [P_C3[5]]
    V[tag] = {"tol_of": "_NOM", "dev": dev, "tol": str(dev), "desc": "допуск %s" % dev}
    P = fs.make(tag, V)
    for k in [k for k in P if k.startswith("_") or k.startswith("x_")]:
        P.pop(k)
    P.update(dry=1, keep=1, gpu=1, mesh="std", pics=0)
    P["xb"] = XBF()
    return hatpins(P, r=RPIN)


def cands():
    return json.load(open(CF, encoding="utf-8")) if CF.exists() else {}


def model():
    if RPIN >= 1.0:                       # штыри шляпы ⌀2: правило стойки диска и штыря шляпы строже (fs_lin.RULE_CP)
        fs_lin.RULE_CP, fs_lin.R_PIN_HAT = 5.28, 1.0   # 3,175 + отверстие ⌀2,2/2 + 1 (как gen_drw)
    m = fs_lin.Model()
    m.dZ = {"обычный": 0.0 * m.Z0}
    m.pref = np.array(P_REF.get(ENV, P_C3[:5]))
    m.f, m.Zref = fs_lin.load(REF)
    for t, p in cands().items():
        if t == REF or not (ROOT / "fdcheck" / (t + "_fd") / "res.npz").exists():
            continue
        p = np.array(p, float)
        f, Z = fs_lin.load(t)
        du = (p - m.pref) / np.abs(m.steps)
        Ju = m.J * np.abs(m.steps)[:, None]
        r = (Z - m.Zref) - np.tensordot(du, Ju, axes=(0, 0))
        Ju = Ju + np.outer(du, r) / float(du @ du)
        m.J = Ju / np.abs(m.steps)[:, None]
        m.pref, m.Zref = p, Z
        print("учтён", t, "невязка", float(np.sqrt(np.mean(np.abs(r[m.mask()]) ** 2))))
    return m


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        P = build("FS_c3", P_C3[:5], xb=False)
        B = json.load(open(ROOT / "fdretune" / "P_FS_c3.json", encoding="utf-8"))
        for k in [k for k in B if k.startswith("_") or k.startswith("x_")]:
            B.pop(k)
        B.update(dry=1, keep=1, gpu=1, mesh="std", pics=0)
        d = [k for k in set(P) | set(B) if json.dumps(P.get(k), sort_keys=True) != json.dumps(B.get(k), sort_keys=True)]
        print("отличия:", d)
    elif a[0] == "opt":
        tr = float(a[a.index("--tr") + 1]) if "--tr" in a else 1.5
        m = model()
        print("опора:", fs_lin.evalZ(m.f, m.Zref))
        p, val = fs_lin.optimize(m, tr=tr)
        print("p =", ",".join("%.3f" % x for x in p), "цель %.3f" % val)
        print("прогноз:", fs_lin.evalZ(m.f, m.predict(p)))
    elif a[0] == "optrob":                # подбор с допусками как состояниями: optrob НОМИНАЛ ДОП1,ДОП2 [--tr x]
        tr = float(a[a.index("--tr") + 1]) if "--tr" in a else 1.0
        m = model()
        f0, Zn = fs_lin.load(a[1])
        for t in a[2].split(","):
            f1, Zt = fs_lin.load(t)
            m.dZ[t] = Zt - Zn                     # сдвиг импеданса от отклонения на опорной меди
        print("состояния:", list(m.dZ))
        for st, ev in m.evaluate(m.pref).items():
            print("  опора %-16s B8 %.3f B3 %.3f" % (st, ev["B8"]["kmax"], ev["B3"]["kmax"]))
        p, val = fs_lin.optimize(m, tr=tr)
        print("p =", ",".join("%.3f" % x for x in p), "цель %.3f" % val)
        for st, ev in m.evaluate(p).items():
            print("  прогноз %-14s B8 %.3f B3 %.3f" % (st, ev["B8"]["kmax"], ev["B3"]["kmax"]))
    elif a[0] == "tol":
        base, p = a[1], [float(x) for x in a[2].split(",")]
        J = []
        for suf, dev in (("e43", {"eps": 4.3}), ("e47", {"eps": 4.7}), ("et20", {"etch": 0.02}), ("s2p", {"dL2": 0.15}),
                         ("s1p", {"dL1": 0.15})):
            P = build_tol(base + "_" + suf, p, dev)
            L.prepare(P)
            J.append([base + "_" + suf, P])
        L.enqueue("c24/q24.json", J)
        print(" ".join(t for t, _ in J))
    elif a[0] == "ref":
        P = build(a[1], P_C3[:5]); L.prepare(P); L.enqueue("c24/q24.json", [[a[1], P]]); print("опора", a[1])
    elif a[0] == "tolpetg":
        base, p = a[1], [float(x) for x in a[2].split(",")]
        J = []
        for suf, xb in (("pe24", _gw.XB_SK(m={"eps": 2.4, "tand": 0.01})), ("pe28", _gw.XB_SK(m={"eps": 2.8, "tand": 0.01})),
                        ("dx15", _gw.XB_SK(dx=1.5))):
            P = build(base + "_" + suf, p); P["xb"] = xb; P = hatpins(P, r=RPIN); L.prepare(P); J.append([base + "_" + suf, P])
        L.enqueue("c24/q24.json", J); print(" ".join(t for t, _ in J))
    elif a[0] == "enq":
        tag, p = a[1], [float(x) for x in a[2].split(",")]
        c = cands(); c[tag] = p
        json.dump(c, open(CF, "w", encoding="utf-8"), indent=1)
        P = build(tag, p)
        L.prepare(P)
        L.enqueue("c24/q24.json", [[tag, P]])
        print("поставлен", tag)
