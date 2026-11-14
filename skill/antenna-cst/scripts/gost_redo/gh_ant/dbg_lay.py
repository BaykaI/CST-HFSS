import sys
sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g
orig_place = g._Lay.place
orig_center = g._Lay.center
def place(self, w, h, gap=7.0, step=2.0):
    r = orig_place(self, w, h, gap, step)
    print("place", round(w,1), round(h,1), "->", [tuple(round(x,1) for x in it) for it in self.items], "fixed", [tuple(round(x) for x in f) for f in self.fixed])
    return r
def center(self, gap=7.0, passes=2):
    orig_center(self, gap, passes)
    print("centered", [tuple(round(x,1) for x in it) for it in self.items])
g._Lay.place = place
g._Lay.center = center
A = g.load_ant("arr_2x4_24_ro3006")
G = g.pcb_geometry(A)
I = g._pcb_info(A, G)
print(I["mass"], I["tol"], I["coat"])
import redraw
