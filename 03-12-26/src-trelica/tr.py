# Reels MBT — treliça metálica: caminho das forças (3D pixel art raio-x) — InovaLab
import json, math, os, random, secrets, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, PX, FPS = 1080, 1920, 4, 30
LW, LH = W // PX, H // PX
CX, CY = 135, 250
NOFF = 0.07                       # narração começa depois dos 2 quadros da capa
NF = 449
D = NF / FPS                      # 14,97 s
TL = D - 0.6                      # início do loop
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
_fc = {}
def font(sz, wg=800):
    k = (sz, wg)
    if k not in _fc:
        f = ImageFont.truetype(FONT, sz); f.set_variation_by_axes([wg]); _fc[k] = f
    return _fc[k]

TP = json.load(open("narr/tempos.json"))
WORDS = [dict(w=p["w"], s=p["start"] + NOFF, e=p["end"] + NOFF, f=p["fala"]) for p in TP["palavras"]]
def wt(word, end=False):
    for w in WORDS:
        if w["w"].strip(".,!?:;").lower() == word: return w["e"] if end else w["s"]
    raise KeyError(word)

BLUE, ORANGE, RED, GREEN, YEL = (60, 185, 255), (255, 150, 40), (240, 50, 50), (70, 220, 90), (245, 190, 45)
NEUT = (205, 210, 222)
ZB, ZT, TH = 2.6, 3.6, 0.14
XS = [-3, -2, -1, 0, 1, 2, 3]

T_TOP, T_BOT, T_DIAG, T_VERT = wt("aperta"), wt("estica"), wt("diagonal"), wt("montante")
T_ZIG0, T_ZIG1 = wt("desce"), wt("apoios", True) + 0.05
T_TIRA, T_RM = wt("tira"), wt("barra", True) + 0.05
T_C0, T_C1 = wt("caminho") - 0.05, wt("acaba") + 0.2
T_CTA = T_RM + 0.1

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(t, a, b): return cl((t - a) / (b - a))
def ease(u): return 1 - (1 - u) ** 3

# barras: (tipo, nó a, nó b)  nó = ('t'|'b', índice)
BARS = []
for i in range(6):
    BARS.append(("top", ("t", i), ("t", i + 1))); BARS.append(("bot", ("b", i), ("b", i + 1)))
for i in range(7): BARS.append(("vert", ("t", i), ("b", i)))
for i in range(3):
    BARS.append(("diag", ("t", i), ("b", i + 1))); BARS.append(("diag", ("t", 6 - i), ("b", 5 - i)))
RMBAR = ("diag", ("t", 0), ("b", 1))

KF = [(0, -30, 18, 37, 0, 2.0), (0.25, -29, 18, 37, 0, 2.0), (0.55, -22, 16, 70, -1.0, 3.1), (2.2, -10, 16, 74, -1.0, 3.1),
      (2.5, 8, 22, 46, 0.3, 2.9), (4.5, 20, 22, 48, 0.3, 2.9), (4.8, -28, 14, 60, 0.6, 2.9), (6.4, -14, 14, 62, 0.6, 2.9),
      (6.7, 10, 18, 84, -1.5, 3.1), (8.55, 24, 18, 88, -1.5, 3.1), (8.85, -24, 20, 38, 0, 2.0), (11.35, -2, 20, 40, 0, 2.0),
      (11.65, 14, 18, 70, -2.2, 3.0), (12.9, 22, 18, 74, -2.2, 3.0), (13.2, -34, 19, 37, 0, 2.0), (TL, -30, 18, 37, 0, 2.0),
      (TL + 0.15, -30, 18, 37, 0, 2.0), (D + 1, -30, 18, 37, 0, 2.0)]
CUTS = [KF[i + 1][0] for i in range(len(KF) - 1) if KF[i + 1][0] - KF[i][0] < 0.5 and KF[i][0] > 0 and KF[i + 1][0] < TL]
IMPACTS = [0.3, T_DIAG, T_ZIG1, T_RM, T_C1]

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

