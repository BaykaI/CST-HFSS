# -*- coding: utf-8 -*-
"""Двусторонняя синхронизация репозитория HFSS-CST.microwaveModeling с основным ПК (работа с нескольких устройств):
  0) git pull --rebase --autostash — забрать правки с других устройств
  1) память Claude <-> skill/antenna-cst/references/memory: побеждает более новый файл (время правки на ПК
     против времени последнего коммита файла в git); новые файлы с обеих сторон копируются; ничего не удаляется
  2) рабочие скрипты C:\\WORK\\<проект>\\*.py -> skill/antenna-cst/scripts/<проект> (только добавление/обновление)
  3) библиотека: репозиторий -> «Антенны в продакшн» на рабочем столе (новее, /XO) и обратно, без Result/Temp, без /MIR
  4) git add / commit / push (без --force)
Удаление файлов — только явно (git rm) или списком EXCLUDE.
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
PROJECTS = ["viv12kv", "calkit", "rod143", "viv", "fps", "gsm80", "gsm125", "tee", "tee5", "gh_ant", "report_src", "dctest", "antenna_check"]


def git(*a, check=True, **kw):
    return subprocess.run(["git", "-C", str(REPO), *a], check=check, capture_output=True, text=True, encoding="utf-8", **kw)


def copy_new(src_dir, patterns, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for p in patterns:
        for f in src_dir.glob(p):
            t = dst / f.name
            if f.is_file() and (not t.exists() or f.stat().st_mtime > t.stat().st_mtime + 1):
                shutil.copy2(f, t)


def robo(src, dst):
    r = subprocess.run(["robocopy", str(src), str(dst), "/E", "/XO", "/XD", "Result", "Temp", "/XF", "*.lok", *EXCLUDE,
                        "/NFL", "/NDL", "/NJH", "/NJS", "/NP"], capture_output=True, text=True, encoding="cp866", errors="replace")
    if r.returncode >= 8:
        sys.exit("robocopy %s -> %s: ошибка %d" % (src, dst, r.returncode))


# 0) правки с других устройств
r = git("pull", "--rebase", "--autostash", "-q", "origin", "main", check=False)
if r.returncode != 0:
    sys.exit("git pull --rebase не прошёл (конфликт?) — разобрать вручную, ничего не затирать:\n" + r.stdout + r.stderr)
# 1) память — двусторонне по времени
md = SKILL / "references" / "memory"
md.mkdir(parents=True, exist_ok=True)
names = {f.name for f in MEM.glob("*.md")} | {f.name for f in md.glob("*.md")}
for n in sorted(names):
    a, b = MEM / n, md / n
    if a.exists() and not b.exists():
        shutil.copy2(a, b)
    elif b.exists() and not a.exists():
        shutil.copy2(b, a); print("память <- репозиторий (новый):", n)
    else:
        ct = git("log", "-1", "--format=%ct", "--", str(b.relative_to(REPO)), check=False).stdout.strip()
        t_repo = float(ct) if ct else 0.0
        if a.read_bytes() != b.read_bytes():
            if t_repo > a.stat().st_mtime:
                shutil.copy2(b, a); print("память <- репозиторий (новее):", n)
            else:
                shutil.copy2(a, b)
# 2) скрипты (только этот ПК -> репозиторий)
for pr in PROJECTS:
    if (WORK / pr).exists():
        copy_new(WORK / pr, ["*.py", "*.ps1", "*.md"], SKILL / "scripts" / pr)
copy_new(WORK / "patch24" / "thick_fr4", ["*.py"], SKILL / "scripts" / "patch24")
copy_new(WORK / "gh_ant" / "ants", ["*.py"], SKILL / "scripts" / "gh_ant" / "ants")
# 3) библиотека — в обе стороны, только новое/обновлённое
dst = REPO / "Антенны в продакшн"
robo(dst, LIB)
robo(LIB, dst)
# 4) git
msg = sys.argv[1] if len(sys.argv) > 1 else "Обновление %s" % datetime.date.today().strftime("%d.%m.%Y")
git("add", "-A")
if git("diff", "--cached", "--quiet", check=False).returncode == 0:
    print("изменений нет")
    sys.exit(0)
git("-c", "user.name=Константин", "-c", "user.email=noreply@local", "commit", "-q", "-m",
    msg + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
p = git("push", "-q", "origin", "main", check=False)
if p.returncode != 0:
    sys.exit("push не прошёл (кто-то успел отправить раньше?) — повторить запуск, без --force:\n" + p.stderr)
print("отправлено:", msg)
