---
name: cst-python-pitfalls
description: "Грабли автоматизации CST Studio Suite из Python, стоившие часов отладки"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 840aaf6e-1a11-4b94-867e-2d0ce2a24745
  modified: 2026-10-05T12:33:07.324Z
---

Дорого добытые особенности работы с CST Studio Suite 2026 через `cst.interface`.

- **Процесс называется `CST DESIGN ENVIRONMENT_AMD64.exe`**, а не
  `CST DESIGN ENVIRONMENT.exe`. `taskkill` по неверному имени молча не убивает
  ничего, «убитые» экземпляры живут дальше.
- **После принудительного убийства остаются файлы `Model.lok`.** Следующее
  открытие такой копии вызывает модальный диалог, и вызов API **висит вечно** —
  без ошибки и без вывода. Перед каждым запуском удалять `*.lok`.
- **Геометрию добавлять только через `model3d.add_to_history`.** Тела,
  созданные через `execute_vba_code`, не попадают в History List, и первый же
  `RebuildOnParametricChange` стирает модель целиком.
- **В каждый вариант перебора писать ПОЛНЫЙ набор параметров.** Если писать
  только изменённые, значения протекают между расчётами и делают сравнение
  бессмысленным.
- Запуск воркера (`copy`, `open_project`) оборачивать в `try`: иначе поток
  умирает молча, процесс завершается с кодом 0, а половина серии пропадает.
- `Plot.Rotate` принимает `"left"`, `"right"`, `"up"`, `"down"`, а не имена осей.
- `Port.GetNumberOfPorts` не существует; считать через
  `Port.StartPortNumberIteration` и `Port.GetNextPortNumber`.
- Сводить размеры тел в ~0,01 мм, чтобы «убрать» элемент, нельзя: вырожденная
  геометрия ломает сетку и даёт нефизичные результаты (|S| > 1), которые легко
  принять за ошибку конструкции.

**Why:** каждая из этих граблей стоила от десятков минут до часов, и все они
проявляются как тишина или правдоподобная чушь, а не как явная ошибка.
**How to apply:** сверяться перед написанием любого нового скрипта автоматизации
CST. Связанное: [[antenna-dualband-design]], [[waveguide-magic-tee]].
- **Настройки сетки живут в History List.** `MeshSettings`/`MeshAdaption3D`, заданные
  через VBA после постройки, стираются следующим `RebuildOnParametricChange` — он
  переисполняет историю с исходными настройками. Порядок: параметры → перестроение →
  настройки сетки → `Mesh.Update` → решатель.
- **Дискретный порт нулевого радиуса между диском и полоской чувствителен к сетке** на
  ±0,15 КСВН; коаксиальный волноводный порт даёт стабильность ±0,01. Для сравнения
  вариантов в сотые нужен волноводный порт.
- Волноводный порт на границе требует `Zmin "open"` (не "expanded open"), иначе край
  области уезжает и порт висит в воздухе: плоский S11 около -7 дБ на всех частотах.
- `.Set "Version", 1%` в строке Python с `%`-форматированием надо писать `1%%`.
- **Оптимизатор CST молча работает вхолостую, если список параметров пуст.** Наполнять
  через `Optimizer.InitParameterList`, а НЕ `ResetParameterList` (тот очищает список, и
  последующие `SelectParameter` ни на что не действуют, ошибок при этом нет). Перед
  каждым запуском проверять `Optimizer.GetNumberOfVaryingParameters` и останавливаться,
  если ноль. `GetNumberOfGoals` не существует - цели проверять косвенно.
- Настройки метода (`SetMaxIt`, `SetGenerationSize`, `SetUseInterpolation`) существуют не
  для всех методов: оборачивать каждую в try, иначе падает весь запуск.
- Когда что применять: собственный параллельный перебор - чтобы понять физику и найти
  диапазоны (показывает причины, ломается громко, грузит все ядра); оптимизатор CST -
  для доводки многих связанных параметров внутри найденной области.
- **Чужие экземпляры CST не трогать.** Если пользователь держит свой проект открытым
  (занят `Model.lok`), нельзя `taskkill` по имени процесса и нельзя закрывать все
  `running_design_environments()`. Свои экземпляры — только по `de.pid()`.
- **Модальные окна вешают автоматизацию**: `execute_vba_code` ждёт до таймаута (часами).
  Включать `de.set_quiet_mode(True)`, ставить разумный таймаут на `Solver.Start`, а при сбое
  убивать свой экземпляр по pid и поднимать новый, а не продолжать с мёртвым.
