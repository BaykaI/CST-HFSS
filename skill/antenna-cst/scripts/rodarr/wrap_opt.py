"""Reduce band-edge side lobes caused by phase-wrap (mod 360) errors of the dispersive phase shifter:
choose the common phase offset c and, for elements where the required phase can be realised both as
x and x+360 deg (the shifter covers > 360 deg), the better representation.
Cost: worst SLL over the three farfield frequencies for the given scan.  usage: python wrap_opt.py cross4 cos"""
import sys, json, os
import numpy as np
from cascade import RadArray, PhaseShifter, Channel, beam_stats_true, RES, F0

shape, TAPER = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "cos"
arr = RadArray(shape)
ps0 = PhaseShifter(files=("dual_final.json", "dual_final_B.json"))
ISO = os.environ.get("ISO", "none")
ps = ps0 if ISO == "none" else Channel(ps0, iso_in={} if ISO in ("in", "both") else None,
                                       iso_out={} if ISO in ("out", "both") else None)
if TAPER == "cos":
    rx, ry = abs(arr.xy[:, 0]).max() + 6, abs(arr.xy[:, 1]).max() + 5
    W = (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 0] / (2 * rx)) ** 2) * (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 1] / (2 * ry)) ** 2)
else:
    W = np.ones(arr.N)
PSRC = float((W ** 2).sum())
SUF = ("" if TAPER == "uniform" else "_" + TAPER) + ("" if ISO == "none" else "_iso" + ISO)
summ = json.load(open(os.path.join(RES, f"cross_{shape}{SUF}_summary.json")))
amax = ps0.adv[:, ps0.i0].max()
# keep only the three far-field frequencies for speed
_idx = [int(np.argmin(abs(arr.f - fr))) for fr in sorted(arr.E)]
arr.f, arr.S = arr.f[_idx], arr.S[_idx]
kf = {fr: i for i, fr in enumerate(sorted(arr.E))}


def levels(adv):
    return np.array([float(ps0.inv(min(a, amax))) for a in adv])


def evaluate(m):
    aA, gin = arr.solve(ps, m, W)
    out = {}
    for fr, k in kf.items():
        out[fr] = beam_stats_true(arr, arr.pattern(fr, aA[k], PSRC))
    return out


def worst(r):
    return max(v["SLL"] for v in r.values())


res = {}
for key in [k for k in summ["scans"] if float(k.split(",")[0]) >= 30]:
    th0, ph0 = map(float, key.split(","))
    cmd = summ["scans"][key]["cmd_theta"]
    m0 = np.array(summ["scans"][key]["m"])
    base = evaluate(m0)
    # required advances (calibrated solution) recovered from the stored levels
    adv0 = np.array([float(np.interp(m, ps0.m, ps0.adv[:, ps0.i0])) for m in m0])
    best = (worst(base), 0.0, adv0)
    for c in np.radians(np.arange(0, 360, 15)):
        adv = np.mod(adv0 + c, 2 * np.pi)
        # alternative representation adv+2pi where the shifter range allows it
        alt = adv + 2 * np.pi <= amax
        adv_b = adv.copy()
        r = evaluate(levels(adv_b)); w = worst(r)
        for i in np.where(alt)[0]:              # greedy per-element choice
            trial = adv_b.copy(); trial[i] += 2 * np.pi
            rt = evaluate(levels(trial)); wt = worst(rt)
            if wt < w - 0.05:
                adv_b, w, r = trial, wt, rt
        if w < best[0]:
            best = (w, np.degrees(c), adv_b)
    rbest = evaluate(levels(best[2]))
    res[key] = {"before": {str(k): round(v["SLL"], 1) for k, v in base.items()},
                "after": {str(k): round(v["SLL"], 1) for k, v in rbest.items()},
                "G_after": {str(k): round(v["G"], 2) for k, v in rbest.items()},
                "offset_deg": best[1], "m": levels(best[2]).tolist()}
    print(key, "SLL 13.6/14.3/15.0 before:", res[key]["before"], " after:", res[key]["after"],
          " offset %.0f deg" % best[1], flush=True)
json.dump(res, open(os.path.join(RES, f"wrap_opt_{shape}{SUF}.json"), "w"))
