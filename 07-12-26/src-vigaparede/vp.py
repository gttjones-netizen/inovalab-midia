# Reels MBT — viga-parede com furo (3D pixel art raio-x) — InovaLab
import json, math, os, random, secrets, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, PX, FPS = 1080, 1920, 4, 30
LW, LH = W // PX, H // PX
CX, CY = 135, 250
F = 1.0
D = 29.6
DN = 30.0
NF = int(DN * FPS)
ANC = [(0,0),(4.55,4.72),(6.3,6.6),(9.48,9.15),(10.3,10.3),(12.9,12.2),(14.87,14.37),(15.4,14.9),(17.35,16.54),(17.96,17.4),(19.75,19.3),(21.2,20.5),(22.85,22.1),(25.6,25.3),(26.8,26.4),(28.3,27.9),(30.0,29.6)]
def warp(t, inv=False):
    a, b = (1, 0) if inv else (0, 1)
    for i in range(len(ANC) - 1):
        p, q = ANC[i], ANC[i + 1]
        if p[a] <= t <= q[a]: return p[b] + (q[b] - p[b]) * (t - p[a]) / (q[a] - p[a])
    return ANC[-1][b]
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def font(sz, wg=800):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]

TP = json.load(open("el_words.json"))
WORDS = [dict(w=p["w"], s=p["start"] * F, e=p["end"] * F, f=p["fala"]) for p in TP["palavras"]]

BLUE, ORANGE, RED, GREEN, YEL = (70, 150, 255), (255, 150, 40), (240, 50, 50), (70, 220, 90), (245, 190, 45)
CONC = (150, 152, 158)
ZB, ZT, TH = 1.6, 4.2, 0.125
HX0, HX1, HZ0, HZ1 = -1.35, -0.65, 2.45, 3.15
Tn, SL, SR = (0, 0, 4.0), (-1.8, 0, 1.8), (1.8, 0, 1.8)
An, Bn, Cn = (-0.42, 0, 3.49), (-1.55, 0, 3.32), (-0.45, 0, 2.3)

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def ease(u): return 1 - (1 - u) ** 3

KF = [(0, -28, 20, 40, 0, 2.6), (0.25, -27, 20, 40, 0, 2.6), (0.55, -20, 18, 80, -1.0, 2.8), (2.7, -5, 18, 84, -1.0, 2.8),
      (3.0, 10, 22, 40, 0, 2.6), (4.6, 22, 22, 42, 0, 2.6), (4.9, -30, 20, 62, 0, 3.3), (6.6, -18, 20, 60, 0, 3.2),
      (6.9, -12, 22, 46, 0, 2.7), (9.1, 8, 22, 48, 0, 2.7), (9.4, 25, 16, 78, 1.5, 1.9), (11.9, 36, 16, 80, 1.5, 1.9),
      (12.2, -25, 18, 52, 0, 2.2), (13.5, -12, 18, 54, 0, 2.2), (13.8, -30, 20, 44, 0, 2.6), (14.4, -26, 20, 46, -0.3, 2.6),
      (14.7, -15, 18, 84, -1.0, 2.8), (17.0, 8, 18, 90, -1.0, 2.8), (17.3, 20, 22, 46, -0.4, 2.6), (19.1, 30, 22, 50, -0.5, 2.6),
      (19.4, -22, 18, 82, -1.0, 2.75), (21.9, 5, 18, 86, -1.0, 2.75), (22.2, -18, 22, 42, 0, 2.6), (25.0, 0, 22, 44, 0, 2.6),
      (25.3, -28, 16, 60, 0.6, 2.0), (26.1, -18, 16, 62, 0.6, 2.0), (26.4, 20, 20, 60, 0.5, 3.1), (27.6, 30, 20, 60, 0.5, 3.1),
      (27.9, -34, 20, 40, 0, 2.6), (D - 0.6, -29, 20, 40, 0, 2.6), (D - 0.45, -28, 20, 40, 0, 2.6), (D + 1, -28, 20, 40, 0, 2.6)]