- Правки файлов с путями `C:\...` через bash heredoc портят `\t`, `\W` - делать через
  редактор или отдельный .py-файл. `wmic` в этой Windows нет - процессы искать через
  PowerShell `Get-CimInstance Win32_Process` по CommandLine.
- **Ohmic sheet в TD (hex) молча игнорируется** (лист внутри диэлектрика и даже на границе двух
  тел, Rs=1 - ноль эффекта). Резистивную плёнку делать тонким слоем 0,1 мм, σ = 1/(Rs·t),
  вставленным `Solid.Insert` в тело-носитель.
- **Постоянный магнит (Magnet) работает только в проекте EM Studio** (`de.new_ems()`); в MWS
  магнитостатика пишет "No active excitation". Поля: `2D/3D Results\B-Field [Ms]`; `GetFieldVector`
  в тихом режиме не работает - брать `ASCIIExport` с `.SetPointFile`. Кривая размагничивания -
  `.SetNonlinearCurveType "Hard-Magnetic-JH"` + `AddNonlinearCurveValue H[A/m], J[T]`.
- Скрипт, упавший после `new_mws()`, оставляет свой DE с открытым проектом -> следующий
  `save` "Failed to save project". Сразу `atexit.register(de.close)`; сирот искать через
  `DesignEnvironment.connect(pid).list_open_projects()`.
- Порт с 2 модами в одном месте -> ВСЕ имена S в формате `S1(1),1(1)`, даже для одномодового порта.

- Остановка своего оптимизатора: СНАЧАЛА убить python, потом его CST-потомков. Иначе python ловит «Connection closed»,
  успевает поднять новый `--quiet` DE (start_de в except) и умирает — остаются сироты (2026-09-30 набралось 9 шт.).
  Сирот искать так: CST DESIGN ENVIRONMENT с `--quiet`, чей родительский процесс уже не существует.
- Постоянные рабочие (C:\WORK\gsm80\pool.py) держат импортированный diplib: после правки геометрии их надо перезапустить,
  иначе молча считают старую модель. Больше 2 одновременных TD-расчётов на этом ПК не ускоряют (4 шт. — 385 с/точку).
- Ещё зарезервированное имя параметра CST: `wcs` (рабочая система координат) — StoreParameter падает. Список: short, rnd, mesh, wcs.
- Очередь заданий на диске: захват через os.rename на Windows НЕ эксклюзивен при 10+ рабочих (2026-10-01: один .job
  "достался" трём рабочим, у двух файл исчез/Permission denied -> рабочие умерли). Захватывать атомарным созданием замка
  `os.open(job + ".lock", O_CREAT|O_EXCL)`, чтение задания с повторами, тело цикла рабочего — в try/except.
- Heredoc в Bash-инструменте съедает обратные слэши (\n -> перевод строки) — скрипты правки писать через Write.
- Фоновые команды инструмента Bash/PowerShell (run_in_background) убиваются по лимиту времени (02.10.2026 оптимизатор убит
  через ~30 мин). Долгие оптимизации запускать отдельным процессом: PowerShell Start-Process python ... -WindowStyle Hidden
  -RedirectStandardOutput/-Error в файлы; следить через Monitor по логу. lm_opt с тем же tag продолжает из кэша (results/, runs/).
- Волноводный порт на торце платы: любой НЕзаземлённый проводник в первых ~3 ячейках от плоскости порта (площадки SMA в 0,25 мм
  от торца) даёт несколько Q-TEM мод ("Some (Q)TEM modes are not defined ... absorbed") и ложный КСВН ~4 во всей полосе.
  Лечение - отодвинуть такие проводники от порта на >=1,5 мм (в Gerber оставить как есть). Проверять Model.log на "not defined".
- ГИПОТЕЗА (не проверена): в перекрытии тел PEC всегда побеждает, а после смены PEC на Lossy metal (Solid.ChangeMaterial)
  может победить тело, созданное позже (диэлектрик "съест" кусок штыря) - после замены материалов проверять связность.
- FarfieldPlot.GetRadiationEfficiency/GetTotalEfficiency возвращают дБ, если .SetScaleLinear False.
- Список точек AddListEvaluationPoint на 100 тыс. строк VBA разбирается десятки минут; полную 3D ДН брать ASCIIExport
  (.Reset/.FileName/.Execute после FarfieldPlot.Plot, Step 1-3°) - 0,3 мин на 19 частот.
