import numpy as np
for p in range(1, 21):
    a = np.loadtxt(r"run/modes/p%d.txt" % p, skiprows=2)
    x, y = a[:, 0], a[:, 1]
    cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2
    i = np.argmin((x - cx) ** 2 + (y - cy) ** 2)
    Ex = a[i, 3] + 1j * a[i, 4]; Ey = a[i, 5] + 1j * a[i, 6]
    d = Ey if abs(Ey) > abs(Ex) else Ex
    print("port %2d: centre E = (%.0f%+.0fj, %.0f%+.0fj)  dominant %s phase %+.0f deg" % (p, Ex.real, Ex.imag, Ey.real, Ey.imag, "Ey" if d is Ey else "Ex", np.degrees(np.angle(d))))
