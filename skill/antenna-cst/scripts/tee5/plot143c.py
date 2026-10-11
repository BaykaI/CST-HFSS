import sys
sys.path.insert(0, r"C:\WORK\tee5")
import t5
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=130)
names = {1: "порт 1, Н-плечо", 2: "порт 2, Е-плечо", 3: "порт 3, боковое", 4: "порт 4, боковое"}
for k in (1, 2, 3, 4):
    d = t5.load(r"C:\WORK\tee5\final143c\m40_L10_magnitudedb_S%d%d.txt" % (k, k))
    f = [x for x, _ in d]; v = [t5.vswr(s) for _, s in d]
    ax.plot(f, v, lw=2 if k < 4 else 1.2, ls="-" if k < 4 else "--", label=names[k])
ax.axhline(1.15, color="red", lw=1, ls=":")
ax.axvspan(13.9, 14.7, color="green", alpha=0.08)
ax.text(13.92, 1.153, "1,15", color="red", fontsize=9)
ax.set_xlim(13.5, 15.1); ax.set_ylim(1.0, 1.3)
ax.set_xlabel("частота, ГГц"); ax.set_ylabel("КСВН")
ax.set_title("Тройник 16×8, куб 35 мм, центр 14,3 ГГц (полоса 13,9–14,7, сетка 40, со штырём)")
ax.grid(alpha=0.3); ax.legend(loc="upper center")
fig.tight_layout(); fig.savefig(r"C:\WORK\tee5\final143c\КСВН_14.3ГГц_v2.png")
print("ok")
