# -*- coding: utf-8 -*-
"""Пробная плата 45 x 39 мм с логотипом — для рендера и проверки DRC. Запуск: python KiCad -I logo_preview.py <выход.kicad_pcb>"""
import os
import sys

import pcbnew
from pcbnew import VECTOR2I, FromMM

HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.BOARD()
fp = pcbnew.FootprintLoad(os.path.normpath(os.path.join(HERE, '..', 'eeg.pretty')), 'Logo_Brain_35mm')
assert fp is not None
fp.SetPosition(VECTOR2I(FromMM(22.5), FromMM(19.5)))
b.Add(fp)
r = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECTANGLE)
r.SetStart(VECTOR2I(0, 0)); r.SetEnd(VECTOR2I(FromMM(45), FromMM(39))); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(FromMM(0.1))
b.Add(r)
pcbnew.SaveBoard(sys.argv[1], b)
print('ok')