def quad(d, c, pts, n, col, alpha=255, sh=(0, 0)):
    pp = [proj(c, p, sh) for p in pts]
    d.polygon(pp, fill=shade(c, n, col) + (alpha,), outline=(30, 32, 40, min(255, alpha + 80)))

def box(d, c, x0, x1, y0, y1, z0, z1, col, alpha=255, which="front", sh=(0, 0), top=None):
    fs = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0)),
          ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (-1, 0, 0)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (1, 0, 0)),
          ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1))]
    for f in fs:
        n = f[4]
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

def lerp(a, b, v): return tuple(a[k] + (b[k] - a[k]) * v for k in range(3))

def dots(d, c, a, b, t, sh, speed=1.5, gap=0.42, col=YEL):
    L = math.dist(a, b); off = (t * speed) % gap
    while off < L:
        p = proj(c, lerp(a, b, off / L), sh); d.rectangle([p[0] - 1, p[1] - 1, p[0], p[1]], fill=col + (255,)); off += gap

def arrow(d, c, a, b, col, sh, w=2, hl=6):
    A, B = proj(c, a, sh), proj(c, b, sh)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [B, (B[0] - hl * math.cos(ang - 0.5), B[1] - hl * math.sin(ang - 0.5)), (B[0] - hl * math.cos(ang + 0.5), B[1] - hl * math.sin(ang + 0.5))]
    d.line([A, B], fill=(20, 22, 30, 255), width=w + 2); d.polygon(tri, fill=col + (255,), outline=(20, 22, 30, 255)); d.line([A, (B[0] - 3 * math.cos(ang), B[1] - 3 * math.sin(ang))], fill=col + (255,), width=w)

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
    if dt < 0 or dt > 1.2 or t >= TL: return
    if key not in PART:
        r = random.Random(seed); PART[key] = [(r.uniform(-70, 70), r.uniform(-120, -10), r.choice([1, 2, 2, 3])) for _ in range(n)]
    for (vx, vy, sz) in PART[key]:
        x, y = origin[0] + vx * dt, origin[1] + vy * dt + 160 * dt * dt
        d.rectangle([x, y, x + sz, y + sz], fill=col + (int(255 * (1 - dt / 1.2)),))

def state(t):
    s = {}
    loop = t >= TL
    s["loop"] = loop
    s["ax"] = 255 if loop else int(255 - 207 * ramp(t, 0.42, 0.85))          # capa da viga: opaca -> raio-x
    if not loop and t >= T_RM: s["ax"] = int(48 * (1 - ramp(t, T_RM, T_RM + 0.3)))
    s["fight"] = 0.6 <= t < T_TOP - 0.5
    s["gTop"] = ramp(t, T_TOP - 0.45, T_TOP + 0.2)
    s["gBot"] = ramp(t, T_BOT - 0.35, T_BOT + 0.25)
    s["gDiag"] = ramp(t, T_DIAG, T_DIAG + 0.3)
    s["gVert"] = ramp(t, T_VERT, T_VERT + 0.3)
    s["load"] = ramp(t, T_TOP - 0.7, T_TOP - 0.3) if not loop else 0
    s["pulse"] = ramp(t, T_ZIG0, T_ZIG1) if not loop else 0
    s["react"] = T_ZIG1 <= t < T_TIRA + 0.3
    s["blink"] = T_TIRA <= t < T_RM
    s["removed"] = t >= T_RM and not loop
    phi = 0
    if s["removed"]:
        phi = 0.035 * ramp(t, T_RM, T_C0) + 0.012 * math.sin(t * 40) * ramp(t, T_RM, T_C0)
        u = ramp(t, T_C0, T_C1); phi += 0.47 * u * u
        if t > T_C1: phi -= 0.03 * abs(math.sin((t - T_C1) * 14)) * max(0, 1 - (t - T_C1) / 0.4)
    s["phi"] = phi
    s["lift"] = 0.4 * (1 - ramp(t, 0.0, 0.3)) if t < 1 else (0.4 if loop else 0)
    return s

