# -*- coding: utf-8 -*-
"""Monte-Carlo: допуски изготовления и температура для финальной конфигурации ФАР.

Модель ошибок (множитель к волне на входе излучателя n):
  стат.:  (1 + δA_n) · exp(j δφ_n),  δA ~ N(0, σA дБ), δφ ~ N(0, σφ) - изготовление тракта (ответвители, ФВ,
          переходы); после калибровки фаза выбирается фазовращателем (остаток σφ_cal), амплитуда остаётся
          (аттенюаторы не используются - noatt) либо подстраивается ими (trim, остаток σA_cal);
  темп.:  фаза, набранная ФВ, масштабируется как Mr(T): adv_n -> adv_n (1 + ε + ε_n), ε = α ΔT (общий),
          ε_n ~ N(0, σε) - разброс ТКМ стержней.
Показатели: УБЛ Σ, потеря усиления, смещение луча; медиана и 90-й процентиль по N испытаниям.
  mc.py [N]"""
import math
import os
import sys

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
NMC = int(sys.argv[1]) if len(sys.argv) > 1 else 200
sys.argv = [sys.argv[0], "cpl4", "noatt", "ttd", "tbits=4", "dline=1", "comp=ideal", "hyb=4"]
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm

BEAMS = ((0, 0), (30, 0), (30, 90), (30, 45))
rng = np.random.default_rng(1)

# номинальные состояния и возбуждения
NOM = {}
for b in BEAMS:
    m, ma, uu, vv, t = sm.steer(*b)
    adv = [np.array([float(sm._advF[k](mi)) for mi in m]) for k in range(3)]   # набранная ФВ фаза, рад
    aA = [sm.network(m, ma, sm.Q["sum"], k)[0] for k in range(3)]
    NOM[b] = (aA, adv)


def patt(aA, k):
    return sm.gain(aA) if k == 1 else sm.af_pattern(aA, k)


def metrics(aA, k, g0):
    G = patt(aA, k)
    g, s, tpk, ppk = sm.sll(G)
    return s, g - g0, tpk, ppk


G0 = {(b, k): sm.sll(patt(NOM[b][0][k], k))[0] for b in BEAMS for k in range(3)}
REF = {(b, k): sm.sll(patt(NOM[b][0][k], k))[1:] for b in BEAMS for k in range(3)}


def trial(sA=0.0, sphi=0.0, eps=0.0, seps=0.0, n=NMC):
    """-> для каждого луча и частоты: (УБЛ медиана, 90%, ΔG медиана, 10%, смещение луча 90%)."""
    out = {}
    for b in BEAMS:
        aA0, adv = NOM[b]
        for k in range(3):
            S, DG, DP = [], [], []
            for _ in range(n if (sA or sphi or seps) else 1):
                dA = 10 ** (rng.normal(0, sA, 64) / 20)
                dp = np.radians(rng.normal(0, sphi, 64))
                en = eps + rng.normal(0, seps, 64)
                w = dA * np.exp(1j * (dp + sm.ADV_SIGN * en * adv[k]))
                s, dg, tpk, ppk = metrics(aA0[k] * w, k, G0[(b, k)])
                S.append(s)
                DG.append(dg)
                u0 = math.sin(math.radians(REF[(b, k)][1])) * np.array(
                    [math.cos(math.radians(REF[(b, k)][2])), math.sin(math.radians(REF[(b, k)][2]))])
                u1 = math.sin(math.radians(tpk)) * np.array([math.cos(math.radians(ppk)), math.sin(math.radians(ppk))])
                DP.append(math.degrees(np.linalg.norm(u1 - u0)))
            out[(b, k)] = (np.median(S), np.percentile(S, 90), np.median(DG), np.percentile(DG, 10), np.percentile(DP, 90))
    return out


def report(title, **kw):
    r = trial(**kw)
    worst90 = max(v[1] for v in r.values())
    wb = max(r, key=lambda q: r[q][1])
    print("%-44s УБЛ худш. 90%%: %6.1f дБ (луч %s, %.2f ГГц) | медиана худш. %6.1f | ΔG 10%% %5.2f дБ | смещ. 90%% %.2f°" % (
        title, worst90, wb[0], sm.FR[wb[1]], max(v[0] for v in r.values()),
        min(v[3] for v in r.values()), max(v[4] for v in r.values())), flush=True)
    return r


if __name__ == "__main__":
    print("N = %d испытаний; номинал: УБЛ худш. %.1f дБ" % (NMC, max(REF[q][0] for q in REF)), flush=True)
    print("--- изготовление, без калибровки / с калибровкой фазы")
    for sA, sp in ((0.3, 3), (0.5, 5), (0.5, 10), (0.7, 15), (1.0, 20)):
        report("σA %.1f дБ, σφ %2d°" % (sA, sp), sA=sA, sphi=sp)
    print("--- после калибровки: фаза - остаток σφ 2°, амплитуда без подстройки")
    for sA in (0.3, 0.5, 0.7, 1.0):
        report("σA %.1f дБ, σφ 2° (калибр.)" % sA, sA=sA, sphi=2)
    print("--- температура: общий уход Mr (ε = αΔT), без компенсации")
    for e in (-0.12, -0.06, -0.03, 0.03, 0.06, 0.12):
        report("ε = %+.0f%%" % (100 * e), eps=e)
    print("--- разброс ТКМ стержней σε (при общем ε = -6%, и после термокомпенсации ε = 0)")
    for se in (0.01, 0.02):
        report("ε -6%%, σε %.0f%%" % (100 * se), eps=-0.06, seps=se)
        report("ε 0 (компенс.), σε %.0f%%" % (100 * se), eps=0.0, seps=se)
