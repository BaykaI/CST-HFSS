# -*- coding: utf-8 -*-
import math
from pathlib import Path
print("СКОЛЬКО ДАЁТ РАССОГЛАСОВАНИЕ КАК ФИЛЬТР")
print(" КСВН   |Г|     отражено   ПРОШЛО   ослабление")
for k in (1.5,2,2.4,3,4,5,7,10,15,20,50):
    g=(k-1)/(k+1); thru=1-g*g
    print(" %5.1f  %.3f     %4.0f%%      %4.0f%%     %5.2f дБ" % (k, g, 100*g*g, 100*thru, -10*math.log10(thru)))
print("\nДЛЯ СРАВНЕНИЯ: полосовой SAW-фильтр даёт 40-60 дБ, LC-звено 20-30 дБ\n")
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
d=load(r"C:\WORK\antenna_check\cst_run\plate_sweep\S_H200_S11.txt")
print("ЧТО ИМЕЕМ СЕЙЧАС, вне полос:")
for f in (1.0,1.1,1.2,1.282,1.35,1.45,1.6):
    c=min(d,key=lambda r:abs(r[0]-f)); k=v(c[1]); g=(k-1)/(k+1)
    print("   %4.0f МГц: КСВН %5.2f -> помеха ослаблена на %.2f дБ" % (c[0]*1000,k,-10*math.log10(1-g*g)))
print("\nЕСЛИ БЫ ПОЛОСА БЫЛА СПЛОШНОЙ (КСВН 1.5 между полосами):")
g=(1.5-1)/(1.5+1); print("   ослабление %.2f дБ" % (-10*math.log10(1-g*g)))
print("РАЗНИЦА между 'двумя полосами' и 'сплошной': примерно %.2f дБ" %
      (-10*math.log10(1-((2.39-1)/(2.39+1))**2) + 10*math.log10(1-((1.5-1)/(1.5+1))**2)))
