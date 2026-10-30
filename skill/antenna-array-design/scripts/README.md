# Скрипты решётки (копии из C:\WORK\reshetca7, 30.10.2026 — не переписаны)

Решётка диэлектрических стержней в круглых волноводах (Ka 33–35 ГГц), CST Studio Suite 2026, Python из
`C:\Program Files\CST Studio Suite 2026\Python\python.exe` (numpy, scipy). **Пути жёстко прописаны — поправить при
переносе**: `BASE` в gen.py, gen_ports.py, opt_rad.py; `W` в metrics.py; `cd /c/WORK/reshetca7` в run_queue.sh, run_pp.sh;
путь к `python_cst_libraries` в gen*.py. synth.py и wide_lib.py берут `work/` рядом с собой.
Рабочая папка: `specs/` (spec.json), `work/` (проекты и `<name>_out/`), `logs/`.

| Файл | Назначение |
|---|---|
| `gen.py` | модель решётки по spec → TD-расчёт с **одновременным возбуждением** (CombineResults, CST 2026) → `work/<name>_out/summary.json` + `ff_<f>.txt` |
| `gen_ports.py` | то же, но **по одному порту** (порты `exc_ports`, без симметрии) → ДН каждого возбуждения `ff_<f>_<метка>.txt` + S |
| `synth.py` | `Array(pp_имя)`: ДН излучателей в составе решётки + матрица S, зеркальное восстановление портов; `metrics`, `vswr` (активный), `steer`, `evaluate` (нормаль/E20/H20/D20) |
| `wide_lib.py` | ширина луча по −3 дБ (E/H/D), УБЛ по области −10 дБ (развал допускается), пульсации, `evaluate` |
| `metrics.py` | метрики прямого расчёта: КНД/КУ ко-пол. (Людвиг-3, y), УБЛ и ширина в сечениях, `beam2d` по полусфере, активный КСВН |
| `layouts.py` | раскладки `plus` (крест), `grid(n, d, ped, cut_corners)`, `spec()`, `steer()` (фазы отклонения), `scan_specs()` (E20/H20/D20 с нужной симметрией) |
| `opt_rad.py` | подбор излучателя Нелдером–Мидом прямо по CST (типы step/cone/prof/dome), цель — max КСВН 33–35 + штраф за минимумы вне полосы |
| `run_queue.sh` | очередь gen.py по файлу имён, один решатель, пропуск готового, удаление `*.lok`, лог `[k/n] имя rc время` |
| `run_pp.sh` | то же для gen_ports.py |

## Формат spec.json
```json
{
 "name": "g25_d8_T",
 "layout": [[x, y, amp, phase_deg], ...],     // мм; фаза необязательна (0); при sym — все элементы, порты за плоскостями отбрасываются
 "elem": {
   "guide": [[R, z1, z2], ...],               // внутренние радиусы участков волновода снизу вверх, z2 <= 0, z = 0 — срез/верх пластины
   "diel":  [["cyl", r, 0, z1, z2], ["cone", r1, r2, z1, z2], ...],   // тела стержня
   "wall": 0.4                                // стенка трубки
 },
 "metal": "plate_tubes",   // tubes_open | tubes_closed | plate (плита с отверстиями на всю длину) | plate_tubes (пластина plate_t + трубки под ней)
 "plate_t": 2.0, "plate_size": [30, 30],     // или "plate_margin": 3.0 (отступ от крайних трубок)
 "mesh": 12,               // ячеек на длину волны
 "sym": true,              // true = "xy" | "x" | "y" | "none"/false; E ∥ y: x=0 — магнитная, y=0 — электрическая стенка
 "eps": 2.4, "tand": 0.0055,
 "f1": 32, "f2": 35, "fr": [33, 34, 35],     // полоса решателя и частоты дальнего поля
 "fref": 34,               // опорная частота фаз (фаза = задержка)
 "exc_ports": [13, 14, 15, 18, 19, 20, 23, 24, 25]   // только gen_ports: номера портов одной четверти (x >= 0, y >= 0)
}
```
Порты — TE11 в нижнем участке волновода, E ∥ y принудительно (AdjustPolarization), `Orientation "zmin"`.

## Запуск
```bash
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
PYTHONIOENCODING=utf-8 "$PY" gen.py specs/g25_d8_T.json          # один вариант
bash run_queue.sh queue.txt > logs/queue_progress.txt 2>&1      # очередь (имена spec без .json, по строке)
bash run_pp.sh queue_pp.txt > logs/pp_progress.txt 2>&1         # покомпонентные (spec с exc_ports, sym "none")
PYTHONIOENCODING=utf-8 python opt_rad.py cone 45                # подбор излучателя (45 расчётов ≈ 30 с каждый)
```
Синтез (без CST):
```python
from synth import Array, evaluate, steer
A = Array("pp_g25_d8_T")                 # work/pp_g25_d8_T_out/summary.json
r = evaluate(A, amp)                     # amp — вещественные амплитуды в порядке A.pos
print(r["Dbs"], r["worst"], r["vswr"])   # КНД по нормали, худший УБЛ по 4 лучам и 3 частотам, активный КСВН
import wide_lib; w = wide_lib.evaluate(A, a_complex)   # ширина W, УБЛ по области, пульсации
```
Синтез параллельно с решателем — `OMP_NUM_THREADS=2`, не больше 3 процессов.

## Ограничения
- synth.py рассчитан на сетку θ 1°, φ 3° и частоты ("33", "34", "35"); на другие — поправить `FR`, `TH`, `PH`.
- Зеркальное восстановление верно только для симметричной конструкции с одинаково заданной поляризацией портов.
- Строка документации gen.py упоминает CST 2024 — исторически; возбуждение в коде уже под CST 2026.
