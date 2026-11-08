import sys, os
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
import array4, cst.interface
array4.FILES.update({1: "nf_A1.json", 2: "nf_A2.json", 3: "nf_A3.json", 4: "nf_A4.json"})
de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
p = os.path.join(array4.ROOT, "clover_array_nr.cst")
array4.build(de, path=p)
print("построено", p, flush=True)
