# -*- coding: utf-8 -*-
"""Пересборка zip-архивов тройников (C:\\WORK\\tees_pkg\\out) из папок пакетов после перевода листов на ЕСКД.
Как в make_pkg.py / make_package.py: в архив - все файлы пакета под папкой <ПАКЕТ>\\. Прежний zip один раз
сохраняется в C:\\WORK\\gost_redo\\backup\\zips_tees\\ (не затирается)."""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!Элементы волноводного тракта")
OUT = Path(r"C:\WORK\tees_pkg\out")
BK = Path(r"C:\WORK\gost_redo\backup\zips_tees")
NAMES = ["Тройник_14.3ГГц_13.9-14.7_куб35", "Тройник_v5_13.6-14.4ГГц_куб35"]


def main():
    BK.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        pk, z = ROOT / name, OUT / (name + ".zip")
        if z.exists() and not (BK / z.name).exists():
            shutil.copy2(z, BK / z.name)
        files = [p for p in sorted(pk.rglob("*")) if p.is_file() and p.name.lower() != "thumbs.db"
                 and p.suffix.lower() != ".rar"]                  # архивы пользователя в корне пакета не вкладываем
        tmp = z.with_suffix(".tmp")
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in files:
                zf.write(p, Path(name) / p.relative_to(pk))
        tmp.replace(z)
        with zipfile.ZipFile(z) as zf:
            bad = zf.testzip()
            dr = sorted(n.split("/")[-1] for n in zf.namelist() if "/03_Чертежи/" in n)
        print("%s: файлов %d, %.1f МБ, проверка %s" % (z.name, len(files), z.stat().st_size / 2 ** 20,
                                                      "OK" if bad is None else bad))
        print("   03_Чертежи:", ", ".join(dr))


if __name__ == "__main__":
    main()
