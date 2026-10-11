"""VBA generators for the Ku-band latching ferrite phase shifter + dielectric rod radiator.

Coordinates: z = propagation axis, E-field of TE10 along y, broad wall along x.
Channel: rectangular waveguide a x b filled with low-loss dielectric (eps_w),
twin-toroid ferrite phase shifter in the middle, dielectric rod radiator at the aperture (z = 0).
"""

# ---------------------------------------------------------------- parameters
PARAMS = {
    # waveguide / lattice
    "a": 10.0, "b": 5.0, "eps_w": 2.55, "dx": 12.0, "dy": 12.0,
    # twin toroid (ferrite) + window dielectric
    "wt": 5.0, "tw": 1.2, "th": 0.8, "Lf": 48.0, "eps_f": 15.0, "eps_c": 20.0,
    # two-section quarter-wave dielectric transformers at both ends of the toroid
    "L1": 3.2, "eps_t1": 4.0, "L2": 1.8, "eps_t2": 11.0,
    # Li ferrite (4piMs ~2900 G, Mr/Ms ~0.76): g, 4piMr (G), effective linewidth (Oe), internal field (Oe)
    "gL": 2.0, "M4pi": 2200.0, "dHf": 20.0, "Hin": 1.0,
}


def params_vba(p):
    return "\n".join(f'MakeSureParameterExists "{k}", "{v}"' for k, v in p.items())


def mat_dielectric(name, eps, tand=0.0005, col=(0.6, 0.8, 1.0)):
    return f'''
With Material
 .Reset
 .Name "{name}"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "{eps}"
 .Mu "1"
 .TanD "{tand}"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "{col[0]}", "{col[1]}", "{col[2]}"
 .Create
End With'''


def mat_ferrite(name, M_expr, hx, hy, hz, col=(0.55, 0.25, 0.25)):
    """Gyrotropic (Polder) ferrite, Gauss units. M_expr: 4piM [G];
    hx/hy/hz: bias field vector components [Oe] (expressions)."""
    return f'''
With Material
 .Reset
 .Name "{name}"
 .FrqType "all"
 .Type "Normal"
 .Epsilon "eps_f"
 .Mu "1"
 .TanD "0.0003"
 .TanDFreq "14.3"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .DispModelMu "Gyrotropic"
 .UseSISystem "False"
 .GyroMuFreq "14.3"
 .DispCoeff1Mu "gL"
 .DispCoeff2Mu "{M_expr}"
 .DispCoeff3Mu "dHf"
 .DispCoeff4MuX "{hx}"
 .DispCoeff4MuY "{hy}"
 .DispCoeff4MuZ "{hz}"
 .Colour "{col[0]}", "{col[1]}", "{col[2]}"
 .Create
End With'''


def ferrite_set(tag, M_expr, sgn_expr):
    """Four ferrite materials for one toroid (flux loop: left +y, top +x, right -y, bottom -x)
    multiplied by sgn (+1 / -1 = the two latched remanent states)."""
    H = f"({sgn_expr})*Hin"
    return "".join([
        mat_ferrite(f"fer{tag}_L", M_expr, "0", H, "0"),
        mat_ferrite(f"fer{tag}_R", M_expr, "0", f"-{H}", "0"),
        mat_ferrite(f"fer{tag}_T", M_expr, H, "0", "0"),
        mat_ferrite(f"fer{tag}_B", M_expr, f"-{H}", "0", "0"),
    ])


def brick(name, comp, mat, x1, x2, y1, y2, z1, z2):
    return f'''
With Brick
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Xrange "{x1}", "{x2}"
 .Yrange "{y1}", "{y2}"
 .Zrange "{z1}", "{z2}"
 .Create
End With'''


PS_PARTS = ("tr1a", "tr2a", "tr2b", "tr1b", "torL", "torR", "torT", "torB", "win")


def ps_length():
    return "(2*(L1+L2)+Lf)"


