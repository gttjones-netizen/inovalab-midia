# Reels MBT — estaca escavada: ferro só em cima (3D pixel art raio-x) — InovaLab
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from words_raw import words

W, H, PX, FPS = 1080, 1920, 4, 30
LW, LH = W // PX, H // PX
CX, CY = 135, 250
DE = 39.8            # fim da fala (acelerada 8%)
DN = 40.4            # duração do vídeo
NF = int(DN * FPS)
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def font(sz, wg=800):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]

WORDS = words()
BLUE, ORANGE, RED, GREEN, YEL = (70, 150, 255), (255, 150, 40), (240, 50, 50), (70, 220, 90), (245, 190, 45)
CONC = (150, 152, 158)
WHITE = (255, 255, 255)

# geometria (m): terreno em z=0, estaca Ø30 até -4,95, arrasamento em +0,05
R = 0.15; ZTOP = 0.05; ZTIP = -4.95
RB = 0.11                     # raio da gaiola (estribo Ø22)
ZBAR0, ZBAR1 = ZTOP - 1.90, ZTOP + 0.50
STIR = [ZTOP - 0.075 - 0.15 * k for k in range(13)]
BARANG = [math.pi / 2 + k * 2 * math.pi / 5 for k in range(5)]
BX, BZ0, BZ1 = 0.45, 0.0, 0.60          # bloco
PZ1 = 1.70                               # pilar 19x19

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def ease(u): return 1 - (1 - u) ** 3

# câmera: (t, yaw, pitch, escala, tx, tz) — yaw sempre crescendo, uma volta inteira
KF = [(0, -30, 18, 40, 0, -3.15), (2.1, -22, 18, 41, 0, -3.15),
      (2.3, -5, 16, 62, 0, -3.6), (4.25, 5, 16, 64, 0, -3.6),
      (4.45, 22, 20, 62, 0, -0.9), (5.3, 30, 20, 64, 0, -0.9),
      (5.5, 45, 22, 44, 0, -2.9), (6.4, 60, 22, 44, 0, -2.9),
      (6.6, 75, 18, 41, 0, -3.15), (9.6, 98, 18, 41, 0, -3.15),
      (9.8, 112, 16, 54, 0, -3.2), (11.8, 126, 16, 56, 0, -3.2),
      (12.0, 140, 18, 46, 0, -2.6), (14.7, 158, 18, 47, 0, -2.6),
      (14.9, 172, 22, 92, 0, -0.35), (17.7, 192, 22, 96, 0, -0.35),
      (17.85, 196, 22, 118, 0, -0.45), (18.5, 200, 22, 120, 0, -0.45),
      (18.7, 212, 18, 58, 0, -1.9), (20.6, 226, 18, 58, 0, -1.9),
      (20.8, 238, 22, 92, 0, -0.45), (22.45, 244, 22, 94, 0, -0.45),
      (22.6, 250, 24, 100, 0, -0.75), (25.8, 270, 24, 104, 0, -0.75),
      (26.0, 280, 26, 132, 0, 0.15), (28.0, 288, 26, 136, 0, 0.15),
      (28.2, 294, 22, 140, 0, 0.2), (30.45, 300, 22, 144, 0, 0.2),
      (30.65, 306, 24, 90, 0, -0.1), (32.3, 310, 24, 92, 0, -0.1),
      (32.5, 312, 22, 100, 0, 0.1), (35.4, 318, 22, 104, 0, 0.1),
      (35.6, 320, 20, 62, 0, -1.05), (38.7, 325, 20, 64, 0, -1.05),
      (38.85, 326, 18, 41, 0, -2.9), (DE, 330, 18, 40, 0, -3.15), (DE + 0.15, 330, 18, 40, 0, -3.15), (DN + 1, 330, 18, 40, 0, -3.15)]
CUTS = [KF[i + 1][0] for i in range(len(KF) - 1) if KF[i + 1][0] - KF[i][0] < 0.5 and KF[i][0] > 0 and KF[i + 1][0] < DE]
IMPACTS = [0.3, 17.85, 29.85, 39.6]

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

def box(d, c, x0, x1, y0, y1, z0, z1, col, alpha=255, which="front", sh=(0, 0), top=None):
    fs = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0)),
          ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (-1, 0, 0)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (1, 0, 0)),
          ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1))]
    for f in fs:
        n = f[4]
        if vis(c, n) == (which == "front"):
            quad(d, c, f[:4], n, top if (top and n[2] > 0.5) else col, alpha, sh)

def pline(d, c, pts, g, col, w, sh=(0, 0), dark=(20, 22, 30), alpha=255):
    if g <= 0: return
    P = [proj(c, p, sh) for p in pts]
    L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]
    tot = sum(L) * cl(g); out = [P[0]]
    for i, l in enumerate(L):
        if tot >= l: out.append(P[i + 1]); tot -= l
        else:
            u = tot / max(l, 1e-6); out.append((P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u)); break
    if len(out) > 1:
        d.line(out, fill=dark + (alpha,), width=w + 2); d.line(out, fill=col + (alpha,), width=w)

