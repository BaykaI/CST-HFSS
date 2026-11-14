"""Grid maze router for wbmp-board (2 layers), then GND pours.

Run with KiCad's python from the hw folder:
    "C:/Program Files/KiCad/10.0/bin/python.exe" gen/route.py
Reads wbmp-board.kicad_pcb (placed, unrouted), writes it back routed.
KiCad's DRC is the judge; this router only aims to be correct by
construction on a 0.1 mm grid with conservative copper rasterisation.
"""
import heapq
import math
import os
import sys
from array import array

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rules  # noqa: E402

HW = os.path.dirname(HERE)
PCB = os.path.join(HW, 'wbmp-board.kicad_pcb')

RES = 0.05                # grid step, mm
EXP = 0.04                # conservative growth of rasterised copper, mm
CLR = rules.CLEARANCE
HOLE_CLR = 0.25
EDGE_CLR = 0.3
VIA_R = rules.VIA_D / 2
VIA_COST = 80             # in grid steps x10: a via "costs" 4 mm of track
KEEPOUT_Y = 106.0         # antenna keep-out: no copper above this line (mm)
BLOCK = 65535

mm = pcbnew.ToMM
nm = pcbnew.FromMM


class Grid:
    def __init__(self, x0, y0, w, h):
        self.pad = 12
        self.x0, self.y0 = x0 - self.pad * RES, y0 - self.pad * RES
        self.nx = int(round(w / RES)) + 2 * self.pad + 1
        self.ny = int(round(h / RES)) + 2 * self.pad + 1
        n = self.nx * self.ny
        self.cu = [array('H', [0]) * n, array('H', [0]) * n]   # owner net id + 1, BLOCK = forbidden
        self.offs = {}

    def idx(self, ix, iy):
        return iy * self.nx + ix

    def xy(self, i):
        return self.x0 + (i % self.nx) * RES, self.y0 + (i // self.nx) * RES

    def ij(self, x, y):
        return int(round((x - self.x0) / RES)), int(round((y - self.y0) / RES))

    def mark(self, layer, i, owner):
        v = self.cu[layer][i]
        if v == 0:
            self.cu[layer][i] = owner
        elif v != owner:
            self.cu[layer][i] = BLOCK

    def mark_rect(self, layers, x1, y1, x2, y2, owner, grow=EXP):
        a, b = self.ij(x1 - grow, y1 - grow)
        c, d = self.ij(x2 + grow, y2 + grow)
        for iy in range(max(b, 0), min(d, self.ny - 1) + 1):
            for ix in range(max(a, 0), min(c, self.nx - 1) + 1):
                for L in layers:
                    self.mark(L, self.idx(ix, iy), owner)

    def mark_disc(self, layers, x, y, r, owner):
        r += EXP
        a, b = self.ij(x - r, y - r)
        c, d = self.ij(x + r, y + r)
        for iy in range(b, d + 1):
            for ix in range(a, c + 1):
                px, py = self.x0 + ix * RES, self.y0 + iy * RES
                if (px - x) ** 2 + (py - y) ** 2 <= r * r:
                    for L in layers:
                        self.mark(L, self.idx(ix, iy), owner)

    def mark_seg(self, layer, x1, y1, x2, y2, half_w, owner):
        r = half_w + EXP
        a, b = self.ij(min(x1, x2) - r, min(y1, y2) - r)
        c, d = self.ij(max(x1, x2) + r, max(y1, y2) + r)
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        for iy in range(b, d + 1):
            for ix in range(a, c + 1):
                px, py = self.x0 + ix * RES, self.y0 + iy * RES
                t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
                qx, qy = x1 + t * dx - px, y1 + t * dy - py
                if qx * qx + qy * qy <= r * r:
                    self.mark(layer, self.idx(ix, iy), owner)

    def offsets(self, r):
        key = round(r, 4)
        if key not in self.offs:
            k = int(math.ceil(r / RES))
            o = []
            for dy in range(-k, k + 1):
                for dx in range(-k, k + 1):
                    if (dx * RES) ** 2 + (dy * RES) ** 2 <= r * r + 1e-9:
                        o.append(dy * self.nx + dx)
            self.offs[key] = o
        return self.offs[key]

    def free(self, layer, i, owner, offs):
        g = self.cu[layer]
        for o in offs:
            v = g[i + o]
            if v and v != owner:
                return False
        return True


def attempt(first, save):
    board = pcbnew.LoadBoard(PCB)
    x0, y0, W, H = 100.0, 100.0, 34.0, 62.0
    G = Grid(x0, y0, W, H)
    nets = {ni.GetNetname(): ni for ni in board.GetNetInfo().NetsByNetcode().values() if ni.GetNetname()}
    netid = {}
    for k, name in enumerate(sorted(str(n) for n in nets)):
        netid[name] = k + 1

    # Board edge and antenna keep-out: forbidden for everyone.
    edge = EDGE_CLR - CLR
    for iy in range(G.ny):
        for ix in range(G.nx):
            x, y = G.x0 + ix * RES, G.y0 + iy * RES
            if x < x0 + edge or x > x0 + W - edge or y < y0 + edge or y > y0 + H - edge or y < KEEPOUT_Y:
                i = G.idx(ix, iy)
                G.cu[0][i] = BLOCK
                G.cu[1][i] = BLOCK

    pads_by_net = {}
    j1pad = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x1, y1, x2, y2 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
            layers = [L for L, lid in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu)) if p.IsOnLayer(lid)]
            name = p.GetNetname()
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                r = mm(p.GetDrillSizeX()) / 2 + (HOLE_CLR - CLR)
                pos = p.GetPosition()
                G.mark_disc([0, 1], mm(pos.x), mm(pos.y), r, BLOCK)
                continue
            owner = netid.get(name, BLOCK) if name else BLOCK
            G.mark_rect(layers, x1, y1, x2, y2, owner)
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                # Hole clearance is larger than copper clearance.
                pos = p.GetPosition()
                G.mark_disc([0, 1], mm(pos.x), mm(pos.y), mm(p.GetDrillSizeX()) / 2 + (HOLE_CLR - CLR), owner)
            if name:
                pads_by_net.setdefault(name, []).append((fp.GetReference() + '.' + p.GetNumber(), layers, (x1, y1, x2, y2), p))
            if fp.GetReference() in ('J1', 'U7', 'U5', 'U2', 'U4'):
                pos = p.GetPosition()
                j1pad[fp.GetReference() + p.GetNumber()] = (mm(pos.x), mm(pos.y))
    for v in board.GetTracks():
        if isinstance(v, pcbnew.PCB_VIA):
            pos = v.GetPosition()
            G.mark_disc([0, 1], mm(pos.x), mm(pos.y), mm(v.GetWidth(pcbnew.F_Cu)) / 2, netid[v.GetNetname()])

    holes = []
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            pos = t.GetPosition()
            holes.append((mm(pos.x), mm(pos.y), mm(t.GetDrill()) / 2))
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                pos = p.GetPosition()
                holes.append((mm(pos.x), mm(pos.y), mm(p.GetDrillSizeX()) / 2))

    def hole_ok(x, y):
        r = rules.VIA_DRILL / 2
        return all((x - hx) ** 2 + (y - hy) ** 2 >= (r + hr + 0.3) ** 2 for hx, hy, hr in holes)

    def add_hole(x, y):
        holes.append((x, y, rules.VIA_DRILL / 2))

    def pad_cells(name, layers, rect, pad=None):
        x1, y1, x2, y2 = rect
        a, b = G.ij(x1 + 0.02, y1 + 0.02)
        c, d = G.ij(x2 - 0.02, y2 - 0.02)
        out = []
        for iy in range(b, d + 1):
            for ix in range(a, c + 1):
                x, y = G.x0 + ix * RES, G.y0 + iy * RES
                # Real pad shape (round / oval / rounded): the end point must be on copper.
                if pad is not None and not pad.HitTest(pcbnew.VECTOR2I(nm(x), nm(y)), 0):
                    continue
                for L in layers:
                    out.append((G.idx(ix, iy), L))
        return out

    tracks_out = []
    dbg = os.environ.get('WBMP_DBG')
    if dbg:
        w = rules.POWER_TRACK if dbg in rules.POWER_NETS else rules.TRACK
        offs = G.offsets(w / 2 + CLR)
        inv = {v: k for k, v in netid.items()}
        for pname, layers, rect, _pad in pads_by_net[dbg]:
            cells = pad_cells(pname, layers, rect, _pad)
            nfree = sum(1 for i, L in cells if G.free(L, i, netid[dbg], offs))
            blockers = set()
            for i, L in cells[:400]:
                for o in offs:
                    v = G.cu[L][i + o]
                    if v and v != netid[dbg]:
                        blockers.add(inv.get(v, 'BLOCK'))
            print(pname, 'cells', len(cells), 'free', nfree, 'blocked by', sorted(blockers), [round(r, 2) for r in rect])
        raise SystemExit

    def width(name):
        return rules.POWER_TRACK if name in rules.POWER_NETS or name == 'GND' else rules.TRACK

    def astar(name, sources, goals, w):
        owner = netid[name]
        offs = G.offsets(w / 2 + CLR)
        via_offs = G.offsets(VIA_R + CLR)
        goalset = set(goals)
        gx = [G.xy(i)[0] for i, _ in goals]
        gy = [G.xy(i)[1] for i, _ in goals]
        bx1, bx2, by1, by2 = min(gx), max(gx), min(gy), max(gy)

        def h(i):
            x, y = G.xy(i)
            dx = max(bx1 - x, 0, x - bx2) / RES
            dy = max(by1 - y, 0, y - by2) / RES
            return 10 * max(dx, dy) + 4 * min(dx, dy)

        free_cache = {}

        def ok(i, L):
            k = (i, L)
            v = free_cache.get(k)
            if v is None:
                v = G.free(L, i, owner, offs)
                free_cache[k] = v
            return v

        dist = {}
        prev = {}
        heap = []
        for s in sources:
            dist[s] = 0
            heapq.heappush(heap, (h(s[0]), 0, s))
        nx = G.nx
        # Layer direction preference (keeps the ground pours connected):
        # F.Cu mostly horizontal, B.Cu mostly vertical.
        steps_by_layer = {
            0: [(1, 10), (-1, 10), (nx, 17), (-nx, 17), (nx + 1, 18), (nx - 1, 18), (-nx + 1, 18), (-nx - 1, 18)],
            1: [(1, 17), (-1, 17), (nx, 10), (-nx, 10), (nx + 1, 18), (nx - 1, 18), (-nx + 1, 18), (-nx - 1, 18)],
        }
        found = None
        expanded = 0
        while heap:
            f, g, s = heapq.heappop(heap)
            if dist.get(s, 1e18) < g:
                continue
            if s in goalset:
                found = s
                break
            expanded += 1
            if expanded > 2500000:
                break
            i, L = s
            for d, c in steps_by_layer[L]:
                j = i + d
                t = (j, L)
                ng = g + c
                if ng < dist.get(t, 1e18) and ok(j, L):
                    dist[t] = ng
                    prev[t] = s
                    heapq.heappush(heap, (ng + h(j), ng, t))
            t = (i, 1 - L)
            ng = g + VIA_COST
            if ng < dist.get(t, 1e18) and G.free(0, i, owner, via_offs) and G.free(1, i, owner, via_offs)                     and hole_ok(*G.xy(i)):
                dist[t] = ng
                prev[t] = s
                heapq.heappush(heap, (ng + h(i), ng, t))
        if not found:
            return None
        path = [found]
        while path[-1] in prev:
            path.append(prev[path[-1]])
        return path[::-1]

    def commit(name, path, w):
        owner = netid[name]
        net = nets[name]
        cells = []
        # Split into same-layer runs; vias between runs.
        runs = []
        cur = [path[0]]
        for a in path[1:]:
            if a[1] != cur[-1][1]:
                runs.append(cur)
                cur = [a]
            else:
                cur.append(a)
        runs.append(cur)
        for k, run in enumerate(runs):
            if k > 0:
                x, y = G.xy(run[0][0])
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(nm(x), nm(y)))
                v.SetWidth(nm(rules.VIA_D))
                v.SetDrill(nm(rules.VIA_DRILL))
                v.SetNet(net)
                board.Add(v)
                G.mark_disc([0, 1], x, y, VIA_R, owner)
                add_hole(x, y)
            L = run[0][1]
            pts = [G.xy(c[0]) for c in run]
            # Merge collinear steps.
            segs = []
            if len(pts) == 1:
                continue
            start = pts[0]
            d0 = None
            for p0, p1 in zip(pts, pts[1:]):
                d = (round((p1[0] - p0[0]) / RES), round((p1[1] - p0[1]) / RES))
                if d0 is not None and d != d0:
                    segs.append((start, p0))
                    start = p0
                d0 = d
            segs.append((start, pts[-1]))
            for (ax, ay), (bx, by) in segs:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(nm(ax), nm(ay)))
                t.SetEnd(pcbnew.VECTOR2I(nm(bx), nm(by)))
                t.SetWidth(nm(w))
                t.SetLayer(pcbnew.F_Cu if L == 0 else pcbnew.B_Cu)
                t.SetNet(net)
                board.Add(t)
                tracks_out.append(t)
                G.mark_seg(L, ax, ay, bx, by, w / 2, owner)
            cells += run
        return cells

    def route_net(name):
        pads = pads_by_net[name]
        if len(pads) < 2:
            return True
        w = width(name)
        cx = sum((p[2][0] + p[2][2]) / 2 for p in pads) / len(pads)
        cy = sum((p[2][1] + p[2][3]) / 2 for p in pads) / len(pads)
        pads = sorted(pads, key=lambda p: ((p[2][0] + p[2][2]) / 2 - cx) ** 2 + ((p[2][1] + p[2][3]) / 2 - cy) ** 2)
        if name in pre_cells:
            tree = list(pre_cells[name])
            for p in pads:
                if p[0] in pre_pads.get(name, ()):
                    tree += pad_cells(*p)
            todo = [p for p in pads if p[0] not in pre_pads.get(name, ())]
        else:
            tree = pad_cells(*pads[0])
            todo = pads[1:]
        while todo:
            # Nearest remaining pad to the current tree.
            def dist_to_tree(p):
                px, py = (p[2][0] + p[2][2]) / 2, (p[2][1] + p[2][3]) / 2
                return min((G.xy(i)[0] - px) ** 2 + (G.xy(i)[1] - py) ** 2 for i, _ in tree[::max(1, len(tree) // 50)])
            todo.sort(key=dist_to_tree)
            p = todo.pop(0)
            goals = pad_cells(*p)
            if set(goals) & set(tree):
                tree += goals
                continue
            path = astar(name, tree, goals, w)
            if path is None:
                print('  FAILED', name, '->', p[0])
                return False
            tree += commit(name, path, w) + goals
        return True

    # USB-C fan-out (0.5 mm pitch): D+ pads joined outside the pad row, D- pads
    # joined under the connector body and taken to B.Cu by a via, so the pairs
    # never cross. The router continues from this copper.
    pre_cells = {}

    def pre_track(name, L, pts, w):
        owner = netid[name]
        net = nets[name]
        cells = pre_cells.setdefault(name, [])
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(nm(ax), nm(ay)))
            t.SetEnd(pcbnew.VECTOR2I(nm(bx), nm(by)))
            t.SetWidth(nm(w))
            t.SetLayer(pcbnew.F_Cu if L == 0 else pcbnew.B_Cu)
            t.SetNet(net)
            board.Add(t)
            G.mark_seg(L, ax, ay, bx, by, w / 2, owner)
            n = max(1, int(math.hypot(bx - ax, by - ay) / RES))
            for k in range(n + 1):
                ix, iy = G.ij(ax + (bx - ax) * k / n, ay + (by - ay) * k / n)
                cells.append((G.idx(ix, iy), L))

    def pre_via(name, x, y):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(nm(x), nm(y)))
        v.SetWidth(nm(rules.VIA_D))
        v.SetDrill(nm(rules.VIA_DRILL))
        v.SetNet(nets[name])
        board.Add(v)
        G.mark_disc([0, 1], x, y, VIA_R, netid[name])
        add_hole(x, y)
        ix, iy = G.ij(x, y)
        pre_cells.setdefault(name, []).extend([(G.idx(ix, iy), 0), (G.idx(ix, iy), 1)])

    a6, b6, b7, a7 = j1pad['J1A6'], j1pad['J1B6'], j1pad['J1B7'], j1pad['J1A7']
    xo = a6[0] + 1.26     # outside the pad tips
    xi = a6[0] - 1.24     # under the connector, past the inner pad ends
    pre_track('USB_DP', 0, [a6, (xo, a6[1]), (xo, b6[1]), b6], rules.TRACK)
    pre_track('USB_DM', 0, [b7, (xi, b7[1]), (xi, a7[1]), a7], rules.TRACK)
    # INA219 GND pin 3 sits between TPWR and +3V3: tie it under the body to
    # pin 7 (A0, also GND) before anything else takes that space.
    g3, g7 = j1pad['U73'], j1pad['U77']
    xm = (g3[0] + g7[0]) / 2
    pre_track('GND', 0, [g3, (xm, g3[1]), (xm, g7[1]), g7], rules.TRACK)
    # LM66100 (U5) GND pin 2 sits between VIN and CE: reserve a via just
    # outside the pin before the signal nets take the space.
    for key in ('U52', 'U22', 'U42'):   # small ICs: GND pin 2 between two signals
        p2 = j1pad[key]
        pre_track('GND', 0, [p2, (p2[0] - 1.25, p2[1])], rules.TRACK)
        pre_via('GND', p2[0] - 1.25, p2[1])
    # U4 (USB-side LM66100): ~CE is tied to GND too; join pin 3 to that via.
    p2, p3 = j1pad['U42'], j1pad['U43']
    pre_track('GND', 0, [p3, (p3[0] - 1.25, p3[1]), (p2[0] - 1.25, p2[1])], rules.TRACK)
    pre_pads = {'USB_DP': {'J1.A6', 'J1.B6'}, 'USB_DM': {'J1.B7', 'J1.A7'}}

    order = ['USB_DM', 'USB_DP', 'CC1', 'CC2', 'VBUS', '3V3_USB', 'SWCLK_M', 'SWDIO_M', 'NRST_M', 'BOOT0_M', 'SWO_M',
             'TXD_M', 'RXD_M', 'VTREF_S', 'PWR_EN', 'PWR_FLG', 'SDA', 'SCL', 'LED_DIN', 'EN', 'BOOT',
             'SWCLK', 'SWDIO', 'NRST', 'SWO', 'TXD', 'RXD', 'BOOT0', 'VTREF', 'TPWR', 'TPWR_SW', '+3V3']
    rest = [n for n in pads_by_net if n not in order and n != 'GND']
    seq = first + [n for n in order + rest if n not in first]
    failed = []
    for name in seq:
        if name in pads_by_net:
            ok_ = route_net(name)
            if not ok_:
                failed.append(name)

    # GND: each SMD ground pad gets a short track to its own via into the
    # bottom pour; then stitching vias tie the two pours together.
    gw = width('GND')
    gown = netid['GND']
    via_offs = G.offsets(VIA_R + CLR)
    offs_g = G.offsets(gw / 2 + CLR)

    def via_ok(i):
        x, y = G.xy(i)
        return G.free(0, i, gown, via_offs) and G.free(1, i, gown, via_offs) and hole_ok(x, y)


    def path_to_via(src, L):
        dist = {c: 0 for c in src}
        prev = {}
        heap = [(0, c) for c in src]
        heapq.heapify(heap)
        nx = G.nx
        steps = [(1, 10), (-1, 10), (nx, 10), (-nx, 10), (nx + 1, 14), (nx - 1, 14), (-nx + 1, 14), (-nx - 1, 14)]
        while heap:
            g, c = heapq.heappop(heap)
            if g > dist.get(c, 1e18) or g > 1500:
                continue
            i = c[0]
            # Not inside the pad itself: the via must sit next to it.
            if c not in srcset and via_ok(i):
                path = [c]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                return path[::-1] + [(i, 1 - L)]
            for d, k in steps:
                t = (i + d, L)
                ng = g + k
                if ng < dist.get(t, 1e18) and G.free(L, i + d, gown, offs_g):
                    dist[t] = ng
                    prev[t] = c
                    heapq.heappush(heap, (ng, t))
        return None

    stuck = []
    for pname, layers, rect, pad in pads_by_net.get('GND', []):
        if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or pname.startswith('U1.') or pname in ('U7.3', 'U5.2', 'U2.2', 'U4.2', 'U4.3'):
            continue
        L = layers[0]
        src = pad_cells(pname, layers, rect, pad)
        srcset = set(src)
        path = path_to_via(src, L)
        if path is None:
            stuck.append((pname, layers, rect, pad))
            continue
        commit('GND', path, gw)

    # Ground pads boxed in by signal tracks: a 0.2 mm track to the nearest
    # ground via (either layer) instead of a via of their own.
    gvias = []
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == 'GND':
            pos = t.GetPosition()
            ix, iy = G.ij(mm(pos.x), mm(pos.y))
            gvias += [(G.idx(ix, iy), 0), (G.idx(ix, iy), 1)]
    stuck_names = {q[0] for q in stuck}
    for pname_, layers_, rect_, pad_ in pads_by_net.get('GND', []):
        if pname_ not in stuck_names and not pname_.startswith('U1.'):
            gvias += pad_cells(pname_, layers_, rect_, pad_)
    for pname, layers, rect, pad in stuck:
        src = pad_cells(pname, layers, rect, pad)
        path = astar('GND', src, gvias, rules.TRACK)
        if path is None:
            print('  GND pad left to the pour only:', pname)
            continue
        commit('GND', path, rules.TRACK)
        print('  GND pad', pname, 'tied to a via by a track')

    # Stitching vias on a 3 mm grid, away from the module and its antenna.
    stitched = 0
    for gy_ in range(int(KEEPOUT_Y) + 2, int(y0 + H) - 1, 3):
        for gx_ in range(int(x0) + 2, int(x0 + W) - 1, 3):
            if 107.0 <= gx_ <= 127.0 and gy_ <= 127:
                continue
            ix, iy = G.ij(gx_, gy_)
            i = G.idx(ix, iy)
            if via_ok(i):
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(nm(gx_), nm(gy_)))
                v.SetWidth(nm(rules.VIA_D))
                v.SetDrill(nm(rules.VIA_DRILL))
                v.SetNet(nets['GND'])
                board.Add(v)
                G.mark_disc([0, 1], gx_, gy_, VIA_R, gown)
                add_hole(gx_, gy_)
                stitched += 1
    print('  stitching vias:', stitched)

    # GND: pours on both layers (the antenna keep-out is the module's own rule area).
    for lid in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(lid)
        z.SetNet(nets['GND'])
        z.SetLocalClearance(nm(0.2))
        z.SetMinThickness(nm(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetThermalReliefGap(nm(0.25))
        z.SetThermalReliefSpokeWidth(nm(0.3))
        ol = z.Outline()
        ol.NewOutline()
        for (px, py) in ((x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)):
            ol.Append(nm(px), nm(py))
        board.Add(z)
    if not save:
        return failed
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    # Ground islands: tie every poured fragment that is not the main pour to
    # the main pour (either layer) with a ground track / via, refill, repeat.
    zone_of = {z.GetLayer(): z for z in board.Zones()}
    lids = ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu))

    def cells_in(ps, k, L, step=2):
        bb = ps.Outline(k).BBox()
        a, b_ = G.ij(mm(bb.GetX()), mm(bb.GetY()))
        c, d = G.ij(mm(bb.GetRight()), mm(bb.GetBottom()))
        out = []
        for iy in range(b_, d + 1, step):
            for ix in range(a, c + 1, step):
                x, y = G.x0 + ix * RES, G.y0 + iy * RES
                if ps.Contains(pcbnew.VECTOR2I(nm(x), nm(y)), k):
                    out.append((G.idx(ix, iy), L))
        return out

    for it in range(6):
        mains, islands = [], []
        for L, lid in lids:
            ps = zone_of[lid].GetFilledPolysList(lid)
            areas = [ps.Outline(k).Area() for k in range(ps.OutlineCount())]
            if not areas:
                continue
            main = max(range(len(areas)), key=lambda k: areas[k])
            mains += cells_in(ps, main, L, step=4)
            for k in range(ps.OutlineCount()):
                if k != main:
                    islands.append((L, ps, k))
        # Fragments joined through vias / plated holes form groups; only the
        # groups that do not include the main pours need a tie.
        frags = []          # (L, ps, k)
        for L, lid in lids:
            ps = zone_of[lid].GetFilledPolysList(lid)
            for k in range(ps.OutlineCount()):
                frags.append((L, ps, k))
        parent = list(range(len(frags)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        joints = [t.GetPosition() for t in board.GetTracks()
                  if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == 'GND']
        for fp in board.GetFootprints():
            for pd in fp.Pads():
                if pd.GetNetname() == 'GND' and pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    joints.append(pd.GetPosition())
        for pos in joints:
            hit = [n for n, (L, ps, k) in enumerate(frags) if ps.Contains(pos, k)]
            for n in hit[1:]:
                parent[find(n)] = find(hit[0])
        big = {}
        for L, lid in lids:
            ps = zone_of[lid].GetFilledPolysList(lid)
            if ps.OutlineCount():
                k = max(range(ps.OutlineCount()), key=lambda k: ps.Outline(k).Area())
                big[L] = next(n for n, f in enumerate(frags) if f[0] == L and f[2] == k)
        main_group = {find(n) for n in big.values()}
        groups = {}
        for n, f in enumerate(frags):
            if find(n) not in main_group:
                groups.setdefault(find(n), []).append(f)
        if not groups:
            break
        fixed = 0
        for members in groups.values():
            src = []
            for L, ps, k in members:
                src += cells_in(ps, k, L, step=2)
            if not src:
                continue
            for w_ in (rules.POWER_TRACK, rules.TRACK):
                path = astar('GND', src, mains, w_)
                if path is not None:
                    commit('GND', path, w_)
                    fixed += 1
                    break
            else:
                print('  ground group of', len(members), 'fragments could not be tied')
        print('  island pass', it + 1, 'tied', fixed, 'fragments')
        if not fixed:
            break
        filler.Fill(board.Zones())
    board.Save(PCB)
    rules.apply(PCB.replace('.kicad_pcb', '.kicad_pro'))
    return failed


def main():
    # Known-good priority from earlier runs; override with WBMP_FIRST=a,b,c
    first = [n for n in os.environ.get('WBMP_FIRST', 'TPWR,TPWR_SW,+3V3').split(',') if n]
    for k in range(8):
        print('--- attempt', k + 1, 'first:', first)
        failed = attempt(first, save=False)
        print('failed:', failed)
        if not failed:
            attempt(first, save=True)   # the search is deterministic: same result, now saved
            print('routed with priority', first)
            return
        first = failed + [n for n in first if n not in failed]


if __name__ == '__main__':
    main()
