# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv
P = json.load(open(sys.argv[1], encoding="utf-8"))["P"]
FF = [float(x) for x in sys.argv[4].split(",")]
de = vv.start_de()
for mesh in sys.argv[3].split(","):
    o = vv.run(de, P, "%s_%s" % (sys.argv[2], mesh), ff_freqs=FF, mesh=mesh)
    print(json.dumps(dict(mesh=mesh, vmax=o["vswr_max_band"], band17=o["band17"], eff=o["eff"], g=o["gmax_dbi"],
                          t=o["t_min"], zl=o["zline"]), ensure_ascii=False), flush=True)