def node(st, n):
    k, i = n; x = XS[i]; z = ZT if k == "t" else ZB
    if st["removed"] and i > 0:
        dx, dz = x - 3, z - ZB; c_, s_ = math.cos(st["phi"]), math.sin(st["phi"])
        return (3 + dx * c_ - dz * s_, 0, ZB + dx * s_ + dz * c_)
    sag = 0.05 * st["load"] * math.sin(math.pi * (x + 3) / 6)
    return (x, 0, z - sag)

def barcol(st, typ, t, idx):
    if st["fight"]:
        return YEL if (int(t * 9) + idx) % 3 == 0 else NEUT
    g = {"top": st["gTop"], "bot": st["gBot"], "diag": st["gDiag"], "vert": st["gVert"]}[typ]
    return (BLUE if typ in ("top", "vert") else ORANGE), g

def render_scene(t, c, st, blq=True, shake=True):
    im = Image.new("RGB", (LW, LH)); sky(im); d = ImageDraw.Draw(im, "RGBA"); clouds(d, c)
    sh = (0, 0)
    if shake:
        for ti in IMPACTS:
            if 0 <= t - ti < 0.45:
                k = (1 - (t - ti) / 0.45) * (6 if ti == T_C1 else 4); sh = (math.sin(t * 90) * k, math.cos(t * 70) * k)
        if st["removed"] and t < T_C0: sh = (math.sin(t * 80) * 1.2, 0)
    xr = st["ax"] < 250
    # solo (diorama)
    for i, col in enumerate([(120, 78, 44), (104, 66, 38), (88, 56, 32)]):
        box(d, c, -3.8, 3.8, -1.0, 1.0, -0.2 * (i + 1) - 0.05, -0.2 * i - 0.05, col, 255, "front", sh)
    box(d, c, -3.8, 3.8, -1.0, 1.0, -0.05, 0, (86, 170, 70), 255, "front", sh, top=(96, 190, 78))
    # pilares
    for sx in (-3, 3):
        box(d, c, sx - 0.42, sx + 0.42, -0.4, 0.4, 0, 0.1, (128, 130, 136), 255, "front", sh)
        box(d, c, sx - 0.16, sx + 0.16, -0.16, 0.16, 0.1, ZB - 0.08, (176, 178, 184), 255, "front", sh)
        if xr and st["gVert"] >= 1 and not st["removed"]: dots(d, c, (sx, -0.17, ZB - 0.1), (sx, -0.17, 0.15), t, sh)
        if st["react"]:
            for k in (-0.25, 0.25): arrow(d, c, (sx + k, -0.45, -0.6 + 0.1 * math.sin(t * 12)), (sx + k, -0.45, -0.08), GREEN, sh)
    # capa da viga (faces de trás)
    if st["ax"] > 0: box(d, c, -3.12, 3.12, -TH, TH, ZB - 0.1, ZT + 0.1, (150, 156, 168), min(120, st["ax"]), "back", sh)
    # treliça
    N = lambda n: node(st, n)
    for idx, (typ, a, b) in enumerate(BARS):
        A, B = N(a), N(b); w = 5 if typ in ("top", "bot") else 4
        if (typ, a, b) == RMBAR:
            if st["removed"]: continue
            if st["blink"]:
                pline(d, c, [A, B], 1, RED if int(t * 10) % 2 == 0 else (120, 40, 50), w + 1, sh); continue
        if st["removed"] and typ in ("top", "bot") and a[1] == 0:          # banzos do 1º painel rompem
            if t > T_C0 + 0.12: continue
            pline(d, c, [A, B], 1, RED, w, sh); continue
        r = barcol(st, typ, t, idx)
        if isinstance(r[0], int): pline(d, c, [A, B], 1, r, w, sh)
        else:
            col, g = r
            pline(d, c, [A, B], 1, NEUT, w, sh)
            if g > 0:
                if typ == "top" or typ == "bot":      # cresce do meio pras pontas
                    M = lerp(A, B, 0.5); pline(d, c, [A, B], 1, col, w, sh) if g >= 1 else pline(d, c, [lerp(A, B, 0.5 - g / 2), lerp(A, B, 0.5 + g / 2)], 1, col, w, sh)
                else: pline(d, c, [A, B], g, col, w, sh)
            if g >= 1 and xr and not st["removed"]:
                if typ == "vert": dots(d, c, A, B, t, sh)
                elif typ == "diag": dots(d, c, B, A, t, sh)
    for k in ("t", "b"):
        for i in range(7):
            q = proj(c, N((k, i)), sh); d.rectangle([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=(60, 64, 76, 255), outline=(20, 22, 30, 255))
    # capa da viga (faces da frente)
    if st["ax"] > 0: box(d, c, -3.12, 3.12, -TH, TH, ZB - 0.1, ZT + 0.1, (150, 156, 168), st["ax"], "front", sh)
    # setas de aperto / estica
    k = 0.1 * math.sin(t * 10)
    if T_TOP - 0.3 <= t < T_BOT - 0.4:
        arrow(d, c, (-2.6 - k, -TH, ZT + 0.32), (-1.5 - k, -TH, ZT + 0.32), BLUE, sh, 3); arrow(d, c, (2.6 + k, -TH, ZT + 0.32), (1.5 + k, -TH, ZT + 0.32), BLUE, sh, 3)
    if T_BOT - 0.2 <= t < T_DIAG - 0.1:
        arrow(d, c, (-1.5 + k, -TH, ZB - 0.32), (-2.6 + k, -TH, ZB - 0.32), ORANGE, sh, 3); arrow(d, c, (1.5 - k, -TH, ZB - 0.32), (2.6 - k, -TH, ZB - 0.32), ORANGE, sh, 3)
    if T_DIAG + 0.1 <= t < T_VERT:
        A, B = N(("t", 1)), N(("b", 2)); M = lerp(A, B, 0.5)
        arrow(d, c, lerp(M, A, 0.15), lerp(M, A, 0.75 + k), ORANGE, sh, 2, 5); arrow(d, c, lerp(M, B, 0.15), lerp(M, B, 0.75 + k), ORANGE, sh, 2, 5)
    if T_VERT + 0.1 <= t < T_ZIG0 - 0.5:
        A, B = N(("t", 2)), N(("b", 2)); M = lerp(A, B, 0.5)
        arrow(d, c, lerp(M, A, 1.0 + k), lerp(M, A, 0.3), BLUE, sh, 2, 5); arrow(d, c, lerp(M, B, 1.0 + k), lerp(M, B, 0.3), BLUE, sh, 2, 5)
    if st["fight"]:
        for i, xx in enumerate((-2.5, -1.5, -0.5)):
            kk = 0.12 * math.sin(t * 16 + i * 2)
            arrow(d, c, (xx - 0.3 - kk, -TH, 3.1), (xx - 0.02, -TH, 3.1), RED, sh, 2, 4); arrow(d, c, (xx + 0.3 + kk, -TH, 3.1), (xx + 0.02, -TH, 3.1), RED, sh, 2, 4)
    # cargas nos nós de cima
    if st["load"] > 0 and not st["removed"]:
        for i in range(1, 6):
            if i == 3: continue
            p = N(("t", i)); b = 0.05 * math.sin(t * 7 + i)
            arrow(d, c, (p[0], 0, p[2] + 0.75 + b + 0.5 * (1 - st["load"])), (p[0], 0, p[2] + 0.14), RED, sh, 2, 5)
    if not st["removed"]:
        lz = st["lift"] + 0.08 * math.sin(t * 6)
        arrow(d, c, (0, 0, ZT + 1.25 + lz), (0, 0, ZT + 0.16 + lz), RED, sh, 3)
    # pulso da carga em zigue-zague
    u = st["pulse"]
    if 0 < u < 1:
        def blob(p, r=4):
            q = proj(c, p, sh); d.ellipse([q[0] - r - 2, q[1] - r - 2, q[0] + r + 2, q[1] + r + 2], fill=(255, 240, 150, 120)); d.rectangle([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=YEL + (255,), outline=(20, 22, 30, 255))
        for sg in (-1, 1):
            path = [N(("t", 3)), N(("b", 3))]
            for j in (1, 2, 3):
                i = 3 + sg * j; path += [N(("t", i)), N(("b", i))]
            path.append((3 * sg, 0, 0.15))
            L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; tot = sum(L) * u
            for i, l in enumerate(L):
                if tot <= l:
                    blob(lerp(path[i], path[i + 1], tot / l))
                    for k2 in range(1, 4):       # rastro
                        tt = tot - 0.18 * k2
                        if tt > 0: q = proj(c, lerp(path[i], path[i + 1], tt / l), sh); d.rectangle([q[0] - 2, q[1] - 2, q[0] + 1, q[1] + 1], fill=YEL + (200 - 50 * k2,))
                    break
                tot -= l
    if t >= TL: PARTOFF = True
    else: PARTOFF = False
    for sx in (-3, 3): particles(d, "g%d" % sx, T_ZIG1, t, proj(c, (sx, -0.4, 0.1), sh), GREEN, 30, sx + 5)
    particles(d, "h0", 0.3, t, proj(c, (0, -TH, ZT), sh), (170, 176, 188), 26, 2)
    particles(d, "rm", T_RM, t, proj(c, (-2.5, 0, 3.1), sh), RED, 30, 4)
    particles(d, "rm2", T_RM, t, proj(c, (0, -TH, 3.1), sh), (170, 176, 188), 34, 8)
    particles(d, "cr", T_C1, t, proj(c, (-1.5, -0.3, 0.1), sh), (150, 110, 70), 44, 6)
    particles(d, "cr2", T_C1, t, proj(c, (-0.6, -0.3, 0.6), sh), (220, 224, 232), 30, 9)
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
    if abs(t - TL) < 0.07: fl = 120
    if fl: d.rectangle([0, 0, LW, LH], fill=(255, 255, 255, fl))
    return im

# ---------- textos (resolução cheia) ----------
KW = {"compressão": BLUE, "aperta": BLUE, "montante": BLUE, "empurra": BLUE, "tração": ORANGE, "estica": ORANGE, "diagonal": ORANGE, "puxa": ORANGE,
      "apoios": GREEN, "barra": RED, "acaba": RED, "treliça": YEL, "carga": RED, "força": YEL, "zigue-zague": YEL, "brigando": YEL}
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
    if t > TL: return
    for bi, b in enumerate(BLOCKS):
        end = BLOCKS[bi + 1][0]["s"] if bi + 1 < len(BLOCKS) else b[-1]["e"] + 0.3
        if b[0]["s"] - 0.03 <= t < min(end, b[-1]["e"] + 0.6):
            f = font(78, 800); ws = [x["w"].upper() for x in b]; sp = 22
            wd = [d.textlength(x, font=f) for x in ws]; x = W / 2 - (sum(wd) + sp * (len(ws) - 1)) / 2
            for k, x_ in enumerate(b):
                if t >= x_["s"] - 0.03:
                    u = cl((t - x_["s"] + 0.03) / 0.12); sz = int(78 * (0.7 + 0.3 * u))
                    otext(d, (x + wd[k] / 2, 1480), ws[k], font(sz, 800), KW.get(clean(x_["w"]), (255, 255, 255)), 7)
                x += wd[k] + sp
            return

SIGNS = [(T_TOP - 0.25, 1.5, "1 • APERTA", BLUE, "banzo de cima: compressão"), (T_BOT - 0.15, 1.5, "2 • ESTICA", ORANGE, "banzo de baixo: tração"),
         (T_ZIG0 + 0.1, 1.7, "3 • ZIGUE-ZAGUE", YEL, "da carga até o apoio")]
def signs(d, t):
    for (t0, dur, s, col, sub) in SIGNS:
        if t0 <= t < t0 + dur:
            u = cl((t - t0) / 0.14); a = 1 - ramp(t, t0 + dur - 0.15, t0 + dur)
            if a <= 0: return
            f = 96 if len(s) > 12 else 124
            sz = int(f * (0.7 + 0.3 * u)); otext(d, (W / 2, 340), s, font(sz, 900), col, 9); otext(d, (W / 2, 432), sub, font(46, 700), (255, 255, 255), 5)

def pill(d, c, p3, lines, t, t0, t1, col, dy=-70):
    if not (t0 <= t < t1): return
    q = proj(c, p3); x, y = q[0] * PX, q[1] * PX + dy
    f1, f2 = font(52, 900), font(36, 700)
    w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2) if len(lines) > 1 else 0) + 44
    hh = 76 if len(lines) == 1 else 122
    x = cl(x, w / 2 + 40, W - w / 2 - 40); y = cl(y, 300, 1360)
    d.line([q[0] * PX, q[1] * PX, x, y], fill=(10, 12, 16, 255), width=6)
    d.rounded_rectangle([x - w / 2, y - hh / 2, x + w / 2, y + hh / 2], 22, fill=(10, 12, 16, 225), outline=col + (255,), width=4)
    d.text((x, y - (0 if len(lines) == 1 else 24)), lines[0], font=f1, fill=col, anchor="mm")
    if len(lines) > 1: d.text((x, y + 30), lines[1], font=f2, fill=(255, 255, 255), anchor="mm")

