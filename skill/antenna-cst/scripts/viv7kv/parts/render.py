# -*- coding: utf-8 -*-
"""Рендер STL-деталей (VTK, без окна): технический стиль - мягкий свет + рёбра. Возвращает картинку и проектор
мировых точек в пиксели (для стрелок и подписей в matplotlib)."""
from pathlib import Path

import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

D = Path(__file__).parent
STL = D / "stl"
COL = dict(metal=(0.78, 0.80, 0.84), brass=(0.88, 0.71, 0.36), copper=(0.83, 0.50, 0.30),
           body=(0.96, 0.94, 0.86), lid=(0.84, 0.91, 0.97), kant=(0.99, 0.80, 0.52), jacket=(0.13, 0.13, 0.14),
           braid=(0.76, 0.73, 0.66), ferrite=(0.26, 0.26, 0.28), screw=(0.97, 0.97, 0.94), pe=(0.94, 0.94, 0.92),
           hl=(0.95, 0.30, 0.25), film=(0.55, 0.85, 0.55), chip=(0.80, 0.70, 0.52))
_cache = {}


def _poly(name):
    if name not in _cache:
        r = vtk.vtkSTLReader()
        r.SetFileName(str(STL / (name + ".stl")))
        r.Update()
        n = vtk.vtkPolyDataNormals()
        n.SetInputConnection(r.GetOutputPort())
        n.SetFeatureAngle(35)
        n.SplittingOn()
        n.Update()
        _cache[name] = n.GetOutput()
    return _cache[name]


def render(items, view=(0.55, -0.35, 0.76), up=(0, 1, 0), size=(1200, 900), zoom=1.0, focus=None, edges=True,
           parallel=True, bg=(1, 1, 1), ss=2):
    """items: [(stl_name, color_key | (r,g,b), opacity)] ; view - направление ОТ центра К камере."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(*bg)
    for it in items:
        name, col = it[0], it[1]
        op = it[2] if len(it) > 2 else 1.0
        off = it[3] if len(it) > 3 else (0, 0, 0)
        c = COL[col] if isinstance(col, str) else col
        pd = _poly(name)
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(pd)
        a = vtk.vtkActor()
        a.SetMapper(m)
        a.SetPosition(*off)
        pr = a.GetProperty()
        pr.SetColor(*c)
        pr.SetOpacity(op)
        pr.SetAmbient(0.25)
        pr.SetDiffuse(0.75)
        pr.SetSpecular(0.35 if col in ("metal", "brass", "copper", "braid") else 0.12)
        pr.SetSpecularPower(25)
        ren.AddActor(a)
        if edges and op > 0.5:
            fe = vtk.vtkFeatureEdges()
            fe.SetInputData(pd)
            fe.BoundaryEdgesOn()
            fe.FeatureEdgesOn()
            fe.SetFeatureAngle(40)
            fe.ManifoldEdgesOff()
            fe.NonManifoldEdgesOff()
            fe.ColoringOff()
            em = vtk.vtkPolyDataMapper()
            em.SetInputConnection(fe.GetOutputPort())
            em.SetResolveCoincidentTopologyToPolygonOffset()
            ea = vtk.vtkActor()
            ea.SetMapper(em)
            ea.SetPosition(*off)
            ea.GetProperty().SetColor(0.18, 0.18, 0.22)
            ea.GetProperty().SetLineWidth(1.1 * ss)
            ea.GetProperty().SetOpacity(0.85)
            ren.AddActor(ea)
    lk = vtk.vtkLightKit()
    lk.SetKeyLightIntensity(0.95)
    lk.AddLightsToRenderer(ren)
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.AddRenderer(ren)
    W, H = size[0] * ss, size[1] * ss
    rw.SetSize(W, H)
    cam = ren.GetActiveCamera()
    if parallel:
        cam.ParallelProjectionOn()
    ren.ResetCamera()
    fp = np.array(cam.GetFocalPoint()) if focus is None else np.array(focus, float)
    dist = cam.GetDistance()
    v = np.array(view, float)
    v /= np.linalg.norm(v)
    cam.SetFocalPoint(*fp)
    cam.SetPosition(*(fp + v * dist * 3))
    cam.SetViewUp(*up)
    ren.ResetCamera()
    if focus is not None:
        cam.SetFocalPoint(*fp)
        cam.SetPosition(*(fp + v * cam.GetDistance()))
    ren.ResetCameraClippingRange()
    cam.Zoom(zoom)
    ren.ResetCameraClippingRange()
    rw.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(rw)
    w2i.ReadFrontBufferOff()
    w2i.Update()
    img = vtk_to_numpy(w2i.GetOutput().GetPointData().GetScalars()).reshape(H, W, -1)[::-1, :, :3]
    from PIL import Image
    im = Image.fromarray(np.ascontiguousarray(img)).resize(size, Image.LANCZOS)
    M = cam.GetCompositeProjectionTransformMatrix(W / H, -1, 1)
    Mn = np.array([[M.GetElement(i, j) for j in range(4)] for i in range(4)])

    def proj(p):
        v = Mn @ np.array([float(p[0]), float(p[1]), float(p[2]), 1.0])
        v = v[:3] / v[3]
        return (v[0] + 1) / 2 * W / ss, (1 - (v[1] + 1) / 2) * H / ss

    out = np.array(im)
    rw.Finalize()
    return out, proj
