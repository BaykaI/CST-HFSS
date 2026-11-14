import sys, json
sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib
V, F = v7lib.V, v7lib.F
P = json.load(open(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3\metrics.json", encoding="utf-8"))["params"]
full = dict(F.FBASE); full.update(P); Q = dict(full); Q["Lext"] = 0.0
pr = V.arm_outline(Q)
print(len(pr)); print(V.extrude_pts("armR", "PEC", pr, "-t/2", "t")[:420])
print({k: round(full[k], 4) for k in ("xe", "xg", "yh", "R", "Q", "xa", "xc", "yd", "t", "ro", "rd", "ri")})
