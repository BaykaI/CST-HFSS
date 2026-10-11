import sys
sys.path.insert(0, r"C:\WORK\viv")
from beam_stats import cut, stats
for tag, pl, name in [("v2u_b00",0,"равном. 0° E"),("v2u_b00",90,"равном. 0° H"),("v2t_b00",0,"Т30 0° E"),("v2t_b00",90,"Т30 0° H"),
    ("v2t_be15",0,"Т30 15° E"),("v2t_bh15",90,"Т30 15° H"),("v2t_be30",0,"Т30 30° E"),("v2t_bh30",90,"Т30 30° H"),
    ("v2t_be30_135",0,"Т30 30° E 13.5"),("v2t_be30_15",0,"Т30 30° E 15"),("v2t_bh30_135",90,"Т30 30° H 13.5"),("v2t_bh30_15",90,"Т30 30° H 15")]:
    s = stats(*cut(tag, pl))
    print("%-16s G %.1f  θ %g  -3дБ %.1f  УБЛ %.1f (θ=%g)" % (name, s["peak"], s["th"], s["bw3"], s["sll"], s["th_sll"]))
