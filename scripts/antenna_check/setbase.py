import cst.interface as ci
de = ci.DesignEnvironment()
prj = de.open_project(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
prj.schematic.execute_vba_code(
  'Sub Main()\n'
  '  StoreParameter "x_par_base", "24"\n'
  '  StoreParameter "x_par0", "x_par_base"\n'   # independent of the CPW return arm
  '  StoreParameter "z_par0", "0"\n'            # start at the board base, on the ground disc
  '  StoreParameter "alpha_par", "0"\n'         # straight up
  '  StoreParameter "L_par", "48"\n'
  '  RebuildOnParametricChange False, False\nEnd Sub\n', timeout=1800)
prj.save(); print("крепление перенесено на основание")
de.close()