CUTS = [KF[i + 1][0] for i in range(len(KF) - 1) if KF[i + 1][0] - KF[i][0] < 0.5 and KF[i][0] > 0]
IMPACTS = [0.3, 14.37, 16.54, 28.9]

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

def wall_face(d, c, y, n, alpha, hole, sh):
    if not hole:
        quad(d, c, [(-2, y, ZB), (2, y, ZB), (2, y, ZT), (-2, y, ZT)], n, CONC, alpha, sh); return
    for (a, b, z0, z1) in [(-2, 2, ZB, HZ0), (-2, 2, HZ1, ZT), (-2, HX0, HZ0, HZ1), (HX1, 2, HZ0, HZ1)]:
        quad(d, c, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], n, CONC, alpha, sh, outline=False)
    for pts in ([(-2, y, ZB), (2, y, ZB), (2, y, ZT), (-2, y, ZT)], [(HX0, y, HZ0), (HX1, y, HZ0), (HX1, y, HZ1), (HX0, y, HZ1)]):
        pp = [proj(c, p, sh) for p in pts]; d.line(pp + [pp[0]], fill=(30, 32, 40, min(255, alpha + 80)), width=1)

def wall(d, c, st, which, sh):
    a = st["ax"] if which == "front" else 120
    for (y, n) in ((-TH, (0, -1, 0)), (TH, (0, 1, 0))):
        if vis(c, n) == (which == "front"): wall_face(d, c, y, n, a, st["hole"], sh)
    for f in [((-2, -TH, ZB), (-2, TH, ZB), (-2, TH, ZT), (-2, -TH, ZT), (-1, 0, 0)), ((2, -TH, ZB), (2, TH, ZB), (2, TH, ZT), (2, -TH, ZT), (1, 0, 0)),
              ((-2, -TH, ZT), (2, -TH, ZT), (2, TH, ZT), (-2, TH, ZT), (0, 0, 1)), ((-2, -TH, ZB), (2, -TH, ZB), (2, TH, ZB), (-2, TH, ZB), (0, 0, -1))]:
        if vis(c, f[4]) == (which == "front"): quad(d, c, f[:4], f[4], CONC, a, sh)
    if st["hole"] and which == "back":   # paredes internas do furo
        for f in [((HX0, -TH, HZ0), (HX0, TH, HZ0), (HX0, TH, HZ1), (HX0, -TH, HZ1), (1, 0, 0)), ((HX1, -TH, HZ0), (HX1, TH, HZ0), (HX1, TH, HZ1), (HX1, -TH, HZ1), (-1, 0, 0)),
                  ((HX0, -TH, HZ0), (HX1, -TH, HZ0), (HX1, TH, HZ0), (HX0, TH, HZ0), (0, 0, 1)), ((HX0, -TH, HZ1), (HX1, -TH, HZ1), (HX1, TH, HZ1), (HX0, TH, HZ1), (0, 0, -1))]:
            if vis(c, f[4]): quad(d, c, f[:4], f[4], (120, 122, 128), 235, sh)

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
    L = math.dist(a, b); off = (t * speed) % gap
    while off < L:
        u = off / L; p = proj(c, tuple(a[k] + (b[k] - a[k]) * u for k in range(3)), sh)
        d.rectangle([p[0] - 1, p[1] - 1, p[0], p[1]], fill=col + (255,)); off += gap

def arrow(d, c, a, b, col, sh, w=2):
    A, B = proj(c, a, sh), proj(c, b, sh)
    ang = math.atan2(B[1] - A[1], B[0] - A[0]); hl = 6
    tri = [B, (B[0] - hl * math.cos(ang - 0.5), B[1] - hl * math.sin(ang - 0.5)), (B[0] - hl * math.cos(ang + 0.5), B[1] - hl * math.sin(ang + 0.5))]
    d.line([A, B], fill=(20, 22, 30, 255), width=w + 2); d.polygon(tri, fill=col + (255,), outline=(20, 22, 30, 255)); d.line([A, (B[0] - 3 * math.cos(ang), B[1] - 3 * math.sin(ang))], fill=col + (255,), width=w)

