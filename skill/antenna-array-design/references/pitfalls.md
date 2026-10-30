# Грабли автоматизации решёток в CST (дополнение к antenna-cst/references/memory/cst-python-pitfalls.md)

## Возбуждение
- **CST 2026, одновременное возбуждение**: `.SimultaneousExcitation "True"` + `.ExcitationPortMode` молча игнорируются —
  решатель гоняет порты по одному («Solver cycle 1..N»). Правильно (gen.py):
  ```
  With CombineResults
   .Reset : .SetMonitorType "frequency" : .SetOffsetType "phase" : .SetReferenceFrequency "34"
   .EnableAutomaticLabeling "False" : .SetLabel "arr" : .SetNone
   .SetExcitationValues "port", "k", 1, "amp", "phase_deg"   ' для каждого порта
   .AddToExcitationList
  End With
  With Solver
   .ResetExcitationModes : .SParameterPortExcitation "False" : .StimulationPort "Selected"
   .SetSimultaneousExcitationOffset "Phaseshift" : .PhaseRefFrequency "34"
   .ActivateExcitation "Simultaneous", "arr", "1", "True"
  End With
  ```
  Скрипты под CST 2024 так ломаются (там `StimulationPort "Selected"` + `.SimultaneousExcitation`).
- Фаза при одновременном возбуждении = задержка: на f фаза = φ·f/f_ref. До ~5° на краях 33–35 ГГц и до 1,4 дБ разницы УБЛ
  в отдельных точках против модели «идеальный ФВ». Сравнивая синтез с CST — применять ту же модель фаз.
- Покомпонентно: `.SParameterPortExcitation "True"`, `.StimulationPort "Selected"`, `.ActivateExcitation "portmode", "k", "1", "True"`.

## Порты и симметрия
- **Круглый волновод — TE11 вырождена**: при `.AdjustPolarization "False"` ориентация моды в каждом порту случайна и
  меняется между прогонами (20 портов: 16 по y / 4 по x, в другом прогоне наоборот → КНД 9 дБи вместо 22). Всегда
  `.AdjustPolarization "True"`, `.PolarizationAngle "90.0"` (E ∥ y). Проверка — экспорт `2D/3D Results\Port Modes\PortN\e1`.
- Порт со свободными координатами: `.Coordinates "Free"`, `.Orientation "zmin"` («positive» → «improper range»).
- E ∥ y: плоскость x = 0 — магнитная (`Xsymmetry "magnetic"`), y = 0 — электрическая. Порты за плоскостями симметрии
  не задавать (gen.py фильтрует по знаку координат). Луч в E-плоскости (φ0 = 90°) — только x-симметрия, в H — только y,
  диагональ — без симметрии.
- Стержень не должен заходить за плоскость внутреннего порта.
- Волноводный порт на границе — `Zmin "open"` (не "expanded open"), иначе порт «висит в воздухе».

## Дальние поля
- Дальние поля не видны в дереве `cst.results` — перечислять `Resulttree.GetFirstChildName("Farfields")`, перед
  `CalculateList ""` — `SelectTreeItem "Farfields\..."`.
- Брать `Spherical linear theta/phi abs/phase` при `SetScaleLinear "True"`; лог. «Spherical abs» зависит от нормировки
  проекта (SetLogNorm).
- «Realized Gain» по отдельным портам (CST 2024) ниже физического на 1,7 дБ; для суммы — G = 4π|E|²/(2η·0,5 Вт).
- Поворот ДН интерполяцией по φ — сначала снести фазу к фазовому центру элемента, иначе ложная рябь 1–2 дБ.

## Очереди и процессы
- **Один решатель за раз** со всеми ядрами (3×16 потоков на 16 ядрах — каждый в 3 раза дольше). Синтез/оптимизация на
  numpy рядом — `OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2`, не больше 3 процессов python.
- Очередь (run_queue.sh): пропуск готового (есть `summary.json` и он не заглушка `"from_npz"`), перед каждым запуском —
  удаление свежих `*.lok` (`find work -name "*.lok" -newer <очередь> -delete`), лог по каждому варианту, строка
  `[k/n] имя rc время | solver …`. Пользователь спрашивает «сколько посчитано?» — держать счётчик в логе.
- Цепочки этапов — `until grep -q "ГОТОВА" log; do sleep 60; done` в отдельном скрипте (after*.sh, synth*.sh).
- Падения без вывода («CST не ответил при запуске», rc=1) случаются в длинных очередях (3 из 330) — очередь их пропускает,
  в конце перезапустить те же. Упавший CST оставляет непустую папку проекта — повтор под другим именем с копией `_out`.
- Один из параллельных прогонов `xargs -P` может упасть без вывода — проверять число результатов, перезапускать отдельно.
- Фоновые процессы, запущенные из сессии, умирают при перезапуске Claude Code (дерево процессов); долгие очереди — через
  `Start-Process` / отдельный bash-скрипт с логами; после перезапуска сессии проверять, жива ли очередь.
- **Чужие CST/python не трогать**; свои — только по pid (`ci.running_design_environments()` до/после). Зависшее окно CST
  без разрешения не закрывать — пользователь не дал.
- CST 2024 (второй ПК): при повторе комбинации параметров отдаёт старый прогон — выбирать по `get_parameter_combination`;
  результаты переносить между ПК npz-архивами (pack_npz.py), сверить одну-две решётки (было ±0,04 дБ).

## Модель
- Касающиеся поверхности ломают булевы операции — +1 % радиуса; тела объединять по ходу (`Solid.Add`).
- Пластина с отверстиями: вычитать отверстия по одному (`Solid.Subtract`), трубки под пластиной добавлять к ней (plate_tubes).
- Тонкие детали многих элементов дают сквозные линии hex-сетки — число ячеек растёт в разы; сетку держать λ/12.
- TD на видеокарте (если включено) — в 7,5 раза быстрее; память ~100–115 Б/ячейку (12 ГБ ≈ 100 млн ячеек).