- Plot.RestoreView: "Front" = вид сверху (+z), "Back" = снизу; "Top" в CST - вид вдоль y (сбоку).
- FarfieldPlot.AddListEvaluationPoint считает theta/phi в ОСЯХ ПРОЕКТА (Thetastart/Phistart из истории, у чужих проектов бывает theta от +y), Reset их не сбрасывает: перед списком задавать SetAxesType user + Phistart 1,0,0 + Thetastart 0,0,1 и проверять точку на оси. FarfieldPlot.ClearList не существует.
- Файлы Result/SolCoef*.scf (FD, сотни МБ) можно не класть в архив: S-параметры, КПД и ДН открываются без них (проверено 05.10.2026).
- Ещё занятые имена параметров (05.10.2026): "dS" (StoreParameter падает с ошибкой) и "lr" - ОПАСНЕЕ: StoreParameter
  проходит молча, но в выражениях геометрии значит не то (брусок глубиной lr=0,03 вышел на всю длину детали и
  вычитание съело тело). Проверять объём тел после булевых операций (Solid.GetVolume) и габариты STEP.
- FD-решатель запускать FDSolver.Start (Solver.Start = TD). Критерий адаптации тетраэдров - MeshAdaption3D .MaxDeltaS,
  начальная сетка - .Set "CellsPerWavelengthPolicy", "cellsperwavelength". STL из CST - в метрах; STL .Component + .Name.
- FD широкополосный свип по умолчанию берёт 7-9 частотных точек -> ошибки интерполяции ROM у краёв полосы (ложный
  «провал» ε 0,07 %, tgδ 1e-3). Ставить FDSolver .SweepMinimumSamples "15" (On Error Resume Next).
- Символ Ø (и др. вне cp1251) в именах тел/файлов: VBA-макрос .bas в cp1251 его теряет -> тела молча не создаются;
  в именах - только cp1251 (писать D12 вместо Ø12). STEP из CST не хранит имена тел ('1','2'..) - вписывать
  самому в MANIFOLD_SOLID_BREP (\X2\..\X0\), порядок тел = Solid.GetNameOfShapeFromIndex.


**CST 2024 на втором ПК (C:\Users\koste\HFSS, 09–10.2026):**
- API `python_cst_libraries` CST 2024 работает только с Python 3.9 (`...\Microsoft Visual Studio\Shared\Python39_64\python.exe`);
  с 3.11/3.12 — «__class__ assignment: object layout differs». numpy там нет — обработка отдельным Python 3.12.
- `_execute_vba_code` не возвращает значение: писать в файл внутри `Sub Main` и читать (cstlib.vba_eval).
- После `abort_solver()` следующий `run_solver` того же проекта падает «Aborted by user», пока проект не закрыть и не открыть.
- При повторе комбинации параметров CST подставляет старый прогон — `max(get_run_ids())` даёт чужой результат; брать прогон
  по `get_parameter_combination` (cstlib.read_1d match=). run_id 0 обычно отсутствует.
- Убийство одного DE может оставить другой без лицензии `frontend` -> его решатель «License key check failed» (лицензий 999,
  дело не в числе); лечится перезапуском DE. Проверка: `License Manager\lmutil.exe lmstat -a -c 27000@localhost`.
- Одновременное возбуждение в TD: нужно `Solver.StimulationPort "Selected"` + `.SimultaneousExcitation "True"` + `.ExcitationPortMode`;
  активные S — `S<n>,<метка>`. Дальние поля не видны в дереве cst.results — перечислять `Resulttree.GetFirstChildName("Farfields")`,
  перед `CalculateList ""` — `SelectTreeItem "Farfields\..."`; «Spherical abs» в режиме Realized Gain — уже дБи.
- КУ «Realized Gain» по отдельным портам ниже физического на 1,7 дБ; для суммирования встроенных ДН: G = 4π|E|²/(2η·0,5 Вт)
  (проверено интегралом и полной моделью 1×8).
- Граница "periodic" игнорирует SetPeriodicBoundaryAngles — задавать `.XPeriodicShift` (град); "unit cell" углы учитывает.
  Флоке-S11: `S1(1),1(1)`. Косоугольная ячейка — см. [[ku-rod-array-ferrite]].
- `sqrt()` в выражениях параметров не принимается; имя параметра `sgn` занято.
- Генерация Python-кода через bash heredoc с `\n` внутри строк ломает литералы (реальный перевод строки) — править через Edit.
- Не запускать драйвер CST через `&` внутри обычного вызова bash — процесс умирает вместе с вызовом («Connection has been closed»).
- Секущая плоскость для снимков: `Plot.CutPlaneNormal "y"`, `.CutPlaneRatio 0.5`, `.AbovePlaneMode "hide"`, `.ShowCutPlane True`,
  затем `Plot.ExportImage "путь.png", 1600, 1100`.
