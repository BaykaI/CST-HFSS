# -*- coding: utf-8 -*-
"""Самопроверка eskd: A4 форма 1 и A3 форма 2а -> C:\\WORK\\gostlib\\test_*.png."""
import sys
sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

sh = E.Sheet("A4", "Пластина\nтестовая", "ТСТ.001", "Медь М1 ГОСТ 859-2014", E.scale_str(2), "0,012", "1", "2")
v = E.V(sh, 105, 190, 2)
v.rect(-20, -15, 20, 15)
v.circle(0, 0, 5)
sh.cross(v.p(0, 0), 10)
v.dim((-20, 15), (20, 15), 10, "40")
v.dim((20, -15), (20, 15), 10, "30", "v")
sh.diam(v.p(0, 0), 10, 45, "Ø10H9")
E.rough(sh, (40, 230), "Ra 0,8", tip=v.p(-20, 5))
E.gen_rough(sh)
E.fcf(sh, 130, 225, ["flat", "0,01"], tip=v.p(20, 10), side="left")
E.datum(sh, v.p(0, -15), (0, -1), "А", 8)
E.cutmark(sh, v.p(0, 15), (0, 1), "Б", (1, 0))
sh.tnotes(["Неуказанные предельные отклонения размеров ±0,1.", "Острые кромки притупить 0,3×45°."])
print("A4:", sh.check())
sh.save(png=r"C:\WORK\gostlib\test_A4.png")
sh2 = E.Sheet("A3", "", "ТСТ.001", form="2a", sheet="2")
sh2.table(30, 250, ["Обозн.", "L, мм", "Примечание"], [["-01", "1,606", "лист 8"], ["-02", "3,211", "лист 8"]],
          [30, 25, 40], title="Таблица исполнений")
print("A3 2a:", sh2.check())
sh2.save(png=r"C:\WORK\gostlib\test_A3_2a.png")
try:
    E.scale_str(3)
except ValueError as e:
    print("ok:", e)
