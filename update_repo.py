# -*- coding: utf-8 -*-
"""Двусторонняя синхронизация репозитория HFSS-CST.microwaveModeling с основным ПК (работа с нескольких устройств):
  0) git pull --rebase --autostash — забрать правки с других устройств
  1) память Claude <-> skill/antenna-cst/references/memory: побеждает более новый файл (время правки на ПК
     против времени последнего коммита файла в git); новые файлы с обеих сторон копируются; ничего не удаляется
  2) рабочие скрипты C:\\WORK\\<проект>\\*.py -> skill/antenna-cst/scripts/<проект> (только добавление/обновление)
  3) библиотека: перемещения/удаления по library_moves.json (и в репозитории, и на этом ПК; вытесненное - в «…_резерв»),
     затем репозиторий -> «Антенны в продакшн» на рабочем столе (новее, /XO) и обратно, без Result/Temp, без /MIR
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
_SELF = Path(__file__).read_bytes()
HOME = Path(os.environ["USERPROFILE"])
MEM = HOME / ".claude" / "projects" / "C--Users-----------" / "memory"
LIB = HOME / "Desktop" / "Антенны в продакшн"
WORK = Path(r"C:\WORK")
SKILL = REPO / "skill" / "antenna-cst"
EXCLUDE = ["Rusov_Russo_Smirnov_Solomonov_Few_Element_Dielectric_Rod_Antenna_Array_ENG (1).docx",   # не грузить (просьба 11.10)
           "Rusov_Russo_Smirnov_Solomonov_Few_Element_Dielectric_Rod_Antenna_Array_RUS.docx",
           "Ферритинг.docx"]
PROJECTS = ["viv12kv", "calkit", "gostlib", "array_restore", "gost_redo", "rod143", "viv", "fps", "gsm80", "gsm125", "tee", "tee5", "gh_ant", "report_src", "dctest", "antenna_check", "gnss_helix", "clover4", "viv7kv"]


def git(*a, check=True, **kw):
    return subprocess.run(["git", "-C", str(REPO), *a], check=check, capture_output=True, text=True, encoding="utf-8", **kw)


NOSYNC = ("secrets", "credentials", ".env", ".local.", "wifi_local", "channel_key")   # пароли Wi-Fi, ключи каналов - никогда
NEVER = {n.lower() for n in EXCLUDE} | {"ref.docx"}                                    # документы, которые не выгружаются
LIMIT_MB = 95.0                                                                      # лимит GitHub 100 МБ на файл


def blocked(name):
    n = name.lower()
    return n in NEVER or any(k in n for k in NOSYNC)


def copy_new(src_dir, patterns, dst, max_mb=LIMIT_MB):
    """Только добавление/обновление (новее на 1 с); имена из NOSYNC/NEVER и файлы крупнее max_mb пропускаются;
    занятый другим процессом файл пропускается с сообщением (параллельные расчёты и агенты не мешают выгрузке)."""
    for p in patterns:
        for f in src_dir.glob(p):
            try:
                if not f.is_file() or blocked(f.name) or f.stat().st_size > max_mb * 1e6:
                    continue
                t = dst / f.name
                if not t.exists() or f.stat().st_mtime > t.stat().st_mtime + 1:
                    dst.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, t)
            except OSError as e:
                print("пропущен (занят?):", f, e)


HEAVY = {"runs", "result", "temp", "__pycache__", "claims", "pkg_test_out", "pkg_test", ".git", "target", "arr", "shots",
         "export_3d"}


def copy_tree(src, patterns, dst, max_mb=2.0):
    """Рекурсивный copy_new: без папок расчётов (HEAVY) и без папок проектов CST (папка рядом с одноимённым .cst)."""
    if not src.exists():
        return
    for d, dirs, _ in os.walk(src):
        d = Path(d)
        dirs[:] = [x for x in dirs if x.lower() not in HEAVY and not (d / (x + ".cst")).exists()]
        copy_new(d, patterns, dst / d.relative_to(src), max_mb)


def robo(src, dst):
    r = subprocess.run(["robocopy", str(src), str(dst), "/E", "/XO", "/XD", "Result", "Temp", "/XF", "*.lok", *EXCLUDE,
                        "/R:2", "/W:2", "/NFL", "/NDL", "/NJH", "/NJS", "/NP"], capture_output=True, text=True, encoding="cp866", errors="replace")
    if r.returncode >= 8:
        sys.exit("robocopy %s -> %s: ошибка %d" % (src, dst, r.returncode))


def apply_moves(lib):
    """library_moves.json в корне репозитория: {"moves": [[старый, новый], ...], "deleted": [путь, ...]} - пути относительно
    папки библиотеки. Применяется и к библиотеке этого устройства, и к копии в репозитории: старое -> новое (если нового ещё
    нет); если новое уже есть - старая копия (и всё из "deleted") уходит в резерв «<папка>_резерв» рядом (в репозитории -
    просто удаляется, история остаётся в git). Без этого двусторонний robocopy без удалений вернул бы перенесённое/удалённое."""
    import json
    fn = REPO / "library_moves.json"
    if not fn.exists() or not lib.exists():
        return
    J = json.loads(fn.read_text(encoding="utf-8"))
    in_repo = REPO in lib.parents
    bak = lib.parent / (lib.name + "_резерв")

    def drop(p):
        if in_repo:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
            print("репозиторий: убрано", p.relative_to(lib))
            return
        t = bak / p.relative_to(lib)
        if t.exists():
            t = t.with_name(t.name + "_" + datetime.datetime.now().strftime("%Y%m%d%H%M%S"))
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(t))
        print("библиотека: в резерв", p.relative_to(lib))

    for old, new in J.get("moves", []):
        po, pn = lib / old, lib / new
        if po.exists():
            if not pn.exists():
                pn.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(po), str(pn))
                print("перенесено:", old, "->", new)
            else:
                drop(po)
    for rel in J.get("deleted", []):
        p = lib / rel
        if p.exists():
            drop(p)


# 0) правки с других устройств
r = git("pull", "--rebase", "--autostash", "-q", "origin", "main", check=False)
if r.returncode != 0:
    sys.exit("git pull --rebase не прошёл (конфликт?) — разобрать вручную, ничего не затирать:\n" + r.stdout + r.stderr)
if os.environ.get("UPDATE_REPO_REEXEC") != "1" and Path(__file__).read_bytes() != _SELF:   # pull принёс новую версию
    os.environ["UPDATE_REPO_REEXEC"] = "1"
    sys.exit(subprocess.run([sys.executable, __file__, *sys.argv[1:]]).returncode)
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
copy_new(WORK / "gnss_helix" / "pkg", ["*.py"], SKILL / "scripts" / "gnss_helix" / "pkg")
copy_new(WORK / "stacked15" / "ms", ["*.py"], SKILL / "scripts" / "stacked15" / "ms")
copy_new(WORK / "stacked15" / "pkg_gen", ["*.py"], SKILL / "scripts" / "stacked15" / "pkg_gen")
copy_new(WORK / "stacked15", ["*.py"], SKILL / "scripts" / "stacked15")
copy_new(WORK / "viv7kv" / "parts", ["*.py"], SKILL / "scripts" / "viv7kv" / "parts")
copy_new(WORK / "viv7kv" / "pkg", ["*.py", "*.json", "*.txt"], SKILL / "scripts" / "viv7kv" / "pkg")
# 14.11.2026: всё, что раньше не попадало в репозиторий (только исходники; результаты расчётов, проекты CST, бинарники - нет)
SRC = ["*.py", "*.ps1", "*.sh", "*.md", "*.rs", "*.toml", "*.c", "*.h", "*.bas", "*.patch"]
EXTRA = ["bilet15", "reshetca7", "reshetca7/package", "reshetca7/paper", "reshetca7/отчёт_правка/v2",
         "reshetca62", "reshetca62/pkg", "reshetca62/paper", "reshetca2", "reshetca2/pkg", "reshetca2/paper",
         "prod", "prod/patch22", "prod/patch50", "prod/viv24",
         "diel", "diel/cst", "diel/stand_ctrl", "diel/stand_ctrl/stand_fw", "diel/stand_ctrl/stand_fw/src",
         "diel/stand_ctrl/stand_fw/.cargo",
         "valknut", "valknut/pkg", "tees_pkg", "tees_pkg/t143", "tees_pkg/v5", "clover4/pkg",
         "patch24/capfeed", "patch24/slotted", "patch24/stacked", "patch24/suspended", "stacked15/opt",
         "gost_redo/calkit", "gost_redo/gh_ant", "gost_redo/patch24", "gost_redo/prod", "gost_redo/rodarr",
         "gost_redo/rodarr/pkg", "gost_redo/rodarr/pkg/lib", "gost_redo/tees",
         "eeg/hw_170x120/gen", "eeg/hw/gen", "eeg/accessories", "meteo_stm32/gen",
         "boat/kd", "boat/carrier", "boat/v4", "boat/boat-alarm", "boat/boat-alarm/src", "boat/boat-alarm/.cargo",
         "boat/lis-spi", "boat/lis-spi/src", "boat/lis-test", "boat/lis-test/src",
         "esp-rs/wbmp", "esp-rs/wbmp/src", "esp-rs/wbmp/src/bin", "esp-rs/wbmp/host", "esp-rs/wbmp/hw/gen", "esp-rs/wbmp/.cargo",
         "esp-rs/bluepill-blink", "esp-rs/bluepill-blink/src", "esp-rs/bluepill-console", "esp-rs/bluepill-console/src",
         "esp-rs/hello", "esp-rs/hello/src", "esp-rs/hello/src/bin", "daplink_build",
         "watch_lh710/hw/gen", "watch_lh710/tools", "shirma", "pres_claude_cst", "practice_report",
         "au3cal", "netlog", "piere_pres", "rusov_review", "clover4_review",
         "viv20", "viv20/pkg", "starlink_mini", "starlink_mini/cst", "starlink_mini/cst/results",
         # 24.11.2026: метаповерхности к патчу 2,45, микростатья, вырезание фона на фото, проверка ячейки Starlink, макросы viv20
         "patch24/meta", "patch24/meta/pkg", "patch24/paper_air", "patch24/photo_2026-11", "patch24/photo_2026-11/digitize",
         "starlink_mini/cst/audit_23nov", "starlink_mini/cst/research", "viv20/pkg/bascheck"]
for rel in EXTRA:
    src = WORK / rel
    if src.exists():
        dst = SKILL / "scripts" / rel
        copy_new(src, SRC, dst)
        for f in dst.glob("*"):
            if any(k in f.name.lower() for k in NOSYNC):
                f.unlink()
# 24.11.2026: папки со своим набором шаблонов (данные вариантов, отчёты, рисунки, готовая статья) - (папка, шаблоны, предел МБ);
# папки расчётов runs/claims/pkg_test_out/arr/shots/export_3d и проекты CST сюда не идут
EXTRA_PAT = [("patch24/meta", ["*.json", "*.txt"], 1.0),                       # стартовые и лучшие точки, итоги, отчёты
             ("patch24/meta/pkg", ["*.json", "*.txt"], 1.0),                   # kit_*.json и отчёты генераторов пакета
             ("patch24/meta/pkg_test_out/final", ["*.json", "*.txt"], 1.0),    # только отчёты проверок верхнего уровня
             ("patch24/paper_air/data", ["facts.json", "МЕРИТЬ_ДН_README.txt"], 1.0),
             ("patch24/paper_air/figs", ["*.png"], 5.0),
             ("patch24/paper_air/out", ["*.docx", "*.pdf"], 20.0),
             ("patch24/photo_2026-11", ["*.json"], 1.0),
             ("lange/fig", ["*.png"], 5.0),                                    # графики и сводный лист моста Ланге
             ("lange/results", ["mini_mask_fd*.s4p", "mini_short_fd*.s4p", "mini_fold_fd*.s4p", "fx_*.s4p", "ref_fd*.s4p",
                                "ref_td*.s4p", "alt_s085*.s4p", "*.csv"], 2.0),    # S-параметры только итоговых расчётов (11 МБ)
             ("starlink_mini/cst/results", ["*.json"], 1.0),
             ("starlink_mini/cst/slides_preview", ["*.png"], 5.0)]
for rel, pats, mb in EXTRA_PAT:
    if (WORK / rel).exists():
        copy_new(WORK / rel, pats, SKILL / "scripts" / rel, mb)
copy_tree(WORK / "patch24" / "meta" / "panel", SRC + ["*.json", "*.txt", "*.png"], SKILL / "scripts" / "patch24" / "meta" / "panel")
copy_tree(WORK / "patch24" / "meta" / "panel_k", SRC + ["*.json", "*.txt", "*.png"], SKILL / "scripts" / "patch24" / "meta" / "panel_k")   # модель связанных резонаторов МП-1 (25.11)
copy_tree(WORK / "lange", SRC + ["*.json"], SKILL / "scripts" / "lange")    # мост Ланге (начат 24.11), без проектов CST
# 3) библиотека — сначала перемещения/удаления из library_moves.json (общие для всех устройств), затем в обе стороны
dst = REPO / "Антенны в продакшн"
apply_moves(dst)
apply_moves(LIB)
robo(dst, LIB)
robo(LIB, dst)
# 4) git
msg = sys.argv[1] if len(sys.argv) > 1 else "Обновление %s" % datetime.date.today().strftime("%d.%m.%Y")
git("add", "-A")
if git("diff", "--cached", "--quiet", check=False).returncode == 0:
    print("изменений нет")
    sys.exit(0)
staged = [n for n in git("diff", "--cached", "--name-only", "-z", "--diff-filter=AM").stdout.split("\0") if n]
bad = [n for n in staged if blocked(Path(n).name) or ((REPO / n).is_file() and (REPO / n).stat().st_size > LIMIT_MB * 1e6)]
if bad:                                                # запрещённое имя или файл крупнее лимита GitHub: не отправлять
    git("reset", "-q")
    sys.exit("в индекс попали запрещённые или слишком большие файлы, коммит отменён (файлы убрать вручную):\n" + "\n".join(bad))
if os.environ.get("UPDATE_REPO_STAGE_ONLY") == "1":    # проверка перед отправкой: git diff --cached, затем обычный запуск
    print("в индексе %d файлов, коммит и отправка не выполнялись (UPDATE_REPO_STAGE_ONLY=1)" % len(staged))
    sys.exit(0)
git("-c", "user.name=Константин", "-c", "user.email=noreply@local", "commit", "-q", "-m",
    msg if "Co-Authored-By:" in msg                     # строку соавторства передаёт вызывающий (своя модель)
    else msg + "\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>")
p = git("push", "-q", "origin", "main", check=False)
if p.returncode != 0:
    sys.exit("push не прошёл (кто-то успел отправить раньше?) — повторить запуск, без --force:\n" + p.stderr)
print("отправлено:", msg)
