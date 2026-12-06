# Reels MBT — as 5 áreas da engenharia civil num prédio (3D pixel art raio-x) — InovaLab
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from words_raw import RAW

W, H, PX, FPS = 1080, 1920, 4, 30
LW, LH = W // PX, H // PX
CX, CY = 135, 250
SPD = 1.10
T = lambda x: x / SPD
DE = T(44.48)        # fim da fala
DN = 41.0            # duração do vídeo
NF = int(DN * FPS)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def font(sz, wg=800):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]

WORDS = [dict(w=(r[3] if len(r) > 3 else r[0]), s=T(r[1]), e=T(r[2]), raw=r[0]) for r in RAW]
BLUE, GREEN, ORANGE, YEL, LILAC, RED = (70, 150, 255), (70, 220, 90), (255, 150, 40), (245, 190, 45), (200, 150, 255), (240, 50, 50)
WHITE = (255, 255, 255)
ACOL = [BLUE, GREEN, ORANGE, YEL, LILAC]
ANAME = ["ESTRUTURA", "GEOTECNIA", "ESTRADAS", "CONSTRUÇÃO CIVIL", "INSTALAÇÕES"]

# tempos (já acelerados)
tCINCO = T(2.64); tE = T(3.40); tULT = T(5.88)
t1 = T(8.88); tPIL = T(11.493); tVIG = T(12.0); tLAJ = T(12.56); tCARR = T(12.96)
t2 = T(14.24); tCHAO = T(16.08); tSEM = T(17.56); tAFU = T(18.52); tCOM = T(19.24); tFIRMA = T(20.8)
t3 = T(21.52); tRUA = T(23.16); tCAM = T(23.92); tCAMADAS = T(24.96)
t4 = T(26.76); tTIRA = T(28.68); tPRAZO = T(30.36); tCUSTO = T(31.04); tOBRA = T(31.68)
t5 = T(32.24); tAGUA = T(34.08); tESG = T(34.4); tENE = T(34.96); tCORR = T(35.52)
tFIM = T(37.4); tFAC = T(39.4); tESC = T(41.32); tQUAL = T(42.76); tPORQ = T(43.8)
tROOF = tOBRA + 0.32
tPULSE0, tBURST = tQUAL + 0.08, tQUAL + 0.75
tXRAY = 0.55

# geometria (m)
SX, SZ = 3.5, -3.0
BX0, BX1, BY0, BY1, BH = -1.8, 1.8, -0.4, 2.4, 5.36
COLS = [(x, y) for x in (-1.7, 0.0, 1.7) for y in (-0.3, 2.3)]
CW = 0.13
FLOORS = [2.6, 5.2]
PZ0, PZ1 = -0.45, -2.6
RY0, RY1 = -3.5, -1.9
RL = [(-0.12, 0.0), (-0.47, -0.12), (-0.87, -0.47)]      # asfalto, base, sub-base (espessuras exageradas pra ler)
TANK = (0.7, 1.5, 1.3, 2.1, BH, BH + 0.62)
P_WATER = [[(1.25, 2.37, BH), (1.25, 2.37, 0.8), (0.5, 2.37, 0.8), (0.5, 2.37, 1.15)], [(1.25, 2.37, 3.55), (0.5, 2.37, 3.55), (0.5, 2.37, 3.95)]]
P_SEW = [[(0.85, 2.37, 3.0), (0.85, 2.37, 0.0)], [(0.85, 2.37, 0.0), (0.85, 2.37, -0.55), (0.85, -2.7, -1.0)]]
P_ELE = [[(-1.5, -0.3, 1.3), (-1.5, -0.3, 2.3), (-0.9, 1.0, 2.3), (0.9, 1.0, 2.3)], [(-1.5, -0.3, 2.3), (-1.5, -0.3, 4.9), (-0.9, 1.0, 4.9), (0.9, 1.0, 4.9)]]
LAMPS = [(-0.9, 1.0, 2.3), (0.9, 1.0, 2.3), (-0.9, 1.0, 4.9), (0.9, 1.0, 4.9)]

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def ease(u): return 1 - (1 - u) ** 3
def mix(a, b, u): return tuple(int(a[k] + (b[k] - a[k]) * u) for k in range(3))

# câmera: (t, yaw, pitch, escala, tx, ty, tz) — yaw sempre crescendo (2 voltas)
OPEN = (22, 27, 0, 0, -0.8)
KF = [(0, -35) + OPEN, (2.2, -12, 22, 27.5, 0, 0, -0.8),
      (tCINCO, 0, 20, 40, 0, 0.6, 2.2), (tE - 0.04, 8, 20, 41, 0, 0.6, 2.2),
      (tE + 0.16, 20, 22, 27, 0, 0, -0.8), (tULT - 0.05, 48, 22, 27.5, 0, 0, -0.8),
      (tULT + 0.15, 60, 20, 50, 0.3, 1.0, 2.9), (t1 - 0.07, 88, 20, 52, 0.3, 1.0, 2.9),
      (t1 + 0.13, 100, 20, 38, 0, 1.0, 2.5), (tPIL - 0.1, 125, 20, 39, 0, 1.0, 2.5),
      (tPIL + 0.1, 135, 24, 50, 0.1, 1.0, 3.3), (t2 - 0.05, 160, 24, 52, 0.1, 1.0, 3.3),
      (t2 + 0.15, 170, 16, 42, 0, 1.0, -1.0), (tSEM - 0.06, 200, 16, 44, 0, 1.0, -1.0),
      (tSEM + 0.14, 210, 20, 30, 0, 0.6, 1.2), (tCOM + 0.1, 232, 20, 31, 0, 0.6, 1.2),
      (tCOM + 0.3, 242, 16, 44, 0, 1.0, -1.1), (tFIRMA - 0.2, 255, 16, 45, 0, 1.0, -1.1),
      (tFIRMA, 265, 20, 30, 0, 0.6, 1.0), (t3 - 0.02, 272, 20, 30.5, 0, 0.6, 1.0),
      (t3 + 0.18, 330, 18, 34, 0, -2.0, 0.3), (tCAM - 0.25, 350, 18, 36, 0, -2.2, 0.3),
      (tCAM - 0.05, 356, 12, 60, 0.3, -3.0, -0.2), (t4 - 0.05, 373, 12, 62, 0.4, -3.0, -0.2),
      (t4 + 0.15, 390, 22, 34, 0, 1.0, 2.4), (tTIRA - 0.07, 410, 22, 34.5, 0, 1.0, 2.4),
      (tTIRA + 0.13, 420, 20, 39, 0, 1.0, 2.3), (t5 - 0.08, 470, 20, 40, 0, 1.0, 2.7),
      (t5 + 0.12, 485, 22, 36, 0.3, 1.2, 3.0), (tAGUA - 0.1, 505, 22, 37, 0.3, 1.2, 3.0),
      (tAGUA + 0.1, 520, 18, 52, 0.7, 1.9, 3.0), (tCORR - 0.1, 536, 18, 53, 0.7, 1.9, 3.0),
      (tCORR + 0.1, 545, 16, 44, 0.3, 1.4, 1.7), (tFIM - 0.05, 566, 16, 45, 0.3, 1.4, 1.7),
      (tFIM + 0.15, 585) + OPEN, (tQUAL, 655, 22, 27.5, 0, 0, -0.8),
      (tQUAL + 0.15, 662, 20, 30, 0, 0.6, 0.8), (tBURST + 0.2, 674, 20, 30.5, 0, 0.6, 0.8),
      (tBURST + 0.4, 680) + OPEN, (DE, 685) + OPEN, (DN + 1, 685) + OPEN]
