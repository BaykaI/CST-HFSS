# -*- coding: utf-8 -*-
"""Импульс PPM0731 (7 кВ на 50 Ом) через рассчитанную антенну: отражённая доля энергии, излучённое поле rE(t) по
зондам дальнего поля CST (r = 1 м): ось (90 90), плоскость лап (90 75)/(90 60), поперёк (75 90)/(60 90).
python p7.py <tag> [Vp]"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402
import cst.results as cr  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def analyze(tag, vp=L.VP, plot=True):
    d = L.ROOT / "runs" / tag
    m3 = cr.ProjectFile(str(d / (tag + ".cst")), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    dt, N = 2.0e-12, 2 ** 16
    t = (np.arange(N) - N // 8) * dt
    fr = np.fft.rfftfreq(N, dt) / 1e9
    z = np.load(d / "res.npz")
    out = dict(tag=tag, Vp=vp)
    # вариант рис. 1 «как есть» (фронт 180 пс, ПШПВ 430 пс) - только пики, основной - паспортный типовой 120/350 пс
    for nm_, (kr, kf) in (("fig1", (1.0, 1.0)), ("typ", (L.KR, L.KF))):
        vi = L.ppm_pulse(t, vp, kr, kf)
        A = np.fft.rfft(vi / np.sqrt(50.0)) * dt
        o, wav = _one(m3, items, z, t, fr, vi, A, dt, N, vp)
        out.update(o if nm_ == "typ" else {k + "_fig1": v for k, v in o.items()})
    return _finish(d, tag, out, t, vi, wav, z, plot)


def _one(m3, items, z, t, fr, vi, A, dt, N, vp):
    f, s = z["f"], z["s50"]
    G = np.interp(fr, f, s.real, left=s.real[0], right=0) + 1j * np.interp(fr, f, s.imag, left=s.imag[0], right=0)
    Ei = np.sum(np.abs(A) ** 2)
    out = dict(refl_energy=float(np.sum(np.abs(A * G) ** 2) / Ei))
    for lo, hi in ((0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5), (5, 99)):
        sel = (fr >= lo) & (fr < hi)
        out["E_%g-%g" % (lo, hi)] = float(np.sum(np.abs(A[sel]) ** 2) / Ei)
    wav = {}
    for th, ph in ((90, 90), (90, 75), (90, 60), (75, 90), (60, 90)):
        comps = []
        for c in ("Theta", "Phi"):
            k = [it for it in items if "E-Farfield" in it and "(%d %d 1000)(%s)" % (th, ph, c) in it]
            if not k:
                continue
            it = m3.get_result_item(k[0], run_id=max(m3.get_run_ids(k[0])))
            fh = np.array(it.get_xdata())
            Hc = np.array([complex(q) for q in it.get_ydata()])
            Hu = np.interp(fr, fh, Hc.real, left=0, right=0) + 1j * np.interp(fr, fh, Hc.imag, left=0, right=0)
            comps.append(np.fft.irfft(Hu * A / dt, n=N))
        if not comps:
            continue
        e = comps[int(np.argmax([np.abs(c).max() for c in comps]))]       # основная поляризация, В/м на 1 м = rE, В
        wav["%d_%d" % (th, ph)] = e
        out["rE_pk_%d_%d" % (th, ph)] = float(np.abs(e).max())
        out["rE_pp_%d_%d" % (th, ph)] = float(e.max() - e.min())
    out["rE_over_V"] = out.get("rE_pk_90_90", 0) / vp
    return out, wav


def _finish(d, tag, out, t, vi, wav, z, plot):
    f, s = z["f"], z["s50"]
    (d / "p7.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    np.savez(d / "p7_wave.npz", t=t, vi=vi, **wav)
    if plot and wav:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
        sel = (t > -0.6e-9) & (t < 2.5e-9)
        ax[0].plot(t[sel] * 1e9, vi[sel] / 1e3, "k--", lw=1, label="вход, кВ (PPM0731)")
        for k, e in wav.items():
            sh = np.argmax(np.abs(e)) - np.argmax(vi)
            e2 = np.roll(e, -sh + 40)
            ax[0].plot(t[sel] * 1e9, e2[sel] / 1e3, lw=1.2, label="rE %s, кВ" % k.replace("_", "/"))
        ax[0].set_xlabel("t, нс"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8)
        ax[0].set_title("%s: rE пик %.1f кВ (rE/V %.2f)" % (tag, out.get("rE_pk_90_90", 0) / 1e3, out["rE_over_V"]))
        v = (1 + np.abs(s)) / (1 - np.minimum(np.abs(s), .999))
        ax[1].plot(f, v); ax[1].set_ylim(1, 4); ax[1].set_xlim(0.1, 5.5); ax[1].axhline(2, color="r", lw=.8)
        ax[1].axvspan(0.5, 5.0, color="g", alpha=.07); ax[1].grid(alpha=.3); ax[1].set_xlabel("f, ГГц"); ax[1].set_title("КСВН")
        fig.tight_layout(); fig.savefig(d / ("p7_%s.png" % tag), dpi=110); plt.close(fig)
    return out


if __name__ == "__main__":
    o = analyze(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else L.VP)
    print(json.dumps(o, ensure_ascii=False))
