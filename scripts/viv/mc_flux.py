# -*- coding: utf-8 -*-
"""Температура при управлении потоком (flux-drive): сброс в -Mr(T), затем установка ΔΦ = ∫V dt / N (не зависит от T).
M_n = -Mr(T) + ΔΦ_n/A -> общий для всех сдвиг (на луч не влияет); остаётся разброс ТКМ стержней:
ошибка_n = ε_n · φ(Mr), φ(Mr) ≈ половина диапазона ФВ; и потеря запаса диапазона при нагреве.
Сравнение: управление током (фаза ∝ Mr(T)) - масштаб ε·adv. Синтез фаз включён."""
import math, os, sys
import numpy as np
sys.argv = [sys.argv[0], "ph"]
exec(open(r"C:\WORK\viv\synth_check.py", encoding="utf-8").read().split("rng = np.random")[0])
X = np.load(r"C:\WORK\viv\work\synth_ph%s.npz" % os.environ.get("SYNTH_TAG", ""))
rng = np.random.default_rng(5)
PH_MR = sm.ADV_MAX / 2
print("φ(Mr) = %.0f°" % math.degrees(PH_MR))
res = {}
for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
    sm.EXTRA.clear(); sm.EXTRA[b] = np.exp(1j * X["%d_%d" % b][:64])
    m, ma, uu, vv, t = sm.steer(*b)
    adv = [np.array([float(sm._advF[k](mi)) for mi in m]) for k in range(3)]
    for k in range(3):
        a0 = sm.network(m, ma, sm.Q["sum"], k)[0]
        s0 = sll(a0, k)[0]
        for name, fn in (
            ("ток, ε=±3%", lambda: max(sll(a0 * np.exp(1j * sm.ADV_SIGN * e * adv[k]), k)[0] for e in (-0.03, 0.03))),
            ("ток, ε=±6%", lambda: max(sll(a0 * np.exp(1j * sm.ADV_SIGN * e * adv[k]), k)[0] for e in (-0.06, 0.06))),
            ("поток, σε 0.5% (90%)", lambda: np.percentile([sll(a0 * np.exp(1j * rng.normal(0, 0.005, 64) * PH_MR * (sm.FR[k] / sm.F0) ** 1.1), k)[0] for _ in range(60)], 90)),
            ("поток, σε 1% (90%)", lambda: np.percentile([sll(a0 * np.exp(1j * rng.normal(0, 0.01, 64) * PH_MR * (sm.FR[k] / sm.F0) ** 1.1), k)[0] for _ in range(60)], 90)),
        ):
            res.setdefault(name, []).append(fn())
        res.setdefault("номинал (синтез)", []).append(s0)
for n, v in res.items():
    print("%-24s худший УБЛ %.1f дБ" % (n, max(v)))
