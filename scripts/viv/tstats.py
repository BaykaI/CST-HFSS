import sys
sys.path.insert(0, r"C:\WORK\viv")
from beam_stats import cut, stats
from pathlib import Path
for tag, pl, name in [("b00_1425", 0, "равномерное 0° E"), ("b00_1425", 90, "равномерное 0° H"),
                      ("t25_b00", 0, "Тейлор 25 0° E"), ("t25_b00", 90, "Тейлор 25 0° H"),
                      ("t30_b00", 0, "Тейлор 30 0° E"), ("t30_b00", 90, "Тейлор 30 0° H"),
                      ("t30_be30", 0, "Тейлор 30 30° E"), ("t30_bh30", 90, "Тейлор 30 30° H"),
                      ("t25_be30", 0, "Тейлор 25 30° E"), ("t25_bh30", 90, "Тейлор 25 30° H"),
                      ("t30_be15", 0, "Тейлор 30 15° E"), ("t30_bh15", 90, "Тейлор 30 15° H")]:
    if not Path(r"C:\WORK\viv\out\%s_cut.txt" % tag).exists():
        continue
    s = stats(*cut(tag, pl))
    print("%-20s G %.1f дБи  θ %g°  -3дБ %.1f°  УБЛ %.1f дБ (θ=%g°)" % (name, s["peak"], s["th"], s["bw3"], s["sll"], s["th_sll"]))
