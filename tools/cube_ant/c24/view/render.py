# -*- coding: utf-8 -*-
"""Рендер STL сцены через VTK (без окна). python render.py папка_stl out.png az el zoom [focus_z]"""
import sys, vtk
from pathlib import Path
d = Path(sys.argv[1]); out = sys.argv[2]
az, el, zoom = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
fz = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
petg_op = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
COL = {"cube": ((0.78, 0.80, 0.83), 1.0, 0.3), "col": ((0.55, 0.57, 0.60), 1.0, 0.5),
       "petg": ((0.93, 0.93, 0.90), petg_op, 0.2), "fr4": ((0.30, 0.62, 0.30), 1.0, 0.2),
       "cu": ((0.85, 0.50, 0.20), 1.0, 0.7), "pin": ((0.35, 0.35, 0.35), 1.0, 0.6), "nylon": ((0.97, 0.97, 0.95), 1.0, 0.1),
       "bump": ((0.20, 0.20, 0.22), 1.0, 0.3)}
ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); ren.SetBackground2(0.86, 0.90, 0.95); ren.GradientBackgroundOn()
ren.SetUseDepthPeeling(1 if petg_op < 1 else 0); ren.SetMaximumNumberOfPeels(8)
for k, (c, op, spec) in COL.items():
    f = d / (k + ".stl")
    if not f.exists(): continue
    r = vtk.vtkSTLReader(); r.SetFileName(str(f))
    n = vtk.vtkPolyDataNormals(); n.SetInputConnection(r.GetOutputPort()); n.SetFeatureAngle(40); n.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty()
    p.SetColor(*c); p.SetOpacity(op); p.SetSpecular(spec); p.SetSpecularPower(30); p.SetAmbient(0.15); p.SetDiffuse(0.85)
    ren.AddActor(a)
    if k in ("petg", "col", "cube", "fr4"):
        fe = vtk.vtkFeatureEdges(); fe.SetInputConnection(r.GetOutputPort()); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff()
        fe.NonManifoldEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(30)
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.25, 0.25, 0.25); ea.GetProperty().SetLineWidth(1.0)
        ea.GetProperty().SetOpacity(min(1.0, op + 0.3)); ren.AddActor(ea)
cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, 0, fz); cam.SetPosition(0, -1000, fz); cam.SetViewUp(0, 0, 1)
cam.Azimuth(az); cam.Elevation(el); ren.ResetCamera(); cam.SetFocalPoint(0, 0, fz); cam.Zoom(zoom)
ren.ResetCameraClippingRange()
lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(ren)
w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(1400, 1000); w.SetAlphaBitPlanes(1); w.SetMultiSamples(0)
w.Render()
f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
png = vtk.vtkPNGWriter(); png.SetFileName(out); png.SetInputConnection(f.GetOutputPort()); png.Write()
print(out)
