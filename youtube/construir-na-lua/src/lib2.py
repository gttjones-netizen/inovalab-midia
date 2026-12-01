import skia, math, random, json, os
import numpy as np

W, H, FPS = 1920, 1080, 30
D = os.path.dirname(os.path.abspath(__file__))
TF = {w: skia.Typeface.MakeFromFile(f"{D}/fonts/m{w}.ttf") for w in (700, 800, 900)}
YEL = (245, 190, 45); WHITE = (255, 255, 255); BLK = (0, 0, 0); CYAN = (90, 215, 240); RED = (235, 75, 60)
GRN = (80, 205, 110); ORANGE = (245, 135, 35); SPACE = (7, 9, 18); GREY = (150, 155, 165); DGREY = (58, 62, 72)
REG = (96, 100, 110); REG2 = (70, 73, 82); REG3 = (48, 50, 58); BRICK = (188, 92, 62); BRICK2 = (160, 74, 50)
SKIN = (225, 180, 140); PAPER = (20, 42, 78)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return eio((t - a) / max(b - a, 1e-6))
def lin(t, a, b): return clamp((t - a) / max(b - a, 1e-6))
def pop(t, a, d=0.35):
    x = clamp((t - a) / d)
    return 0 if t < a else 1 + 0.18 * math.sin(x * math.pi) * (1 - x)
def mixc(a, b, k): return tuple(lerp(a[i], b[i], clamp(k)) for i in range(3))
def col(c, a=1.0): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * clamp(a)))


