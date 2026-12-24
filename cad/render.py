#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Draw docs/img/<name>.png from the models.   python3 cad/render.py [names...]"""
import math, os, sys
import vtk
from vtk.util.numpy_support import numpy_to_vtk
import numpy as np
from build import ALL, ROOT
VIEW = {"circulator": (-35, 18), "oven": (-32, 22), "pizza": (-32, 22), "knives": (10, 60), "pans": (-15, 32), "dutch": (-30, 24), "skillet": (-25, 38), "induction": (-20, 42), "fridge": (-28, 14), "mixer": (-32, 16), "bot": (-20, 14), "tools": (0, 55), "table": (-25, 18)}
HIDE = {"case", "case_glass", "cabinet_and_foam", "insulation", "glass_ceramic", "head_shell", "door_frame", "bridge", "liner", "skirt_316", "bowl_6qt", "door"}

FINE = .12
def actor(shape, c, alpha=None):
    v, t = shape.tessellate(.1, FINE); pd = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.array([p.toTuple() for p in v], dtype=np.float32), deep=True))
    ca = vtk.vtkCellArray(); [ca.InsertNextCell(3, tri) for tri in t]; pd.SetPoints(pts); pd.SetPolys(ca)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.SplittingOn(); m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty(); p.SetColor(*c[:3]); p.SetOpacity(alpha if alpha is not None else (c[3] if len(c) > 3 else 1)); p.SetAmbient(.28); p.SetDiffuse(.72); p.SetSpecular(.25); p.SetSpecularPower(25); return a

def shot(parts, view, size, ghost=False):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(30); ren.SetOcclusionRatio(0)
    for k, (s, c) in parts.items():
        if k == "_cavity": continue
        for x in s.vals(): ren.AddActor(actor(x, c, .12 if ghost and k in HIDE else None))
    az, el = map(math.radians, view); cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, 0, 0); cam.SetPosition(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(18); ren.ResetCamera(); cam.Zoom(.98)
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(ren); w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(0); w.SetAlphaBitPlanes(1); w.SetSize(*size); w.AddRenderer(ren)
    ren.UseFXAAOn(); w.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); im = g.GetOutput(); d = im.GetDimensions()
    from vtk.util.numpy_support import vtk_to_numpy
    return vtk_to_numpy(im.GetPointData().GetScalars()).reshape(d[1], d[0], -1)[::-1, :, :3]

if __name__ == "__main__":
    from PIL import Image
    for n in sys.argv[1:] or ALL:
        P = ALL[n](); inside = n in ("circulator", "oven", "pizza", "induction", "fridge", "mixer")
        ims = [shot(P, VIEW[n], (900, 900) if inside else (1300, 900))] + ([shot(P, VIEW[n], (900, 900), True)] if inside else [])
        def crop(im, m=18):
            ys, xs = np.where((im < 250).any(2)); return im[max(0, ys.min()-m):ys.max()+m, max(0, xs.min()-m):xs.max()+m]
        ims = [crop(i) for i in ims]; H = max(i.shape[0] for i in ims)
        ims = [np.pad(i, ((0, H - i.shape[0]), (0, 40), (0, 0)), constant_values=255) for i in ims]
        Image.fromarray(np.hstack(ims).copy()).save(f"{ROOT}/docs/img/{n}.png"); print(n, flush=True)
