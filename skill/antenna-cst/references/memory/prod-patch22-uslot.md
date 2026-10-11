---
name: prod-patch22-uslot
description: "Производственный архив патча с двумя U-щелями 2,2-2,9 ГГц (KB-6160, 2 платы на стойках 8 мм) - C:\\WORK\\prod\\patch22, итоговые цифры"
metadata:
  node_type: memory
  type: project
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-05T12:32:44.519Z
---

05.10.2026 оформлен (workflow «Антенны в продакшн», бриф C:\WORK\prod\BRIEF.md) архив
Desktop\Антенны в продакшн\Patch_Uslot_2.2-2.9GHz_KB6160 + C:\WORK\prod\out\Patch_Uslot_2.2-2.9GHz_KB6160.zip.
Пересборка: C:\WORK\prod\patch22\make_package.py (расчёты: batch.py tag[:ff|:img] -> run_case.py + extract.py; рецепты recipes.py;
geom22.py - медь из параметров, сверена с объёмом патча CST до 1e-4 мм²; draw22.py - 5 листов; make_bas22.py + bas_check22.py).

- Модель разработчика «как есть» (PEC, без потерь) повторена: КСВН 1,40 @2611 (как в отчёте), Gain IEEE 5,6-8,1 (как в отчёте).
- Производственная (FR4 tg 0,02, медь, полиамидные стойки М3x8, площадки SMA): КСВН 1,375, реализ. усиление ~4,8-7,3 дБи,
  КПД изл. 80-83 % (модель без потерь даёт 94-97 % - погрешность учёта мощности CST в этой модели).
- Допуски: eps 4,7 -> 1,60 и стойки 8,2 -> 1,43 (верхний край 2,9 ГГц), толщина 1,35 -> 1,42 (нижний край); латунные стойки -> 1,74 (нельзя).
- Скрытые пункты истории (hidden=true в ModelHistory.json) CST не исполняет - в .bas их пропускать (проверено по габариту патча).

**Why:** итог изделия по шаблону [[feedback-production-package]]; грабли - в [[cst-python-pitfalls]].
**How to apply:** при вопросах пользователя по этой антенне брать цифры из ПАСПОРТ.txt / package_summary.json, не пересчитывать.
