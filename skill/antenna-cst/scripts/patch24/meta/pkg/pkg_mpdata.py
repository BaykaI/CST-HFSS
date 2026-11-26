# -*- coding: utf-8 -*-
r"""Единый источник характеристик пакета набора метаповерхностей (МП) к изготовленному патчу 2,45 ГГц.

  pkg_mpdata.py <kit.json> <характеристики.json> [--log журнал.txt] [--draft]

Читает runs\<тег>\data.npz и metrics.json (и cuts.npz, если он есть), считает характеристики каждой МП и патча
без МП по одним правилам и пишет их в один JSON. Графики (pkg_plots.py), паспорт (pkg_passport.py) и наглядный
лист берут числа только из этого JSON (или из того же словаря build_chars() в памяти). В runs ничего не пишет,
CST не запускает. JSON служебный (в разделе "service" теги прогонов и пути), его место вне пакета.

Код выхода: 0 без ошибок, 2 ошибки сборки: медь колец ближе HOLE_KEEP к оси стойки, check_geom не пуст, нет места
ни под ключ, ни под метку ориентации (у рисунка без симметрии поворота на 90°), толщина FR4 не из ряда Резонита,
параметры платы в kit.json отличаются от расчёта больше GEOM_TOL, неверное обозначение (у МП из нескольких плат нет
обозначения одной из плат), нет данных прогона, винт длиннее 40 мм. При ошибках JSON не пишется, с --draft
пишется для просмотра пробного набора (код выхода всё равно 2).

kit.json: {"base_tag": "b0", "items": [{"key", "title", "tag", "designation", "execution", "params"}, ...]}
  необязательно у набора: "assembly" (МГТУ.464656.544), "patch" (МГТУ.464656.281), "cuts_dir" (только для
  проверок: <папка>\<тег>\cuts.npz берётся раньше runs\<тег>\cuts.npz);
  у элемента: "ref_freqs" [f1, f0, f2] в ГГц (по умолчанию 2,40/2,45/2,50; f0 средняя, рабочая полоса f1...f2),
  "kind" wide | gain | tune | pol (иначе по словам title), "tol" [тег | {"tag", "label"}], "gerber_dir" (иначе key);
  у МП из нескольких плат обозначение каждой платы: "designation_low" (плата params["low"]), "designation_top"
  (основная плата, params без вложенных словарей), "designation_top2" (плата params["top2"]).

МП из одной, двух или трёх плат (mslib.sub_params): нижняя плата params["low"], основная (params без low и top2),
третья над основной params["top2"], gm каждой от меди патча. В характеристиках у элемента board это верхняя плата
(как раньше единственная), boards[] все платы снизу вверх, n_boards их число, two_layer истина при двух и трёх
платах. У каждой платы role low | top | top2 | single (роль в параметрах: при трёх платах основная плата top стоит
посередине) и name по месту в пакете (board_names): "" у одной платы, «нижняя», «верхняя» у двух, «нижняя»,
«средняя», «верхняя» у трёх. Дальше designation, gerber_dir (<key>_<name>, у одной платы key), свой ключ, метка,
симметрия и описание. Крепление одно на МП: ярусы втулок tiers[] (под нижнюю плату и между платами, у яруса where
«под нижнюю плату», «между платами», «между нижней и средней платами») и один крепёж через все платы в стойку патча.

Правила (одни для всех документов):
  полоса (K_стU <= 1,4 и <= 2, КЭ >= 0,7 на оси, КЭ >= 0,7 и >= 0,6 в конусе 45°) это участок всего диапазона
  расчёта, содержащий f0, края по линейной интерполяции пересечения порога, точный край округляется до 1 МГц один раз
  (lo_mhz, hi_mhz, seg_mhz; края lo, hi в JSON до 0,1 МГц для графиков), ширина по округлённым краям; если такого
  участка нет, полосы нет: «нет (ближайшая A-B МГц, без f0)» и отдельно перекрытие условия с рабочей полосой;
  доля полосы в процентах от её средней частоты;
  минимумы K_стU по всему диапазону расчёта со значимостью не меньше 0,001, глобальный минимум отдельно;
  наибольший K_стU в рабочей полосе по точкам внутри полосы и интерполированным значениям на её краях (та же сетка,
  что у значений на опорных частотах); так же наименьший КЭ в конусе и размах КЭ на оси в полосе;
  2θ0,5р по правой КП на уровне -3 дБ от максимума сечения (cuts.npz, если есть, иначе сечения 0-90° data.npz);
  КЭ на оси и худший в конусе 45° (минимум по 8 зондам) по зондам дальнего поля, знак плюс у правой КП;
  G_R реализованный КУ правой КП в зените, D_R = G_R / полный КПД; знак круговой поляризации сверяется с
  cst_check_bs из metrics.json (|E_R| совпадает с cstR CST); вывод о свойстве МП verdict(), пороги VERDICT.

JSON (format "mp_chars/1"), частоты в ГГц, ключи частот "%.3f", числа округлены до 4 знаков:
  date, assembly, patch, draft, errors[], warnings[], rules{}, calc_range[lo, hi], window[lo, hi] (общее окно
  графиков по частоте: 2,20-2,70 плюс рабочие полосы, все минимумы с K_стU < 2 и полоса обзора главного опыта
  широкополосной МП, plot_window), dn_full (у всех прогонов сечения ДН
  -180...180), base{ref_freqs, f0, band, chars} (патч без МП на опорных частотах по умолчанию),
  items[]{key, title, label, kind, kind_ru, designation, execution, assembly_ex, gerber_dir, color, ref_freqs, f0,
          band, board{}, mount{}, mp{chars}, base{chars патча без МП на частотах этой МП}, verdict{status, text,
          rows[]}, tol[], errors[], warnings[]},
  curves{"base" | key: {f[], K[], fa[], ke_axis[], ke_cone[], ff[], GR[], DR[], Gtot[], eff[]}},
  service{kit, fingerprint, runs{...теги, папки, источник ДН, знак КП, замечания...}}.
  chars: calc{date, mesh, nwl, cells, text};
         K{at{}, max_band{K, f}, band_1.4{}, band_2.0{}, minima[{f, K, where, in_window, lowest}], global_min{f, K,
           where, in_window, edge}};
         KE{axis_at{}, cone_at{}, axis_max{KE, f, in_window}, axis_range_band[min, max], cone_min_band{KE, f},
            band_axis_0.7{}, band_axisL_0.7{} (КЭ <= -0,7, левая КП), band_cone_0.7{}, band_cone_0.6{}};
         G{GR_at{}, GL_at{}, DR_at{}, Gtot_at{}, Dtot_at{}, eff_at{}, GR_band[min, max], Gtot_band[min, max]}
           (дБи, КПД долей единицы; между мониторами дальнего поля линейно, вне них null);
         pol{tau_at{} (угол большой оси эллипса в зените от x к y, град), ke_zenith_at{}, field_at{f: {ex: [re, im],
             ey: [re, im]}} (поле в зените, x = θ^, y = φ^ при φ = 0, |ex|² + |ey|² = 1)};
         DN{full, theta[lo, hi], hpbw_R{f: {"0" | "45" | "90" | "135": {w, left, right, lvl, peak_th, full} | null}},
            hpbw_R_range{f: [min, max]}, fb_db{f} (полная мощность зенит к надиру, только по cuts.npz),
            hpbw_lin{f: {tau, cuts{"0" | "90": {...}}}} (только у поляризационной МП: Людвиг-3 вдоль оси τ МП)}.
  полоса: {thr, cond, f0, all[{lo, hi, lo_mhz, hi_mhz, mhz, pct, lo_open, hi_open, text}], at_f0{...} | null,
           nearest{...} | null,
           mhz (ширина at_f0 или null), overlap_mhz, band_mhz, text, overlap_text, cell}.
  calc: {date, mesh, nwl, cells, text, range[lo, hi] (диапазон расчёта этого прогона, ГГц), range_text}.
  K.minima только с K_стU <= MIN_SHOW_K (3): более высокие локальные минимумы при сильном рассогласовании не
         ожидаемые значения, они в K.minima_hidden (для журнала).
  board: role, name, designation, gerber_dir, N, n, removed, am, amy, pm, pmy, wm, cm, rot, Sm, tm, gm, side, shape,
         eps_m, tand_m, hole_clear, hole_keep, key{use, xy, d, clearance}, corner{xy (стойки в точках ±xy; ±xy), d},
         mark{xy, side} | null (метка по pkg_eskd.find_mark, только у платы без ключа), sym90, same_diag,
         n_corner, n_hole, loop (одно кольцо: петля), z_bot, z_top, text, text_short, text_place (где плата).
  items[].two_layer, items[].boards[] (см. выше), items[].calc_range (диапазон расчёта с МП).
  verdict.rows (строки, по которым сделан вывод): K_band_1.4, K_band_2.0, K_max_band, K_minima, KE_band_axis_0.7,
         KE_axis_f0, GR_f0, hpbw_f0, tau_f0; delta: K_band, KE_band (МГц) | GR (дБ) | f_min_mhz | KE.
         У широкополосной МП (kind wide) свойство это полоса согласования: строки свойства K_band_1.4, K_band_2.0 и
         K_max_band, совместная полоса (joint) и полоса КЭ сравниваются с патчем как остальные характеристики, K_стU
         на краях рабочей полосы сравнивается отдельно (K_edge_lo, K_edge_hi, в таблицах таких строк нет).
  mount: tiers[{n, gap, spacer, pieces[], cut{blank, to} | null, below, above, short, text}] (ярусы втулок снизу
         вверх: под нижнюю плату, между платами), spacer (есть ли втулки), pieces/cut (первый ярус, старые имена),
         n_boards, stack (толщина пакета под гайкой или головкой винта до стойки: платы МП, втулки, плата патча),
         fastener «screw» | «stud», screw_L (покупная длина винта, у шпильки null), trim_to | null (укоротить до),
         stud_L | null (длина шпильки), nut (есть ли гайка), screw_calc (пакет + ENGAGE_CUT), engage (ввинчивание в
         стойку номинальное), engage_lim [от, до] (с допуском длины винта или по оборотам шпильки), engage_range
         [ENGAGE_MIN, ENGAGE_MAX], top_h (высота крепежа над верхней платой: головка винта или гайка с концом
         шпильки), t_patch, standoff, spacer_text, spacer_short («3 мм» | «под нижнюю плату 3 мм, между платами ...»),
         fast_short («винт М2,5×12», «шпилька М2,5×32±0,5 мм с гайкой М2,5»), screw_text, screw_short (то же без слова
         «винт», старые имена), engage_text, kit_lines[] (строки спецификации крепежа на одну МП), rule (правило
         подбора крепежа словами), worst_engage (наибольшее ввинчивание при допусках).
  Правило крепежа: ближайший винт из ряда SCREWS (полиамидные винты М2,5 в продаже, до 25 мм) с ввинчиванием
  ENGAGE_MIN...ENGAGE_MAX; если такого нет, наименьший более длинный из ряда, укороченный до ввинчивания ENGAGE_CUT
  (±TRIM_TOL); если и такого нет, шпилька М2,5 из полиамидного резьбового прутка (длина до целого мм вверх,
  ±STUD_TOL) с гайкой сверху, ввинчивание STUD_TURNS оборотов.
  Состав набора parts_list(): поз. 1 антенна, платы по возрастанию обозначений, прочие изделия по наименованию (винт,
  втулка, гайка, шпилька) и длине; одни номера позиций у СБ, паспорта и наглядного листа.
  У элемента набора поле probe_params (строка с причиной) переводит расхождение параметров платы с расчётом из ошибки
  в предупреждение: только для проверки генераторов на пробном наборе, такой пакет не выпускается."""
import datetime
import hashlib
import itertools
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True               # не оставлять __pycache__ в чужих папках
HERE = Path(__file__).resolve().parent
META = Path(r"C:\WORK\patch24\meta")
RUNS = META / "runs"
for _p in (META, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import mslib  # noqa: E402

PL = mslib.PL
BASEP = mslib.BASE
FORMAT = "mp_chars/1"
MESH_XF = dict(nwl=50, nbox=50, ratio=40)    # сверхмелкая сетка mslib.run_ms (mesh_xf)

F0 = 2.45                    # центральная частота патча, ГГц
REF_DEF = (2.40, 2.45, 2.50)  # опорные частоты по умолчанию
BAND = (REF_DEF[0], REF_DEF[-1])
FDN = REF_DEF                # старое имя
WIN_DEF = (2.20, 2.70)       # окно графиков по умолчанию (набор расширяет его в chars["window"])
WIN = WIN_DEF                # старое имя
K_THR = (1.4, 2.0)           # пороги K_стU для полос
KE_THR = 0.7                 # порог КЭ
KE_THR2 = 0.6                # второй порог КЭ (конус)
MIN_PROM = 0.001             # значимость минимума K_стU (данные расчёта без шума, отсекаются только плоские участки)
MIN_SHOW_K = 3.0             # минимумы K_стU выше этого (сильное рассогласование) не ожидаемые значения, не выводятся
WIN_MIN_K = 2.0              # минимумы с меньшим K_стU всегда попадают в окно графиков
FF_TOL = 0.0015              # монитор дальнего поля совпадает с опорной частотой, ГГц
TAU_KE_MAX = 0.9             # при |КЭ| больше этого ось эллипса не определена (эллипс почти круг)
KEY_DEFAULT = (0.0, 23.5)    # ключ ориентации, как в ms_gerber.py
KEY_KEEP = 1.5               # ключ ⌀1,6 ставится, если медь не ближе 1,5 мм к его оси (как ms_gerber.py, pkg_eskd.py)
# смещённый ключ: если в штатном месте ключа медь, а рисунок платы не симметричен при повороте на 90°, ключевое
# отверстие ⌀1,6 сдвигается вдоль кромки от штатного места к свободной от меди зоне (его сверлит завод)
KEY_SHIFT_CU = 1.5           # от края смещённого ключа до меди не меньше, мм
KEY_SHIFT_BUSH = 1.0         # от края смещённого ключа до края втулки ⌀5 на угловом отверстии не меньше, мм
KEY_SHIFT_EDGE = 2.0         # от края смещённого ключа до края платы не меньше, мм
KEY_SHIFT_STEP = 1.0         # шаг перебора смещения вдоль кромки, мм (целые миллиметры в таблице отверстий)
KEY_SHIFT_MAX = 10.0         # наибольшее смещение от штатного места, мм (ключ остаётся рядом с ключом платы патча)
KEY_BUSH_D = 5.0             # наружный диаметр втулки (и размер гайки М2,5 под ключ), мм
FR4_STD = (0.5, 0.8, 1.0, 1.2, 1.5, 2.0)              # толщины FR4 Резонита, мм (иная толщина: ошибка сборки)
GM_MIN = 0.5                 # при меньшем зазоре втулок нет, плата МП лежит на плате патча (или на нижней плате)
SPACERS = (3, 5, 8, 10, 12, 15, 20)                    # втулки полиамидные (нейлон) ⌀5/⌀2,7 без резьбы, ходовой ряд, мм
SPACER_TOL = 0.1             # допуск укороченной втулки, мм; зазор, который отличается от суммы стандартных втулок не
                             # больше чем на этот допуск, набирается стандартными втулками без подрезки
SPACER_MIN_CUT = 2.0         # укороченная втулка не короче этого, мм
PIECE_TOL = 0.1              # допуск длины втулки и толщины платы МП 0,8 мм (±0,08) в оценке худшего случая, мм
T_PATCH_TOL = 0.15           # допуск толщины платы патча 1,5 мм, мм
SCREWS = (3, 4, 5, 6, 8, 10, 12, 16, 20, 25)           # винты полиамидные (нейлон) М2,5 в продаже: DIN 84 / ISO 1207
                                                       # для М2,5 до 25 мм, длиннее 25 мм не продаются
PITCH = 0.45                 # шаг резьбы М2,5, мм
STUD_TURNS = 4               # шпилька ввинчивается в стойку на 4 оборота
ENGAGE_STUD = round(STUD_TURNS * PITCH, 3)   # 1,8 мм
NUT_H, NUT_S = 2.0, 5.0      # гайка М2,5 (DIN 934): высота и размер под ключ, мм
STUD_OVER = 1.5              # конец шпильки над гайкой (номинал), мм
STUD_TOL = 0.5               # допуск длины шпильки ±, мм
HEAD_H = 1.7                 # головка винта М2,5 (DIN 84), мм (как на СБ)
LOWER_SCREW = 2.5            # ДОПУЩЕНИЕ: нижний винт антенны М2,5×4 через плату земли 1,5 мм входит в стойку на 2,5 мм
                             # (длина винтов в паспорте патча не указана, перед сборкой глубину резьбы измеряют)
STUD_TURNS_MIN = 3           # наименьшее число оборотов шпильки в стойке, если свободной резьбы меньше расчётной
ENGAGE_MIN, ENGAGE_MAX = 1.5, 2.3   # ввинчивание винта МП в стойку патча М2,5×5, мм: нижние 2,5 мм резьбы стойки
                                    # занимает нижний винт, остаётся 2,5 мм, запас до нижнего винта не меньше 0,2 мм
ENGAGE_RANGE = (ENGAGE_MIN, ENGAGE_MAX)
ENGAGE_CUT = 1.9             # ввинчивание укороченного винта (середина допуска), мм
ENGAGE = ENGAGE_CUT          # старое имя: номинальное ввинчивание, мм (у стандартного винта своё, mount["engage"])
TRIM_TOL = 0.1               # допуск укороченного винта ±, мм (ввинчивание 1,9 мм в пределах 1,8...2,0)
PA = "полиамид (нейлон)"     # материал крепежа одним словом во всех документах
GEOM_TOL = 0.015             # размеры платы в наборе и в расчёте совпадают с этой точностью, мм (иначе ошибка)
LEN_KEYS = ("am", "amy", "pm", "pmy", "wm", "cm", "Sm", "tm", "gm")   # размеры платы МП, мм
RUN_KEYS = ("gpu", "ff", "cuts", "mesh_fine", "mesh_xf", "gap_min")  # настройки расчёта, не параметры платы
#                 (gap_min это порог проверки зазора между кольцами в mslib.check_geom, геометрию он не меняет)
ROLE_RU = {"low": "нижняя", "top": "верхняя", "top2": "верхняя", "single": ""}   # старое имя: имена плат даёт
#                                  board_names() по числу плат (при трёх платах основная плата top «средняя»)
ROLES = ("low", "top", "top2")   # платы МП снизу вверх: нижняя (params["low"]), основная, третья (params["top2"])
SUB_KEYS = ("low", "top2")       # вложенные словари дополнительных плат в параметрах МП
NAME_SETS = {1: [""], 2: ["нижняя", "верхняя"], 3: ["нижняя", "средняя", "верхняя"]}
NAME_FORMS = {"нижняя": ("нижнюю", "нижней"), "средняя": ("среднюю", "средней"), "верхняя": ("верхнюю", "верхней")}
DES_KEY = {"low": "designation_low", "top": "designation_top", "top2": "designation_top2"}
N_WORD = {1: "одна плата", 2: "две платы", 3: "три платы"}
VERDICT = dict(wide_mhz=5.0, wide_kmax=2.0, gain_db=(1.0, 0.3), tune_mhz=(40.0, 15.0), pol_lin=(0.3, 0.5),
               pol_left=-0.7, hpbw_deg=2.0, joint_mhz=(20.0, 5.0))
# wide: свойство это широкая полоса согласования. Полоса K_стU ≤ 1,4 (связный участок с f0) шире, чем у патча, не меньше
# чем на порог окраски полос KEEP["bw_same"] (большее из 15 МГц и 10 % полосы патча), и K_стU ≤ 1,4 во всей рабочей
# полосе - выражено; шире больше чем на wide_mhz, но меньше порога - слабо. Полоса K_стU ≤ 2 и наибольший K_стU в рабочей
# полосе это строки того же свойства. Совместная полоса (K_стU ≤ 1,4 и КЭ ≥ 0,7 на оси одновременно) и полоса КЭ это
# сохранённые или попутные характеристики (keep_rows, порог полосы КЭ). joint_mhz - старое имя, не используется.
KEEP = dict(
    k_req=1.4,              # требование пакета патча: K_стU в рабочей полосе не больше 1,4
    k_same=0.06,            # наибольший K_стU в рабочей полосе: отличие от патча до 0,06 считается сохранением
    bw_same=(15.0, 0.10),   # полоса K_стU ≤ 1,4: отличие до 15 МГц или до 10 % ширины у патча считается сохранением
    ke_bw_same=(10.0, 0.15),  # полоса КЭ ≥ 0,7 на оси: то же, 10 МГц или 15 %
    shift_mhz=5.0,          # сдвиг середины полосы КЭ, который называется (и считается ценой)
    ke_same=0.05,           # КЭ на оси на f0 и худший КЭ в конусе 45° на f0
    ke_req=0.7,             # круговая поляризация на оси на f0 сохранена, если КЭ не ниже 0,7
    g_same=0.3,             # КУ в зените, дБ
    eff_same=0.02,          # полный КПД на опорных частотах: снижение до 0,02 (около 0,1 дБ) считается сохранением
    kmin_same=0.05,         # глубина наименьшего минимума K_стU: ухудшение до 0,05 считается сохранением
    pol_ideal=0.2,          # поляризационная МП: |КЭ| в рабочей полосе не больше 0,2 без оговорки
    edge_mhz=5.0,           # минимум K_стU ближе этого к краю рабочей полосы называется «на краю»
    tol_joint=0.15,         # допуски: полоса K_стU ≤ 1,4 широкополосной МП уже номинала больше чем на 15 %
    tol_gain=0.3)           # допуски: КУ ниже номинала больше чем на 0,3 дБ
# Оценка строк (marks): good - лучше, чем у патча; same - сохранено; cost - хуже, чем у патча, но требование выполнено;
# bad - требование не выполнено. Вывод зелёный, если свойство выражено и нет строк bad (цена видна жёлтыми строками).
VERDICT_WORDS = {"есть": "выражено", "слабо": "выражено слабо", "нет": "не выражено",
                 "нет расчёта": "не оценено (нет расчёта)", "": "не оценивалось"}   # «свойство ... »
CUT_PHIS = (0, 45, 90, 135)
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
BASE_COLOR = "#52514e"
KIND_RU = {"wide": "широкополосная", "gain": "направленная", "tune": "перестройка частоты",
           "pol": "поляризационная", "other": ""}
KIND_WHAT = {"wide": "расширяет полосу согласования антенны (полосу частот, в которой K_стU ≤ 1,4 и K_стU ≤ 2)",
             "gain": "повышает коэффициент усиления в зените и сужает главный лепесток ДН",
             "tune": "сдвигает рабочую частоту антенны",
             "pol": "превращает круговую поляризацию патча в линейную",
             "other": "меняет характеристики патча"}
PARAM_RU = {"gm": ("зазор над патчем", "мм"), "eps_m": ("ε FR4 платы МП", ""), "tand_m": ("tg δ FR4 платы МП", ""),
            "tm": ("толщина платы МП", "мм"), "am": ("сторона кольца", "мм"), "amy": ("сторона кольца по y", "мм"),
            "pm": ("шаг колец", "мм"), "pmy": ("шаг колец по y", "мм"), "wm": ("ширина полоски кольца", "мм"),
            "cm": ("срез угла кольца", "мм"), "rot": ("поворот рисунка", "°"), "Sm": ("сторона платы МП", "мм"),
            "Nm": ("число колец в ряду", ""), "ccut": ("срез углов решётки", ""),
            "cscale": ("масштаб угловых колец", ""), "hcut": ("кольца у стоек", ""), "eps": ("ε FR4 плат патча", ""),
            "tand": ("tg δ FR4 плат патча", ""), "ms_side": ("сторона колец", ""), "ms_shape": ("форма колец", "")}
RULES = dict(
    K_thr=list(K_THR), KE_thr=KE_THR, KE_cone_thr=[KE_THR, KE_THR2], min_prom=MIN_PROM,
    band="участок всего диапазона расчёта, содержащий f0, края по интерполяции пересечения порога. Если такого нет, "
         "полосы нет, даются ближайший участок и перекрытие с рабочей полосой",
    joint="совместная полоса: K_стU не больше 1,4 и КЭ на оси не меньше 0,7 одновременно, связный участок с f0",
    keep=KEEP,
    pct="от средней частоты полосы", minima="весь диапазон расчёта, значимость не меньше 0,001, K_стU не больше 3",
    k_max="точки внутри рабочей полосы и интерполированные значения на её краях",
    hpbw="правая КП, -3 дБ от максимума сечения", ke="зонды дальнего поля, плюс у правой КП; конус 45° минимум по 8 "
    "азимутам", gain="G_R реализованный КУ правой КП в зените, D_R = G_R / полный КПД", verdict=VERDICT,
    tau="угол большой оси эллипса в зените по монитору; не определён при |КЭ| > 0,9",
    screw="ближайший винт из ряда до 25 мм с ввинчиванием в стойку 1,5...2,3 мм, иначе ближайший длиннее, укороченный "
          "до ввинчивания 1,9±0,1 мм, иначе шпилька из резьбового прутка с гайкой, 4 оборота в стойку")


# ------------------------------------------------------------------ форматирование
def fc(x, nd=2):
    """Число с десятичной запятой; None/nan -> '-'."""
    if x is None:
        return "-"
    try:
        if not np.isfinite(x):
            return "-"
    except TypeError:
        return str(x)
    s = "%.*f" % (nd, x)
    if s.lstrip("-").strip("0,.") == "":
        s = s.lstrip("-")
    return s.replace(".", ",")


def fsign(x, nd=1):
    """Со знаком: +1,2 / -0,4."""
    if x is None or not np.isfinite(x):
        return "-"
    s = fc(x, nd)
    return s if s.startswith("-") or s.strip("0,") == "" else "+" + s


def rhu(x):
    """Округление половины вверх (2202,5 -> 2203), как в отчётах; round() Python округлял бы к чётному."""
    return int(math.floor(float(x) + 0.5 + 1e-9))


def dprint(a, b, nd=2):
    """Разность a - b так, как её получают вычитанием напечатанных чисел (каждое с nd знаками, как в таблицах): 8,20
    против 7,05 дБи это +1,15 дБ, а не +1,1 по точным значениям. Одна разность во всех документах."""
    return round(round(float(a), nd) - round(float(b), nd), nd)


def fmhz(f):
    return "%d" % rhu(float(f) * 1000)


def fg(x):
    """Размер в мм без лишних нулей, до 0,01 мм, как на чертежах ЕСКД: 3 / 0,8 / 14,5 / 12,65."""
    return ("%g" % (round(float(x), 2) + 0.0)).replace(".", ",")


def fk(f):
    """Ключ частоты в словарях JSON."""
    return "%.3f" % float(f)


def fint(n):
    """Целое с неразрывным пробелом между тысячами: 181 602."""
    return "{:,}".format(int(n)).replace(",", "\u00a0")


def plural(n, forms):
    """Согласование с числом: forms = ("ячейка", "ячейки", "ячеек")."""
    n = abs(int(n)) % 100
    if 11 <= n <= 19:
        return forms[2]
    n %= 10
    return forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]


def sgn_int(v):
    v = int(round(v))
    return "%+d" % v if v else "0"


def ref_text(ref, nd=2):
    return " / ".join(fc(q, nd) for q in ref)


def band_text_ghz(band):
    return "%s-%s" % (fc(band[0], 2), fc(band[1], 2))


def where(f, band):
    if band[0] - 1e-9 <= f <= band[1] + 1e-9:
        return "в полосе"
    return "ниже полосы" if f < band[0] else "выше полосы"


def min_place(f, band, edge=None):
    """Где стоит минимум K_стU относительно рабочей полосы: (слова, внутри ли полосы). У края полосы (ближе
    KEEP["edge_mhz"]) это называется прямо: «на верхнем краю рабочей полосы», «на 3 МГц выше рабочей полосы»."""
    edge = (KEEP["edge_mhz"] if edge is None else edge) / 1000.0
    F, B0, B1 = rhu(f * 1000), rhu(band[0] * 1000), rhu(band[1] * 1000)
    if F < B0:
        return ("на %d МГц ниже рабочей полосы" % (B0 - F)) if B0 - F <= rhu(edge * 1000) else "ниже рабочей полосы", False
    if F > B1:
        return ("на %d МГц выше рабочей полосы" % (F - B1)) if F - B1 <= rhu(edge * 1000) else "выше рабочей полосы", False
    if F - B0 <= rhu(edge * 1000):
        return "на нижнем краю рабочей полосы", True
    if B1 - F <= rhu(edge * 1000):
        return "на верхнем краю рабочей полосы", True
    return "в рабочей полосе", True


def mins_place_text(K, band):
    """Минимумы K_стU с местом: «1,16 на 2500 МГц, на верхнем краю рабочей полосы». -> (текст, есть ли минимум в
    рабочей полосе, все ли минимумы строго внутри, без краёв)."""
    ms = (K or {}).get("minima") or []
    if not ms:
        g = K["global_min"]
        return "минимума нет, наименьший %s на %s МГц%s" % (fc(g["K"], 2), fmhz(g["f"]),
                                                          " (край расчёта)" if g.get("edge") else ""), False, False
    pl = [min_place(m["f"], band) for m in ms]
    txt = " и ".join("%s на %s МГц, %s" % (fc(m["K"], 2), fmhz(m["f"]), w) for m, (w, _) in zip(ms, pl))
    return txt, any(i for _, i in pl), any(w == "в рабочей полосе" for w, _ in pl)


def pol_words(e):
    if e is None:
        return "-"
    if e >= 0.7:
        return "круговая правая"
    if e <= -0.7:
        return "круговая левая"
    if abs(e) <= 0.3:
        return "почти линейная"
    return "эллиптическая " + ("правая" if e > 0 else "левая")


def safe_name(s):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", s).strip("_")


def item_label(e):
    return "%s «%s»" % (e["key"], e["title"]) if e.get("title") else e["key"]


def range_text(rng, nd=1):
    """Диапазон расчёта «2,0-2,9» (ГГц)."""
    return "%s-%s" % (fc(rng[0], nd), fc(rng[1], nd))


def tau_text(c, f, unit=True):
    """Ось эллипса поляризации в зените на частоте f по характеристикам c (mp или base): «-3°»; «не определена
    (КЭ 0,95)» при |КЭ| > TAU_KE_MAX; «н/д (нет расчёта)», если на этой частоте нет монитора дальнего поля."""
    pol = (c or {}).get("pol") or {}
    tau = (pol.get("tau_at") or {}).get(fk(f))
    ke = (pol.get("ke_zenith_at") or {}).get(fk(f))
    if tau is None:
        return "н/д (нет расчёта)"
    if ke is not None and abs(ke) > TAU_KE_MAX:
        return "не определена (КЭ %s)" % fc(abs(ke), 2)
    return ("%s°" % fc(tau, 0)) if unit else fc(tau, 0)


def beam_text(c, f, p0, unit=True):
    """2θ0,5р правой КП из характеристик: «78°»; «н/д (нет расчёта)», если на этой частоте нет дальнего поля;
    «не определена», если уровень -3 дБ не пересечён в пределах данных."""
    d = ((c or {}).get("DN") or {}).get("hpbw_R") or {}
    b = (d.get(fk(f)) or {}).get(str(p0))
    if not b:
        return "н/д (нет расчёта)"
    if b.get("w") is None:
        return "не определена"
    return ("%s°" % fc(b["w"], 0)) if unit else fc(b["w"], 0)


# ------------------------------------------------------------------ полосы, минимумы
def runs_true(ok):
    idx = np.flatnonzero(ok)
    if not len(idx):
        return []
    sp = np.flatnonzero(np.diff(idx) > 1)
    st = np.r_[idx[0], idx[sp + 1]]
    en = np.r_[idx[sp], idx[-1]]
    return list(zip(st.tolist(), en.tolist()))


def _cross(x1, x2, y1, y2, thr):
    if y2 == y1:
        return float(x1)
    return float(x1 + (thr - y1) * (x2 - x1) / (y2 - y1))


