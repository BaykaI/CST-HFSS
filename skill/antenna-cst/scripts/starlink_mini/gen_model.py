# -*- coding: utf-8 -*-
"""
Starlink Mini: geometry of the phased array antenna stack (reconstruction).

Sources of numbers
  * outer size 298.5 x 259 x 38.5 mm  : Starlink Mini spec sheet
  * pitch 12.3 mm, triangular lattice : SpaceX patent US12218434B2 / US11489252B2
  * lower patch D6.8, upper patch D7.5: same patents
  * antenna spacer 1.35 mm, radome spacer 2.5 mm, honeycomb walls 1.5 mm : same patents
  * dielectric spacer eps 2.4 (thickness not given, 0.8 mm assumed here)
  * 12-layer PCB, L1 = ground with two orthogonal slots, L2 = feed lines + 90 deg hybrid,
    L5 = cavity bottom, chips (beamformers, FEM) on the bottom side : same patents
  * radome thickness, PCB thickness, slot sizes, chip placement : ASSUMED (not public)

z = 0 is the top copper (L1) of the main PCB, +z looks at the sky.
Run:  python gen_model.py      ->  starlink_mini_array.step, starlink_mini_array.glb, lattice.csv
"""
import math, os, csv, time
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------- parameters (mm) ----------------
P        = 12.3                 # element pitch, triangular lattice
DY       = P * math.sqrt(3) / 2 # row spacing
NROW_HALF = 10                  # rows k = -10..10  -> 21 rows
XMAX     = 135.3                # max |x| of an element centre

OUT_X, OUT_Y, R_CORNER = 298.5, 259.0, 16.0   # outer body
HC_X, HC_Y = 290.0, 238.0                      # honeycomb / film sheets

T_PCB   = 1.6     # 12-layer board (assumed)
T_CU    = 0.035
T_DIEL  = 0.8     # dielectric spacer eps 2.4 (assumed thickness)
T_FILM  = 0.05    # mylar film under each patch layer
T_ASP   = 1.35    # antenna spacer (honeycomb) incl. adhesive
T_RSP   = 2.5     # radome spacer (honeycomb) incl. adhesive
T_RAD   = 1.5     # radome (assumed)
WALL    = 1.5     # honeycomb wall
D_LOW, D_UP = 6.8, 7.5

SLOT_L, SLOT_W = 5.0, 0.5       # two orthogonal coupling slots (schematic)

# z levels
z_gnd   = 0.0
z_diel  = z_gnd + T_CU
z_film1 = z_diel + T_DIEL
z_p1    = z_film1 + T_FILM            # lower patches sit here
z_asp   = z_p1
z_film2 = z_asp + T_ASP
z_p2    = z_film2 + T_FILM            # upper patches sit here
z_rsp   = z_p2
z_rad   = z_rsp + T_RSP
z_top   = z_rad + T_RAD


def lattice():
    pts = []
    for k in range(-NROW_HALF, NROW_HALF + 1):
        y = k * DY
        off = 0.0 if k % 2 == 0 else P / 2
        i_lo = math.ceil((-XMAX - off) / P)
        i_hi = math.floor((XMAX - off) / P)
        for i in range(i_lo, i_hi + 1):
            pts.append((round(i * P + off, 4), round(y, 4), k))
    return pts


def plate(w, h, t, z0, r=0.0):
    wp = cq.Workplane("XY").workplane(offset=z0)
    s = wp.rect(w, h).extrude(t)
    if r > 0:
        s = s.edges("|Z").fillet(r)
    return s


def honeycomb_fast(pts, z0, t):
    """Plate with one hexagonal cell per element (flats facing +-x, i.e. the Voronoi
    cell of the triangular lattice). Outer rect + inner wires -> holes on extrude."""
    hexd = (P - WALL) / math.cos(math.radians(30))
    r = hexd / 2
    sk = cq.Workplane("XY").workplane(offset=z0).rect(HC_X, HC_Y)
    for (x, y) in pts:
        verts = [(x + r * math.cos(math.radians(30 + 60 * j)),
                  y + r * math.sin(math.radians(30 + 60 * j))) for j in range(6)]
        sk = sk.polyline(verts).close()
    return sk.extrude(t)


def discs(pts, d, z0, t):
    return cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2).extrude(t)


def ground_with_slots(pts):
    g = plate(HC_X, HC_Y, T_CU, z_gnd)
    sk = cq.Workplane("XY").workplane(offset=z_gnd - 0.01)
    # slot A: long along x, below centre;  slot B: long along y, above it  ("T" layout)
    a = [(x, y - 2.0) for (x, y) in pts]
    b = [(x, y + 0.9) for (x, y) in pts]
    ca = sk.pushPoints(a).rect(SLOT_L, SLOT_W).extrude(T_CU + 0.02)
    cb = sk.pushPoints(b).rect(SLOT_W, SLOT_L - 1.2).extrude(T_CU + 0.02)
    return g.cut(ca).cut(cb)


