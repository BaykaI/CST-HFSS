# -*- coding: utf-8 -*-
"""Согласованность цели подбора цепи (|Г| линейного канала) с оценкой (полное e при круговой поляризации)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post, match
for tag, best in (("o8_056", "best4.json"), ("o7_040", "best3.json")):
    net = [tuple(x) for x in json.load(open(os.path.join(r"C:\WORK\starlink_mini\cst\results", best), encoding="utf-8"))["net"]]
    o, _ = post.analyze(tag)
    f = o["f"]; rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    x = [net[0][0], net[0][1], net[1][0], net[1][1]]
    which = "s11" if np.abs(o["s11"]).max() >= np.abs(o["s22"]).max() else "s22"
    for nm in ("s11", "s22"):
        G = o[nm]; zl = 50 * (1 + G) / (1 - G)
        gi = np.abs(match.gin(x, f, zl, 2))
        print("%s канал %s%s: K по gin: приём %.4f, передача %.4f" % (tag, nm, " (выбран для подбора)" if nm == which else "", post.vs(gi)[rx].max(), post.vs(gi)[tx].max()))
    on, _ = post.analyze(tag, net=net)
    print("   полное при КП с цепью: приём R %.4f, передача L %.4f; приём L %.4f, передача R %.4f" % (
        post.vs(on["eR"])[rx].max(), post.vs(on["eL"])[tx].max(), post.vs(on["eL"])[rx].max(), post.vs(on["eR"])[tx].max()))
    print("   связь каналов |s12| макс в полосах: без цепи %.4f, с цепью %.4f; |s11 - s22| макс: без цепи %.4f, с цепью %.4f" % (
        np.abs(o["s12"])[rx | tx].max(), np.abs(on["s12"])[rx | tx].max(), np.abs(o["s11"] - o["s22"])[rx | tx].max(), np.abs(on["s11"] - on["s22"])[rx | tx].max()))
    print("   собственное отражение |свой| макс в полосах с цепью: R приём %.4f, L передача %.4f; утечка: %.4f, %.4f" % (
        np.abs(on["gR"])[rx].max(), np.abs(on["gL"])[tx].max(), np.abs(on["isoR"])[rx].max(), np.abs(on["isoL"])[tx].max()))