def labels(d, c, t):
    pill(d, c, (-1.5, 0, 3.1), ["DIAGONAL PUXA", "tração, igual corda"], t, T_DIAG + 0.1, T_VERT, ORANGE, dy=-330)
    pill(d, c, (-1.0, 0, 3.1), ["MONTANTE EMPURRA", "compressão, igual pilar"], t, T_VERT + 0.1, T_ZIG0 - 0.55, BLUE, dy=-330)
    pill(d, c, (3, -0.16, 1.2), ["APOIO"], t, T_ZIG1, T_TIRA, GREEN, dy=-60)
    pill(d, c, (-2.5, 0, 3.1), ["SEM ESSA BARRA..."], t, T_TIRA + 0.1, T_RM, RED, dy=-330)

TJ = json.load(open("tarja.json")) if os.path.exists("tarja.json") else None
if TJ is None:
    TJ = dict(estilo=secrets.choice("ABCDEFG"), dur=1.5); json.dump(TJ, open("tarja.json", "w"))
T1, T2 = "A BRIGA DENTRO DA TRELIÇA", "quem puxa e quem empurra"
def tarja_img(nchar=None):
    t1 = T1 if nchar is None else T1[:nchar]
    im = Image.new("RGBA", (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 899, 169], fill=(10, 12, 16, 220))
    d.text((450, 62), t1, font=font(52, 800), fill=(245, 190, 45), anchor="mm"); d.text((450, 124), T2, font=font(34, 700), fill=(255, 255, 255), anchor="mm")
    return im
