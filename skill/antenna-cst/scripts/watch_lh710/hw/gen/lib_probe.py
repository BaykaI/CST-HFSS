# -*- coding: utf-8 -*-
"""Проверка наличия символов и посадочных мест в библиотеках KiCad и печать выводов символов.
Запуск: python -I lib_probe.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from sexp import find, lib, pins, unq  # noqa: E402

FP = 'C:/Program Files/KiCad/10.0/share/kicad/footprints'

SYMS = [
    ('Regulator_Linear', ['XC6206PxxxMR', 'XC6206P332MR', 'XC6206P302MR']),
    ('Battery_Management', ['MCP73831-2-OT', 'MCP73831-2-MC']),
    ('Sensor_Motion', ['LIS3DH', 'LIS2DH', 'LIS2DH12', 'LIS2DE12']),
    ('Sensor_Touch', ['TTP223-BA6', 'TTP223']),
    ('Transistor_FET', ['AO3400A', 'AO3401A', 'BSS138']),
    ('Device', ['Crystal_GND24_Small', 'Crystal_Small', 'Antenna_Chip', 'D_Schottky_Small', 'L_Small', 'Q_NMOS_GSD']),
    ('Connector_Generic', ['Conn_01x12', 'Conn_01x06', 'Conn_01x02']),
    ('Connector', ['TestPoint']),
]
for libname, names in SYMS:
    try:
        have = {unq(s[1]) for s in find(lib(libname), 'symbol')}
    except FileNotFoundError:
        print(libname, 'НЕТ БИБЛИОТЕКИ')
        continue
    for n in names:
        if n in have:
            ps = sorted(pins(libname, n), key=lambda p: (len(p['num']), p['num']))
            print('%s:%s  ' % (libname, n) + ', '.join('%s=%s' % (p['num'], p['name']) for p in ps))
        else:
            near = sorted(h for h in have if n[:5].lower() in h.lower())[:8]
            print('%s:%s  НЕТ; похожие: %s' % (libname, n, near))

FPS = [
    'Package_DFN_QFN/QFN-40-1EP_5x5mm_P0.4mm_EP3.6x3.6mm', 'Crystal/Crystal_SMD_2016-4Pin_2.0x1.6mm',
    'Crystal/Crystal_SMD_3215-2Pin_3.2x1.5mm', 'Package_TO_SOT_SMD/SOT-23', 'Package_TO_SOT_SMD/SOT-23-5',
    'Package_TO_SOT_SMD/SOT-23-6', 'Diode_SMD/D_SOD-323', 'Package_LGA/LGA-16_3x3mm_P0.5mm_LayoutBorder3x5y',
    'Package_LGA/LGA-12_2x2mm_P0.5mm', 'RF_Antenna/Johanson_2450AT18x100', 'Inductor_SMD/L_0603_1608Metric',
    'Inductor_SMD/L_0402_1005Metric', 'Capacitor_SMD/C_0402_1005Metric', 'Capacitor_SMD/C_0603_1608Metric',
    'Resistor_SMD/R_0402_1005Metric', 'Resistor_SMD/R_0603_1608Metric', 'TestPoint/TestPoint_Pad_D1.0mm',
    'TestPoint/TestPoint_Pad_1.5x1.5mm', 'TestPoint/TestPoint_Pad_2.0x2.0mm',
]
for f in FPS:
    d, n = f.split('/')
    p = '%s/%s.pretty/%s.kicad_mod' % (FP, d, n)
    if os.path.exists(p):
        print('посадка есть:', f)
    else:
        folder = '%s/%s.pretty' % (FP, d)
        near = sorted(x[:-10] for x in os.listdir(folder) if n[:9].lower() in x.lower())[:8] if os.path.isdir(folder) else []
        print('ПОСАДКИ НЕТ:', f, '| похожие:', near)
