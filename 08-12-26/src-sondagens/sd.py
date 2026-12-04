# Reels MBT — sondagens pelo Brasil (3D pixel art raio-x do solo) — InovaLab
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, PX, FPS = 1080, 1920, 4, 30
LW, LH = W // PX, H // PX
CX, CY = 135, 250
SPD = 1.15
D = 40.9
DN = 41.2
NF = int(DN * FPS)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def font(sz, wg=800):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]

WORDS = [dict(w=p["w"], s=p["s"] / SPD, e=p["e"] / SPD, f=p["f"]) for p in json.load(open("words.json"))]

BLUE, ORANGE, RED, GREEN, YEL = (70, 150, 255), (255, 150, 40), (240, 50, 50), (70, 220, 90), (245, 190, 45)
ZS = 0.27          # unidades de cena por metro de profundidade
MAXM = 16
SITES = {
    "MT": dict(n=[12, 15, 18, 19, 21, 35], end=6.45, col=(196, 112, 58), hard=None, lon=-54.98, lat=-10.22),
    "CB": dict(n=[4, 4, 5, 5, 6, 6, 6, 7, 8, 9, 9, 8, 9, 11, 13], end=15.47, col=(152, 48, 40), hard=None, lon=-51.28, lat=-23.28),
    "UM": dict(n=[2, 4, 3, 4, 6, 10, 8, 10, 33, 50, 50, 50, 50], end=13.07, col=(176, 98, 62), hard=9, lon=-53.32, lat=-23.77),
}
def ncol(n): return RED if n <= 5 else ORANGE if n <= 10 else YEL if n <= 19 else GREEN

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def ease(u): return 1 - (1 - u) ** 3

# (t, yaw, pitch, escala, tx, tz)
KF = [(0, -26, 20, 40, 0, -2.1), (0.3, -25, 20, 40, 0, -2.1), (0.6, -18, 18, 62, -1.25, -0.5), (1.8, -8, 18, 64, -1.25, -0.5),
      (2.1, 14, 18, 58, 1.0, -3.3), (3.1, 22, 18, 60, 1.0, -3.3), (3.4, -20, 22, 34, 0, -2.2), (7.0, 8, 22, 36, 0, -2.2),
      (7.3, -30, 20, 58, 0, -1.0), (9.7, -12, 20, 60, 0, -1.0), (10.0, 10, 16, 92, 0, -0.35), (12.0, 22, 16, 96, 0, -0.35),
      (12.3, -18, 20, 70, 0, -1.1), (14.05, -4, 20, 74, 0, -1.2), (14.35, 26, 20, 42, 0, -2.1), (16.9, 10, 20, 44, 0, -2.1),
      (17.2, -14, 16, 92, 0, -0.35), (18.7, -2, 16, 96, 0, -0.35), (19.0, -28, 20, 46, 0, -2.2), (20.2, -16, 20, 50, 0, -2.6),
      (20.5, 12, 16, 84, 0, -3.9), (21.3, 18, 16, 86, 0, -3.9), (21.6, -22, 22, 40, 0, -1.9), (22.6, -14, 22, 42, 0, -1.9),
      (22.9, 16, 18, 86, 0, 0.1), (24.1, 26, 18, 90, 0, 0.1), (24.4, -24, 18, 84, 0, 0.1), (26.5, -6, 18, 92, 0, 0.0),
      (26.8, 20, 22, 33, 0, -2.0), (28.05, 28, 22, 34, 0, -2.0), (28.35, -28, 20, 44, 0, -2.0), (29.9, -16, 20, 46, 0, -2.0),
      (30.2, 8, 18, 70, 0, -1.5), (31.8, 18, 18, 74, 0, -1.9), (32.1, -16, 16, 92, 0, -2.45), (33.85, -2, 16, 98, 0, -2.45),
      (34.15, 24, 22, 33, 0, -1.9), (36.5, 6, 22, 35, 0, -1.9), (36.8, -22, 20, 34, 0, -2.0), (38.4, -8, 20, 36, 0, -2.0),
      (38.7, 12, 20, 34, 0, -2.0), (D - 0.6, 24, 20, 35, 0, -2.0), (D - 0.45, -26, 20, 40, 0, -2.1), (D + 1, -26, 20, 40, 0, -2.1)]
CUTS = [KF[i + 1][0] for i in range(len(KF) - 1) if KF[i + 1][0] - KF[i][0] < 0.5 and KF[i][0] > 0]
IMPACTS = [0.3, 20.31, 24.97, 25.67, 32.8, 39.6]

