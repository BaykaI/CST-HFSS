import sys; sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
import array4, cst.interface
array4.FILES.update({1: "final_A1.json", 2: "final_A2.json", 3: "final_A3.json", 4: "final_A4.json"})
de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
array4.build(de, path=array4.PRJ.replace("clover_array4", "clover_array4_final"))
print("построено")