def phase_shifter_vba(comp, tag, xc, yc, z1):
    """Twin-toroid ferrite section with 2-section dielectric transformers, occupying
    z1 .. z1+2*(L1+L2)+Lf inside the channel centred at (xc, yc).
    Materials fer{tag}_L/R/T/B, 'win' (window dielectric), 'tr1', 'tr2' must exist."""
    z = [f"({z1})", f"({z1})+L1", f"({z1})+L1+L2", f"({z1})+L1+L2+Lf",
         f"({z1})+L1+2*L2+Lf", f"({z1})+2*(L1+L2)+Lf"]
    yb, yt = f"({yc})-b/2", f"({yc})+b/2"
    xo1, xo2 = f"({xc})-wt/2", f"({xc})+wt/2"
    xi1, xi2 = f"({xc})-wt/2+tw", f"({xc})+wt/2-tw"
    s = ""
    s += brick(f"tr1a{tag}", comp, "tr1", xo1, xo2, yb, yt, z[0], z[1])
    s += brick(f"tr2a{tag}", comp, "tr2", xo1, xo2, yb, yt, z[1], z[2])
    s += brick(f"tr2b{tag}", comp, "tr2", xo1, xo2, yb, yt, z[3], z[4])
    s += brick(f"tr1b{tag}", comp, "tr1", xo1, xo2, yb, yt, z[4], z[5])
    s += brick(f"torL{tag}", comp, f"fer{tag}_L", xo1, xi1, yb, yt, z[2], z[3])
    s += brick(f"torR{tag}", comp, f"fer{tag}_R", xi2, xo2, yb, yt, z[2], z[3])
    s += brick(f"torT{tag}", comp, f"fer{tag}_T", xi1, xi2, f"({yt})-th", yt, z[2], z[3])
    s += brick(f"torB{tag}", comp, f"fer{tag}_B", xi1, xi2, yb, f"({yb})+th", z[2], z[3])
    s += brick(f"win{tag}", comp, "win", xi1, xi2, f"({yb})+th", f"({yt})-th", z[2], z[3])
    return s


def insert_all(comp_target, target, tools):
    """Insert tool solids into a target solid (target keeps the remaining volume)."""
    return "".join(f'\nSolid.Insert "{comp_target}:{target}", "{t}"' for t in tools)


def eflare_vba(name, comp, mat, xc, yc, z0):
    """Linear E-plane flare of the waveguide filling: height b at z0-Lfl -> bap at z0, width a."""
    return f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"
 .Point "({xc})-a/2", "({yc})-b/2", "({z0})-Lfl"
 .Point "({xc})-a/2", "({yc})+b/2", "({z0})-Lfl"
 .Point "({xc})-a/2", "({yc})+bap/2", "{z0}"
 .Point "({xc})-a/2", "({yc})-bap/2", "{z0}"
 .Point "({xc})-a/2", "({yc})-b/2", "({z0})-Lfl"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''


def iris_vba(comp, tag, xc, target, hi="hi", zi="zi", name="iris", yc="0"):
    """Capacitive (E-plane) matching diaphragm: two thin PEC strips of depth hi from both broad walls,
    thickness ti, centred at z = -zi (below the aperture). Cut out of the waveguide filling `target`."""
    s = brick(f"{name}T{tag}", comp, "PEC", f"({xc})-a/2", f"({xc})+a/2", f"({yc})+b/2-{hi}", f"({yc})+b/2", f"-{zi}-ti/2", f"-{zi}+ti/2")
    s += brick(f"{name}B{tag}", comp, "PEC", f"({xc})-a/2", f"({xc})+a/2", f"({yc})-b/2", f"({yc})-b/2+{hi}", f"-{zi}-ti/2", f"-{zi}+ti/2")
    s += f'\nSolid.Insert "{target}", "{comp}:{name}T{tag}"\nSolid.Insert "{target}", "{comp}:{name}B{tag}"'
    return s


def plate_vba(name, comp, z1, z2, mat="slotmat"):
    """Plate in the x-z plane (width s*sqrt2, thickness ts along y) with pointed ends of length Lt,
    to be rotated about z afterwards. Hexagon extruded along +y from y=-ts/2."""
    w = "s*0.7071068"
    pts = [("0", z1), (w, f"({z1})+Lt"), (w, f"({z2})-Lt"), ("0", z2), (f"-{w}", f"({z2})-Lt"), (f"-{w}", f"({z1})+Lt")]
    s = f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"'''
    pts = pts[::-1]            # (P1-P0)x(P2-P0) along +y for L > 2*Lt -> extrusion -ts/2 .. +ts/2
    for x, z in pts + [pts[0]]:
        s += f'\n .Point "{x}", "-ts/2", "{z}"'
    s += f'''
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Thickness "ts"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''
    return s


def _num(expr, P):
    """Evaluate a CST parameter expression numerically (for orientation decisions only)."""
    return float(eval(str(expr).replace("^", "**"), {"__builtins__": {}}, dict(P)))


def prism_xz(name, comp, mat, pts, y1, h, P):
    """Polygon in the x-z plane (pts = [(x, z), ...] as CST expressions) at y = y1, extruded by h along +y.
    Point order is fixed automatically (using numeric parameter values P) so that the extrusion goes +y."""
    xs = [_num(x, P) for x, z in pts]; zs = [_num(z, P) for x, z in pts]
    area = sum(zs[i] * xs[(i + 1) % len(xs)] - zs[(i + 1) % len(xs)] * xs[i] for i in range(len(xs)))
    if area < 0:          # normal of the (x,z) polygon: n_y ~ sum(z_i x_{i+1} - z_{i+1} x_i)
        pts = pts[::-1]
    s = f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"'''
    for x, z in pts + [pts[0]]:
        s += f'\n .Point "{x}", "{y1}", "{z}"'
    s += f'''
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Thickness "{h}"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''
    return s
