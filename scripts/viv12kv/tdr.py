# -*- coding: utf-8 -*-
"""Рефлектометрия во временной области (импульсная характеристика Г(t)) по S11 в плоскости y = 0, 50 Ом.
Позволяет увидеть, откуда приходят отражения: t -> путь c*t/2 (в воздухе)."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

tags = sys.argv[1].split(",")
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\WORK\viv12kv\pics_tdr.png"
fig, ax = plt.subplots(2, 1, figsize=(10, 8))
for tag in tags:
    r = np.load(r"C:\WORK\viv12kv\runs\%s\res.npz" % tag)
    f, g = r["f"], r["s50"]
    sel = (f >= 0.15) & (f <= 5.0)
    f, g = f[sel], g[sel]
    df = 0.002
    fu = np.arange(0, 5.0 + df / 2, df)
    gu = np.interp(fu, f, g.real) + 1j * np.interp(fu, f, g.imag)
    gu[fu < f[0]] = 0
    w = np.zeros_like(fu)                    # окно: Кайзер по полосе 0,15..5 ГГц
    m = (fu >= 0.15) & (fu <= 5.0)
    w[m] = np.kaiser(m.sum(), 6)
    spec = gu * w
    N = 8192 * 4
    h = np.fft.irfft(np.concatenate([spec, np.zeros(N // 2 + 1 - len(spec))]), n=N) * N * df / w[m].sum() / df * 2
    t = np.arange(N) / (N * df)              # нс
    keep = t < 8
    d = 299.792458 * t / 2                   # мм пути в одну сторону (воздух)
    ax[0].plot(d[keep], h[keep], lw=1, label=tag)
    ax[1].plot(fu[m], 20 * np.log10(np.abs(gu[m]) + 1e-9), lw=1, label=tag)
ax[0].set_xlabel("расстояние от плоскости питания (в воздухе), мм"); ax[0].set_ylabel("Г(t), отн.")
ax[0].grid(alpha=0.3); ax[0].legend()
ax[0].set_title("Временная рефлектометрия: где возникают отражения")
for yv, lab in ((240, "конец PLA"), (480, "раскрыв y=480"), (324, "угол лапы y=324")):
    ax[0].axvline(yv, color="k", ls=":", lw=0.8)
    ax[0].text(yv, ax[0].get_ylim()[1] * 0.9, lab, rotation=90, va="top", fontsize=8)
ax[1].set_xlabel("f, ГГц"); ax[1].set_ylabel("|S11|, дБ (50 Ом, y = 0)"); ax[1].grid(alpha=0.3); ax[1].legend()
fig.tight_layout()
fig.savefig(out, dpi=100)
print("сохранено", out)