def cam(t):
    for i in range(len(KF) - 1):
        a, b = KF[i], KF[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            if b[0] - a[0] < 0.5: u = ease(u)
            v = [a[k] + (b[k] - a[k]) * u for k in range(1, 6)]
            return dict(th=math.radians(v[0]), ph=math.radians(v[1]), s=v[2], tx=v[3], tz=v[4])
    a = KF[-1]; return dict(th=math.radians(a[1]), ph=math.radians(a[2]), s=a[3], tx=a[4], tz=a[5])

def proj(c, p, sh=(0, 0)):
    x, y, z = p[0] - c["tx"], p[1], p[2] - c["tz"]
    ct, st = math.cos(c["th"]), math.sin(c["th"])
    xr, yr = x * ct - y * st, x * st + y * ct
    return (CX + c["s"] * xr + sh[0], CY - c["s"] * (z * math.cos(c["ph"]) + yr * math.sin(c["ph"])) + sh[1])

def vis(c, n):
    nyr = n[0] * math.sin(c["th"]) + n[1] * math.cos(c["th"])
    return -nyr * math.cos(c["ph"]) + n[2] * math.sin(c["ph"]) > 1e-6

def shade(c, n, col):
    if n[2] > 0.5: k = 1.0
    elif n[2] < -0.5: k = 0.55
    else: k = 0.66 + 0.2 * (n[0] * math.cos(c["th"]) - n[1] * math.sin(c["th"]))
    return tuple(int(cl(v * k, 0, 255)) for v in col)

def quad(d, c, pts, n, col, alpha=255, sh=(0, 0), outline=True):
    pp = [proj(c, p, sh) for p in pts]
    d.polygon(pp, fill=shade(c, n, col) + (alpha,), outline=((30, 32, 40, min(255, alpha + 80)) if outline else None))

def box(d, c, x0, x1, y0, y1, z0, z1, col, alpha=255, which="front", sh=(0, 0), top=None, skip_tb=False):
    fs = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0)),
          ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (-1, 0, 0)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (1, 0, 0)),
          ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1))]
    for f in fs:
        n = f[4]
        if skip_tb and abs(n[2]) > 0.5: continue
        if vis(c, n) == (which == "front"):
            quad(d, c, f[:4], n, top if (top and n[2] > 0.5) else col, alpha, sh)

def pline(d, c, pts, g, col, w, sh=(0, 0), dark=(20, 22, 30)):
    if g <= 0: return
    P = [proj(c, p, sh) for p in pts]
    L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]
    tot = sum(L) * cl(g); out = [P[0]]
    for i, l in enumerate(L):
        if tot >= l: out.append(P[i + 1]); tot -= l
        else:
            u = tot / max(l, 1e-6); out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u)); break
    if len(out) > 1:
        d.line(out, fill=dark + (255,), width=w + 2); d.line(out, fill=col + (255,), width=w)

def dots(d, c, a, b, t, sh, speed=1.6, gap=0.45, col=YEL):
    L = math.dist(a, b)
    if L < 0.05: return
    off = (t * speed) % gap
    while off < L:
        u = off / L; p = proj(c, tuple(a[k] + (b[k] - a[k]) * u for k in range(3)), sh)
        d.rectangle([p[0] - 1, p[1] - 1, p[0], p[1]], fill=col + (255,)); off += gap

def arrow(d, c, a, b, col, sh, w=2):
    A, B = proj(c, a, sh), proj(c, b, sh)
    ang = math.atan2(B[1] - A[1], B[0] - A[0]); hl = 6
    tri = [B, (B[0] - hl * math.cos(ang - 0.5), B[1] - hl * math.sin(ang - 0.5)), (B[0] - hl * math.cos(ang + 0.5), B[1] - hl * math.sin(ang + 0.5))]
    d.line([A, B], fill=(20, 22, 30, 255), width=w + 2); d.polygon(tri, fill=col + (255,), outline=(20, 22, 30, 255)); d.line([A, (B[0] - 3 * math.cos(ang), B[1] - 3 * math.sin(ang))], fill=col + (255,), width=w)

DIG = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111",
       "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111", "+": "000010111010000", "?": "111001011000010"}
