import numpy as np
for p in range(1, 21):
    a = np.loadtxt(r"run/A_modes/p%d.txt" % p, skiprows=2)
    Ex = a[:, 3] + 1j * a[:, 4]; Ey = a[:, 5] + 1j * a[:, 6]
    # фаза общая: берём действительную ориентацию через ковариацию
    sx, sy = (abs(Ex) ** 2).sum(), (abs(Ey) ** 2).sum()
    cxy = (Ex * np.conj(Ey)).sum().real
    ang = 0.5 * np.degrees(np.arctan2(2 * cxy, sx - sy))
    print("порт %2d: доля Ex %.3f, Ey %.3f, ориентация E %+6.1f° от оси x" % (p, sx / (sx + sy), sy / (sx + sy), ang))
