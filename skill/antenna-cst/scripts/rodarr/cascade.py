"""Network cascade: full-wave radiator array (S-matrix + complex embedded patterns from CST)
+ latching ferrite phase shifters (full-wave 2-port data vs remanent level m).

Every channel is fed with the same incident wave a_src = 1 (equal-phase feed network); the beam is
formed only by the remanent states m_i of the ferrite phase shifters:
    a_A   = (I - D22 S_A)^-1 D21 a_src        (incident waves at radiator ports)
    b_src = D11 a_src + D12 S_A a_A           (reflected waves at phase-shifter inputs)
Non-reciprocal twin toroid (mirror z -> -z reverses M): S22(m) = S11(-m), S12(m) = S21(-m);
reciprocal rod shifter: S12 = S21, S22 = S11.
"""
import json, os, glob
import numpy as np
from scipy.interpolate import PchipInterpolator

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
RES = os.path.join(ROOT, "results")
F0 = 14.3
C0 = 299.792458  # mm*GHz


# ------------------------------------------------------------------ phase shifter model
class PhaseShifter:
    """Latching ferrite phase shifter as a 2-port vs remanent level m.
    reciprocal=False: twin-toroid (m in [-1,1], S22(m)=S11(-m), S12(m)=S21(-m)).
    reciprocal=True : longitudinally magnetized rod with yokes (m in [0,1], S12=S21, S22=S11)."""

    def __init__(self, files=("ps_final.json", "ps_more.json"), reciprocal=False, res=None):
        data = {}
        for fn in files:
            p = os.path.join(res or RES, fn)
            if os.path.exists(p):
                for k, v in json.load(open(p)).items():
                    if not isinstance(v, dict) or "s21" not in v:
                        continue
                    if reciprocal and float(k) < 0:
                        continue
                    data[float(k)] = v
        self.reciprocal = reciprocal
        self.m = np.array(sorted(data))                       # ascending
        self.f = np.array(data[self.m[0]]["f"])
        self.s11 = np.array([[complex(*z) for z in data[m]["s11"]] for m in self.m])
        self.s21 = np.array([[complex(*z) for z in data[m]["s21"]] for m in self.m])
        self.full = all("s12" in data[m] and "s22" in data[m] for m in self.m)   # measured S12/S22 available
        if self.full:
            self.s12 = np.array([[complex(*z) for z in data[m]["s12"]] for m in self.m])
            self.s22 = np.array([[complex(*z) for z in data[m]["s22"]] for m in self.m])
        self.i0 = np.argmin(abs(self.f - F0))
        ph = np.unwrap(np.angle(self.s21 / self.s21[0]), axis=0)     # unwrapped along m
        ph = ph - ph[0]
        # phase ADVANCE relative to the most-delayed state (always >= 0, monotonic in m)
        self.adv = ph - ph[np.argmin(ph[:, self.i0])]
        a0 = self.adv[:, self.i0]
        order = np.argsort(a0)
        self.inv = PchipInterpolator(a0[order], self.m[order])

    def _interp_m(self, arr_m_f, m):
        """PCHIP in m of amplitude and (unwrapped) phase for every frequency."""
        amp = PchipInterpolator(self.m, np.abs(arr_m_f), axis=0)(m)
        pha = PchipInterpolator(self.m, np.unwrap(np.angle(arr_m_f), axis=0), axis=0)(m)
        return amp * np.exp(1j * pha)

    def sparams(self, m, f):
        """2-port S-parameters at level m on frequency grid f (GHz)."""
        def onf(a):
            return np.interp(f, self.f, a.real) + 1j * np.interp(f, self.f, a.imag)
        s11 = onf(self._interp_m(self.s11, m)); s21 = onf(self._interp_m(self.s21, m))
        if self.full:                       # use the computed reverse parameters directly
            return s11, s21, onf(self._interp_m(self.s12, m)), onf(self._interp_m(self.s22, m))
        if self.reciprocal:
            return s11, s21, s21, s11
        s22 = onf(self._interp_m(self.s11, -m)); s12 = onf(self._interp_m(self.s21, -m))
        return s11, s21, s12, s22

    def m_for_advance(self, adv_rad):
        a = np.mod(adv_rad, 2 * np.pi)
        a = np.clip(a, self.adv[:, self.i0].min(), self.adv[:, self.i0].max())
        return float(self.inv(a))

    def range_deg(self):
        return float(np.degrees(self.adv[:, self.i0].max()))