def zig(a, b, seed, n=7, amp=0.07):
    r = random.Random(seed); pts = []
    for i in range(n + 1):
        u = i / n; j = 0 if i in (0, n) else r.uniform(-amp, amp)
        pts.append((a[0] + (b[0] - a[0]) * u + j, -TH - 0.005, a[1] + (b[1] - a[1]) * u - j))
    return pts
CRK = [zig((HX1, HZ1), (-0.15, 3.85), 3), zig((HX0, HZ0), (-1.8, 1.85), 5), zig((HX1 - 0.1, HZ1), (-0.55, 3.9), 9, 5, 0.05)]

def sky(im):
    d = ImageDraw.Draw(im)
    for i in range(12):
        u = i / 11; d.rectangle([0, i * 40, LW, i * 40 + 40], fill=(int(20 + 95 * u), int(88 + 85 * u), int(205 + 30 * u)))
    return d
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

def state(t):
    s = {}
    loop = t >= D - 0.6
    s["loop"] = loop
    if loop: s["ax"] = 255
    elif t < 13.7: s["ax"] = int(255 - 185 * ramp(t, 2.75, 3.3))
    else: s["ax"] = int(70 + 185 * ramp(t, 13.75, 13.95) - 185 * ramp(t, 14.6, 15.0))
    s["hole"] = (0.3 <= t < 2.85) or (14.37 <= t < D - 0.6)
    s["gS"] = ramp(t, 6.6, 8.1)
    s["reto"] = 5.2 <= t < 6.75
    s["push"] = 10.3 <= t < 12.2
    s["gT"] = ramp(t, 12.2, 13.4)
    s["broken"] = t >= 14.37
    s["gP"] = ramp(t, 17.9, 18.9)
    s["crk"] = ramp(t, 16.2, 16.9) if t >= 14.37 else (ramp(t, 0.35, 0.7) if t < 2.85 else 0)
    s["crkA"] = 1 - ramp(t, 21.0, 22.0)
    s["dev"] = 19.3 <= t < 20.7
    s["gH"] = ramp(t, 20.5, 21.9)
    s["react"] = t >= 28.5 and not loop
    s["pulse"] = ramp(t, 27.95, 28.9) if not loop else 0
    s["lift"] = 0.35 * (1 - ramp(t, 0.0, 0.3)) if t < 1 else (0.35 if loop else 0)
    return s

