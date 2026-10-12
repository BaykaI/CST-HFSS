# -*- coding: utf-8 -*-
"""Извлечение параметров элементов (glass/boob C,S,L) из STEP T-FLEX: тело, стенки, дно, паз-спираль (NURBS),
заходной конус, квадратное гнездо, отверстия. Выход: dump/params.json (+ печать).
Запуск: python -I elem_analyze.py"""
import os
import re
import sys
import json
import math
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from step_dump import Step, refs, nums  # noqa: E402

FILES = {
    ("glass", "C"): "glass__.stp", ("boob", "C"): "boob__.stp",
    ("glass", "S"): "glass_S.stp", ("boob", "S"): "boob_S.stp",
    ("glass", "L"): "glass_L.stp", ("boob", "L"): "boob_L.stp",
}
C0 = 299.792458  # мм*ГГц


def complex_bspline(S, i):
    """Рациональная/обычная B-сплайн кривая из сложной записи #i=(...)"""
    raw = S.raw.get(i)
    if raw is None:
        return None
    m = re.search(r"B_SPLINE_CURVE\(\s*(\d+)\s*,\s*\(([^)]*)\)", raw)
    if not m:
        return None
    deg = int(m.group(1))
    cps = np.array([S.pt(k) for k in refs(m.group(2))], float)
    mk = re.search(r"B_SPLINE_CURVE_WITH_KNOTS\(\s*\(([^)]*)\)\s*,\s*\(([^)]*)\)", raw)
    mult = [int(v) for v in nums(mk.group(1))]
    kn = nums(mk.group(2))
    knots = np.repeat(kn, mult)
    mw = re.search(r"RATIONAL_B_SPLINE_CURVE\(\s*\(([^)]*)\)", raw)
    w = np.array(nums(mw.group(1))) if mw else np.ones(len(cps))
    return {"deg": deg, "cps": cps, "knots": knots, "w": w}


def nurbs_eval(c, u):
    p, P, U, W = c["deg"], c["cps"], c["knots"], c["w"]
    n = len(P) - 1
    out = []
    for uu in np.atleast_1d(u):
        k = np.searchsorted(U, uu, side="right") - 1
        k = min(max(k, p), n)
        d = [np.append(P[j] * W[j], W[j]) for j in range(k - p, k + 1)]
        for r in range(1, p + 1):
            for j in range(p, r - 1, -1):
                i = j + k - p
                den = U[i + p - r + 1] - U[i]
                a = 0 if den == 0 else (uu - U[i]) / den
                d[j] = (1 - a) * d[j - 1] + a * d[j]
        out.append(d[p][:3] / d[p][3])
    return np.array(out)