# ------------------------------------------------------------------ radiator array data
class RadArray:
    def __init__(self, shape, suffix=""):
        lay = json.load(open(os.path.join(RES, f"layout_{shape}.json")))
        nx, ny = lay["layout"]
        dx, dy = lay["dx"], lay["dy"]
        self.xy = (np.array(lay["xy"]) if "xy" in lay else
                   np.array([((ix - (nx - 1) / 2) * dx, (iy - (ny - 1) / 2) * dy) for ix, iy in lay["cells"]]))
        self.N = len(self.xy)
        self.S = None
        self.E = {}
        rg_c = []
        for j in range(1, self.N + 1):
            d = json.load(open(os.path.join(RES, "ffe", f"{shape}{suffix}_port{j}.json")))
            if self.S is None:
                self.f = np.array(d["f"])
                self.S = np.zeros((len(self.f), self.N, self.N), complex)
                self.dth, self.dph = d["dth"], d["dph"]
                self.th = np.arange(0, 180 + 1e-9, self.dth)
                self.ph = np.arange(0, 360 - self.dph + 1e-9, self.dph)
            for i in range(1, self.N + 1):
                self.S[:, i - 1, j - 1] = [complex(*z) for z in d["S"][str(i)]]
            for fr, v in d["ff"].items():
                raw = np.loadtxt(v["file"])
                et = raw[:, 0] * np.exp(1j * np.radians(raw[:, 1]))
                ep = raw[:, 2] * np.exp(1j * np.radians(raw[:, 3]))
                self.E.setdefault(float(fr), np.zeros((self.N, 2, len(self.th), len(self.ph)), complex))
                self.E[float(fr)][j - 1, 0] = et.reshape(len(self.th), len(self.ph))
                self.E[float(fr)][j - 1, 1] = ep.reshape(len(self.th), len(self.ph))
                e0 = abs(et[0]) ** 2 + abs(ep[0]) ** 2
                rg_c.append(10 ** (v["rg_dBi_at_0"] / 10) / e0)
        # realized gain = C |E|^2 per unit incident wave: CST port excitation = 0.5 W stimulated power,
        # far field E at r = 1 m  ->  G = 4*pi*|E|^2 / (2*eta0*0.5 W).  (Verified: the integral of |E|^2 over
        # the sphere gives P_rad ~ 0.97 * 0.5 W for a single port; the per-port "realized gain" read from
        # CST is 1.7 dB lower and is NOT used.)
        self.C = 4 * np.pi / (2 * 376.730313 * 0.5)
        self.C_cst = float(np.median(rg_c))

    # ------------------------------------------------------------------
    def solve(self, ps, m, w=None):
        """Network solution for magnetization levels m (len N) and feed amplitudes w (fixed divider,
        default equal). Returns a_A (nf,N), gamma_in (nf,N) = b_src / a_src per channel."""
        w = np.ones(self.N) if w is None else np.asarray(w, float)
        nf = len(self.f)
        D = [np.array(x).T for x in zip(*[ps.sparams(mi, self.f) for mi in m])]  # each (nf, N)
        d11, d21, d12, d22 = D
        aA = np.zeros((nf, self.N), complex)
        gin = np.zeros((nf, self.N), complex)
        I = np.eye(self.N)
        for k in range(nf):
            A = I - d22[k][:, None] * self.S[k]
            aA[k] = np.linalg.solve(A, d21[k] * w)
            bA = self.S[k] @ aA[k]
            gin[k] = d11[k] + d12[k] * bA / w
        return aA, gin

    def pattern(self, fr, weights, psrc=None):
        """Realized gain (dBi) on the (th, ph) grid for incident waves `weights` at the radiator ports
        (normalized to total source power N*1)."""
        E = np.tensordot(weights, self.E[fr], axes=(0, 0))       # (2, nth, nph)
        p = np.abs(E[0]) ** 2 + np.abs(E[1]) ** 2
        return 10 * np.log10(np.maximum(self.C * p / (self.N if psrc is None else psrc), 1e-12))

    def target_phase(self, th0, ph0, f=F0):
        k = 2 * np.pi * f / C0
        u, v = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
        return -k * (self.xy[:, 0] * u + self.xy[:, 1] * v)

    def steer(self, ps, th0, ph0, iters=5, calibrate=True, w=None):
        """Magnetization levels for a beam at (th0, ph0). Open-loop from the PS control curve,
        then (optionally) corrected for mutual coupling / PS mismatch using the network model."""
        t = self.target_phase(th0, ph0)
        s21_ref = ps.sparams(1.0, np.array([F0]))[1][0]
        adv = np.mod(t - t[0], 2 * np.pi)
        m = np.array([ps.m_for_advance(a) for a in adv])
        k0 = np.argmin(abs(self.f - F0))
        for _ in range(iters if calibrate else 0):
            aA, _ = self.solve(ps, m, w)
            err = np.angle(aA[k0] * np.exp(-1j * t))
            err -= np.angle(np.mean(np.exp(1j * err)))
            adv = np.mod(adv - err, 2 * np.pi)
            m = np.array([ps.m_for_advance(a) for a in adv])
        return m