- **Круглый волноводный порт, TE11 вырождена:** при `.AdjustPolarization "False"` (и 1 моде) ориентация моды в каждом порту
  выбирается решателем произвольно и МЕНЯЕТСЯ от запуска к запуску (решётка reshetca2, 20 портов: в одном прогоне 16 по y / 4 по x,
  в другом 16 по x / 4 по y → КНД по нужной поляризации 9 дБи вместо 22). Всегда `.AdjustPolarization "True"` + `.PolarizationAngle`
  (90 = E ∥ y для порта в плоскости xy); проверка — экспорт `2D/3D Results\Port Modes\PortN\e1` через ASCIIExport.
  Порт со свободными координатами: `.Coordinates "Free"`, `.Orientation "zmin"` (не "positive" — ошибка «improper range»).
- Дальнее поле `GetList("Spherical abs")` в лог. масштабе зависит от настроек нормировки ДН проекта (SetLogNorm) — КНД/КУ считать
  из линейного |E| (`Spherical linear theta/phi abs/phase`) и 1D `Efficiencies` (Rad./Tot.).
- **TD на видеокарте (RTX 4070 SUPER, 12 ГБ) - в 7,5 раза быстрее процессора** (13.10.2026, призма 24 спиралей):
  2,8 млрд ячейко-шагов/с против 0,37 на 16 ядрах 7950X; память ~100-115 Б на ячейку -> предел ~100 млн ячеек
  (92,5 млн = 75 % памяти). В истории решателя: `.HardwareAcceleration "True"` + `.MaximumNumberOfGPUs "1"`
  (переменная CST_HWACC_ALLOW_UNVERIFIED_HARDWARE уже задана). Большие модели - по диапазонам (fmin/fmax на диапазон),
  иначе сетка по верхней частоте раздувает число ячеек (призма: 169 млн на 1-6,2 ГГц, 32/45/138 млн на L/S/C).
- Тонкие детали многих элементов (коаксиалы, провода) дают сквозные линии hex-сетки на всю область: 24 элемента
  в 8 разных местах - в 3-4 раза больше ячеек, чем 9 элементов. `Equilibrate` 1,5 -> 3 снимает ~25 %.
- Волноводный порт в hex-сетке - только в плоскости, перпендикулярной оси; на гранях под 45° - дискретный порт в торце
  коаксиала (штырь не доходит 0,5 мм до глухой заглушки, порт в зазоре). Копии тел поворотом (`Transform` Rotate,
  `.MultipleObjects "True"`, `.Repetitions 7`) называются `<имя>_1..._7`; порты поворотом не копируются - задавать
  координатами. Возбуждение части портов: `.StimulationPort "Selected"` + `.ActivateExcitation "portmode", "N", "1", "True"`.
- Поворот ДН встроенного элемента интерполяцией по φ: сначала снести фазу к фазовому центру элемента
  (exp(-jk r̂·r0)), иначе при R ≈ 0,3 м на C (шаг 2°) ложная рябь 1-2 дБ.
- Цепочки заданий в PowerShell 5.1: файл .ps1 без BOM читается как ANSI - кириллица в шаблоне Select-String ломается.
  Ждать по PID: `Wait-Process -Id (Get-Content _py_pid.txt)` (Out-File пишет pid в UTF-16 - Get-Content читает).
- **CST 2026: одновременное возбуждение по-новому.** `.SimultaneousExcitation "True"` + `.ExcitationPortMode` молча
  игнорируются — решатель гоняет порты по одному («Solver cycle 1..N, Stimulation at port k»). Нужно:
  `CombineResults.Reset/.SetOffsetType "phase"/.SetReferenceFrequency f/.SetLabel L/.SetExcitationValues "port","k",1,amp,phase/.AddToExcitationList`,
  затем `Solver.StimulationPort "Selected"`, `.ResetExcitationModes`, `.ActivateExcitation "Simultaneous", L, "1", "True"`
  (справка: VBA_3D/special_vbapostproc/combineresults_object). Скрипты второго ПК (CST 2024, reshetca2/gen.py) так ломаются.
- **Фаза при одновременном возбуждении = задержка.** CST переводит фазу порта в сдвиг сигнала t = φ/(2π·f_ref), т.е. на
  частоте f фаза = φ·f/f_ref (не постоянная, как у фазовращателя, и не истинная задержка, если фазы приведены к ±180°).
  На краях 33–35 ГГц это до ~5° и до 1,4 дБ разницы УБЛ в отдельных точках. Для модели «идеальный фазовращатель» -
  синтез по ДН элементов в решётке (reshetca2\synth.py) с постоянными комплексными весами.
