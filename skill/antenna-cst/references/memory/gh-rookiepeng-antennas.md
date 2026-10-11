---
name: gh-rookiepeng-antennas
description: "31 антенна из GitHub rookiepeng/antenna-models (GPL-3) пересчитаны в CST 2026 и оформлены по шаблону в Антенны в продакшн; генератор ghpkg.py, грабли нормировки к 50 Ом"
metadata:
  node_type: memory
  type: project
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-08T15:12:44.884Z
---

08.10.2026 по просьбе пользователя все 31 модель из https://github.com/rookiepeng/antenna-models (клон C:\WORK\gh_ant\antenna-models,
GPL-3, автор Zhengyu Peng) пересчитаны в CST 2026 и оформлены ОБЫЧНЫМИ ПАПКАМИ прямо в Desktop\Антенны в продакшн\ с русскими
именами «конструкция_особенности_материал_f1-f2ГГц_f0ГГц» (полоса — КСВН<=2 по нашему пересчёту). В каждой LICENSE.txt.
Генератор C:\WORK\gh_ant\ghpkg.py (шаги prep/solve1/solve2/bascheck/variants/ff/package), плагины C:\WORK\gh_ant\ants\<id>.py,
инструкция HOWTO.md, бриф BRIEF.md, рабочие папки work\<id>\.
Грабли: (1) у автора S11 нормирован к линии порта (AutoNormImpedance False) — пересчитывать к 50 Ом ключом z_ref=50
(патч 5,8 ГГц: линия 82 Ом, КСВН 1,01 -> 1,57); у RT5880 CST игнорирует AutoNorm — пересчёт делает ghpkg по Zref;
(2) RO3006 в библиотеке CST eps 6,15, Rogers design Dk 6,5 — 24 ГГц выпадает из полосы, в паспортах «пробная плата»;
(3) у рупоров с квадратным входом не задана поляризация мод — порт пересоздан E||y; (4) UseArray TRUE в истории (множитель
решётки) — ключ ff_array_off; (5) не держать cwd сессии в папке, которую потом удалять/переименовывать.
Связано: [[feedback-production-package]], [[feedback-vswr-minima]], [[cst-dc-cluster]].
