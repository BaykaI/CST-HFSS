# -*- coding: utf-8 -*-
"""Графики по расчётам CST: S-параметры на торцах ячейки и извлечённые ε', tgδ.

python plots.py out.png tag1 [tag2 ...]   - сравнение вариантов (подписи = tag)
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(r"C:\WORK\diel\cst\runs")


def load(tag):
    d = ROOT / tag
    r = np.load(d / "res.npz")
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    e = np.load(d / "eps.npz") if (d / "eps.npz").exists() else None
    return r, m, e


def main(out, tags, title=None, labels=None):
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
    for k, tag in enumerate(tags):
        r, m, e = load(tag)
        lab = labels[k] if labels else tag
        f, Sc = r["f"], r["Sc"]
        ax[0, 0].plot(f, 20 * np.log10(np.abs(Sc[:, 0, 0]) + 1e-12), lw=1.2, label=lab, color="C%d" % k)
        loss = 1 - np.abs(Sc[:, 0, 0]) ** 2 - np.abs(Sc[:, 1, 0]) ** 2
        ax[0, 1].plot(f, 10 * np.log10(np.maximum(np.abs(loss), 1e-9)), lw=1.2, label=lab, color="C%d" % k)
        if e is not None:
            ax[1, 0].plot(f, e["eps_it"].real, lw=1.2, label=lab, color="C%d" % k)
            ax[1, 1].plot(f, -e["eps_it"].imag / e["eps_it"].real, lw=1.2, label=lab, color="C%d" % k)
    ax[0, 0].set_ylabel("|S11|, дБ (торцы ячейки)")
    ax[0, 1].set_ylabel("1-|S11|²-|S21|², дБ (потери+утечка)")
    ax[1, 0].set_ylabel("ε′ (итерационный)")
    ax[1, 1].set_ylabel("tg δ (итерационный)")
    for a_ in ax.flat:
        a_.grid(alpha=0.3)
        a_.set_xlabel("f, ГГц")
    ax[0, 0].legend(fontsize=8)
    if title:
        fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    print("график:", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