def analyze(kind, band, fn):
    S = Step(os.path.join(HERE, "step_in", fn))
    F = S.faces()
    res = {"kind": kind, "band": band, "file": fn, "faces": len(F)}
    cyl0 = sorted({f["surface"]["R"] for f in F if f["surface"]["type"] == "CYLINDRICAL_SURFACE"
                   and abs(f["surface"]["o"][0]) < 1e-6 and abs(f["surface"]["o"][1]) < 1e-6})
    res["R_out"] = max(cyl0)
    res["R_in"] = min(cyl0) if len(cyl0) > 1 else None
    zpl = sorted({round(f["surface"]["o"][2], 4) for f in F if f["surface"]["type"] == "PLANE"
                  and abs(abs(f["surface"]["z"][2]) - 1) < 1e-6})
    res["z_planes"] = zpl
    res["H"] = max(zpl)
    # отверстия
    holes = {}
    for f in F:
        s = f["surface"]
        if s["type"] == "CYLINDRICAL_SURFACE" and not (abs(s["o"][0]) < 1e-6 and abs(s["o"][1]) < 1e-6):
            zs = [e["v1"][2] for L in f["loops"] for e in L["edges"]] + [e["v2"][2] for L in f["loops"] for e in L["edges"]]
            holes[(s["o"][0], s["o"][1])] = {"x": s["o"][0], "y": s["o"][1], "R": s["R"], "z0": min(zs), "z1": max(zs)}
    res["holes"] = list(holes.values())
    # квадратное гнездо (плоскости с нормалью по x или y)
    xs, ys, zr = set(), set(), []
    for f in F:
        s = f["surface"]
        if s["type"] == "PLANE":
            n = s["z"]
            if abs(abs(n[0]) - 1) < 1e-6:
                xs.add(s["o"][0])
            elif abs(abs(n[1]) - 1) < 1e-6:
                ys.add(s["o"][1])
            else:
                continue
            zr += [f["vbbox"][4], f["vbbox"][5]]
    res["pocket"] = {"x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys), "z0": min(zr), "z1": max(zr),
                     "a": round(max(xs) - min(xs), 4), "b": round(max(ys) - min(ys), 4),
                     "cx": round((max(xs) + min(xs)) / 2, 4), "cy": round((max(ys) + min(ys)) / 2, 4)}
    # конус
    for f in F:
        s = f["surface"]
        if s["type"] == "CONICAL_SURFACE":
            res["cone"] = {"x": s["o"][0], "y": s["o"][1], "z_top": s["o"][2], "R_top": s["R"],
                           "half_angle": s["half_angle_deg"],
                           "R_bot": round(s["R"] + s["o"][2] * math.tan(math.radians(s["half_angle_deg"])), 4)}
    # торцевая плоскость паза
    for f in F:
        s = f["surface"]
        if s["type"] == "PLANE" and abs(s["z"][1]) > 0.5 and abs(s["z"][2]) > 0.05:
            res["groove_end_plane"] = {"o": s["o"], "n": s["z"]}
    # паз-спираль: ищем рац. B-сплайн, у которого все контр. точки на радиусе R_out - r_g и длинный
    best = None
    for i, raw in S.raw.items():
        if "B_SPLINE_CURVE(" not in raw or "B_SPLINE_SURFACE" in raw:
            continue
        c = complex_bspline(S, i)
        if c is None or len(c["cps"]) < 20:
            continue
        P = c["cps"]
        z = P[:, 2]
        if z.max() - z.min() < 0.5 * res["H"]:
            continue
        on = nurbs_eval(c, np.linspace(c["knots"][0], c["knots"][-1], 2001))
        r = np.hypot(on[:, 0], on[:, 1])
        cand = {"id": i, "r_mean": float(r.mean()), "r_min": float(r.min()), "r_max": float(r.max()), "pts": on}
        if best is None or cand["r_mean"] < best["r_mean"]:
            best = cand  # дно паза — минимальный радиус
    on = best["pts"]
    phi = np.unwrap(np.arctan2(on[:, 1], on[:, 0]))
    z = on[:, 2]
    if z[0] > z[-1]:
        phi, z = phi[::-1], z[::-1]
    A = np.vstack([phi, np.ones_like(phi)]).T
    k, b = np.linalg.lstsq(A, z, rcond=None)[0]
    resid = z - (k * phi + b)
    turns = (phi[-1] - phi[0]) / (2 * math.pi)
    rg = res["cone"]["R_top"]
    Rh = res["R_out"]  # ось паза на наружной поверхности (центр окружности паза на R_out)
    pitch = abs(k) * 2 * math.pi
    alpha = math.degrees(math.atan(pitch / (2 * math.pi * Rh)))
    nend = res["groove_end_plane"]["n"]
    alpha_end = math.degrees(math.asin(abs(nend[2]) / math.hypot(nend[1], nend[2])))
    res["helix"] = {
        "bottom_curve_id": best["id"], "R_groove_bottom": round(best["r_mean"], 4),
        "R_groove_bottom_minmax": [round(best["r_min"], 4), round(best["r_max"], 4)],
        "r_groove": rg, "wire_d_assumed": 2 * rg, "R_axis": Rh, "D_axis": 2 * Rh,
        "z_start": round(float(z[0]), 4), "z_end": round(float(z[-1]), 4),
        "phi_start_deg": round(math.degrees(phi[0]) % 360, 3), "phi_end_deg": round(math.degrees(phi[-1]) % 360, 3),
        "turns": round(float(turns), 4), "pitch": round(float(pitch), 4), "pitch_angle_deg": round(alpha, 3),
        "pitch_angle_from_end_plane_deg": round(alpha_end, 3),
        "z_lin_fit_resid_max": round(float(np.abs(resid).max()), 4),
        "handedness": "правая" if (k > 0) else "левая",
        "gap_top": round(res["H"] - float(z[-1]), 4),
    }
    return res


def volumes(p):
    R, H = p["R_out"], p["H"]
    h = p["helix"]
    rg = h["r_groove"]
    Lh = h["turns"] * math.hypot(2 * math.pi * h["R_axis"], h["pitch"])
    # доля круга паза внутри цилиндра R (центр на поверхности): площадь пересечения двух кругов
    d, r1, r2 = R, R, rg
    a1 = r1 ** 2 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1))
    a2 = r2 ** 2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
    a3 = 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    Ag = a1 + a2 - a3
    Vg = Ag * Lh
    c = p["cone"]
    Vcone_full = math.pi * c["z_top"] / 3 * (c["R_bot"] ** 2 + c["R_bot"] * c["R_top"] + c["R_top"] ** 2)
    Vcone = 0.5 * Vcone_full  # примерно половина конуса в теле
    q = p["pocket"]
    Vp = q["a"] * q["b"] * (q["z1"] - q["z0"])
    Vh = sum(math.pi * x["R"] ** 2 * (x["z1"] - x["z0"]) for x in p["holes"])
    Vsolid = math.pi * R * R * H - Vg - Vcone - Vp - Vh
    out = {"V_groove_mm3": round(float(Vg), 1), "L_helix_axis_mm": round(Lh, 2), "A_groove_mm2": round(Ag, 4)}
    if p["R_in"]:
        Vcav = math.pi * p["R_in"] ** 2 * (H - 5.0)
        out["V_body_mm3"] = round(Vsolid - Vcav, 1)
        out["V_cavity_mm3"] = round(Vcav, 1)
    else:
        out["V_body_mm3"] = round(Vsolid, 1)
    return out


def main():
    allp = {}
    for (kind, band), fn in FILES.items():
        p = analyze(kind, band, fn)
        p["volumes"] = volumes(p)
        allp["%s_%s" % (kind, band)] = p
        h = p["helix"]
        print("== %s_%s (%s): граней %d, R_out %.3f, R_in %s, H %.3f, плоскости z %s" % (
            kind, band, fn, p["faces"], p["R_out"], p["R_in"], p["H"], p["z_planes"]))
        print("   отверстия:", [(x["x"], x["y"], x["R"], x["z0"], x["z1"]) for x in p["holes"]])
        print("   гнездо:", p["pocket"])
        print("   конус:", p["cone"])
        print("   торец паза:", p["groove_end_plane"])
        print("   спираль:", {k: v for k, v in h.items()})
        print("   объёмы:", p["volumes"])
    json.dump(allp, open(os.path.join(HERE, "dump", "params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