def arrow2(d, A, B, col, w=2, hl=6):
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [B, (B[0] - hl * math.cos(ang - 0.5), B[1] - hl * math.sin(ang - 0.5)), (B[0] - hl * math.cos(ang + 0.5), B[1] - hl * math.sin(ang + 0.5))]
    d.line([A, B], fill=(20, 22, 30, 255), width=w + 2); d.polygon(tri, fill=col + (255,), outline=(20, 22, 30, 255))
    d.line([A, (B[0] - 3 * math.cos(ang), B[1] - 3 * math.sin(ang))], fill=col + (255,), width=w)

def arrow(d, c, a, b, col, sh, w=2):
    arrow2(d, proj(c, a, sh), proj(c, b, sh), col, w)

# ---------- cenário ----------
def sky(im):
    d = ImageDraw.Draw(im)
    for i in range(12):
        u = i / 11; d.rectangle([0, i * 40, LW, i * 40 + 40], fill=(int(20 + 95 * u), int(88 + 85 * u), int(205 + 30 * u)))
def clouds(d, c):
    off = int(math.degrees(c["th"]) * 0.8)
    for (x, y, w) in [(40, 60, 26), (190, 110, 34), (120, 30, 22), (230, 200, 28), (10, 170, 24)]:
        x = (x + off) % (LW + 40) - 20
        d.rectangle([x, y, x + w, y + 5], fill=(240, 246, 255)); d.rectangle([x + 5, y - 4, x + w - 7, y], fill=(255, 255, 255))

SX, SZ = 1.25, -5.5
LAYERS = [(0.0, -1.3, (128, 84, 48)), (-1.3, -3.3, (110, 70, 40)), (-3.3, SZ, (92, 60, 36))]
def soil(d, c, sh):
    for (z1, z0, col) in LAYERS:
        box(d, c, -SX, SX, -SX, SX, z0, z1, col, 255, "back", sh)
    # pedrinhas fixas nas paredes do fundo (dão textura de solo)
    r = random.Random(3)
    for _ in range(90):
        x, y, z = r.uniform(-SX, SX), r.choice([-SX, SX]), r.uniform(SZ + 0.1, -0.1)
        if r.random() < 0.5: x, y = r.choice([-SX, SX]), r.uniform(-SX, SX)
        n = (0, -1 if y < 0 else 1, 0) if abs(y) == SX else (-1 if x < 0 else 1, 0, 0)
        if not vis(c, n):
            p = proj(c, (x, y, z), sh); d.point(p, fill=(70, 46, 28, 255))

def soil_front(d, c, sh):
    for (z1, z0, col) in LAYERS:
        box(d, c, -SX, SX, -SX, SX, z0, z1, col, 34, "front", sh)
    quad(d, c, [(-SX, -SX, 0), (SX, -SX, 0), (SX, SX, 0), (-SX, SX, 0)], (0, 0, 1), (86, 170, 70), 46, sh)

def ground(d, c, sh):   # borda de grama
    for (a, b) in [((-SX, -SX, 0), (SX, -SX, 0)), ((SX, -SX, 0), (SX, SX, 0)), ((SX, SX, 0), (-SX, SX, 0)), ((-SX, SX, 0), (-SX, -SX, 0))]:
        pline(d, c, [a, b], 1, (96, 190, 78), 2, sh)

def bend(z, amp):
    zf = -2.2
    return amp * cl((z - zf) / (ZTOP - zf)) ** 2

def cyl(d, c, z0, z1, r, col, alpha, sh, amp=0.0, n=14, top=True):
    zs = [z1 + (z0 - z1) * i / n for i in range(n + 1)]
    cs = [proj(c, (bend(z, amp), 0, z), sh) for z in zs]
    rx = c["s"] * r; ry = c["s"] * r * math.sin(c["ph"])
    left = [(p[0] - rx, p[1]) for p in cs]; right = [(p[0] + rx, p[1]) for p in cs]
    b = cs[-1]; bot = [(b[0] + rx * math.cos(a), b[1] + ry * math.sin(a)) for a in np.linspace(math.pi, 0, 12)]
    d.polygon(left + bot + right[::-1], fill=col + (alpha,))
    dk = tuple(int(v * 0.72) for v in col)
    strip = [(p[0] + rx * 0.35, p[1]) for p in cs]
    bot2 = [(b[0] + rx * math.cos(a), b[1] + ry * math.sin(a)) for a in np.linspace(math.acos(0.35), 0, 6)]
    d.polygon(strip + bot2 + right[::-1], fill=dk + (alpha,))
    d.line(left + bot + right[::-1], fill=(30, 32, 40, min(255, alpha + 60)), width=1)
    if top:
        t = cs[0]; lt = tuple(min(255, int(v * 1.15)) for v in col)
        d.ellipse([t[0] - rx, t[1] - ry, t[0] + rx, t[1] + ry], fill=lt + (alpha,), outline=(30, 32, 40, min(255, alpha + 60)))

