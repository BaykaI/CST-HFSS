# -*- coding: utf-8 -*-
"""Полноволновая проверка фазовых решений v_*_wf*_phase против предсказания по встроенным ДН."""
import json, sys, numpy as np
sys.argv = [sys.argv[0]]
from collect_verify import pattern, FR
from metrics import TH, metrics, vs_stats
from synth import beam
from wide_lib import width_cut, sll_region, ripple, cut, CUTS
res = {}
for n, src in [("v_C3_wf_phase", "wphase_C3_free_s1"), ("v_C3_wfm_phase", "wphase_C3_freem_s2"),
               ("v_C1_wf_phase", "wphase_C1_free_s1"), ("v_C1_wfm_phase", "wphase_C1_freem_s2"),
               ("v_C3_wp_phase", "wphase_C3_anal"), ("v_C1_wp_phase", "wphase_C1_anal"), ("v_B4_wp_phase", "wphase_B4_anal"),
               ("v_C3_wr_phase", "wphase_C3_freer_s3"), ("v_B4_wr_phase", "wphase_B4_freer_s3"), ("v_B4_wf_phase", "wphase_B4_free_s1")]:
    import os
    if not os.path.exists("work/%s_out/summary.json" % n):
        continue
    P = json.load(open("итог/%s.json" % src, encoding="utf-8"))
    P = P["fam"]["полином r²+r⁴"] if "fam" in P else P["best"]
    Wm, s2, rip, dip, D0 = 1e9, -99, 0, 0, []
    for f in FR:
        Dp = pattern(n, f); pk = Dp[TH <= 90].max(); w = {}
        for nm, ip in CUTS.items():
            w[nm], dd = width_cut(cut(Dp, ip), pk - 3); dip = max(dip, dd)
        b2, _ = sll_region(Dp); rp = ripple(Dp, pk, w)
        Wm, s2, rip = min(Wm, min(w.values())), max(s2, b2), max(rip, rp); D0.append(Dp[0, 0])
    vs = vs_stats(metrics(n), 33, 35)[0]
    pr = {k: P.get(k) for k in ("W", "D0", "sll", "ripple", "dip", "vswr")}
    res[n] = dict(cst=dict(W=Wm, D0=float(np.mean(D0)), sll=s2, ripple=rip, dip=dip, vswr=vs), pred=pr)
    print(n, "CST: W %.1f D0 %.2f sll %.2f rip %.2f dip %.2f vswr %.2f" % (Wm, np.mean(D0), s2, rip, dip, vs), "| прогноз:", pr)
json.dump(res, open("итог/check_wf.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
