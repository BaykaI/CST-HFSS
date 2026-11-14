# -*- coding: utf-8 -*-
"""Раскладка листов ЕСКД семейства «Тройники» в пакеты «Антенны в продакшн» (03_Чертежи).
Источник - рабочие папки генераторов (C:\\WORK\\tees_pkg\\t143\\draw, C:\\WORK\\tees_pkg\\v5\\work\\draw).
Резерв прежних 03_Чертежи - C:\\WORK\\gost_redo\\backup\\<пакет>\\03_Чертежи_old (делается до первой перезаписи, не затирается).
Сечения_1к1.dxf (DXF 1:1 для станка) НЕ трогается. Удалённые устаревшие файлы - в removed_files.txt.
  python deploy_tees.py   (перед этим - drawings.py обоих генераторов)"""
import shutil
from pathlib import Path

import ezdxf

ROOT = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!Элементы волноводного тракта")
BK = Path(r"C:\WORK\gost_redo\backup")
REMOVED = Path(r"C:\WORK\gost_redo\tees\removed_files.txt")
PK = [
    dict(name="Тройник_14.3ГГц_13.9-14.7_куб35", src=Path(r"C:\WORK\tees_pkg\t143\draw"),
         files=["Чертежи_Тройник_14.3ГГц_куб35.pdf", "README.txt"] +
               [n + e for n in ("Лист1_Общий_вид", "Лист2_Разрезы_А-А_Б-Б", "Лист3_Разрез_В-В_элемент_Г")
                for e in (".png", ".dxf")],
         stale=["Лист3_Сечение_В-В_элемент_I.png", "Лист3_Сечение_В-В_элемент_I.dxf",
                # 14.11.2026: сечения заменены разрезами (видимые рёбра, замечание рецензента п. 7) - переименованы
                "Лист2_Сечения_А-А_Б-Б.png", "Лист2_Сечения_А-А_Б-Б.dxf",
                "Лист3_Сечение_В-В_элемент_Г.png", "Лист3_Сечение_В-В_элемент_Г.dxf"]),
    dict(name="Тройник_v5_13.6-14.4ГГц_куб35", src=Path(r"C:\WORK\tees_pkg\v5\work\draw"),
         files=["Чертежи_Тройник_v5.pdf", "README.txt", "Дополнение_Наглядные_виды.png"] +
               ["Лист%d%s" % (i, e) for i in (1, 2, 3) for e in (".png", ".dxf")],
         stale=[]),
]


def main():
    removed = REMOVED.read_text(encoding="utf-8").splitlines() if REMOVED.exists() else []
    for pk in PK:
        dst = ROOT / pk["name"] / "03_Чертежи"
        old = BK / pk["name"] / "03_Чертежи_old"
        if not old.exists():                                  # резерв - только если его ещё нет
            shutil.copytree(dst, old)
            print("резерв:", old)
        for f in pk["files"]:
            s = pk["src"] / f
            if f.endswith(".dxf"):
                ezdxf.readfile(str(s))                        # DXF читается
            shutil.copy2(s, dst / f)
        for f in pk["stale"]:
            p = dst / f
            if p.exists():
                p.unlink()
                if str(p) not in removed:
                    removed.append(str(p))
                print("удалён устаревший:", p)
        print(pk["name"], "->", sorted(x.name for x in dst.iterdir()))
    REMOVED.write_text("\n".join(removed) + ("\n" if removed else ""), encoding="utf-8")


if __name__ == "__main__":
    main()