def bars(d, c, st, sh):
    g, amp = st["gB"], st["amp"]
    if g <= 0: return
    ztop = st["cutz"] if st["cut"] else ZBAR1
    for a in BARANG:
        bx, by = RB * math.cos(a), RB * math.sin(a)
        pts = [(bx + bend(z, amp), by, z) for z in np.linspace(ztop, ZBAR0, 8)]
        pline(d, c, pts, g, ORANGE, 2, sh)
    ns = st["nS"]
    for k, z in enumerate(STIR):
        if k >= ns: break
        ring = [proj(c, (RB * math.cos(a) + bend(z, amp), RB * math.sin(a), z), sh) for a in np.linspace(0, 2 * math.pi, 17)]
        d.line(ring, fill=(255, 190, 110, 255), width=1)

def dots(d, c, a, b, t, sh, speed=1.6, gap=0.45, col=YEL):
    L = math.dist(a, b); off = (t * speed) % gap
    while off < L:
        u = off / L; p = proj(c, tuple(a[k] + (b[k] - a[k]) * u for k in range(3)), sh)
        d.rectangle([p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1], fill=col + (255,)); off += gap

def zigcrack(c, amp, seed, z0, z1, n=6):
    r = random.Random(seed); st, ct = math.sin(c["th"]), math.cos(c["th"])
    pts = []
    for i in range(n + 1):
        u = i / n; z = z0 + (z1 - z0) * u + (0 if i in (0, n) else r.uniform(-0.05, 0.05))
        ang = -0.9 + 1.8 * u          # varre a frente da estaca
        fx, fy = -st, -ct             # direção da câmera
        px, py = fx * math.cos(ang) - fy * math.sin(ang), fx * math.sin(ang) + fy * math.cos(ang)
        pts.append((bend(z, amp) + R * 1.02 * px, R * 1.02 * py, z))
    return pts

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
def state(t):
    s = {}
    loop = t >= DE
    s["loop"] = loop
    if loop or t < 0.8: ax = 255
    elif t < 25.85: ax = int(255 - 185 * ramp(t, 0.8, 1.3))
    elif t < 30.5: ax = int(70 + 185 * ramp(t, 25.85, 26.05))
    else: ax = int(255 - 185 * ramp(t, 30.5, 30.8))
    s["ax"] = ax
    fase1 = 6.44 <= t < 22.52 and not loop
    s["hole"] = ramp(t, 6.44, 7.3) if 6.44 <= t < 9.65 else 1.0
    s["fill"] = ramp(t, 7.3, 9.6) if 6.44 <= t < 9.65 else 1.0
    s["gB"] = 1.0 if (t < 6.44 or loop) else (ramp(t, 22.52, 23.5) if t >= 22.52 else 0.0)
    s["nS"] = 13 if (t < 6.44 or loop) else (int(13 * ramp(t, 23.44, 24.6)) if t >= 23.44 else 0)
    s["cut"] = 29.85 <= t < 30.52
    s["cutz"] = ZTOP + 0.03
    # bloco
    if t < 6.44 or loop: bk, drop = 1.0, 0.0
    elif 14.77 <= t < 20.67: bk, drop = 1.0 - ramp(t, 20.3, 20.67), 1.6 * (1 - ease(ramp(t, 14.77, 15.12)))
    elif t >= 32.33: bk, drop = 1.0, 1.6 * (1 - ease(ramp(t, 32.33, 32.68)))
    else: bk, drop = 0.0, 0.0
    s["blk"], s["drop"] = bk, drop
    a = 0.0
    if 15.74 <= t < 19.4: a = 0.16 * ease(ramp(t, 16.6, 17.85)) * (1 - ramp(t, 18.6, 19.4))
    if 24.52 <= t < 25.85: a = 0.07 * math.sin(math.pi * ramp(t, 24.52, 25.85))
    s["amp"] = a
    s["crk"] = ramp(t, 17.8, 18.15) * (1 - ramp(t, 20.0, 20.67)) if 17.8 <= t < 20.67 else 0.0
    s["push"] = 15.74 <= t < 18.6
    s["squeeze"] = 9.68 <= t < 11.85
    s["comp"] = 11.85 <= t < 14.77
    s["tipreact"] = (9.68 <= t < 14.77) or (39.6 <= t < DE)
    s["empty"] = (3.35 <= t < 4.3) or (18.6 <= t < 20.63) or (24.52 <= t < 25.85)
    s["pulse"] = ramp(t, 38.85, 39.6) if not loop else 0.0
    s["lift"] = 0.4 * (1 - ramp(t, 0.0, 0.3)) if t < 1 else (0.4 if loop else 0.0)
    s["phase1"] = fase1
    return s