def tarja(fr, t):
    e, du = TJ["estilo"], TJ["dur"]
    if t >= du + 0.3: return
    tin, tout = ease(cl(t / 0.3)), cl((t - du) / 0.3)
    im = tarja_img(); x, y = 90, 255
    if e == "A": y = int(-180 + 435 * tin - 450 * tout)
    elif e == "B":
        im = tarja_img(int(len(T1) * cl(t / 0.8))); y = 270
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
    if T_CTA <= t < TL:
        u = cl((t - T_CTA) / 0.14); otext(d, (W / 2, 400), "MANDA", font(int(100 * (0.7 + 0.3 * u)), 900), YEL, 9)
        otext(d, (W / 2, 492), "pra quem tá estudando treliça", font(52, 800), (255, 255, 255), 6)

def frame(t):
    c = cam(t); st = state(t)
    fr = render_scene(t, c, st).resize((W, H), Image.NEAREST)
    d = ImageDraw.Draw(fr, "RGBA")
    labels(d, c, t); signs(d, t); legend(d, t); cta(d, t); tarja(fr, t)
    return fr

def capa():
    c = dict(th=math.radians(30), ph=math.radians(22), s=64, tx=-1.2, tz=4.3)
    tt = T_ZIG0 - 0.3; st = state(tt); st.update(ax=60, lift=0, pulse=0, react=False, load=1)
    im = render_scene(tt, c, st, blq=False, shake=False).resize((W, H), Image.NEAREST)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * np.clip((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1)
    im = Image.fromarray((np.asarray(im) * v[..., None]).astype(np.uint8))
    b = bloquinho().resize((24 * 11, 38 * 11), Image.NEAREST); im.paste(b, (30, 1240), b)
    d = ImageDraw.Draw(im, "RGBA")
    q = proj(c, (-1.5, 0, 3.1)); hx, hy = q[0] * PX, q[1] * PX
    A, B = (hx - 150, hy + 330), (hx - 20, hy + 60)
    d.line([A, B], fill=(0, 0, 0, 255), width=40); d.line([A, B], fill=RED + (255,), width=24)
    ang = math.atan2(B[1] - A[1], B[0] - A[0])
    tri = [(B[0] + 40 * math.cos(ang), B[1] + 40 * math.sin(ang)), (B[0] - 60 * math.cos(ang - 0.7), B[1] - 60 * math.sin(ang - 0.7)), (B[0] - 60 * math.cos(ang + 0.7), B[1] - 60 * math.sin(ang + 0.7))]
    d.polygon(tri, fill=RED + (255,), outline=(0, 0, 0, 255), width=8)
    tj = Image.new("RGBA", (1300, 330), (0, 0, 0, 0)); td = ImageDraw.Draw(tj)
    td.rectangle([0, 0, 1300, 330], fill=(10, 12, 16, 235))
    f1 = font(138, 900); w1, w2 = td.textlength("QUEM ", font=f1), td.textlength("PUXA?", font=f1); x0 = 650 - (w1 + w2) / 2
    td.text((x0, 100), "QUEM ", font=f1, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((x0 + w1, 100), "PUXA?", font=f1, fill=(245, 190, 45), stroke_width=10, stroke_fill=(0, 0, 0), anchor="lm")
    td.text((650, 238), "QUEM EMPURRA?", font=font(98, 900), fill=(245, 190, 45), stroke_width=8, stroke_fill=(0, 0, 0), anchor="mm")
    tj = tj.rotate(4, expand=True, resample=Image.BICUBIC); im.paste(tj, (int(540 - tj.width / 2), int(760 - tj.height / 2)), tj)
    im.save("capa.png"); return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sheet":
        ts = [0.07, 0.2, 0.4, 0.9, 1.6, 2.6, 3.4, 4.2, 5.0, 5.8, 6.75, 7.3, 7.9, 8.5, 9.1, 9.8, 10.6, 11.3, 11.5, 12.0, 12.4, 12.7, 13.2, 13.6, 13.85, 14.0, 14.3, TL + 0.3]
        sh = Image.new("RGB", (270 * 10, 480 * 3))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % 10) * 270, (i // 10) * 480))
        sh.save("sheet.png"); capa().resize((405, 720)).save("capa_small.png"); print(TJ, CUTS, IMPACTS)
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
