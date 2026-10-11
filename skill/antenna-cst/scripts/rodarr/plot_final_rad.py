"""Final radiator figure: active VSWR of the rod element in an infinite linear array (final design)
and, for reference, in an infinite planar 12x12 mm lattice (shows E-plane scan blindness)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array\results"


def vswr(r):
    g = np.abs([complex(*v) for v in r["s11"]])
    return np.array(r["f"]), (1 + g) / (1 - g)


fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
lin = json.load(open(os.path.join(ROOT, "rl_final.json")))
for k, lab in (("0.0", "нормаль"), ("30.0", "сканирование 30° (H-пл.)")):
    f, v = vswr(lin[k]); ax[0].plot(f, v, label=lab)
ax[0].set_title("Излучатель в линейной решётке (итоговый вариант)")
fine = json.load(open(os.path.join(ROOT, "rc_best1fine.json")))["res"]
coarse = json.load(open(os.path.join(ROOT, "rc_best1.json")))["res"]
for src, k, lab in ((fine, "0.0,0.0", "нормаль"), (fine, "30.0,0.0", "30°, H-плоскость"),
                    (coarse, "30.0,90.0", "30°, E-плоскость (ослепление ~14.2 ГГц)")):
    f, v = vswr(src[k]); ax[1].plot(f, v, label=lab)
ax[1].set_title("Справочно: плоская решётка 12×12 мм, без диафрагмы")
for a in ax:
    a.axhline(1.25, color="r", ls="--", lw=1, label="КСВН 1.25")
    a.axvspan(13.585, 15.015, color="0.92", zorder=0)
    a.set_ylim(1, 2.0); a.grid(True); a.set_xlabel("f, ГГц"); a.set_ylabel("активный КСВН"); a.legend(fontsize=8)
plt.tight_layout()
out = os.path.join(ROOT, "FIG2_radiator_vswr.png")
plt.savefig(out, dpi=120)
print(out)
