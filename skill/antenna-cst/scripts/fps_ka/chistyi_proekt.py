# -*- coding: utf-8 -*-
"""Чистая копия единого проекта для показа: только Maxwell pulse_10V и HFSS FV_faza_ot_impulsa, без изоляторов, штырей, винтов."""
from ansys.aedt.core import Hfss
NEW = r"C:\Users\koste\HFSS\FV_Faraday_Ka34_impuls10V_faza.aedt"
h = Hfss(project=r"C:\Users\koste\HFSS\FV_Faraday_Ka34_edinyi.aedt", design="FV_faza_ot_impulsa", version="2024.2",
         new_desktop=False, aedt_process_id=34852, close_on_exit=False)
h.save_project()
h.oproject.SaveAs(NEW, True)
h = Hfss(project=NEW, design="FV_faza_ot_impulsa", version="2024.2", new_desktop=False, aedt_process_id=34852, close_on_exit=False)
for d in ("pulse_dyn", "pulse_10V_trial"):
    try:
        h.oproject.DeleteDesign(d); print("удалён дизайн", d)
    except Exception as ex:
        print("дизайн", d, str(ex)[:60])
md = h.modeler
dl = [o for o in md.object_names if o.startswith(("izolyator", "shtyr", "vint"))]
md.delete(dl); print("удалены объекты:", dl)
for ds in ("$ds_M_Tp", "$ds_Mabs", "$ds_faza32", "$ds_faza34", "$ds_faza36", "$ds_M11"):
    try:
        h.oproject.DeleteDataset(ds); print("удалён датасет", ds)
    except Exception as ex:
        print("датасет", ds, "оставлен:", str(ex)[:40])
try:
    h.oproject.ChangeProperty(["NAME:AllTabs", ["NAME:ProjectVariableTab", ["NAME:PropServers", "ProjectVariables"],
                                                ["NAME:DeletedProps", "$M4pi"]]]); print("удалена переменная $M4pi")
except Exception as ex:
    print("$M4pi оставлена:", str(ex)[:40])
h.save_project()
h = Hfss(project=NEW, design="FV_faza_ot_impulsa", version="2024.2", new_desktop=False, aedt_process_id=34852, close_on_exit=False)
print("дизайны:", h.design_list); print("датасеты:", list(h.project_datasets.keys()))
print("переменные:", h.variable_manager.project_variable_names)
print("отчёты:", h.post.all_report_names)
