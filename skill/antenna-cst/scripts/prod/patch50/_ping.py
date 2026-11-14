import sys, time
sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L
t0 = time.time()
de = L.start_de()
print("DE", time.time() - t0, flush=True)
prj = de.new_mws()
print("new", time.time() - t0, flush=True)
L.vba(prj, '  StoreParameter "zz", "1"', 60)
print("vba", time.time() - t0, flush=True)
prj.close(); de.close()
print("ok", time.time() - t0, flush=True)
