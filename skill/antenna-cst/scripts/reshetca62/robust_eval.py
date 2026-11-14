# -*- coding: utf-8 -*-
"""Устойчивость фазовых решений расширения луча к ошибкам каналов: 200 реализаций (σφ, σA) на каждое решение,
доля реализаций, где критерии статьи выполнены, и средняя ширина (0 при нарушении) -> итог/wphase_robust.json"""
import json
import numpy as np
from synth import Array
from wide_lib import evaluate

ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S"}
WS = json.load(open("итог/wide_summary.json", encoding="utf-8"))
ok = lambda r: r["dip"] < 0.01 and r["ripple"] <= 3.05 and r["sll"] <= -9.45 and r["vswr"] <= 1.5
out = {}
for k, pp in ARR.items():
    A = Array(pp)
    sols = {}
    f = WS[k]["best"]["phase"]["file"]
    sols["прежний подбор"] = json.load(open("итог/" + f, encoding="utf-8"))["ph"]
    sols["полином r²+r⁴"] = json.load(open("итог/wphase_%s_anal.json" % k, encoding="utf-8"))["fam"]["полином r²+r⁴"]["ph"]
    for tag, src in (("без симметрии", "free_s1"), ("с запасом", "freem_s2"), ("робастный", "freer_s3")):
        try:
            sols[tag] = json.load(open("итог/wphase_%s_%s.json" % (k, src), encoding="utf-8"))["best"]["ph"]
        except FileNotFoundError:
            pass
    out[k] = {}
    for tag, ph in sols.items():
        a = np.exp(1j * np.radians(ph))
        r0 = evaluate(A, a)
        rec = {"W0": r0["W"], "D0": r0["D0"], "ok0": ok(r0)}
        for sp, sa in ((2.5, 0.25), (5.0, 0.5)):
            rg = np.random.default_rng(2026)
            Ws = []
            for _ in range(200):
                e = np.exp(1j * np.radians(rg.normal(0, sp, A.N))) * 10 ** (rg.normal(0, sa, A.N) / 20)
                r = evaluate(A, a * e)
                Ws.append(r["W"] if ok(r) else 0.0)
            Ws = np.array(Ws)
            rec["%g" % sp] = {"Wmean": float(Ws.mean()), "p_ok": float((Ws > 0).mean()), "W10": float(np.percentile(Ws, 10))}
        out[k][tag] = rec
        print(k, tag, "W0 %.1f D0 %.2f ok %s |" % (rec["W0"], rec["D0"], rec["ok0"]),
              " | ".join("%s°: Wср %.1f годных %.0f%%" % (s, rec[s]["Wmean"], 100 * rec[s]["p_ok"]) for s in ("2.5", "5")), flush=True)
json.dump(out, open("итог/wphase_robust.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