def segments(x, y, cond, thr):
    """Все связные участки выполнения условия (y <= thr или y >= thr) по всему диапазону, края интерполированы.
    Края точные (без промежуточного округления): до 1 МГц их округляет один раз _seg_fmt (lo_mhz, hi_mhz)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = (y <= thr) if cond == "<=" else (y >= thr)
    out, n = [], len(x)
    for a, b in runs_true(ok):
        lo = _cross(x[a - 1], x[a], y[a - 1], y[a], thr) if a > 0 else float(x[0])
        hi = _cross(x[b], x[b + 1], y[b], y[b + 1], thr) if b < n - 1 else float(x[-1])
        if hi - lo < 1e-4:
            continue
        out.append(dict(lo=float(lo), hi=float(hi), lo_open=bool(a == 0), hi_open=bool(b == n - 1)))
    return out


def seg_mhz(s):
    """Края участка полосы в МГц так, как они напечатаны: одно округление точного края до 1 МГц половиной вверх
    (_seg_fmt, поля lo_mhz и hi_mhz). Края lo и hi в файле характеристик округлены до 4 знаков ГГц (0,1 МГц), повторное
    округление по ним дало бы двойное округление, поэтому все документы берут края отсюда. -> (нижний, верхний)."""
    if s.get("lo_mhz") is not None and s.get("hi_mhz") is not None:
        return int(s["lo_mhz"]), int(s["hi_mhz"])
    return rhu(s["lo"] * 1000), rhu(s["hi"] * 1000)


def _seg_fmt(s, pct=True):
    LO, HI = rhu(s["lo"] * 1000), rhu(s["hi"] * 1000)      # точный край, одно округление до 1 МГц
    s["lo_mhz"], s["hi_mhz"] = LO, HI
    s["mhz"] = HI - LO
    s["pct"] = round(100.0 * (HI - LO) / ((HI + LO) / 2.0), 1) if HI + LO else None
    t = "%d-%d МГц (%d МГц" % (LO, HI, HI - LO)
    if pct:
        t += ", %s %%" % fc(s["pct"], 1)
    if s["lo_open"] or s["hi_open"]:
        t += ", край расчёта"
    s["text"] = t + ")"
    return s


def band_rule(x, y, cond, thr, f0, band, pct=True):
    """Единое правило полосы: участок, содержащий f0; иначе «нет», ближайший участок и перекрытие с рабочей полосой."""
    return band_of_segments(segments(x, y, cond, thr), cond, thr, f0, band, pct)


def joint_band(xk, yk, xe, ye, f0, band, pct=False):
    """Совместная полоса: K_стU ≤ K_THR[0] и КЭ на оси ≥ KE_THR одновременно. Участки двух условий пересекаются,
    дальше то же правило полосы (связный участок с f0, перекрытие с рабочей полосой)."""
    out = []
    for a in segments(xk, yk, "<=", K_THR[0]):
        for b in segments(xe, ye, ">=", KE_THR):
            lo, hi = max(a["lo"], b["lo"]), min(a["hi"], b["hi"])
            if hi - lo < 1e-4:
                continue
            out.append(dict(lo=lo, hi=hi, lo_open=bool((a if a["lo"] >= b["lo"] else b)["lo_open"]),
                            hi_open=bool((a if a["hi"] <= b["hi"] else b)["hi_open"])))
    return band_of_segments(sorted(out, key=lambda s: s["lo"]), "joint", [K_THR[0], KE_THR], f0, band, pct)


def band_of_segments(segs, cond, thr, f0, band, pct=True):
    """Полоса по готовым участкам выполнения условия (см. band_rule)."""
    segs = [_seg_fmt(s, pct) for s in segs]
    at = next((s for s in segs if s["lo"] - 1e-9 <= f0 <= s["hi"] + 1e-9), None)
    near = None
    if at is None and segs:
        near = min(segs, key=lambda s: min(abs(s["lo"] - f0), abs(s["hi"] - f0)))
    # перекрытие по тем же округлённым до МГц краям, что напечатаны в тексте полосы (ширина и перекрытие сходятся,
    # перекрытие не больше ширины)
    B0, B1 = rhu(band[0] * 1000), rhu(band[1] * 1000)
    ovm = int(sum(max(0, min(seg_mhz(s)[1], B1) - max(seg_mhz(s)[0], B0)) for s in segs))
    bw = B1 - B0
    if at is not None:
        text = at["text"]
    elif near is not None:
        text = "нет (ближайшая %d-%d МГц%s, без %s)" % (seg_mhz(near) + (
            ", край расчёта" if (near["lo_open"] or near["hi_open"]) else "", fmhz(f0)))
    else:
        text = "нет"
    ovt = "в рабочей полосе %d МГц из %d" % (ovm, bw)
    if not segs:
        cell = "нет"
    elif at is not None and ovm >= bw:
        cell = text
    else:
        cell = text + ", " + ovt
    return dict(thr=thr, cond=cond, f0=f0, all=segs, at_f0=at, nearest=near, mhz=(at["mhz"] if at else None),
                overlap_mhz=ovm, band_mhz=bw, text=text, overlap_text=ovt, cell=cell)


def minima_full(x, y, prom=MIN_PROM):
    """Локальные минимумы по всему диапазону расчёта со значимостью >= prom (по всей кривой)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    res, n = [], len(y)
    for i in range(1, n - 1):
        if not (y[i] < y[i - 1] and y[i] <= y[i + 1]):
            continue
        j = i
        while j > 0 and y[j - 1] >= y[i]:
            j -= 1
        k = i
        while k < n - 1 and y[k + 1] >= y[i]:
            k += 1
        p = min(y[j:i + 1].max(), y[i:k + 1].max()) - y[i]
        if p >= prom:
            res.append((float(x[i]), float(y[i])))
    return res


def minima(x, y, win=None, prom=MIN_PROM):
    """Старое имя: минимумы по всему диапазону (окно win больше не ограничивает поиск)."""
    return minima_full(x, y, prom)


def _band_grid(x, band):
    x = np.asarray(x, float)
    return np.r_[band[0], x[(x > band[0] + 1e-9) & (x < band[1] - 1e-9)], band[1]]


def max_in_band(x, y, band):
    """Наибольшее значение в полосе: точки внутри и интерполированные значения на краях (та же сетка)."""
    xs = _band_grid(x, band)
    ys = np.interp(xs, x, y)
    i = int(np.argmax(ys))
    return float(ys[i]), float(xs[i])


def min_in_band(x, y, band):
    xs = _band_grid(x, band)
    ys = np.interp(xs, x, y)
    i = int(np.argmin(ys))
    return float(ys[i]), float(xs[i])


def hpbw(th, gdb):
    """Ширина главного лепестка по -3 дБ от максимума сечения (линейная интерполяция). Главный лепесток это
    максимум сечения; если максимумов несколько (в пределах 0,05 дБ), берётся ближайший к зениту θ = 0."""
    th, gdb = np.asarray(th, float), np.asarray(gdb, float)
    cand = np.flatnonzero(gdb >= gdb.max() - 0.05)
    im = int(cand[np.argmin(np.abs(th[cand]))])
    lvl = float(gdb.max()) - 3.0                     # уровень от истинного максимума, начало обхода у зенита
    left = right = None
    for i in range(im, 0, -1):
        if gdb[i - 1] < lvl:
            t1, t2, g1, g2 = th[i - 1], th[i], gdb[i - 1], gdb[i]
            left = float(t1 + (lvl - g1) * (t2 - t1) / (g2 - g1))
            break
    for i in range(im, len(gdb) - 1):
        if gdb[i + 1] < lvl:
            t1, t2, g1, g2 = th[i], th[i + 1], gdb[i], gdb[i + 1]
            right = float(t1 + (lvl - g1) * (t2 - t1) / (g2 - g1))
            break
    w = (right - left) if (left is not None and right is not None) else None
    return dict(w=w, left=left, right=right, lvl=float(lvl), peak=float(gdb[im]), peak_th=float(th[im]))


def ffdict_series(dct):
    xs = sorted((float(k), float(v)) for k, v in (dct or {}).items() if v is not None)
    return np.array([a for a, _ in xs]), np.array([b for _, b in xs])


