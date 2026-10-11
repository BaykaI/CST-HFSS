import numpy as np
import os
ff = np.load(r"C:\WORK\viv\work\%s_ff_ff.npz" % os.environ.get("ARR_TAG", "arr8eA"))
th, ph, Et, Ep = ff["theta"], ff["phi"], ff["Et"], ff["Ep"]
print(Et.shape, th.shape)
c, s = np.cos(np.radians(ph)), np.sin(np.radians(ph))
N, D = 8, 11.505
idx = np.arange(64); x = (idx % 8 - 3.5) * D; y = (idx // 8 - 3.5) * D
for k, f in [(1, 14.25)]:
    for (t0, p0) in ((30, 45), (30, 0), (30, 90), (45, 45)):
        j = np.argmin((th - t0) ** 2 + ((ph - p0 + 180) % 360 - 180) ** 2)
        # центральный элемент
        e = 27
        co = Et[e, j] * c[j] - Ep[e, j] * s[j]; xp = Et[e, j] * s[j] + Ep[e, j] * c[j]
        # идеальная равноамплитудная решётка, фаза на луч
        kk = 2 * np.pi * f / 299.792458
        uu = np.sin(np.radians(t0)) * np.cos(np.radians(p0)); vv = np.sin(np.radians(t0)) * np.sin(np.radians(p0))
        w = np.exp(-1j * kk * (x * uu + y * vv))
        A = w @ Et; B = w @ Ep
        coA = A * c - B * s; xpA = A * s + B * c
        dip = np.sin(np.radians(p0)) * np.cos(np.radians(p0)) * (np.cos(np.radians(t0)) - 1) / (np.cos(np.radians(t0)) * np.cos(np.radians(p0))**2 + np.sin(np.radians(p0))**2)
        print("f %.2f (%2d,%2d): элемент кросс/со %6.1f дБ, решётка в луче %6.1f дБ, диполь %6.1f" % (
            f, t0, p0, 20*np.log10(abs(xp)/abs(co)), 20*np.log10(abs(xpA[j])/abs(coA[j])), 20*np.log10(abs(dip)+1e-9)))
