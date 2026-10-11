# -*- coding: utf-8 -*-
from pathlib import Path
import cst.interface as ci
TARGET = Path(r"C:\WORK\antenna_check\cst_run\A34_W125_rebuild.cst")
def get_project(target=TARGET):
    for info in ci.running_design_environments():
        try:
            de = ci.DesignEnvironment.connect(info)
        except Exception:
            continue
        for op in de.list_open_projects():
            if Path(op).name.lower() == Path(target).name.lower():
                return de, de.get_open_project(op)
    de = ci.DesignEnvironment()
    return de, de.open_project(str(target))
def run_vba(prj, body, outfile=None, timeout=600):
    prj.schematic.execute_vba_code(body, timeout=timeout)
    if outfile:
        return Path(outfile).read_text(encoding="utf-8", errors="replace")
