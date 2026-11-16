# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv
P0 = dict(vv.DEFAULT); P0.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
grid = json.loads(sys.argv[3])
de = vv.start_de()
for i, gp in enumerate(grid):
    P = dict(P0); P.update(gp)
    o = vv.run(de, P, "%s_%02d" % (sys.argv[2], i), mesh="fd")
    print(json.dumps(dict(gp=gp, vmax=o["vswr_max_band"], band17=o["band17"]), ensure_ascii=False), flush=True)