def render_scene(t, c, st, blq=True, shake=True):
    im = Image.new("RGB", (LW, LH)); sky(im); d = ImageDraw.Draw(im, "RGBA"); clouds(d, c)
    sh = (0, 0)
    if shake:
        for ti in IMPACTS:
            if 0 <= t - ti < 0.45:
                k = (1 - (t - ti) / 0.45) * 4; sh = (math.sin(t * 90) * k, math.cos(t * 70) * k)
    xr = st["ax"] < 250
    amp = st["amp"]
    soil(d, c, sh)
    # furo escavado (fase 1)
    if st["hole"] < 1 or st["fill"] < 1:
        zh = ZTOP + (ZTIP - ZTOP) * st["hole"]
        cyl(d, c, zh, ZTOP, R, (44, 30, 22), 235, sh)
        if st["fill"] > 0:
            zc = ZTIP + (ZTOP - ZTIP) * st["fill"]
            cyl(d, c, ZTIP, zc, R * 0.98, CONC, st["ax"], sh)
            if st["fill"] < 1:
                p = proj(c, (0, 0, zc + 0.6), sh); q = proj(c, (0, 0, ZTOP + 1.2), sh)
                d.line([q, p], fill=(120, 122, 128, 255), width=3)       # bica / funil
                d.polygon([(q[0] - 7, q[1] - 6), (q[0] + 7, q[1] - 6), (q[0] + 2, q[1] + 2), (q[0] - 2, q[1] + 2)], fill=(200, 120, 40, 255), outline=(30, 30, 30, 255))
        if st["hole"] < 1:   # trado descendo
            zt = ZTOP + (ZTIP - ZTOP) * st["hole"]
            for k in range(6):
                z = zt + 0.12 * k; ph_ = t * 25 + k
                a = proj(c, (R * 0.9 * math.cos(ph_), R * 0.9 * math.sin(ph_), z), sh); b = proj(c, (-R * 0.9 * math.cos(ph_), -R * 0.9 * math.sin(ph_), z + 0.06), sh)
                d.line([a, b], fill=(200, 200, 210, 255), width=2)
            pa = proj(c, (0, 0, zt), sh); pb = proj(c, (0, 0, ZTOP + 2.0), sh); d.line([pa, pb], fill=(90, 92, 100, 255), width=3)
    soil_front(d, c, sh)
    ground(d, c, sh)
    bx = bend(ZTOP, amp)
    blk = st["blk"] > 0.02
    bz = st["drop"]
    ab = int((st["ax"] if xr else 255) * st["blk"]) if blk else 0
    if blk:
        box(d, c, -BX - 0.08 + bx, BX + 0.08 + bx, -BX - 0.08, BX + 0.08, -0.05 + bz, 0.0 + bz, (120, 122, 128), int(255 * st["blk"]), "front", sh)
        box(d, c, -BX + bx, BX + bx, -BX, BX, BZ0 + bz, BZ1 + bz, (176, 178, 184), min(120, ab), "back", sh)
    filled = st["fill"] >= 1
    if filled:
        if xr: bars(d, c, st, sh)
        cyl(d, c, ZTIP, ZTOP, R, CONC, st["ax"], sh, amp=amp)
        if not xr: bars_out(d, c, st, sh)
        if xr:
            dots(d, c, (bx, 0, ZTOP), (0, 0, ZTIP + 0.05), t, sh, speed=1.4 if not st["comp"] else 2.6, gap=0.5 if not st["comp"] else 0.3)
    if st["empty"] and xr and filled:
        bl = RED if int(t * 8) % 2 == 0 else (150, 60, 80)
        for k in range(10):
            z0 = ZBAR0 - 0.15 - k * 0.3
            if z0 - 0.18 < ZTIP: break
            for sx_ in (-1, 1):
                a = proj(c, (sx_ * R * 1.25, 0, z0), sh); b = proj(c, (sx_ * R * 1.25, 0, z0 - 0.18), sh)
                d.line([a, b], fill=bl + (255,), width=2)
    if blk:
        box(d, c, -BX + bx, BX + bx, -BX, BX, BZ0 + bz, BZ1 + bz, (176, 178, 184), ab, "front", sh)
        box(d, c, -0.095 + bx, 0.095 + bx, -0.095, 0.095, BZ1 + bz, PZ1 + bz, (176, 178, 184), int((200 if xr else 255) * st["blk"]), "front", sh)
        if xr: dots(d, c, (bx, -0.1, PZ1 + bz), (bx, -0.1, BZ1 + bz), t, sh)
        if st["push"]:
            k = 0.1 * math.sin(t * 10)
            arrow(d, c, (-1.25 - k + bx, -0.0, 0.32), (-BX - 0.05 + bx, -0.0, 0.32), RED, sh, 3)
    # crack
    if st["crk"] > 0:
        a = int(255 * min(1, st["crk"] * 3)) if st["crk"] < 1 else 255
        for seed, z0, z1 in ((4, -0.35, -0.48), (8, -0.75, -0.62), (12, -1.1, -1.22)):
            P = [proj(c, p, sh) for p in zigcrack(c, amp, seed, z0, z1)]; nn = max(2, int(len(P) * cl(st["crk"] * 1.2)))
            d.line(P[:nn], fill=(255, 60, 60, a // 2), width=4); d.line(P[:nn], fill=(120, 0, 10, a), width=2)
    if st["squeeze"] and filled:
        k = 3 * math.sin(t * 12)
        for z in (-0.6, -1.6, -2.6, -3.6, -4.5):
            p = proj(c, (0, 0, z), sh); rx = c["s"] * R
            arrow2(d, (p[0] - rx - 20 - k, p[1]), (p[0] - rx - 3, p[1]), GREEN)
            arrow2(d, (p[0] + rx + 20 + k, p[1]), (p[0] + rx + 3, p[1]), GREEN)
    if st["comp"]:
        for z in (-0.8, -2.4, -4.0):
            p = proj(c, (0, 0, z), sh); k = 3 * math.sin(t * 9)
            arrow2(d, (p[0], p[1] - 14 + k), (p[0], p[1] + 2 + k), BLUE, 3)
    if st["tipreact"] and filled:
        p = proj(c, (0, 0, ZTIP), sh); k = 3 * math.sin(t * 12)
        arrow2(d, (p[0], p[1] + 24 + k), (p[0], p[1] + 6), GREEN, 3)
    # carga
    lz = st["lift"] + 0.08 * math.sin(t * 6)
    ztop_load = (PZ1 + st["drop"]) if blk else ZTOP
    if filled and (blk or st["comp"] or st["squeeze"]):
        arrow(d, c, (bx, 0, ztop_load + 1.0 + lz), (bx, 0, ztop_load + 0.08 + lz), RED, sh, 3)
    # pulso final
    u = st["pulse"]
    if 0 < u < 1:
        z = PZ1 + (ZTIP - PZ1) * u
        q = proj(c, (bend(z, amp), 0, z), sh); r_ = 4
        d.ellipse([q[0] - r_ - 3, q[1] - r_ - 3, q[0] + r_ + 3, q[1] + r_ + 3], fill=(255, 240, 150, 120))
        d.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=YEL + (255,), outline=(20, 22, 30, 255))
    if 39.6 <= t < DE:
        tip = proj(c, (0, 0, ZTIP), sh)
        particles(d, "gA", 39.6, t, tip, GREEN, 36, 21, 1.0, 90)
        for z in (-1.5, -3.0):
            particles(d, "gB%d" % int(z), 39.62, t, proj(c, (0, 0, z), sh), GREEN, 14, int(-z * 7), 0.9, 60)
    head = proj(c, (bx, 0, -0.6), sh)
    particles(d, "h1", 17.85, t, head, (140, 142, 150), 30, 2)
    particles(d, "h2", 17.9, t, head, (230, 60, 60), 18, 6)
    if st["cut"] or 29.85 <= t < 30.6:
        top = proj(c, (0, 0, ZTOP + 0.06), sh)
        particles(d, "sp", 29.85, t, top, (255, 200, 60), 34, 9, 0.7, 90)
        particles(d, "sp2", 30.05, t, top, (255, 140, 40), 24, 10, 0.6, 80)
    if blq:
        global BLQ
        BLQ = BLQ or bloquinho(); j = 0
        for ti in IMPACTS:
            if 0 <= t - ti < 0.4: j = int(10 * math.sin(math.pi * (t - ti) / 0.4))
        p = proj(c, (-SX + 0.25, -SX + 0.15, 0), sh)
        x = int(cl(p[0] - 12, 4, 60)); y = int(cl(p[1] - 38, 70, 318))
        im.paste(BLQ, (x, y - j), BLQ)
    fl = 0
    for ti in CUTS:
        if 0 <= t - ti < 0.1: fl = max(fl, 60)
    for ti in IMPACTS:
        if 0 <= t - ti < 0.12: fl = max(fl, 150)
    if abs(t - DE) < 0.07: fl = 120
    if fl: d.rectangle([0, 0, LW, LH], fill=(255, 255, 255, fl))
    return im

def bars_out(d, c, st, sh):
    # concreto opaco: só a parte das barras acima do arrasamento aparece
    if st["gB"] <= 0: return
    ztop = st["cutz"] if st["cut"] else ZBAR1
    amp = st["amp"]
    for a in BARANG:
        bx, by = RB * math.cos(a), RB * math.sin(a)
        pline(d, c, [(bx + bend(ZTOP, amp), by, ztop), (bx + bend(ZTOP, amp), by, ZTOP)], 1, ORANGE, 2, sh)

# ---------- textos (resolução cheia) ----------
KW = {"ferro.": ORANGE, "ferro": ORANGE, "ferros": ORANGE, "barras": ORANGE, "barra": ORANGE, "estribos": ORANGE, "gaiola.": ORANGE, "espera.": ORANGE,
      "concreto!": BLUE, "concreto": BLUE, "apertada,": BLUE, "aperto": BLUE, "aguenta.": BLUE,
      "solo": GREEN, "abraça": GREEN, "ponta.": GREEN, "fundo.": GREEN,
      "racha!": RED, "dobra": RED, "dobra.": RED, "empurra": RED, "lado,": RED, "corta.": RED, "sobra,": RED, "sobrando": RED}
YELW = {"1,90 m", "1,90", "2,40 m.", "50 cm", "fase 1:", "fase 2:", "fase 3:", "certo.", "bloco", "tudo.", "bastam..."}
BLOCKS, cur = [], []
for w in WORDS:
    txt = " ".join(x["w"] for x in cur + [w])
    if cur and (len(cur) >= 3 or len(txt) > 16 or cur[-1]["w"][-1] in ".!?:,"):
        BLOCKS.append(cur); cur = []
    cur.append(w)
BLOCKS.append(cur)

def otext(d, xy, s, f, fill, sw=6, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

def wcol(w):
    lw = w.lower()
    if lw in KW: return KW[lw]
    if lw in YELW: return YEL
    return WHITE

HIDE = [(37.85, 38.85)]
def legend(d, t):
    if t >= DE or any(a <= t < b for a, b in HIDE): return
    for bi, b in enumerate(BLOCKS):
        end = BLOCKS[bi + 1][0]["s"] if bi + 1 < len(BLOCKS) else b[-1]["e"] + 0.3
        if b[0]["s"] - 0.03 <= t < min(end, b[-1]["e"] + 0.6):
            f = font(78, 800); ws = [x["w"].upper() for x in b]; sp = 22
            wd = [d.textlength(x, font=f) for x in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
            for k, x_ in enumerate(b):
                if t >= x_["s"] - 0.03:
                    u = cl((t - x_["s"] + 0.03) / 0.12); sz = int(78 * (0.7 + 0.3 * u))
                    otext(d, (x + wd[k] / 2, 1480), ws[k], font(sz, 800), wcol(x_["w"]), 7)
                x += wd[k] + sp
            return

SIGNS = [(6.44, 1.8, "FASE 1", BLUE, "fura e concreta"), (20.67, 1.8, "FASE 2", ORANGE, "a gaiola"), (30.52, 1.8, "FASE 3", YEL, "a espera")]
def signs(d, t):
    for (t0, dur, s, col, sub) in SIGNS:
        if t0 <= t < t0 + dur:
            u = cl((t - t0) / 0.14)
            sz = int(130 * (0.7 + 0.3 * u)); otext(d, (W / 2, 340), s, font(sz, 900), col, 9); otext(d, (W / 2, 432), sub, font(46, 700), WHITE, 5)
    if 17.85 <= t < 19.5:
        u = cl((t - 17.85) / 0.14); otext(d, (W / 2, 360), "RACHA", font(int(150 * (0.7 + 0.3 * u)), 900), RED, 10); otext(d, (W / 2, 462), "a cabeça dobra e traciona", font(46, 700), WHITE, 5)
    if 37.89 <= t < 38.85:
        u = cl((t - 37.89) / 0.14); otext(d, (W / 2, 360), "2,40 m", font(int(170 * (0.7 + 0.3 * u)), 900), YEL, 10); otext(d, (W / 2, 470), "190 + 50 cm de barra", font(48, 800), WHITE, 5)

def pill(d, c, p3, lines, t, t0, t1, col, dy=-70, dx=0):
    if not (t0 <= t < t1): return
    q = proj(c, p3); x, y = q[0] * PX + dx, q[1] * PX + dy
    f1, f2 = font(52, 900), font(36, 700)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 44
    hh = 76 if len(lines) == 1 else 122
    x = cl(x, w / 2 + 70, W - w / 2 - 70); y = cl(y, 520, 1380)
    d.line([q[0] * PX, q[1] * PX, x, y], fill=(10, 12, 16, 255), width=6)
    d.rounded_rectangle([x - w / 2, y - hh / 2, x + w / 2, y + hh / 2], 22, fill=(10, 12, 16, 225), outline=col + (255,), width=4)
    d.text((x, y - (0 if len(lines) == 1 else 24)), lines[0], font=f1, fill=col, anchor="mm")
    if len(lines) > 1: d.text((x, y + 30), lines[1], font=f2, fill=WHITE, anchor="mm")

def check(d, x, y, s=1.0, col=GREEN):
    pts = [(x - 40 * s, y), (x - 12 * s, y + 30 * s), (x + 44 * s, y - 34 * s)]
    d.line(pts, fill=(0, 0, 0, 255), width=int(30 * s), joint="curve"); d.line(pts, fill=col + (255,), width=int(18 * s), joint="curve")

def labels(d, c, t, st):
    pill(d, c, (0, 0, -0.9), ["SÓ 1,90 m DE FERRO"], t, 1.0, 2.25, ORANGE, dy=0, dx=260)
    pill(d, c, (0, 0, -3.5), ["SÓ CONCRETO", "sem ferro até a ponta"], t, 3.35, 4.3, RED, dy=0, dx=250)
    if 4.32 <= t < 5.3:
        pill(d, c, (0, 0, -0.6), ["TÁ CERTO"], t, 4.32, 5.3, GREEN, dy=0, dx=250)
    pill(d, c, (0, 0, -2.0), ["SOLO ABRAÇA", "aperta a estaca de todo lado"], t, 9.9, 11.8, GREEN, dy=0, dx=240)
    pill(d, c, (0, 0, -2.4), ["SÓ COMPRESSÃO", "aperto o concreto aguenta"], t, 12.1, 14.7, BLUE, dy=0, dx=240)
    pill(d, c, (-0.9, 0, 0.32), ["EMPURRÃO DE LADO"], t, 16.0, 17.8, RED, dy=-260)
    pill(d, c, (0, 0, -3.3), ["AQUI NÃO DOBRA", "sem ferro de novo"], t, 18.9, 20.6, GREEN, dy=0, dx=240)
    pill(d, c, (RB, 0, -0.5), ["5 BARRAS Ø10", "em pé, CA-50"], t, 22.7, 24.0, ORANGE, dy=0, dx=280)
    pill(d, c, (RB, 0, -1.2), ["13 ESTRIBOS Ø5 c/15", "em volta, CA-60"], t, 24.0, 25.6, ORANGE, dy=120, dx=200)
    pill(d, c, (0, 0, ZTOP + 0.4), ["SOBRA?"], t, 26.3, 28.05, RED, dy=-260)
    pill(d, c, (0, 0, ZTOP + 0.4), ["NÃO É SOBRA", "é a espera"], t, 28.1, 29.8, GREEN, dy=-260)
    pill(d, c, (0, 0, 0.35), ["ESPERA 50 cm", "dentro do bloco"], t, 32.8, 35.4, ORANGE, dy=-280)
    if 28.3 <= t < 29.8:
        check(d, W / 2 + 330, 760, 1.2)
    if 30.0 <= t < 30.5:
        otext(d, (W / 2, 700), "CORTOU", font(120, 900), RED, 9)

def dim(d, c, z0, z1, txt, col, off, t, t0, t1, st):
    if not (t0 <= t < t1): return
    a = proj(c, (0, 0, z0)); b = proj(c, (0, 0, z1))
    rx = c["s"] * R
    x = (a[0] + rx) * PX + off
    y0, y1 = a[1] * PX, b[1] * PX
    d.line([(x, y0), (x, y1)], fill=(0, 0, 0, 255), width=10); d.line([(x, y0), (x, y1)], fill=col + (255,), width=5)
    for y in (y0, y1):
        d.line([(x - 18, y + 18), (x + 18, y - 18)], fill=(0, 0, 0, 255), width=10); d.line([(x - 18, y + 18), (x + 18, y - 18)], fill=col + (255,), width=5)
    ym = (y0 + y1) / 2
    otext(d, (x + 26, ym), txt, font(58, 900), col, 7, "lm")

def dims(d, c, t, st):
    dim(d, c, ZBAR0, ZTOP, "1,90", YEL, 40, t, 0.9, 2.3, st)
    dim(d, c, ZBAR0, ZTOP, "190 cm", GREEN, 40, t, 24.52, 25.85, st)
    dim(d, c, ZTOP, ZBAR1, "50", ORANGE, 40, t, 33.9, 35.45, st)
    dim(d, c, ZBAR0, ZTOP, "190", GREEN, 40, t, 35.48, 38.9, st)
    dim(d, c, ZTOP, ZBAR1, "50", ORANGE, 40, t, 36.5, 38.9, st)
    dim(d, c, ZBAR0, ZBAR1, "240", YEL, 230, t, 37.2, 38.8, st)

TJ = dict(estilo="D", dur=1.5)
def tarja_img():
    im = Image.new("RGBA", (980, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 979, 209], fill=(10, 12, 16, 225))
    for band in ((0, 22), (188, 210)):
        for k in range(-2, 40):
            x = k * 44
            d.polygon([(x, band[1]), (x + 22, band[1]), (x + 44, band[0]), (x + 22, band[0])], fill=(245, 190, 45, 255))
    d.text((490, 86), "SÓ 1,90 m DE FERRO?", font=font(62, 800), fill=YEL, anchor="mm")
    d.text((490, 150), "estaca escavada por dentro", font=font(38, 700), fill=WHITE, anchor="mm")
    return im
_TJ = None
def tarja(fr, t):
    global _TJ
    du = TJ["dur"]
    if t >= du + 0.4: return
    _TJ = _TJ or tarja_img().rotate(8, expand=True, resample=Image.BICUBIC)
    tin, tout = ease(cl(t / 0.3)), cl((t - du) / 0.4)
    x = int(-1100 + 1150 * tin + 1250 * tout); y = 1000
    fr.paste(_TJ, (x, y), _TJ)

def cta(d, t):
    if 38.85 <= t < DE:
        u = cl((t - 38.85) / 0.14); otext(d, (W / 2, 400), "MANDA", font(int(100 * (0.7 + 0.3 * u)), 900), YEL, 9)
        otext(d, (W / 2, 492), "pra quem vai fazer estaca", font(56, 800), WHITE, 6)
        otext(d, (W / 2, 572), "e a espera na sua obra: quantos cm?", font(40, 700), WHITE, 5)

def frame(t):
    c = cam(t); st = state(t)
    fr = render_scene(t, c, st).resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(fr, "RGBA")
    dims(d, c, t, st); labels(d, c, t, st); signs(d, t); legend(d, t); cta(d, t); tarja(fr, t)
    return fr

def capa():
    c = dict(th=math.radians(28), ph=math.radians(20), s=78, tx=-0.55, tz=-1.35)
    st = state(0.0); st.update(ax=70, lift=0, pulse=0, empty=True)
    im = render_scene(3.6, c, st, blq=False, shake=False).resize((W, H), Image.NEAREST)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1)
    im = Image.fromarray((np.asarray(im) * v[..., None]).astype(np.uint8))
    b = bloquinho().resize((24 * 11, 38 * 11), Image.NEAREST); im.paste(b, (30, 1240), b)
    d = ImageDraw.Draw(im, "RGBA")
    q = proj(c, (0, 0, -2.6)); hx, hy = q[0] * PX + 40, q[1] * PX
    A, B = (hx + 330, hy + 260), (hx + 70, hy + 40)
    d.line([A, B], fill=(0, 0, 0, 255), width=40); d.line([A, B], fill=RED + (255,), width=24)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [(B[0] + 40 * math.cos(ang), B[1] + 40 * math.sin(ang)), (B[0] - 60 * math.cos(ang - 0.7), B[1] - 60 * math.sin(ang - 0.7)), (B[0] - 60 * math.cos(ang + 0.7), B[1] - 60 * math.sin(ang + 0.7))]
    d.polygon(tri, fill=RED + (255,), outline=(0, 0, 0, 255), width=8)
    tj = Image.new("RGBA", (1300, 340), (0, 0, 0, 0)); td = ImageDraw.Draw(tj)
    td.rectangle([0, 0, 1300, 340], fill=(10, 12, 16, 235))
    f1 = font(150, 900); w1, w2 = td.textlength("SÓ ", font=f1), td.textlength("1,90 m", font=f1); x0 = 650 - (w1 + w2) / 2
    td.text((x0, 112), "SÓ ", font=f1, fill=WHITE, stroke_width=11, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((x0 + w1, 112), "1,90 m", font=f1, fill=YEL, stroke_width=11, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((650, 256), "DE FERRO?", font=font(110, 900), fill=YEL, stroke_width=9, stroke_fill=(0, 0, 0), anchor="mm")
    tj = tj.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(tj, (int(540 - tj.width / 2), int(760 - tj.height / 2)), tj)
    im.save("capa.png"); return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet":
        ts = [0.0, 0.5, 1.5, 3.8, 4.8, 6.0, 7.0, 8.5, 10.5, 13.0, 15.3, 16.8, 18.0, 19.5, 21.5, 23.2, 24.8, 27.0, 29.95, 31.5, 33.5, 36.5, 38.3, 39.0, 39.6, DN - 0.04]
        sh = Image.new("RGB", (270 * 13, 480 * 2))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % 13) * 270, (i // 13) * 480))
        sh.save("sheet.png"); capa().resize((405, 720)).save("capa_small.png"); print("cuts", CUTS)
    elif mode == "one":
        frame(float(sys.argv[2])).save("one.png")
    else:
        cp = capa()
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
        for i in range(NF):
            fr = cp if i < 2 else frame(i / FPS)
            p.stdin.write(fr.convert("RGB").tobytes())
        p.stdin.close(); p.wait(); print("ok", NF)