def render_scene(t, c, st, blq=True, shake=True):
    im = Image.new("RGB", (LW, LH)); sky(im); d = ImageDraw.Draw(im, "RGBA"); clouds(d, c)
    sh = (0, 0)
    if shake:
        for ti in IMPACTS:
            if 0 <= t - ti < 0.45:
                k = (1 - (t - ti) / 0.45) * 4; sh = (math.sin(t * 90) * k, math.cos(t * 70) * k)
    xr = st["ax"] < 250
    # solo
    for i, col in enumerate([(120, 78, 44), (104, 66, 38), (88, 56, 32)]):
        box(d, c, -2.7, 2.7, -1.2, 1.2, -0.6 + 0.2 * (2 - i) - 0.2 + 0.0, -0.6 + 0.2 * (3 - i), col, 255, "front", sh, top=(86, 170, 70))
    box(d, c, -2.7, 2.7, -1.2, 1.2, -0.05, 0, (86, 170, 70), 255, "front", sh, top=(96, 190, 78))
    for sx in (-1.8, 1.8):   # sapatas e pilares de apoio
        box(d, c, sx - 0.45, sx + 0.45, -0.4, 0.4, 0, 0.12, (128, 130, 136), 255, "front", sh)
        box(d, c, sx - 0.2, sx + 0.2, -TH, TH, 0.12, ZB, (176, 178, 184), 255, "front", sh)
        if xr: dots(d, c, (sx, -TH, ZB), (sx, -TH, 0.15), t, sh)
        if st["react"]:
            for k in (-0.3, 0.3): arrow(d, c, (sx + k, -0.45, -0.55 + 0.1 * math.sin(t * 12)), (sx + k, -0.45, -0.1), GREEN, sh)
    wall(d, c, st, "back", sh)
    if xr:
        # tirante principal
        for y in (-0.07, 0, 0.07):
            pline(d, c, [(-1.95, y, 2.15), (-1.95, y, 1.75), (1.95, y, 1.75), (1.95, y, 2.15)], st["gT"], ORANGE, 2, sh)
        # tirantes em volta do furo
        g = st["gH"]
        for y in (-0.06, 0.06):
            pline(d, c, [(-1.8, y, 3.27), (-0.2, y, 3.27)], cl(g * 4), ORANGE, 2, sh)
            pline(d, c, [(-1.8, y, 2.33), (-0.2, y, 2.33)], cl(g * 4 - 1), ORANGE, 2, sh)
            pline(d, c, [(-1.47, y, 1.95), (-1.47, y, 3.65)], cl(g * 4 - 2), ORANGE, 2, sh)
            pline(d, c, [(-0.53, y, 1.95), (-0.53, y, 3.65)], cl(g * 4 - 3), ORANGE, 2, sh)
        # bielas
        gS = st["gS"]
        pline(d, c, [Tn, SR], gS, BLUE, 5, sh)
        if gS >= 1: dots(d, c, Tn, SR, t, sh)
        if not st["broken"]:
            pline(d, c, [Tn, SL], gS, BLUE, 5, sh)
            if gS >= 1: dots(d, c, Tn, SL, t, sh)
        else:
            pline(d, c, [Tn, An], 1, BLUE, 5, sh); dots(d, c, Tn, An, t, sh)
            if st["gP"] < 1:
                blink = RED if int(t * 8) % 2 == 0 else (150, 60, 80)
                h1 = (HX1, 0, 4.0 + (HX1 * 2.2 / 1.8)); h0 = (HX0, 0, 4.0 + (HX0 * 2.2 / 1.8))
                pline(d, c, [An, h1], 1, blink, 5, sh); pline(d, c, [h0, SL], 1, blink, 5, sh)
            gp = st["gP"]
            pline(d, c, [An, Bn, SL], gp, BLUE, 4, sh); pline(d, c, [An, Cn, SL], gp, BLUE, 4, sh)
            if gp >= 1:
                for a, b in ((An, Bn), (Bn, SL), (An, Cn), (Cn, SL)): dots(d, c, a, b, t, sh)
        if st["reto"]:
            for k in range(8):
                if (k + int(t * 6)) % 2 == 0: pline(d, c, [(0, 0, 3.9 - k * 0.27), (0, 0, 3.9 - (k + 1) * 0.27)], 1, RED, 2, sh)
            p = proj(c, (0, 0, 1.9), sh); d.line([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=RED + (255,), width=3); d.line([p[0] - 5, p[1] + 5, p[0] + 5, p[1] - 5], fill=RED + (255,), width=3)
    wall(d, c, st, "front", sh)
    if st["crk"] > 0 and st["crkA"] > 0 and (st["hole"]):
        a = int(255 * st["crkA"])
        for cr in CRK:
            P = [proj(c, p, sh) for p in cr]; n = max(2, int(len(P) * st["crk"]))
            d.line(P[:n], fill=(255, 60, 60, a // 2), width=4); d.line(P[:n], fill=(120, 0, 10, a), width=2)
    if xr and st["push"]:
        k = 0.12 * math.sin(t * 10)
        arrow(d, c, (1.5, -TH, 1.75), (2.45 + k, -TH, 1.75), RED, sh, 3); arrow(d, c, (-1.5, -TH, 1.75), (-2.45 - k, -TH, 1.75), RED, sh, 3)
    if xr and st["dev"]:
        k = 0.06 * math.sin(t * 12)
        arrow(d, c, (Bn[0], -TH, Bn[2]), (Bn[0] - 0.5 - k, -TH, Bn[2] + 0.35), RED, sh); arrow(d, c, (Cn[0], -TH, Cn[2]), (Cn[0] + 0.5 + k, -TH, Cn[2] - 0.3), RED, sh)
        arrow(d, c, (An[0], -TH, An[2]), (An[0] + 0.45 + k, -TH, An[2] + 0.3), RED, sh)
    # pilar que nasce + carga
    box(d, c, -0.2, 0.2, -TH, TH, ZT, 5.2, (176, 178, 184), 255 if not xr else 200, "front", sh)
    if xr: dots(d, c, (0, -TH, 5.2), (0, -TH, ZT), t, sh)
    lz = st["lift"] + 0.08 * math.sin(t * 6)
    arrow(d, c, (0, 0, 6.2 + lz), (0, 0, 5.25 + lz), RED, sh, 3)
    # pulso final
    u = st["pulse"]
    if 0 < u < 1:
        segs = [((0, -TH, 5.2), (0, -TH, 4.0), 0.25), (None, None, 0.45), ((0, 0, 0), (0, 0, 0), 0.30)]
        def blob(p, r=4):
            q = proj(c, p, sh); d.ellipse([q[0] - r - 2, q[1] - r - 2, q[0] + r + 2, q[1] + r + 2], fill=(255, 240, 150, 120)); d.rectangle([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=YEL + (255,), outline=(20, 22, 30, 255))
        lerp = lambda a, b, v: tuple(a[k] + (b[k] - a[k]) * v for k in range(3))
        if u < 0.25: blob(lerp((0, -TH, 5.2), (0, -TH, 4.0), u / 0.25))
        elif u < 0.7:
            v = (u - 0.25) / 0.45; blob(lerp(Tn, SR, v))
            if v < 0.2: blob(lerp(Tn, An, v / 0.2))
            else:
                w = (v - 0.2) / 0.8
                blob(lerp(An, Bn, w * 2) if w < 0.5 else lerp(Bn, SL, w * 2 - 1), 3); blob(lerp(An, Cn, w * 2) if w < 0.5 else lerp(Cn, SL, w * 2 - 1), 3)
        else:
            v = (u - 0.7) / 0.3
            for sx in (-1.8, 1.8): blob(lerp((sx, -TH, ZB), (sx, -TH, 0.1), v))
    if 28.9 <= t < D - 0.6:
        for sx in (-1.8, 1.8): particles(d, "g%d" % sx, 28.9, t, proj(c, (sx, -0.4, 0.1), sh), GREEN, 30, int(sx * 10))
    hc = proj(c, (-1.0, -TH, 2.8), sh)
    particles(d, "h1", 0.3, t, hc, (140, 142, 150), 30, 2); particles(d, "h2", 14.37, t, hc, (140, 142, 150), 34, 4); particles(d, "h3", 16.54, t, hc, (230, 60, 60), 20, 6)
    if blq:
        global BLQ
        BLQ = BLQ or bloquinho(); j = 0
        for ti in IMPACTS:
            if 0 <= t - ti < 0.4: j = int(10 * math.sin(math.pi * (t - ti) / 0.4))
        im.paste(BLQ, (8, 318 - j), BLQ)
    # flashes
    fl = 0
    for ti in CUTS:
        if 0 <= t - ti < 0.1: fl = max(fl, 60)
    for ti in IMPACTS:
        if 0 <= t - ti < 0.12: fl = max(fl, 150)
    if abs(t - (D - 0.6)) < 0.07: fl = 120
    if fl: d.rectangle([0, 0, LW, LH], fill=(255, 255, 255, fl))
    return im

# ---------- textos (resolução cheia) ----------
KW = {"biela": BLUE, "bielas": BLUE, "diagonal": BLUE, "tirante": ORANGE, "aço": ORANGE, "furo": RED, "furaram": RED, "rasga": RED, "puxa": RED,
      "apoios": GREEN, "concreto": BLUE}
def clean(w): return w.strip(".,!?:;").lower()
BLOCKS = []
cur = []
for i, w in enumerate(WORDS):
    txt = " ".join(x["w"] for x in cur + [w])
    if cur and (len(cur) >= 3 or len(txt) > 16 or cur[-1]["f"] != w["f"] or cur[-1]["w"][-1] in ".!?:,"):
        BLOCKS.append(cur); cur = []
    cur.append(w)
BLOCKS.append(cur)

def otext(d, xy, s, f, fill, sw=6, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

HIDE = []
def legend(d, t):
    if any(a <= t < b for a, b in HIDE): return
    for bi, b in enumerate(BLOCKS):
        end = BLOCKS[bi + 1][0]["s"] if bi + 1 < len(BLOCKS) else b[-1]["e"] + 0.3
        if b[0]["s"] - 0.03 <= t < min(end, b[-1]["e"] + 0.6):
            f = font(78, 800); ws = [x["w"].upper() for x in b]; sp = 22
            wd = [d.textlength(x, font=f) for x in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
            for k, x_ in enumerate(b):
                if t >= x_["s"] - 0.03:
                    u = cl((t - x_["s"] + 0.03) / 0.12); sz = int(78 * (0.7 + 0.3 * u))
                    otext(d, (x + wd[k] / 2, 1480), ws[k], font(sz, 800), KW.get(clean(x_["w"]), (255, 255, 255) if clean(x_["w"]) not in ("força", "carga", "treliça", "conta", "3", "desvio", "desvia", "antes") else YEL), 7)
                x += wd[k] + sp
            return

SIGNS = [(4.72, 1.9, "1 • BIELA", BLUE, "concreto comprimido"), (9.2, 1.9, "2 • TIRANTE", ORANGE, "aço tracionado"), (17.4, 1.9, "3 • DESVIO", YEL, "a força contorna o furo"),
         (22.1, 1.6, "A CONTA", YEL, "treliça: força em cada barra")]
def signs(d, t):
    for (t0, dur, s, col, sub) in SIGNS:
        if t0 <= t < t0 + dur:
            u = cl((t - t0) / 0.14); a = 1 - ramp(t, t0 + dur - 0.2, t0 + dur)
            if a <= 0: return
            sz = int(124 * (0.7 + 0.3 * u)); otext(d, (W / 2, 340), s, font(sz, 900), col, 9); otext(d, (W / 2, 432), sub, font(46, 700), (255, 255, 255), 5)
    if 16.5 <= t < 18.0:
        u = cl((t - 16.5) / 0.14); otext(d, (W / 2, 360), "RASGA", font(int(150 * (0.7 + 0.3 * u)), 900), RED, 10); otext(d, (W / 2, 462), "tração no canto do furo", font(46, 700), (255, 255, 255), 5)

def pill(d, c, p3, lines, t, t0, t1, col, dy=-70, maxw=900):
    if not (t0 <= t < t1): return
    q = proj(c, p3); x, y = q[0] * PX, q[1] * PX + dy
    f1, f2 = font(52, 900), font(36, 700)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 44
    hh = 76 if len(lines) == 1 else 122
    x = cl(x, w / 2 + 40, W - w / 2 - 40); y = cl(y, 300, 1380)
    d.line([q[0] * PX, q[1] * PX, x, y + hh / 2], fill=(10, 12, 16, 255), width=6)
    d.rounded_rectangle([x - w / 2, y - hh / 2, x + w / 2, y + hh / 2], 22, fill=(10, 12, 16, 225), outline=col + (255,), width=4)
    d.text((x, y - (0 if len(lines) == 1 else 24)), lines[0], font=f1, fill=col, anchor="mm")
    if len(lines) > 1: d.text((x, y + 30), lines[1], font=f2, fill=(255, 255, 255), anchor="mm")

def labels(d, c, t):
    pill(d, c, (0.9, -TH, 2.9), ["BIELA", "concreto comprimido"], t, 7.6, 9.1, BLUE)
    pill(d, c, (1.2, -TH, 1.75), ["TIRANTE", "aço tracionado"], t, 12.6, 13.5, ORANGE, dy=110)
    pill(d, c, (-1.0, -TH, 2.8), ["FURO NA BIELA"], t, 15.0, 16.4, RED, dy=-230)
    pill(d, c, (-1.0, -TH, 3.27), ["TIRANTES EM VOLTA", "amarram o desvio"], t, 20.8, 21.9, ORANGE, dy=-190)
    pill(d, c, (0.9, -TH, 2.9), ["COMPRESSÃO"], t, 23.5, 25.0, BLUE, dy=-70)
    pill(d, c, (0.3, -TH, 1.75), ["TRAÇÃO"], t, 23.5, 25.0, ORANGE, dy=90)
    pill(d, c, (0.3, -TH, 1.75), ["AÇO = FORÇA ÷ fyd", "tirante vira armadura"], t, 25.3, 26.3, ORANGE, dy=-190)
    pill(d, c, (0.9, -TH, 2.9), ["TENSÃO ≤ LIMITE", "biela confere o concreto"], t, 26.4, 27.8, BLUE, dy=-200)

TJ = json.load(open("tarja.json")) if os.path.exists("tarja.json") else None
if TJ is None:
    TJ = dict(estilo=secrets.choice("ABCDEFG"), dur=secrets.choice([1.5, 2.5, 3.5])); json.dump(TJ, open("tarja.json", "w"))
def tarja_img(nchar=None):
    t1, t2 = "O FURO NO CAMINHO DA FORÇA", "viga-parede por dentro"
    if nchar is not None: t1 = t1[:nchar]
    im = Image.new("RGBA", (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 899, 169], fill=(10, 12, 16, 220))
    d.text((450, 62), t1, font=font(50, 800), fill=(245, 190, 45), anchor="mm"); d.text((450, 124), t2, font=font(34, 700), fill=(255, 255, 255), anchor="mm")
    return im
def tarja(fr, t):
    e, du = TJ["estilo"], TJ["dur"]
    if t >= du + 0.3: return
    tin, tout = ease(cl(t / 0.3)), cl((t - du) / 0.3)
    im = tarja_img(); x, y = 90, 255
    if e == "A": y = int(-180 + 435 * tin - 450 * tout)
    elif e == "B":
        im = tarja_img(int(26 * cl(t / 0.9))); y = 870
        if tout > 0: im = im.resize((900, max(2, int(170 * (1 - tout)))))
    elif e == "C":
        y = int(-180 + 435 * min(1, (t / 0.25) ** 2)) - int(30 * abs(math.sin(cl((t - 0.25) / 0.3) * math.pi)))
        if tout > 0: im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - tout))))
    elif e == "D":
        im = im.rotate(8, expand=True, resample=Image.BICUBIC); x = int(-1000 + 1090 * tin + 1100 * tout); y = 240
    elif e == "E": y = int(1700 - 1445 * tin + 1800 * tout * tout)
    elif e == "F":
        sc = 2.5 - 1.5 * tin; im = im.rotate(3, expand=True, resample=Image.BICUBIC); im = im.resize((int(im.width * sc), int(im.height * sc)))
        x, y = int(540 - im.width / 2), int(340 - im.height / 2)
        if tout > 0: im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - tout))))
    elif e == "G":
        if (t < 0.3 or tout > 0):
            if int(t * 30) % 2: return
            x += random.Random(int(t * 30)).randint(-25, 25)
    fr.paste(im, (x, y), im)

