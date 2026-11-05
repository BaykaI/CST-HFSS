from ms import *
P = D + r"\ms.cst"
for f in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(f)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
try:
    prj = de.new_mws()
    prj.save(P)
    build(prj)
    prj.save()
    for p in ({}, dict(Lp=12.5), dict(Lp=10.5)):
        r = run(prj, P, p, D + r"\runs.jsonl")
        print(p, line(r), flush=True)
        print("   AR по частотам:", {k: round(v, 1) for k, v in r["arp"].items()}, flush=True)
        np.savez(D + r"\first_%s.npz" % ("_".join("%s%g" % kv for kv in p.items()) or "base"), f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"])
finally:
    de.close()
print("ГОТОВО")