class G:
    def __init__(s):
        s.surf = skia.Surface(W, H); s.cv = s.surf.getCanvas()

    def P(s, c, a=1.0, stroke=0, cap=True):
        p = skia.Paint(AntiAlias=True, Color=col(c, a))
        if stroke:
            p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
            p.setStrokeJoin(skia.Paint.kRound_Join)
            if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
        return p

    def clear(s, c=SPACE): s.cv.clear(col(c))
    def rect(s, x, y, w, h, c, a=1.0, r=0, stroke=0):
        if w <= 0 or h <= 0 or a <= 0: return
        rc = skia.Rect.MakeXYWH(x, y, w, h)
        if r: s.cv.drawRoundRect(rc, r, r, s.P(c, a, stroke))
        else: s.cv.drawRect(rc, s.P(c, a, stroke, cap=False))
    def circ(s, x, y, r, c, a=1.0, stroke=0):
        if r > 0 and a > 0: s.cv.drawCircle(x, y, r, s.P(c, a, stroke))
    def oval(s, x, y, rx, ry, c, a=1.0, stroke=0):
        if rx > 0 and ry > 0 and a > 0: s.cv.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), s.P(c, a, stroke))
    def line(s, x1, y1, x2, y2, c, w=4, a=1.0):
        if a > 0: s.cv.drawLine(x1, y1, x2, y2, s.P(c, a, w))
    def path(s, pts, c, a=1.0, stroke=0, close=True):
        if a <= 0 or len(pts) < 2: return
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        if close: p.close()
        s.cv.drawPath(p, s.P(c, a, stroke))
    def arc(s, x, y, r, a0, a1, c, w=6, a=1.0, fill=False):
        if a <= 0 or r <= 0: return
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), a0, a1 - a0)
        if fill: p.lineTo(x, y); p.close(); s.cv.drawPath(p, s.P(c, a))
        else: s.cv.drawPath(p, s.P(c, a, w))
    def dash(s, x1, y1, x2, y2, c, w=3, a=1.0, on=14, off=10):
        L = math.hypot(x2 - x1, y2 - y1); n = int(L / (on + off)) + 1
        for i in range(n):
            k0 = i * (on + off) / L; k1 = min(1, (i * (on + off) + on) / L)
            if k0 >= 1: break
            s.line(lerp(x1, x2, k0), lerp(y1, y2, k0), lerp(x1, x2, k1), lerp(y1, y2, k1), c, w, a)
    def arrow(s, x1, y1, x2, y2, c, w=8, a=1.0, head=None):
        if a <= 0: return
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 2: return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L; hd = head or w * 3.2; hd = min(hd, L)
        bx, by = x2 - ux * hd, y2 - uy * hd
        s.line(x1, y1, bx, by, c, w, a)
        s.path([(x2, y2), (bx - uy * hd * 0.6, by + ux * hd * 0.6), (bx + uy * hd * 0.6, by - ux * hd * 0.6)], c, a)
    def tw(s, txt, size, wt=900): return skia.Font(TF[wt], size).measureText(txt)
    def text(s, txt, x, y, size, c=WHITE, wt=900, anchor="mm", a=1.0, ol=BLK, ow=None, maxw=None):
        if a <= 0 or not txt: return
        f = skia.Font(TF[wt], size); w = f.measureText(txt)
        if maxw and w > maxw:
            size = size * maxw / w; f = skia.Font(TF[wt], size); w = f.measureText(txt)
        if anchor[0] == "m": x -= w / 2
        elif anchor[0] == "r": x -= w
        if anchor[1] == "m": y += size * 0.36
        elif anchor[1] == "t": y += size * 0.74
        if ol is not None:
            ow = ow if ow is not None else max(4, size * 0.16)
            s.cv.drawString(txt, x, y, f, s.P(ol, a, ow))
        s.cv.drawString(txt, x, y, f, s.P(c, a))
    def label(s, txt, x, y, size=44, c=WHITE, bg=(12, 16, 28), a=1.0, wt=800, anchor="mm", border=None):
        if a <= 0: return
        w = s.tw(txt, size, wt); px = size * 0.55; hh = size * 1.55
        x0 = x - w / 2 if anchor[0] == "m" else (x if anchor[0] == "l" else x - w)
        s.rect(x0 - px, y - hh / 2, w + 2 * px, hh, bg, a * 0.88, r=hh * 0.28)
        if border: s.rect(x0 - px, y - hh / 2, w + 2 * px, hh, border, a, r=hh * 0.28, stroke=4)
        s.text(txt, x0, y, size, c, wt, "lm", a, ol=None)
    def check(s, x, y, r, c=GRN, a=1.0, w=None):
        s.path([(x - r, y), (x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.7)], c, a, stroke=w or r * 0.36, close=False)
    def cross(s, x, y, r, c=RED, a=1.0, w=None):
        s.line(x - r, y - r, x + r, y + r, c, w or r * 0.36, a); s.line(x - r, y + r, x + r, y - r, c, w or r * 0.36, a)
    def cam(s, cx, cy, z=1.0, rot=0.0, shake=0.0, T=0.0):
        s.cv.save(); s.cv.translate(W / 2 + shake * math.sin(T * 61), H / 2 + shake * 0.7 * math.cos(T * 47))
        s.cv.scale(z, z)
        if rot: s.cv.rotate(rot)
        s.cv.translate(-cx, -cy)
    def push(s, x=0, y=0, sc=1.0, rot=0.0):
        s.cv.save(); s.cv.translate(x, y)
        if rot: s.cv.rotate(rot)
        if sc != 1.0: s.cv.scale(sc, sc)
    def pop(s): s.cv.restore()
    def clip(s, x, y, w, h): s.cv.save(); s.cv.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    def clipc(s, x, y, r):
        s.cv.save(); p = skia.Path(); p.addCircle(x, y, r); s.cv.clipPath(p, True)
    def array(s): return s.surf.toarray(colorType=skia.kRGBA_8888_ColorType)


# ---------- cenário ----------
_r = random.Random(7)
STARS = [(_r.uniform(-400, W + 400), _r.uniform(-300, H), _r.choice([1.5, 2, 2, 3, 4]), _r.uniform(0, 6.28)) for _ in range(260)]
def stars(g, T, a=1.0, ymax=H):
    for x, y, r, ph in STARS:
        if y < ymax: g.circ(x, y, r, WHITE, a * (0.45 + 0.4 * math.sin(T * 1.3 + ph)))

def earth(g, x, y, r, a=1.0):
    g.circ(x, y, r * 1.12, (70, 140, 255), 0.14 * a)
    g.clipc(x, y, r)
    g.circ(x, y, r, (40, 110, 210), a)
    for dx, dy, rr in [(-0.35, -0.2, 0.42), (0.3, 0.25, 0.36), (0.1, -0.55, 0.22), (-0.5, 0.5, 0.25)]:
        g.oval(x + dx * r, y + dy * r, rr * r, rr * r * 0.7, (70, 170, 95), a)
    for dx, dy, rr in [(0.1, -0.1, 0.5), (-0.3, 0.3, 0.4), (0.45, 0.55, 0.3)]:
        g.oval(x + dx * r, y + dy * r, rr * r, rr * r * 0.16, WHITE, 0.75 * a)
    g.circ(x + r * 0.55, y + r * 0.3, r * 1.25, (0, 0, 10), 0.0)
    g.pop()
    g.clipc(x, y, r); g.circ(x - r * 0.75, y - r * 0.2, r * 1.5, (0, 0, 12), 0.0); g.pop()

