# -*- coding: utf-8 -*-
"""Запись для pkg\\trim_sources.json (тег пакета итога на стойках) по образцу записи прежнего финалиста: путь к json
доли годных, номинал, таблица электростатики C_j(r_jr) и параметры порядка подрезки. Числа только из файлов расчёта:
fs_etch.json (электростатика итога: выемки 1 x 0,1 и 1 x 0,2 на кольце под подрезку), mc_fs.json (notch_fd: действие
трёх выемок 1 x 0,2 по расчётам частотным решателем платы под подрезку до и после подрезки).
Сам pkg\\trim_sources.json здесь не меняется (его правит пакетный трек), запись кладётся рядом:
  python -B fs_trim_entry.py [ТЕГ_ПАКЕТА]   -> fs_trim_sources_entry.json (по умолчанию FS_c3_fd)"""
import json
import sys
from pathlib import Path

OUT = Path(r"C:\WORK\cube_ant\fdretune")


def main(tag="FS_c3_fd"):
    E = json.load(open(OUT / "fs_etch.json", encoding="utf-8"))
    R = json.load(open(OUT / "mc_fs.json", encoding="utf-8"))
    n = R.get("notch_fd") or {}
    c1 = -100 * E["cut"]["0.1"]["per_notch"]          # выемка 1 x 0,1, электростатика, % ёмкости перемычки
    c2 = -100 * E["cut"]["0.2"]["per_notch"]          # выемка 1 x 0,2
    fd = -100 * n["per_notch_axis"] if n.get("per_notch_axis") is not None else None
    proc = dict(notch_l=1.0, notch_d=0.1, notch_d_max=0.2, order=[0, 90, 270, 45, 315, 135, 225, 180],
                c_notch_pct=round(c1, 1), c_deep_pct=round(c2 - c1, 1), c_cut_estat_pct=round(c2, 1),
                c_cut_fd_pct=round(fd, 1) if fd is not None else None, meas_ghz=[1.6, 2.0],
                source="электростатика итога на покупных стойках при меди 18 мкм (C:\\WORK\\cube_ant\\fdretune\\"
                       "fs_etch.json) и расчёты частотным решателем платы под подрезку до и после трёх выемок 1 x 0,2 "
                       "(C:\\WORK\\cube_ant\\fdretune\\mc_fs.json, notch_fd)")
    entry = {tag: {"yield": str(OUT / "mc_fs.json"), "yield_nom": R.get("nom", tag),
                   "estat": str(OUT / "fs_tab_18.json"), "proc": proc}}
    info = dict(notch_fd=n, estat_cut=E["cut"], note="порядок мест выемок (order) и диапазон измерения (meas_ghz) как у "
                "прежнего финалиста, кольца на тех же местах (+-7; 0)")
    (OUT / "fs_trim_sources_entry.json").write_text(json.dumps(dict(entry=entry, info=info), ensure_ascii=False,
                                                               indent=1), encoding="utf-8")
    print(json.dumps(entry, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
