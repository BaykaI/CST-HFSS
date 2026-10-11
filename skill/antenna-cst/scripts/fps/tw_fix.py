p = r"C:\WORK\fps\rfeedgeom.py"
lines = open(p, encoding="utf-8").read().split("\n")
block = [
    "        txt = \"\\n\".join('.%s \"%.4f\", \"%.4f\"' % (\"Point\" if i == 0 else \"LineTo\", u, v) for i, (u, v) in enumerate(pts))",
    "        self.vba.append('WCS.ActivateWCS \"local\"\\nWCS.SetNormal 0, 0, 1\\nWCS.SetOrigin %.4f, %.4f, %.4f\\n'",
    "                        'WCS.SetUVector 1, 0, 0\\nWith Polygon\\n.Reset\\n.Name \"p%s\"\\n.Curve \"c%s\"\\n%s\\n.Create\\nEnd With\\n'",
    "                        'With ExtrudeCurve\\n.Reset\\n.Name \"%s\"\\n.Component \"%s\"\\n.Material \"%s\"\\n.Thickness \"%.4f\"\\n'",
    "                        '.Twistangle \"%.4f\"\\n.Taperangle \"0.0\"\\n.DeleteProfile \"True\"\\n.Curve \"c%s:p%s\"\\n.Create\\nEnd With\\n'",
    "                        'WCS.ActivateWCS \"global\"' % (X, Y, z1 + L * s_[k], nm, nm, txt, nm, self.comp, MAT, L / n,",
    "                                                      cum[k + 1] - cum[k], nm, nm))",
]
lines = lines[:114] + block + lines[145:]
open(p, "w", encoding="utf-8").write("\n".join(lines))
print("ok")
