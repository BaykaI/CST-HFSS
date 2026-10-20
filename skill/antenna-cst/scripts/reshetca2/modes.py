import sys, os, glob
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci
P = r"C:\Users\koste\HFSS\reshetca2_review\run\r2.cst"
OUT = r"C:\Users\koste\HFSS\reshetca2_review\run\modes"
os.makedirs(OUT, exist_ok=True)
old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new(); de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(P)
V = lambda c, t=1800: prj.model3d._execute_vba_code("Sub Main\n" + c + "\nEnd Sub", timeout=t)
V('With Solver\n.CalculateModesOnly "True"\nEnd With')
prj.model3d.run_solver()
for p in range(1, 21):
    fn = os.path.join(OUT, "p%d.txt" % p)
    V('SelectTreeItem "2D/3D Results\Port Modes\Port%d\e1"\nWith ASCIIExport\n.Reset\n.FileName "%s"\n.Mode "FixedNumber"\n.Step 31\n.Execute\nEnd With' % (p, fn), 300)
V('With Solver\n.CalculateModesOnly "False"\nEnd With')
prj.save(); prj.close(); de.close()
print(sorted(os.listdir(OUT)))