def beam_stats(arr, G, th0=None, ph0=None):
    """Peak gain/direction and SLL over the full sphere (main lobe = region within 1.5 HPBW-ish of peak)."""
    it, ip = np.unravel_index(np.argmax(G), G.shape)
    gmax = G[it, ip]
    th, ph = np.radians(arr.th)[:, None], np.radians(arr.ph)[None, :]
    u, v = np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph)
    u0, v0 = u[it, ip], v[it, ip]
    # main lobe: connected region above -3 dB -> radius estimate; exclude up to first nulls (x2.2)
    mask3 = G > gmax - 3
    r3 = np.sqrt((u - u0) ** 2 + (v - v0) ** 2)[mask3].max()
    far = np.sqrt((u - u0) ** 2 + (v - v0) ** 2) > 2.2 * max(r3, 0.02)
    sll = (G[far].max() - gmax) if far.any() else np.nan
    return {"G": float(gmax), "theta": float(arr.th[it]), "phi": float(arr.ph[ip]), "SLL": float(sll)}


def beam_stats_true(arr, G):
    """Peak + SLL where the main lobe is the basin of the peak: flood fill from the peak through
    neighbouring (theta, phi) samples while the level keeps decreasing (stops at the nulls)."""
    from collections import deque
    nt, nphi = G.shape
    it, ip = np.unravel_index(np.argmax(G), G.shape)
    seen = np.zeros_like(G, bool); seen[it, ip] = True
    q = deque([(it, ip)])
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, (j + dj) % nphi
            if a < 0:                       # through the pole
                a, b = 0, (j + nphi // 2) % nphi
            if a >= nt or seen[a, b]:
                continue
            if G[a, b] <= G[i, j] + 0.05:  # still descending (small tolerance for sampling noise)
                seen[a, b] = True
                q.append((a, b))
    if 0 in [it]:
        seen[0, :] = seen[0, :] | seen[0, ip]
    side = G[~seen & (np.radians(arr.th)[:, None] <= np.pi / 2 + 1e-9).repeat(nphi, 1)]
    return {"G": float(G[it, ip]), "theta": float(arr.th[it]), "phi": float(arr.ph[ip]),
            "SLL": float(side.max() - G[it, ip]) if side.size else float("nan")}


# ------------------------------------------------------------------ channel chain with isolators
def cascade2(A, B):
    """Cascade of two 2-ports given as tuples (s11, s21, s12, s22) (arrays over frequency)."""
    a11, a21, a12, a22 = A
    b11, b21, b12, b22 = B
    den = 1 - a22 * b11
    return (a11 + a12 * b11 * a21 / den, b21 * a21 / den, a12 * b12 / den, b22 + b21 * a22 * b12 / den)


def isolator(f, il_db=0.3, iso_db=20.0, vswr=1.2, phase_deg=0.0):
    """Ferrite isolator (circulator + matched load): forward loss il_db, reverse isolation iso_db,
    own mismatch |Gamma| from vswr (reflection phase phase_deg), flat over the band."""
    g = (vswr - 1) / (vswr + 1) * np.exp(1j * np.radians(phase_deg))
    one = np.ones_like(np.asarray(f, float))
    return (g * one, 10 ** (-il_db / 20) * one, 10 ** (-iso_db / 20) * one, g * one)


class Channel:
    """Phase shifter with optional isolators: iso_in (source side) and/or iso_out (radiator side)."""

    def __init__(self, ps, iso_in=None, iso_out=None):
        self.ps, self.iso_in, self.iso_out = ps, iso_in, iso_out
        self.m, self.i0, self.adv = ps.m, ps.i0, ps.adv

    def sparams(self, m, f):
        S = self.ps.sparams(m, f)
        if self.iso_in is not None:
            S = cascade2(isolator(f, **self.iso_in), S)
        if self.iso_out is not None:
            S = cascade2(S, isolator(f, **self.iso_out))
        return S

    def m_for_advance(self, a):
        return self.ps.m_for_advance(a)

    def range_deg(self):
        return self.ps.range_deg()
