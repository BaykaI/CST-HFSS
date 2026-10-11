# -*- coding: utf-8 -*-
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
from pathlib import Path
R = Path(r"C:\WORK\gsm80\dip\runs")
G = Path(r"C:\WORK\gsm125")
rd = lambda p: np.array([float(l.strip().replace(",", ".")) for l in open(p) if l.strip()])
fig = plt.figure(figsize=(17, 11))
for i, (nm, tit) in enumerate((("cst_top.png", "Модель CST, верхний слой (сетка 5 мм): слева холодное плечо (сплошное),\nсправа пластина, полоска B3 и шейка; слева торцевой SMA"),
                               ("cst_bottom.png", "Нижний слой (вид снизу): микрополоска от SMA к переходному отверстию"))):
    a = fig.add_axes([0.01 + 0.5 * i, 0.55, 0.48, 0.40]); a.imshow(Image.open(G / nm).crop((60, 140, 1540, 860))); a.axis("off"); a.set_title(tit, fontsize=10)
a = fig.add_axes([0.05, 0.07, 0.40, 0.40])
for t, lab, st in (("sma_dbg", "с разъёмом SMA (модель корпуса и жилы)", dict(lw=2.4, color="#1f5fbf")), ("sma_chk_noSMA", "без разъёма (порт у края платы)", dict(lw=1.2, ls="--", color="#e8871e"))):
    d = np.load(R / t / "s11.npz"); g = np.abs(d["s11"]); v = (1 + g) / (1 - np.minimum(g, 0.999))
    a.plot(d["f"] * 1e3, v, label=lab, **st)
for lo, hi, n in ((880, 960, "B8"), (1710, 1880, "B3")):
    a.axvspan(lo, hi, color="#ddd", lw=0); a.text((lo + hi) / 2, 1.07, n, ha="center", fontsize=10, weight="bold")
a.axhline(1.5, color="#c0392b", ls="--", lw=1); a.text(620, 1.53, "КСВН 1,5", color="#c0392b", fontsize=9)
a.set_xlim(600, 2300); a.set_ylim(1, 4); a.grid(alpha=0.3); a.set_xlabel("Частота, МГц"); a.set_ylabel("КСВН"); a.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.40, 1.0))
eff = json.load(open(R / "sma_dbg" / "metrics.json", encoding="utf-8"))["eff"]
e8 = [eff[k][1] for k in ("0.880", "0.920", "0.960")]; e3 = [eff[k][1] for k in ("1.710", "1.795", "1.880")]
a.set_title("КСВН: B8 ≤ 1,41, B3 ≤ 1,30 (без согласующих деталей)\nполный КПД: B8 %d–%d%%, B3 %d–%d%%" % (100 * min(e8), 100 * max(e8), 100 * min(e3), 100 * max(e3)), fontsize=10)
th = np.arange(0, 181, 3)
for j, (fr, nm) in enumerate(((0.92, "920 МГц"), (1.795, "1795 МГц"))):
    a = fig.add_axes([0.495 + 0.265 * j, 0.08, 0.20, 0.36], projection="polar")
    gmax = -99
    for ph, col, lab in ((0, "#1f5fbf", "φ=0° (вдоль платы)"), (90, "#e8871e", "φ=90° (поперёк платы)")):
        v = rd(G / ("ff_%g_%d.txt" % (fr, ph))); n = len(th)
        g1, g2 = 10 * np.log10(np.maximum(v[:n], 1e-4)), 10 * np.log10(np.maximum(v[n:], 1e-4))
        ang = np.r_[np.radians(th), 2 * np.pi - np.radians(th[::-1])]; gg = np.r_[g1, g2[::-1]]
        gmax = max(gmax, gg.max())
        a.plot(ang, np.maximum(gg, -20), color=col, lw=2, label=lab)
    a.set_theta_zero_location("N"); a.set_theta_direction(-1); a.set_rlim(-20, 5); a.set_rticks([-20, -10, 0]); a.set_thetagrids(range(0, 360, 45)); a.tick_params(labelsize=8)
    a.set_title("ДН %s, реализ. усиление, дБи\n(θ от нормали к плате), макс. %.1f дБи" % (nm, gmax), fontsize=10, pad=14)
    if j == 0:
        a.legend(fontsize=8, loc="upper center", bbox_to_anchor=(1.15, -0.06), ncol=2)
fig.suptitle("Печатный диполь B8+B3, 120×60 мм, FR4 1,0 мм, 2 слоя, только медь, торцевой SMA (расчёт CST)", fontsize=13)
fig.savefig(G / "sleeve_now2.png", dpi=95); print("ok", e8, e3)