def chips(pts_k):
    """Bottom side of the PCB. Placement is illustrative, not from a teardown."""
    zb = -T_PCB
    fem_pts = []
    rows = {}
    for (x, y, k) in pts_k:
        rows.setdefault(k, []).append((x, y))
    for k, row in rows.items():
        row.sort()
        for j in range(0, len(row) - 1, 2):
            (x1, y1), (x2, y2) = row[j], row[j + 1]
            fem_pts.append(((x1 + x2) / 2, y1))
    fem = (cq.Workplane("XY").workplane(offset=zb - 0.8)
           .pushPoints(fem_pts).rect(2.6, 2.6).extrude(0.8))
    dbf_pts = [(-68.0, 0.0), (68.0, 0.0)]
    dbf = (cq.Workplane("XY").workplane(offset=zb - 1.2)
           .pushPoints(dbf_pts).rect(13, 13).extrude(1.2))
    soc = cq.Workplane("XY").workplane(offset=zb - 1.4).center(0, -62).rect(15, 15).extrude(1.4)
    ram = cq.Workplane("XY").workplane(offset=zb - 1.0).center(20, -62).rect(10, 14).extrude(1.0)
    return fem, dbf, soc, ram, len(fem_pts)


def main():
    t0 = time.time()
    pk = lattice()
    pts = [(x, y) for (x, y, _) in pk]
    print(f"elements: {len(pts)}   pitch {P} mm, row step {DY:.3f} mm")
    with open(os.path.join(OUT, "lattice.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["n", "x_mm", "y_mm", "row"])
        for n, (x, y, k) in enumerate(pk):
            w.writerow([n, x, y, k])

    C = cq.Color
    assy = cq.Assembly(name="starlink_mini_array")

    radome = plate(OUT_X, OUT_Y, T_RAD, z_rad, R_CORNER)
    assy.add(radome, name="radome", color=C(0.93, 0.93, 0.92, 0.35))
    print("radome", round(time.time() - t0, 1))

    assy.add(honeycomb_fast(pts, z_rsp, T_RSP), name="radome_spacer_honeycomb", color=C(0.97, 0.97, 0.95, 1))
    print("honeycomb 1", round(time.time() - t0, 1))
    assy.add(plate(HC_X, HC_Y, T_FILM, z_film2), name="upper_patch_film", color=C(0.85, 0.9, 0.95, 0.4))
    assy.add(discs(pts, D_UP, z_p2, 0.018), name="upper_patches_D7.5", color=C(0.85, 0.55, 0.25, 1))
    assy.add(honeycomb_fast(pts, z_asp, T_ASP), name="antenna_spacer_honeycomb", color=C(0.97, 0.97, 0.95, 1))
    print("honeycomb 2", round(time.time() - t0, 1))
    assy.add(plate(HC_X, HC_Y, T_FILM, z_film1), name="lower_patch_film", color=C(0.85, 0.9, 0.95, 0.4))
    assy.add(discs(pts, D_LOW, z_p1, 0.018), name="lower_patches_D6.8", color=C(0.85, 0.55, 0.25, 1))
    assy.add(plate(HC_X, HC_Y, T_DIEL, z_diel), name="dielectric_spacer_eps2.4", color=C(0.12, 0.12, 0.13, 1))
    assy.add(ground_with_slots(pts), name="L1_ground_with_slots", color=C(0.80, 0.50, 0.20, 1))
    print("slots", round(time.time() - t0, 1))
    assy.add(plate(HC_X, HC_Y, T_PCB, -T_PCB), name="pcb_12_layers", color=C(0.10, 0.35, 0.20, 1))

    fem, dbf, soc, ram, nfem = chips(pk)
    assy.add(fem, name=f"FEM_x{nfem}", color=C(0.15, 0.15, 0.15, 1))
    assy.add(dbf, name="beamformer_x2", color=C(0.25, 0.25, 0.28, 1))
    assy.add(soc, name="SoC", color=C(0.3, 0.3, 0.32, 1))
    assy.add(ram, name="RAM", color=C(0.2, 0.2, 0.22, 1))
    print(f"chips: FEM {nfem}", round(time.time() - t0, 1))

    z_hs = -T_PCB - 1.6
    hs = plate(HC_X - 4, HC_Y - 4, 2.0, z_hs - 2.0, 6)
    assy.add(hs, name="heat_spreader_Al", color=C(0.72, 0.74, 0.77, 1))

    z_back = z_top - 38.5
    back = plate(OUT_X, OUT_Y, (z_hs - 2.0) - z_back, z_back, R_CORNER)
    back = back.faces(">Z").shell(-2.0)
    assy.add(back, name="back_cover", color=C(0.95, 0.95, 0.95, 1))

    step = os.path.join(OUT, "starlink_mini_array.step")
    assy.save(step)
    print("STEP saved", round(time.time() - t0, 1))
    try:
        assy.save(os.path.join(OUT, "starlink_mini_array.glb"))
        print("GLB saved", round(time.time() - t0, 1))
    except Exception as e:
        print("GLB failed:", e)
    print(f"stack: L1 {z_gnd}  diel {z_diel:.3f}  patch1 {z_p1:.3f}  patch2 {z_p2:.3f}  "
          f"radome {z_rad:.3f}..{z_top:.3f}  back {z_back:.2f}")


if __name__ == "__main__":
    main()