def pxnum(d, x, y, s, col, k=1):
    x = int(x); y = int(y)
    wtot = len(s) * 4 * k
    d.rectangle([x - 1, y - 1, x + wtot - 1, y + 5 * k], fill=(10, 12, 16, 230))
    for ch in s:
        g = DIG[ch]
        for i in range(15):
            if g[i] == "1":
                px, py = x + (i % 3) * k, y + (i // 3) * k
                d.rectangle([px, py, px + k - 1, py + k - 1], fill=col + (255,))
        x += 4 * k

def sky(im):
    d = ImageDraw.Draw(im)
    for i in range(12):
        u = i / 11; d.rectangle([0, i * 40, LW, i * 40 + 40], fill=(int(20 + 95 * u), int(88 + 85 * u), int(205 + 30 * u)))
def clouds(d, c):
    off = int(math.degrees(c["th"]) * 0.8)
    for (x, y, w) in [(40, 60, 26), (190, 110, 34), (120, 30, 22), (230, 200, 28), (10, 170, 24)]:
        x = (x + off) % (LW + 40) - 20
        d.rectangle([x, y, x + w, y + 5], fill=(240, 246, 255)); d.rectangle([x + 5, y - 4, x + w - 7, y], fill=(255, 255, 255))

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
def particles(d, key, t0, t, origin, col, n=26, seed=1):
    dt = t - t0
    if dt < 0 or dt > 1.2: return
    if key not in PART:
        r = random.Random(seed); PART[key] = [(r.uniform(-70, 70), r.uniform(-120, -10), r.choice([1, 2, 2, 3])) for _ in range(n)]
    for (vx, vy, sz) in PART[key]:
        x, y = origin[0] + vx * dt, origin[1] + vy * dt + 160 * dt * dt
        d.rectangle([x, y, x + sz, y + sz], fill=col + (int(255 * (1 - dt / 1.2)),))

# ---------- mapa do Brasil (pixel art) ----------
BR = [(-73.9, -7.4), (-72.9, -5.1), (-70.0, -4.3), (-69.4, -1.1), (-70.0, 1.7), (-67.1, 1.8), (-65.5, 0.8), (-64.3, 1.5), (-64.0, 2.5), (-64.6, 4.1), (-62.8, 3.7),
      (-60.7, 5.2), (-59.9, 4.5), (-59.7, 1.9), (-58.9, 1.2), (-56.5, 1.9), (-54.5, 2.3), (-52.9, 2.2), (-51.7, 4.4), (-51.1, 3.9), (-50.0, 1.7), (-50.4, 0.0),
      (-48.5, -0.2), (-47.8, -0.6), (-44.4, -2.2), (-41.8, -2.9), (-39.0, -3.5), (-37.3, -4.7), (-35.3, -5.2), (-34.8, -7.2), (-35.1, -9.0), (-37.0, -11.0),
      (-38.5, -13.0), (-39.0, -15.5), (-39.2, -17.8), (-40.3, -20.3), (-41.0, -22.0), (-43.2, -23.0), (-45.0, -23.8), (-46.4, -24.0), (-48.5, -25.8),
      (-48.6, -28.0), (-49.7, -29.3), (-51.0, -31.0), (-52.2, -32.2), (-53.4, -33.7), (-53.2, -32.7), (-55.6, -30.9), (-57.6, -30.2), (-55.9, -28.4),
      (-53.8, -27.2), (-53.7, -25.6), (-54.6, -25.5), (-54.3, -24.1), (-55.4, -23.9), (-57.9, -22.1), (-58.2, -20.2), (-57.8, -19.0), (-57.5, -18.2),
      (-58.3, -17.3), (-58.4, -16.3), (-60.2, -16.3), (-60.5, -13.8), (-62.1, -13.2), (-64.4, -12.5), (-65.3, -11.0), (-65.4, -9.7), (-66.7, -9.9),
      (-68.6, -11.1), (-70.6, -11.0), (-70.5, -9.5), (-72.2, -10.0), (-73.2, -9.4)]
_mapc = {}
def mapimg(k):
    if k not in _mapc:
        big = Image.new("L", (40 * 8, 40 * 8), 0)
        ImageDraw.Draw(big).polygon([((lo + 74.5) * 8, (5.8 - la) * 8) for lo, la in BR], fill=255)
        m = big.resize((40, 40), Image.BOX).point(lambda v: 255 if v > 110 else 0)
        im = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); px = im.load(); mp = m.load()
        for y in range(40):
            for x in range(40):
                if mp[x, y]:
                    edge = any(not (0 <= x + a < 40 and 0 <= y + b < 40 and mp[x + a, y + b]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    px[x, y] = (30, 110, 60, 255) if edge else ((70, 180, 90, 255) if (x + y) % 2 else (62, 168, 84, 255))
        _mapc[k] = im.resize((40 * k, 40 * k), Image.NEAREST)
    return _mapc[k]
def mapxy(site, k, x0, y0):
    s = SITES[site]; return (x0 + (s["lon"] + 74.5) * k, y0 + (5.8 - s["lat"]) * k)
def drawmap(im, d, t, k, cx, cy, pins, active=None, alpha=1.0):
    x0, y0 = int(cx - 20 * k), int(cy - 20 * k)
    d.rectangle([x0 - 4, y0 - 4, x0 + 40 * k + 3, y0 + 40 * k + 3], fill=(10, 14, 28, int(215 * alpha)), outline=(245, 190, 45, int(255 * alpha)))
    m = mapimg(k)
    if alpha < 1: m = m.copy(); m.putalpha(m.getchannel("A").point(lambda v: int(v * alpha)))
    im.paste(m, (x0, y0), m)
    for i, (site, tp) in enumerate(pins):
        if t < tp: continue
        x, y = mapxy(site, k, x0, y0); r = 1 if k < 3 else 2
        on = active == site
        if on and int(t * 6) % 2 == 0: d.rectangle([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=(255, 255, 255, 255))
        d.rectangle([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=(20, 22, 30, 255)); d.rectangle([x - r, y - r, x + r, y + r], fill=(RED if on or active is None else (150, 150, 160)) + (255,))
        if k >= 3:
            ox, oy = {"MT": (5, -9), "CB": (6, -3), "UM": (-9, 3)}[site]
            pxnum(d, x + ox, y + oy, str(i + 1), YEL)

# ---------- coluna de solo ----------
def column(d, c, t, sh, col_, order):
    site, xc, w = col_["site"], col_["x"], col_["w"]; S = SITES[site]
    hy = 0.55 if w < 1.5 else 0.7
    x0, x1 = xc - w / 2, xc + w / 2
    ax = col_.get("ax", 110); g = col_.get("g", S["end"]); dim = col_.get("dim", False)
    zb = -MAXM * ZS
    base = S["col"] if not dim else (92, 92, 100)
    box(d, c, x0, x1, -hy, hy, zb, 0, tuple(int(v * 0.6) for v in base), 255, "back", sh)
    xr = ax < 250
    if xr and not dim:
        # furo + amostrador
        zg = -g * ZS
        pline(d, c, [(xc, 0, 0), (xc, 0, zg)], 1, (235, 235, 240), 1, sh)
        dots(d, c, (xc, 0, 0), (xc, 0, zg), t, sh)
        p = proj(c, (xc, 0, zg), sh); d.rectangle([p[0] - 2, p[1] - 3, p[0] + 1, p[1] + 2], fill=ORANGE + (255,), outline=(20, 22, 30, 255))
    for k in range(MAXM):
        if dim: colk = (92, 92, 100) if k % 2 else (84, 84, 92)
        elif k >= S["end"]: colk = (70, 66, 72) if k % 2 else (62, 58, 66)
        else:
            b = S["col"]
            if S["hard"] and k >= S["hard"]: b = (104, 58, 44)
            colk = tuple(int(v * (1.0 if k % 2 else 0.9)) for v in b)
        box(d, c, x0, x1, -hy, hy, -(k + 1) * ZS, -k * ZS, colk, ax, "front", sh, skip_tb=True)
    # grama
    quad(d, c, [(x0, -hy, 0), (x1, -hy, 0), (x1, hy, 0), (x0, hy, 0)], (0, 0, 1), (96, 190, 78), 255 if not xr else 150, sh)
    box(d, c, x0, x1, -hy, hy, -0.05, 0, (86, 170, 70), 255, "front", sh, skip_tb=True)
    # barras do N
    if xr and not dim:
        only = col_.get("only"); big = c["s"] > 56
        for m, n in enumerate(S["n"], start=1):
            if g < m + 0.3: break
            if only is not None and m not in only: continue
            z = -(m + 0.5) * ZS; L = (w - 0.3) * min(n, 50) / 50
            a, b = (x0 + 0.12, -hy - 0.01, z), (x0 + 0.12 + max(L, 0.08), -hy - 0.01, z)
            pline(d, c, [a, b], 1, ncol(n), 3 if big else 2, sh)
            if c["s"] > 40 or only is not None:
                q = proj(c, b, sh); pxnum(d, q[0] + 3, q[1] - 2 * (2 if big else 1), ("50+" if n >= 50 else str(n)), ncol(n), 2 if big else 1)
    # tripé + martelo
    if col_.get("rig"):
        top = (xc, 0, 1.5)
        for fx, fy in ((-0.5, -0.4), (0.5, -0.4), (0, 0.5)): pline(d, c, [(xc + fx, fy, 0), top], 1, (200, 200, 210), 1, sh)
        pline(d, c, [(xc, 0, 0), (xc, 0, 1.25)], 1, (235, 235, 240), 1, sh)
        hz = 0.55 + 0.45 * abs(math.sin(t * 9 + order)) if col_.get("hit", True) else 0.9
        box(d, c, xc - 0.13, xc + 0.13, -0.13, 0.13, hz, hz + 0.3, (90, 95, 110), 255, "front", sh)
    # casa sobre sapata
    hs = col_.get("house")
    if hs is not None:
        dz = -hs.get("sink", 0); hw = 0.36 if w < 1.5 else 0.5; hd = 0.3 if w < 1.5 else 0.38
        if xr:
            box(d, c, xc - 0.3, xc + 0.3, -0.3, 0.3, -ZS - 0.1 + dz, -ZS + dz, (150, 152, 158), 255, "front", sh)
            box(d, c, xc - 0.08, xc + 0.08, -0.08, 0.08, -ZS + dz, 0.02 + dz, (176, 178, 184), 255, "front", sh)
            if hs.get("react"):
                for kx in (-0.2, 0.2): arrow(d, c, (xc + kx, -0.32, -ZS - 0.6 + 0.06 * math.sin(t * 12)), (xc + kx, -0.32, -ZS - 0.14), GREEN, sh)
            if hs.get("sink", 0) > 0.02:
                for kx in (-0.2, 0.2): arrow(d, c, (xc + kx, -0.32, -ZS - 0.12 + dz), (xc + kx, -0.32, -ZS - 0.55 + dz + 0.05 * math.sin(t * 14)), RED, sh)
        box(d, c, xc - hw, xc + hw, -hd, hd, 0.02 + dz, 0.5 + dz, (236, 226, 204), 255, "front", sh)
        box(d, c, xc - hw - 0.06, xc + hw + 0.06, -hd - 0.06, hd + 0.06, 0.5 + dz, 0.62 + dz, (176, 72, 52), 255, "front", sh)
        quad(d, c, [(xc - 0.07, -hd - 0.004, 0.02 + dz), (xc + 0.07, -hd - 0.004, 0.02 + dz), (xc + 0.07, -hd - 0.004, 0.3 + dz), (xc - 0.07, -hd - 0.004, 0.3 + dz)], (0, -1, 0), (120, 80, 50), 255, sh)
        ck = hs.get("crack", 0)
        if ck > 0:
            r = random.Random(7 + order)
            for (a, b) in (((xc - hw * 0.9, 0.48), (xc - 0.12, 0.05)), ((xc + hw * 0.85, 0.46), (xc + 0.2, 0.1))):
                pts = []
                for i in range(7):
                    u = i / 6; j = 0 if i in (0, 6) else r.uniform(-0.035, 0.035)
                    pts.append((a[0] + (b[0] - a[0]) * u + j, -hd - 0.006, a[1] + (b[1] - a[1]) * u + dz))
                P = [proj(c, p, sh) for p in pts]; n = max(2, int(len(P) * ck))
                d.line(P[:n], fill=(255, 60, 60, 130), width=3); d.line(P[:n], fill=(120, 0, 10, 255), width=1)

def layout(t):
    """devolve (colunas, estado extra)"""
    loop = t >= D - 0.6
    if loop: t = 0.0
    ex = dict(map=None, mini=None)
    if t < 3.15:
        ax = int(255 - 145 * ramp(t, 0.3, 0.7))
        cols = [dict(site="MT", x=-1.25, w=1.7, ax=ax, only={1}, rig=True), dict(site="CB", x=1.25, w=1.7, ax=ax, only={15}, rig=True)]
    elif t < 7.15:
        cols = [dict(site="MT", x=-1.25, w=1.7, only=set()), dict(site="CB", x=1.25, w=1.7, only=set())]
        ex["map"] = dict(k=3, pins=[("MT", 3.9), ("CB", 4.3), ("UM", 4.7)], active="UM" if t >= 5.4 else None, a=ramp(t, 3.15, 3.4))
    elif t < 14.15:
        g = 1.45 * ramp(t, 9.84, 10.7) + 5.0 * ramp(t, 12.1, 13.2)
        cols = [dict(site="MT", x=0, w=2.2, g=g, rig=True, hit=t < 13.3)]; ex["mini"] = "MT"
    elif t < 21.35:
        g = 1.45 * ramp(t, 17.15, 17.9) + 14.02 * ramp(t, 18.8, 20.31)
        ax = 110
        cols = [dict(site="CB", x=0, w=2.2, g=g, rig=True, hit=t < 20.31, ax=ax)]; ex["mini"] = "CB"
    elif t < 22.7:
        cols = [dict(site="MT", x=-1.25, w=1.7, house={}), dict(site="CB", x=1.25, w=1.7, house={})]
    elif t < 24.2:
        cols = [dict(site="MT", x=0, w=2.2, house=dict(react=t >= 23.3))]; ex["mini"] = "MT"
    elif t < 26.68:
        cols = [dict(site="CB", x=0, w=2.2, house=dict(sink=0.22 * ease(ramp(t, 24.97, 25.4)), crack=ramp(t, 25.67, 26.1)))]; ex["mini"] = "CB"
    elif t < 28.15:
        cols = [dict(site="MT", x=-1.55, w=1.25, house=dict(react=True)), dict(site="CB", x=0, w=1.25, house=dict(sink=0.22, crack=1)), dict(site="UM", x=1.55, w=1.25, dim=True, ax=255)]
    elif t < 34.0:
        g = 8.45 * ramp(t, 29.3, 30.9) + 1.0 * ramp(t, 31.9, 32.8) + 3.62 * ramp(t, 33.0, 33.8)
        cols = [dict(site="UM", x=0, w=2.2, g=g, rig=True, hit=t < 33.8)]; ex["mini"] = "UM"
    else:
        cols = [dict(site="MT", x=-1.55, w=1.25, house=dict(react=True)), dict(site="CB", x=0, w=1.25, house=dict(sink=0.22, crack=1)),
                dict(site="UM", x=1.55, w=1.25, house=dict(sink=0.18 * ease(ramp(t, 35.0, 35.5)), crack=ramp(t, 35.5, 36.0)))]
        ex["pulse"] = ramp(t, 38.5, 39.6); ex["burst"] = t >= 39.6
    ex["loop"] = loop
    return cols, ex

FIRM = {"MT": 1.0, "CB": 15.0, "UM": 9.0}
def render_scene(t, c, blq=True, shake=True, cols_ex=None):
    im = Image.new("RGB", (LW, LH)); sky(im); d = ImageDraw.Draw(im, "RGBA"); clouds(d, c)
    sh = (0, 0)
    if shake:
        for ti in IMPACTS:
            if 0 <= t - ti < 0.45:
                k = (1 - (t - ti) / 0.45) * 4; sh = (math.sin(t * 90) * k, math.cos(t * 70) * k)
    cols, ex = cols_ex or layout(t)
    order = sorted(range(len(cols)), key=lambda i: -cols[i]["x"] * math.sin(c["th"]))
    for i in order: column(d, c, t, sh, cols[i], i)
    # pulso final
    u = ex.get("pulse", 0)
    for i, cc in enumerate(cols):
        zf = -FIRM[cc["site"]] * ZS
        if 0 < u < 1 and not cc.get("dim"):
            q = proj(c, (cc["x"], 0, zf * u), sh); r = 3
            d.ellipse([q[0] - r - 2, q[1] - r - 2, q[0] + r + 2, q[1] + r + 2], fill=(255, 240, 150, 120)); d.rectangle([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=YEL + (255,), outline=(20, 22, 30, 255))
        if ex.get("burst") and not ex["loop"]:
            q = proj(c, (cc["x"], -0.6, zf), sh); particles(d, "b%d" % i, 39.6, t, q, GREEN, 26, i + 3)
            for kx in (-0.25, 0.25): arrow(d, c, (cc["x"] + kx, -0.6, zf - 0.5 + 0.05 * math.sin(t * 12)), (cc["x"] + kx, -0.6, zf - 0.05), GREEN, sh)
    # partículas dos eventos
    if len(cols) == 1:
        xc = cols[0]["x"]
        particles(d, "p15", 20.31, t, proj(c, (xc, -0.7, -15 * ZS), sh), YEL, 30, 2)
        particles(d, "sink", 24.97, t, proj(c, (xc, -0.4, 0.0), sh), (150, 60, 40), 34, 4)
        particles(d, "crk", 25.67, t, proj(c, (xc, -0.4, 0.3), sh), (230, 60, 60), 22, 6)
        particles(d, "hard", 32.8, t, proj(c, (xc, -0.7, -9 * ZS), sh), (255, 220, 120), 36, 8)
    particles(d, "h0", 0.3, t, (135, 250), (200, 200, 210), 24, 11)
    if ex.get("map"):
        m = ex["map"]; drawmap(im, d, t, m["k"], 135, 222, m["pins"], m["active"], m["a"])
    if ex.get("mini"):
        drawmap(im, d, t, 1, 240, 150, [(ex["mini"], 0)], ex["mini"])
    if blq:
        global BLQ
        BLQ = BLQ or bloquinho(); j = 0
        for ti in IMPACTS:
            if 0 <= t - ti < 0.4: j = int(10 * math.sin(math.pi * (t - ti) / 0.4))
        im.paste(BLQ, (8, 318 - j), BLQ)
    fl = 0
    for ti in CUTS:
        if 0 <= t - ti < 0.1: fl = max(fl, 60)
    for ti in IMPACTS:
        if 0 <= t - ti < 0.12: fl = max(fl, 150)
    if abs(t - (D - 0.6)) < 0.07: fl = 120
    if fl: d.rectangle([0, 0, LW, LH], fill=(255, 255, 255, fl))
    return im

# ---------- textos (resolução cheia) ----------
KW = {"golpes": YEL, "martelo": YEL, "sapata": ORANGE, "afunda": RED, "trinca": RED, "pior": RED, "engana": RED, "fica": GREEN, "sondagem": GREEN, "sondagens": YEL,
      "argila": RED, "vermelha": RED, "solo": YEL, "solos": YEL, "vizinho": RED, "fundação": ORANGE, "mato": GREEN, "grosso": GREEN, "paraná": (150, 205, 255), "cambé": (150, 205, 255), "umuarama": (150, 205, 255)}
def clean(w): return w.strip(".,!?:;").lower()
BLOCKS = []; cur = []
for w in WORDS:
    txt = " ".join(x["w"] for x in cur + [w])
    if cur and (len(cur) >= 3 or len(txt) > 16 or cur[-1]["f"] != w["f"] or cur[-1]["w"][-1] in ".!?:,"):
        BLOCKS.append(cur); cur = []
    cur.append(w)
BLOCKS.append(cur)

def otext(d, xy, s, f, fill, sw=6, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

def legend(d, t):
    for bi, b in enumerate(BLOCKS):
        end = BLOCKS[bi + 1][0]["s"] if bi + 1 < len(BLOCKS) else b[-1]["e"] + 0.3
        if b[0]["s"] - 0.03 <= t < min(end, b[-1]["e"] + 0.6):
            f = font(78, 800); ws = [x["w"].upper() for x in b]; sp = 22
            wd = [d.textlength(x, font=f) for x in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
            for k, x_ in enumerate(b):
                if t >= x_["s"] - 0.03:
                    u = cl((t - x_["s"] + 0.03) / 0.12); sz = int(78 * (0.7 + 0.3 * u)); cw = clean(x_["w"])
                    col = KW.get(cw, YEL if cw[:1].isdigit() else (255, 255, 255))
                    otext(d, (x + wd[k] / 2, 1480), ws[k], font(sz, 800), col, 7)
                x += wd[k] + sp
            return

SIGNS = [(7.17, 1.9, "1 • MATO GROSSO", GREEN, "Peixoto de Azevedo"), (14.19, 1.9, "2 • PARANÁ", BLUE, "Cambé · argila vermelha"), (28.17, 1.9, "3 • PARANÁ", BLUE, "Umuarama")]
BIG = [(20.31, 21.3, "15 METROS", YEL, "pra passar de 12 golpes"), (24.97, 26.6, "AFUNDA", RED, "sapata em solo mole"), (32.8, 33.95, "10 → 33", YEL, "de um metro pro outro"),
       (4.0, 7.05, "3 SONDAGENS", YEL, "de obras reais")]
def signs(d, t):
    for (t0, dur, s, col, sub) in SIGNS:
        if t0 <= t < t0 + dur:
            u = cl((t - t0) / 0.14); a = 1 - ramp(t, t0 + dur - 0.2, t0 + dur)
            if a <= 0: return
            sz = int(104 * (0.7 + 0.3 * u)); otext(d, (W / 2, 340), s, font(sz, 900), col, 9); otext(d, (W / 2, 432), sub, font(46, 700), (255, 255, 255), 5)
    for (t0, t1, s, col, sub) in BIG:
        if t0 <= t < t1:
            u = cl((t - t0) / 0.14); otext(d, (W / 2, 350), s, font(int(140 * (0.7 + 0.3 * u)), 900), col, 10); otext(d, (W / 2, 452), sub, font(46, 700), (255, 255, 255), 5)

def pill(d, c, p3, lines, t, t0, t1, col, dy=-70):
    if not (t0 <= t < t1): return
    q = proj(c, p3); x, y = q[0] * PX, q[1] * PX + dy
    f1, f2 = font(52, 900), font(36, 700)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 44
    hh = 76 if len(lines) == 1 else 122
    x = cl(x, w / 2 + 40, W - w / 2 - 40); y = cl(y, 470, 1380)
    d.line([q[0] * PX, q[1] * PX, x, y], fill=(10, 12, 16, 255), width=6)
    d.rounded_rectangle([x - w / 2, y - hh / 2, x + w / 2, y + hh / 2], 22, fill=(10, 12, 16, 225), outline=col + (255,), width=4)
    d.text((x, y - (0 if len(lines) == 1 else 24)), lines[0], font=f1, fill=col, anchor="mm")
    if len(lines) > 1: d.text((x, y + 30), lines[1], font=f2, fill=(255, 255, 255), anchor="mm")

def labels(d, c, t):
    pill(d, c, (-1.25, -0.7, -1.5 * ZS), ["1 m", "12 golpes · MT"], t, 0.12, 1.85, GREEN, dy=150)
    pill(d, c, (1.25, -0.7, -15.5 * ZS), ["15 m", "13 golpes · PR"], t, 1.95, 3.15, YEL, dy=-150)
    pill(d, c, (-0.2, -0.7, -1.5 * ZS), ["1 m: 12 GOLPES", "pra cravar 30 cm"], t, 10.71, 12.1, YEL, dy=190)
    pill(d, c, (0.2, -0.7, -6.5 * ZS), ["6 m: 35 GOLPES", "solo firme logo em cima"], t, 13.11, 14.1, GREEN, dy=200)
    pill(d, c, (-0.6, -0.7, -1.5 * ZS), ["1 m: 4 GOLPES", "argila mole"], t, 17.91, 18.9, RED, dy=190)
    pill(d, c, (0.3, 0, 0.62), ["MESMA SAPATA"], t, 21.6, 22.65, ORANGE, dy=-200) if False else None
    pill(d, c, (0, -0.4, -ZS - 0.4), ["FICA", "o solo reage"], t, 23.5, 24.15, GREEN, dy=210)
    pill(d, c, (0, -0.4, 0.3), ["TRINCA"], t, 25.67, 26.6, RED, dy=-260)
    pill(d, c, (1.55, -0.6, -2.0), ["E AQUI?"], t, 26.9, 28.1, RED, dy=-60)
    pill(d, c, (-0.3, -0.7, -8.5 * ZS), ["8 m: 10 GOLPES", "mole até aqui"], t, 31.06, 32.0, ORANGE, dy=-230)
    pill(d, c, (0.2, -0.7, -9.5 * ZS), ["9 m: 33 GOLPES"], t, 32.8, 33.95, GREEN, dy=200)
    pill(d, c, (-1.55, -0.6, -1.0 * ZS), ["firme a 1 m"], t, 36.8, 38.4, GREEN, dy=250)
    pill(d, c, (0, -0.6, -15.0 * ZS), ["só a 15 m"], t, 36.8, 38.4, YEL, dy=120)
    pill(d, c, (1.55, -0.6, -9.0 * ZS), ["a 9 m"], t, 36.8, 38.4, ORANGE, dy=-120)

TJ = dict(estilo="A", dur=1.5)
def tarja_img():
    im = Image.new("RGBA", (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 899, 169], fill=(10, 12, 16, 220))
    d.text((450, 62), "1 M NO MT = 15 M NO PR", font=font(54, 800), fill=(245, 190, 45), anchor="mm"); d.text((450, 124), "sondagem SPT de obra real", font=font(34, 700), fill=(255, 255, 255), anchor="mm")
    return im
def tarja(fr, t):
    du = TJ["dur"]
    if t >= du + 0.3: return
    tin, tout = ease(cl(t / 0.3)), cl((t - du) / 0.3)
    im = tarja_img(); fr.paste(im, (90, int(-180 + 435 * tin - 450 * tout)), im)

def cta(d, t):
    if 38.5 <= t < D - 0.6:
        u = cl((t - 38.5) / 0.14); otext(d, (W / 2, 400), "MANDA", font(int(100 * (0.7 + 0.3 * u)), 900), YEL, 9)
        otext(d, (W / 2, 492), "pra quem copia a fundação", font(54, 800), (255, 255, 255), 6); otext(d, (W / 2, 556), "do vizinho", font(54, 800), (255, 255, 255), 6)

def frame(t):
    c = cam(t); fr = render_scene(t, c).resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(fr, "RGBA")
    tt = 0.0 if t >= D - 0.6 else t
    if t < D - 0.6: labels(d, c, t); signs(d, t); cta(d, t)
    legend(d, t); tarja(fr, t)
    return fr

def capa():
    c = dict(th=math.radians(-24), ph=math.radians(22), s=50, tx=-0.55, tz=-1.5)
    cols = [dict(site="MT", x=-1.25, w=1.7, only={1}, rig=True, hit=False), dict(site="CB", x=1.25, w=1.7, only={15}, rig=True, hit=False)]
    im = render_scene(5.0, c, blq=False, shake=False, cols_ex=(cols, dict(loop=False))).resize((W, H), Image.NEAREST)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1)
    im = Image.fromarray((np.asarray(im) * v[..., None]).astype(np.uint8))
    b = bloquinho().resize((24 * 11, 38 * 11), Image.NEAREST); im.paste(b, (30, 1240), b)
    d = ImageDraw.Draw(im, "RGBA")
    q = proj(c, (1.0, -0.7, -15.5 * ZS)); hx, hy = q[0] * PX, q[1] * PX
    A, B = (hx - 330, hy - 190), (hx - 60, hy - 30)
    d.line([A, B], fill=(0, 0, 0, 255), width=40); d.line([A, B], fill=RED + (255,), width=24)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [(B[0] + 40 * math.cos(ang), B[1] + 40 * math.sin(ang)), (B[0] - 60 * math.cos(ang - 0.7), B[1] - 60 * math.sin(ang - 0.7)), (B[0] - 60 * math.cos(ang + 0.7), B[1] - 60 * math.sin(ang + 0.7))]
    d.polygon(tri, fill=RED + (255,), outline=(0, 0, 0, 255), width=8)
    tj = Image.new("RGBA", (1300, 330), (0, 0, 0, 0)); td = ImageDraw.Draw(tj)
    td.rectangle([0, 0, 1300, 330], fill=(10, 12, 16, 235))
    f1 = font(150, 900); w1, w2 = td.textlength("1 M = ", font=f1), td.textlength("15 M?", font=f1); x0 = 650 - (w1 + w2) / 2
    td.text((x0, 105), "1 M = ", font=f1, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((x0 + w1, 105), "15 M?", font=f1, fill=(245, 190, 45), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((650, 240), "SONDAGEM SPT", font=font(92, 900), fill=(245, 190, 45), stroke_width=8, stroke_fill=(0, 0, 0), anchor="mm")
    tj = tj.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(tj, (int(540 - tj.width / 2), int(760 - tj.height / 2)), tj)
    im.save("capa.png"); return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet":
        ts = [0.0, 0.5, 1.3, 2.6, 4.5, 6.2, 8.0, 11.2, 13.5, 15.0, 18.2, 19.6, 20.6, 22.0, 23.8, 25.2, 26.2, 27.4, 29.0, 31.3, 33.2, 35.6, 37.5, 39.0, 39.9, DN - 0.04]
        n = 13; sh = Image.new("RGB", (270 * n, 480 * 2))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % n) * 270, (i // n) * 480))
        sh.save("sheet.png"); capa().resize((405, 720)).save("capa_small.png")
    elif mode == "one":
        frame(float(sys.argv[2])).save("one.png")
    else:
        cp = capa()
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
        for i in range(NF):
            fr = cp if i < 2 else frame(i / FPS)
            p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait(); print("ok", NF)
