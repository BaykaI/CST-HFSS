import cst.interface as ci

for pid in ci.running_design_environments():
    try:
        de = ci.DesignEnvironment.connect(pid)
        print(pid, de.list_open_projects())
    except Exception as e:
        print(pid, "ошибка:", e)
