import numpy as np, sys
from synth import Array, PHr
for pp in ("pp_hex37_d7p2_U", "pp_hex37_d7_U"):
    A = Array(pp); r = np.hypot(*A.pos.T)
    c = int(np.argmin(r)); nb = [i for i in range(A.N) if 6 < r[i] < 7.5]
    for f in ("33", "34", "35"):
        Et, Ep = A.E[f]; Eco = Et[:, 0, :] * np.sin(PHr[0]) + Ep[:, 0, :] * np.cos(PHr[0])
        e0 = Eco[:, 30]   # θ=0, φ=90
        print(pp, f, " ".join("%+.0f" % np.degrees(np.angle(e0[i] / e0[c])) for i in nb), " |", " ".join("%.2f" % abs(e0[i] / e0[c]) for i in nb))
