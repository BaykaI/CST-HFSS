# -*- coding: utf-8 -*-
"""Chu-Harrington limit: smallest sphere that can hold the required bandwidth."""
import math
c = 299792458.0
def q_min(ka): return 1.0/ka**3 + 1.0/ka
def fbw(Q, S): return (S-1)/(Q*math.sqrt(S))   # полоса по заданному КСВН
def need_ka(fb, S):
    lo, hi = 0.05, 5.0
    for _ in range(200):
        mid=(lo+hi)/2
        if fbw(q_min(mid), S) < fb: lo=mid
        else: hi=mid
    return (lo+hi)/2
print("ТЕОРЕТИЧЕСКИЙ ПРЕДЕЛ (Чу-Харрингтон), КПД 100 %\n")
for f1,f2,name in ((824e6,960e6,"824-960 МГц"),(1710e6,1990e6,"1710-1990 МГц")):
    fc=(f1+f2)/2; fb=(f2-f1)/fc; lam=c/fc
    print("%s   центр %.0f МГц   нужна полоса %.1f %%" % (name, fc/1e6, 100*fb))
    for S in (2.0, 2.5, 3.0):
        ka=need_ka(fb,S); a=ka*lam/(2*math.pi)
        print("    КСВН < %.1f  ->  ka=%.2f,  радиус сферы %.0f мм,  габарит %.0f мм"
              % (S, ka, a*1000, 2*a*1000))
    print()
print("ЧТО У НАС СЕЙЧАС")
lam=c/892e6
print("  пластина 200 мм высотой при lambda=%.0f мм  ->  0.60 lambda" % (lam*1000))
print("  описанная сфера примерно 150 мм радиусом -> ka = %.2f" % (2*math.pi*0.150/lam))
print("\nВЫВОД: до предела очень далеко, конструкцию можно уменьшать в разы")
