"""Append the second matching diaphragm (params hi2, zi2) to a unit-cell project in a given CST instance."""
import sys
from cstlib import *
from geom import iris_vba
import rad_cell as rc
pid, suf = int(sys.argv[1]), sys.argv[2]
PRJ = rc.PRJ.replace(".cst", f"{suf}.cst")
de = cst.interface.DesignEnvironment.connect(pid)
prj = None
for p in de.list_open_projects():
    if os.path.normcase(p) == os.path.normcase(PRJ):
        prj = de.get_open_project(p)
    else:
        pr = de.get_open_project(p); pr.save(); pr.close()
prj = prj or de.open_project(PRJ)
prj.model3d.add_to_history("params iris2", 'MakeSureParameterExists "hi2", "0.02"\nMakeSureParameterExists "zi2", "13"')
prj.model3d.add_to_history("iris2", iris_vba("rad", "", "0", "rad:wg", "hi2", "zi2", "irisb"))
prj.save()
print("ok", PRJ, bbox(prj, "rad:irisbT"))