CUTS = [KF[i + 1][0] for i in range(len(KF) - 1) if KF[i + 1][0] - KF[i][0] < 0.5 and KF[i][0] > 0 and KF[i + 1][0] < DE]
IMPACTS = [tXRAY, tCINCO, tAFU, tFIRMA, tROOF, tBURST]

def cam(t):
    for i in range(len(KF) - 1):
        a, b = KF[i], KF[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            if b[0] - a[0] < 0.5: u = ease(u)
            v = [a[k] + (b[k] - a[k]) * u for k in range(1, 7)]
            return dict(th=math.radians(v[0]), ph=math.radians(v[1]), s=v[2], tx=v[3], ty=v[4], tz=v[5])
    a = KF[-1]; return dict(th=math.radians(a[1]), ph=math.radians(a[2]), s=a[3], tx=a[4], ty=a[5], tz=a[6])

def proj(c, p, sh=(0, 0)):
    x, y, z = p[0] - c["tx"], p[1] - c["ty"], p[2] - c["tz"]
    ct, st = math.cos(c["th"]), math.sin(c["th"])
    xr, yr = x * ct - y * st, x * st + y * ct
    return (CX + c["s"] * xr + sh[0], CY - c["s"] * (z * math.cos(c["ph"]) + yr * math.sin(c["ph"])) + sh[1])

def depth(c, p):
    x, y, z = p[0] - c["tx"], p[1] - c["ty"], p[2] - c["tz"]
    return (x * math.sin(c["th"]) + y * math.cos(c["th"])) * math.cos(c["ph"]) - z * math.sin(c["ph"])

def vis(c, n):
    nyr = n[0] * math.sin(c["th"]) + n[1] * math.cos(c["th"])
    return -nyr * math.cos(c["ph"]) + n[2] * math.sin(c["ph"]) > 1e-6

def shade(c, n, col):
    if n[2] > 0.5: k = 1.0
    elif n[2] < -0.5: k = 0.55
    else: k = 0.66 + 0.2 * (n[0] * math.cos(c["th"]) - n[1] * math.sin(c["th"]))
    return tuple(int(cl(v * k, 0, 255)) for v in col)

DARK = (26, 28, 36)
def box_faces(b):
    x0, x1, y0, y1, z0, z1 = b
    return [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0)),
            ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (-1, 0, 0)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (1, 0, 0)),
            ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1))]

def box(d, c, b, col, alpha=255, which="front", sh=(0, 0), top=None, tf=None, outline=True):
    for f in box_faces(b):
        n = f[4]
        if vis(c, n) == (which == "front"):
            pts = [tf(p) for p in f[:4]] if tf else f[:4]
            pp = [proj(c, p, sh) for p in pts]
            d.polygon(pp, fill=shade(c, n, top if (top and n[2] > 0.5) else col) + (alpha,), outline=(DARK + (min(255, alpha + 80),) if outline else None))

def emit_box(L, d, c, b, col, alpha=255, seg=0.7, sh=(0, 0), tf=None, top=None):
    x0, x1, y0, y1, z0, z1 = b
    def cells(a0, a1):
        n = max(1, int(math.ceil((a1 - a0) / seg - 1e-6)))
        return [(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n)]
    for n, ax, v in (((0, -1, 0), "y", y0), ((0, 1, 0), "y", y1), ((-1, 0, 0), "x", x0), ((1, 0, 0), "x", x1), ((0, 0, 1), "z", z1), ((0, 0, -1), "z", z0)):
        if not vis(c, n): continue
        fill = shade(c, n, top if (top and n[2] > 0.5) else col) + (alpha,)
        if ax == "y": A, B = cells(x0, x1), cells(z0, z1); mk = lambda a, b_: (a, v, b_)
        elif ax == "x": A, B = cells(y0, y1), cells(z0, z1); mk = lambda a, b_: (v, a, b_)
        else: A, B = cells(x0, x1), cells(y0, y1); mk = lambda a, b_: (a, b_, v)
        for (a0, a1) in A:
            for (b0, b1) in B:
                pts = [mk(a0, b0), mk(a1, b0), mk(a1, b1), mk(a0, b1)]
                if tf: pts = [tf(p) for p in pts]
                pp = [proj(c, p, sh) for p in pts]
                ctr = tuple(sum(p[k] for p in pts) / 4 for k in range(3))
                L.append((depth(c, ctr), lambda pp=pp, fill=fill: d.polygon(pp, fill=fill)))

def partial3(pts, g):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(L) * cl(g); out = [pts[0]]
    for i, l in enumerate(L):
        if tot >= l - 1e-9: out.append(pts[i + 1]); tot -= l
        else:
            u = tot / max(l, 1e-6); out.append(tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * u for k in range(3))); break
    return out

def emit_line(L, d, c, pts, g, col, w=2, sh=(0, 0), tf=None, seg=0.45, alpha=255, bias=0.25):
    if g <= 0: return
    P = partial3(pts, g)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; n = max(1, int(math.dist(a, b) / seg + 0.999))
        for k in range(n):
            p = tuple(a[j] + (b[j] - a[j]) * k / n for j in range(3)); q = tuple(a[j] + (b[j] - a[j]) * (k + 1) / n for j in range(3))
            if tf: p, q = tf(p), tf(q)
            A, B = proj(c, p, sh), proj(c, q, sh); m = tuple((p[j] + q[j]) / 2 for j in range(3))
            def fn(A=A, B=B):
                d.line([A, B], fill=DARK + (alpha,), width=w + 2); d.line([A, B], fill=col + (alpha,), width=w)
            L.append((depth(c, m) - bias, fn))

