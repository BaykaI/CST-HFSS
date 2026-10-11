# -*- coding: utf-8 -*-
"""ОШИБКА 1: моя формула добротности упрощена.

Я считал Q = (f/2R)*|dX/df|, игнорируя изменение активной части. Но R в полосе
меняется с 19 до 42 Ом - производная dR/df совсем не мала. Правильная формула
(Yaghjian-Best): Q = (f/2R)*sqrt( (dR/df)^2 + (dX/df + |X|/f)^2 ).
"""
import math
from pathlib import Path
from cst.results import ProjectFile
Z0 = 50.0
def data(proj):
    return ProjectFile(str(proj), allow_interactive=True).get_3d()\
             .get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
def Zf(d, f):
    c = min(d, key=lambda t: abs(t[0]-f)); S = complex(c[1])
    return c[0], Z0*(1+S)/(1-S)
def q_simple(d, f0, span=0.06):
    f1,Z1 = Zf(d,f0*(1-span)); f2,Z2 = Zf(d,f0*(1+span)); fc,Zc = Zf(d,f0)
    dX = (Z2.imag-Z1.imag)/((f2-f1)*1e9)
    return (fc*1e9/(2*Zc.real))*abs(dX)
def q_proper(d, f0, span=0.06):
    f1,Z1 = Zf(d,f0*(1-span)); f2,Z2 = Zf(d,f0*(1+span)); fc,Zc = Zf(d,f0)
    df = (f2-f1)*1e9; w = fc*1e9
    dR = (Z2.real-Z1.real)/df; dX = (Z2.imag-Z1.imag)/df
    return (w/(2*Zc.real))*math.sqrt(dR**2 + (dX + abs(Zc.imag)/w)**2)
print("%-22s %8s %8s %10s" % ("проект", "Q упрощ", "Q точн", "полоса %"))
for n, p in (("трап узкий", r"C:\WORK\antenna_check\cst_run\trap.cst"),
             ("трап широкий", r"C:\WORK\antenna_check\cst_run\trapw.cst")):
    if not Path(p).exists(): continue
    try:
        d = data(p)
        qs, qp = q_simple(d, 0.890), q_proper(d, 0.890)
        print("%-22s %8.1f %8.1f %10.1f" % (n, qs, qp, 100*(2-1)/(qp*math.sqrt(2))))
    except Exception as e:
        print("%-22s ошибка: %s" % (n, str(e)[:50]))
