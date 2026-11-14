import lib
from lib import *
lib.P = r"C:\WORK\stacked15\opt\spB.cst"; lib.LOG = r"C:\WORK\stacked15\opt\scanB.jsonl"
for f in glob.glob(r"C:\WORK\stacked15\opt\spB\**\*.lok", recursive=True): os.remove(f)
de = ci.DesignEnvironment.new(); print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(lib.P); add_probe(prj); add_feedB(prj)
    for sp, cp, y in ((14.6, 15.0, -3.5), (14.6, 15.0, -2.0), (13.2, 14.0, -2.5), (12.0, 13.0, -2.5), (13.2, 12.5, -2.5), (13.2, 15.5, -2.5)):
        p = dict(SP_Low=sp, CP_Top=cp, c_bot=1.5, c_top=1.5, Y_Smesh=y)
        r = run(prj, p)
        print("SP=%.1f CP=%.1f Y=%.1f: %s" % (sp, cp, y, summ(r)), flush=True)
        np.savez(r"C:\WORK\stacked15\opt\scanB_%g_%g_%g.npz" % (sp, cp, y), f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"])
    prj.save()
finally:
    de.close()
print("ГОТОВО", flush=True)
