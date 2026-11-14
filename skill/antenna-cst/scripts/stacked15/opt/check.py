import lib, shutil
from lib import *
lib.P = r"C:\WORK\stacked15\opt\chk.cst"; lib.LOG = r"C:\WORK\stacked15\opt\chk.jsonl"
shutil.rmtree(r"C:\WORK\stacked15\opt\chk", ignore_errors=True)
shutil.copytree(r"C:\WORK\stacked15\orig\1,5\Stacked Patch 1,5", r"C:\WORK\stacked15\opt\chk")
shutil.copy(r"C:\WORK\stacked15\orig\1,5\Stacked Patch 1,5.cst", lib.P)
de = ci.DesignEnvironment.new(); print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(lib.P); add_probe(prj)
    for sp in (20.0, 26.67):
        r = run(prj, dict(SP_Low=sp)); print("SP_Low=%.2f КСВН≤%.2f AR %s" % (sp, r["vmax"], r["arp"]), flush=True)
finally:
    de.close()
print("ГОТОВО")
