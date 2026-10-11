---
name: ferrite-ps-kit
description: "Готовый комплект по ферритовому фазовращателю с памятью (Ku, twin-toroid) - где лежит, что проверено, синтаксис гиротропного феррита в CST"
metadata:
  node_type: memory
  type: reference
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-09-25T17:56:49.517Z
---

Архив пользователя ferrite_ps_kit_2.zip, распакован в C:\WORK\fps\kit2\ferrite_ps_kit (CLAUDE.md внутри - полное описание). Работа Сентябрь 2026 на другом ПК (CST 2024, проект C:\Users\koste\HFSS\CST_Ku_rod_array).

Проверено: фазовращатель с памятью на двойном тороиде (twin-toroid, невзаимный) в волноводе 10x5 мм с диэлектриком ε=2,55; Li-феррит ε=15, tgδ 3e-4, 4πMs≈2900 Гс, 4πMr=2200 Гс, g=2, ΔHeff=20 Э, Hin=1 Э; Lf=48 мм; 390° на 14,3 ГГц (≥360° в 13,6-15,0), |S11|≤-25 дБ, потери 0,12-0,23 дБ. Двухступенчатые трансформаторы ε=4/11.

Синтаксис гиротропа (работает): .DispModelMu "Gyrotropic" .UseSISystem "False" .GyroMuFreq "14.3" .DispCoeff1Mu g .DispCoeff2Mu 4πM[Гс] .DispCoeff3Mu ΔH[Э] .DispCoeff4MuX/Y/Z - поле подмагничивания по осям (направление = намагниченность). Промежуточные состояния - Полдер с |M| = m·Mr.

Инструменты: cascade.py (PhaseShifter.sparams(m,f), m_for_advance; RadArray - каскад решётка+фазовращатели), geom.py (phase_shifter_vba), slab_modes.py. Не изобретать заново - брать отсюда. Связано: [[viv-array-ku]], [[cst-python-pitfalls]].


Второй ПК (C:\Users\koste\HFSS, 11.10): комплект с относительными путями — `C:\Users\koste\HFSS\ferrite_ps_kit` (CLAUDE.md внутри);
продолжение там же: Реджиа–Спенсер в 10×5 слаб (74°/40 мм — не годится), двухмодовый на стержне 3,2×3,2 с диагональными
пластинами ε40 (380–493°, S11 ≤ −14,5) и каскад с вентилями — [[ku-rod-array-ferrite]], скрипты `scripts/rodarr/`.