def series_at(xs, ys, fq):
    """Значение ряда по мониторам дальнего поля: точное совпадение частоты, между мониторами линейно, вне None."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    if not len(xs):
        return None
    o = np.argsort(xs)
    xs, ys = xs[o], ys[o]
    k = np.flatnonzero(np.abs(xs - fq) <= FF_TOL)
    if len(k):
        v = ys[k[0]]
        return float(v) if np.isfinite(v) else None
    if xs[0] - 1e-9 <= fq <= xs[-1] + 1e-9:
        v = float(np.interp(fq, xs, ys))
        return v if np.isfinite(v) else None
    return None


def ffdict_at(dct, fq):
    x, y = ffdict_series(dct)
    return series_at(x, y, fq)


def _near(arr, val, tol=FF_TOL):
    arr = np.asarray(arr, float)
    if not len(arr):
        return None
    k = int(np.argmin(np.abs(arr - val)))
    return k if abs(arr[k] - val) <= tol else None


def _db(p):
    return 10 * np.log10(np.maximum(p, 1e-12))


# ------------------------------------------------------------------ прогон
class Run:
    r"""Один расчёт runs\<тег>: S11, зонды КЭ, дальнее поле (data.npz), метрики (metrics.json), сечения (cuts.npz)."""

    def __init__(self, tag, cuts_dir=None):
        self.tag = tag
        self.dir = RUNS / tag
        if not (self.dir / "data.npz").exists() or not (self.dir / "metrics.json").exists():
            raise FileNotFoundError("нет data.npz или metrics.json в %s" % self.dir)
        d = np.load(self.dir / "data.npz")
        self.m = json.loads((self.dir / "metrics.json").read_text(encoding="utf-8"))
        self.params = dict(self.m.get("params") or {})
        self.f = d["f"].astype(float)
        self.s11 = d["s11"]
        g = np.abs(self.s11)
        self.K = (1 + g) / (1 - np.minimum(g, 0.999))
        self.date = datetime.datetime.fromtimestamp((self.dir / "data.npz").stat().st_mtime)
        self.notes = []
        # дальнее поле (мониторы)
        self.ffq = d["ff_freqs"].astype(float)
        self.Et, self.Ep = d["Et"], d["Ep"]
        self.th = d["theta"].astype(float)
        self.ph = d["phi"].astype(float)
        self.ng = int(d["ng"])
        self.grz = d["grz"].astype(float)
        self.tot = d["tot"].astype(float)
        z = np.flatnonzero((self.th == 0) & (self.ph % 360 == 0))
        self.i0 = int(z[0]) if len(z) else int(np.flatnonzero(self.th == 0)[0])
        self.theta_max = float(self.th.max())
        self.sign = self._cp_sign()
        # зонды дальнего поля: знаковый КЭ (+ правая)
        self.fa = self.ke_axis = self.ke_cone = self.ke_cone_abs = None
        self.probe45 = {}
        if "probe_0_0_f" in d.files:
            self.fa = d["probe_0_0_f"].astype(float)
            self.ke_axis = self.sign * d["probe_0_0_r"].astype(float)
            for k in sorted(d.files):
                mm = re.match(r"probe_45_([-\d.]+)_r$", k)
                if mm:
                    self.probe45[float(mm.group(1))] = self.sign * np.interp(self.fa, d[k[:-2] + "_f"], d[k])
            if self.probe45:
                self.ke_cone = np.min(np.array(list(self.probe45.values())), axis=0)
                # у линейной поляризации худшим считается наибольший |КЭ| по азимутам (дальше всего от линейной)
                self.ke_cone_abs = np.max(np.abs(np.array(list(self.probe45.values()))), axis=0)
            self._probe_check()
        # полные сечения ДН
        self.cuts, self.cuts_path = None, None
        cands = ([Path(cuts_dir) / tag / "cuts.npz"] if cuts_dir else []) + [self.dir / "cuts.npz"]
        for c in cands:
            if c.exists():
                self.cuts = self._load_cuts(c)
                self.cuts_path = c
                self._cuts_check()
                break

    # --- знак круговой поляризации
    def _cp_sign(self):
        """+1: E_R = (Eθ + jEφ)/√2 (как patchlib), -1: E_R = (Eθ - jEφ)/√2. По cst_check_bs (|E_R| = cstR)."""
        votes = []
        for key, v in (self.m.get("cst_check_bs") or {}).items():
            k = self.ff_k(float(key))
            if k is None or not isinstance(v, dict) or v.get("cstR") is None:
                continue
            et, ep = complex(self.Et[k, self.i0]), complex(self.Ep[k, self.i0])
            rp, rm = abs(et + 1j * ep) / math.sqrt(2), abs(et - 1j * ep) / math.sqrt(2)
            if abs(rp - rm) < 1e-3 * max(rp, rm, 1e-30):
                continue                                   # почти линейная поляризация: знак не различить
            R = float(v["cstR"])
            tol = 1e-3 * max(R, 1e-30)
            votes.append(1 if abs(rp - R) <= tol else -1 if abs(rm - R) <= tol else 0)
        if not votes:
            self.notes.append("нет cst_check_bs: принято E_R = (Eθ + jEφ)/√2, как в patchlib")
            return 1
        if all(s == 1 for s in votes):
            return 1
        if all(s == -1 for s in votes):
            self.notes.append("по cst_check_bs правая КП E_R = (Eθ - jEφ)/√2")
            return -1
        raise ValueError("знак круговой поляризации в %s не сходится с cst_check_bs: %s" % (self.tag, votes))

    def _probe_check(self):
        """КЭ в зените по мониторам и по зонду на оси должны совпадать по знаку (+ правая)."""
        bad = []
        for k, q in enumerate(self.ffq):
            a = self.ke_zenith(k)
            b = float(np.interp(q, self.fa, self.ke_axis))
            if abs(a) > 0.2 and abs(b) > 0.2 and np.sign(a) != np.sign(b):
                bad.append("%s ГГц: монитор %s, зонд %s" % (fc(q, 3), fc(a, 2), fc(b, 2)))
        if bad:
            self.notes.append("знак КЭ монитора и зонда на оси различается: " + "; ".join(bad))

    # --- сечения cuts.npz
    @staticmethod
    def _load_cuts(path):
        z = np.load(path)
        need = ("freqs", "theta", "phis", "Et", "Ep", "cal")
        miss = [k for k in need if k not in z.files]
        if miss:
            raise ValueError("в %s нет полей %s" % (path, ", ".join(miss)))
        fq, th, ph = z["freqs"].astype(float), z["theta"].astype(float), z["phis"].astype(float)
        Et, Ep, cal = np.asarray(z["Et"]), np.asarray(z["Ep"]), z["cal"].astype(float)
        shp = (len(fq), len(ph), len(th))
        if Et.shape != shp or Ep.shape != shp or cal.shape != (len(fq),):
            raise ValueError("в %s размеры Et/Ep %s, cal %s вместо %s" % (path, Et.shape, cal.shape, shp))
        if th[0] > -179.5 or th[-1] < 179.5 or np.any(np.diff(th) <= 0):
            raise ValueError("в %s theta не от -180 до 180 по возрастанию" % path)
        return dict(freqs=fq, theta=th, phis=ph, Et=Et, Ep=Ep, cal=cal)

    def _cuts_check(self):
        """G_R в зените по cuts.npz (|E_R|² · cal) против metrics.json."""
        c = self.cuts
        i0 = int(np.argmin(np.abs(c["theta"])))
        for kf, q in enumerate(c["freqs"]):
            er, _ = self._circ(c["Et"][kf, 0, i0], c["Ep"][kf, 0, i0])
            g = 10 * np.log10(max(abs(er) ** 2 * c["cal"][kf], 1e-12))
            gm = self.G_R(q)
            if gm is not None and abs(g - gm) > 0.1:
                self.notes.append("cuts.npz: G_R в зените на %s ГГц %s дБи против %s по metrics.json" % (
                    fc(q, 3), fc(g, 2), fc(gm, 2)))

    # --- сетка, решатель
    def mesh_name(self):
        ms = self.m.get("mesh") or {}
        if ms and all(ms.get(k) == v for k, v in PL.MESH_COARSE.items()):
            return "грубая"
        if ms and all(ms.get(k) == v for k, v in PL.MESH_FINE.items()):
            return "мелкая"
        if ms and all(ms.get(k) == v for k, v in MESH_XF.items()):
            return "сверхмелкая"
        return "иная"

    def calc_range(self):
        return [round(float(self.f[0]), 3), round(float(self.f[-1]), 3)]

    def calc_info(self):
        ms = self.m.get("mesh") or {}
        mm = re.search(r"cells=(\d+)", str(self.m.get("solver", "")))
        cells = int(mm.group(1)) if mm else None
        nwl = ms.get("nwl")
        parts = []
        if nwl:
            parts.append("%s %s на длину волны" % (nwl, plural(nwl, ("шаг", "шага", "шагов"))))
        if cells:
            parts.append("%s %s" % (fint(cells), plural(cells, ("ячейка", "ячейки", "ячеек"))))
        nm = self.mesh_name()
        text = ("%s сетка" % nm if nm != "иная" else "сетка") + (" (%s)" % ", ".join(parts) if parts else "")
        rng = self.calc_range()
        return dict(date=self.date.strftime("%d.%m.%Y"), mesh=nm, nwl=nwl, cells=cells, text=text, range=rng,
                    range_text="%s ГГц" % range_text(rng))

    def mesh_text(self):
        return self.calc_info()["text"]

    # --- K_стU (старые имена, правила как в run_chars)
    def K_at(self, fq):
        return float(np.interp(fq, self.f, self.K))

    def K_max(self, b=BAND):
        return max_in_band(self.f, self.K, b)

    def K_minima(self):
        return minima_full(self.f, self.K)

    # --- КЭ
    def ke_at(self, fq, which="axis"):
        y = self.ke_axis if which == "axis" else self.ke_cone_abs if which == "cone_abs" else self.ke_cone
        return None if y is None else float(np.interp(fq, self.fa, y))

    # --- КУ, КНД
    def G_R(self, fq):
        return ffdict_at(self.m.get("grhcp_bs_dbi"), fq)

    def D_R(self, fq):
        return ffdict_at(self.m.get("D_R_dbi"), fq)

    def eff(self, fq):
        return ffdict_at(self.m.get("eff_tot"), fq)

    def G_R_series(self):
        return ffdict_series(self.m.get("grhcp_bs_dbi"))

    def D_R_series(self):
        return ffdict_series(self.m.get("D_R_dbi"))

    def eff_series(self):
        return ffdict_series(self.m.get("eff_tot"))

    def G_tot_series(self):
        """Реализованный КУ по обеим поляризациям в зените, дБи (grz из data.npz)."""
        o = np.argsort(self.ffq)
        return self.ffq[o].copy(), _db(self.grz[o])

    def G_L_series(self):
        """Реализованный КУ левой КП в зените, дБи."""
        o = np.argsort(self.ffq)
        out = []
        for k in o:
            er, el = self._circ(self.Et[k, self.i0], self.Ep[k, self.i0])
            out.append(self.grz[k] * abs(el) ** 2 / max(abs(er) ** 2 + abs(el) ** 2, 1e-30))
        return self.ffq[o].copy(), _db(np.array(out))

    def G_tot(self, fq):
        x, y = self.G_tot_series()
        return series_at(x, y, fq)

    # --- дальнее поле
    def ff_k(self, fq, tol=FF_TOL):
        return _near(self.ffq, fq, tol)

    def tau(self, k):
        """Угол большой оси эллипса поляризации в зените от оси x к оси y, град (-90..90)."""
        ex, ey = self.Et[k, self.i0], self.Ep[k, self.i0]
        return float(0.5 * np.degrees(np.arctan2(2 * np.real(ex * np.conj(ey)), abs(ex) ** 2 - abs(ey) ** 2)))

    def ke_zenith(self, k):
        ER, EL = self._circ(self.Et[k, self.i0], self.Ep[k, self.i0])
        a, b = abs(ER), abs(EL)
        return float((a - b) / (a + b + 1e-30))

    def _circ(self, Et, Ep):
        s = getattr(self, "sign", 1)
        return (Et + 1j * s * Ep) / np.sqrt(2), (Et - 1j * s * Ep) / np.sqrt(2)

    def comps(self, Et, Ep, ph, basis="circ", tau_deg=0.0):
        """(основная, кросс): circ - правая/левая КП; lin - Людвиг-3 вдоль угла tau и поперёк."""
        if basis == "circ":
            return self._circ(Et, Ep)
        a = np.radians(np.asarray(ph, float) - tau_deg)
        return Et * np.cos(a) - Ep * np.sin(a), Et * np.sin(a) + Ep * np.cos(a)

    def _pick(self, phival):
        sel = np.flatnonzero(np.isclose(self.ph % 360, phival % 360))
        d = {}
        for i in sel:
            t = float(self.th[i])
            if t not in d or i >= self.ng:          # сечения с шагом 1 град важнее сетки 5 град
                d[t] = int(i)
        return d

    def has_full(self, fq):
        return self.cuts is not None and _near(self.cuts["freqs"], fq) is not None

    def cut(self, fq, p0, basis="circ", tau_deg=0.0):
        """Сечение φ = p0 (θ >= 0) и p0 + 180 (θ < 0): dict(th, main, cross) в дБ к максимуму основной составляющей
        по всем точкам этой частоты, full = True для сечения -180...180 из cuts.npz. None, если частоты нет."""
        c = self.cuts
        if c is not None:
            kf = _near(c["freqs"], fq)
            jp = _near(c["phis"] % 360, p0 % 360, tol=0.01)
            if kf is not None and jp is not None:
                th = c["theta"]
                phg = np.where(th[None, :] >= 0, c["phis"][:, None], c["phis"][:, None] + 180.0)
                mn, cr = self.comps(c["Et"][kf], c["Ep"][kf], phg, basis, tau_deg)
                pm, px = np.abs(mn) ** 2, np.abs(cr) ** 2
                norm = pm.max()
                return dict(th=th.copy(), main=_db(pm[jp] / norm), cross=_db(px[jp] / norm), full=True)
        k = self.ff_k(fq)
        if k is None:
            return None
        mn, cr = self.comps(self.Et[k], self.Ep[k], self.ph, basis, tau_deg)
        pm, px = np.abs(mn) ** 2, np.abs(cr) ** 2
        norm = pm.max()
        a, b = self._pick(p0), self._pick(p0 + 180)
        pts = sorted([(t, i) for t, i in a.items()] + [(-t, i) for t, i in b.items() if t > 0])
        th = np.array([t for t, _ in pts])
        ii = np.array([i for _, i in pts])
        return dict(th=th, main=_db(pm[ii] / norm), cross=_db(px[ii] / norm), full=False)

    def beam(self, fq, p0, basis="circ", tau_deg=0.0):
        c = self.cut(fq, p0, basis, tau_deg)
        if c is None:
            return None
        b = hpbw(c["th"], c["main"])
        b["full"] = c["full"]
        return b

    def beam_sum(self, fq, p0):
        """Ширина главного лепестка суммы правой и левой КП (полная мощность, её даёт сложение мощностей при двух
        ортогональных положениях линейной антенны) в сечении φ = p0: словарь как у hpbw() или None."""
        c = self.cut(fq, p0, "circ")
        if c is None:
            return None
        tot = 10 ** (np.asarray(c["main"]) / 10) + 10 ** (np.asarray(c["cross"]) / 10)
        b = hpbw(c["th"], 10 * np.log10(np.maximum(tot / tot.max(), 1e-12)))
        b["full"] = c["full"]
        return b

    def fb_db(self, fq):
        """Отношение полной мощности в зените к мощности в надире, дБ (только по cuts.npz)."""
        c = self.cuts
        if c is None:
            return None
        kf = _near(c["freqs"], fq)
        if kf is None:
            return None
        P = np.abs(c["Et"][kf]) ** 2 + np.abs(c["Ep"][kf]) ** 2
        th = c["theta"]
        i0 = int(np.argmin(np.abs(th)))
        ib = np.flatnonzero(np.abs(th) >= 179.5)
        if not len(ib):
            return None
        return float(10 * np.log10(max(P[:, i0].mean(), 1e-30) / max(P[:, ib].mean(), 1e-30)))


# ------------------------------------------------------------------ плата, крепёж
def guess_kind(item):
    k = str(item.get("kind") or "").strip().lower()
    if k in KIND_RU:
        return k
    t = str(item.get("title") or "").lower()
    for kind, words in (("pol", ("поляриз",)), ("tune", ("перестр", "частот")),
                        ("gain", ("направлен", "усилен")), ("wide", ("широкопол", "полос"))):
        if any(w in t for w in words):
            return kind
    return "other"


def ms_full(params):
    """Полный словарь модели (как run_ms): PL.DEFAULT + BASE + MS_DEFAULT + params, патч всегда BASE."""
    P = dict(PL.DEFAULT)
    P.update(BASEP)
    P.update(mslib.MS_DEFAULT)
    P.update({k: v for k, v in (params or {}).items() if v is not None})
    for k in mslib.PATCH_KEYS:
        P[k] = BASEP[k]
    return P


def ms_keys(P):
    """Параметры метаповерхности (без параметров патча и общих настроек модели)."""
    return {k: v for k, v in P.items() if k not in PL.DEFAULT and k not in BASEP}


def key_hole():
    """Ключ ориентации и угловые отверстия из ms_gerber.py (если не прочитать, (0; 23,5) и ⌀1,6)."""
    try:
        src = (META / "ms_gerber.py").read_text(encoding="utf-8")
        mm = re.search(r"CORNER, CORNER_D, KEY, KEY_D, CLR = ([\d.]+), ([\d.]+), \(([-\d.]+), ([-\d.]+)\), "
                       r"([\d.]+), ([\d.]+)", src)
        if mm:
            return dict(corner=float(mm.group(1)), corner_d=float(mm.group(2)),
                        key=(float(mm.group(3)), float(mm.group(4))), key_d=float(mm.group(5)))
    except OSError:
        pass
    return dict(corner=abs(mslib.HOLES[0][0]), corner_d=2.7, key=KEY_DEFAULT, key_d=1.6)


def key_place(Pb):
    """Место ключевого отверстия ⌀1,6 одной платы МП (параметры без вложенных low и top2). Единый источник для
    сверловки, чертежей, наглядного листа, паспорта и методички.
    Штатное место (как на плате патча), если медь не ближе KEY_KEEP к его оси. Иначе у рисунка, который меняется при
    повороте на 90°, ближайшее место вдоль той же кромки с шагом KEY_SHIFT_STEP (сначала в сторону +x), где от края
    отверстия до меди не меньше KEY_SHIFT_CU, до края втулки ⌀5 на угловом отверстии не меньше KEY_SHIFT_BUSH, до края
    платы не меньше KEY_SHIFT_EDGE. Возвращает dict(use, xy, shift (смещение вдоль x со знаком, 0 на штатном месте),
    std_xy, d, clearance (от оси до меди), cu_edge, bush_edge, board_edge (от края отверстия), std_clear,
    free_corner (в сторону смещения до угла платы колец нет))."""
    kh = key_hole()
    Pb = {k: v for k, v in Pb.items() if k not in ("low", "top2")}
    kx, ky = float(kh["key"][0]), float(kh["key"][1])
    r = float(kh["key_d"]) / 2
    Sm = float(Pb["Sm"])
    c = float(kh["corner"])
    rings = mslib.ring_polys(Pb)

    def meas(x, y):
        cl = float(mslib.hole_clearance(Pb, holes=[(x, y)]))
        bush = min(math.hypot(x - sx * c, y - sy * c) for sx in (-1, 1) for sy in (-1, 1)) - r - KEY_BUSH_D / 2
        return cl, cl - r, bush, Sm / 2 - max(abs(x), abs(y)) - r

    cl0, cu0, bush0, edge0 = meas(kx, ky)
    out = dict(use=cl0 >= KEY_KEEP, xy=(kx, ky), shift=0.0, std_xy=(kx, ky), d=float(kh["key_d"]), clearance=cl0,
               cu_edge=cu0, bush_edge=bush0, board_edge=edge0, std_clear=cl0, free_corner=False)
    if out["use"]:
        return out
    keys = {_poly_key(o) for _, o, _, _ in rings}
    if keys == {_poly_key([(-y, x) for x, y in o]) for _, o, _, _ in rings}:
        return out                                   # рисунок не меняется при повороте на 90°: ключ не нужен
    n = 1
    while n * KEY_SHIFT_STEP <= KEY_SHIFT_MAX + 1e-9:
        for sg in (1, -1):
            x = kx + sg * n * KEY_SHIFT_STEP
            cl, cu, bush, edge = meas(x, ky)
            if cu >= KEY_SHIFT_CU - 1e-9 and bush >= KEY_SHIFT_BUSH - 1e-9 and edge >= KEY_SHIFT_EDGE - 1e-9:
                free = not any(sg * (px - x) > 0 and py > ky - r - KEY_SHIFT_CU for _, o, _, _ in rings
                               for px, py in o)
                out.update(use=True, xy=(float(x), ky), shift=float(x - kx), clearance=cl, cu_edge=cu,
                           bush_edge=bush, board_edge=edge, free_corner=free)
                return out
        n += 1
    return out


def key_shift(b):
    """Смещение ключа платы вдоль кромки со знаком, мм (0: ключ на штатном месте или его нет). b: плата из файла
    характеристик (board_json) или словарь board_one."""
    k = b.get("key") if isinstance(b.get("key"), dict) else None
    if k is None:
        k = b.get("keyplace") or {}
    return float(k.get("shift") or 0.0) if k.get("use") else 0.0


def key_side(dx):
    """Сторона смещения ключа на виде со стороны колец, ключ у верхней (дальней) кромки."""
    return "вправо" if dx > 0 else "влево"


def key_shift_words(b, ref="ключа платы патча", full=True):
    """«смещён на 3 мм вправо от ключа платы патча, к углу платы без колец (вид со стороны колец, ключ у дальней
    кромки)»; пустая строка, если ключ на штатном месте."""
    dx = key_shift(b)
    if abs(dx) < 1e-9:
        return ""
    k = b.get("key") if isinstance(b.get("key"), dict) else (b.get("keyplace") or {})
    s = "смещён на %s мм %s от %s" % (fg(abs(dx)), key_side(dx), ref)
    if k.get("free_corner"):
        s += ", к углу платы без колец"
    if full:
        s += " (вид со стороны колец, ключ у дальней кромки)"
    return s


def _poly_key(poly, nd=3):
    return tuple(sorted((round(x + 0.0, nd) + 0.0, round(y + 0.0, nd) + 0.0) for x, y in poly))


def spacer_set(gm):
    """Втулки на одну стойку: (стандартные длины, обрезка {blank, to} или None). Сначала составная втулка из ряда
    SPACERS без подрезки (1-3 штуки, сумма равна зазору с точностью SPACER_TOL, меньше штук лучше). Если так не
    складывается, набор из 1-3 штук с наименьшим излишком, одна втулка укорачивается (не короче SPACER_MIN_CUT)."""
    best = None
    for n in (1, 2, 3):                              # точная сумма из 1-3 штук, близкие по длине втулки лучше
        for combo in itertools.combinations_with_replacement(sorted(SPACERS, reverse=True), n):
            if abs(sum(combo) - gm) < 1e-6 and (best is None or max(combo) - min(combo) < best[0]):
                best = (max(combo) - min(combo), list(combo))
        if best is not None:
            return best[1], None
    for n in (1, 2):                                 # в пределах допуска подрезки: стандартные втулки без подрезки
        for combo in itertools.combinations_with_replacement(sorted(SPACERS, reverse=True), n):
            d = abs(sum(combo) - gm)
            if d <= SPACER_TOL + 1e-9 and (best is None or (d, max(combo) - min(combo)) < best[0]):
                best = ((d, max(combo) - min(combo)), list(combo))
        if best is not None:
            return best[1], None
    best = None
    for n in (1, 2, 3):
        for combo in itertools.combinations_with_replacement(sorted(SPACERS, reverse=True), n):
            ex = sum(combo) - gm
            if ex < -1e-9:
                continue
            ok = [p for p in combo if p - ex >= SPACER_MIN_CUT - 1e-9]
            if not ok:
                continue
            k = (n, round(ex, 6))
            if best is None or k < best[0]:
                blank = min(ok)                      # укорачивается самая короткая из подходящих
                rest = list(combo)
                rest.remove(blank)
                best = (k, rest, dict(blank=blank, to=round(blank - ex, 2)))
    if best is not None:
        return best[1], best[2]
    rest, pieces = gm, []
    while rest > SPACERS[-1] + 1e-9:
        pieces.append(SPACERS[-1])
        rest -= SPACERS[-1]
    blank = next(s for s in SPACERS if s >= rest - 1e-9)
    return pieces, dict(blank=blank, to=round(rest, 2))


def _up01(x):
    """Округление до 0,1 половиной вверх (28,15 -> 28,2)."""
    return math.floor(float(x) * 10 + 0.5 + 1e-9) / 10.0


def fastener_pick(stack):
    """Крепёж одной стойки по правилу: ближайший винт из ряда SCREWS с ввинчиванием в стойку ENGAGE_MIN...ENGAGE_MAX;
    если такого нет, наименьший более длинный из ряда, укороченный до ввинчивания ENGAGE_CUT (±TRIM_TOL); если и такого
    нет (полиамидные винты М2,5 длиннее SCREWS[-1] не продаются), шпилька М2,5 из полиамидного резьбового прутка с
    гайкой сверху: ввинчивается в стойку на STUD_TURNS оборотов, длина до целого мм вверх, конец над гайкой STUD_OVER.
    stack: толщина пакета под головкой винта (под гайкой) до торца стойки, мм.
    -> {kind: screw | stud, L, trim_to, engage, lim [от, до], over (конец шпильки над гайкой)}."""
    for L in SCREWS:
        e = L - stack
        if ENGAGE_MIN - 1e-6 <= e <= ENGAGE_MAX + 1e-6:
            return dict(kind="screw", L=L, trim_to=None, engage=round(e, 3), lim=[round(e, 3), round(e, 3)], over=None)
    want = _up01(stack + ENGAGE_CUT)
    L = next((s for s in SCREWS if s >= want - 1e-6), None)
    if L is not None:
        e = round(want - stack, 3)
        return dict(kind="screw", L=L, trim_to=want, engage=e, lim=[round(e - TRIM_TOL, 3), round(e + TRIM_TOL, 3)],
                    over=None)
    Ls = int(math.ceil(stack + ENGAGE_STUD + NUT_H + STUD_OVER - 1e-6))
    return dict(kind="stud", L=Ls, trim_to=None, engage=ENGAGE_STUD, lim=[ENGAGE_MIN, ENGAGE_MAX],
                over=round(Ls - stack - ENGAGE_STUD - NUT_H, 3))


def screw_pick(stack):
    """Старое имя: (L винта или None у шпильки, trim_to | None, engage, ошибка)."""
    f = fastener_pick(stack)
    return (f["L"] if f["kind"] == "screw" else None), f["trim_to"], f["engage"], ""


def _tier_short(t):
    """Втулки одного яруса на одну стойку: «3 мм», «20 + 12 мм (2 шт. на стойку)», «25 мм, укоротить до 20,2±0,1 мм»."""
    if not t["spacer"]:
        return "нет"
    parts = [fg(p) for p in t["pieces"]] + ([fg(t["cut"]["blank"])] if t["cut"] else [])
    tol = fc(SPACER_TOL, 1)
    if len(parts) == 1 and not t["cut"]:
        return "%s мм" % parts[0]
    if not t["cut"]:
        return "%s мм (%d шт. на стойку)" % (" + ".join(parts), len(parts))
    if not t["pieces"]:
        return "%s мм, укоротить до %s±%s мм" % (fg(t["cut"]["blank"]), fg(t["cut"]["to"]), tol)
    return "%s мм (%d шт. на стойку), последнюю укоротить до %s±%s мм" % (" + ".join(parts), len(parts),
                                                                         fg(t["cut"]["to"]), tol)


def _tier_text(t):
    """То же полным текстом: «втулка 3 мм», «втулки 20 + 12 мм», «втулка 25 мм, укороченная до 20,2±0,1 мм»."""
    if not t["spacer"]:
        return "втулок нет"
    parts = [fg(p) for p in t["pieces"]] + ([fg(t["cut"]["blank"])] if t["cut"] else [])
    tol = fc(SPACER_TOL, 1)
    if len(parts) == 1 and not t["cut"]:
        return "втулка %s мм" % parts[0]
    if not t["cut"]:
        return "втулки %s мм" % " + ".join(parts)
    if not t["pieces"]:
        return "втулка %s мм, укороченная до %s±%s мм" % (fg(t["cut"]["blank"]), fg(t["cut"]["to"]), tol)
    return "втулки %s мм, последняя укорочена до %s±%s мм" % (" + ".join(parts), fg(t["cut"]["to"]), tol)


LOWER_NOTE = ("принято, что нижний винт антенны М2,5×4 и занимает нижние %s мм резьбы стойки, длина нижних винтов в "
              "паспорте патча не указана" % fc(LOWER_SCREW, 1))


def spacer_rule_text():
    """Одна фраза о втулках для всех документов: стандартные длины без подрезки, составные одна на другую."""
    return ("Втулки стандартных длин %s мм, без подрезки. Зазор, которого нет в ряду, набирается двумя втулками одна на "
            "другую" % ", ".join(str(s) for s in SPACERS))


def depth_check_text(stud=True, short=False):
    """Шаг сборки: измерить свободную глубину резьбы стойки до установки МП (замечание проверки: длина нижнего винта
    антенны только допущение). Одна формулировка для паспорта, ТТ СБ и наглядного листа."""
    free = float(BASEP["ga"]) - LOWER_SCREW                      # свободная глубина резьбы стойки по допущению, мм
    what = "шпильку" if stud else "винт"
    need = STUD_TURNS if stud else int(math.ceil(ENGAGE_MIN / PITCH - 1e-9))
    if short:
        return ("Перед сборкой измерить свободную глубину резьбы стойки: ввернуть %s от руки до лёгкого упора, считая "
                "обороты (1 оборот %s мм), по расчёту %s мм (около %s оборота). Если до упора меньше %d оборотов, "
                "ввинчивать на оборот меньше, чем до упора (не меньше %d), если меньше %d, нижний винт антенны заменить "
                "более коротким" % (what, fc(PITCH, 2), fc(free, 1), fc(free / PITCH, 1), need + 1, STUD_TURNS_MIN,
                                    STUD_TURNS_MIN + 1))
    return ("Перед первой сборкой измерить свободную глубину резьбы в каждой стойке антенны: после снятия верхнего "
            "винта ввернуть %s от руки до лёгкого упора в нижний винт, считая обороты после захода резьбы (1 оборот "
            "%s мм), и вывернуть обратно. По расчёту свободно %s мм (около %s оборота), это допущение (%s). Если до "
            "упора меньше %d оборотов, ввинчивать не до расчётных %d, а на один оборот меньше, чем до упора, но не "
            "меньше чем на %d оборота (%s мм). Если до упора меньше %d оборотов, нижний винт антенны заменить более "
            "коротким" % (what, fc(PITCH, 2), fc(free, 1), fc(free / PITCH, 1), LOWER_NOTE, need + 1, need,
                          STUD_TURNS_MIN, fc(STUD_TURNS_MIN * PITCH, 2), STUD_TURNS_MIN + 1))


def board_names(n):
    """Имена плат МП снизу вверх по их числу: одна «», две «нижняя», «верхняя», три «нижняя», «средняя», «верхняя»."""
    n = int(n)
    if n in NAME_SETS:
        return list(NAME_SETS[n])
    return ["%d-я снизу" % (i + 1) for i in range(n)]


def name_acc(name):
    """Винительный падеж имени платы: «нижнюю»."""
    return NAME_FORMS.get(name, (name, name))[0]


def name_gen(name):
    """Родительный (он же дательный, творительный, предложный) падеж имени платы: «нижней»."""
    return NAME_FORMS.get(name, (name, name))[1]


def n_boards_text(n):
    """«две платы», «три платы»."""
    return N_WORD.get(int(n), "%d плат" % int(n))


def between_text(names, n):
    """Где стоит ярус втулок n (с нуля): «под нижнюю плату», «между платами», «между нижней и средней платами»."""
    if len(names) == 1:
        return "под плату МП"
    if n == 0:
        return "под %s плату" % name_acc(names[0])
    if len(names) == 2:
        return "между платами"
    return "между %s и %s платами" % (name_gen(names[n - 1]), name_gen(names[n]))


def board_params(P):
    """Платы МП снизу вверх: [(role, словарь платы без вложенных low и top2)], role low | top | top2 | single
    (mslib.low_params, mslib.top2_params). Основная плата (params без вложенных) при нескольких платах имеет role top.
    Имена плат по их числу даёт board_names(): при трёх платах основная плата «средняя», третья (top2) «верхняя»."""
    P = dict(P)
    Q = mslib.sub_params(P, "low")
    T = mslib.sub_params(P, "top2")
    top = {k: v for k, v in P.items() if k not in SUB_KEYS}
    if not Q and not T:
        return [("single", top)]
    return ([("low", Q)] if Q else []) + [("top", top)] + ([("top2", T)] if T else [])


def mount_info(P):
    """Крепление МП (решение 1): на угловые отверстия платы патча над стойками М2,5×5 вместо верхних винтов ставятся
    втулки ⌀5/⌀2,7 (ярус на каждый зазор: под нижнюю плату, между платами), сквозь платы МП, втулки и плату патча
    проходит один винт М2,5 на стойку (или шпилька с гайкой сверху) и ввинчивается в стойку на
    ENGAGE_MIN...ENGAGE_MAX. Крепёж по fastener_pick."""
    tp = float(BASEP["h"]) - float(BASEP["hb"]) - float(BASEP["ga"])     # плата патча, 1,5 мм
    st = float(BASEP["ga"])                                                # стойки патча М2,5×5
    errors, warnings = [], []
    boards = board_params(P)
    names = board_names(len(boards))
    two = len(boards) > 1
    tiers, prev, stack = [], 0.0, tp
    for n, (role, B) in enumerate(boards):
        gap = round(float(B["gm"]) - prev, 3)
        sp = gap >= GM_MIN - 1e-9
        pieces, cut = (spacer_set(gap) if sp else ([], None))
        below = "плата патча" if n == 0 else "%s плата" % names[n - 1]
        above = ("%s плата" % names[n]) if two else "плата МП"
        t = dict(n=n + 1, role=role, name=names[n], gap=gap, spacer=sp, pieces=pieces, cut=cut, below=below,
                 above=above, where=between_text(names, n))
        t["short"], t["text"] = _tier_short(t), _tier_text(t)
        tiers.append(t)
        if not sp and gap > 1e-6:
            warnings.append("зазор %s мм (%s) меньше %s мм: втулок нет, %s лежит на %s (в расчёте зазор %s мм)" % (
                fg(gap), t["where"] if two else "над патчем",
                fc(GM_MIN, 1), above, "плате патча" if n == 0 else "%s плате" % name_gen(names[n - 1]),
                fg(gap)))
        stack += (gap if sp else 0.0) + float(B["tm"])
        prev = float(B["gm"]) + float(B["tm"])
    stack = round(stack, 3)
    fz = fastener_pick(stack)
    stud = fz["kind"] == "stud"
    L = None if stud else fz["L"]
    trim, engage = fz["trim_to"], fz["engage"]
    spacer = any(t["spacer"] for t in tiers)
    n_pieces = sum(len(t["pieces"]) + (1 if t["cut"] else 0) for t in tiers if t["spacer"])
    stack_tol = round(T_PATCH_TOL + PIECE_TOL * (len(boards) + n_pieces), 3)   # пакет тоньше номинала в худшем случае
    if stud:
        worst = fz["lim"][1]
        over_min = fz["L"] - STUD_TOL - ENGAGE_MAX - (stack + stack_tol) - NUT_H
        if over_min < -1e-6:                 # высокий пакет (много плат и втулок): шпилька длиннее, чтобы при худшем
            add = int(math.ceil(-over_min - 1e-6))   # сочетании допусков гайка сидела на резьбе всей высотой
            fz["L"] += add
            fz["over"] = round(fz["over"] + add, 3)
            over_min += add
        if over_min < -1e-6:
            warnings.append("шпилька %d мм при наибольшем ввинчивании и наибольшей толщине пакета не выходит из гайки "
                            "на %s мм" % (fz["L"], fc(-over_min, 2)))
    else:
        worst = round(fz["lim"][1] + stack_tol, 3)
        if worst > LOWER_SCREW - 1e-6:
            warnings.append("ввинчивание винта в худшем случае %s мм, винт упрётся в нижний винт антенны (%s мм)" % (
                fc(worst, 2), fc(LOWER_SCREW, 1)))
    # тексты: spacer_short / screw_short для таблиц, spacer_text / screw_text полные
    if not two:
        t = tiers[0]
        sp_short = t["short"] if t["spacer"] else "нет, плата МП лежит на плате патча"
        sp_text = ("на каждую стойку " + t["text"]) if t["spacer"] else "втулок нет, плата МП лежит на плате патча"
    else:
        sp_short = ", ".join("%s %s" % (t["where"], t["short"] if t["spacer"] else (
            "нет (лежит на плате патча)" if t["n"] == 1 else "нет (%s лежит на %s)" % (
                t["name"], name_gen(names[t["n"] - 2])))) for t in tiers)
        sp_text = "на каждую стойку " + ", ".join("%s %s" % (
            t["where"], t["text"] if t["spacer"] else "втулок нет") for t in tiers)
    cnt = {}
    for t in tiers:
        for p in t["pieces"] + ([t["cut"]["blank"]] if t["cut"] else []):
            cnt[p] = cnt.get(p, 0) + 4
    lines = []
    for p in sorted(cnt):
        s = "Втулка ⌀5/⌀2,7×%s полиамидная (нейлон, без резьбы), %d шт." % (fg(p), cnt[p])
        cuts = [t["cut"]["to"] for t in tiers if t["cut"] and abs(t["cut"]["blank"] - p) < 1e-9]
        if cuts:
            s += " (%s)" % ", ".join("4 шт. укоротить до %s±%s мм" % (fg(c), fc(SPACER_TOL, 1)) for c in cuts)
        lines.append(s)
    tol_t = fc(TRIM_TOL, 1)
    if stud:
        Ls = fz["L"]
        sc_short = "шпилька М2,5×%d±%s мм с гайкой" % (Ls, fc(STUD_TOL, 1))
        fast_short = "шпилька М2,5×%d±%s мм с гайкой М2,5" % (Ls, fc(STUD_TOL, 1))
        eng_text = "ввинчивание в стойку %d оборота, %s мм (%s...%s)" % (STUD_TURNS, fc(engage, 1), fc(ENGAGE_MIN, 1),
                                                                         fc(ENGAGE_MAX, 1))
        lines.append("Шпилька М2,5×%d полиамидная (нейлон), отрезок резьбового прутка М2,5 длиной %d±%s мм, 4 шт." % (
            Ls, Ls, fc(STUD_TOL, 1)))
        lines.append("Гайка М2,5 %s полиамидная (нейлон), 4 шт." % STD_NUT)
        top_h = round(NUT_H + fz["over"], 3)
    elif trim is not None:
        sc_short = "М2,5×%d, укоротить до %s±%s мм" % (L, fg(trim), tol_t)
        fast_short = "винт " + sc_short
        eng_text = "ввинчивание в стойку %s мм (%s...%s)" % (fc(engage, 1), fc(fz["lim"][0], 1), fc(fz["lim"][1], 1))
        lines.append("Винт М2,5×%d %s полиамидный (нейлон), 4 шт. (укоротить до %s±%s мм)" % (L, STD_SCREW, fg(trim),
                                                                                              tol_t))
        top_h = HEAD_H
    else:
        sc_short = "М2,5×%d" % L
        fast_short = "винт " + sc_short
        eng_text = "ввинчивание в стойку %s мм" % fc(engage, 1)
        lines.append("Винт М2,5×%d %s полиамидный (нейлон), 4 шт." % (L, STD_SCREW))
        top_h = HEAD_H
    rule = ("Крепёж подбирают по ввинчиванию в стойку антенны %s...%s мм. Берут ближайший полиамидный винт М2,5 из "
            "ряда %s мм, а если такого нет, ближайший более длинный винт укорачивают до ввинчивания %s±%s мм. "
            "Полиамидных винтов М2,5 длиннее %d мм в продаже обычно нет, поэтому вместо них ставят шпильку М2,5 из "
            "полиамидного резьбового прутка с полиамидной гайкой сверху. Шпилька ввинчивается в стойку на %d оборота "
            "(%s мм при шаге резьбы %s мм), её длина равна толщине пакета (плата патча, втулки, платы МП) плюс %s мм "
            "с округлением вверх до целого мм, допуск ±%s мм. У высокого пакета из нескольких плат шпилька берётся "
            "длиннее на целое число мм, чтобы при худшем сочетании допусков гайка сидела на резьбе всей высотой" % (
                fc(ENGAGE_MIN, 1), fc(ENGAGE_MAX, 1), ", ".join(str(s) for s in SCREWS), fc(ENGAGE_CUT, 1), tol_t,
                SCREWS[-1], STUD_TURNS, fc(ENGAGE_STUD, 1), fc(PITCH, 2), fc(ENGAGE_STUD + NUT_H + STUD_OVER, 1),
                fc(STUD_TOL, 1)))
    t0 = tiers[0]
    out = dict(n_boards=len(boards), names=names, tiers=tiers, spacer=spacer, pieces=list(t0["pieces"]), cut=t0["cut"],
                stack=stack, stack_tol=stack_tol, fastener=fz["kind"], screw_L=L, trim_to=trim,
                stud_L=(fz["L"] if stud else None), stud_tol=(STUD_TOL if stud else None), nut=stud,
                stud_over=fz["over"], turns=(STUD_TURNS if stud else None), screw_calc=_up01(stack + ENGAGE_CUT),
                engage=engage, engage_lim=list(fz["lim"]), engage_range=[ENGAGE_MIN, ENGAGE_MAX],
                worst_engage=worst, top_h=top_h, t_patch=tp, standoff=st, spacer_text=sp_text,
                spacer_short=sp_short, fast_short=fast_short, screw_text=fast_short, screw_short=sc_short,
                engage_text=eng_text, kit_lines=lines, rule=rule, errors=errors, warnings=warnings,
                cut_any=any(bool(t["cut"]) for t in tiers if t["spacer"]),
                spacer_rule=spacer_rule_text(), depth_check=depth_check_text(stud),
                depth_short=depth_check_text(stud, short=True))
    try:
        out["alt"] = alt_column(out, float(boards[0][1]["tm"]))       # допустимая замена шпильки (или None)
    except Exception as ex:                                           # замена не должна ломать основной крепёж
        out["alt"] = None
        warnings.append("допустимая замена шпильки не посчитана: %s" % ex)
    return out


ALT_LEN = (6, 8, 10, 12, 15, 20)   # полиамидные шестигранные стойки М2,5 «вилка-розетка» (хвостовик 6 мм) и
#                                    «розетка-розетка» ходовых длин, мм
ALT_TAIL = 6.0                      # хвостовик стойки «вилка-розетка», мм
ALT_TOP = 6                         # верхний винт М2,5×6 в розетку верхней стойки
ALT_ERR = 0.3                       # отклонение высоты колонки от зазора, мм (допуски считались на ±0,5 мм)
ALT_IN = 4.0                        # отрезок винта входит в розетку стойки не меньше, мм


def _alt_combo(g):
    """Стойки на один зазор: (длины, отклонение) из ALT_LEN, 1-2 штуки, ближе всего к зазору g."""
    best = None
    for n in (1, 2):
        for combo in itertools.combinations_with_replacement(sorted(ALT_LEN, reverse=True), n):
            err = round(sum(combo) - g, 3)
            k = (abs(err) > ALT_ERR + 1e-9, n, abs(err))
            if best is None or k < best[0]:
                best = (k, list(combo), err)
    return best[1], best[2]


def alt_column(mount, tm=None):
    """Допустимая замена шпильки с гайкой, если нет полиамидного прутка М2,5 (замечание рецензии о крепеже):
    колонка из полиамидных стоек М2,5 ходовых длин на каждую стойку антенны, сверху винт М2,5×6.
    Только для МП со шпилькой; None, если высоты набора не получаются с отклонением до ALT_ERR.
    -> {text (полный), short (для таблиц), tt (для ТТ СБ, стойки сокращённо ВР и РР, ярусы через «затем», без
    верхнего винта), lines [(наименование, кол.)], gaps [(зазор, колонка, отклонение)]}."""
    if (mount or {}).get("fastener") != "stud":
        return None
    tiers = mount["tiers"]
    tp = float(mount["t_patch"])
    nb = int(mount["n_boards"])
    names = mount.get("names") or board_names(nb)
    low_acc = ("%s плату" % name_acc(names[0])) if nb > 1 else "плату МП"
    low_ins = ("%s платой" % name_gen(names[0])) if nb > 1 else "платой МП"
    top_acc = ("%s плату" % name_acc(names[-1])) if nb > 1 else "плату МП"
    if tm is None:
        tm = (float(mount["stack"]) - tp - sum(t["gap"] for t in tiers if t["spacer"])) / max(nb, 1)
    parts, short, gaps, cnt = [], [], [], {}
    tt = []        # для ТТ сборочного чертежа короче: ярусы снизу вверх, стойки ВР (вилка-розетка) и РР (розетка-розетка)

    def add(name, q=4):
        cnt[name] = cnt.get(name, 0) + q
    t1 = tiers[0]
    stub = t1["gap"] < ALT_LEN[0] - ALT_ERR
    if stub:
        if not t1["spacer"]:
            return None
        Ls = int(math.ceil(ENGAGE_STUD + tp + t1["gap"] + tm + ALT_IN - 1e-6))
        blank = next((s for s in SCREWS if s >= Ls - 1e-6), None)
        if blank is None:
            return None
        over = round(Ls - ENGAGE_STUD - tp - t1["gap"] - tm, 2)
        parts.append("%s как в основном варианте, сквозь %s, %s и плату патча отрезок %d мм полиамидного винта "
                     "М2,5×%d со срезанной головкой, %d оборота в стойку антенны (%s мм), над %s он выходит на "
                     "%s мм" % (t1["text"], "неё" if len(t1["pieces"]) + (1 if t1["cut"] else 0) == 1 else "них",
                                low_acc, Ls, blank, STUD_TURNS, fc(ENGAGE_STUD, 1), low_ins, fg(over)))
        short.append("втулка %s, сквозь неё отрезок %d мм полиамидного винта М2,5×%d без головки" % (t1["short"], Ls, blank))
        # в ТТ материал винта назван (замечание контроля: в перечне запрета металла винтов не было)
        tt.append("втулка %s, сквозь неё отрезок %d мм полиамидного винта М2,5×%d без головки" % (
            t1["short"], Ls, blank))
        add("Винт М2,5×%d %s полиамидный (срезать головку, отрезок %d мм)" % (blank, STD_SCREW, Ls))
        gaps.append((t1["gap"], t1["gap"], 0.0))
        first_ff = True
        rest = tiers[1:]
    else:
        L1, e1 = _alt_combo(t1["gap"])
        if abs(e1) > ALT_ERR + 1e-9:
            return None
        trim = round(tp + ENGAGE_CUT, 2)
        s = "стойка «вилка-розетка» %s мм, хвостовик укоротить до %s±%s мм (ввинчивание в стойку антенны %s мм)" % (
            fg(L1[0]), fg(trim), fc(TRIM_TOL, 1), fc(ENGAGE_CUT, 1))
        if len(L1) > 1:
            s += ", на неё стойка «вилка-розетка» %s мм" % fg(L1[1])
        parts.append(s)
        short.append("под плату стойка вилка-розетка %s мм (хвостовик укоротить до %s±%s мм)%s" % (
            fg(L1[0]), fg(trim), fc(TRIM_TOL, 1), (" + %s мм" % fg(L1[1])) if len(L1) > 1 else ""))
        tt.append("ВР %s мм (хвостовик укоротить до %s±%s мм)%s" % (
            fg(L1[0]), fg(trim), fc(TRIM_TOL, 1), (" + ВР %s мм" % fg(L1[1])) if len(L1) > 1 else ""))
        for L_ in L1:
            add("Стойка М2,5×%s «вилка-розетка» полиамидная" % fg(L_))
        gaps.append((t1["gap"], sum(L1), e1))
        first_ff = False
        rest = tiers[1:]
    for t in rest:
        Lc, ec = _alt_combo(t["gap"])
        if abs(ec) > ALT_ERR + 1e-9:
            return None
        kinds = ["«розетка-розетка»" if (first_ff and i == 0) else "«вилка-розетка»" for i in range(len(Lc))]
        wh = t.get("where") or "между платами"
        s = wh + " " + " и ".join("стойка %s %s мм" % (k, fg(L_)) for k, L_ in zip(kinds, Lc))
        if first_ff:
            s += ", навернуть до упора в %s" % low_acc
        if abs(ec) > 1e-6:
            s += " (зазор %s мм вместо %s)" % (fg(sum(Lc)), fg(t["gap"]))
        parts.append(s)
        if len(set(kinds)) == 1:
            sk_ = "%s %s мм" % (kinds[0].strip("«»"), " + ".join(fg(L_) for L_ in Lc))
        else:
            sk_ = " + ".join("%s %s мм" % (k.strip("«»"), fg(L_)) for k, L_ in zip(kinds, Lc))
        short.append("%s стойки %s%s" % (wh, sk_, (" (зазор %s вместо %s)" % (fg(sum(Lc)), fg(t["gap"])))
                                         if abs(ec) > 1e-6 else ""))
        ab = ["РР" if k == "«розетка-розетка»" else "ВР" for k in kinds]
        tt.append(("%s %s мм" % (ab[0], " + ".join(fg(L_) for L_ in Lc)) if len(set(ab)) == 1 else
                   " + ".join("%s %s" % (a_, fg(L_)) for a_, L_ in zip(ab, Lc)) + " мм") +
                  ((" (зазор %s вместо %s)" % (fg(sum(Lc)), fg(t["gap"]))) if abs(ec) > 1e-6 else ""))
        for k, L_ in zip(kinds, Lc):
            add("Стойка М2,5×%s %s полиамидная" % (fg(L_), k))
        gaps.append((t["gap"], sum(Lc), ec))
        first_ff = False
    if first_ff:          # одна плата на отрезке винта: сверху гайка, как в основном варианте
        parts.append("сверху полиамидная гайка М2,5")
        short.append("гайка М2,5")
        add("Гайка М2,5 %s полиамидная" % STD_NUT)
        tt_s = ", ".join(tt) + ", сверху гайка М2,5 вместо винта"
    else:
        parts.append("сверху на %s полиамидный винт М2,5×%d в резьбу стойки" % (top_acc, ALT_TOP))
        short.append("сверху полиамидный винт М2,5×%d" % ALT_TOP)
        add("Винт М2,5×%d %s полиамидный" % (ALT_TOP, STD_SCREW))
        tt_s = ", затем ".join(tt)          # винт сверху назван в пункте ТТ один раз для всех МП
    sh_ = ", ".join(short)
    sh_plain = sh_.replace("полиамидного винта", "винта").replace("полиамидный винт", "винт")   # для текста, где
    #                                         материал винтов уже назван в начале фразы (методичка)
    return dict(text=", ".join(parts), parts=parts, short=sh_, short_plain=sh_plain, tt=tt_s,
                lines=sorted(cnt.items()), gaps=gaps, max_err=max(abs(g[2]) for g in gaps))


ALT_HEAD = ("Допустимая замена шпильки с гайкой, если полиамидного прутка М2,5 нет: на каждую стойку антенны колонка "
            "из полиамидных (нейлон) шестигранных стоек М2,5 ходовых длин «вилка-розетка» (хвостовик 6 мм) или "
            "«розетка-розетка» и полиамидного винта М2,5. Колонки подобраны по высотам плат набора, высоты после "
            "сборки проверяют так же, как при сборке на втулках (раздел 4, шаг 8), втулки между платами при этом "
            "не нужны")


SUB_BUSH_D = (4.5, 6.0)      # допустимая замена втулок ⌀5/⌀2,7 (решение ведущего): наружный диаметр, мм
SUB_BUSH_DI = (2.6, 3.3)     # внутренний диаметр, мм
SUB_BUSH_LTOL = 0.2          # отклонение длины отобранных втулок, мм
SUB_CU_GAP = 0.5             # от наружного края втулки до меди колец на плате не меньше, мм
SUB_D_STEP = 0.5             # наибольший диаметр втулки на такой плате округляется вниз до этого шага, мм
SUB_MATS = "полиамида, АБС-пластика, полиацеталя или фторопласта"
C_MMGHZ = 299.792458         # скорость света, мм·ГГц
H_CHECK_TOL = 0.5            # отклонение высоты платы МП над платой патча после сборки, мм, только если для платы
#                              отклонение высоты не посчитано; посчитанные берутся из поля tol набора (height_tols)
H_TOL_LABEL = re.compile(r"^\s*(?:(\S+)\s+)?плата\s+(ниже|выше)\s+на\s+(\d+(?:[.,]\d+)?)\s*мм\s*$")


def height_tols(tol, names):
    """Допуски высот плат МП над платой патча по посчитанным отклонениям (замечание контроля: у нижней платы МП-1
    считалось ±0,3 мм, а не ±0,5): поле tol набора или файла характеристик с подписями отклонений «нижняя плата ниже
    на 0,3 мм», у МП из одной платы «плата выше на 0,5 мм». -> [мм] по платам names снизу вверх: меньшее из
    посчитанных отклонений высоты платы вниз и вверх (отклонения без расчёта, missing, не берутся), у платы без
    посчитанного отклонения высоты H_CHECK_TOL."""
    dev = {}
    for t in tol or []:
        if not isinstance(t, dict) or t.get("missing"):
            continue
        m = H_TOL_LABEL.match(str(t.get("label") or ""))
        if m:
            d_ = dev.setdefault((m.group(1) or "").lower(), {})
            d_[m.group(2)] = max(d_.get(m.group(2), 0.0), float(m.group(3).replace(",", ".")))
    return [min(dev[k].values()) if dev.get(k) else H_CHECK_TOL for k in ((nm or "").lower() for nm in names)]


def tol_split(pairs):
    """Общий допуск и исключения: pairs [(что, допуск)] -> (допуск у большинства, [(допуск, [что, ...])] по
    возрастанию допуска)."""
    cnt = {}
    for _, v in pairs:
        cnt[round(float(v), 3)] = cnt.get(round(float(v), 3), 0) + 1
    base = max(cnt, key=lambda v: (cnt[v], v)) if cnt else H_CHECK_TOL
    ex = {}
    for w, v in pairs:
        if abs(round(float(v), 3) - base) > 1e-9:
            ex.setdefault(round(float(v), 3), []).append(w)
    return base, sorted(ex.items())


def height_tol_words(entries, ex_lead=""):
    """Допуск высот плат словами для паспорта и методических указаний: «±0,5 мм, у нижней платы МП-1 ±0,3 мм» (общий
    у большинства плат, затем исключения, перед их допуском ex_lead: «не больше », «на »). entries: [(ключ МП, имена
    плат снизу вверх, допуски height_tols)]."""
    base, ex = tol_split([((("%s платы %s" % (name_gen(nm), k)) if nm else ("платы %s" % k)), v)
                          for k, names, tl in entries for nm, v in zip(names, tl)])
    return ", ".join(["±%s мм" % fg(base)] + ["у %s %s±%s мм" % (join_and(ws), ex_lead, fg(v)) for v, ws in ex])


def height_check_text(where="", tol="", ref=""):
    """Проверка высот плат после сборки для раздела сборки паспорта (в методических указаниях и ТТ СБ то же короче,
    с теми же допусками): where - где высоты («(по низу каждой платы ...)»), tol - допуск словами (height_tol_words,
    без него ±H_CHECK_TOL), ref - откуда допуск («(... раздел 5)»). Высота платы над платой патча накопительная (сумма
    втулок и толщин плат под ней), в отклонение укладывается она, а не длина яруса (замечание контроля)."""
    return ("после сборки каждой МП проверить штангенциркулем высоты плат над платой патча%s, отклонение не больше "
            "%s%s. Высота платы над платой патча равна сумме длин втулок (в допустимой замене и стоек) и толщин плат "
            "от платы патча до этой платы, их отклонения складываются, поэтому втулки (стойки) подбирают так, чтобы в "
            "отклонение укладывалась высота каждой платы, а не только длина каждого яруса" % (
                (" " + where) if where else "", tol or ("±%s мм" % fg(H_CHECK_TOL)), (" " + ref) if ref else ""))


def subst_entries(ch):
    """Данные набора для fastener_subst по словарю характеристик: [{key, boards [{name, hole_clear, side}], mount}]."""
    ch = ch.get("ch", ch)
    return [dict(key=it["key"], mount=it.get("mount") or {},
                 boards=[dict(name=b.get("name") or "", hole_clear=b.get("hole_clear"), side=b.get("side") or 1)
                         for b in (it.get("boards") or [it["board"]])]) for it in ch["items"]]


def fastener_subst(entries, rows, f0=F0, cols_ref="", pos_ref="", alt_item=None):
    """Допустимые замены крепежа (решение ведущего: точных полиамидных втулок ⌀5/⌀2,7 мм в продаже нет), одни правила
    и одни данные для паспорта, методических указаний и ТТ сборочного чертежа. Из данных: позиции втулок, шпилек и
    плат по составу (rows, parts_list), плата, у которой медь колец ближе SUB_BUSH_D[1] / 2 + SUB_CU_GAP к оси
    отверстия (hole_clear), и втулки, которые стоят на её стороне с медью (первые над платой с кольцами сверху),
    зазоры под нижней платой, которые и в замене шпильки набираются втулками (alt_column: отрезок винта), длины шпилек
    и половина длины волны на f0. entries: [{key, boards [{name, hole_clear, side}], mount}] (subst_entries или то же
    из данных чертежей). cols_ref: где описаны колонки из стоек, pos_ref: где позиции (после первой позиции втулок),
    alt_item: номер пункта ТТ о колонках из стоек.
    -> {head, text (абзац для паспорта и примечания методических указаний), tt (пункт ТТ без номера), limits [...]}
    или None, если втулок в наборе нет."""
    bush = [r for r in rows if r["kind"] == "bush"]
    if not bush:
        return None
    studs = [r for r in rows if r["kind"] == "stud"]
    pb = pos_text([r["pos"] for r in bush])
    lims = []
    for e in entries:
        tiers = (e.get("mount") or {}).get("tiers") or []
        for bi, b in enumerate(e.get("boards") or []):
            hc = b.get("hole_clear")
            if hc is None:
                continue
            dmax = math.floor(2.0 * (float(hc) - SUB_CU_GAP) / SUB_D_STEP + 1e-9) * SUB_D_STEP
            if dmax >= SUB_BUSH_D[1] - 1e-9:
                continue
            up = int(b.get("side") or 1) > 0              # медь сверху: на неё ставят втулки яруса над платой
            ti = bi + 1 if up else bi
            if ti >= len(tiers) or not tiers[ti].get("spacer"):
                continue                                   # над верхней платой гайка, не втулка
            t = tiers[ti]
            pcs = [float(p) for p in t.get("pieces") or []] + ([float(t["cut"]["blank"])] if t.get("cut") else [])
            if not pcs:
                continue
            # на плату встаёт первая втулка яруса, а при неверном порядке любая другая: ограничение на все втулки яруса
            # (первой названа та, что по порядку сборки стоит на плате), и на стойки колонки, если её собирают из стоек
            prs = []
            for Lb in (pcs if up else pcs[::-1]):
                pr = (Lb, part_pos(rows, "bush", L=Lb, key=e["key"]))
                if pr not in prs:
                    prs.append(pr)
            shared = [p_ for _, p_ in prs
                      if any(r["pos"] == p_ and sum(r["q"]) > 4 for r in bush)]
            nm = b.get("name") or ""
            lims.append(dict(key=e["key"], name=nm, bpos=part_pos(rows, "board", key=e["key"], bi=bi), L=prs[0][0],
                             pos=prs[0][1], pcs=prs, d=dmax, hc=float(hc), up=up, shared=shared,
                             alt=bool((e.get("mount") or {}).get("alt")), tier=t.get("where") or "",
                             where=(("%s плате %s" % (name_gen(nm), e["key"])) if nm else ("плате %s" % e["key"])),
                             inst=(("%s платой %s" % (name_gen(nm), e["key"])) if nm else ("платой %s" % e["key"]))))
    gaps = []                     # зазоры под нижней платой, которые и в колонке из стоек набираются втулками
    for e in entries:
        m = e.get("mount") or {}
        t1 = (m.get("tiers") or [None])[0]
        if m.get("fastener") == "stud" and m.get("alt") and t1 and t1.get("spacer") and \
                float(t1["gap"]) < ALT_LEN[0] - ALT_ERR:
            gaps.append((float(t1["gap"]), e["key"]))
    d0, d1 = fc(SUB_BUSH_D[0], 1), fc(SUB_BUSH_D[1], 1)
    di0, di1 = fc(SUB_BUSH_DI[0], 1), fc(SUB_BUSH_DI[1], 1)
    s = ["Если полиамидных втулок ⌀5/⌀2,7 мм нет в продаже, втулки %s%s допускается заменять гладкими втулками без "
         "резьбы из %s с наружным диаметром %s...%s мм и внутренним %s...%s мм" % (pb, pos_ref, SUB_MATS, d0, d1, di0,
                                                                              di1)]
    for q in lims:
        ab = "над" if q["up"] else "под"
        # стойки колонок (допустимая замена шпилек) над (под) этой платой: размер под ключ не больше того же числа
        hx = (", а стойки колонок %s ней с размером под ключ не больше %s мм" % (ab, fg(q["d"]))) \
            if q["alt"] else ""
        if len(q["pcs"]) > 1:
            # ограничение на все втулки яруса: при неверном порядке на плату встанет другая втулка яруса
            two_ = len(q["pcs"]) == 2
            pp_ = ["поз. %s (%s мм)" % (p_, fg(L_)) for L_, p_ in q["pcs"][:-1]] + [
                "поз. %s (%s мм, при неверном порядке %s встанет на плату)" % (
                    q["pcs"][-1][1], fg(q["pcs"][-1][0]), "она" if two_ else "любая из них")]
            s.append("%s втулки яруса %s %s (поз. %s), то есть %s, берут с наружным диаметром не больше %s мм%s (медь "
                     "колец этой платы в %s мм от оси отверстия)" % (
                         "обе" if two_ else "все", ab, q["inst"], q["bpos"], join_and(pp_), fc(q["d"], 1), hx,
                         fc(q["hc"], 1)))
        else:
            s.append("втулки, которые стоят непосредственно %s %s (поз. %s), то есть %s (поз. %s, %s мм, 4 шт.), берут "
                     "с наружным диаметром не больше %s мм%s, потому что медь колец этой платы в %s мм от оси "
                     "отверстия" % ("на" if q["up"] else "под", q["where"], q["bpos"],
                                    "первые над ней" if q["up"] else "последние под ней", q["pos"], fg(q["L"]),
                                    fc(q["d"], 1), hx, fc(q["hc"], 1)))
        if q["shared"]:
            s.append("втулки одной длины у разных МП взаимозаменяемы, поэтому все втулки %s удобнее взять такими "
                     "же" % pos_text(q["shared"]))
    s.append("втулки отбирают по длине с отклонением не больше ±%s мм" % fc(SUB_BUSH_LTOL, 1))
    if studs:
        ps = pos_text([r["pos"] for r in studs])
        s.append("шпильки %s только из полиамида или другой пластмассы" % ps)
        if any((e.get("mount") or {}).get("alt") for e in entries):
            # формулировка как в пункте ТТ сборочного чертежа о колонках: в колонку входят стойки обоих видов и винты
            # (отрезок винта сквозь нижнюю втулку, винт сверху); если колонки каждой МП описаны рядом (cols_ref), они
            # не пересказываются
            if cols_ref:
                s.append("если их нет, допускается вместо шпилек, гаек и втулок между платами ставить колонки из "
                         "полиамидных стоек М2,5 («вилка-розетка» и «розетка-розетка») и винтов%s, колонки затягивают "
                         "рукой" % cols_ref)
            else:
                gt = ""
                if gaps:
                    gt = ", %s %s под нижней платой набирают гладкими втулками с отрезком винта М2,5 внутри" % (
                        "зазоры" if len(gaps) > 1 else "зазор",
                        join_and(["%s мм (%s)" % (fg(g_), k_) for g_, k_ in sorted(gaps)]))
                s.append("если их нет, допускается вместо шпилек, гаек и втулок между платами ставить колонки из "
                         "полиамидных стоек М2,5 («вилка-розетка» с хвостовиком %s мм, «розетка-розетка») и винт "
                         "М2,5×%d сверху с теми же зазорами%s, колонки затягивают рукой" % (fg(ALT_TAIL), ALT_TOP, gt))
        Ls = sorted({float(r["L"]) for r in studs if r.get("L") is not None})
        lt = ("%s...%s мм" % (fg(Ls[0]), fg(Ls[-1]))) if len(Ls) > 1 else ("%s мм" % fg(Ls[0])) if Ls else ""
        s.append("металлические втулки, шпильки, стойки, винты и гайки в зоне плат МП не применяют: металлическая шпилька%s "
                 "близка к полуволновому резонансу на %s ГГц (λ/2 около %s мм) и искажает характеристики" % (
                     (" длиной " + lt) if lt else "", fc(f0, 2), fc(C_MMGHZ / (2.0 * f0), 0)))
    else:
        s.append("металлические втулки, винты и гайки в зоне плат МП не применяют, металл искажает поле")
    text = ". ".join(x[:1].upper() + x[1:] for x in s) + "."
    # пункт ТТ: то же коротко, в повелительном наклонении
    tt = "Допускается замена втулок %s гладкими втулками из %s наружным диаметром %s...%s мм, внутренним %s...%s мм." % (
        pb, SUB_MATS, d0, d1, di0, di1)
    for q in lims:
        tt += " %s плату поз. %s ставить втулки %s наружным диаметром не более %s мм%s." % (
            "На" if q["up"] else "Под", q["bpos"], pos_text([p_ for _, p_ in q["pcs"]]), fc(q["d"], 1),
            (", стойки по п. %d размером под ключ не более %s мм" % (alt_item, fg(q["d"])))
            if (q["alt"] and alt_item) else "")
    tt += " Втулки отбирать по длине с отклонением не более ±%s мм." % fc(SUB_BUSH_LTOL, 1)
    if studs:
        tt += " Шпильки %s только пластмассовые%s." % (pos_text([r["pos"] for r in studs]), (
            ", колонки по п. %d затягивать рукой" % alt_item) if alt_item else "")
        tt += " Металлические втулки, шпильки, стойки, винты и гайки не применять."
    else:
        tt += " Металлические втулки, винты и гайки не применять."
    return dict(head="Допустимые замены крепежа", text=text, tt=tt, limits=lims, gaps=gaps)


ROLE_ORDER = {"low": 0, "single": 0, "top": 1, "top2": 2}
PART_ORDER = ("stud", "screw", "bush", "nut")      # шпильки из прутка это детали без чертежа (раздел «Детали», после
#                                                    плат), затем прочие изделия по наименованию: винт, втулка, гайка
PART_SECTION = {"asm": "Сборочные единицы", "board": "Детали", "stud": "Детали", "screw": "Прочие изделия",
                "bush": "Прочие изделия", "nut": "Прочие изделия"}       # разделы таблицы состава (ГОСТ 2.106)
STD_SCREW = "DIN 84"         # винт с цилиндрической головкой и прямым шлицем (ISO 1207), полиамид
STD_NUT = "DIN 934"          # гайка шестигранная (ISO 4032), полиамид
NO_DRAWING = "БЧ"            # деталь без чертежа: отрезок резьбового прутка, все данные в наименовании и ТТ


def bush_blanks(mount):
    """Втулки одной стойки (заготовки) по всем ярусам: [длина заготовки, ...]."""
    out = []
    for t in mount.get("tiers") or []:
        if t.get("spacer"):
            out += [float(p) for p in t.get("pieces") or []] + ([float(t["cut"]["blank"])] if t.get("cut") else [])
    return out


def parts_list(entries, patch=None):
    """Состав набора (одно место для таблицы состава СБ, паспорта и наглядного листа, решение 1): поз. 1 антенна, далее
    детали: платы МП по возрастанию обозначений и шпильки (детали без чертежа, отрезки резьбового прутка) по длине,
    затем прочие изделия по наименованию (винт, втулка, гайка) и по возрастанию длины. У покупных винтов и гаек в
    наименовании стандарт (STD_SCREW, STD_NUT). У строки есть section (раздел таблицы состава) и std.
    entries: [dict(key, title, boards=[dict(des | designation, role, name)], mount)] в порядке исполнений.
    Строка: pos, kind (asm | board | screw | bush | nut | stud), des, name (как в таблице состава СБ), short (без
    материала), L (длина у винта, втулки, шпильки), q [на исполнение, 0 - нет], keys [МП, где применяется],
    у платы j (номер исполнения), bi (номер платы снизу), role, label («МП-1 нижняя»)."""
    n = len(entries)
    rows = [dict(kind="asm", des=patch or "МГТУ.464656.281", name="Антенна микрополосковая",
                 short="Антенна микрополосковая", L=None, q=[1] * n, keys=[e["key"] for e in entries])]
    brd = []
    for j, e in enumerate(entries):
        for bi, b in enumerate(e.get("boards") or []):
            des = b.get("des") or b.get("designation") or ""
            brd.append((des, j, ROLE_ORDER.get(b.get("role"), 0), bi, b))
    for des, j, _, bi, b in sorted(brd, key=lambda q: (q[0], q[1], q[2])):
        q = [0] * n
        q[j] = 1
        label = ("%s %s" % (entries[j]["key"], b.get("name") or "")).strip()
        rows.append(dict(kind="board", des=des, name="Плата метаповерхности " + label, short="Плата " + label, L=None,
                         q=q, keys=[entries[j]["key"]], j=j, bi=bi, role=b.get("role") or "single", label=label))
    other = {}
    for j, e in enumerate(entries):
        m = e.get("mount") or {}
        if m.get("fastener") == "stud" and m.get("stud_L") is not None:
            other.setdefault(("stud", float(m["stud_L"])), [0] * n)[j] = 4
            other.setdefault(("nut", 0.0), [0] * n)[j] = 4
        elif m.get("screw_L") is not None:
            other.setdefault(("screw", float(m["screw_L"])), [0] * n)[j] = 4
        for Lb in bush_blanks(m):
            other.setdefault(("bush", Lb), [0] * n)[j] += 4
    names = {"screw": ("Винт М2,5×%%s %s полиамидный" % STD_SCREW, "Винт М2,5×%s"),
             "bush": ("Втулка ⌀5/⌀2,7×%s полиамидная", "Втулка ⌀5/⌀2,7×%s"),
             "nut": ("Гайка М2,5 %s полиамидная" % STD_NUT, "Гайка М2,5"),
             "stud": ("Шпилька М2,5×%s полиамидная", "Шпилька М2,5×%s")}
    for (kind, L), q in sorted(other.items(), key=lambda kv: (PART_ORDER.index(kv[0][0]), kv[0][1])):
        nm, sh = names[kind]
        if "%s" in nm:
            nm, sh = nm % fg(L), sh % fg(L)
        rows.append(dict(kind=kind, des="", name=nm, short=sh, L=(L if kind != "nut" else None), q=q,
                         keys=[entries[j]["key"] for j in range(n) if q[j]],
                         std={"screw": STD_SCREW, "nut": STD_NUT}.get(kind, ""),
                         no_drawing=(kind == "stud")))
    for p, r in enumerate(rows, 1):
        r["pos"] = p
        r["section"] = PART_SECTION.get(r["kind"], "Прочие изделия")
    return rows


def parts_of(ch):
    """Состав набора parts_list по словарю характеристик (ch или kit с kit["ch"])."""
    ch = ch.get("ch", ch)
    ents = [dict(key=it["key"], title=it.get("title") or "", boards=it.get("boards") or [it["board"]],
                 mount=it["mount"]) for it in ch["items"]]
    return parts_list(ents, ch.get("patch"))


def part_pos(rows, kind, key=None, L=None, bi=None):
    """Номер позиции строки состава: плата (key, bi), крепёж и втулки (kind, L, у кого применяется key)."""
    for r in rows:
        if r["kind"] != kind:
            continue
        if kind == "board" and (r["keys"][0] != key or r["bi"] != bi):
            continue
        if L is not None and (r.get("L") is None or abs(r["L"] - float(L)) > 1e-9):
            continue
        if key is not None and key not in r["keys"]:
            continue
        return r["pos"]
    return None


def pos_text(ps):
    """«поз. 9», «поз. 9, 13», «поз. 9-12» (подряд идущие через дефис)."""
    ps = sorted(set(int(p) for p in ps if p is not None))
    if not ps:
        return ""
    out, a, b = [], ps[0], ps[0]
    for p in ps[1:] + [None]:
        if p is not None and p == b + 1:
            b = p
            continue
        out.append(("%d" % a) if a == b else ("%d, %d" % (a, b)) if b == a + 1 else "%d-%d" % (a, b))
        if p is not None:
            a = b = p
    return "поз. " + ", ".join(out)


def find_mark(P):
    """Место метки ориентации по чертежу ЕСКД (pkg_eskd.find_mark): ({xy, side} | None, причина)."""
    try:
        import pkg_eskd as E                     # noqa: PLC0415
    except Exception as ex:                      # noqa: BLE001
        return None, "pkg_eskd не загружается (%s: %s)" % (type(ex).__name__, ex)
    try:
        res = E.find_mark(E.rings_info(P), float(P["Sm"]), E.corner_holes())
    except Exception as ex:                      # noqa: BLE001
        return None, "pkg_eskd.find_mark: %s: %s" % (type(ex).__name__, ex)
    if not res or res[0] is None:
        return None, "pkg_eskd.find_mark не нашёл места"
    m, side = res[0], (res[1] if len(res) > 1 else 1)
    return dict(xy=[float(m[0]), float(m[1])], side=int(side)), ""


def width_digit(S):
    return 1 if S <= 20 else 2 if S <= 30 else 3 if S <= 50 else 4 if S <= 80 else 5 if S <= 125 else \
        6 if S <= 200 else 7


def board_one(Pb, role="single"):
    """Одна плата МП (словарь без вложенных low и top2): кольца, ключ, метка, симметрия, ошибки этой платы.
    Имя платы (name) по роли предварительное, board_info() ставит его по числу плат (board_names)."""
    rings = mslib.ring_polys(Pb)
    am = float(Pb["am"])
    amy = float(Pb.get("amy") or am)
    pm = float(Pb["pm"])
    pmy = float(Pb.get("pmy") or pm)
    N = int(Pb["Nm"])
    Ny = int(Pb.get("Nmy") or N)
    kp = key_place(Pb)                               # штатное место ключа или смещённое вдоль кромки
    kh = dict(key_hole(), key=tuple(kp["xy"]))
    kc = kp["std_clear"]
    use_key = kp["use"]
    keys = {_poly_key(o) for _, o, _, _ in rings}
    rot90 = {_poly_key([(-y, x) for x, y in o]) for _, o, _, _ in rings}
    sym90 = keys == rot90
    err = mslib.check_geom(Pb)
    hc = mslib.hole_clearance(Pb)
    gap = min(pm - am, pmy - amy)
    # какие ячейки решётки убраны и почему (логика mslib.ring_polys: срез углов ccut, стойки hcut)
    present = {nm for nm, _, _, _ in rings}
    ccut, cscale = int(Pb.get("ccut") or 0), float(Pb.get("cscale") or 0.0)
    n_corner = n_hole = 0
    for i in range(N):
        for j in range(Ny):
            if "R%d_%d" % (i, j) in present:
                continue
            if ccut > 0 and ((N - 1 - i) + j < ccut or i + (Ny - 1 - j) < ccut) and cscale <= 0:
                n_corner += 1
            else:
                n_hole += 1
    # диагональ убранных углов относительно срезанных углов патча: местный угол (+x', -y') повёрнут на rot
    th = np.radians(float(Pb.get("rot") or 0.0))
    cx, cy = np.cos(th) + np.sin(th), np.sin(th) - np.cos(th)        # поворот вектора (1, -1)
    hand = float(Pb.get("hand") or 1)
    same_diag = abs(cx * 1 + cy * (-hand)) > abs(cx * 1 + cy * hand)  # срезы патча по (1, -hand)
    # петля (одно кольцо): вдоль какой диагонали патча лежит её длинная сторона
    loop = None
    if len(rings) == 1 and N * Ny == 1 and abs(am - amy) > 1e-6:      # петля: одно прямоугольное кольцо
        ax_ = th if am >= amy else th + np.pi / 2                    # направление длинной стороны
        ux, uy = np.cos(ax_), np.sin(ax_)
        cut_diag = abs(ux * 1 + uy * (-hand)) / math.sqrt(2)         # вдоль диагонали срезов патча
        long_diag = abs(ux * 1 + uy * hand) / math.sqrt(2)           # вдоль длинной диагонали (без срезов)
        loop = dict(long=max(am, amy), short=min(am, amy),
                    along="long_diag" if long_diag > 0.99 else "cut_diag" if cut_diag > 0.99 else
                    "x" if abs(ux) > 0.99 else "y" if abs(uy) > 0.99 else "angle")
    mark, mark_why = (None, "")
    if not use_key:
        mark, mark_why = find_mark(Pb)
    errors, warnings = [], []
    if err:
        errors.append("геометрия колец: %s" % err)
    if hc < mslib.HOLE_KEEP - 1e-9:
        errors.append("медь колец в %s мм от оси стойки при норме не менее %s мм" % (
            fc(hc, 2), fc(mslib.HOLE_KEEP, 1)))
    if not use_key and not sym90 and mark is None:
        errors.append("нет места ни под ключевое отверстие ⌀%s (медь в %s мм от его оси), ни под метку ориентации (%s)"
                      % (fg(kh["key_d"]), fc(kc, 2), mark_why))
    tm = float(Pb["tm"])
    if not any(abs(tm - t) < 1e-6 for t in FR4_STD):
        errors.append("толщина FR4 %s мм не из ряда Резонита (%s мм)" % (fc(tm, 3), ", ".join(fg(t) for t in FR4_STD)))
    if int(Pb.get("ms_shape") or 0) != 0:
        warnings.append("ms_shape = 1 (круглые кольца): чертёж и фотошаблоны строятся по ring_polys")
    if abs(float(Pb["eps_m"]) - 4.5) > 0.05 or abs(float(Pb["tand_m"]) - 0.022) > 0.003:
        warnings.append("ε %s и tg δ %s платы МП отличаются от FR4 Tg135 (4,5 и 0,022)" % (
            fc(float(Pb["eps_m"]), 2), fc(float(Pb["tand_m"]), 3)))
    z_bot = float(Pb["h"]) + float(Pb["tcu"]) + float(Pb["gm"])
    return dict(role=role, name=ROLE_RU.get(role, ""), P=Pb, rings=rings, N=N, Ny=Ny, n=len(rings),
                removed=N * Ny - len(rings), am=am, amy=amy, pm=pm, pmy=pmy, n_corner=n_corner, n_hole=n_hole,
                same_diag=same_diag, cscale=cscale, ccut=ccut, loop=loop, hand=hand,
                wm=float(Pb["wm"]), cm=float(Pb.get("cm") or 0), rot=float(Pb.get("rot") or 0),
                Sm=float(Pb["Sm"]), tm=tm, gm=float(Pb["gm"]), side=int(Pb["ms_side"]),
                shape=int(Pb.get("ms_shape") or 0), eps_m=float(Pb["eps_m"]), tand_m=float(Pb["tand_m"]),
                use_key=use_key, key_clear=kc, keyhole=kh, keyplace=kp, mark=mark, sym90=sym90, err=err, hole_clear=hc, gap=gap,
                z_bot=z_bot, z_top=z_bot + tm + float(Pb["tcu"]), errors=errors, warnings=warnings)


def board_info(params):
    """Описание МП по параметрам набора. Возвращает словарь верхней (единственной) платы, как раньше, и дополнительно
    layers[] (все платы снизу вверх, у каждой своё описание board_one), two (двухслойная), P (полный словарь модели
    с вложенной low), mount (крепление на всю МП), errors/warnings всех плат и крепления."""
    P = ms_full(params)
    layers = [board_one(B, role) for role, B in board_params(P)]
    for L, nm in zip(layers, board_names(len(layers))):
        L["name"] = nm                                 # имя по месту в пакете плат: нижняя, средняя, верхняя
    top = layers[-1]
    two = len(layers) > 1
    bi = dict(top)
    errors, warnings = [], []
    for L in layers:
        pre = ("%s плата: " % L["name"]) if two else ""
        errors += [pre + x for x in L["errors"]]
        warnings += [pre + x for x in L["warnings"]]
    if two:
        e2 = mslib.check_geom(P)                       # все платы и зазоры между ними
        if e2 and not any(x["err"] and x["err"] in e2 for x in layers):
            errors.append("геометрия многослойной МП: %s" % e2)
        for a, b in zip(layers[:-1], layers[1:]):      # соседние платы не пересекаются
            if not e2 and a["gm"] + a["tm"] + float(P["tcu"]) > b["gm"] - 1.0 + 1e-9:
                errors.append("%s плата не помещается над %s (зазор между платами меньше 1 мм)" % (
                    b["name"], name_gen(a["name"])))
    mt = mount_info(P)
    errors += mt.pop("errors")
    warnings += mt.pop("warnings")
    bi.update(P=P, layers=layers, two=two, n_layers=len(layers), mount=mt, errors=errors, warnings=warnings,
              hole_clear_min=min(L["hole_clear"] for L in layers))
    return bi


def ring_words(b):
    """Кольцо (кольца) словами: «квадратные кольца 12×12 мм», «прямоугольное кольцо (петля) 35,5×8 мм»."""
    one = b["n"] == 1
    if b["shape"] == 1:
        return ("круглое кольцо ⌀%s мм" if one else "круглые кольца ⌀%s мм") % fg(b["am"])
    if abs(b["amy"] - b["am"]) > 1e-6:
        if one:
            return "прямоугольное кольцо (петля) %s×%s мм" % (fg(max(b["am"], b["amy"])), fg(min(b["am"], b["amy"])))
        return "прямоугольные кольца %s×%s мм" % (fg(b["am"]), fg(b["amy"]))
    return ("квадратное кольцо %s×%s мм" if one else "квадратные кольца %s×%s мм") % (fg(b["am"]), fg(b["amy"]))


LOOP_ALONG = {"long_diag": "вдоль длинной диагонали патча (без срезов, под 45° к оси x)",
              "cut_diag": "вдоль диагонали срезов патча (под -45° к оси x)",
              "x": "вдоль оси x", "y": "вдоль оси y", "angle": "под углом к осям"}


def board_text(bi, short=False):
    """Словесное описание рисунка колец одной платы по параметрам."""
    ring = ring_words(bi)
    if bi.get("loop"):
        lp = bi["loop"]
        s = "одно %s, полоска %s мм, длинной стороной %s" % (ring, fg(bi["wm"]), LOOP_ALONG.get(lp["along"], ""))
        if bi["cm"] > 1e-6:
            s += ", углы срезаны катетом %s мм" % fg(bi["cm"])
    elif bi["n"] == 1 and bi["N"] * (bi.get("Ny") or bi["N"]) == 1:     # одно кольцо в центре платы
        s = "одно %s в центре платы, полоска %s мм" % (ring, fg(bi["wm"]))
        if bi["cm"] > 1e-6:
            s += ", углы срезаны катетом %s мм" % fg(bi["cm"])
        if abs(bi["rot"]) > 1e-6 and abs(bi["rot"] / 90 - round(bi["rot"] / 90)) > 1e-9:
            s += ", повёрнуто на %s°" % fg(bi["rot"])
    else:
        step = ("шаг %s мм" % fg(bi["pm"])) if abs(bi["pmy"] - bi["pm"]) < 1e-6 else \
            ("шаг %s×%s мм" % (fg(bi["pm"]), fg(bi["pmy"])))
        grid = "%d×%d" % (bi["N"], bi.get("Ny") or bi["N"])
        diag = "по диагонали срезов патча" if bi["same_diag"] else "по другой диагонали, чем срезы патча"
        if bi["n_corner"]:
            if bi["n_corner"] == 2:
                grid += " без 2 угловых колец (%s)" % diag
            else:
                grid += " без %d колец у двух углов (по %d, %s)" % (bi["n_corner"], bi["n_corner"] // 2, diag)
        elif bi["ccut"] > 0 and bi["cscale"] > 0:
            grid += ", кольца у двух углов уменьшены в %s раза (%s)" % (fc(1 / bi["cscale"], 2), diag)
        if bi["n_hole"]:
            nh = bi["n_hole"]
            grid += (", 1 кольцо у стоек убрано" if nh == 1 else
                     ", %d кольца у стоек убраны" % nh if nh < 5 else ", %d колец у стоек убраны" % nh)
        s = "решётка %s, %s, полоска %s мм, %s (%d шт.)" % (grid, ring, fg(bi["wm"]), step, bi["n"])
        if bi["cm"] > 1e-6:
            s += ", углы колец срезаны катетом %s мм" % fg(bi["cm"])
        if abs(bi["rot"]) > 1e-6:
            s += ", рисунок повёрнут на %s°" % fg(bi["rot"])
    if short:
        return s
    return s + ", плата FR4 %s×%s×%s мм, %s %s" % (
        fg(bi["Sm"]), fg(bi["Sm"]), fg(bi["tm"]), "кольцо" if bi["n"] == 1 else "кольца",
        "сверху" if bi["side"] > 0 else "снизу (к патчу)")


def place_text(bi):
    """Где стоит плата: «низ платы на 3 мм над медью патча»."""
    return "низ платы на %s мм над медью патча" % fg(bi["gm"])


def board_json(bi, designation="", gerber_dir=""):
    kh = bi["keyhole"]
    return dict(role=bi.get("role", "single"), name=bi.get("name", ""), designation=designation,
                gerber_dir=gerber_dir, N=bi["N"], n=bi["n"], removed=bi["removed"], am=bi["am"], amy=bi["amy"],
                pm=bi["pm"], pmy=bi["pmy"], wm=bi["wm"], cm=bi["cm"], rot=bi["rot"], Sm=bi["Sm"], tm=bi["tm"],
                gm=bi["gm"], side=bi["side"], shape=bi["shape"], eps_m=bi["eps_m"], tand_m=bi["tand_m"],
                hole_clear=bi["hole_clear"], hole_keep=mslib.HOLE_KEEP,
                key=dict(use=bi["use_key"], xy=list(kh["key"]), d=kh["key_d"], clearance=bi["key_clear"],
                         shift=float(bi["keyplace"]["shift"]), std_xy=list(bi["keyplace"]["std_xy"]),
                         cu_edge=bi["keyplace"]["cu_edge"], bush_edge=bi["keyplace"]["bush_edge"],
                         board_edge=bi["keyplace"]["board_edge"], free_corner=bool(bi["keyplace"]["free_corner"])),
                corner=dict(xy=kh["corner"], d=kh["corner_d"]), mark=bi["mark"], sym90=bi["sym90"],
                same_diag=bi["same_diag"], n_corner=bi["n_corner"], n_hole=bi["n_hole"], loop=bi.get("loop"),
                z_bot=bi["z_bot"], z_top=bi["z_top"], text=board_text(bi), text_short=board_text(bi, short=True),
                text_place=place_text(bi))


# ------------------------------------------------------------------ набор
def ref_of(item):
    ref = sorted(float(x) for x in (item.get("ref_freqs") or REF_DEF))
    if len(ref) < 2:
        raise ValueError("у %s в ref_freqs меньше двух частот" % item.get("key"))
    f0 = float(item.get("f0") or ref[len(ref) // 2])
    return ref, f0, (ref[0], ref[-1])


def _num(v):
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool)


def params_diff(pa, pb, tol=GEOM_TOL):
    """Различия параметров плат МП двух описаний (набор и расчёт, номинал и отклонение): [(ключ, a, b, мелкое)].
    Ключи нижней платы с приставкой «low.»; настройки расчёта RUN_KEYS не сравниваются; размеры LEN_KEYS с разницей
    не больше tol мелкие (мелкое = True), остальное сравнивается точно."""
    A, B = ms_full(pa or {}), ms_full(pb or {})
    out = []

    def walk(a, b, pre):
        for k in sorted(set(ms_keys(a)) | set(ms_keys(b))):
            if k in RUN_KEYS or k in SUB_KEYS:
                continue
            va, vb = a.get(k), b.get(k)
            if _num(va or 0) and _num(vb or 0):
                d = abs(float(va or 0) - float(vb or 0))
                if d > 1e-9:
                    out.append((pre + k, va, vb, k in LEN_KEYS and d <= tol + 1e-9))
            elif (va or 0) != (vb or 0):
                out.append((pre + k, va, vb, False))
    walk(A, B, "")
    for sk in SUB_KEYS:
        la, lb = mslib.sub_params(A, sk), mslib.sub_params(B, sk)
        if (la is None) != (lb is None):
            out.append((sk, "есть" if la else "нет", "есть" if lb else "нет", False))
        elif la:
            walk(la, lb, sk + ".")
    return out


def param_name(k):
    """Имя параметра по-русски: «зазор над патчем», у нижней платы «нижняя плата: зазор над патчем»."""
    if k == "low":
        return "нижняя плата"
    if k == "top2":
        return "третья плата"
    pre = ""
    if k.startswith("low."):
        pre, k = "нижняя плата: ", k[4:]
    elif k.startswith("top2."):
        pre, k = "третья плата: ", k[5:]
    return pre + PARAM_RU.get(k, (k, ""))[0]


def _pv(k, v):
    un = PARAM_RU.get(k.split(".")[-1], ("", ""))[1]
    s = fg(v) if _num(v) else str(v)
    return s + ((" " + un) if un and un != "°" else un)


def tol_label(run, nom):
    diffs = ["%s %s при номинале %s" % (param_name(k), _pv(k, b), fg(a) if _num(a) else str(a))
             for k, a, b, _ in params_diff(nom.params, run.params, tol=0.0)]
    for k in ("eps", "tand"):           # параметры патча run_ms берёт из final_air.json: сравниваются сырые params
        va, vb = nom.params.get(k), run.params.get(k)
        if va is not None and vb is not None and va != vb and not any(PARAM_RU[k][0] in d for d in diffs):
            diffs.append("%s %s при номинале %s" % (PARAM_RU[k][0], fg(vb), fg(va)))
    return ", ".join(diffs) if diffs else "параметры совпадают с номиналом"


def check_designation(des, Sm, what=""):
    """Ошибки обозначения платы: вид МГТУ.ХХХХХХ.ХХХ, шестая цифра кода 75875х по ширине платы."""
    mm = re.match(r"^(.+)\.(\d{6})\.(\d{3})$", des or "")
    if not mm:
        return ["обозначение%s «%s» не вида МГТУ.ХХХХХХ.ХХХ" % (what, des or "")]
    if mm.group(2).startswith("75875") and int(mm.group(2)[-1]) != width_digit(Sm):
        return ["в обозначении%s %s шестая цифра %s, а по ширине платы %s мм нужна %d" % (
            what, des, mm.group(2)[-1], fg(Sm), width_digit(Sm))]
    return []


_RUNS_IDX = None


def _runs_index():
    """Все готовые расчёты runs: [(тег, params, mesh, время data.npz)] (читается один раз)."""
    global _RUNS_IDX
    if _RUNS_IDX is None:
        idx = []
        for d in (sorted(RUNS.iterdir()) if RUNS.is_dir() else []):
            mj, dn = d / "metrics.json", d / "data.npz"
            if not (d.is_dir() and mj.exists() and dn.exists()):
                continue
            try:
                m = json.loads(mj.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            idx.append((d.name, m.get("params") or {}, m.get("mesh") or {}, dn.stat().st_mtime))
        _RUNS_IDX = idx
    return _RUNS_IDX


def mesh_name_of(ms):
    """Имя сетки по словарю mesh из metrics.json (как Run.mesh_name)."""
    ms = ms or {}
    for nm, ref in (("грубая", PL.MESH_COARSE), ("мелкая", PL.MESH_FINE), ("сверхмелкая", MESH_XF)):
        if ms and all(ms.get(k) == v for k, v in ref.items()):
            return nm
    return "иная"


def same_geom_meshes(run):
    """На каких сетках посчитана та же геометрия, что у run (включая сам run): отсортированный список имён."""
    out = {run.mesh_name()}
    for tag, p, ms, _ in _runs_index():
        if tag == run.tag or not ms:
            continue
        if any(run.params.get(k) != p.get(k) for k in ("eps", "tand", "fmin", "fmax")):
            continue
        if params_diff(run.params, p, tol=0.0):
            continue
        out.add(mesh_name_of(ms))
    order = {"грубая": 0, "мелкая": 1, "сверхмелкая": 2, "иная": 3}
    return sorted(out, key=lambda s_: order.get(s_, 9))


def same_geom_tag(run, mesh):
    """Самый новый расчёт с той же геометрией платы (плат) МП и патча, что у run, на сетке mesh (словарь nwl, nbox,
    ratio) и с той же полосой расчёта; None, если такого нет. Нужен, чтобы допуски на мелкой сетке сравнивать с
    номиналом на той же сетке."""
    best = None
    for tag, p, ms, mt in _runs_index():
        if tag == run.tag or not ms or any(ms.get(k) != v for k, v in (mesh or {}).items()):
            continue
        if any(run.params.get(k) != p.get(k) for k in ("eps", "tand", "fmin", "fmax")):
            continue
        if params_diff(run.params, p, tol=0.0):
            continue
        if best is None or mt > best[1]:
            best = (tag, mt)
    return best[0] if best else None


def load_kit(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    items = raw.get("items") or []
    if not items:
        raise ValueError("в описании набора нет items")
    cuts_dir = raw.get("cuts_dir") or None
    base = Run(raw.get("base_tag") or "b0", cuts_dir)
    out, keys, all_des = [], set(), []
    for n, it in enumerate(items):
        if not it.get("tag"):
            raise ValueError("у %s нет tag" % it.get("key"))
        key = it.get("key") or ("МП-%d" % (n + 1))
        if key in keys:
            raise ValueError("ключ %s повторяется" % key)
        keys.add(key)
        r = Run(it["tag"], cuts_dir)
        errors, warnings = [], []
        tol = []
        for t in it.get("tol") or []:
            t = dict(tag=t, label=None) if isinstance(t, str) else dict(tag=t.get("tag"), label=t.get("label"))
            if not t["tag"]:
                continue
            try:
                t["run"] = Run(t["tag"], cuts_dir)
            except FileNotFoundError:
                t["run"] = None
                errors.append("нет расчёта допуска %s" % (t["label"] or "(без подписи)"))
            tol.append(t)
        # номинал на сетке допусков (если допуски считались на другой сетке, чем номинал)
        tol_nom = None
        tmesh = {t["run"].mesh_name(): (t["run"].m.get("mesh") or {}) for t in tol if t.get("run") is not None}
        if len(tmesh) == 1 and next(iter(tmesh)) != r.mesh_name():
            tg = same_geom_tag(r, next(iter(tmesh.values())))
            if tg:
                try:
                    tol_nom = Run(tg, cuts_dir)
                except (FileNotFoundError, ValueError):
                    tol_nom = None
        # номинал той же геометрии на мелкой сетке, если он не номинал паспорта и не номинал допусков: третья сетка
        # для проверки сходимости (в таблице допусков отдельной строкой)
        mesh_noms = []
        if r.mesh_name() != "мелкая" and not (tol_nom is not None and tol_nom.mesh_name() == "мелкая"):
            tg = same_geom_tag(r, PL.MESH_FINE)
            if tg:
                try:
                    mesh_noms.append(Run(tg, cuts_dir))
                except (FileNotFoundError, ValueError):
                    pass
        bi = board_info(it.get("params") or r.params)
        errors += bi["errors"]
        warnings += bi["warnings"]
        # сверка параметров набора с параметрами расчёта (размеры с точностью GEOM_TOL)
        pd = params_diff(it.get("params") or r.params, r.params)
        big = [x for x in pd if not x[3]]
        small = [x for x in pd if x[3]]
        probe = str(it.get("probe_params") or "").strip()
        if big:
            msg = "параметры платы в описании набора отличаются от расчёта: %s" % ", ".join(
                "%s (%s) %s вместо %s" % (k, param_name(k), _pv(k, a), _pv(k, b)) for k, a, b, _ in big)
            if probe:                                    # только проверка генераторов: пакет не выпускается
                warnings.append("ПРОБА (%s), %s" % (probe, msg))
            else:
                errors.append(msg)
        if small:
            warnings.append("размеры платы в описании набора и в расчёте отличаются не больше чем на %s мм: %s" % (
                fc(GEOM_TOL, 3), ", ".join("%s (%s) %s, в расчёте %s" % (k, param_name(k), _pv(k, a), _pv(k, b))
                                          for k, a, b, _ in small)))
        # обозначения: у двухслойной МП по плате, у однослойной одно
        des = it.get("designation") or ""
        gdir = it.get("gerber_dir") or key
        if bi["two"]:
            roles = [L["role"] for L in bi["layers"]]
            dess = [str(it.get(DES_KEY[r_]) or "") for r_ in roles]
            miss = [DES_KEY[r_] for r_, d_ in zip(roles, dess) if not d_]
            if miss:
                errors.append("у МП из %s нет обозначений плат: %s" % (
                    {2: "двух плат", 3: "трёх плат"}.get(len(roles), "%d плат" % len(roles)), ", ".join(miss)))
            for a_ in range(len(dess)):
                for b_ in range(a_ + 1, len(dess)):
                    if dess[a_] and dess[a_] == dess[b_]:
                        errors.append("у %s и %s плат одно обозначение %s" % (
                            name_gen(bi["layers"][a_]["name"]), name_gen(bi["layers"][b_]["name"]), dess[a_]))
            if des and all(dess) and des not in dess:
                warnings.append("обозначение МП %s не совпадает ни с одной из её плат (%s)" % (des, ", ".join(dess)))
            gdirs = ["%s_%s" % (gdir, L["name"]) for L in bi["layers"]]
        else:
            dess, gdirs = [des], [gdir]
        for i_, (d_, L) in enumerate(zip(dess, bi["layers"])):
            if d_ or not bi["two"]:
                errors += check_designation(d_, L["Sm"], (" %s платы" % L["name"]) if bi["two"] else "")
            all_des.append((key, d_))
            L["designation"], L["gerber_dir"] = d_, gdirs[i_]
        ref, f0, band = ref_of(it)
        out.append(dict(item=it, key=key, title=it.get("title") or "", kind=guess_kind(it), run=r,
                        color=SERIES[n % len(SERIES)], board=bi, tol=tol, tol_nom=tol_nom, mesh_noms=mesh_noms,
                        designation=des,
                        execution=it.get("execution") or "", pdiff={k: (a, b) for k, a, b, _ in pd}, ref=ref, f0=f0,
                        band=band, gerber_dir=gdir, errors=errors, warnings=warnings))
    seen = {}
    for key, d_ in all_des:                          # обозначения плат в наборе не повторяются
        if d_ and d_ in seen and seen[d_] != key:
            for e in out:
                if e["key"] == key:
                    e["errors"].append("обозначение %s уже есть у %s" % (d_, seen[d_]))
        seen.setdefault(d_, key)
    return dict(path=str(path), raw=raw, base=base, items=out, cuts_dir=cuts_dir,
                assembly=raw.get("assembly") or "МГТУ.464656.544", patch=raw.get("patch") or "МГТУ.464656.281")


def plot_window(kit):
    """Общее окно графиков: 2,20-2,70 ГГц, рабочие полосы с запасом, все минимумы с K_стU < 2 и, если в наборе есть
    широкополосная МП, полоса обзора её главного опыта (wide_sweep: обе полосы K_стU ≤ 2 с МП и без МП с запасом
    SWEEP_MARGIN, края наружу до SWEEP_STEP). Так ось частот графиков K_стU совпадает с полосой, в которой полосы
    сравнивают на опыте, и края полос K_стU ≤ 2 видны на рисунке."""
    lo, hi = WIN_DEF
    for b in [BAND] + [e["band"] for e in kit["items"]]:
        lo, hi = min(lo, b[0] - 0.05), max(hi, b[1] + 0.05)
    runs = [kit["base"]] + [e["run"] for e in kit["items"]]
    for r in runs:
        for f, k in minima_full(r.f, r.K):
            if k < WIN_MIN_K:
                lo, hi = min(lo, f - 0.03), max(hi, f + 0.03)
    for e in kit["items"]:
        if e.get("kind") != "wide":
            continue
        segs = [(band_rule(r.f, r.K, "<=", K_THR[-1], e["f0"], e["band"], pct=True) or {}).get("at_f0")
                for r in (e["run"], kit["base"])]
        if all(segs) and not any(s_.get("lo_open") or s_.get("hi_open") for s_ in segs):
            lo = min(lo, math.floor((min(float(s_["lo"]) for s_ in segs) - SWEEP_MARGIN) / SWEEP_STEP + 1e-9)
                     * SWEEP_STEP)
            hi = max(hi, math.ceil((max(float(s_["hi"]) for s_ in segs) + SWEEP_MARGIN) / SWEEP_STEP - 1e-9)
                     * SWEEP_STEP)
    clo, chi = max(round(r.f[0], 3) for r in runs), min(round(r.f[-1], 3) for r in runs)
    lo = max(math.floor(lo * 20 + 1e-6) / 20, clo)
    hi = min(math.ceil(hi * 20 - 1e-6) / 20, chi)
    return [round(lo, 3), round(hi, 3)]


# ------------------------------------------------------------------ характеристики
def run_chars(run, ref, f0, band, win):
    """Характеристики одного прогона на опорных частотах ref, полосы относительно f0 и рабочей полосы band."""
    c = dict(calc=run.calc_info())
    # K_стU
    km, kf_ = max_in_band(run.f, run.K, band)
    K = dict(at={fk(q): float(np.interp(q, run.f, run.K)) for q in ref}, max_band=dict(K=km, f=kf_))
    for t in K_THR:
        K["band_%s" % fc(t, 1).replace(",", ".")] = band_rule(run.f, run.K, "<=", t, f0, band, pct=True)
    mins_all = minima_full(run.f, run.K)
    mins = [(f, k) for f, k in mins_all if k <= MIN_SHOW_K + 1e-9]       # сильное рассогласование не ожидаемое
    # «наименьший» помечается, только если он глубже следующего больше чем на порог KEEP["kmin_same"]: почти равные
    # минимумы (1,03 и 1,01) меняются местами от сетки к сетке, и такая пометка ничего не значит
    low = None
    if len(mins) > 1:
        srt = sorted(mins, key=lambda m: m[1])
        if srt[1][1] - srt[0][1] > KEEP["kmin_same"] + 1e-9:
            low = srt[0][0]
    K["minima"] = [dict(f=f, K=k, where=where(f, band), in_window=bool(win[0] - 1e-9 <= f <= win[1] + 1e-9),
                        lowest=bool(low is not None and f == low)) for f, k in mins]
    K["minima_hidden"] = [dict(f=f, K=k) for f, k in mins_all if k > MIN_SHOW_K + 1e-9]
    # подъём («горб») K_стU между крайними показанными минимумами: у двухрезонансного согласования полоса K_стU ≤ 1,4
    # цела, только пока горб ниже порога
    K["hump"] = None
    if len(mins) > 1:
        fa_, fb_ = min(m[0] for m in mins), max(m[0] for m in mins)
        msk = (np.asarray(run.f) >= fa_ - 1e-12) & (np.asarray(run.f) <= fb_ + 1e-12)
        if msk.any():
            kk, ffh = np.asarray(run.K)[msk], np.asarray(run.f)[msk]
            ih = int(np.argmax(kk))
            K["hump"] = dict(K=float(kk[ih]), f=float(ffh[ih]), f_lo=float(fa_), f_hi=float(fb_),
                             where=where(float(ffh[ih]), band))
    i = int(np.argmin(run.K))
    gf = float(run.f[i])
    K["global_min"] = dict(f=gf, K=float(run.K[i]), where=where(gf, band),
                           in_window=bool(win[0] - 1e-9 <= gf <= win[1] + 1e-9), edge=bool(i in (0, len(run.K) - 1)))
    c["K"] = K
    # КЭ
    E = None
    if run.ke_axis is not None:
        E = dict(axis_at={fk(q): run.ke_at(q) for q in ref},
                 cone_at={fk(q): (run.ke_at(q, "cone") if run.ke_cone is not None else None) for q in ref})
        i = int(np.argmax(run.ke_axis))
        fmx = float(run.fa[i])
        E["axis_max"] = dict(KE=float(run.ke_axis[i]), f=fmx, in_window=bool(win[0] - 1e-9 <= fmx <= win[1] + 1e-9))
        E["axis_range_band"] = [min_in_band(run.fa, run.ke_axis, band)[0], max_in_band(run.fa, run.ke_axis, band)[0]]
        E["band_axis_0.7"] = band_rule(run.fa, run.ke_axis, ">=", KE_THR, f0, band, pct=False)
        E["band_axisL_0.7"] = band_rule(run.fa, run.ke_axis, "<=", -KE_THR, f0, band, pct=False)
        if run.ke_cone is not None:
            v, fv = min_in_band(run.fa, run.ke_cone, band)
            E["cone_min_band"] = dict(KE=v, f=fv)
            E["band_cone_0.7"] = band_rule(run.fa, run.ke_cone, ">=", KE_THR, f0, band, pct=False)
            E["band_cone_0.6"] = band_rule(run.fa, run.ke_cone, ">=", KE_THR2, f0, band, pct=False)
            E["cone_abs_at"] = {fk(q): run.ke_at(q, "cone_abs") for q in ref}
            va, fva = max_in_band(run.fa, run.ke_cone_abs, band)
            E["cone_abs_max_band"] = dict(KE=va, f=fva)
    c["KE"] = E
    # совместная полоса: согласование и круговая поляризация на оси одновременно
    c["joint"] = (joint_band(run.f, run.K, run.fa, run.ke_axis, f0, band) if run.ke_axis is not None else None)
    # КУ, КНД, КПД
    xg, yg = run.G_R_series()
    xd, yd = run.D_R_series()
    xe, ye = run.eff_series()
    xt, yt = run.G_tot_series()
    xl, yl = run.G_L_series()
    G = dict(GR_at={}, GL_at={}, DR_at={}, Gtot_at={}, Dtot_at={}, eff_at={})
    for q in ref:
        G["GR_at"][fk(q)] = series_at(xg, yg, q)
        G["GL_at"][fk(q)] = series_at(xl, yl, q)
        G["DR_at"][fk(q)] = series_at(xd, yd, q)
        G["Gtot_at"][fk(q)] = series_at(xt, yt, q)
        ef = series_at(xe, ye, q)
        G["eff_at"][fk(q)] = ef
        gt = G["Gtot_at"][fk(q)]
        G["Dtot_at"][fk(q)] = (gt - 10 * math.log10(ef)) if (gt is not None and ef) else None
    for nm, (x, y) in (("GR_band", (xg, yg)), ("Gtot_band", (xt, yt))):
        vals = [series_at(x, y, q) for q in _band_grid(x, band)] if len(x) else []
        vals = [v for v in vals if v is not None]
        G[nm] = [min(vals), max(vals)] if vals else None
    c["G"] = G
    # поляризация в зените
    pol = dict(tau_at={}, ke_zenith_at={}, field_at={})
    for q in ref:
        k = run.ff_k(q)
        if k is None:
            pol["tau_at"][fk(q)] = pol["ke_zenith_at"][fk(q)] = pol["field_at"][fk(q)] = None
            continue
        ex, ey = complex(run.Et[k, run.i0]), complex(run.Ep[k, run.i0])
        nrm = math.sqrt(abs(ex) ** 2 + abs(ey) ** 2) or 1.0
        pol["tau_at"][fk(q)] = run.tau(k)
        pol["ke_zenith_at"][fk(q)] = run.ke_zenith(k)
        pol["field_at"][fk(q)] = dict(ex=[ex.real / nrm, ex.imag / nrm], ey=[ey.real / nrm, ey.imag / nrm])
    c["pol"] = pol
    # ДН: 2θ0,5р правой КП
    hp, rng, fb, hps = {}, {}, {}, {}
    fulls = []
    for q in ref:
        d, ds = {}, {}
        for p0 in CUT_PHIS:
            b = run.beam(q, p0)
            d[str(p0)] = None if b is None else dict(w=b["w"], left=b["left"], right=b["right"], lvl=b["lvl"],
                                                     peak_th=b["peak_th"], full=b["full"])
            if b is not None:
                fulls.append(b["full"])
            bs = run.beam_sum(q, p0)
            ds[str(p0)] = None if bs is None else dict(w=bs["w"], left=bs["left"], right=bs["right"])
        hp[fk(q)] = d
        hps[fk(q)] = ds
        ws = [v["w"] for v in d.values() if v and v["w"] is not None]
        rng[fk(q)] = [min(ws), max(ws)] if ws else None
        fb[fk(q)] = run.fb_db(q)
    full = bool(fulls) and all(fulls)
    c["DN"] = dict(full=full, theta=[-180, 180] if full else [-round(run.theta_max), round(run.theta_max)],
                   hpbw_R=hp, hpbw_R_range=rng, hpbw_S=hps, fb_db=fb if run.cuts is not None else {})
    return c


def at(c, sect, name, f):
    """Значение c[sect][name][fk(f)] или None."""
    s = (c or {}).get(sect) or {}
    return (s.get(name) or {}).get(fk(f))


def _bw_change(name, a, b, f0s, unit_ratio=True):
    """Изменение полосы словами: «шире в 2,3 раза (157 МГц против 69 МГц без МП)», «уже на 63 МГц (...)»,
    «почти не меняется (...)», «с МП нет (без МП 69 МГц)». a, b - ширина с МП и без МП (МГц или None).
    -> (текст, знак: +1 шире, -1 уже, 0 без изменений)."""
    W = VERDICT["wide_mhz"]
    head = "%s у %s ГГц" % (name, f0s)
    if a is None and b is None:
        return "%s нет ни с МП, ни без МП" % head.replace("полоса", "полосы", 1), 0
    if a is None:
        return "%s с МП нет (без МП %d МГц)" % (head.replace("полоса", "полосы", 1), b), -1
    if b is None:
        return "%s %d МГц (без МП её нет)" % (head, a), 1
    d = a - b
    pair = "(%d МГц против %d МГц без МП)" % (a, b)
    if d > W:
        if unit_ratio and b > 0 and a / b >= 1.5:
            return "%s шире в %s раза %s" % (head, fc(a / b, 1), pair), 1
        return "%s шире на %d МГц %s" % (head, d, pair), 1
    if d < -W:
        return "%s уже на %d МГц %s" % (head, -d, pair), -1
    return "%s почти не меняется %s" % (head, pair), 0


COST_KMAX = (0.1, 1.5)   # цена по K_стU: наибольший в рабочей полосе хуже больше чем на 0,1 и больше 1,5
COST_KE = 0.05           # цена по КЭ: на f0 ниже порога 0,7 (без МП не ниже) и ниже, чем без МП, больше чем на 0,05


def _bandedge_text(band):
    return "%s-%s ГГц" % (fc(band[0], 2), fc(band[1], 2)) if band else "рабочей полосе"


def cost_cp(mp, base, f0, band=None, ke=True):
    """Цена свойства МП для патча с правой КП (решение по замечанию рецензии): КЭ на оси на f0, куда сдвинулась
    полоса КЭ ≥ 0,7 и сколько её в рабочей полосе, наибольший K_стU в рабочей полосе. Только из данных.
    -> {parts [фразы], names [«круговой поляризации», «согласования»], marks {строка: bad}, rows}."""
    parts, names, marks, rows = [], [], {}, []
    bt = _bandedge_text(band)
    if ke:
        em, eb = at(mp, "KE", "axis_at", f0), at(base, "KE", "axis_at", f0)
        Em = ((mp or {}).get("KE") or {}).get("band_axis_0.7") or {}
        Eb = ((base or {}).get("KE") or {}).get("band_axis_0.7") or {}
        if em is not None and eb is not None and em < KE_THR <= eb + 1e-9 and em < eb - COST_KE:
            parts.append("КЭ на оси на %s ГГц %s против %s без МП" % (fc(f0, 2), fc(em, 2), fc(eb, 2)))
            marks["KE_axis_f0"] = "bad"
            rows.append("KE_axis_f0")
            names.append("круговой поляризации")
        om, ob = Em.get("overlap_mhz"), Eb.get("overlap_mhz")
        if om is not None and ob is not None and om < ob - VERDICT["wide_mhz"]:
            segm = Em.get("at_f0") or Em.get("nearest")
            segb = Eb.get("at_f0") or Eb.get("nearest")
            if segm and segb and not Em.get("at_f0"):
                cm_, cb_ = (segm["lo"] + segm["hi"]) / 2, (segb["lo"] + segb["hi"]) / 2
                drc = "вверх" if cm_ > cb_ else "вниз"
                s = "полоса КЭ ≥ 0,7 на оси сдвинулась %s, на %d-%d МГц (без МП %d-%d МГц)" % (
                    (drc,) + seg_mhz(segm) + seg_mhz(segb))
            else:
                s = "полоса КЭ ≥ 0,7 на оси %s" % (Em.get("text") or "нет")
            s += ", в рабочей полосе %s её %d МГц из %d (без МП %d МГц)" % (bt, om, Em.get("band_mhz") or 0, ob)
            parts.append(s)
            marks["KE_band_axis_0.7"] = "bad"
            rows.append("KE_band_axis_0.7")
            if "круговой поляризации" not in names:
                names.append("круговой поляризации")
    try:
        km, kb = mp["K"]["max_band"]["K"], base["K"]["max_band"]["K"]
    except (KeyError, TypeError):
        km = kb = None
    if km is not None and kb is not None and km > max(kb + COST_KMAX[0], COST_KMAX[1]):
        parts.append("наибольший K_стU в рабочей полосе %s %s против %s без МП" % (bt, fc(km, 2), fc(kb, 2)))
        marks["K_max_band"] = "bad"
        rows.append("K_max_band")
        names.append("согласования")
    return dict(parts=parts, names=names, marks=marks, rows=rows)


def _tone(st, names):
    """Окраска вывода: good (выражено без оговорок), mixed (выражено ценой КП или согласования), weak, bad."""
    if st == "есть":
        return "mixed" if names else "good"
    return {"слабо": "weak", "нет": "bad"}.get(st, "")


def _status_text(st, names):
    """Вывод словами для листов и паспорта: «выражено», «выражено ценой круговой поляризации и согласования»."""
    w = VERDICT_WORDS.get(st, st)
    if names and st in ("есть", "слабо"):
        return "%s ценой %s" % (w, join_and(names))
    return w


def _mhz(c, sect, k):
    return (((c or {}).get(sect) or {}).get(k) or {}).get("mhz")


def _seg(bd):
    """Участок полосы с f0, края округлены до МГц, как в текстах (seg_mhz): (lo, hi) или None."""
    sg = (bd or {}).get("at_f0") or None
    return seg_mhz(sg) if sg else None


def _row(rid, mark, say, short=None, name="", prop=False):
    return dict(id=rid, mark=mark, say=say, short=short or say, name=name, prop=prop)


def _pair(sa, sb):
    """«2390-2576 МГц (186 МГц) против 2385-2616 МГц (231 МГц) у патча»."""
    return "%d-%d МГц (%d МГц) против %d-%d МГц (%d МГц) у патча" % (sa[0], sa[1], sa[1] - sa[0], sb[0], sb[1],
                                                                     sb[1] - sb[0])


SWEEP_MARGIN = 0.05          # полоса обзора опыта с широкополосной МП: запас за краями полос K_стU ≤ 2, ГГц
SWEEP_STEP = 0.1             # и округление её краёв наружу, ГГц


def wide_sweep(mp, base):
    """Полоса обзора, в которой видны обе полосы K_стU ≤ 2 (с МП и без МП) целиком с запасом SWEEP_MARGIN, края
    округлены наружу до SWEEP_STEP и не выходят за диапазон расчёта: [lo, hi] в ГГц или None (полосы нет или её край
    открыт, то есть лежит на границе расчёта)."""
    k2 = "band_%s" % fc(K_THR[1], 1).replace(",", ".")
    segs = []
    for c in (mp, base):
        sg = ((c.get("K") or {}).get(k2) or {}).get("at_f0")
        if not sg or sg.get("lo_open") or sg.get("hi_open"):
            return None
        segs.append(sg)
    lo = math.floor((min(s["lo"] for s in segs) - SWEEP_MARGIN) / SWEEP_STEP + 1e-9) * SWEEP_STEP
    hi = math.ceil((max(s["hi"] for s in segs) + SWEEP_MARGIN) / SWEEP_STEP - 1e-9) * SWEEP_STEP
    rng = [((c.get("calc") or {}).get("range")) for c in (mp, base)]
    if all(rng):
        lo, hi = max(lo, max(r[0] for r in rng)), min(hi, min(r[1] for r in rng))
    return [round(lo, 3), round(hi, 3)]


def _joint_row(mp, base, f0s):
    """Строка совместной полосы (K_стU ≤ 1,4 и КЭ ≥ 0,7 на оси одновременно) у широкополосной МП: сохранённая или
    попутная характеристика, порог тот же, что у полосы КЭ (KEEP["ke_bw_same"]). Если совместная полоса и у МП, и у
    патча совпадает с полосой КЭ ≥ 0,7 на оси, края не повторяются. -> строка или None (совместной полосы нет ни у
    МП, ни у патча)."""
    Kp = KEEP
    Jm, Jb = mp.get("joint") or {}, base.get("joint") or {}
    jm, jb = Jm.get("mhz"), Jb.get("mhz")
    nm = "совместная полоса (K_стU ≤ %s и КЭ ≥ %s на оси одновременно)" % (fc(K_THR[0], 1), fc(KE_THR, 1))
    nm_gen = nm.replace("совместная полоса", "совместной полосы", 1)
    if jm is None and jb is None:
        return None
    if jm is None:
        return _row("joint", "bad", "%s у %s ГГц с МП нет (у патча %d МГц)" % (nm_gen, f0s, jb),
                    "совместной полосы нет", "круговой поляризации")
    sj = _seg(Jm)
    if jb is None:
        return _row("joint", "good", "%s %d-%d МГц (%d МГц), у патча её нет" % (nm, sj[0], sj[1], jm),
                    "совместная полоса %d МГц" % jm)
    sb = _seg(Jb)
    d = jm - jb
    tol = max(Kp["ke_bw_same"][0], Kp["ke_bw_same"][1] * jb)
    Em = _seg(((mp.get("KE") or {}).get("band_axis_0.7") or {}))
    Eb = _seg(((base.get("KE") or {}).get("band_axis_0.7") or {}))
    if Em == sj and Eb == sb:          # полосу согласования ограничивает только КЭ: те же края, что в строке полосы КЭ
        body = "совпадает с полосой КЭ ≥ %s на оси, %d МГц против %d МГц у патча" % (fc(KE_THR, 1), jm, jb)
    else:
        body = _pair(sj, sb)
        if Jm.get("overlap_mhz") != Jb.get("overlap_mhz"):
            body += ", в рабочей полосе %d МГц из %d против %d" % (Jm["overlap_mhz"], Jm["band_mhz"], Jb["overlap_mhz"])
    sh = "совместная полоса %d МГц против %d МГц" % (jm, jb)
    if d > tol:
        how = ("шире в %s раза" % fc(float(jm) / jb, 1)) if (jb > 0 and float(jm) / jb >= 1.5) else "шире на %d МГц" % d
        return _row("joint", "good", "%s %s, %s" % (nm, how, body), "совместная полоса %s" % how)
    if d < -tol:
        return _row("joint", "cost", "%s уже на %d МГц, %s" % (nm, -d, body), sh)
    return _row("joint", "same", "%s %s" % (nm, body), "совместная полоса %d МГц (у патча %d МГц)" % (jm, jb))


def keep_rows(kind, mp, base, f0, band=None):
    """Что стало с остальными характеристиками патча под МП (смысл набора: свойство показано, остальное сохранено).
    Строки сравнения с патчем без МП: наибольший K_стU в рабочей полосе, полоса K_стU ≤ 1,4, положение минимумов
    K_стU, полоса КЭ ≥ 0,7 на оси, КЭ на оси и в конусе 45° на f0, КУ в зените. Пороги KEEP.
    -> [{id, mark good | same | cost | bad, say (полная фраза), short (короткая), name (чем заплачено)}]."""
    Kp = KEEP
    band = list(band or BAND)
    f0s = fc(f0, 2)
    req = fc(Kp["k_req"], 1)
    rows = []
    # наибольший K_стU в рабочей полосе
    km, kb = round(mp["K"]["max_band"]["K"], 2), round(base["K"]["max_band"]["K"], 2)
    dk = float(mp["K"]["max_band"]["K"]) - float(base["K"]["max_band"]["K"])   # разность без округления: 1,354 против
    #                                                   1,290 это хуже на 0,064, а не «ровно порог 0,06»
    if km > Kp["k_req"] + 1e-9:
        rows.append(_row("K_max_band", "bad", "наибольший K_стU в рабочей полосе %s, выше требования %s (у патча %s)" % (
            fc(km, 2), req, fc(kb, 2)), "K_стU в рабочей полосе до %s, выше %s" % (fc(km, 2), req), "согласования"))
    elif dk > Kp["k_same"] + 1e-9:
        rows.append(_row("K_max_band", "cost", "наибольший K_стU в рабочей полосе %s против %s у патча (требование не "
                         "больше %s выполнено, запас %s)" % (fc(km, 2), fc(kb, 2), req, fc(Kp["k_req"] - km, 2)),
                         "K_стU в рабочей полосе до %s против %s" % (fc(km, 2), fc(kb, 2))))
    elif -dk > Kp["k_same"] + 1e-9:
        rows.append(_row("K_max_band", "good", "наибольший K_стU в рабочей полосе ниже, %s против %s у патча" % (
            fc(km, 2), fc(kb, 2)), "K_стU в рабочей полосе до %s против %s" % (fc(km, 2), fc(kb, 2))))
    else:
        rows.append(_row("K_max_band", "same", "наибольший K_стU в рабочей полосе %s (у патча %s, требование не больше "
                         "%s)" % (fc(km, 2), fc(kb, 2), req), "K_стU в рабочей полосе до %s" % fc(km, 2)))
    # полоса K_стU ≤ 1,4
    A, B = mp["K"]["band_1.4"], base["K"]["band_1.4"]
    ma, mb = A.get("mhz"), B.get("mhz")
    nm = "полоса K_стU ≤ %s" % req
    if ma is None or A["overlap_mhz"] < A["band_mhz"]:
        rows.append(_row("K_band_1.4", "bad", "%s не перекрывает рабочую полосу, %s (у патча %s)" % (
            nm, A["cell"], B["text"]), "%s не перекрывает рабочую полосу" % nm, "согласования"))
    elif mb is None:
        rows.append(_row("K_band_1.4", "good", "%s %s (у патча её нет)" % (nm, A["text"]), "%s %d МГц" % (nm, ma)))
    else:
        d = ma - mb
        tol = max(Kp["bw_same"][0], Kp["bw_same"][1] * mb)
        pair = _pair(_seg(A), _seg(B))
        if d < -tol:
            rows.append(_row("K_band_1.4", "cost", "%s уже на %d МГц, %s, рабочую полосу она перекрывает целиком" % (
                nm, -d, pair), "%s уже на %d МГц (%d против %d МГц)" % (nm, -d, ma, mb)))
        elif d > tol or (kind == "wide" and d >= tol - 1e-9):   # у широкополосной МП это само свойство: «не меньше
            rows.append(_row("K_band_1.4", "good", "%s шире на %d МГц, %s" % (nm, d, pair),         # порога»
                             "%s шире на %d МГц" % (nm, d)))
        else:
            rows.append(_row("K_band_1.4", "same", "%s %s" % (nm, pair), "%s %d МГц (у патча %d МГц)" % (nm, ma, mb)))
    # полоса K_стU ≤ 2 (её тоже меряют в опыте 1): сужение называется, даже если полоса 1,4 сохранена
    k2 = "band_%s" % fc(K_THR[1], 1).replace(",", ".")
    A2, B2 = mp["K"].get(k2) or {}, base["K"].get(k2) or {}
    m2a, m2b = A2.get("mhz"), B2.get("mhz")
    nm2 = "полоса K_стU ≤ %s" % fc(K_THR[1], 0)
    if m2a is not None and m2b is not None and _seg(A2) and _seg(B2):
        d = m2a - m2b
        tol = max(Kp["bw_same"][0], Kp["bw_same"][1] * m2b)
        pair = _pair(_seg(A2), _seg(B2))
        if d < -tol:
            rows.append(_row("K_band_2.0", "cost", "%s уже на %d МГц, %s" % (nm2, -d, pair),
                             "%s уже на %d МГц (%d против %d МГц)" % (nm2, -d, m2a, m2b)))
        elif d > tol:
            rows.append(_row("K_band_2.0", "good", "%s шире на %d МГц, %s" % (nm2, d, pair),
                             "%s шире на %d МГц" % (nm2, d)))
        else:
            rows.append(_row("K_band_2.0", "same", "%s %s" % (nm2, pair),
                             "%s %d МГц (у патча %d МГц)" % (nm2, m2a, m2b)))
    elif m2b is not None and m2a is None:
        rows.append(_row("K_band_2.0", "cost", "%s у %s ГГц с МП нет (у патча %d МГц)" % (
            nm2.replace("полоса", "полосы"), f0s, m2b), "%s нет" % nm2.replace("полоса", "полосы")))
    if kind == "wide":
        # у широкополосной МП согласование это само свойство, поэтому K_стU на краях рабочей полосы сравнивается с
        # патчем отдельно: наибольший K_стU в полосе может остаться прежним, а на одном из краёв заметно вырасти
        for q, wq, rid in ((band[0], "нижнем", "K_edge_lo"), (band[-1], "верхнем", "K_edge_hi")):
            ka, kb_ = (mp["K"].get("at") or {}).get(fk(q)), (base["K"].get("at") or {}).get(fk(q))
            if ka is None or kb_ is None:
                continue
            a2, b2 = round(ka, 2), round(kb_, 2)
            de = float(ka) - float(kb_)
            head = "K_стU на %s краю рабочей полосы (%s ГГц)" % (wq, fc(q, 2))
            sh = "K_стU на %s ГГц %s против %s" % (fc(q, 2), fc(a2, 2), fc(b2, 2))
            if a2 > Kp["k_req"] + 1e-9:
                rows.append(_row(rid, "bad", "%s %s, выше требования %s (у патча %s)" % (head, fc(a2, 2), req, fc(b2, 2)),
                                 sh, "согласования"))
            elif de > Kp["k_same"] + 1e-9:
                rows.append(_row(rid, "cost", "%s выше, %s против %s у патча (требование не больше %s выполнено, запас "
                                 "%s)" % (head, fc(a2, 2), fc(b2, 2), req, fc(Kp["k_req"] - a2, 2)), sh))
            elif -de > Kp["k_same"] + 1e-9:
                rows.append(_row(rid, "good", "%s ниже, %s против %s у патча" % (head, fc(a2, 2), fc(b2, 2)), sh))
    # положение минимумов K_стU относительно рабочей полосы (называется по данным)
    tm, in_m, _ = mins_place_text(mp["K"], band)
    tb, in_b, _ = mins_place_text(base["K"], band)
    ms = mp["K"].get("minima") or []
    head = "минимумы K_стU" if len(ms) > 1 else "минимум K_стU"
    sh = (head + " " + " и ".join("%s МГц (%s)" % (fmhz(m["f"]), min_place(m["f"], band)[0]) for m in ms)) if ms \
        else "минимума K_стU нет"
    strict_m = mins_place_text(mp["K"], band)[2]
    strict_b = mins_place_text(base["K"], band)[2]
    msb = base["K"].get("minima") or []
    shallow = bool(ms and msb and min(m["K"] for m in ms) - min(m["K"] for m in msb) > Kp["kmin_same"] + 1e-9)
    if strict_m:                                   # есть минимум строго внутри рабочей полосы
        rows.append(_row("K_minima", "good" if not strict_b else "same", "%s %s (у патча %s)" % (head, tm, tb), sh))
    elif in_m and shallow:                         # минимум на краю полосы и заметно мельче, чем у патча: это хуже
        rows.append(_row("K_minima", "cost", "%s мельче, чем у патча, и стоит на краю полосы: %s (у патча %s)" % (
            head, tm, tb), sh))
    elif in_m:                                     # минимум на самом краю рабочей полосы: назван, не цена и не выигрыш
        rows.append(_row("K_minima", "same" if not strict_b else "cost", "%s %s (у патча %s)" % (head, tm, tb), sh))
    else:
        rows.append(_row("K_minima", "cost", "%s вне рабочей полосы, %s (у патча %s)" % (head, tm, tb), sh))
    E, Eb = mp.get("KE") or {}, base.get("KE") or {}
    if kind != "pol" and E and Eb:
        # полоса КЭ ≥ 0,7 на оси
        A, B = E["band_axis_0.7"], Eb["band_axis_0.7"]
        ma, mb = A.get("mhz"), B.get("mhz")
        nm = "полоса КЭ ≥ %s на оси" % fc(KE_THR, 1)
        if mb is None:
            if ma is not None:
                rows.append(_row("KE_band_axis_0.7", "good", "%s %s (у патча её нет)" % (nm, A["text"])))
        elif ma is None:
            rows.append(_row("KE_band_axis_0.7", "bad", "полосы КЭ ≥ %s на оси у %s ГГц с МП нет (у патча %d МГц)" % (
                fc(KE_THR, 1), f0s, mb), "полосы КЭ ≥ %s на оси нет" % fc(KE_THR, 1), "круговой поляризации"))
        else:
            sa, sb = _seg(A), _seg(B)
            d = ma - mb
            tol = max(Kp["ke_bw_same"][0], Kp["ke_bw_same"][1] * mb)
            shift = (sa[0] + sa[1]) / 2.0 - (sb[0] + sb[1]) / 2.0
            lost = B["overlap_mhz"] - A["overlap_mhz"]
            pair = _pair(sa, sb)
            inb = ", в рабочей полосе её %d МГц из %d (у патча %d)" % (A["overlap_mhz"], A["band_mhz"],
                                                                      B["overlap_mhz"])
            if d > tol:
                how = ("шире в %s раза" % fc(float(ma) / mb, 1)) if float(ma) / mb >= 1.5 else "шире на %d МГц" % d
                rows.append(_row("KE_band_axis_0.7", "good", "%s %s, %s" % (nm, how, pair),
                                 "%s %s (%d против %d МГц)" % (nm, how, ma, mb)))
            elif d < -tol or lost > VERDICT["wide_mhz"]:
                rows.append(_row("KE_band_axis_0.7", "cost", "%s %s, %s%s" % (
                    nm, ("уже на %d МГц" % -d) if d < 0 else "сдвинута", pair, inb),
                    "%s %d МГц против %d МГц" % (nm, ma, mb)))
            elif abs(shift) >= Kp["shift_mhz"]:
                way = "вниз" if shift < 0 else "вверх"
                rows.append(_row("KE_band_axis_0.7", "cost", "%s сдвинута на %d МГц %s, %s%s" % (
                    nm, rhu(abs(shift)), way, pair, inb if lost > 0 else ""),
                    "%s сдвинута на %d МГц %s" % (nm, rhu(abs(shift)), way)))
            else:
                rows.append(_row("KE_band_axis_0.7", "same", "%s %s" % (nm, pair),
                                 "%s %d МГц (у патча %d МГц)" % (nm, ma, mb)))
        if kind == "wide":
            rj = _joint_row(mp, base, f0s)
            if rj:
                rows.append(rj)
        # КЭ на оси на f0
        em, eb = at(mp, "KE", "axis_at", f0), at(base, "KE", "axis_at", f0)
        if em is not None and eb is not None:
            e2, b2 = round(em, 2), round(eb, 2)
            if e2 < Kp["ke_req"] - 1e-9 <= b2:
                rows.append(_row("KE_axis_f0", "bad", "КЭ на оси на %s ГГц %s, ниже %s (у патча %s)" % (
                    f0s, fc(e2, 2), fc(Kp["ke_req"], 1), fc(b2, 2)), "КЭ на оси %s против %s" % (fc(e2, 2), fc(b2, 2)),
                    "круговой поляризации"))
            elif b2 - e2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_axis_f0", "cost", "КЭ на оси на %s ГГц ниже, %s против %s у патча" % (
                    f0s, fc(e2, 2), fc(b2, 2)), "КЭ на оси %s против %s" % (fc(e2, 2), fc(b2, 2))))
            elif e2 - b2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_axis_f0", "good", "КЭ на оси на %s ГГц выше, %s против %s у патча" % (
                    f0s, fc(e2, 2), fc(b2, 2)), "КЭ на оси %s против %s" % (fc(e2, 2), fc(b2, 2))))
            else:
                rows.append(_row("KE_axis_f0", "same", "КЭ на оси на %s ГГц %s (у патча %s)" % (
                    f0s, fc(e2, 2), fc(b2, 2)), "КЭ на оси на %s ГГц %s" % (f0s, fc(e2, 2))))
        # худший КЭ в конусе 45°
        cm_, cb_ = at(mp, "KE", "cone_at", f0), at(base, "KE", "cone_at", f0)
        if cm_ is not None and cb_ is not None:
            refs = sorted(float(k) for k in (E.get("cone_at") or {}))

            def tri(c_):
                return " / ".join(fc(v, 2) if v is not None else "н/д" for v in (c_["cone_at"].get(fk(q)) for q in refs))
            c2, d2 = round(cm_, 2), round(cb_, 2)
            tail = "на %s ГГц %s против %s" % (ref_text(refs), tri(E), tri(Eb))
            # полосы КЭ в конусе 45° (строки таблицы): пропажа или сужение больше порога полосы КЭ названы тут же,
            # и в полном выводе, и в коротком перечне листов и таблиц (те же пункты, короче формулировка)
            lostb, lost_sh = [], []
            for thr_c in (KE_THR, KE_THR2):
                kc = "band_cone_%s" % fc(thr_c, 1).replace(",", ".")
                wa_, wb_ = (E.get(kc) or {}).get("mhz"), (Eb.get(kc) or {}).get("mhz")
                if wb_ is None:
                    continue
                tolc = max(Kp["ke_bw_same"][0], Kp["ke_bw_same"][1] * wb_)
                if wa_ is None and wb_ > tolc:
                    lostb.append("полосы КЭ ≥ %s в конусе 45° с МП нет (у патча %d МГц)" % (fc(thr_c, 1), wb_))
                    lost_sh.append("полосы КЭ ≥ %s в конусе 45° нет (у патча %d МГц)" % (fc(thr_c, 1), wb_))
                elif wa_ is not None and wb_ - wa_ > tolc:
                    lostb.append("полоса КЭ ≥ %s в конусе 45° уже на %d МГц (%d против %d МГц у патча)" % (
                        fc(thr_c, 1), wb_ - wa_, wa_, wb_))
                    lost_sh.append("полоса КЭ ≥ %s в конусе 45° уже на %d МГц (%d против %d МГц)" % (
                        fc(thr_c, 1), wb_ - wa_, wa_, wb_))
            if lostb:
                rows.append(_row("KE_cone", "cost", "худший КЭ в конусе 45° на %s ГГц %s, %s против %s у патча (%s), %s" % (
                    f0s, "ниже" if d2 - c2 > Kp["ke_same"] + 1e-9 else "выше" if c2 - d2 > Kp["ke_same"] + 1e-9
                    else "почти тот же", fc(c2, 2), fc(d2, 2), tail,
                    ", ".join(lostb)), "КЭ в конусе 45° на %s ГГц %s против %s, %s" % (
                        f0s, fc(c2, 2), fc(d2, 2), ", ".join(lost_sh))))
            elif d2 - c2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_cone", "cost", "худший КЭ в конусе 45° на %s ГГц ниже, %s против %s у патча (%s)" % (
                    f0s, fc(c2, 2), fc(d2, 2), tail), "КЭ в конусе 45° на %s ГГц %s против %s" % (
                        f0s, fc(c2, 2), fc(d2, 2))))
            elif c2 - d2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_cone", "good", "худший КЭ в конусе 45° на %s ГГц выше, %s против %s у патча (%s)" % (
                    f0s, fc(c2, 2), fc(d2, 2), tail), "КЭ в конусе 45° %s против %s" % (fc(c2, 2), fc(d2, 2))))
            else:
                rows.append(_row("KE_cone", "same", "худший КЭ в конусе 45° %s у патча" % tail,
                                 "КЭ в конусе 45° на %s ГГц %s" % (f0s, fc(c2, 2))))
    if kind == "pol" and E and E.get("cone_abs_at"):
        # вне оси у линейной поляризации худшим считается наибольший |КЭ| по азимутам конуса 45°
        refs = sorted(float(k) for k in E["cone_abs_at"])
        vals = [E["cone_abs_at"].get(fk(q)) for q in refs]
        valb = [(Eb.get("cone_abs_at") or {}).get(fk(q)) for q in refs]
        mf, bf = E["cone_abs_at"].get(fk(f0)), (Eb.get("cone_abs_at") or {}).get(fk(f0))
        if all(v is not None for v in vals) and all(v is not None for v in valb) and mf is not None and bf is not None:
            # тот же показатель у МП и у патча (наибольший |КЭ| по азимутам); цель МП линейная поляризация, поэтому
            # лучше то, что ближе к нулю
            vmax = max(vals)
            tri_, trb_ = " / ".join(fc(v, 2) for v in vals), " / ".join(fc(v, 2) for v in valb)
            amax_ = max(abs(v) for v in (E.get("axis_range_band") or [0, 0]))
            m2, b2 = round(mf, 2), round(bf, 2)
            body = "наибольший |КЭ| в конусе 45° на %s ГГц %s против %s у патча (на оси в рабочей полосе не больше %s)" % (
                ref_text(refs), tri_, trb_, fc(amax_, 2))
            sh_ = "|КЭ| в конусе 45° на %s ГГц %s против %s" % (f0s, fc(m2, 2), fc(b2, 2))
            if b2 - m2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_cone_abs", "good", "вне оси поляризация тоже ближе к линейной, чем у патча: " + body,
                                 sh_))
            elif m2 - b2 > Kp["ke_same"] + 1e-9:
                rows.append(_row("KE_cone_abs", "cost", "вне оси поляризация дальше от линейной, чем у патча: " + body,
                                 sh_))
            else:
                rows.append(_row("KE_cone_abs", "same", body, sh_))
        elif all(v is not None for v in vals):
            vmax = max(vals)
            tri_ = " / ".join(fc(v, 2) for v in vals)
            amax_ = max(abs(v) for v in (E.get("axis_range_band") or [0, 0]))
            if vmax > Kp["pol_ideal"] + 1e-9:
                rows.append(_row("KE_cone_abs", "cost",
                                 "вне оси поляризация дальше от линейной: наибольший |КЭ| в конусе 45° на %s ГГц %s (на "
                                 "оси в рабочей полосе не больше %s)" % (ref_text(refs), tri_, fc(amax_, 2)),
                                 "|КЭ| в конусе 45° до %s" % fc(vmax, 2)))
            else:
                rows.append(_row("KE_cone_abs", "same", "наибольший |КЭ| в конусе 45° на %s ГГц %s" % (
                    ref_text(refs), tri_), "|КЭ| в конусе 45° до %s" % fc(vmax, 2)))
    # полный КПД на опорных частотах (потери в FR4 плат МП и рассогласование)
    refs_e = sorted(float(k) for k in ((mp.get("G") or {}).get("eff_at") or {}))
    ea = [at(mp, "G", "eff_at", q) for q in refs_e]
    eb_ = [at(base, "G", "eff_at", q) for q in refs_e]
    if refs_e and all(v for v in ea) and all(v for v in eb_):
        # порог сравнивается по точным значениям (4 знака файла характеристик), как у остальных величин: 0,8868 против
        # 0,9087 это снижение 0,022, больше порога 0,02, хотя напечатано 0,89 против 0,91
        dmin = min(a_ - b_ for a_, b_ in zip(ea, eb_))
        dmax = max(a_ - b_ for a_, b_ in zip(ea, eb_))
        tri_a, tri_b = " / ".join(fc(v, 2) for v in ea), " / ".join(fc(v, 2) for v in eb_)
        iw = min(range(len(ea)), key=lambda i_: ea[i_] - eb_[i_])       # частота с наибольшим снижением
        db_ = 10 * math.log10(ea[iw] / eb_[iw])
        if dmin < -Kp["eff_same"] - 1e-9:
            # называются только те опорные частоты, где снижение больше порога: на остальных КПД сохранён
            over_e = [i_ for i_ in range(len(ea)) if ea[i_] - eb_[i_] < -Kp["eff_same"] - 1e-9]
            fo = [refs_e[i_] for i_ in over_e]
            if len(over_e) == len(ea):
                say_e = "полный КПД на %s ГГц ниже, %s против %s у патча (до %s дБ)" % (
                    ref_text(refs_e), tri_a, tri_b, fsign(db_, 2))
            else:
                rest_e = [i_ for i_ in range(len(ea)) if i_ not in over_e]
                say_e = "полный КПД на %s ГГц ниже, %s против %s у патча (%s%s дБ), на %s ГГц отличие не больше " \
                        "порога (%s против %s)" % (
                            ref_text(fo), " / ".join(fc(ea[i_], 2) for i_ in over_e),
                            " / ".join(fc(eb_[i_], 2) for i_ in over_e), "до " if len(over_e) > 1 else "",
                            fsign(db_, 2), ref_text([refs_e[i_] for i_ in rest_e]),
                            " / ".join(fc(ea[i_], 2) for i_ in rest_e), " / ".join(fc(eb_[i_], 2) for i_ in rest_e))
            # коротко те же частоты, что в полном выводе (перечни листов и таблиц совпадают с паспортом)
            rows.append(_row("eff", "cost", say_e,
                             "полный КПД на %s ГГц %s против %s" % (
                                 ref_text(fo), " / ".join(fc(ea[i_], 2) for i_ in over_e),
                                 " / ".join(fc(eb_[i_], 2) for i_ in over_e))))
        elif dmax > Kp["eff_same"] + 1e-9 and dmin >= 0:
            rows.append(_row("eff", "good", "полный КПД на %s ГГц выше, %s против %s у патча" % (
                ref_text(refs_e), tri_a, tri_b), "полный КПД %s против %s" % (fc(max(ea), 2), fc(max(eb_), 2))))
        else:
            rows.append(_row("eff", "same", "полный КПД на %s ГГц %s (у патча %s)" % (
                ref_text(refs_e), tri_a, tri_b), "полный КПД %s (у патча %s)" % (tri_a, tri_b)))
    # КУ в зените (у направленной МП это само свойство, у поляризационной сравнивается КУ по обеим поляризациям)
    if kind != "gain":
        gk, gn, rid = (("Gtot_at", "КУ по обеим поляризациям в зените", "Gtot_f0") if kind == "pol" else
                       ("GR_at", "КУ правой КП в зените", "GR_f0"))
        ga, gb = at(mp, "G", gk, f0), at(base, "G", gk, f0)
        if ga is not None and gb is not None:
            a2, b2 = round(ga, 2), round(gb, 2)
            d = round(a2 - b2, 2)
            pair = "%s против %s дБи у патча (%s дБ)" % (fc(a2, 2), fc(b2, 2), fsign(d, 2))
            sh = "%s %s против %s дБи" % (gn.replace(" в зените", ""), fc(a2, 2), fc(b2, 2))
            if d >= Kp["g_same"] - 1e-9:
                rows.append(_row(rid, "good", "%s на %s ГГц выше, %s" % (gn, f0s, pair), sh))
            elif d <= -Kp["g_same"] + 1e-9:
                rows.append(_row(rid, "cost", "%s на %s ГГц ниже, %s" % (gn, f0s, pair), sh, "усиления"))
            else:
                rows.append(_row(rid, "same", "%s на %s ГГц %s" % (gn, f0s, pair), sh))
    if kind not in ("gain", "pol"):
        # КНД правой КП: у направленной МП это само свойство (строка DR_f0 вывода), у поляризационной он не
        # оценивается. У остальных МП о КУ правой КП уже сказано, поэтому строка без текста (silent): она нужна,
        # чтобы D_R в таблицах был окрашен по тому же порогу, что G_R и D
        ra, rb = at(mp, "G", "DR_at", f0), at(base, "G", "DR_at", f0)
        if ra is not None and rb is not None:
            a2, b2 = round(ra, 2), round(rb, 2)
            d = round(a2 - b2, 2)
            dn = "КНД правой КП D_R в зените"
            pair = "%s против %s дБи у патча (%s дБ)" % (fc(a2, 2), fc(b2, 2), fsign(d, 2))
            sh = "КНД правой КП %s против %s дБи" % (fc(a2, 2), fc(b2, 2))
            if d <= -Kp["g_same"] + 1e-9:
                rows.append(_row("DR_f0", "cost", "%s на %s ГГц ниже, %s" % (dn, f0s, pair), sh))
            else:
                mk_ = "good" if d >= Kp["g_same"] - 1e-9 else "same"
                r_ = _row("DR_f0", mk_, ("%s на %s ГГц выше, %s" if mk_ == "good" else "%s на %s ГГц %s") % (
                    dn, f0s, pair), sh)
                # отличие больше порога называется и в полном выводе (паспорт), и в коротких перечнях листов и таблиц
                # (одни пункты везде); сохранённый D_R без текста, только окраска строки
                r_["silent"] = mk_ != "good"
                rows.append(r_)
    da, db_ = at(mp, "G", "Dtot_at", f0), at(base, "G", "Dtot_at", f0)
    if da is not None and db_ is not None:
        # направленность по полной мощности. У поляризационной МП она названа словами (её D_R падает и о
        # направленности не говорит), у направленной это строка её свойства (без текста, silent), у остальных МП
        # отличие больше порога названо, как и D_R, а сохранённый D только окрашивает строку таблиц по тому же порогу
        a2, b2 = round(da, 2), round(db_, 2)
        d = round(a2 - b2, 2)
        dn = "КНД по обеим поляризациям D в зените"
        pair = "%s против %s дБи у патча (%s дБ)" % (fc(a2, 2), fc(b2, 2), fsign(d, 2))
        sh = "КНД по обеим поляризациям %s против %s дБи" % (fc(a2, 2), fc(b2, 2))
        if d <= -Kp["g_same"] + 1e-9:
            rows.append(_row("Dtot_f0", "cost", "%s на %s ГГц ниже, %s" % (dn, f0s, pair), sh))
        else:
            mk_ = "good" if d >= Kp["g_same"] - 1e-9 else "same"
            r_ = _row("Dtot_f0", mk_, ("%s на %s ГГц выше, %s" if mk_ == "good" else "%s на %s ГГц %s") % (
                dn, f0s, pair), sh)
            r_["silent"] = kind != "pol" and (kind == "gain" or mk_ != "good")   # у направленной МП это её свойство
            rows.append(r_)
    return rows


def keep_rule_text(kst="K_стU", kinds=()):
    """Пороги, меньше которых отличие от патча считается сохранением (и не окрашивается): одна формулировка для
    сводного листа, наглядного листа и паспорта. Для полос порог это большее из двух чисел, как в keep_rows.
    kinds - виды МП набора: у широкополосной к порогу полосы КЭ добавляется совместная полоса (тот же порог), у
    направленной порог ширины луча (порог строки самого свойства, VERDICT)."""
    Kp = KEEP
    s = ("по полосам %s большее из двух чисел, %d МГц и %d %% полосы патча, по полосе КЭ%s большее из %d МГц и %d %% "
         "полосы патча, по %s %s, по КЭ %s, по КУ и КНД %s дБ, по КПД %s" % (
             kst, Kp["bw_same"][0], round(100 * Kp["bw_same"][1]),
             " и по совместной полосе" if "wide" in kinds else "", Kp["ke_bw_same"][0],
             round(100 * Kp["ke_bw_same"][1]), kst, fc(Kp["k_same"], 2), fc(Kp["ke_same"], 2), fc(Kp["g_same"], 1),
             fc(Kp["eff_same"], 2)))
    if "gain" in kinds:
        s += ", по ширине луча %s°" % fc(VERDICT["hpbw_deg"], 0)
    return s


MARK_SHOWN = ("good", "cost", "bad")     # отметки, которые видны: лучше / хуже при выполненном требовании / требование
#                                          не выполнено; «сохранено» (same) и строки без оценки не отмечаются


def row_mark(v, rid):
    """Отметка строки rid таблицы характеристик по выводу v (verdict): good | cost | bad или None (строка не
    отмечается). Одна функция отметок для сводного листа, наглядного листа и паспорта: одна и та же величина одной и
    той же МП отмечена везде одинаково."""
    m = ((v or {}).get("marks") or {}).get(rid)
    return m if m in MARK_SHOWN else None


def mark_rule(items, kst="K_стU", colors=True):
    """Правило отметок строк словами, одно для сводного листа, наглядного листа и паспорта (по нему работают
    keep_rows и verdict). items: [{key, kind}]. colors: с названиями цветов (листы), иначе словами «лучше» и «хуже»
    (паспорт). -> {thr: пороги, skip: что не оценивается, minima: как оценивается строка минимумов K_стU}."""
    its = [(it.get("key") or "", it.get("kind") or "") for it in items]
    kinds = [k for _, k in its]
    skip = ["ось поляризации τ"]
    nog = [key for key, k in its if k != "gain"]
    if nog and len(nog) < len(its):
        skip.append("ширина луча у %s (сужение луча не %s свойство)" % (join_and(nog), "её" if len(nog) == 1 else "их"))
    elif nog:
        skip.append("ширина луча")
    pol = [key for key, k in its if k == "pol"]
    if pol:
        one = len(pol) == 1
        skip.append("у %s с линейной поляризацией также КУ и КНД правой КП и полосы КЭ на оси и в конусе 45° (%s "
                    "мощность переходит в линейную поляризацию, поэтому оцениваются КУ и КНД по обеим поляризациям, а "
                    "из значений |КЭ| лучше то, которое ближе к нулю)" % (join_and(pol), "её" if one else "их"))
    g, y = (" (зелёным)", " (жёлтым)") if colors else ("", "")
    minima = ("%s: лучше, чем у патча%s, если хотя бы один минимум с МП стоит "
              "внутри рабочей полосы, а у патча внутри неё минимума нет, хуже%s, если внутри полосы минимума с МП нет "
              "(все вне полосы либо лучший на её краю, ближе %d МГц, и при этом мельче, чем у патча, больше чем на %s "
              "или у патча минимум внутри полосы)" % (
                  ("Строка минимумов %s оценивается целиком" if colors else "Минимумы %s оцениваются вместе") % kst,
                  g, y, KEEP["edge_mhz"], fc(KEEP["kmin_same"], 2)))
    wide = [key for key, k in its if k == "wide"]
    one_w = len(wide) == 1
    nowide = [key for key, k in its if k != "wide"]
    # K_стU на опорных частотах (как на наглядном листе, three_sheet): у широкополосной МП оцениваются значения на краях
    # рабочей полосы, у остальных МП он не оценивается (согласование по наибольшему K_стU в рабочей полосе и полосам)
    k_no = "%s на опорных частотах не оценивается, согласование оценивается по наибольшему %s в рабочей полосе и по " \
           "полосам" % (kst, kst)
    three = ("В строках с тремя опорными частотами оценивается значение на f₀, отличия на краях рабочей полосы видны в "
             "строках таблиц и в выводах не называются. Исключения: полный КПД (называются частоты, на которых он ниже "
             "больше чем на порог) и %s на опорных частотах. %s" % (
                 kst, ("У %s оцениваются его значения на краях рабочей полосы (согласование это %s свойство)%s" % (
                     join_and(wide), "её" if one_w else "их", (", у %s %s" % (join_and(nowide), k_no)) if nowide else "")
                       if wide else k_no[:1].upper() + k_no[1:])))
    # то же правило для таблицы наглядного листа, где строка «K_стU на опорных частотах» есть у всех МП: у
    # широкополосной МП значения на краях рабочей полосы окрашены отдельно (как в выводах паспорта), у остальных МП
    # согласование оценивается по наибольшему K_стU в рабочей полосе и по полосам
    three_sheet = ("В строках с тремя опорными частотами оценивается значение на f₀ (у КПД наибольшее снижение из "
                   "трёх)%s" % (
                       (", а в строке %s на опорных частотах у %s окрашены значения на краях рабочей полосы, каждое по "
                        "своему отличию от патча (согласование это %s свойство). У остальных МП %s на опорных частотах "
                        "не окрашен: согласование оценивается по наибольшему %s в рабочей полосе и по полосам" % (
                            kst, join_and(wide), "её" if one_w else "их", kst, kst)) if wide else
                       (", %s на опорных частотах не окрашен: согласование оценивается по наибольшему %s в рабочей "
                        "полосе и по полосам" % (kst, kst))))
    return dict(thr=keep_rule_text(kst, kinds), skip=join_and(skip) if len(skip) < 3 else ", ".join(skip),
                minima=minima, three=three, three_sheet=three_sheet)


TOL_NEAR_K = 0.01     # отклонения, при которых до требования K_стU остаётся меньше этого, названы в разделе допусков


def tol_margin(tol, req=None, near=TOL_NEAR_K):
    """Запас наибольшего K_стU в рабочей полосе до требования при посчитанных отклонениях. Одно правило и одни данные
    для раздела допусков паспорта и таблицы методических указаний.
    -> {req, ok [отклонения с данными], worst (отклонение с наибольшим K_стU), kw (его значение), over [отклонения, у
    которых значение до округления выше требования], near [отклонения с запасом меньше near; если таких нет и нет
    over, а запас меньше 0,03, то одно худшее]}."""
    req = KEEP["k_req"] if req is None else req
    ok = [t for t in (tol or []) if not t.get("missing") and (t.get("K_max") or {}).get("K") is not None]
    if not ok:
        return dict(req=req, ok=[], worst=None, kw=None, over=[], near=[])
    tw = max(ok, key=lambda t_: t_["K_max"]["K"])
    kw = float(tw["K_max"]["K"])
    over = [t_ for t_ in ok if float(t_["K_max"]["K"]) > req + 1e-9]
    nr = [t_ for t_ in ok if t_ not in over and req - float(t_["K_max"]["K"]) < near]
    if not over and not nr and req - kw < 0.03:          # запас меньше 0,03: названо худшее отклонение
        nr = [tw]
    return dict(req=req, ok=ok, worst=tw, kw=kw, over=over, near=nr)


def hidden_pieces(a, b, rings, near=0.7, step=0.1, min_len=1.2):
    """Участки отрезка a-b невидимой линии (контур патча или платы патча под платой МП), которые рисуются на виде
    сверху: без участков под медью колец и ближе near мм к контуру кольца (там штриховая линия рядом со сплошной
    читается как двойной контур кольца). rings: [(outer, inner | None)] многоугольники колец в тех же координатах.
    Участки короче min_len не рисуются. -> [(p, q)]."""
    ax_, ay_ = float(a[0]), float(a[1])
    bx_, by_ = float(b[0]), float(b[1])
    L = math.hypot(bx_ - ax_, by_ - ay_)
    if L < 1e-9 or not rings:
        return [((ax_, ay_), (bx_, by_))] if L >= 1e-9 else []
    polys = []
    for o, i in rings:
        polys.append((np.asarray(o, float), None if i is None else np.asarray(i, float)))

    def inside(p, poly):
        x, y = p
        c = False
        n = len(poly)
        for k in range(n):
            x1, y1 = poly[k]
            x2, y2 = poly[(k + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c

    def dist(p, poly):
        x, y = p
        q1 = poly
        q2 = np.roll(poly, -1, axis=0)
        d = q2 - q1
        l2 = (d ** 2).sum(axis=1)
        l2[l2 < 1e-12] = 1e-12
        t = np.clip(((x - q1[:, 0]) * d[:, 0] + (y - q1[:, 1]) * d[:, 1]) / l2, 0.0, 1.0)
        return float(np.sqrt((q1[:, 0] + t * d[:, 0] - x) ** 2 + (q1[:, 1] + t * d[:, 1] - y) ** 2).min())

    n = max(2, int(math.ceil(L / step)) + 1)
    ts = np.linspace(0.0, 1.0, n)
    vis = []
    for t in ts:
        p = (ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t)
        hid = False
        for o, i in polys:
            if p[0] < o[:, 0].min() - near or p[0] > o[:, 0].max() + near or p[1] < o[:, 1].min() - near or \
                    p[1] > o[:, 1].max() + near:
                continue
            if dist(p, o) < near or (i is not None and dist(p, i) < near) or \
                    (inside(p, o) and not (i is not None and inside(p, i))):
                hid = True
                break
        vis.append(not hid)
    out, k = [], 0
    while k < n:
        if not vis[k]:
            k += 1
            continue
        j = k
        while j + 1 < n and vis[j + 1]:
            j += 1
        if (ts[j] - ts[k]) * L >= min_len - 1e-9 or (k == 0 and j == n - 1):
            out.append(((ax_ + (bx_ - ax_) * ts[k], ay_ + (by_ - ay_) * ts[k]),
                        (ax_ + (bx_ - ax_) * ts[j], ay_ + (by_ - ay_) * ts[j])))
        k = j + 1
    return out


def tol_over(tol):
    """Отклонения, при которых наибольший K_стU в рабочей полосе (с двумя знаками, как в таблицах) больше требования
    KEEP["k_req"]. Одно правило для паспорта, сводного листа и методических указаний."""
    return [t for t in (tol or []) if not t.get("missing") and (t.get("K_max") or {}).get("K") is not None and
            round(t["K_max"]["K"], 2) > KEEP["k_req"] + 1e-9]


def tol_sens(kind, mp, tol, tol_nom, f0, short=False):
    """Чувствительность к допускам по расчётам отклонений (если они есть): какие отклонения выводят характеристику за
    требование или заметно портят свойство. Сравнение с номиналом на той же сетке (tol_nom), иначе с номиналом МП.
    -> [фразы] (short - короткие, для таблиц)."""
    ok = [t for t in (tol or []) if not t.get("missing")]
    if not ok:
        return []
    nom = tol_nom if (tol_nom and not tol_nom.get("missing")) else None
    out = []
    kn = round((nom["K_max"]["K"] if nom else mp["K"]["max_band"]["K"]), 2)
    nomt = "номинал на той же сетке" if nom else "номинал"
    over = tol_over(ok)
    if over and kn <= KEEP["k_req"] + 1e-9:
        kx = round(mp["K"]["max_band"]["K"], 2)
        dmax = round(max(round(t["K_max"]["K"], 2) for t in over) - kn, 2)
        est = ""
        if nom and abs(kx - kn) > 0.005:           # отклонения считались на другой сетке, чем номинал паспорта
            est = ", на сетке номинала паспорта это около %s при номинале %s" % (fc(kx + dmax, 2), fc(kx, 2))
        many = len(over) > 1
        kmax_o = max(round(t["K_max"]["K"], 2) for t in over)
        out.append(("при %s %s наибольший K_стU в рабочей полосе выше требования %s (%s %s, прирост %s%s%s)" % (
            "отклонениях" if many else "отклонении",
            join_and(["«%s» (%s)" % (t["label"], fc(t["K_max"]["K"], 2)) for t in over]),
            fc(KEEP["k_req"], 1), nomt, fc(kn, 2), "до " if many else "", fc(dmax, 2), est),
            "при %s %s K_стU в рабочей полосе выше требования %s, до %s (%s %s)" % (
                "отклонениях" if many else "отклонении", join_and(["«%s»" % t["label"] for t in over]),
                fc(KEEP["k_req"], 1), fc(kmax_o, 2), nomt, fc(kn, 2))))
    if kind == "wide":
        # свойство при отклонениях: полоса K_стU ≤ 1,4 (заметно уже номинала на той же сетке)
        bn = (nom.get("K_band_14") if nom else (mp["K"].get("band_1.4") or {}).get("mhz"))
        # разрыв полосы: подъём K_стU между двумя минимумами выше требования, полоса по правилу участка с f0 обрывается
        brk = [t for t in ok if (wide_hump({"hump": t.get("K_hump")}) or {}).get("ok") is False]
        if brk:
            many = len(brk) > 1
            out.append(("при %s %s K_стU между двумя минимумами поднимается выше %s (%s), и полоса K_стU ≤ %s по "
                        "правилу участка с f₀ обрывается (%s%s)" % (
                            "отклонениях" if many else "отклонении", join_and(["«%s»" % t["label"] for t in brk]),
                            fc(KEEP["k_req"], 1),
                            " и ".join("%s на %s МГц" % (fc(t["K_hump"]["K"], 2), fmhz(t["K_hump"]["f"])) for t in brk),
                            fc(K_THR[0], 1),
                            " и ".join(("%d МГц" % t["K_band_14"]) if t.get("K_band_14") is not None else "нет"
                                       for t in brk), (" против %d МГц у номинала" % bn) if bn else ""),
                        "полоса K_стU ≤ %s рвётся при %s %s" % (fc(K_THR[0], 1), "отклонениях" if many else "отклонении",
                                                               join_and(["«%s»" % t["label"] for t in brk]))))
        bad = [t for t in ok if t not in brk and bn and
               (t.get("K_band_14") is None or t["K_band_14"] < bn * (1 - KEEP["tol_joint"]))]
        if bad:
            many = len(bad) > 1
            out.append(("при %s %s полоса K_стU ≤ %s уже номинала больше чем на %d %% (%s против %d МГц)" % (
                "отклонениях" if many else "отклонении", join_and(["«%s»" % t["label"] for t in bad]),
                fc(K_THR[0], 1), round(100 * KEEP["tol_joint"]),
                " и ".join(("%d МГц" % t["K_band_14"]) if t.get("K_band_14") is not None else "нет" for t in bad), bn),
                "полоса K_стU ≤ %s сужается при %s %s" % (fc(K_THR[0], 1), "отклонениях" if many else "отклонении",
                                                         join_and(["«%s»" % t["label"] for t in bad]))))
        # то, что должно сохраниться: круговая поляризация на оси на f0 (у номинала не ниже требования)
        en = ((nom.get("KE_axis_at") or {}).get(fk(f0)) if nom else at(mp, "KE", "axis_at", f0))
        if en is not None and round(en, 2) >= KEEP["ke_req"] - 1e-9:
            bad = [t for t in ok if (t.get("KE_axis_at") or {}).get(fk(f0)) is not None and
                   round(t["KE_axis_at"][fk(f0)], 2) < KEEP["ke_req"] - 1e-9]
            if bad:
                many = len(bad) > 1
                out.append(("при %s %s КЭ на оси на %s ГГц ниже %s (%s, %s %s)" % (
                    "отклонениях" if many else "отклонении", join_and(["«%s»" % t["label"] for t in bad]), fc(f0, 2),
                    fc(KEEP["ke_req"], 1), " и ".join(fc(t["KE_axis_at"][fk(f0)], 2) for t in bad), nomt, fc(en, 2)),
                    "КЭ на оси ниже %s при %s %s" % (fc(KEEP["ke_req"], 1), "отклонениях" if many else "отклонении",
                                                     join_and(["«%s»" % t["label"] for t in bad]))))
    elif kind == "gain":
        gn = nom.get("GR_f0") if nom else at(mp, "G", "GR_at", f0)
        bad = [t for t in ok if gn is not None and t.get("GR_f0") is not None and t["GR_f0"] < gn - KEEP["tol_gain"]]
        if bad:
            out.append(("при отклонении %s КУ правой КП ниже номинала больше чем на %s дБ (%s против %s дБи)" % (
                join_and(["«%s»" % t["label"] for t in bad]), fc(KEEP["tol_gain"], 1),
                " и ".join(fc(t["GR_f0"], 2) for t in bad), fc(gn, 2)),
                "КУ падает при отклонении %s" % join_and(["«%s»" % t["label"] for t in bad])))
    elif kind == "pol":
        lin = VERDICT["pol_lin"][0]
        bad = [t for t in ok if (t.get("KE_axis_at") or {}).get(fk(f0)) is not None and
               abs(t["KE_axis_at"][fk(f0)]) > lin + 1e-9]
        if bad:
            out.append(("при отклонении %s |КЭ| на оси на %s ГГц больше %s (%s)" % (
                join_and(["«%s»" % t["label"] for t in bad]), fc(f0, 2), fc(lin, 1),
                " и ".join(fc(abs(t["KE_axis_at"][fk(f0)]), 2) for t in bad)),
                "|КЭ| растёт при отклонении %s" % join_and(["«%s»" % t["label"] for t in bad])))
    return [x[1 if short else 0] for x in out]


def _join_sent(lst):
    """Перечень фраз одним предложением: внутри фраз есть запятые, поэтому фразы разделяются точкой."""
    lst = [x for x in lst if x]
    return ". ".join((x[:1].upper() + x[1:]) if i else x for i, x in enumerate(lst))


VERDICT_HEADS = (("better", "Попутно лучше, чем у патча"), ("kept", "Сохранено"),
                 ("worse_only", "Хуже, чем у патча"), ("sens", "Чувствительность к допускам"))


def verdict_parts(v, short=False):
    """Части вывода после самого свойства, из данных: [(заголовок, [фразы])] в порядке «попутно лучше», «сохранено»,
    «хуже, чем у патча», «чувствительность к допускам». short - короткие фразы для таблиц и листов (те же пункты, что в
    полном выводе). Пустые части пропускаются. Одно место для паспорта, сводного листа и сводной таблицы методических
    указаний: перечни во всех документах совпадают."""
    v = v or {}
    out = []
    for k, head in VERDICT_HEADS:
        lst = v.get({"better": "better_short", "kept": "kept_short", "worse_only": "worse_short",
                     "sens": "sens_short"}[k] if short else k) or []
        if lst:
            out.append((head, list(lst)))
    return out


def verdict_sentence(v, short=False, limit=None):
    """То же одной строкой: «Сохранено: ... Хуже, чем у патча: ...». limit - не больше стольких фраз в части."""
    out = []
    for head, lst in verdict_parts(v, short):
        if limit and len(lst) > limit:
            lst = lst[:limit]
        out.append("%s: %s." % (head, (", ".join(lst)) if short else _join_sent(lst)))
    return " ".join(out)


def wide_hump(K, req=None):
    """Горб K_стU между минимумами двухрезонансного согласования: {K (до сотых), f, margin (запас до требования по
    округлённому значению), ok (горб не выше требования)} или None, если минимум один."""
    h = (K or {}).get("hump") if isinstance(K, dict) else None
    if not h or h.get("K") is None:
        return None
    req = KEEP["k_req"] if req is None else req
    k2 = round(float(h["K"]), 2)
    return dict(K=k2, raw=float(h["K"]), f=float(h["f"]), margin=round(req - k2, 2), ok=float(h["K"]) <= req + 1e-9,
                f_lo=h.get("f_lo"), f_hi=h.get("f_hi"), where=h.get("where"))


def wide_edges(mp, base):
    """Сдвиг краёв полосы K_стU ≤ 1,4 от МП по напечатанным (округлённым) краям: (нижний, верхний) в МГц или None."""
    sa, sb = _seg((mp.get("K") or {}).get("band_1.4") or {}), _seg((base.get("K") or {}).get("band_1.4") or {})
    if not sa or not sb:
        return None
    return int(sa[0] - sb[0]), int(sa[1] - sb[1])


def wide_hump_tol(tol, tol_nom=None):
    """Подъём K_стU между минимумами при посчитанных отклонениях (поле tol элемента, tol_chars): {worst (wide_hump),
    worst_label, nom (wide_hump номинала на сетке отклонений или None), brk [(wide_hump, подпись)] (подъём выше
    требования, полоса K_стU ≤ 1,4 по правилу участка с f0 обрывается у него), good (то же без разрыва), n (отклонений
    с подъёмом), n_all (посчитанных отклонений)} или None, если ни у одного отклонения подъёма нет."""
    calc = [t for t in (tol or []) if not t.get("missing")]
    hh = [(wide_hump({"hump": t.get("K_hump")}), t.get("label") or "") for t in calc]
    hh = [(h_, l_) for h_, l_ in hh if h_]
    if not hh:
        return None
    hw, lw = max(hh, key=lambda p_: p_[0]["raw"])
    hn = wide_hump({"hump": (tol_nom or {}).get("K_hump")}) if tol_nom else None
    return dict(worst=hw, worst_label=lw, nom=hn, brk=[p_ for p_ in hh if not p_[0]["ok"]],
                good=[p_ for p_ in hh if p_[0]["ok"]], n=len(hh), n_all=len(calc))


def wide_hump_tol_text(ht, req=None):
    """Фраза о подъёме K_стU между минимумами при допусках (без точки в конце) или "" (wide_hump_tol вернул None)."""
    if not ht:
        return ""
    req = fc(KEEP["k_req"] if req is None else req, 1)
    k1 = fc(K_THR[0], 1)
    nomt = (", у номинала на сетке расчёта допусков %s" % fc(ht["nom"]["K"], 2)) if ht.get("nom") else ""
    rest = (" (у остальных посчитанных отклонений минимумов меньше двух)" if ht["n"] < ht["n_all"] else "")
    if not ht["brk"]:
        hw = ht["worst"]
        return ("при %s посчитанных отклонениях (допусках) этот подъём не выше %s (отклонение «%s»%s), запас до %s не "
                "меньше %s, и полоса K_стU ≤ %s ни при одном из них не рвётся%s" % (
                    ("всех %d" % ht["n"]) if ht["n"] > 1 else "единственном", fc(hw["K"], 2), ht["worst_label"], nomt,
                    req, fc(hw["margin"], 2), k1, rest))
    many = len(ht["brk"]) > 1
    return ("при %s %s подъём выше %s (%s%s), и полоса K_стU ≤ %s по правилу участка с f₀ обрывается у него%s%s" % (
        "отклонениях" if many else "отклонении", join_and(["«%s»" % l_ for _, l_ in ht["brk"]]), req,
        " и ".join("%s на %s МГц" % (fc(h_["K"], 2), fmhz(h_["f"])) for h_, _ in ht["brk"]), nomt, k1,
        (", при остальных отклонениях подъём не выше %s" % fc(max(h_["K"] for h_, _ in ht["good"]), 2))
        if ht["good"] else "", rest))


def wide_detail(mp, base, band, tol=None, tol_nom=None):
    """Из чего состоит расширение полосы согласования широкополосной МП, по данным: подъём («горб») K_стU между двумя
    минимумами и запас до требования, в том числе при посчитанных допусках (tol, tol_nom как у элемента набора), в
    какую сторону по частоте расширилась полоса K_стU ≤ 1,4 (сдвиг каждого края), что стало с наибольшим K_стU внутри
    рабочей полосы. -> [фразы без точек], каждая фраза отдельное предложение."""
    out = []
    req = fc(KEEP["k_req"], 1)
    h = wide_hump(mp.get("K"))
    A = (mp.get("K") or {}).get("band_1.4") or {}
    sa = _seg(A)
    if h and sa and sa[0] <= rhu(h["f"] * 1000) <= sa[1]:
        nm_ = len([m for m in (mp.get("K") or {}).get("minima") or []
                   if h["f_lo"] - 1e-9 <= m["f"] <= h["f_hi"] + 1e-9])
        out.append("полоса K_стU ≤ %s образована %s минимумами (%s МГц), между ними K_стU поднимается до %s на %s МГц, "
                   "%s, запас до %s равен %s" % (
                       req, {2: "двумя", 3: "тремя", 4: "четырьмя"}.get(nm_, "%d" % nm_),
                       " и ".join(fmhz(m["f"]) for m in (mp.get("K") or {}).get("minima") or []
                                  if h["f_lo"] - 1e-9 <= m["f"] <= h["f_hi"] + 1e-9),
                       fc(h["K"], 2), fmhz(h["f"]),
                       where(h["f"], band).replace("полосы", "рабочей полосы").replace("в полосе", "в рабочей полосе"),
                       req, fc(h["margin"], 2)))
        ht = wide_hump_tol_text(wide_hump_tol(tol, tol_nom))
        if ht:
            out.append(ht)
    ed = wide_edges(mp, base)
    if ed:
        def sh_(d_, lo_):
            return ("%s край %s на %d МГц" % ("нижний" if lo_ else "верхний", "ниже" if d_ < 0 else "выше", abs(d_))
                    if d_ else "%s край на месте" % ("нижний" if lo_ else "верхний"))
        sb = _seg((base.get("K") or {}).get("band_1.4") or {})
        b0, b1 = rhu(band[0] * 1000), rhu(band[-1] * 1000)
        dn_, up_ = -ed[0], ed[1]                      # расширение вниз и вверх по частоте, МГц
        way = ("в основном вверх по частоте" if up_ > 0 and up_ > dn_ else
               "в основном вниз по частоте" if dn_ > 0 and dn_ > up_ else "")
        if way and dn_ + up_ > 0:
            s = "полоса K_стU ≤ %s расширилась %s (%s, %s)" % (req, way, sh_(ed[0], True), sh_(ed[1], False))
        else:
            s = "у полосы K_стU ≤ %s %s, %s" % (req, sh_(ed[0], True), sh_(ed[1], False))
        both_out = sa[0] <= b0 and sb[0] <= b0 and sa[1] >= b1 and sb[1] >= b1
        if both_out:
            s += ", оба края и у патча, и с МП лежат вне рабочей полосы"
        out.append(s)
        if both_out:
            km, kb = round(mp["K"]["max_band"]["K"], 2), round(base["K"]["max_band"]["K"], 2)
            out.append("внутри рабочей полосы наибольший K_стU %s, %s против %s" % (
                "практически как у патча" if abs(km - kb) <= KEEP["k_same"] + 1e-9 else
                "ниже, чем у патча" if km < kb else "выше, чем у патча", fc(km, 2), fc(kb, 2)))
    return out


def _verdict_empty(st, text, rows, what, why):
    return dict(status=st, text=text, rows=rows, marks={}, delta={}, what=what, why=why, cost=[], cost_names=[],
                tone="", status_text=VERDICT_WORDS.get(st, st), improved=[], better=[], better_short=[], kept=[],
                worse=[], worse_only=[], kept_short=[], worse_short=[], sens=[], sens_short=[], keep=[],
                text_full=text)


def verdict(kind, mp, base, f0, band=None, tol=None, tol_nom=None):
    """Одно правило вывода о свойстве МП для паспорта, сводного и наглядного листов. Смысл набора: МП показывает своё
    свойство, а остальные характеристики патча сохраняются. Поэтому вывод состоит из трёх частей, все из данных:
    что улучшено (само свойство), что сохранено и что стало хуже, чем у патча без МП (keep_rows, пороги KEEP), плюс
    чувствительность к допускам (tol_sens), если отклонения посчитаны.
    Возвращает {status: «есть» | «слабо» | «нет» | «нет расчёта» | "", text (свойство числами), rows[] (строки таблиц,
    о которых говорит вывод), marks{строка: good | same | cost | bad}, delta{}, what (что показывает МП по расчёту),
    why (причина коротко), improved[], kept[], worse[] (фразы), kept_short[], worse_short[], sens[], keep[] (все
    строки сравнения), cost[] (то же, что worse, старое имя), cost_names[] (чем заплачено при нарушении требования),
    tone good | mixed | weak | bad (окраска вывода), status_text, text_full (свойство, сохранено, хуже)}."""
    V = VERDICT
    f0s = fc(f0, 2)
    band = list(band or BAND)
    what = KIND_WHAT.get(kind, KIND_WHAT["other"])
    prop, extra, delta, why, tx, st = [], [], {}, "", "", ""
    keep_pre = None
    detail = []
    if kind == "wide":
        # свойство: широкая полоса согласования. Строки свойства (жирные в таблицах): полоса K_стU ≤ 1,4, полоса
        # K_стU ≤ 2 и наибольший K_стU в рабочей полосе. Они берутся из тех же сравнений, что у остальных МП
        # (keep_rows), поэтому отметки и числа одни. Совместная полоса и полоса КЭ остаются в общих строках.
        k1, k2s, k14, k20 = fc(K_THR[0], 1), fc(K_THR[1], 0), "band_1.4", "band_%s" % fc(K_THR[1], 1).replace(",", ".")
        prop_ids = ("K_band_1.4", "K_band_2.0", "K_max_band")
        allr = keep_rows(kind, mp, base, f0, band)
        byid = {r["id"]: r for r in allr}
        A, B = mp["K"].get(k14) or {}, base["K"].get(k14) or {}
        k_m, k_b = A.get("mhz"), B.get("mhz")
        k2_m, k2_b = _mhz(mp, "K", k20), _mhz(base, "K", k20)
        ke_m, ke_b = _mhz(mp, "KE", "band_axis_0.7"), _mhz(base, "KE", "band_axis_0.7")
        jm, jb = (mp.get("joint") or {}).get("mhz"), (base.get("joint") or {}).get("mhz")
        covers = k_m is not None and A.get("overlap_mhz", 0) >= A.get("band_mhz", 1)   # K_стU ≤ 1,4 во всей рабочей полосе
        thr = max(KEEP["bw_same"][0], KEEP["bw_same"][1] * k_b) if k_b else 0.0
        dk = (k_m or 0) - (k_b or 0)
        if not covers:
            st = "нет"
        elif k_b is None or dk >= thr - 1e-9:
            st = "есть"
        else:
            st = "слабо" if dk > V["wide_mhz"] else "нет"
        thr_txt = "%d МГц (большее из %d МГц и %d %% полосы патча)" % (
            math.ceil(thr - 1e-9), KEEP["bw_same"][0], round(100 * KEEP["bw_same"][1]))
        # текст свойства: строки свойства, которые не хуже, чем у патча; строки свойства, которые стали хуже, называются
        # в части «хуже, чем у патча» наравне с остальными
        txs, worse_prop = [], []
        for rid in prop_ids:
            r = byid.get(rid)
            if not r:
                continue
            r["prop"] = True
            prop.append(r)
            if rid == "K_band_1.4" or r["mark"] in ("good", "same"):
                # коротко, одной фразой: края полос стоят в строках таблиц, здесь ширина с МП против патча
                wa, wb = {"K_band_1.4": (k_m, k_b), "K_band_2.0": (k2_m, k2_b)}.get(rid, (None, None))
                if None not in (wa, wb) and (rid != "K_band_1.4" or covers):
                    nm_ = "полоса K_стU ≤ %s" % (k1 if rid == "K_band_1.4" else k2s)
                    txs.append("%s %s (%d против %d МГц%s)" % (
                        nm_, ("шире на %d МГц" % (wa - wb)) if wa > wb else ("уже на %d МГц" % (wb - wa)) if wa < wb
                        else "той же ширины", wa, wb, " у патча" if not txs else ""))
                elif rid == "K_max_band":
                    txs.append(r["short"])
                else:
                    txs.append(r["say"])
            else:
                worse_prop.append(r)
        tx = ", ".join(txs)
        detail = wide_detail(mp, base, band, tol, tol_nom)
        keep_pre = [r for r in allr if r["id"] not in prop_ids] + worse_prop
        how = ("полосы %s ≤ %s с МП нет" % ("K_стU", k1)) if k_m is None else \
            ("%d МГц, у патча её нет" % k_m) if k_b is None else \
            ("шире в %s раза" % fc(float(k_m) / k_b, 1)) if (k_b > 0 and float(k_m) / k_b >= 1.5) else \
            ("шире на %d МГц" % dk) if dk > 0 else ("уже на %d МГц" % -dk) if dk < 0 else "той же ширины"
        ke_ok = all(byid.get(rid, {}).get("mark") not in ("cost", "bad") for rid in ("KE_axis_f0", "KE_band_axis_0.7",
                                                                                  "joint"))
        w2 = byid.get("K_band_2.0", {}).get("mark") == "good"
        w_yes = "расширяет полосу согласования антенны (полосу частот, в которой K_стU ≤ %s%s)" % (
            k1, (" и K_стU ≤ %s" % k2s) if w2 else "")
        if ke_ok and (mp.get("KE") or {}).get("band_axis_0.7", {}).get("mhz") is not None:
            w_yes += ", круговая поляризация патча на оси при этом сохраняется"
        what = {"есть": w_yes, "слабо": "немного расширяет полосу согласования антенны (полосу частот, в которой "
                "K_стU ≤ %s)" % k1}.get(st, "по расчёту полосу согласования антенны не расширяет")
        if not covers:
            why = "K_стU ≤ %s не во всей рабочей полосе" % k1
        else:
            why = {"есть": "полоса K_стU ≤ %s %s%s" % (k1, how, (" (%d против %d МГц у патча)" % (k_m, k_b))
                                                       if k_b is not None else ""),
                   "слабо": "полоса K_стU ≤ %s %s, это меньше порога %s" % (k1, how, thr_txt)}.get(
                       st, "полоса K_стU ≤ %s не шире, чем у патча" % k1)
        delta = dict(K_band=dk, K_band_thr=round(thr, 2), K_band2=(k2_m or 0) - (k2_b or 0),
                     K_ratio=(round(float(k_m) / k_b, 3) if k_m and k_b else None),
                     joint=(jm or 0) - (jb or 0), KE_band=(ke_m or 0) - (ke_b or 0),
                     KE_ratio=(round(float(ke_m) / ke_b, 3) if ke_m and ke_b else None),
                     joint_ratio=(round(float(jm) / jb, 3) if jm and jb else None),
                     K_max=round(mp["K"]["max_band"]["K"], 4))
    elif kind == "gain":
        a, b = at(mp, "G", "GR_at", f0), at(base, "G", "GR_at", f0)
        if a is None or b is None:
            return _verdict_empty("нет расчёта", "нет КУ на %s ГГц" % f0s, ["GR_f0"], what, "нет расчёта КУ")
        dg = a - b
        st = "есть" if dg >= V["gain_db"][0] else "слабо" if dg >= V["gain_db"][1] else "нет"
        # значения и разность с двумя знаками, разность из округлённых значений (сходится с напечатанным)
        a2, b2 = round(a, 2), round(b, 2)
        tx = "КУ правой КП в зените на %s ГГц %s против %s дБи без МП (%s дБ)" % (
            f0s, fc(a2, 2), fc(b2, 2), fsign(a2 - b2, 2))
        prop.append(_row("GR_f0", "good" if dg >= V["gain_db"][1] else "bad" if dg <= -V["gain_db"][1] else "same",
                         tx, "КУ правой КП %s дБ" % fsign(a2 - b2, 2), prop=True))
        da, db = at(mp, "G", "DR_at", f0), at(base, "G", "DR_at", f0)
        if da is not None and db is not None:
            da2, db2 = round(da, 2), round(db, 2)
            t2 = "КНД %s против %s дБи (%s дБ)" % (fc(da2, 2), fc(db2, 2), fsign(da2 - db2, 2))
            tx += ", " + t2
            prop.append(_row("DR_f0", "good" if da - db >= V["gain_db"][1] else "bad" if da - db <= -V["gain_db"][1]
                             else "same", t2, prop=True))
        wm = [((mp.get("DN") or {}).get("hpbw_R") or {}).get(fk(f0), {}) or {},
              ((base.get("DN") or {}).get("hpbw_R") or {}).get(fk(f0), {}) or {}]
        ws = [[(w_.get(p) or {}).get("w") for p in ("0", "90")] for w_ in wm]
        if all(v is not None for v in ws[0] + ws[1]):
            dw = (sum(ws[0]) - sum(ws[1])) / 2.0
            t3 = "ширина луча %s° против %s° (среднее по φ = 0° и 90°)" % (fc(sum(ws[0]) / 2.0, 0),
                                                                          fc(sum(ws[1]) / 2.0, 0))
            tx += ", " + t3
            prop.append(_row("hpbw_f0", "good" if dw <= -V["hpbw_deg"] else "bad" if dw >= V["hpbw_deg"] else "same",
                             t3, prop=True))
        else:
            prop.append(_row("hpbw_f0", "", "", prop=True))
        wsum = [[((((c_.get("DN") or {}).get("hpbw_S") or {}).get(fk(f0)) or {}).get(p) or {}).get("w")
                 for p in ("0", "90")] for c_ in (mp, base)]
        if all(v is not None for v in wsum[0] + wsum[1]):       # луч суммы правой и левой КП: тот же порог
            dws = (sum(wsum[0]) - sum(wsum[1])) / 2.0
            prop.append(_row("hpbw_S", "good" if dws <= -V["hpbw_deg"] else "bad" if dws >= V["hpbw_deg"] else "same",
                             "", prop=True))
        why = {"есть": "КУ выше не меньше чем на %s дБ" % fc(V["gain_db"][0], 0),
               "слабо": "КУ выше меньше чем на %s дБ" % fc(V["gain_db"][0], 0)}.get(st, "КУ не вырос")
        delta = dict(GR=round(dg, 4))
    elif kind == "tune":
        gm, gb = mp["K"]["global_min"], base["K"]["global_min"]
        df = 1000 * (gm["f"] - gb["f"])
        st = "есть" if abs(df) >= V["tune_mhz"][0] else "слабо" if abs(df) >= V["tune_mhz"][1] else "нет"
        tx = "наименьший K_стU %s на %s МГц против %s на %s МГц без МП (сдвиг %s МГц)" % (
            fc(gm["K"], 2), fmhz(gm["f"]), fc(gb["K"], 2), fmhz(gb["f"]), sgn_int(df))
        if gm.get("edge"):
            tx += ", минимум на краю расчёта"
        out = _verdict_empty(st, tx, ["K_minima", "K_band_1.4"], what, "сдвиг %s МГц" % sgn_int(df))
        out.update(marks={"K_minima": "good" if abs(df) >= V["tune_mhz"][1] else "same"},
                   delta=dict(f_min_mhz=round(df, 1)), tone=_tone(st, []), status_text=_status_text(st, []),
                   improved=[tx])
        return out
    elif kind == "pol":
        e = at(mp, "KE", "axis_at", f0)
        if e is None:
            return _verdict_empty("нет расчёта", "нет КЭ на %s ГГц" % f0s, ["KE_axis_f0"], what, "нет расчёта КЭ")
        lin, sl = V["pol_lin"]
        st = "есть" if (abs(e) <= lin or e <= V["pol_left"]) else "слабо" if (abs(e) <= sl or e < 0) else "нет"
        eb = at(base, "KE", "axis_at", f0)
        rng = (mp.get("KE") or {}).get("axis_range_band") or [e, e]
        amax = max(abs(rng[0]), abs(rng[1]))
        # само значение КЭ (без знака «+», который читается как прирост), рядом значение без МП
        tx = "КЭ на оси на %s ГГц %s%s, в рабочей полосе от %s до %s, поляризация %s" % (
            f0s, fc(e, 2), (" (без МП %s)" % fc(eb, 2)) if eb is not None else "", fc(rng[0], 2), fc(rng[1], 2),
            pol_words(e))
        prop.append(_row("KE_axis_f0", "good" if st == "есть" else "same" if st == "слабо" else "bad", tx,
                         "КЭ на оси %s против %s" % (fc(e, 2), fc(eb, 2) if eb is not None else "н/д"), prop=True))
        prop.append(_row("tau_f0", "", "", prop=True))
        if st == "есть" and abs(e) <= lin and amax > KEEP["pol_ideal"] + 1e-9:
            ar = 20 * math.log10(1.0 / amax)
            extra.append(_row("KE_abs_band", "cost" if amax <= lin + 1e-9 else "bad",
                              "поляризация не идеально линейная, |КЭ| на оси в рабочей полосе до %s вместо 0 (осевое "
                              "отношение эллипса не меньше %s дБ)" % (fc(amax, 2), fc(math.floor(ar + 1e-9), 0)),
                              "|КЭ| до %s вместо идеального 0" % fc(amax, 2), "чистоты линейной поляризации"))
        elif st == "есть" and abs(e) <= lin:
            # строка «|КЭ| на оси в рабочей полосе» таблиц: это само свойство, окрашивается как улучшение (текст о
            # диапазоне КЭ в рабочей полосе уже есть в описании свойства)
            prop.append(_row("KE_abs_band", "good", "", prop=True))
        why = pol_words(e)
        delta = dict(KE=e, KE_abs_max=round(amax, 4))
    else:
        return _verdict_empty("", "", [], what, "")
    keep = (keep_rows(kind, mp, base, f0, band) if keep_pre is None else keep_pre) + extra
    sens = tol_sens(kind, mp, tol, tol_nom, f0)
    sens_short = tol_sens(kind, mp, tol, tol_nom, f0, short=True)
    marks = {r["id"]: r["mark"] for r in prop + keep if r["mark"]}
    improved = [r["say"] for r in prop if r["mark"] == "good" and r["say"]]
    said = [r for r in keep if not r.get("silent")]                     # строки с текстом (silent: только окраска)
    worse_rows = [r for r in keep if r["mark"] in ("cost", "bad")]
    # перечни «лучше», «сохранено», «хуже» полные (паспорт) и короткие (сводный лист, таблица методических указаний)
    # строятся из одних строк: в коротком перечне те же пункты, что в полном, только формулировка короче
    better, better_short = [r["say"] for r in said if r["mark"] == "good"], [r["short"] for r in said
                                                                            if r["mark"] == "good"]
    kept, kept_short = [r["say"] for r in said if r["mark"] == "same"], [r["short"] for r in said
                                                                        if r["mark"] == "same"]
    worse = [r["say"] for r in worse_rows] + sens
    worse_short = [r["short"] for r in worse_rows]
    names = []
    for r in worse_rows:
        if r["mark"] == "bad" and r["name"] and r["name"] not in names:
            names.append(r["name"])
    pid = [r["id"] for r in prop]
    rows = pid + [r["id"] for r in worse_rows if r["id"] not in pid]
    stx_tab = stx_rest = None
    if st == "есть":
        tone = "mixed" if names else "good"
        if names:
            stx = "выражено ценой " + join_and(names)
        else:
            nw = len(worse_rows)
            if worse_rows and kept:
                mid = ", остальные характеристики патча сохранены, кроме %s"
                var = (plural(nw, ("названной ниже", "названных ниже", "названных ниже")),
                       plural(nw, ("отмеченной в таблице жёлтым", "отмеченных в таблице жёлтым",
                                   "отмеченных в таблице жёлтым")))
            elif worse_rows:                     # сохранённых без изменения характеристик нет: так и сказано
                mid = (", требование K_стU ≤ %s в рабочей полосе выполнено, %s (%%s)" % (
                    fc(KEEP["k_req"], 1), "одна характеристика хуже, чем у патча" if nw == 1 else
                    "часть характеристик хуже, чем у патча"))
                var = ("названа ниже" if nw == 1 else "названы ниже",
                       "отмечена в таблице жёлтым" if nw == 1 else "отмечены в таблице жёлтым")
            else:
                mid, var = ", остальные характеристики патча сохранены%s", ("", "")
            tail = ((", есть чувствительность к допускам" if worse_rows else
                     ", но есть чувствительность к допускам") if sens else "")
            stx = "выражено" + mid % var[0] + tail
            stx_tab = "выражено" + mid % var[1] + tail
            # для ячейки наглядного листа: сначала свойство («Свойство выражено: ...»), затем это (без «выражено, »)
            stx_rest = (mid % var[1] + tail)[2:]
    else:
        tone = {"слабо": "weak", "нет": "bad"}.get(st, "")
        stx = VERDICT_WORDS.get(st, st)
        if names and st == "слабо":
            stx += " ценой " + join_and(names)
    if names and st != "нет":
        why += ", ценой " + join_and(names)
    full = tx[:1].upper() + tx[1:] + "."
    for head_, lst in (("Попутно лучше, чем у патча", better), ("Сохранено", kept),
                       ("Хуже, чем у патча", [r["say"] for r in worse_rows]), ("Чувствительность к допускам", sens)):
        if lst:
            full += " %s: %s." % (head_, _join_sent(lst))
    return dict(status=st, text=tx, rows=rows, marks=marks, delta=delta, what=what, why=why, cost=worse,
                cost_names=names, tone=tone, status_text=stx, status_table=stx_tab or stx, status_rest=stx_rest,
                improved=improved, better=better, detail=detail,
                better_short=better_short, kept=kept, worse=worse, worse_only=[r["say"] for r in worse_rows],
                kept_short=kept_short, worse_short=worse_short, sens=sens, sens_short=sens_short,
                keep=[dict(id=r["id"], mark=r["mark"], say=r["say"], short=r["short"])
                      for r in prop + [x for x in keep if not any(x is p_ for p_ in prop)]],
                text_full=full)


def tol_chars(t, e, win):
    if t.get("run") is None:
        return dict(label=t.get("label") or "", missing=True)
    rr = t["run"]
    c = run_chars(rr, e["ref"], e["f0"], e["band"], win)
    E = c["KE"] or {}
    return dict(label=t.get("label") or tol_label(rr, e["run"]), missing=False, mesh=rr.mesh_name(),
                K_band_14=(c["K"].get("band_1.4") or {}).get("mhz"),
                K_band_14_text=(c["K"].get("band_1.4") or {}).get("text"),
                K_band_14_seg=_seg(c["K"].get("band_1.4") or {}),
                K_band_20=(c["K"].get("band_2.0") or {}).get("mhz"),
                K_minima=[dict(f=m["f"], K=m["K"]) for m in c["K"].get("minima") or []],
                K_hump=c["K"].get("hump"),
                joint=(c.get("joint") or {}).get("mhz"), joint_text=(c.get("joint") or {}).get("text"),
                joint_seg=_seg(c.get("joint") or {}), KE_cone_abs_at=E.get("cone_abs_at"),
                KE_axis_range=E.get("axis_range_band"),
                date=c["calc"]["date"], K_max=c["K"]["max_band"], KE_axis_at=E.get("axis_at"),
                KE_band_axis=(E.get("band_axis_0.7") or {}).get("mhz"),
                KE_band_axis_text=(E.get("band_axis_0.7") or {}).get("text"),
                KE_cone_min=E.get("cone_min_band"), KE_max=E.get("axis_max"),
                GR_f0=at(c, "G", "GR_at", e["f0"]))


def curves(run):
    xg, yg = run.G_R_series()
    xd, yd = run.D_R_series()
    xt, yt = run.G_tot_series()
    xe, ye = run.eff_series()
    ff = sorted(set(np.round(np.r_[xg, xd, xt, xe], 4).tolist()))
    return dict(f=run.f, K=run.K, fa=run.fa, ke_axis=run.ke_axis, ke_cone=run.ke_cone,
                ke_cone_abs=run.ke_cone_abs, ff=ff,
                GR=[series_at(xg, yg, q) for q in ff], DR=[series_at(xd, yd, q) for q in ff],
                Gtot=[series_at(xt, yt, q) for q in ff], eff=[series_at(xe, ye, q) for q in ff])


def _round(o, nd=4):
    if isinstance(o, dict):
        return {str(k): _round(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return [_round(v, nd) for v in o.tolist()]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        v = float(o)
        return round(v, nd) if math.isfinite(v) else None
    if isinstance(o, Path):
        return str(o)
    return o


def _fstat(p):
    try:
        s = Path(p).stat()
        return "%s:%d:%d" % (Path(p).name, s.st_size, s.st_mtime_ns)
    except OSError:
        return "%s:-" % Path(p).name


def fingerprint(kit):
    h = hashlib.sha1()
    h.update(Path(kit["path"]).read_bytes())
    runs = [kit["base"]] + [e["run"] for e in kit["items"]] + [t["run"] for e in kit["items"] for t in e["tol"]
                                                                 if t.get("run") is not None] + \
        [e["tol_nom"] for e in kit["items"] if e.get("tol_nom") is not None]
    for r in runs:
        h.update(("%s|%s|%s|%s" % (r.tag, _fstat(r.dir / "data.npz"), _fstat(r.dir / "metrics.json"),
                                   _fstat(r.cuts_path) if r.cuts_path else "-")).encode("utf-8"))
    for p in (Path(__file__), META / "mslib.py", META / "ms_gerber.py", HERE / "pkg_eskd.py"):
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()


PATCH_MODEL = "номинальный вариант патча 40,1 мм, вариант изготовленного образца не установлен"
PATCH_MEAS_CSV = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Патчи"
                      r"\Патч_КП_правая_срезанные_углы_воздух_2платы_FR4_2.4-2.5ГГц_2.45ГГц"
                      r"\05_Изготовленный_образец\K_стU_измерение_оцифровка.csv")   # пакет патча, только чтение
PATCH_MEAS_DATE = "23.11.2026"
PATCH_MEAS_FALLBACK = dict(          # итог измерения из паспорта патча (разд. 7), если файла оцифровки нет
    at={"2.4": 1.13, "2.45": 1.18, "2.5": 1.19}, max_band=dict(K=1.24, f=2.476), band14=(2.368, 2.606),
    minima=[dict(f=2.410, K=1.11), dict(f=2.539, K=1.03)], rng=(2.329, 2.664))


def patch_measured(ref=REF_DEF, f0=None, band=BAND, path=None):
    """Измеренный K_стU изготовленного образца патча без МП (оцифровка экрана анализатора из пакета патча): опорные
    значения для опыта 1. Считается теми же правилами, что расчёт (band_rule, minima_full). Файл только читается.
    -> {source csv | passport, date, range [f1, f2] ГГц, K{at, max_band, band_1.4, minima}, note}."""
    f0 = F0 if f0 is None else f0
    p = Path(path) if path else PATCH_MEAS_CSV
    out = dict(date=PATCH_MEAS_DATE, note="кривая оцифрована с фото экрана анализатора, точность около 0,01")
    try:
        ff, kk = [], []
        for ln in p.read_text(encoding="utf-8-sig").splitlines()[1:]:
            a = ln.strip().split(";")
            if len(a) >= 2:
                ff.append(float(a[0].replace(",", ".")))
                kk.append(float(a[1].replace(",", ".")))
        x, y = np.array(ff), np.array(kk)
        if len(x) < 10:
            raise ValueError("мало точек")
        km, kf_ = max_in_band(x, y, band)
        mins = []
        for f, k in minima_full(x, y, prom=0.01):      # у оцифровки дно минимума плоское (шаг 0,001): середина дна
            i = int(np.argmin(np.abs(x - f)))
            j = i
            while j + 1 < len(y) and abs(y[j + 1] - y[i]) < 1e-9:
                j += 1
            if k <= MIN_SHOW_K:
                mins.append((float(x[i + (j - i) // 2]), k))
        up2 = lambda v: math.floor(float(v) * 100 + 0.5 + 1e-9) / 100.0      # noqa: E731  как в паспорте патча
        K = dict(at={fk(q): up2(np.interp(q, x, y)) for q in ref}, max_band=dict(K=up2(km), f=kf_),
                 minima=[dict(f=f, K=up2(k), where=where(f, band)) for f, k in mins])
        K["band_1.4"] = band_rule(x, y, "<=", K_THR[0], f0, band, pct=True)
        out.update(source="csv", range=[float(x[0]), float(x[-1])], K=K, file=str(p))
    except Exception as ex:                    # пакет патча недоступен: итог измерения из его паспорта
        fb = PATCH_MEAS_FALLBACK
        lo, hi = fb["band14"]
        seg = dict(lo=lo, hi=hi, lo_open=False, hi_open=False)
        K = dict(at=dict(fb["at"]), max_band=dict(fb["max_band"]),
                 minima=[dict(m, where=where(m["f"], band)) for m in fb["minima"]])
        K["band_1.4"] = band_of_segments([seg], "<=", K_THR[0], f0, band, True)
        out.update(source="passport", range=list(fb["rng"]), K=K, file="", error=str(ex))
    return out


def build_chars(kit, fp=None):
    """Словарь характеристик набора (содержимое JSON). Числа округлены до 4 знаков, выводы по округлённым числам."""
    base = kit["base"]
    win = plot_window(kit)
    runs = [base] + [e["run"] for e in kit["items"]]
    rngs = [r.calc_range() for r in runs]
    calc = [min(a for a, _ in rngs), max(b for _, b in rngs)]            # диапазон, покрывающий все расчёты
    ch = dict(format=FORMAT, date=datetime.date.today().strftime("%d.%m.%Y"), assembly=kit["assembly"],
              patch=kit["patch"], draft=False, errors=[], warnings=[], rules=RULES, calc_range=calc,
              calc_same=all(r_ == rngs[0] for r_ in rngs), window=win)
    ch["base"] = dict(key="без МП", ref_freqs=list(REF_DEF), f0=F0, band=list(BAND),
                      chars=run_chars(base, REF_DEF, F0, BAND, win))
    items, svc = [], {"base": dict(tag=base.tag, dir=str(base.dir), cuts=str(base.cuts_path or ""),
                                   cp_sign=base.sign, notes=base.notes)}
    for e in kit["items"]:
        bi = e["board"]
        ex = e["execution"]
        boards = [board_json(L, L.get("designation", ""), L.get("gerber_dir", "")) for L in bi["layers"]]
        it = dict(key=e["key"], title=e["title"], label=item_label(e), kind=e["kind"], kind_ru=KIND_RU[e["kind"]],
                  what=KIND_WHAT[e["kind"]], designation=e["designation"], execution=ex,
                  assembly_ex=kit["assembly"] + ex, gerber_dir=e["gerber_dir"], color=e["color"],
                  ref_freqs=list(e["ref"]), f0=e["f0"], band=list(e["band"]), board=dict(boards[-1]),
                  boards=boards, two_layer=bool(bi["two"]), n_boards=len(boards), calc_range=e["run"].calc_range(),
                  mount=bi["mount"], mp=run_chars(e["run"], e["ref"], e["f0"], e["band"], win),
                  base=run_chars(base, e["ref"], e["f0"], e["band"], win),
                  tol=[tol_chars(t, e, win) for t in e["tol"]], errors=list(e["errors"]),
                  warnings=list(e["warnings"]))
        it["tol_nom"] = (tol_chars(dict(run=e["tol_nom"], label="номинал"), e, win)
                         if e.get("tol_nom") is not None else None)       # номинал на сетке допусков
        it["meshes"] = same_geom_meshes(e["run"])                         # на каких сетках посчитан номинал
        it["mesh_noms"] = [tol_chars(dict(run=r_, label="номинал"), e, win) for r_ in e.get("mesh_noms") or []]
        if e["kind"] == "pol":
            # ДН в линейном базисе (Людвиг-3) вдоль оси поляризации МП в зените и поперёк, для МП и патча без МП
            for nm, rr in (("mp", e["run"]), ("base", base)):
                hl = {}
                for q in e["ref"]:
                    tau = it["mp"]["pol"]["tau_at"].get(fk(q))
                    d = {}
                    for p0 in (0, 90):
                        b = rr.beam(q, p0, "lin", tau) if tau is not None else None
                        d[str(p0)] = None if b is None else dict(w=b["w"], left=b["left"], right=b["right"],
                                                                 lvl=b["lvl"], peak_th=b["peak_th"], full=b["full"])
                    hl[fk(q)] = dict(tau=tau, cuts=d)
                it[nm]["DN"]["hpbw_lin"] = hl
        items.append(it)
        svc[e["key"]] = dict(tag=e["run"].tag, dir=str(e["run"].dir), cuts=str(e["run"].cuts_path or ""),
                             cp_sign=e["run"].sign, notes=e["run"].notes,
                             tol=[dict(tag=t["tag"], label=t.get("label")) for t in e["tol"]],
                             tol_nom=(e["tol_nom"].tag if e.get("tol_nom") is not None else None),
                             mesh_noms=[r_.tag for r_ in e.get("mesh_noms") or []])
    ch["items"] = items
    ch["dn_full"] = all(c["DN"]["full"] for c in [ch["base"]["chars"]] + [it["mp"] for it in items])
    ch["curves"] = dict([("base", curves(base))] + [(e["key"], curves(e["run"])) for e in kit["items"]])
    pm = patch_measured(REF_DEF, F0, BAND)
    pm_svc = dict(file=pm.pop("file", ""), source=pm["source"], error=pm.pop("error", ""))
    ch["patch_meas"] = pm
    ch["patch_model"] = PATCH_MODEL
    ch["service"] = dict(kit=kit["path"], cuts_dir=kit["cuts_dir"], fingerprint=fp or fingerprint(kit), runs=svc,
                         patch_meas=pm_svc)
    ch = json.loads(json.dumps(_round(ch), ensure_ascii=False))
    for it in ch["items"]:
        it["verdict"] = verdict(it["kind"], it["mp"], it["base"], it["f0"], it["band"], it.get("tol"),
                                it.get("tol_nom"))
        it["what"] = it["verdict"].get("what") or it["what"]          # что показывает МП по расчёту, не по замыслу
    ch["errors"] = ["%s: %s" % (it["key"], x) for it in ch["items"] for x in it["errors"]]
    ch["warnings"] = ["%s: %s" % (it["key"], x) for it in ch["items"] for x in it["warnings"]]
    ch["draft"] = bool(ch["errors"])
    return ch


def attach(kit, ch):
    kit["ch"] = ch
    for e, it in zip(kit["items"], ch["items"]):
        e["ch"] = it
    return kit


def prepare(kit_path, chars_path=None):
    """Набор с прогонами и характеристики: из chars_path, если он построен по тем же данным, иначе build_chars().
    Возвращает (kit, ch, источник)."""
    kit = load_kit(kit_path)
    fp = fingerprint(kit)
    ch, src = None, "расчёт в памяти"
    if chars_path and Path(chars_path).exists():
        try:
            c0 = json.loads(Path(chars_path).read_text(encoding="utf-8"))
            if c0.get("format") == FORMAT and (c0.get("service") or {}).get("fingerprint") == fp:
                ch, src = c0, "файл %s" % chars_path
        except (OSError, ValueError):
            pass
    if ch is None:
        ch = build_chars(kit, fp)
    return attach(kit, ch), ch, src


def dumps(obj, step=1):
    """JSON с отступами, списки чисел в одну строку."""
    def enc(o, lvl):
        pad = " " * (step * lvl)
        if isinstance(o, dict):
            if not o:
                return "{}"
            rows = [pad + " " * step + json.dumps(str(k), ensure_ascii=False) + ": " + enc(v, lvl + 1)
                    for k, v in o.items()]
            return "{\n" + ",\n".join(rows) + "\n" + pad + "}"
        if isinstance(o, list):
            if all(not isinstance(v, (dict, list)) for v in o):
                return "[" + ", ".join(json.dumps(v, ensure_ascii=False) for v in o) + "]"
            rows = [pad + " " * step + enc(v, lvl + 1) for v in o]
            return "[\n" + ",\n".join(rows) + "\n" + pad + "]"
        return json.dumps(o, ensure_ascii=False)
    return enc(obj, 0) + "\n"


def write_chars(ch, path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(dumps(ch), encoding="utf-8")
    return p


MESH_WORD = {"иная": "нестандартная"}


def join_and(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " и " + xs[-1]


def mesh_groups(ch):
    """Сетки расчётов набора: [(сетка, [«без МП», «МП-1», ...])] в порядке первого появления."""
    ch = ch.get("ch", ch)
    out = []
    for who, m in [("без МП", ch["base"]["chars"]["calc"]["mesh"])] + [(it["key"], it["mp"]["calc"]["mesh"])
                                                                      for it in ch["items"]]:
        g = next((g for g in out if g[0] == m), None)
        if g is None:
            out.append((m, [who]))
        else:
            g[1].append(who)
    return out


def mesh_text(ch, word=True):
    """Сетка по расчётам: «сверхмелкая сетка у всех расчётов» или «сетка без МП и у МП-3 грубая, у МП-1 и МП-2
    мелкая» (word=False: без слова «сетка»)."""
    g = mesh_groups(ch)
    if len(g) == 1:
        return ("%s сетка у всех расчётов" if word else "%s у всех расчётов") % MESH_WORD.get(g[0][0], g[0][0])
    parts = []
    for m, who in g:
        a = ["без МП"] if "без МП" in who else []
        b = [w for w in who if w != "без МП"]
        parts.append("%s %s" % (" и ".join(a + (["у " + join_and(b)] if b else [])), MESH_WORD.get(m, m)))
    return ("сетка " if word else "") + ", ".join(parts)


def mesh_caveat(ch):
    """Оговорка, если у МП сетка не та, что у патча без МП (иначе пустая строка)."""
    ch = ch.get("ch", ch)
    bm = ch["base"]["chars"]["calc"]["mesh"]
    diff = [it["key"] for it in ch["items"] if it["mp"]["calc"]["mesh"] != bm]
    if not diff:
        return ""
    return ("У %s сетка не та, что у патча без МП, поэтому различия с патчем без МП в несколько МГц по полосам и в "
            "сотые доли по K_стU и КЭ могут быть от сетки, а не от МП" % join_and(diff))


def plot_files(ch):
    """Имена файлов графиков (общие для pkg_plots.py и паспорта). ch: словарь характеристик или kit с kit["ch"]."""
    ch = ch.get("ch", ch)
    files = []
    for it in ch["items"]:
        k = safe_name(it["key"])
        files += [("%s_1_K_стU.png" % k, "%s: K_стU с МП и без МП, минимумы подписаны" % it["key"]),
                  ("%s_2_КЭ.png" % k, "%s: коэффициент эллиптичности на оси и в конусе 45°" % it["key"]),
                  ("%s_3_КУ_КНД.png" % k, "%s: КУ G_R и КНД D_R правой КП в зените" % it["key"]),
                  ("%s_4_ДН.png" % k, "%s: нормированные ДН на %s ГГц, φ = 0° и 90°" % (
                      it["key"], ref_text(it["ref_freqs"])))]
        if it["kind"] == "pol":
            files.append(("%s_5_ДН_линейный_базис.png" % k,
                          "%s: ДН в линейном базисе (вдоль и поперёк плоскости поляризации)" % it["key"]))
    files.append(("Сводный_лист_МП.png", "сводный лист для лабораторной работы: все МП рядом с патчем без МП"))
    return files


# ------------------------------------------------------------------ служебный журнал, запуск
def service_lines(kit, ch, extra=()):
    L = ["Служебный журнал характеристик набора МП, %s" % datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
         "описание набора: %s" % kit["path"], "окно графиков: %s-%s ГГц, ДН полные у всех: %s" % (
             fc(ch["window"][0], 2), fc(ch["window"][1], 2), "да" if ch["dn_full"] else "нет")]
    for key, s in ch["service"]["runs"].items():
        L.append("  %s: прогон %s (%s), ДН %s, знак КП %+d%s" % (
            key, s["tag"], s["dir"], ("cuts.npz " + s["cuts"]) if s["cuts"] else "data.npz (0-90°)", s["cp_sign"],
            ("; " + "; ".join(s["notes"])) if s["notes"] else ""))
        for t in s.get("tol") or []:
            L.append("    допуск: прогон %s%s" % (t["tag"], (" (%s)" % t["label"]) if t["label"] else ""))
        if s.get("tol_nom"):
            L.append("    номинал на сетке допусков: прогон %s" % s["tol_nom"])
    for it in ch["items"]:
        v = it["verdict"]
        L.append("  %s: свойство «%s» %s: %s" % (it["key"], it["kind_ru"], v["status"] or "-", v["text"]))
        for b in it.get("boards") or [it["board"]]:
            L.append("    плата %s%s: %s, %s, ключ %s, метка %s, симметрия 90° %s, до стоек %s мм, папка %s" % (
                b.get("designation") or "-", (" (%s)" % b["name"]) if b.get("name") else "", b["text"],
                b.get("text_place", ""), ("есть" if not b["key"].get("shift") else "смещён, ось в (%s; %s)" % (
                    fg(b["key"]["xy"][0]), fg(b["key"]["xy"][1]))) if b["key"]["use"] else "нет", b["mark"] or "нет",
                "да" if b["sym90"] else "нет", fc(b["hole_clear"], 2), b.get("gerber_dir") or "-"))
        m = it["mount"]
        L.append("    крепление: %s; %s, пакет %s мм, %s" % (m["spacer_short"], m["screw_short"], fc(m["stack"], 2),
                                                          m.get("engage_text") or "-"))
        for nm, c in (("с МП", it["mp"]), ("без МП", it["base"])):
            hid = (c.get("K") or {}).get("minima_hidden") or []
            if hid:
                L.append("    минимумы K_стU %s не выводятся (больше %s): %s" % (nm, fc(MIN_SHOW_K, 0), ", ".join(
                    "%s на %s МГц" % (fc(h["K"], 2), fmhz(h["f"])) for h in hid)))
    for w in ch["warnings"]:
        L.append("ПРЕДУПРЕЖДЕНИЕ %s" % w)
    for x in ch["errors"]:
        L.append("ОШИБКА СБОРКИ %s" % x)
    L += list(extra)
    return L


def write_log(path, lines):
    if not path:
        return
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n\n")


def parse_args(argv, n_pos=2):
    pos, opt = [], {"--log": None, "--chars": None, "--draft": False}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("--log", "--chars"):
            if i + 1 >= len(argv):
                raise SystemExit("после %s нужен путь" % a)
            opt[a] = argv[i + 1]
            i += 2
            continue
        if a == "--draft":
            opt[a] = True
        elif a.startswith("--"):
            raise SystemExit("неизвестный ключ %s" % a)
        else:
            pos.append(a)
        i += 1
    if len(pos) < n_pos:
        return None, opt
    return pos, opt


def main(argv):
    pos, opt = parse_args(argv)
    if pos is None:
        print(__doc__)
        return 2
    try:
        kit, ch, _ = prepare(pos[0])
    except Exception as ex:                      # noqa: BLE001
        print("ОШИБКА: %s: %s" % (type(ex).__name__, ex))
        write_log(opt["--log"], ["pkg_mpdata: ОШИБКА %s: %s" % (type(ex).__name__, ex)])
        return 2
    lines = service_lines(kit, ch)
    for w in ch["warnings"]:
        print("предупреждение %s" % w)
    for x in ch["errors"]:
        print("ОШИБКА СБОРКИ %s" % x)
    if ch["errors"] and not opt["--draft"]:
        print("JSON не записан: ошибки сборки (для просмотра пробного набора ключ --draft)")
        write_log(opt["--log"], ["pkg_mpdata: JSON не записан"] + lines)
        return 2
    p = write_chars(ch, pos[1])
    print("ok: %s (%d МП%s)" % (p, len(ch["items"]), ", пробный выпуск с ошибками" if ch["errors"] else ""))
    write_log(opt["--log"], ["pkg_mpdata: записан %s" % p] + lines)
    return 2 if ch["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
