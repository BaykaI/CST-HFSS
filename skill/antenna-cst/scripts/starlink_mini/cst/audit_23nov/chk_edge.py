# -*- coding: utf-8 -*-
"""Влияние потери верхних краёв полос (12,700 и 14,500 ГГц) из-за сравнения f <= 12.7 с числом 12.700000000000001."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post, match
EPS = 1e-6
def row(tag, net):
    o, m = post.analyze(tag, net=net)
    f = o["f"]
    rx0, tx0 = (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)
    rx1, tx1 = (f >= 10.7 - EPS) & (f <= 12.7 + EPS), (f >= 14.0 - EPS) & (f <= 14.5 + EPS)
    kR, kL = post.vs(o["eR"]), post.vs(o["eL"])
    print("%-13s K приём: как в коде %.4f, с краем 12,700 %.4f | K передача: как в коде %.4f, с краем 14,500 %.4f | КЭ приём %.4f -> %.4f, передача %.4f -> %.4f" % (
        tag, kR[rx0].max(), kR[rx1].max(), kL[tx0].max(), kL[tx1].max(),
        o["KE_R"][rx0].min(), o["KE_R"][rx1].min(), o["KE_L"][tx0].min(), o["KE_L"][tx1].min()))
for best, tags in ((r"C:\WORK\starlink_mini\cst\results\best4.json", ["o8_056", "s4_t55_p090", "s4_t55_p000", "s4_t45_p090", "s4_t45_p000"]),
                   (r"C:\WORK\starlink_mini\cst\results\best3.json", ["o7_040", "s3_t55_p090", "s3_t55_p000", "s3_t55_p030"])):
    js = json.load(open(best, encoding="utf-8"))
    net = [tuple(x) for x in js["net"]]
    print("цепь", [(round(a, 2), round(b, 2)) for a, b in net])
    for t in tags:
        row(t, net)
    print("  без цепи:")
    for t in tags[:2]:
        row(t, None)
