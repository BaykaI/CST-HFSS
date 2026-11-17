# -*- coding: utf-8 -*-
"""Отрисовка DXF листов в PNG для проверки (ezdxf drawing + matplotlib)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    doc = ezdxf.readfile(src)
    fig = plt.figure(figsize=(16.5, 11.7))
    ax = fig.add_axes([0, 0, 1, 1])
    Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(doc.modelspace(), finalize=True)
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    print(dst, "экстент X %.0f..%.0f Y %.0f..%.0f" % (x0, x1, y0, y1))
    fig.savefig(dst, dpi=90)
    plt.close(fig)