def emit_dots(L, d, c, a, b, t, sh=(0, 0), speed=1.6, gap=0.45, col=YEL, tf=None, r=1):
    Ln = math.dist(a, b); off = (t * speed) % gap
    while off < Ln:
        u = off / Ln; p = tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
        if tf: p = tf(p)
        q = proj(c, p, sh)
        L.append((depth(c, p) - 0.06, lambda q=q: d.rectangle([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col + (255,), outline=DARK + (255,) if r > 1 else None)))
        off += gap

def flush(L):
    L.sort(key=lambda e: -e[0])
    for _, fn in L: fn()
    L.clear()

def pline(d, c, pts, g, col, w, sh=(0, 0), alpha=255, tf=None):
    if g <= 0: return
    P = [proj(c, tf(p) if tf else p, sh) for p in partial3(pts, g)]
    if len(P) > 1:
        d.line(P, fill=DARK + (alpha,), width=w + 2); d.line(P, fill=col + (alpha,), width=w)

def arrow2(d, A, B, col, w=2, hl=6):
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [B, (B[0] - hl * math.cos(ang - 0.5), B[1] - hl * math.sin(ang - 0.5)), (B[0] - hl * math.cos(ang + 0.5), B[1] - hl * math.sin(ang + 0.5))]
    d.line([A, B], fill=DARK + (255,), width=w + 2); d.polygon(tri, fill=col + (255,), outline=DARK + (255,))
    d.line([A, (B[0] - 3 * math.cos(ang), B[1] - 3 * math.sin(ang))], fill=col + (255,), width=w)

def arrow(d, c, a, b, col, sh, w=2, tf=None):
    if tf: a, b = tf(a), tf(b)
    arrow2(d, proj(c, a, sh), proj(c, b, sh), col, w)

# ---------- cenário ----------
def sky(im):
    d = ImageDraw.Draw(im)
    for i in range(12):
        u = i / 11; d.rectangle([0, i * 40, LW, i * 40 + 40], fill=(int(20 + 95 * u), int(88 + 85 * u), int(205 + 30 * u)))
def clouds(d, c):
    off = int(math.degrees(c["th"]) * 0.8)
    for (x, y, w) in [(40, 60, 26), (190, 110, 34), (120, 30, 22), (230, 200, 28), (10, 170, 24), (150, 420, 30), (60, 380, 22)]:
        x = (x + off) % (LW + 40) - 20
        d.rectangle([x, y, x + w, y + 5], fill=(240, 246, 255)); d.rectangle([x + 5, y - 4, x + w - 7, y], fill=(255, 255, 255))

LAYERS = [(0.0, -0.9, (128, 84, 48)), (-0.9, -1.9, (110, 70, 40)), (-1.9, SZ, (92, 60, 36))]
PEB = None
def soil(d, c, sh):
    global PEB
    for (z1, z0, col) in LAYERS:
        box(d, c, (-SX, SX, -SX, SX, z0, z1), col, 255, "back", sh)
    if PEB is None:
        r = random.Random(3); PEB = []
        for _ in range(150):
            x, y, z = r.uniform(-SX, SX), r.choice([-SX, SX]), r.uniform(SZ + 0.1, -0.1)
            if r.random() < 0.5: x, y = r.choice([-SX, SX]), r.uniform(-SX, SX)
            n = (0, -1 if y < 0 else 1, 0) if abs(y) == SX else (-1 if x < 0 else 1, 0, 0)
            PEB.append(((x, y, z), n))
    for p, n in PEB:
        if not vis(c, n): d.point(proj(c, p, sh), fill=(70, 46, 28, 255))

def soil_front(d, c, sh, ga):
    for (z1, z0, col) in LAYERS:
        box(d, c, (-SX, SX, -SX, SX, z0, z1), col, 30, "front", sh, outline=False)
    d.polygon([proj(c, p, sh) for p in [(-SX, -SX, 0), (SX, -SX, 0), (SX, SX, 0), (-SX, SX, 0)]], fill=(86, 170, 70, ga))
    for (a, b) in [((-SX, -SX, 0), (SX, -SX, 0)), ((SX, -SX, 0), (SX, SX, 0)), ((SX, SX, 0), (-SX, SX, 0)), ((-SX, SX, 0), (-SX, -SX, 0))]:
        pline(d, c, [a, b], 1, (96, 190, 78), 2, sh)

def cyl(d, c, x, y, z0, z1, r, col, alpha, sh):
    b, t_ = proj(c, (x, y, z0), sh), proj(c, (x, y, z1), sh)
    rx = c["s"] * r; ry = c["s"] * r * math.sin(c["ph"])
    bot = [(b[0] + rx * math.cos(a), b[1] + ry * math.sin(a)) for a in np.linspace(math.pi, 0, 10)]
    d.polygon([(t_[0] - rx, t_[1])] + bot + [(t_[0] + rx, t_[1])], fill=col + (alpha,))
    dk = tuple(int(v * 0.72) for v in col)
    bot2 = [(b[0] + rx * math.cos(a), b[1] + ry * math.sin(a)) for a in np.linspace(math.acos(0.35), 0, 5)]
    d.polygon([(t_[0] + rx * 0.35, t_[1])] + bot2 + [(t_[0] + rx, t_[1])], fill=dk + (alpha,))
    d.line([(t_[0] - rx, t_[1])] + bot + [(t_[0] + rx, t_[1])], fill=DARK + (min(255, alpha + 60),), width=1)

GRAY = (124, 127, 136)
def road(d, c, sh, e):
    asf, crb = mix((70, 72, 80), (52, 54, 62), e), (188, 190, 196)
    d.polygon([proj(c, p, sh) for p in [(-SX, RY0, 0), (SX, RY0, 0), (SX, RY1, 0), (-SX, RY1, 0)]], fill=asf + (255,))
    d.polygon([proj(c, p, sh) for p in [(-SX, RY1, 0), (SX, RY1, 0), (SX, RY1 + 0.16, 0), (-SX, RY1 + 0.16, 0)]], fill=crb + (255,))
    x = -SX + 0.25
    while x < SX - 0.4:
        d.polygon([proj(c, p, sh) for p in [(x, -2.74, 0), (x + 0.45, -2.74, 0), (x + 0.45, -2.66, 0), (x, -2.66, 0)]], fill=(240, 240, 230, 255)); x += 0.9

def truck(L, d, c, sh, x, k, e):
    if k <= 0: return
    y0, y1 = -2.7 - 0.36 * k, -2.7 + 0.36 * k
    cab = mix(GRAY, (250, 140, 40), e); bau = mix((150, 152, 160), (232, 234, 240), e)
    for wx in (-0.55, 0.52):
        emit_box(L, d, c, (x + wx - 0.17 * k, x + wx + 0.17 * k, y0 - 0.02, y1 + 0.02, 0, 0.3 * k), (34, 36, 44), 255, 2, sh)
    emit_box(L, d, c, (x - 0.85 * k, x + 0.85 * k, y0, y1, 0.2 * k, 0.34 * k), (60, 62, 72), 255, 2, sh)
    emit_box(L, d, c, (x - 0.85 * k, x + 0.2 * k, y0, y1, 0.34 * k, 1.05 * k), bau, 255, 2, sh)
    emit_box(L, d, c, (x + 0.26 * k, x + 0.85 * k, y0, y1, 0.34 * k, 0.86 * k), cab, 255, 2, sh)
    emit_box(L, d, c, (x + 0.6 * k, x + 0.86 * k, y0 + 0.05, y1 - 0.05, 0.6 * k, 0.8 * k), (150, 210, 250), 255, 2, sh)

def truck_state(t):
    # (x, escala)
    if t < 2.5: return (-3.0 + 2.3 * t, min(1.0, ramp(t, 2.3, 2.5) * -1 + 1) if t > 2.3 else 1.0)
    if t3 + 0.1 <= t < t4 + 1.0:
        if t < tCAM - 0.1: return (-3.0 + 3.2 * ease(ramp(t, t3 + 0.1, tCAM - 0.1)), ease(ramp(t, t3 + 0.1, t3 + 0.3)))
        if t < t4: return (0.2, 1.0)
        return (0.2 + 2.6 * ramp(t, t4, t4 + 0.8), 1 - ramp(t, t4 + 0.8, t4 + 1.0))
    if tFIM + 0.2 <= t < tQUAL: return (-3.0 + 5.6 * ramp(t, tFIM + 0.2, tQUAL - 0.2), ease(ramp(t, tFIM + 0.2, tFIM + 0.4)) * (1 - ramp(t, tQUAL - 0.2, tQUAL)))
    if t >= tBURST + 0.4: return (-3.0, ease(ramp(t, tBURST + 0.4, tBURST + 0.6)))
    return (0, 0)

WIN = {  # janelas por face: (eixo fixo, lista de (a0, a1, z0, z1, porta?))
    (0, -1, 0): [(-1.25, -0.65, 1.0, 1.9, 0), (-0.28, 0.28, 0.0, 1.9, 1), (0.65, 1.25, 1.0, 1.9, 0), (-1.25, -0.65, 3.6, 4.5, 0), (-0.3, 0.3, 3.6, 4.5, 0), (0.65, 1.25, 3.6, 4.5, 0)],
    (0, 1, 0): [(-1.25, -0.65, 1.0, 1.9, 0), (0.65, 1.25, 1.0, 1.9, 0), (-1.25, -0.65, 3.6, 4.5, 0), (0.65, 1.25, 3.6, 4.5, 0)],
    (-1, 0, 0): [(0.1, 0.7, 1.0, 1.9, 0), (1.3, 1.9, 1.0, 1.9, 0), (0.1, 0.7, 3.6, 4.5, 0), (1.3, 1.9, 3.6, 4.5, 0)],
    (1, 0, 0): [(0.1, 0.7, 1.0, 1.9, 0), (1.3, 1.9, 1.0, 1.9, 0), (0.1, 0.7, 3.6, 4.5, 0), (1.3, 1.9, 3.6, 4.5, 0)]}
WALL = (242, 214, 128)
def windows(d, c, sh, hz, a, tf, lit):
    for n, lst in WIN.items():
        if not vis(c, n): continue
        for (a0, a1, z0, z1, door) in lst:
            if z1 > hz + 1e-6: continue
            if n[1] != 0: v = BY0 - 0.01 if n[1] < 0 else BY1 + 0.01; pts = [(a0, v, z0), (a1, v, z0), (a1, v, z1), (a0, v, z1)]
            else: v = BX0 - 0.01 if n[0] < 0 else BX1 + 0.01; pts = [(v, a0, z0), (v, a1, z0), (v, a1, z1), (v, a0, z1)]
            if tf: pts = [tf(p) for p in pts]
            col = (150, 96, 52) if door else ((255, 232, 120) if lit else (120, 196, 240))
            d.polygon([proj(c, p, sh) for p in pts], fill=shade(c, n, col) + (max(30, int(a * (1.0 if not lit or door else 1.0))),), outline=DARK + (min(255, a + 60),))

CRK = {(1, 0, 0): [(0.0, 0.2), (0.35, 0.2), (0.35, 0.9), (0.75, 0.9), (0.75, 1.7), (1.15, 1.7), (1.15, 2.6), (1.55, 2.6), (1.55, 3.5), (1.9, 3.5), (1.9, 4.2)],
       (0, 1, 0): [(-1.5, 0.15), (-1.1, 0.15), (-1.1, 0.95), (-0.7, 0.95), (-0.7, 1.8), (-0.25, 1.8), (-0.25, 2.7), (0.2, 2.7), (0.2, 3.5), (0.6, 3.5), (0.6, 4.3)],
       (-1, 0, 0): [(2.0, 0.2), (1.6, 0.2), (1.6, 1.0), (1.2, 1.0), (1.2, 1.9), (0.8, 1.9), (0.8, 2.8), (0.4, 2.8), (0.4, 3.7), (0.1, 3.7)],
       (0, -1, 0): [(1.5, 0.15), (1.1, 0.15), (1.1, 0.95), (0.7, 0.95), (0.7, 1.8), (0.4, 1.8), (0.4, 2.7), (0.0, 2.7), (0.0, 3.5), (-0.5, 3.5), (-0.5, 4.2)]}
def cracks(d, c, sh, lvl, alpha, tf):
    if lvl <= 0: return
    for n, lst in CRK.items():
        if not vis(c, n): continue
        if n[1] != 0: v = BY0 - 0.02 if n[1] < 0 else BY1 + 0.02; pts = [(a, v, z) for a, z in lst]
        else: v = BX0 - 0.02 if n[0] < 0 else BX1 + 0.02; pts = [(v, a, z) for a, z in lst]
        P = [proj(c, tf(p) if tf else p, sh) for p in partial3(pts, lvl)]
        if len(P) > 1:
            d.line(P, fill=(255, 60, 60, alpha // 2), width=4); d.line(P, fill=(120, 0, 10, alpha), width=2)

BLQ = None
def bloquinho():
    im = Image.new("RGBA", (12, 19), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([1, 0, 10, 3], fill=(245, 130, 30)); d.rectangle([0, 3, 11, 4], fill=(215, 100, 20))
    d.rectangle([1, 5, 10, 9], fill=(255, 205, 160))
    for ex in (2, 7):
        d.rectangle([ex, 5, ex + 2, 8], fill=(255, 255, 255)); d.rectangle([ex + 1, 6, ex + 1, 7], fill=(20, 20, 30))
    d.rectangle([0, 10, 11, 14], fill=(250, 215, 40)); d.rectangle([0, 12, 11, 12], fill=(200, 200, 210))
    d.rectangle([1, 15, 4, 18], fill=(90, 95, 105)); d.rectangle([7, 15, 10, 18], fill=(90, 95, 105))
    return im.resize((24, 38), Image.NEAREST)

PART = {}
def particles(d, key, t0, t, origin, col, n=26, seed=1, life=1.2, spread=70):
    dt = t - t0
    if dt < 0 or dt > life: return
    if key not in PART:
        r = random.Random(seed); PART[key] = [(r.uniform(-spread, spread), r.uniform(-120, -10), r.choice([1, 2, 2, 3])) for _ in range(n)]
    for (vx, vy, sz) in PART[key]:
        x, y = origin[0] + vx * dt, origin[1] + vy * dt + 160 * dt * dt
        d.rectangle([x, y, x + sz, y + sz], fill=col + (int(255 * (1 - dt / life)),))

# ---------- estado ----------
NROWS = 20
def roulette(t):
    if tESC <= t < tQUAL: return int((t - tESC) / 0.2) % 5
    return -1

def state(t):
    s = {}
    # raio-x das paredes
    if t < tXRAY: ax = 255
    elif t < t1: ax = int(255 - 195 * ramp(t, tXRAY, tXRAY + 0.4))
    elif t < tSEM: ax = int(60 - 22 * ramp(t, t1, t1 + 0.3))
    elif t < tCOM: ax = int(38 + 217 * ramp(t, tSEM, tSEM + 0.22))
    elif t < t4: ax = int(255 - 195 * ramp(t, tCOM + 0.1, tCOM + 0.45))
    elif t < tTIRA: ax = int(60 * (1 - ramp(t, t4, t4 + 0.3)))
    elif t < t5 + 0.25: ax = 255
    elif t < tPORQ + 0.05: ax = int(255 - 195 * ramp(t, t5 + 0.25, t5 + 0.65))
    else: ax = int(60 + 195 * ramp(t, tPORQ + 0.05, tPORQ + 0.4))
    s["ax"] = ax
    rows = NROWS
    if t4 <= t < tTIRA: rows = NROWS if ax > 0 else 0
    elif tTIRA <= t < tROOF: rows = int((NROWS - 0.001) * ramp(t, tTIRA + 0.05, tROOF - 0.15)) + (1 if t >= tTIRA + 0.05 else 0)
    s["rows"] = min(NROWS, rows); s["roof"] = not (tTIRA <= t < tROOF)
    s["roofdrop"] = 1.6 * (1 - ease(ramp(t, tROOF - 0.3, tROOF))) if tROOF - 0.3 <= t < tROOF else 0.0
    # afunda / firma
    k = ease(ramp(t, tAFU, tAFU + 0.35)) * (1 - ease(ramp(t, tCOM + 0.75, tFIRMA))) if tAFU <= t < tFIRMA + 0.01 else 0.0
    s["sink"], s["tilt"] = 0.5 * k, 5.5 * k
    s["crk"] = ramp(t, tAFU + 0.02, tAFU + 0.4) if tAFU <= t < tFIRMA else 0.0
    s["crka"] = int(255 * (1 - ramp(t, tCOM + 0.7, tFIRMA))) if t >= tAFU else 0
    # fundação
    if tSEM <= t < tCOM + 0.1: g = 1 - ramp(t, tSEM, tSEM + 0.2)
    elif tCOM + 0.1 <= t < tFIRMA: g = ease(ramp(t, tCOM + 0.1, tCOM + 1.0))
    else: g = 1.0
    s["geo"] = g
    s["react"] = (tFIRMA <= t < t3) or (tBURST <= t < DE)
    # instalações
    on5 = t5 <= t < tPORQ + 0.4
    s["tank"] = (1.6 * (1 - ease(ramp(t, t5 + 0.55, t5 + 0.85))), 1.0) if t5 + 0.55 <= t < tPORQ + 0.05 else ((0, 1 - ramp(t, tPORQ + 0.05, tPORQ + 0.3)) if tPORQ + 0.05 <= t < tPORQ + 0.3 else None)
    s["gW"] = ramp(t, tAGUA, tAGUA + 0.5) if on5 else 0.0
    s["gS"] = ramp(t, tESG, tESG + 0.6) if on5 else 0.0
    s["gE"] = ramp(t, tENE, tENE + 0.55) if on5 else 0.0
    s["lit"] = on5 and t >= tENE + 0.55
    s["flow"] = on5 and t >= tAGUA + 0.4
    # ênfase por área: 0 estrutura, 1 geotecnia, 2 estradas, 3 construção, 4 instalações
    e = [1.0] * 5
    lo = 0.22
    if t1 <= t < t2: e = [1, lo, lo, 1, 1]
    elif t2 <= t < t3: e = [0.35, 1, lo, 1, 1]
    elif t3 <= t < t4: e = [lo, lo, 1, 1, 1]
    elif t4 <= t < t5: e = [0.55, lo, lo, 1, 1]
    elif t5 <= t < tFIM: e = [lo, lo, lo, 1, 1]
    r = roulette(t)
    if r >= 0: e = [1.0 if i == r else 0.3 for i in range(5)]
    s["e"] = e; s["rl"] = r
    s["ga"] = 34 if (t2 <= t < t3) else 64
    s["load"] = tCARR <= t < t2
    s["dots"] = (t < t2 or t >= tFIM) and ax < 250
    s["cone"] = ramp(t, tCAM + 0.05, tCAM + 0.6) if tCAM <= t < t4 else 0.0
    s["pulse"] = ramp(t, tPULSE0, tBURST) if tPULSE0 <= t < tBURST else 0.0
    return s

def tf_build(st):
    dz, a = st["sink"], math.radians(st["tilt"])
    if dz == 0 and a == 0: return None
    ca, sa = math.cos(a), math.sin(a)
    return lambda p: (p[0] * ca + p[2] * sa, p[1], -p[0] * sa + p[2] * ca - dz)

def render_scene(t, c, st, blq=True, shake=True, flash=True):
    im = Image.new("RGB", (LW, LH)); sky(im); d = ImageDraw.Draw(im, "RGBA"); clouds(d, c)
    sh = (0, 0)
    if shake:
        for ti in IMPACTS:
            if 0 <= t - ti < 0.45:
                k = (1 - (t - ti) / 0.45) * (5 if ti in (tAFU, tBURST) else 3); sh = (math.sin(t * 90) * k, math.cos(t * 70) * k)
    e = st["e"]; ax = st["ax"]; xr = ax < 250; tf = tf_build(st); L = []
    soil(d, c, sh)
    # --- subsolo ---
    rc = [mix(GRAY, (58, 60, 68), e[2]), mix((140, 138, 134), (240, 150, 50), e[2]), mix((150, 146, 138), (252, 204, 120), e[2])]
    for (z0, z1), col in zip(RL, rc):
        emit_box(L, d, c, (-SX, SX, RY0, RY1, z0, z1), col, 255, 1.2, sh)
    g = st["geo"]
    if g > 0.02:
        ga = int(255 * min(1, g * 4)); cb = mix((130, 124, 116), (56, 168, 78), e[1]); cp = mix((140, 134, 126), (84, 214, 104), e[1])
        for (x, y) in COLS:
            L.append((depth(c, (x, y, PZ0 - 1.0)), lambda x=x, y=y: cyl(d, c, x, y, PZ0 + (PZ1 - PZ0) * g, PZ0, 0.16, cp, ga, sh)))
            L.append((depth(c, (x, y, -0.2)) - 0.3, lambda x=x, y=y: box(d, c, (x - 0.3, x + 0.3, y - 0.3, y + 0.3, PZ0, 0.0), cb, ga, "front", sh)))
            if st["dots"] and xr: emit_dots(L, d, c, (x, y, PZ0), (x, y, PZ1), t, sh, 1.6, 0.5)
    if st["gS"] > 0:
        emit_line(L, d, c, [(-SX, -2.7, -1.0), (SX, -2.7, -1.0)], st["gS"], (240, 240, 230), 4, sh)
        gs2 = cl(st["gS"] * 2 - 1)
        emit_line(L, d, c, P_SEW[1], gs2, (240, 240, 230), 3, sh)
        if st["flow"] and gs2 >= 1: emit_dots(L, d, c, P_SEW[1][1], P_SEW[1][2], t, sh, 1.2, 0.5, (150, 110, 70))
    flush(L)
    if st["react"]:
        k = 3 * math.sin(t * 12)
        for (x, y) in COLS:
            p = proj(c, (x, y, PZ1), sh); arrow2(d, (p[0], p[1] + 20 + k), (p[0], p[1] + 5), GREEN, 2)
    soil_front(d, c, sh, st["ga"])
    road(d, c, sh, e[2])
    cn = st["cone"]
    if cn > 0:
        tx_ = truck_state(t)[0]
        for wx in (-0.55, 0.52):
            x = tx_ + wx; zb = -0.87 * cn; wd = 0.17 + 0.62 * cn
            d.polygon([proj(c, p, sh) for p in [(x - 0.17, RY0 - 0.01, 0), (x + 0.17, RY0 - 0.01, 0), (x + wd, RY0 - 0.01, zb), (x - wd, RY0 - 0.01, zb)]], fill=(240, 50, 50, 105), outline=(120, 0, 10, 255))
            arrow(d, c, (x, RY0 - 0.02, 0.0), (x, RY0 - 0.02, -0.3 - 0.05 * math.sin(t * 10)), RED, sh, 2)
            if cn >= 1:
                for dx in (-0.5, 0.0, 0.5):
                    arrow(d, c, (x + dx, RY0 - 0.02, -1.35 + 0.04 * math.sin(t * 12)), (x + dx, RY0 - 0.02, -0.95), GREEN, sh, 1)
    # --- acima do solo ---
    TL = []; tx_, tk = truck_state(t)
    truck(TL, d, c, sh, tx_, tk, e[2])
    tfirst = depth(c, (tx_, -2.7, 0.5)) > depth(c, (0, 1.0, 2.6))
    if tfirst: flush(TL)
    rows = st["rows"]; hz = BH * rows / NROWS
    wallb = (BX0, BX1, BY0, BY1, 0, hz)
    wa = ax
    if rows > 0 and wa > 0:
        inner = (196, 168, 96) if not xr else WALL
        for f in box_faces(wallb):
            n = f[4]
            if not vis(c, n) and n[2] == 0:
                pts = [tf(p) for p in f[:4]] if tf else f[:4]
                d.polygon([proj(c, p, sh) for p in pts], fill=shade(c, (-n[0], -n[1], 0), inner) + (min(120, wa) if xr else 255,))
    if xr or rows < NROWS or not st["roof"]:
        cc = mix(GRAY, (84, 150, 250), e[0]); cbm = mix((136, 139, 148), (112, 176, 255), e[0]); csl = mix((150, 153, 162), (156, 204, 255), e[0])
        if t4 <= t < t5: cc, cbm, csl = (150, 152, 160), (164, 166, 174), (180, 182, 190)
        sa = 105 if t5 + 0.3 <= t < tFIM else 255
        for (x, y) in COLS:
            emit_box(L, d, c, (x - CW, x + CW, y - CW, y + CW, 0, 5.2), cc, sa, 0.65, sh, tf)
            if st["dots"]: emit_dots(L, d, c, (x, y - CW - 0.02, 5.2), (x, y - CW - 0.02, 0), t, sh, 1.6, 0.5, YEL, tf)
        for zf in FLOORS:
            zr = st["roofdrop"] if zf > 5 else 0.0
            if zf > 5 and tTIRA <= t < tROOF - 0.3: continue
            for y in (-0.3, 2.3): emit_box(L, d, c, (-1.7, 1.7, y - 0.1, y + 0.1, zf - 0.28 + zr, zf + zr), cbm, sa, 0.6, sh, tf)
            for x in (-1.7, 0.0, 1.7): emit_box(L, d, c, (x - 0.1, x + 0.1, -0.3, 2.3, zf - 0.28 + zr, zf + zr), cbm, sa, 0.6, sh, tf)
            emit_box(L, d, c, (BX0 + 0.02, BX1 - 0.02, BY0 + 0.02, BY1 - 0.02, zf + zr, zf + 0.13 + zr), csl, min(sa, 255 if zf < 5 or not xr else 235), 0.6, sh, tf)
        if xr:
            for pl in P_WATER: emit_line(L, d, c, pl, st["gW"], (60, 170, 255), 3, sh)
            emit_line(L, d, c, P_SEW[0], cl(st["gS"] * 2), (240, 240, 230), 3, sh)
            for pl in P_ELE: emit_line(L, d, c, pl, st["gE"], (255, 214, 60), 2, sh)
            if st["gE"] > 0: L.append((depth(c, (-1.5, -0.3, 1.3)) - 0.1, lambda: box(d, c, (-1.62, -1.38, -0.36, -0.24, 1.0, 1.4), (255, 214, 60), 255, "front", sh)))
            if st["flow"]:
                emit_dots(L, d, c, P_WATER[0][0], P_WATER[0][1], t, sh, 1.8, 0.5, (190, 230, 255))
                emit_dots(L, d, c, P_WATER[1][0], P_WATER[1][1], t, sh, 1.4, 0.3, (190, 230, 255))
                emit_dots(L, d, c, P_SEW[0][0], P_SEW[0][1], t, sh, 1.3, 0.5, (150, 110, 70))
            for lp in LAMPS:
                if st["gE"] > 0.6:
                    q = proj(c, lp, sh); on = st["lit"]
                    def fn(q=q, on=on):
                        if on: d.ellipse([q[0] - 6, q[1] - 5, q[0] + 6, q[1] + 7], fill=(255, 240, 150, 90))
                        d.rectangle([q[0] - 2, q[1], q[0] + 2, q[1] + 3], fill=(255, 236, 120, 255) if on else (120, 120, 110, 255), outline=DARK + (255,))
                    L.append((depth(c, lp) - 0.1, fn))
        flush(L)
    if rows > 0 and wa > 0:
        for f in box_faces(wallb):
            n = f[4]
            if vis(c, n) and (n[2] == 0 or (st["roof"] and rows == NROWS)):
                pts = [tf(p) for p in f[:4]] if tf else f[:4]
                col = (198, 194, 186) if n[2] > 0 else WALL
                d.polygon([proj(c, p, sh) for p in pts], fill=shade(c, n, col) + (wa,), outline=DARK + (min(255, wa + 90),))
        windows(d, c, sh, hz, wa, tf, st["lit"])
        if not xr and rows < NROWS:      # fiadas de bloco aparecendo
            for kz in range(1, rows + 1):
                z = BH * kz / NROWS
                for n, a, b in (((0, -1, 0), (BX0, BY0 - 0.005, z), (BX1, BY0 - 0.005, z)), ((0, 1, 0), (BX0, BY1 + 0.005, z), (BX1, BY1 + 0.005, z)), ((-1, 0, 0), (BX0 - 0.005, BY0, z), (BX0 - 0.005, BY1, z)), ((1, 0, 0), (BX1 + 0.005, BY0, z), (BX1 + 0.005, BY1, z))):
                    if vis(c, n): d.line([proj(c, a, sh), proj(c, b, sh)], fill=(170, 140, 70, 255), width=1)
    cracks(d, c, sh, st["crk"], st["crka"], tf)
    tk_ = st["tank"]
    if tk_ and tk_[1] > 0.02:
        dz, k = tk_; x0, x1, y0, y1, z0, z1 = TANK; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        box(d, c, (mx - (mx - x0) * k, mx + (x1 - mx) * k, my - (my - y0) * k, my + (y1 - my) * k, z0 + dz, z0 + dz + (z1 - z0) * k), (70, 160, 250), 240, "front", sh)
    if st["load"]:
        lz = 0.1 * math.sin(t * 9)
        for (x, y) in ((-1.2, 1.0), (0.0, 1.0), (1.2, 1.0)):
            arrow(d, c, (x, y, BH + 1.25 + lz), (x, y, BH + 0.1 + lz), RED, sh, 3)
    if not tfirst: flush(TL)
    # pulso final: desce pelo pilar da frente e estoura no solo
    u = st["pulse"]
    if 0 < u < 1:
        z = BH + 0.5 + (PZ1 - BH - 0.5) * u; q = proj(c, (0, -0.3, z), sh); r_ = 4
        d.ellipse([q[0] - r_ - 3, q[1] - r_ - 3, q[0] + r_ + 3, q[1] + r_ + 3], fill=(255, 240, 150, 120))
        d.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=YEL + (255,), outline=DARK + (255,))
    if tBURST <= t < DE:
        for i, (x, y) in enumerate(COLS):
            particles(d, "gb%d" % i, tBURST, t, proj(c, (x, y, PZ1), sh), GREEN, 16, 20 + i, 0.9, 70)
    base = proj(c, (0, 1.0, 0.1), sh)
    particles(d, "du1", tAFU, t, base, (150, 130, 100), 40, 2, 1.1, 110)
    particles(d, "du2", tAFU + 0.05, t, base, (230, 60, 60), 16, 6, 0.9, 90)
    if tFIRMA <= t < tFIRMA + 1:
        for i, (x, y) in enumerate(COLS):
            particles(d, "gf%d" % i, tFIRMA, t, proj(c, (x, y, PZ1), sh), GREEN, 10, 40 + i, 0.8, 50)
    particles(d, "rf", tROOF, t, proj(c, (0, 1.0, BH), sh), (240, 220, 150), 30, 9, 0.9, 100)
    particles(d, "xr", tXRAY, t, proj(c, (0, 1.0, 3.0), sh), (255, 255, 255), 26, 12, 0.7, 110)
    if blq:
        global BLQ
        BLQ = BLQ or bloquinho(); j = 0
        for ti in IMPACTS:
            if 0 <= t - ti < 0.4: j = int(10 * math.sin(math.pi * (t - ti) / 0.4))
        if tTIRA <= t < tROOF: j = int(4 * abs(math.sin(t * 14)))
        ct, s_ = math.cos(c["th"]), math.sin(c["th"]); xr_, yr_ = -2.3, -2.5
        p = proj(c, (xr_ * ct + yr_ * s_, -xr_ * s_ + yr_ * ct, 0), sh)
        x = int(cl(p[0] - 12, 4, 60)); y = int(cl(p[1] - 38, 70, 318))
        im.paste(BLQ, (x, y - j), BLQ)
    if flash:
        fl = 0
        for ti in CUTS:
            if 0 <= t - ti < 0.1: fl = max(fl, 60)
        for ti in IMPACTS:
            if 0 <= t - ti < 0.12: fl = max(fl, 150)
        if fl: d.rectangle([0, 0, LW, LH], fill=(255, 255, 255, fl))
    return im

# ---------- textos (resolução cheia) ----------
KW = {"estrutura.": BLUE, "esqueleto.": BLUE, "pilar,": BLUE, "viga": BLUE, "laje": BLUE,
      "geotecnia.": GREEN, "chão.": GREEN, "fundação": GREEN, "firma.": GREEN, "afunda!": RED,
      "estradas.": ORANGE, "rua": ORANGE, "caminhão": ORANGE, "camadas": ORANGE, "asfalto.": ORANGE,
      "construção": YEL, "civil.": YEL, "prazo,": YEL, "custo": YEL, "obra.": YEL, "papel:": YEL,
      "instalações.": LILAC, "água,": (110, 190, 255), "esgoto": (236, 236, 226), "energia": (255, 214, 60), "parede.": LILAC,
      "5!": YEL, "5": YEL, "1:": BLUE, "2:": GREEN, "3:": ORANGE, "4:": YEL, "5:": LILAC, "áreas,": YEL, "diploma": YEL, "sua?": YEL, "última,": LILAC, "porque...": YEL}
BLOCKS, cur = [], []
for w in WORDS:
    txt = " ".join(x["w"] for x in cur + [w])
    if cur and (len(cur) >= 3 or len(txt) > 16 or cur[-1]["w"][-1] in ".!?:,"):
        BLOCKS.append(cur); cur = []
    cur.append(w)
BLOCKS.append(cur)

def otext(d, xy, s, f, fill, sw=6, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)
def fit(d, s, sz, wg, maxw=900):
    while sz > 20 and d.textlength(s, font=font(sz, wg)) > maxw: sz -= 2
    return sz

def legend(d, t):
    if t >= DE: return
    for bi, b in enumerate(BLOCKS):
        end = BLOCKS[bi + 1][0]["s"] if bi + 1 < len(BLOCKS) else b[-1]["e"] + 0.3
        if b[0]["s"] - 0.03 <= t < min(end, b[-1]["e"] + 0.6):
            f = font(78, 800); ws = [x["w"].upper() for x in b]; sp = 22
            wd = [d.textlength(x, font=f) for x in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
            for k, x_ in enumerate(b):
                if t >= x_["s"] - 0.03:
                    u = cl((t - x_["s"] + 0.03) / 0.12); sz = int(78 * (0.7 + 0.3 * u))
                    otext(d, (x + wd[k] / 2, 1480), ws[k], font(sz, 800), KW.get(x_["w"].lower(), WHITE), 7)
                x += wd[k] + sp
            return

SUBS = ["o esqueleto do prédio", "quem entende o chão", "a rua que aguenta o caminhão", "quem tira tudo do papel", "o que você usa sem ver"]
SIGNS = [(t1, 1.9, 0), (t2, 1.9, 1), (t3, 1.9, 2), (t4, 1.9, 3), (t5, 1.9, 4)]
def signs(d, t):
    for (t0, dur, i) in SIGNS:
        if t0 <= t < t0 + dur:
            u = cl((t - t0) / 0.14); s = ANAME[i]; base = fit(d, s, 124, 900, 880)
            otext(d, (W / 2, 286), "ÁREA %d DE 5" % (i + 1), font(44, 800), WHITE, 5)
            otext(d, (W / 2, 376), s, font(int(base * (0.7 + 0.3 * u)), 900), ACOL[i], 9); otext(d, (W / 2, 462), SUBS[i], font(44, 700), WHITE, 5)
    if tCINCO <= t < tE:
        u = cl((t - tCINCO) / 0.14); otext(d, (W / 2, 370), "SÃO 5", font(int(170 * (0.7 + 0.3 * u)), 900), YEL, 10); otext(d, (W / 2, 482), "dentro de um prédio só", font(46, 700), WHITE, 5)
    if tAFU <= t < tCOM:
        u = cl((t - tAFU) / 0.14); otext(d, (W / 2, 360), "AFUNDA", font(int(150 * (0.7 + 0.3 * u)), 900), RED, 10); otext(d, (W / 2, 462), "sem estudar o solo", font(46, 700), WHITE, 5)
    if tFIM <= t < tFAC:
        u = cl((t - tFIM) / 0.14); otext(d, (W / 2, 360), "5 ÁREAS", font(int(150 * (0.7 + 0.3 * u)), 900), YEL, 10); otext(d, (W / 2, 466), "1 diploma só", font(56, 800), WHITE, 6)

def pill(d, c, p3, lines, t, t0, t1_, col, dy=-70, dx=0, tf=None):
    if not (t0 <= t < t1_): return
    q = proj(c, tf(p3) if tf else p3); x, y = q[0] * PX + dx, q[1] * PX + dy
    u = 0.75 + 0.25 * cl((t - t0) / 0.12)
    f1, f2 = font(int(50 * u), 900), font(int(34 * u), 700)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 44
    hh = 76 if len(lines) == 1 else 122
    x = cl(x, w / 2 + 70, W - w / 2 - 70); y = cl(y, 540, 1380)
    d.line([q[0] * PX, q[1] * PX, x, y], fill=(10, 12, 16, 255), width=6)
    d.rounded_rectangle([x - w / 2, y - hh / 2, x + w / 2, y + hh / 2], 22, fill=(10, 12, 16, 225), outline=col + (255,), width=4)
    d.text((x, y - (0 if len(lines) == 1 else 24)), lines[0], font=f1, fill=col, anchor="mm")
    if len(lines) > 1: d.text((x, y + 30), lines[1], font=f2, fill=WHITE, anchor="mm")

def badge(d, c, p3, s, col, t, t0, t1_):
    if not (t0 <= t < t1_): return
    q = proj(c, p3); x, y = cl(q[0] * PX, 110, W - 110), cl(q[1] * PX, 560, 1380)
    r = int(52 * (0.6 + 0.4 * ease(cl((t - t0) / 0.15))))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(10, 12, 16, 235), outline=col + (255,), width=7)
    d.text((x, y), s, font=font(int(r * 1.25), 900), fill=col, anchor="mm")

BADGE = [(-1.7, 2.3, 3.2), (0.0, 2.3, -1.9), (1.6, -2.7, 0.0), (1.8, 1.0, 1.2), (1.7, -0.3, 4.7)]
def labels(d, c, t, st):
    tf = tf_build(st)
    dt = (tULT - tE - 0.3) / 5
    for i in range(5):
        badge(d, c, BADGE[i], str(i + 1) if i < 4 else "?", ACOL[i], t, tE + 0.2 + dt * i, tULT + 0.13)
    pill(d, c, (0.3, 1.0, 3.3), ["A Nº 5 = ?", "você usa todo dia"], t, tULT + 0.2, t1 - 0.05, LILAC, dy=-300)
    pill(d, c, (-1.7, 2.3, 1.2), ["PILAR"], t, tPIL, t2 - 0.05, BLUE, dy=120, dx=-250)
    pill(d, c, (0.0, 2.3, 2.46), ["VIGA"], t, tVIG, t2 - 0.05, BLUE, dy=-40, dx=280)
    pill(d, c, (0.9, 1.0, 5.33), ["LAJE"], t, tLAJ, t2 - 0.05, BLUE, dy=-250, dx=-60)
    pill(d, c, (0.0, 3.4, -1.6), ["SOLO", "cada camada aguenta um peso"], t, tCHAO, tSEM - 0.05, GREEN, dy=260, dx=0)
    pill(d, c, (1.7, 2.3, -1.6), ["FUNDAÇÃO", "leva o peso até o solo firme"], t, tCOM + 0.5, t3 - 0.03, GREEN, dy=280, dx=-40)
    pill(d, c, (1.1, RY0, -0.67), ["SUB-BASE"], t, tCAMADAS + 0.6, t4 - 0.05, ORANGE, dy=270, dx=-40)
    pill(d, c, (2.6, RY0, -0.3), ["BASE"], t, tCAMADAS + 0.3, t4 - 0.05, ORANGE, dy=110, dx=120)
    pill(d, c, (2.1, RY0, -0.06), ["ASFALTO"], t, tCAMADAS, t4 - 0.05, ORANGE, dy=-190, dx=170)
    pill(d, c, (-1.2, RY0, -0.5), ["ESPALHA O PESO"], t, tCAM + 0.4, tCAMADAS - 0.05, RED, dy=330, dx=-40)
    for i, (s, t0) in enumerate((("PRAZO", tPRAZO), ("CUSTO", tCUSTO), ("OBRA", tOBRA))):
        if t0 <= t < t5 - 0.05:
            u = cl((t - t0) / 0.12); x = 220 + 320 * i
            d.rounded_rectangle([x - 135, 560, x + 135, 650], 22, fill=(10, 12, 16, 225), outline=YEL + (255,), width=4)
            d.text((x, 605), s, font=font(int(54 * (0.75 + 0.25 * u)), 900), fill=YEL, anchor="mm")
    pill(d, c, (1.25, 2.37, 4.4), ["ÁGUA"], t, tAGUA, tFIM - 0.05, (110, 190, 255), dy=-90, dx=260)
    pill(d, c, (0.85, 2.37, 1.3), ["ESGOTO"], t, tESG + 0.15, tFIM - 0.05, (236, 236, 226), dy=230, dx=240)
    pill(d, c, (-1.5, -0.3, 2.3), ["ENERGIA"], t, tENE + 0.1, tFIM - 0.05, (255, 214, 60), dy=-60, dx=-260)

def lista(d, t, st):
    if not (tFAC <= t < tQUAL): return
    n = min(5, int((t - tFAC) / 0.22) + 1); r = st["rl"]
    d.rounded_rectangle([150, 262, 930, 262 + 26 + 66 * 5], 26, fill=(10, 12, 16, 215))
    for i in range(n):
        y = 310 + 66 * i; s = "%d  %s" % (i + 1, ANAME[i]); hl = (r == i)
        if hl: d.rounded_rectangle([170, y - 31, 910, y + 31], 16, fill=ACOL[i] + (70,), outline=ACOL[i] + (255,), width=4)
        col = ACOL[i] if (r < 0 or hl) else mix((90, 92, 100), ACOL[i], 0.45)
        d.text((W / 2, y), s, font=font(50 if not hl else 54, 900), fill=col, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))

TJ = dict(estilo="B", dur=1.5)
TJ1, TJ2 = "NÃO É 1 PROFISSÃO. SÃO 5.", "as 5 áreas da engenharia civil"
def tarja(fr, t):
    du = TJ["dur"]
    if t >= du + 0.25: return
    k = 1 - cl((t - du) / 0.25)
    im = Image.new("RGBA", (980, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 979, 199], fill=(10, 12, 16, 225))
    sz = fit(d, TJ1, 62, 800, 900); n1 = int(len(TJ1) * ramp(t, 0.05, 0.8)); n2 = int(len(TJ2) * ramp(t, 0.75, 1.15))
    x0 = 490 - d.textlength(TJ1, font=font(sz, 800)) / 2
    d.text((x0, 78), TJ1[:n1] + ("_" if n1 < len(TJ1) and int(t * 12) % 2 == 0 else ""), font=font(sz, 800), fill=YEL, anchor="lm")
    x1 = 490 - d.textlength(TJ2, font=font(38, 700)) / 2
    d.text((x1, 146), TJ2[:n2], font=font(38, 700), fill=WHITE, anchor="lm")
    if k < 1: im = im.resize((max(2, int(980 * k)), max(2, int(200 * k))), Image.BICUBIC)
    fr.paste(im, (int(540 - im.width / 2), int(1262 - im.height / 2)), im)

def cta(d, t):
    if tQUAL <= t < DE:
        u = cl((t - tQUAL) / 0.14); otext(d, (W / 2, 392), "MANDA", font(int(104 * (0.7 + 0.3 * u)), 900), YEL, 9)
        s = "pra quem vai fazer engenharia"; otext(d, (W / 2, 486), s, font(fit(d, s, 54, 800, 880), 800), WHITE, 6)
        otext(d, (W / 2, 566), "qual das 5 é a sua?", font(46, 800), YEL, 5)

def frame(t):
    te = 0.0 if t >= DE else t
    c = cam(te); st = state(te)
    fr = render_scene(te, c, st).resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(fr, "RGBA")
    if t < DE:
        labels(d, c, t, st); signs(d, t); lista(d, t, st); legend(d, t); cta(d, t); tarja(fr, t)
    return fr

def capa():
    c = dict(th=math.radians(38), ph=math.radians(24), s=33, tx=-1.2, ty=0.4, tz=5.1)
    st = state(tFIM + 0.5); st.update(ax=60, gW=1, gS=1, gE=1, lit=True, tank=(0, 1.0), flow=True, e=[1] * 5, rl=-1, dots=True, pulse=0, react=True)
    im = render_scene(3.0, c, st, blq=False, shake=False, flash=False).resize((W, H), Image.NEAREST)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1)
    im = Image.fromarray((np.asarray(im) * v[..., None]).astype(np.uint8))
    b = bloquinho().resize((24 * 11, 38 * 11), Image.NEAREST); im.paste(b, (30, 1240), b)
    d = ImageDraw.Draw(im, "RGBA")
    q = proj(c, (-1.7, -0.3, 3.4)); hx, hy = q[0] * PX, q[1] * PX
    A, B = (hx - 300, hy + 330), (hx - 50, hy + 60)
    d.line([A, B], fill=(0, 0, 0, 255), width=40); d.line([A, B], fill=RED + (255,), width=24)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [(B[0] + 40 * math.cos(ang), B[1] + 40 * math.sin(ang)), (B[0] - 60 * math.cos(ang - 0.7), B[1] - 60 * math.sin(ang - 0.7)), (B[0] - 60 * math.cos(ang + 0.7), B[1] - 60 * math.sin(ang + 0.7))]
    d.polygon(tri, fill=RED + (255,), outline=(0, 0, 0, 255), width=8)
    tj = Image.new("RGBA", (1300, 340), (0, 0, 0, 0)); td = ImageDraw.Draw(tj)
    td.rectangle([0, 0, 1300, 340], fill=(10, 12, 16, 235))
    f1 = font(150, 900); w1, w2 = td.textlength("SÃO ", font=f1), td.textlength("5", font=f1); x0 = 650 - (w1 + w2) / 2
    td.text((x0, 112), "SÃO ", font=f1, fill=YEL, stroke_width=11, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((x0 + w1, 112), "5", font=f1, fill=WHITE, stroke_width=11, stroke_fill=(0, 0, 0), anchor="lm")
    s2 = "ENGENHARIAS EM 1"; td.text((650, 256), s2, font=font(fit(td, s2, 96, 900, 940), 900), fill=YEL, stroke_width=9, stroke_fill=(0, 0, 0), anchor="mm")
    tj = tj.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(tj, (int(540 - tj.width / 2), int(760 - tj.height / 2)), tj)
    im.save("capa.png"); return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet":
        ts = [float(x) for x in sys.argv[2:]] or [0.0, 0.4, 1.0, 2.6, 4.6, 6.8, 8.6, 11.6, 12.5, 13.6, 15.2, 16.3, 17.0, 17.4, 18.3, 19.2, 20.4, 21.6, 23.4, 25.0, 26.8, 28.2, 29.15, 29.9, 31.6, 32.3, 33.4, 34.6, 36.6, 38.3, 39.2, 39.6, 40.0, DN - 0.04]
        nc = 12; nr = (len(ts) + nc - 1) // nc
        sh = Image.new("RGB", (270 * nc, 480 * nr))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % nc) * 270, (i // nc) * 480))
        sh.save("sheet.png"); print("cuts", [round(x, 2) for x in CUTS])
    elif mode == "one":
        frame(float(sys.argv[2])).save("one.png")
    elif mode == "capa":
        capa().resize((540, 960)).save("capa_small.png")
    else:
        cp = capa()
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
        for i in range(NF):
            fr = cp if i < 2 else frame(i / FPS)
            p.stdin.write(fr.convert("RGB").tobytes())
        p.stdin.close(); p.wait(); print("ok", NF)
