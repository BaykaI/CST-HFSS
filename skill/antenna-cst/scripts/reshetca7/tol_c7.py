# -*- coding: utf-8 -*-
"""Допуски широкого луча (центральная семёрка, свои таблицы фаз): квантование фазовращателей и случайные ошибки фазы/амплитуды.
python tol_c7.py <pp>  -> итог/tol_<pp>_c7.json"""
import sys, json, os
pp = sys.argv[1]
sys.argv = ["x", pp, "c7", "24", "20"]
src = open("sub_perangle4.py", encoding="utf-8").read().split('fn = r"итог')[0]
exec(src)
PREF = os.environ.get("PREF", "perang4")
R = json.load(open(r"итог\%s_%s_c7_24.json" % (PREF, pp), encoding="utf-8"))["res"]
def eva(aa, t, ph0, ip):
    sl = -99.0
    for f in FR:
        D = pattern(A, aa, f)
        sl = max(sl, sll_strict(D, t, ph0), sll1d(cut(D, ip), t), cone_sll(D, t, ph0))
    return sl
rng = np.random.default_rng(1)
out = {}
for key in sorted([k for k in R if k[0] in PLANES], key=lambda k: (-float(k[1:]), k[0])):
    pl, t = key[0], float(key[1:]); ph0, ip = PLANES[pl]
    aa = steer(A.pos, amp(np.radians(R[key]["ph"])), t, ph0)
    on = abs(aa) > 0
    res = {"ideal": eva(aa, t, ph0, ip)}
    for b in (3, 4, 5, 6):
        q = 2 * np.pi / 2 ** b
        ph = np.angle(aa); aq = aa.copy(); aq[on] = np.exp(1j * np.round(ph[on] / q) * q)
        res["q%d" % b] = eva(aq, t, ph0, ip)
    for sp, sa in ((5, 0.3), (10, 0.5)):
        v = []
        for _ in range(40):
            e = np.exp(1j * np.radians(rng.normal(0, sp, A.N))) * 10 ** (rng.normal(0, sa, A.N) / 20)
            v.append(eva(aa * e, t, ph0, ip))
        res["mc%d" % sp] = [float(np.mean(v)), float(np.percentile(v, 90))]
    v = []
    q = 2 * np.pi / 32
    for _ in range(40):                                                      # 5 бит + разброс 5°/0,3 дБ вместе
        aq = aa.copy(); aq[on] = np.exp(1j * np.round(np.angle(aa[on]) / q) * q)
        e = np.exp(1j * np.radians(rng.normal(0, 5, A.N))) * 10 ** (rng.normal(0, 0.3, A.N) / 20)
        v.append(eva(aq * e, t, ph0, ip))
    res["q5mc5"] = [float(np.mean(v)), float(np.percentile(v, 90))]
    out[key] = res
    print(key, " ".join("%s %s" % (k, ("%.1f" % v) if not isinstance(v, list) else "%.1f/%.1f" % tuple(v)) for k, v in res.items()), flush=True)
    json.dump(out, open(r"итог\tol_%s_%s_c7.json" % (PREF, pp), "w", encoding="utf-8"), ensure_ascii=False)