_rc = random.Random(11)
CRAT = [(_rc.uniform(-600, W + 600), _rc.uniform(0.15, 0.95), _rc.uniform(30, 110)) for _ in range(26)]
SPECK = [(_rc.uniform(-600, W + 600), _rc.uniform(0, 1), _rc.uniform(2, 6), _rc.random()) for _ in range(420)]
def moon_ground(g, y, x0=-800, x1=W + 800, depth=1200, hills=True):
    """vista: horizonte em y, chão cinza para baixo"""
    if hills:
        pts = [(x0, y)]
        for i in range(0, 41):
            x = lerp(x0, x1, i / 40); pts.append((x, y - 26 - 22 * math.sin(i * 0.9) - 16 * math.sin(i * 2.3 + 1)))
        pts.append((x1, y)); g.path(pts, REG3)
    g.rect(x0, y, x1 - x0, depth, REG2)
    g.rect(x0, y, x1 - x0, 10, GREY)
    for cx, k, r in CRAT:
        yy = y + 30 + k * 380; sc = 0.4 + k * 0.8
        g.oval(cx, yy, r * sc, r * sc * 0.28, REG3); g.oval(cx, yy + 4 * sc, r * sc * 0.82, r * sc * 0.2, (60, 62, 70))
    for sx, k, r, v in SPECK:
        g.circ(sx, y + 14 + k * 600, r * 0.6, REG if v > 0.5 else REG3, 0.8)

def moon_section(g, y, x0=-800, x1=W + 800, depth=1400, loose=46):
    """corte: superfície em y, camadas para baixo"""
    g.rect(x0, y, x1 - x0, depth, REG3)
    g.rect(x0, y, x1 - x0, loose, REG)
    for sx, k, r, v in SPECK:
        yy = y + k * 900
        g.circ(sx, yy, r * (0.5 if yy < y + loose else 0.9), (120, 124, 134) if yy < y + loose else (62, 65, 74), 0.9)
    g.rect(x0, y, x1 - x0, 8, GREY)

def earth_ground(g, y, x0=-800, x1=W + 800):
    g.rect(x0, y, x1 - x0, 1400, (104, 78, 54)); g.rect(x0, y, x1 - x0, 26, (96, 170, 78))

def sun(g, x, y, r):
    for i in range(5): g.circ(x, y, r * (1 + i * 0.35), (255, 230, 150), 0.10)
    g.circ(x, y, r, (255, 240, 190))

