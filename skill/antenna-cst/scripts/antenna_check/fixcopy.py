p = r"C:\WORK\antenna_check\parrun.py"
s = open(p, encoding="utf-8").read()
s = s.replace(
 '    if d.is_dir(): shutil.copytree(d, dst.with_suffix(""), dirs_exist_ok=True)',
 '    if d.is_dir():\n'
 '        shutil.copytree(d, dst.with_suffix(""), dirs_exist_ok=True,\n'
 '                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))')
s = s.replace(
 'def run_parallel(CASES, OUT, nworkers=4):\n    OUT.mkdir(parents=True, exist_ok=True)',
 'def close_all():\n'
 '    """Nothing may hold the source project open while we copy it."""\n'
 '    for info in list(ci.running_design_environments()):\n'
 '        try:\n'
 '            ci.DesignEnvironment.connect(info).close()\n'
 '        except Exception:\n'
 '            pass\n'
 '    time.sleep(4)\n\n'
 'def run_parallel(CASES, OUT, nworkers=4):\n    OUT.mkdir(parents=True, exist_ok=True)\n    close_all()')
open(p, "w", encoding="utf-8").write(s)
print("ignore_patterns:", "ignore_patterns" in s, " close_all:", "def close_all" in s)
