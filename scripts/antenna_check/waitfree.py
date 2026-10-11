import sys, time; sys.path.insert(0, r"C:\WORK\antenna_check")
from lib_cst import get_project
de, prj = get_project()
t0 = time.time()
while time.time() - t0 < 2400:
    try:
        prj.schematic.execute_vba_code('Sub Main()\n  StoreParameter "L_feed", "49.0"\nEnd Sub\n', timeout=300)
        print("solver idle after %.1f min" % ((time.time()-t0)/60)); sys.exit(0)
    except Exception as e:
        if "solver is running" not in str(e):
            print("other error:", str(e)[-300:]); sys.exit(1)
        time.sleep(20)
print("still busy after 40 min"); sys.exit(2)