_rb = random.Random(3)
def bricks_of(w, h, bw=64, bh=30):
    out = []; row = 0; y = 0
    while y < h:
        x = -(bw // 2 if row % 2 else 0)
        while x < w:
            xa = max(0, x); xb = min(w, x + bw - 4)
            if xb - xa > 6: out.append((xa, y, xb - xa, bh - 4, _rb.uniform(-1, 1), _rb.uniform(-1, 1), _rb.uniform(-1, 1), _rb.random()))
            x += bw
        y += bh; row += 1
    return out
HB = bricks_of(420, 270)
def house(g, x, y, sc=1.0, ex=0.0, bulge=0.0, a=1.0, roof=True, door=True, grav=0.0):
    """casa de tijolo; (x,y)=centro da base. ex: 0..n explosão (s), bulge 0..1"""
    w, h = 420, 270
    g.push(x, y, sc)
    for bx, by, bw, bh, vx, vy, vr, k in HB:
        cx = bx + bw / 2 - w / 2; cy = by + bh / 2 - h
        ox = cx * bulge * 0.10; oy = (cy + h / 2) * bulge * 0.06
        if ex > 0:
            d = math.hypot(cx, cy + h / 2) + 1; sp = 260 + 420 * k
            ox += (cx / d * sp + vx * 120) * ex; oy += ((cy + h / 2) / d * sp + vy * 120 - 60) * ex + grav * ex * ex
        g.cv.save(); g.cv.translate(cx + ox, cy + oy)
        if ex > 0: g.cv.rotate(vr * 220 * ex)
        g.rect(-bw / 2, -bh / 2, bw, bh, BRICK if k > 0.35 else BRICK2, a, r=3); g.cv.restore()
    if door and ex <= 0:
        g.rect(-40, -120, 80, 120, (86, 60, 44), a, r=4); g.rect(90, -200, 80, 70, (150, 200, 235), a, r=4); g.rect(-170, -200, 80, 70, (150, 200, 235), a, r=4)
    if roof:
        ry = -h - 150 * ex * 2.2 if ex > 0 else -h
        g.cv.save(); g.cv.translate(0, ry + (grav * ex * ex if ex > 0 else 0))
        if ex > 0: g.cv.rotate(-25 * ex)
        g.path([(-w / 2 - 34, 0), (0, -150), (w / 2 + 34, 0)], (120, 60, 48), a); g.cv.restore()
    g.pop()

def dome(g, x, y, r, shell=(215, 220, 228), inner=(26, 46, 70), th=16, a=1.0, air=0.0, floor=True):
    g.arc(x, y, r, 180, 360, shell, a=a, fill=True)
    g.arc(x, y, r - th, 180, 360, mixc(inner, (40, 110, 150), air), a=a, fill=True)
    if floor: g.rect(x - r, y - 6, 2 * r, 14, shell, a, r=4)

def press_arrows(g, x, y, r, n=7, L=70, c=CYAN, a=1.0, T=0.0, w=8):
    for i in range(n):
        ang = math.radians(180 + (i + 0.5) * 180 / n); k = 0.5 + 0.5 * math.sin(T * 5 + i)
        x1 = x + math.cos(ang) * (r - L - 10); y1 = y + math.sin(ang) * (r - L - 10)
        x2 = x + math.cos(ang) * (r - 14 + 10 * k); y2 = y + math.sin(ang) * (r - 14 + 10 * k)
        g.arrow(x1, y1, x2, y2, c, w, a)

def bloquinho(g, x, feet, s=6, eyes="normal", space=True, look=0.0, arm="idle", a=1.0, flip=False, hammer=0.0):
    g.push(x, feet, 1.0)
    if flip: g.cv.scale(-1, 1)
    suit = (236, 238, 242) if space else (245, 200, 30); leg = (190, 194, 202) if space else (90, 90, 95)
    R = lambda x0, y0, x1, y1, c, r=1.2: g.rect(x0 * s, y0 * s, (x1 - x0) * s, (y1 - y0) * s, c, a, r=r * s * 0.3)
    R(-4, -9, -1, 0, leg); R(1, -9, 4, 0, leg); R(-5, -2, -1, 0, (60, 62, 70)); R(1, -2, 5, 0, (60, 62, 70))
    R(-5, -19, 5, -9, suit); R(-5, -14, 5, -12.4, YEL if space else (210, 215, 220))
    hand = (200, 204, 212) if space else SKIN
    if arm == "up":
        R(-7, -26, -5, -17, suit); R(5, -26, 7, -17, suit); R(-7, -28, -5, -26, hand); R(5, -28, 7, -26, hand)
    elif arm == "point":
        R(5, -18, 13, -15, suit); R(13, -18, 15, -15, hand); R(-7, -18, -5, -11, suit)
    elif arm == "hammer":
        g.cv.save(); g.cv.translate(5 * s, -17 * s); g.cv.rotate(-70 + 95 * hammer)
        R(0, -1.5, 9, 1.5, suit); R(8, -2, 10, 2, hand); R(9, -9, 10.4, 2, (150, 110, 70)); R(7, -12, 12.4, -8, (120, 124, 134))
        g.cv.restore(); R(-7, -18, -5, -11, suit)
    else:
        R(-7, -18, -5, -11, suit); R(5, -18, 7, -11, suit); R(-7, -11, -5, -9, hand); R(5, -11, 7, -9, hand)
    R(-5, -29, 5, -19, SKIN)
    lx = look * 1.0
    if eyes == "wide":
        R(-4, -27, -1, -23, WHITE); R(1, -27, 4, -23, WHITE); R(-3 + lx, -26, -2 + lx, -24, BLK, 0.5); R(2 + lx, -26, 3 + lx, -24, BLK, 0.5); R(-1, -22, 1, -20, (120, 40, 40))
    elif eyes == "sad":
        R(-4, -26, -2, -24, WHITE); R(2, -26, 4, -24, WHITE); R(-3, -25, -2, -24, BLK, 0.5); R(3, -25, 4, -24, BLK, 0.5); R(-2, -21, 2, -20.2, (120, 60, 50))
    else:
        R(-4, -26, -2, -24, WHITE); R(2, -26, 4, -24, WHITE); R(-3 + lx, -26, -2 + lx, -25, BLK, 0.5); R(3 + lx, -26, 4 + lx, -25, BLK, 0.5); R(-2, -21, 2, -20, (120, 60, 50))
    R(-6, -32, 6, -29, ORANGE); R(-4, -34, 4, -32, ORANGE); R(-7, -30, 7, -29, (220, 110, 20))
    if space:
        g.circ(0, -26 * s, 10.5 * s, (170, 225, 255), 0.16 * a); g.circ(0, -26 * s, 10.5 * s, (230, 240, 250), a, stroke=s * 0.9)
        g.arc(0, -26 * s, 8.3 * s, 200, 250, WHITE, w=s * 0.8, a=0.7 * a)
        R(-8, -20, -5, -9, (200, 204, 212))
    g.pop()

def lander(g, x, y, s=1.0, flame=0.0, a=1.0):
    g.push(x, y, s)
    for sx in (-1, 1):
        g.line(sx * 40, -60, sx * 90, 0, GREY, 8, a); g.rect(sx * 90 - 22, -6, 44, 10, GREY, a, r=4)
    g.path([(-70, -60), (-50, -150), (50, -150), (70, -60)], (214, 180, 70), a)
    g.rect(-50, -230, 100, 86, (205, 210, 220), a, r=14); g.circ(0, -190, 20, (40, 70, 110), a)
    g.path([(-26, -60), (26, -60), (36, -30), (-36, -30)], DGREY, a)
    if flame > 0:
        g.path([(-30, -30), (30, -30), (0, -30 + 150 * flame)], (255, 200, 90), 0.9 * a); g.path([(-16, -30), (16, -30), (0, -30 + 90 * flame)], WHITE, 0.9 * a)
    g.pop()

def rocket(g, x, y, s=1.0, rot=0.0, flame=1.0, a=1.0):
    g.push(x, y, s, rot)
    g.path([(-22, 60), (22, 60), (0, 60 + 70 * flame)], (255, 190, 80), a)
    g.rect(-22, -60, 44, 120, (225, 228, 235), a, r=8); g.path([(-22, -56), (0, -110), (22, -56)], RED, a)
    g.path([(-22, 20), (-48, 62), (-22, 60)], RED, a); g.path([(22, 20), (48, 62), (22, 60)], RED, a); g.circ(0, -20, 11, (60, 110, 170), a)
    g.pop()

def moon_globe(g, x, y, r, a=1.0):
    g.circ(x, y, r, (168, 172, 180), a)
    g.clipc(x, y, r)
    for dx, dy, rr in [(-0.3, -0.35, 0.3), (0.15, -0.25, 0.22), (0.3, 0.05, 0.18), (-0.45, 0.1, 0.2), (0.05, 0.25, 0.16), (-0.15, -0.05, 0.14)]:
        g.oval(x + dx * r, y + dy * r, rr * r, rr * r * 0.85, (120, 124, 134), a)
    for dx, dy, rr in [(0.5, 0.55, 0.07), (-0.2, 0.6, 0.09), (0.35, -0.6, 0.06), (-0.62, -0.45, 0.05), (0.1, 0.75, 0.06), (0.62, -0.1, 0.05)]:
        g.circ(x + dx * r, y + dy * r, rr * r, (140, 144, 154), a); g.circ(x + dx * r, y + dy * r, rr * r, (190, 194, 202), a, stroke=3)
    g.circ(x + r * 0.5, y + r * 0.15, r * 1.3, (0, 0, 10), 0.0)
    g.pop()

# ---------- linha do tempo ----------
TP = json.load(open(f"{D}/narr/tempos.json", encoding="utf-8"))
FA = {f["id"]: f for f in TP["falas"]}
CH = ["c0", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]
OFF = {k: (0.0 if k == "c0" else FA[k + "_0"]["start"] - 0.5) for k in CH}
TAIL = 20.0
TOTAL = TP["duracao"] + TAIL
def S(k, i): return FA[f"{k}_{i}"]["start"] - OFF[k]
def E(k, i): return FA[f"{k}_{i}"]["end"] - OFF[k]
def Wd(k, i, frag, nth=0):
    n = 0
    for p in FA[f"{k}_{i}"]["palavras"]:
        if frag.lower() in p["w"].lower():
            if n == nth: return p["start"] - OFF[k]
            n += 1
    raise KeyError(f"{k}_{i}: {frag}")
