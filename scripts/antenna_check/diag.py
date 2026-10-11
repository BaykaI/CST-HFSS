import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from lib_cst import get_project
de, prj = get_project()
print("project:", prj)
try:
    prj.schematic.execute_vba_code('Sub Main()\n  StoreParameter "L_feed", "49.0"\nEnd Sub\n', timeout=300)
    print("StoreParameter OK")
except Exception as e:
    print("FAIL:", str(e)[-600:])
