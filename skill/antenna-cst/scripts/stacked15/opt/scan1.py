from lib import *
de, prj = open_prj(); print("pid", de.pid(), flush=True)
try:
    add_probe(prj)
    for sp in (26.67, 20.0, 17.0, 15.5, 14.5):
        r = run(prj, dict(SP_Low=sp))
        print("SP_Low=%.2f  КСВН max(4,9–5,3)=%.2f  AR max(4,9–5,1)=%.1f  AR 4,9/5,0/5,1=%s  %s  %.0f с" % (sp, r["vmax"], r["armax"],
              "/".join("%.1f" % v for v in r["arp"].values()), r["sense"], r["t"]), flush=True)
        np.savez(r"C:\WORK\stacked15\opt\scan1_%g.npz" % sp, f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"])
    prj.save()
finally:
    de.close()
print("ГОТОВО")
