# rodarr — ФАР Ku 14,3 ГГц из диэлектрических стержневых излучателей с ферритовыми фазовращателями с памятью

Работа второго ПК (C:\Users\koste\HFSS, CST Studio Suite **2024**), 24.09–11.10.2026. Подробности и выводы —
`references/memory/ku-rod-array-ferrite.md`. Исходная рабочая папка: `C:\Users\koste\HFSS\CST_Ku_rod_array` (проекты CST
`*.cst` в репозиторий не кладутся — пересобираются скриптами).

**Запуск:** скрипты управления CST — Python 3.9 (`C:\Program Files (x86)\Microsoft Visual Studio\Shared\Python39_64\python.exe`,
API CST 2024 с 3.11/3.12 не работает), обработка — Python 3.12 (numpy/scipy/matplotlib). В `cstlib.py`, `cascade.py` и др.
`ROOT = C:\Users\koste\HFSS\CST_Ku_rod_array` — при переносе поправить. Большинство скриптов принимает pid своего экземпляра CST.

## Скрипты
| Файл | Что делает |
|---|---|
| `cstlib.py` | помощники CST: `Hist` (история), `vba_eval` (значение из VBA через файл), `bbox`, `read_1d(match=)` (выбор прогона по параметрам), `farfield_cut`, `farfield_names`, `de_for` |
| `geom.py` | генераторы VBA: материалы (гиротропный феррит `mat_ferrite`, `ferrite_set`), бруски, фазовращатель на двойном тороиде `phase_shifter_vba`, Е-рупор `eflare_vba`, диафрагма `iris_vba`, пластина с заострёнными концами `plate_vba`, призма в плоскости x-z с автоориентацией `prism_xz` |
| `slab_modes.py` | моды TE_n0 волновода со слоистым заполнением (поперечный резонанс) — расчёт трансформаторов |
| `ps_build.py`, `ps_more.py`, `ps_control.py`, `plot_ps.py`, `plot_final_ps.py` | фазовращатель на двойном тороиде (невзаимный, память): построение, уровни намагниченности m, управляющая характеристика |
| `ps_rod.py` | фазовращатель Реджиа–Спенсера (продольно намагниченный стержень) + общий запускатель уровней (`PS_PRJ`, `PS_SET`, `PS_ALL`) |
| `ps_mrod.py` | Реджиа–Спенсер на металлизированном стержне 4×2,3 мм со скобами |
| `ps_dual.py`, `pol_design.py`, `trans_test.py`, `trans_opt.py`, `plot_final_dual.py` | двухмодовый (фарадеевский) фазовращатель на квадратном металлизированном стержне 3,2×3,2: поляризаторы λ/4 (диагональная пластина ε=40), ступенчатый переход, итоговая модель |
| `rad_cell.py`, `rc_eval.py`, `rc_opt.py`, `rc_opt2.py`, `add_iris2.py`, `iris_match.py`, `iris2_match.py` | ячейка бесконечной решётки (unit cell + Флоке, FD): прямоугольная и треугольная (`LATTICE=tri`) сетка, оценки и оптимизация, аналитическая диафрагма |
| `rad_lin.py`, `rl_opt.py` | ячейка бесконечной ЛИНЕЙКИ (periodic по x, открыто по y) |
| `array_build.py`, `array_final.py`, `plot_array.py`, `plot_final_array.py` | решётка 1×8 полноволново С ферритами внутри (одновременное возбуждение) |
| `array_cross.py`, `run_cross_half.sh` | решётки излучателей (крест 28/48, треугольная `tcross4`, `row8`) — возбуждение каждого порта, экспорт S-матрицы и комплексных встроенных ДН |
| `cascade.py` | каскад «решётка излучателей + 2-полюсники фазовращателей (+ вентили)»: `PhaseShifter`, `Channel`, `RadArray.solve/pattern/steer`, `beam_stats_true` |
| `validate_row8.py` | проверка каскада по полной модели 1×8 с ферритами (КУ ±0,07 дБ, луч точно) |
| `analyze_cross.py` | сканирование θ/φ (env `PS`, `TAPER`, `ISO`, `WIDE`), коррекция команды луча, КСВН каналов, графики |
| `wrap_opt.py` | выбор общей фазы и представления φ/φ+360° — снижение УБЛ на краях полосы |
| `shape_search.py`, `compare_shapes.py` | быстрый выбор формы креста по множителю решётки × встроенная ДН |
| `snap.py` | снимки 3D-модели и разрезов (`Plot.ExportImage`, секущая плоскость) |
| `pipeline_tri.sh` | конвейер анализа треугольного креста после выгрузки |

## Данные (`data/`)
`ps_final/ps_more/ps_sym.json` — двойной тороид, 11 уровней m; `dual_final(_B).json` — двухмодовый, 9 уровней m (−1…1);
`elem2d_final/elem_tri_final/rod_final.json` — размеры излучателей; `layout_*.json` — раскладки; `cross_*_summary.json`,
`wrap_opt_*.json` — итоги сканирования; `shape_search.json` — сравнение форм. Формат S-данных: `{"<m>": {"f": [ГГц], "s11": [[re,im]...], "s21": ...}}`.

## Графики (`fig/`)
FIG1 — двойной тороид; FIG2 — излучатель; FIG3/4 — решётка 1×8 с ферритами; FIG5 — двухмодовый ФВ; FIG6 — крест 48 итог;
FIG_cross2_* — крест 28; FIG_validation_row8 — проверка каскада; FIG_shapes_compare; снимки модели cross48_*, ps_dual_cut.
