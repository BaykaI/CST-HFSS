# -*- coding: utf-8 -*-
"""Шаги после расчётов (по одному DE за раз, с таймаутом и повтором):
  1) final_save: проекты с результатами в pkgcst/ + снимки модели и 3D-ДН;
  2) check_geom: сверка меди Gerber-геометрии с телами CST (производственная модель);
  3) make_bas50 + bas_check50: макросы для CST 2024 и их проверка в пустом проекте.
  post_steps.py <main_tag> [шаги через запятую: save,geom,bas]"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\WORK\prod\patch50")
PY = sys.executable
MAIN = sys.argv[1] if len(sys.argv) > 1 else "prod_ffm"
STEPS = (sys.argv[2] if len(sys.argv) > 2 else "save,geom,bas").split(",")
NAME, ORIGNAME = "Patch_Uslot_5.0-6.0GHz_KB6160", "Patch_Uslot_original_model"
env = dict(os.environ, PYTHONIOENCODING="utf-8")


def run(args, timeout, tries=3, check=None):
    for k in range(tries):
        p = subprocess.Popen([PY] + [str(a) for a in args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT))
        try:
            out, _ = p.communicate(timeout=timeout)
            txt = out.decode("utf-8", errors="replace")
            print(txt[-1500:], flush=True)
            if p.returncode == 0 and (check is None or check()):
                return True
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            print("  таймаут, перезапуск", args[0].name if hasattr(args[0], "name") else args[0], flush=True)
    return False


if "save" in STEPS:
    run([ROOT / "final_save.py", MAIN, NAME, "prod"], 1500, check=lambda: (ROOT / "pkgcst" / (NAME + ".cst")).exists())
    run([ROOT / "final_save.py", "orig", ORIGNAME], 900, check=lambda: (ROOT / "pkgcst" / (ORIGNAME + ".cst")).exists())
if "geom" in STEPS:
    run([ROOT / "check_geom.py", ROOT / "pkgcst" / (NAME + ".cst"), "prod"], 900)
if "bas" in STEPS:
    sys.path.insert(0, str(ROOT))
    import make_bas50
    for nm, ref, title in ((NAME, MAIN, "Patch 5.0-6.0 GHz two U-slots: PRODUCTION model"), (ORIGNAME, "orig", "Patch 5.0-6.0 GHz two U-slots: ORIGINAL model")):
        out = ROOT / "pkgcst" / (nm + "_build_CST2024.bas")
        info = make_bas50.make(ROOT / "pkgcst" / nm, out, title)
        print(nm, info, flush=True)
        run([ROOT / "bas_check50.py", out, ref, nm], 1200)
print("ШАГИ ГОТОВЫ", flush=True)
