# -*- coding: utf-8 -*-
"""Раскладка «Антенны в продакшн» по группам + русские имена + удаление дублей/устаревших файлов.
Пишет library_moves.json в корень репозитория (его применяет update_repo.py на ВСЕХ устройствах).
python reorg_library.py          - план (ничего не меняет)
python reorg_library.py --apply  - записать library_moves.json (перенос выполнит update_repo.py)"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
LIB = Path.home() / "Desktop" / "Антенны в продакшн"
REPO = Path(r"C:\WORK\claude_skill\antenna-cst")
GR = Path(r"C:\WORK\gost_redo")

WG = "!Элементы волноводного тракта"
RENAME = {   # латинские/служебные имена -> русские по стандарту «конструкция_особенности_материал_f1-f2ГГц_f0ГГц»
    "GSM_B8B3_dipol_100x40": "Диполь_печатный_B8-B3_100x40_торцевой_SMA_FR4_0.88-0.96_1.71-1.88ГГц",
    "GSM_B8B3_dipol_128x60": "Диполь_печатный_B8-B3_128x60_торцевой_SMA_FR4_0.88-0.96_1.71-1.88ГГц",
    "Patch_Uslot_2.2-2.9GHz_KB6160": "Патч_две_U-щели_2платы_стойки8_FR4_KB-6160_2.2-2.9ГГц",
    "Patch_Uslot_5.0-6.0GHz_KB6160": "Патч_две_U-щели_2платы_зазор3_FR4_KB-6160_5.0-6.0ГГц",
    "Rod_ABS_14.3GHz_WG16x8-D16": "Стержень_ABS_профиль_Цукера_волновод16x8_D16_14.3ГГц",
    "Rod_ABS_34GHz_статья": "Стержень_ABS_по_статье_Русова_34ГГц",
    "Vivaldi_2.4GHz_91x171": "Вивальди_антиподная_91x171_FR4_2.3-2.5ГГц_2.4ГГц",
    "package_rezonit": "Патч_КП_правая_срезанные_углы_пакет5плат_FR4_Резонит_2.4-2.5ГГц_2.45ГГц",
    "package_td12": "Патч_КП_правая_срезанные_углы_пакет_FR4_верх1.2_2.4-2.5ГГц_2.45ГГц",
}
DUPES = ["package_air", "package_air_LHCP"]       # устаревшие копии «Патч_КП_правая/левая_..._воздух_2платы» (до 11.10)
KEEP_ROOT = {"!На обработку", WG}


def group(name):
    n = name
    if n.startswith(("ФВ_",)):
        return WG
    if n.startswith(("Решётка_", "ФАР_")):
        return "Решётки"
    if n.startswith(("Стержень_", "Излучатель_стержень_")):
        return "Диэлектрические"
    if n.startswith("Патч"):
        return "Патчи"
    if n.startswith("Вивальди"):
        return "Вивальди"
    if n.startswith(("Диполь", "Монополь")):
        return "Диполи_и_монополи"
    if n.startswith("Рупор"):
        return "Рупоры"
    if n.startswith("Щелев"):
        return "Щелевые"
    return None


def main(apply):
    moves, deleted, unknown = [], [], []
    for d in sorted(LIB.iterdir()):
        if not d.is_dir() or d.name in KEEP_ROOT or d.name in ("Патчи", "Решётки", "Диэлектрические", "Вивальди",
                                                                "Диполи_и_монополи", "Рупоры", "Щелевые"):
            continue
        if d.name in DUPES:
            deleted.append(d.name)
            continue
        new = RENAME.get(d.name, d.name)
        g = group(new)
        if g is None:
            unknown.append(d.name)
            continue
        moves.append([d.name, "%s/%s" % (g, new)])
    # файлы, удалённые при переводе чертежей на ЕСКД (removed_files.txt семейств): полный путь -> относительный
    for f in GR.glob("*/removed_files.txt"):
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip().strip('"')
            if not line:
                continue
            p = Path(line)
            try:
                rel = p.relative_to(LIB).as_posix()
            except ValueError:
                continue                       # вне библиотеки (например, пакет стенда в C:\WORK) - не синхронизируется
            top = rel.split("/")[0]
            for o, nw in moves:                # путь после переноса
                if top == o:
                    rel = nw + rel[len(o):]
            deleted.append(rel)
    print("ПЕРЕНОСЫ (%d):" % len(moves))
    for o, n in moves:
        print("  %-75s -> %s" % (o, n))
    print("УДАЛЕНИЯ (в резерв) (%d):" % len(deleted))
    for x in deleted:
        print("  ", x)
    if unknown:
        print("НЕ РАСПРЕДЕЛЕНО (остаются в корне):", unknown)
    if apply:
        fn = REPO / "library_moves.json"
        J = json.loads(fn.read_text(encoding="utf-8")) if fn.exists() else {"moves": [], "deleted": []}
        for m in moves:
            if m not in J["moves"]:
                J["moves"].append(m)
        for x in deleted:
            if x not in J["deleted"]:
                J["deleted"].append(x)
        J["_описание"] = ("Перемещения/удаления в библиотеке «Антенны в продакшн» (пути относительно неё). Применяет "
                          "update_repo.py на каждом устройстве до двусторонней синхронизации; вытесненное - в «…_резерв».")
        fn.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8")
        print("записано:", fn)


if __name__ == "__main__":
    main("--apply" in sys.argv)
