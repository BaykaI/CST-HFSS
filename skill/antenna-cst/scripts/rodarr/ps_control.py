"""Control characteristic of the latching phase shifter: phase delay vs remanent level m = M/Mr,
and the magnetization levels needed for a beam at theta0 in a 1xN array with pitch d."""
import json, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
N, D, F0 = 8, 12.0, 14.3
TH0 = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0

d = json.load(open(os.path.join(ROOT, "results", "ps_final.json")))
ms = sorted((float(k) for k in d), reverse=True)            # +1 ... -1
f = np.array(d["1.0"]["f"])
S21 = {m: np.array([complex(*v) for v in d[[k for k in d if float(k) == m][0]]["s21"]]) for m in ms}
ref = S21[1.0]
# phase ADVANCE relative to m=+1, unwrapped along m (steps < 180 deg)
adv = np.array([np.degrees(np.angle(S21[m] / ref)) for m in ms])   # (n_m, n_f)
adv = np.degrees(np.unwrap(np.radians(adv), axis=0))
i0 = np.argmin(abs(f - F0))
print("phase advance vs m at 14.3 GHz:", {m: round(a, 1) for m, a in zip(ms, adv[:, i0])})

# required element phases for beam at TH0 (progressive delay along +x)
lam = 299.792458 / F0
dphi = 360 * D / lam * np.sin(np.radians(TH0))
delay = np.arange(N) * dphi                  # required delay of element n (deg)
adv_req = np.mod(-delay, 360)                 # equivalent required advance in [0,360)
curve = PchipInterpolator(adv[:, i0], np.array(ms))   # advance -> m
m_req = curve(adv_req)
print(f"theta0={TH0} deg, inter-element phase {dphi:.2f} deg")
for n in range(N):
    print(f"  element {n+1}: advance {adv_req[n]:6.1f} deg  ->  m = {m_req[n]:+.4f}")
json.dump({"theta0": TH0, "dphi": dphi, "m": [float(v) for v in m_req]},
          open(os.path.join(ROOT, "results", f"m_levels_{int(TH0)}.json"), "w"))

# realised phases over frequency (interpolating the characteristic at each f)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
mm = np.linspace(-1, 1, 201)
for fx, c in ((13.585, "C0"), (14.3, "C1"), (15.015, "C2")):
    j = np.argmin(abs(f - fx))
    ax[0].plot(mm, PchipInterpolator(np.array(ms)[::-1], adv[::-1, j])(mm), c, label=f"{fx} GHz")
    ax[0].plot(ms, adv[:, j], c + "o")
ax[0].set_xlabel("m = M / Mr (remanent state)"); ax[0].set_ylabel("phase advance vs m=+1, deg")
ax[0].set_title("Latching twin-toroid control characteristic"); ax[0].grid(True); ax[0].legend()
for n in range(N):
    ph = [PchipInterpolator(np.array(ms)[::-1], adv[::-1, j])(m_req[n]) for j in range(len(f))]
    ax[1].plot(f, np.mod(np.array(ph) + 1e-6, 360), label=f"el {n+1}")
ax[1].axvspan(13.585, 15.015, color="0.92", zorder=0)
ax[1].set_xlabel("f, GHz"); ax[1].set_ylabel("advance, deg (mod 360)"); ax[1].grid(True)
ax[1].set_title(f"Element phases for {TH0:.0f} deg beam"); ax[1].legend(fontsize=7, ncol=2)
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "results", "ps_control.png"), dpi=110)