def cta(d, t):
    if 27.95 <= t < D - 0.6:
        u = cl((t - 27.95) / 0.14); otext(d, (W / 2, 400), "MANDA", font(int(100 * (0.7 + 0.3 * u)), 900), YEL, 9)
        otext(d, (W / 2, 492), "pra quem vai furar uma viga", font(54, 800), (255, 255, 255), 6)

def frame(t):
    tw = warp(t); c = cam(tw); st = state(tw)
    fr = render_scene(tw, c, st).resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(fr, "RGBA")
    labels(d, c, tw); signs(d, tw); legend(d, t); cta(d, tw); tarja(fr, t)
    return fr

def capa():
    c = dict(th=math.radians(-32), ph=math.radians(22), s=58, tx=-0.75, tz=3.75)
    st = state(21.95); st.update(ax=70, crk=0, dev=False, lift=0, pulse=0, react=False)
    im = render_scene(21.95, c, st, blq=False, shake=False).resize((W, H), Image.NEAREST)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1)
    im = Image.fromarray((np.asarray(im) * v[..., None]).astype(np.uint8))
    b = bloquinho().resize((24 * 11, 38 * 11), Image.NEAREST); im.paste(b, (30, 1240), b)
    d = ImageDraw.Draw(im, "RGBA")
    q = proj(c, (-1.0, -TH, 2.8)); hx, hy = q[0] * PX, q[1] * PX
    A, B = (hx + 330, hy + 300), (hx + 80, hy + 70)
    d.line([A, B], fill=(0, 0, 0, 255), width=40); d.line([A, B], fill=RED + (255,), width=24)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [(B[0] + 40 * math.cos(ang), B[1] + 40 * math.sin(ang)), (B[0] - 60 * math.cos(ang - 0.7), B[1] - 60 * math.sin(ang - 0.7)), (B[0] - 60 * math.cos(ang + 0.7), B[1] - 60 * math.sin(ang + 0.7))]
    d.polygon(tri, fill=RED + (255,), outline=(0, 0, 0, 255), width=8)
    tj = Image.new("RGBA", (1300, 330), (0, 0, 0, 0)); td = ImageDraw.Draw(tj)
    td.rectangle([0, 0, 1300, 330], fill=(10, 12, 16, 235))
    f1 = font(150, 900); w1, w2 = td.textlength("FURO ", font=f1), td.textlength("NA BIELA?", font=f1)
    f1 = font(112, 900); w1, w2 = td.textlength("FURO ", font=f1), td.textlength("NA BIELA?", font=f1); x0 = 650 - (w1 + w2) / 2
    td.text((x0, 105), "FURO ", font=f1, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((x0 + w1, 105), "NA BIELA?", font=f1, fill=(245, 190, 45), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((650, 240), "VIGA-PAREDE POR DENTRO", font=font(72, 900), fill=(245, 190, 45), stroke_width=8, stroke_fill=(0, 0, 0), anchor="mm")
    tj = tj.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(tj, (int(540 - tj.width / 2), int(760 - tj.height / 2)), tj)
    im.save("capa.png"); return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet":
        ts = [0.0, 0.5, 3.3, 5.6, 7.5, 9.6, 11.0, 13.5, 14.95, 15.8, 17.5, 18.6, 20.3, 22.0, 23.2, 24.5, 26.0, 27.3, 28.7, 29.3, 29.7, DN - 0.04]
        sh = Image.new("RGB", (270 * 11, 480 * 2))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % 11) * 270, (i // 11) * 480))
        sh.save("sheet.png"); capa().resize((405, 720)).save("capa_small.png"); print(TJ)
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
