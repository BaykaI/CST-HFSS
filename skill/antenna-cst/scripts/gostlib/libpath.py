# -*- coding: utf-8 -*-
"""Путь к пакету в библиотеке «Антенны в продакшн» с учётом групп и переименований (13.10.2026).
pkg_dir("Rod_ABS_14.3GHz_WG16x8-D16") -> ...\\Диэлектрические\\Стержень_ABS_профиль_Цукера_волновод16x8_D16_14.3ГГц
Порядок: (1) карта переносов library_moves.json (общая для всех устройств), (2) уже существующая папка в корне или в группе,
(3) новый пакет - в группу по началу имени (group()). Генераторы пакетов должны брать путь ТОЛЬКО отсюда."""
import json
from pathlib import Path

LIB = Path.home() / "Desktop" / "Антенны в продакшн"
MOVES = [Path(r"C:\WORK\claude_skill\antenna-cst\library_moves.json")]
WG = "!Элементы волноводного тракта"
GROUPS = ("Патчи", "Решётки", "Диэлектрические", "Вивальди", "Диполи_и_монополи", "Рупоры", "Щелевые",
          "Спиральные", WG)


def group(name):
    """Группа по началу русского имени пакета (None - не распознано, класть в корень и разложить вручную)."""
    n = name
    if n.startswith(("ФВ_", "Тройник", "Набор_мер")):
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
    if n.startswith("Спирал"):
        return "Спиральные"
    return None


def _moves():
    for f in MOVES:
        if f.exists():
            try:
                return {o: n for o, n in json.loads(f.read_text(encoding="utf-8")).get("moves", [])}
            except Exception:
                pass
    return {}


def pkg_dir(name, lib=LIB):
    """Папка пакета по имени (старому или новому)."""
    mv = _moves()
    if name in mv:
        return lib / mv[name]
    for p in [lib / name] + [lib / g / name for g in GROUPS]:
        if p.is_dir():
            return p
    g = group(name)
    return lib / g / name if g else lib / name


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for a in sys.argv[1:] or ["Rod_ABS_14.3GHz_WG16x8-D16", "Патч_торцевое_питание_FR4_2.36-2.44ГГц_2.4ГГц", "Новый_патч_X"]:
        print(a, "->", pkg_dir(a))
