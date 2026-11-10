# -*- coding: utf-8 -*-
"""Быстрый перебор формы (без кабеля): модель vivlib.build - лапы + вкладыш ПЭ, питание двухпроводной линией с
портом на ymin, четверть модели (симметрия x - электрическая, z - магнитная), S11 пересчитан к 50 Ом в горловине
(идеальный балун). Импульс PPM0731 (паспорт, тип. 120/350 пс и рис. 1) -> rE по зондам дальнего поля.
Подробная модель с кабелем (v7lib/vivfeed) - только для проверки выбранного варианта.
python v7fast.py <tag> <json: W, L + любые параметры vivlib>  |  python v7fast.py --post <tag>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V = L.V
sys.stdout.reconfigure(encoding="utf-8")
FAST = dict(pla=0.0, blk=1.0, redge=0, eps_b=2.3, tand_b=0.0003, Wb=15.0, Tb=8.0, Lb=100.0, Lext=60.0,
            fmin=0.2, fmax=5.5, ffmode=0.0, sp=150.0, pw=30.0, pz=30.0)


def params(Pj):
    Pj = dict(Pj)
    if "base" in Pj:                       # параметры готового расчёта + изменения
        P = json.load(open(L.ROOT / "runs" / Pj.pop("base") / "metrics.json", encoding="utf-8"))["params"]
        P.update(Pj)
        return P
    P = L.shape(Pj.pop("W"), Pj.pop("L"))
    for k in ("rb", "rsl", "Lbk", "nfer", "cut_p", "Lbal", "yre"):
        P.pop(k, None)
    P.update(FAST)
    P.update(Pj)
    return P


def pulse(tag, vp=L.VP):
    import cst.results as cr
    d = L.ROOT / "runs" / tag
    path = d / (tag + ".cst")
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    raw = V.read_raw(path)
    P = json.load(open(d / "metrics.json", encoding="utf-8"))["params"]
    f = raw["f"]
    Lm = P["Lext"] * 1e-3
    beta = np.interp(f, raw["fb"], raw["beta"].real)
    Zp = np.interp(f, raw["fz"], raw["z"].real)
    gp = raw["s11"] * np.exp(2j * beta * Lm)
    zin = Zp * (1 + gp) / (1 - gp)
    g50 = (zin - 50) / (zin + 50)
    conv = np.exp(1j * beta * Lm) * (1 + g50) / (np.sqrt(Zp) * (1 + gp))    # E на 1 В падающей волны 50 Ом
    dt, N = 2.0e-12, 2 ** 16
    t = (np.arange(N) - N // 8) * dt
    fr = np.fft.rfftfreq(N, dt) / 1e9
    G = np.interp(fr, f, g50.real, left=g50.real[0], right=0) + 1j * np.interp(fr, f, g50.imag, left=g50.imag[0], right=0)
    out = dict(tag=tag, Vp=vp)
    waves = {}
    for nm, (kr, kf) in (("fig1", (1.0, 1.0)), ("typ", (L.KR, L.KF))):
        vi = L.ppm_pulse(t, vp, kr, kf)
        Vf = np.fft.rfft(vi) * dt
        o = dict(refl=float(np.sum(np.abs(Vf * G) ** 2) / np.sum(np.abs(Vf) ** 2)))
        for th, ph in ((90, 90), (90, 75), (90, 60), (75, 90), (60, 90)):
            best = None
            for c in ("Phi", "Theta"):
                k = [it for it in items if "E-Farfield" in it and "(%d %d 1000)(%s)" % (th, ph, c) in it]
                if not k:
                    continue
                it = m3.get_result_item(k[0], run_id=max(m3.get_run_ids(k[0])))
                fh = np.array(it.get_xdata())
                H = np.array([complex(z) for z in it.get_ydata()])
                Hc = H * (np.interp(fh, f, conv.real) + 1j * np.interp(fh, f, conv.imag))
                Hu = np.interp(fr, fh, Hc.real, left=0, right=0) + 1j * np.interp(fr, fh, Hc.imag, left=0, right=0)
                E = np.fft.irfft(Hu * Vf / dt, n=N)
                if best is None or np.abs(E).max() > np.abs(best).max():
                    best = E
            if best is None:
                continue
            o["rE_%d_%d" % (th, ph)] = float(np.abs(best).max())
            if nm == "typ":
                waves["%d_%d" % (th, ph)] = best
        out.update(o if nm == "typ" else {k + "_fig1": v for k, v in o.items()})
    np.savez(d / "pulse7.npz", t=t, vi=L.ppm_pulse(t, vp), **waves)
    (d / "pulse7.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def summary(tag):
    d = L.ROOT / "runs" / tag
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    p = json.load(open(d / "pulse7.json", encoding="utf-8"))
    z = np.load(d / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    pts = " ".join("%.2g:%.2f" % (x, np.interp(x, f, v)) for x in (0.5, 0.6, 0.8, 1.0, 1.5, 2, 3, 4, 5))
    return ("%-10s КСВН макс %.2f сред %.2f (%s) | отраж. %.0f %% | rE ось %.2f кВ (рис.1 %.2f), E-пл 30° %.2f, H-пл 30° %.2f"
            " | G0 0,5/1/2/5 ГГц %s | %.1f мин"
            % (tag, m["vswr_max"], m["vswr_mean"], pts, 100 * p["refl"], p["rE_90_90"] / 1e3, p["rE_90_90_fig1"] / 1e3,
               p.get("rE_90_60", 0) / 1e3, p.get("rE_60_90", 0) / 1e3,
               "/".join("%.1f" % m["G0"].get(k, -99) for k in ("0.5", "1", "2", "5")), m.get("t_min", 0)))


if __name__ == "__main__":
    if sys.argv[1] == "--post":
        for tg in sys.argv[2].split(","):
            pulse(tg)
            print(summary(tg), flush=True)
        sys.exit()
    tag = sys.argv[1]
    P = params(json.loads(sys.argv[2]) if sys.argv[2].strip().startswith("{")
               else json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    de = V.start_de()
    try:
        V.run_design(de, P, tag, ff=True)
    finally:
        de.close()
    pulse(tag)
    print(summary(tag), flush=True)
