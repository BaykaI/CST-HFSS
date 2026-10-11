# -*- coding: utf-8 -*-
"""Обновление репозитория HFSS-CST.microwaveModeling с этого ПК:
  1) память Claude -> skill/antenna-cst/references/memory (зеркало)
  2) рабочие скрипты C:\\WORK\\<проект>\\*.py -> skill/antenna-cst/scripts/<проект>
  3) библиотека «Антенны в продакшн» -> «Антенны в продакшн/» без папок Result и Temp проектов CST (зеркало)
  4) git add / commit / push
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" update_repo.py ["сообщение коммита"]"""
import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
HOME = Path(os.environ["USERPROFILE"])
MEM = HOME / ".claude" / "projects" / "C--Users-----------" / "memory"
LIB = HOME / "Desktop" / "Антенны в продакшн"
WORK = Path(r"C:\WORK")
SKILL = REPO / "skill" / "antenna-cst"
EXCLUDE = ["Rusov_Russo_Smirnov_Solomonov_Few_Element_Dielectric_Rod_Antenna_Array_ENG (1).docx",   # не грузить (просьба 11.10)
           "Rusov_Russo_Smirnov_Solomonov_Few_Element_Dielectric_Rod_Antenna_Array_RUS.docx",
           "Ферритинг.docx"]
PROJECTS = ["viv12kv", "rod143", "viv", "fps", "gsm80", "gsm125", "tee", "tee5", "gh_ant", "report_src", "dctest", "antenna_check"]


def mirror_files(src_glob_dir, patterns, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for p in patterns:
        for f in src_glob_dir.glob(p):
            if f.is_file():
                shutil.copy2(f, dst / f.name)


# 1) память
md = SKILL / "references" / "memory"
if md.exists():
    shutil.rmtree(md)
mirror_files(MEM, ["*.md"], md)
# 2) скрипты
for pr in PROJECTS:
    if (WORK / pr).exists():
        mirror_files(WORK / pr, ["*.py", "*.ps1", "*.md"], SKILL / "scripts" / pr)
mirror_files(WORK / "patch24" / "thick_fr4", ["*.py"], SKILL / "scripts" / "patch24")
mirror_files(WORK / "gh_ant" / "ants", ["*.py"], SKILL / "scripts" / "gh_ant" / "ants")
# 3) библиотека: robocopy зеркалом без Result/Temp (тяжёлые результаты CST, восстанавливаются пересчётом)
dst = REPO / "Антенны в продакшн"
rc = subprocess.run(["robocopy", str(LIB), str(dst), "/MIR", "/XD", "Result", "Temp", "/XF", "*.lok", *EXCLUDE, "/NFL", "/NDL", "/NJH", "/NP"],
                    capture_output=True, text=True, encoding="cp866", errors="replace")
print(rc.stdout[-600:])
if rc.returncode >= 8:
    sys.exit("robocopy: ошибка %d" % rc.returncode)
# 4) git
msg = sys.argv[1] if len(sys.argv) > 1 else "Обновление %s" % datetime.date.today().strftime("%d.%m.%Y")
subprocess.run(["git", "-C", str(REPO), "add", "-A"], check=True)
if subprocess.run(["git", "-C", str(REPO), "diff", "--cached", "--quiet"]).returncode == 0:
    print("изменений нет")
    sys.exit(0)
subprocess.run(["git", "-C", str(REPO), "-c", "user.name=Константин", "-c", "user.email=noreply@local", "commit", "-q", "-m",
                msg + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], check=True)
subprocess.run(["git", "-C", str(REPO), "push", "-q", "origin", "main"], check=True)
print("отправлено:", msg)
