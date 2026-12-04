# -*- coding: utf-8 -*-
"""Подбор размеров двухэтажного патча (билет 26) по K_стU в полосе 1480,5-1669,5 МГц.
Геометрия считается в HFSS (конденсатор закорочен, cap=0), последовательная ёмкость Cs подбирается
расчётом в плоскости земли для каждого варианта. Нелдер-Мид по переменным X.
  b26_opt.py run_name '{"L1":44.3,...}' [steps_json] [max_eval]   (python 3.12, AEDT из aedt_pid.txt)
Журнал: opt/<run>.jsonl (переменные, Cs, J, max K_стU в полосе)."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b26_hfss as B  # noqa: E402

CG = np.geomspace(0.5e-12, 40e-12, 400)


def deembed(f, s, Lc_mm):
    beta = 2 * np.pi * f * np.sqrt(2.1) / 299.792458      # рад/мм, f в ГГц
    return s * np.exp(2j * beta * Lc_mm)


def with_cap(f, s_ref, C):
    z = 50 * (1 + s_ref) / (1 - s_ref)
    if C is not None:
        z = z - 1j / (2 * np.pi * f * 1e9 * C)
    g = (z - 50) / (z + 50)
    return z, g, (1 + abs(g)) / (1 - np.minimum(abs(g), 0.999999))


MODE = os.environ.get("B26_MODE", "C")          # C - только последовательная C; CL - ещё параллельная L на входе
LG = np.geomspace(2e-9, 200e-9, 120)
CG2 = np.geomspace(0.8e-12, 40e-12, 120)


def score_cl(f, s, Lc_mm=50.0):
    sr = deembed(f, s, Lc_mm)
    z0 = 50 * (1 + sr) / (1 - sr); w = 2 * np.pi * f * 1e9
    sel = (f >= B.F1) & (f <= B.F2)
    win = (f >= 1.38) & (f <= 1.77)
    zs = z0[None, :] - 1j / (w[None, :] * CG2[:, None])                      # C x f
    best = None
    for L in LG:
        z = 1 / (1 / zs + 1 / (1j * w[None, :] * L))
        g = np.abs((z - 50) / (z + 50)); v = (1 + g) / (1 - np.minimum(g, 0.999999))
        jj = v[:, sel].max(1) + 0.15 * v[:, sel].mean(1)
        jj = jj + 0.1 * ~sel[np.argmin(np.where(win[None, :], v, 99), axis=1)]
        k = int(np.argmin(jj))
        if best is None or jj[k] < best[0]:
            best = (float(jj[k]), (CG2[k], L), float(v[k, sel].max()))
    return best


def score(f, s, Lc_mm=50.0):
    if MODE == "CL":
        return score_cl(f, s, Lc_mm)
    if MODE == "N":                                  # без внешних элементов: K_стU как есть
        return score_c(f, s, Lc_mm, caps=[None])
    return score_c(f, s, Lc_mm)


def score_c(f, s, Lc_mm=50.0, caps=None):
    sr = deembed(f, s, Lc_mm)
    sel = (f >= B.F1) & (f <= B.F2)
    best = None
    for C in (caps if caps is not None else list(CG) + [None]):
        z, g, v = with_cap(f, sr, C)
        vb = v[sel]
        j = vb.max() + 0.15 * vb.mean()
        # правило: минимумы K_стU внутри полосы - штраф, если глобальный минимум в окне вне полосы
        win = (f >= 1.38) & (f <= 1.77)
        if not sel[np.argmin(np.where(win, v, 99))]:
            j += 0.1
        if best is None or j < best[0]:
            best = (j, C, vb.max())
    return best


if __name__ == "__main__":
    run = sys.argv[1]
    x0 = json.loads(sys.argv[2])
    keys = list(x0)
    steps = json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else {k: 0.06 * abs(v) + 0.5 for k, v in x0.items()}
    maxev = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    os.makedirs(os.path.join(B.ROOT, "opt"), exist_ok=True)
    logp = os.path.join(B.ROOT, "opt", run + ".jsonl")
    h = B.connect()
    cache = {}
    n = [0]
    bestall = [None]

    BOUNDS = {"hd": (0.5, 2.5), "rd": (1.5, 12.0), "ha": (6.0, 25.0), "W1": (20.0, 90.0), "gd": (0.3, 1.5), "h1": (3.0, 7.0)}

    def ev(x):
        x = np.array([min(max(v, BOUNDS[k][0]), BOUNDS[k][1]) if k in BOUNDS else v for k, v in zip(keys, x)])
        key = tuple(np.round(x, 2))
        if key in cache:
            return cache[key]
        for k, v in zip(keys, x):
            h[k] = "%.3fmm" % v
        n[0] += 1
        t0 = time.time()
        j, C, vmax = 99.0, None, 99.0
        for att in range(3):                             # сбой запуска решателя (MPI) - повтор
            try:
                h.analyze_setup("Setup1", cores=4, tasks=1, use_auto_settings=False, blocking=False)
                t1 = time.time()
                time.sleep(5)
                while h.are_there_simulations_running:
                    if time.time() - t1 > 600:
                        h.stop_simulations()
                        raise RuntimeError("тайм-аут 600 с")
                    time.sleep(3)
                f, s = B.s11(h)
                sd = os.path.join(B.ROOT, "opt", run + "_s11"); os.makedirs(sd, exist_ok=True)
                json.dump({"f": f.tolist(), "re": s.real.tolist(), "im": s.imag.tolist(),
                           "x": dict(zip(keys, map(float, x)))}, open(os.path.join(sd, "%03d.json" % n[0]), "w"))
                j, C, vmax = score(f, s, float(h.get_evaluated_value("Lc")) * 1e3)
                break
            except Exception as e:                       # noqa: BLE001
                print("ERR попытка %d: %s" % (att + 1, e), flush=True)
                time.sleep(20)
        rec = {"n": n[0], "x": dict(zip(keys, map(float, np.round(x, 3)))), "J": float(j), "vmax": float(vmax),
               "C_pF": None if C is None else (float(C * 1e12) if not isinstance(C, tuple) else [float(C[0] * 1e12), float(C[1] * 1e9)]), "dt": round(time.time() - t0)}
        open(logp, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        if bestall[0] is None or j < bestall[0]:
            bestall[0] = j
            print("BEST n=%d J=%.3f Kmax=%.3f C=%s %s (%d c)" % (n[0], j, vmax, rec["C_pF"],
                  rec["x"], rec["dt"]), flush=True)
        else:
            print("n=%d J=%.3f Kmax=%.3f (%d c)" % (n[0], j, vmax, rec["dt"]), flush=True)
        cache[key] = j
        return j

    # Нелдер-Мид (свой, без scipy)
    x0v = np.array([x0[k] for k in keys], float)
    sim = [x0v] + [x0v + np.eye(len(keys))[i] * steps[k] for i, k in enumerate(keys)]
    fs = [ev(p) for p in sim]
    while n[0] < maxev:
        o = np.argsort(fs); sim = [sim[i] for i in o]; fs = [fs[i] for i in o]
        if fs[-1] - fs[0] < 0.003 and n[0] > len(keys) + 6:
            break
        c = np.mean(sim[:-1], axis=0)
        xr = c + (c - sim[-1]); fr = ev(xr)
        if fr < fs[0]:
            xe = c + 2 * (c - sim[-1]); fe = ev(xe)
            sim[-1], fs[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < fs[-2]:
            sim[-1], fs[-1] = xr, fr
        else:
            xc = c + 0.5 * (sim[-1] - c) if fr >= fs[-1] else c + 0.5 * (xr - c)
            fc = ev(xc)
            if fc < min(fr, fs[-1]):
                sim[-1], fs[-1] = xc, fc
            else:
                for i in range(1, len(sim)):
                    sim[i] = sim[0] + 0.5 * (sim[i] - sim[0]); fs[i] = ev(sim[i])
    o = int(np.argmin(fs))
    for k, v in zip(keys, sim[o]):
        h[k] = "%.3fmm" % v
    h.save_project()
    print("DONE best J %.3f" % fs[o], dict(zip(keys, np.round(sim[o], 3))), flush=True)
    h.release_desktop(close_projects=False, close_desktop=False)
