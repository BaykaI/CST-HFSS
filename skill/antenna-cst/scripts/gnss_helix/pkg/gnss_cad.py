# -*- coding: utf-8 -*-
"""3D-модели изделия по итоговой модели (runs/final2): каркас под печать с левым винтовым пазом, экран, провод, обтекатель,
сборка. Системный Python 3.12 (CadQuery 2.8): python gnss_cad.py -> C:\\WORK\\gnss_helix\\pkg\\cad\\*.step|*.stl + cad.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\gnss_helix")
import glib  # noqa: E402

OUT = Path(r"C:\WORK\gnss_helix\pkg\cad")
OUT.mkdir(parents=True, exist_ok=True)
P = glib.full(json.load(open(glib.RUNS / "final2" / "params.json", encoding="utf-8")))
R, rw, rf = P["R"], P["rw"], P["rf"]
hl, ha = P["hl"], max(P["ha"], P["hl"])
DLOW, Z1, NT, PITCH = P["dlow"], P["z1"], P["nt"], P["pitch"]
ZEND = Z1 + NT * PITCH
RF_OUT = 50.42 / 2                     # наружный радиус каркаса (замер, фото 6)
TW, HF, TFL, RH = 3.0, P["hf"], P["tfl"], 10.5
RG = 0.65                              # радиус паза (провод ⌀1,25 + зазор)
PH0 = 180.0                            # угол жилы ввода, град (ось x вниз = 0°)
PHS = PH0 - DLOW                       # угол нижнего винта = начало витков
Z_SCREW_B, Z_SCREW_T = 2.5, ZEND       # анкерные винты провода (по фото 7)
R_FSCREW, A_FSCREW = 16.0, (90.0, 210.0, 330.0)   # винты крепления каркаса к экрану (по фото 10, оценка)


def wire_path(n_turn=180):
    """Ось провода: [(x, y, z)] от экрана у жилы до верхнего винта (левая навивка: угол убывает с ростом z)."""
    pts = [(rf * math.cos(math.radians(PH0)), rf * math.sin(math.radians(PH0)), z) for z in np.linspace(0, ha, 4)]
    for r in np.linspace(rf, R, 6)[1:]:
        pts.append((r * math.cos(math.radians(PH0)), r * math.sin(math.radians(PH0)), ha))
    def arc(a0, da, za, zb, n):
        out = []
        for t in np.linspace(0, 1, n)[1:]:
            a = math.radians(a0 + da * t)
            out.append((R * math.cos(a), R * math.sin(a), za + (zb - za) * t))
        return out
    pts += arc(PH0, -DLOW, ha, hl, 20)
    pts += arc(PHS, -360.0, hl, Z1, n_turn)
    pts += arc(PHS - 360.0, -360.0 * NT, Z1, ZEND, int(n_turn * NT))
    return np.array(pts)


def tube_along(pts, r):
    """Трубка радиуса r вдоль ломаной через точки (сплайн), торцы плоские."""
    vs = [cq.Vector(*p) for p in pts]
    path = cq.Wire.assembleEdges([cq.Edge.makeSpline(vs)])
    t0 = (vs[1] - vs[0]).normalized()
    plane = cq.Plane(origin=vs[0], xDir=t0.cross(cq.Vector(0, 0, 1)) if abs(t0.z) < 0.99 else cq.Vector(1, 0, 0), normal=t0)
    return cq.Workplane(plane).circle(r).sweep(cq.Workplane().add(path), transition="round")


def helix_groove():
    """Паз под провод: первый виток (подъём hl -> Z1) и NT витков с шагом PITCH, левая навивка, сечение - круг RG."""
    pts = []
    for t in np.linspace(0, 1, 140):
        a = math.radians(PHS - 360.0 * t)
        pts.append((R * math.cos(a), R * math.sin(a), hl + (Z1 - hl) * t))
    for t in np.linspace(0, 1, int(140 * NT))[1:]:
        a = math.radians(PHS - 360.0 - 360.0 * NT * t)
        pts.append((R * math.cos(a), R * math.sin(a), Z1 + (ZEND - Z1) * t))
    return tube_along(np.array(pts), RG)


def radial_hole(ang, z, d, depth=TW + 2):
    a = math.radians(ang)
    o = cq.Vector((RF_OUT + 1) * math.cos(a), (RF_OUT + 1) * math.sin(a), z)
    n = cq.Vector(-math.cos(a), -math.sin(a), 0)
    return cq.Workplane(cq.Plane(origin=o, xDir=cq.Vector(0, 0, 1), normal=n)).circle(d / 2).extrude(depth + 1)


# --- каркас
former = (cq.Workplane("XY").circle(RF_OUT).circle(RF_OUT - TW).extrude(HF)
          .union(cq.Workplane("XY").circle(RF_OUT - TW + 0.01).circle(RH).extrude(TFL)))
groove = helix_groove()
former = former.cut(groove)
former = former.cut(radial_hole(PHS, Z_SCREW_B, 1.8)).cut(radial_hole(PHS, Z_SCREW_T, 2.2))
for a in A_FSCREW:
    former = former.cut(cq.Workplane("XY").center(R_FSCREW * math.cos(math.radians(a)), R_FSCREW * math.sin(math.radians(a)))
                        .circle(1.7).extrude(TFL + 1))
# --- экран
plate = cq.Workplane("XY").circle(P["gR"]).extrude(-P["tp"])
xf, yf = rf * math.cos(math.radians(PH0)), rf * math.sin(math.radians(PH0))
plate = plate.cut(cq.Workplane("XY").workplane(offset=-P["tp"] - 1).center(xf, yf).circle(3.5).extrude(P["tp"] + 2))
for dx, dy in ((9.15, 9.15), (-9.15, 9.15), (9.15, -9.15), (-9.15, -9.15)):          # фланец розетки N 25,4×25,4, отв. 18,3
    plate = plate.cut(cq.Workplane("XY").workplane(offset=-P["tp"] - 1).center(xf + dx, yf + dy).circle(1.25).extrude(P["tp"] - 1))
for a in A_FSCREW:
    plate = plate.cut(cq.Workplane("XY").workplane(offset=-3).center(R_FSCREW * math.cos(math.radians(a)),
                                                                     R_FSCREW * math.sin(math.radians(a))).circle(1.25).extrude(3.5))
# --- провод
wpts = wire_path()
wire = tube_along(wpts, rw)
L_wire = float(np.sum(np.linalg.norm(np.diff(wpts, axis=0), axis=1)))
# --- обтекатель
prof = glib.radome_profile(P)
dome = (cq.Workplane("XZ").polyline([(a, b) for a, b in prof]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
flange = cq.Workplane("XY").circle(P["gR"]).circle(P["Rb"] - 0.5 * P["tr"]).extrude(P["tfr"])
radome = dome.union(flange)

parts = dict(former=former, plate=plate, wire=wire, radome=radome)
names = dict(former="Каркас", plate="Экран", wire="Провод_спираль", radome="Обтекатель")
info = dict(L_wire=L_wire, PHS=PHS, PH0=PH0, ZEND=ZEND, Z1=Z1, hl=hl, ha=ha, RG=RG, TW=TW, HF=HF, TFL=TFL, RH=RH,
            RF_OUT=RF_OUT, R_FSCREW=R_FSCREW, A_FSCREW=list(A_FSCREW), Z_SCREW_B=Z_SCREW_B, Z_SCREW_T=Z_SCREW_T, vol={})
for k, w in parts.items():
    sol = w.val()
    info["vol"][k] = float(sol.Volume())
    cq.exporters.export(w, str(OUT / ("%s.step" % k)))
    if k in ("former", "radome"):
        cq.exporters.export(w, str(OUT / ("%s.stl" % k)), tolerance=0.02, angularTolerance=0.1)
asm = cq.Assembly(name="antenna")
cols = dict(former=cq.Color(0.95, 0.93, 0.85), plate=cq.Color(0.75, 0.77, 0.8), wire=cq.Color(0.85, 0.45, 0.2),
            radome=cq.Color(0.9, 0.93, 1.0, 0.4))
for k, w in parts.items():
    asm.add(w, name=k, color=cols[k])
asm.save(str(OUT / "assembly.step"))
np.savetxt(OUT / "wire_path.csv", wpts, fmt="%.3f", delimiter=";", header="x;y;z, мм (ось провода)", comments="")
(OUT / "cad.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: round(v, 1) for k, v in info["vol"].items()}), "провод %.1f мм" % L_wire)
