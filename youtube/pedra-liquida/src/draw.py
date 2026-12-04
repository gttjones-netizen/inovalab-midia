from lib import *

GY = 156
WOOD = (176, 122, 70); WOOD_D = (120, 80, 46); WOOD_L = (205, 160, 105)
CONC_D = (120, 120, 120); CONC_L = (196, 196, 194); STEEL = (150, 172, 205); DARK = (40, 44, 52)
ROOF = (150, 62, 48); GLASS = (150, 215, 245); SKIN = (225, 180, 140)
BRICK = texmap((186, 96, 66), 12, 21)
WOODT = texmap((176, 122, 70), 10, 22)
CHAR = texmap((34, 30, 28), 6, 23)
GRAV = texmap((110, 112, 120), 22, 24)
SANDP = texmap((226, 196, 120), 10, 25)
CEM = texmap((178, 180, 184), 6, 26)
WHITEW = texmap((238, 234, 224), 5, 27)


def base(img, gy=GY, night=0.0, sunset=0.0):
    sky(img, night, sunset); ground_strip(img, gy)


def _mask(pts):
    m = Image.new("L", (LW, LH), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return np.array(m) > 0


def tex_poly(img, pts, tex, outline=None):
    m = _mask(pts); img[m] = tex[m]
    if outline: line(img, pts + [pts[0]], outline, 1)


def dashed(img, x, y0=0, y1=LH, col=WHITE):
    for y in range(y0, y1, 6): img[y:y + 3, x:x + 1] = col


def check(img, x, y, s=1, col=GRN):
    line(img, [(x - 5 * s, y), (x - 1 * s, y + 4 * s), (x + 6 * s, y - 5 * s)], BLK, 3 * s + 2)
    line(img, [(x - 5 * s, y), (x - 1 * s, y + 4 * s), (x + 6 * s, y - 5 * s)], col, 3 * s)


def cross(img, x, y, s=1, col=RED):
    for a in ([(x - 5 * s, y - 5 * s), (x + 5 * s, y + 5 * s)], [(x - 5 * s, y + 5 * s), (x + 5 * s, y - 5 * s)]): line(img, a, BLK, 3 * s + 2)
    for a in ([(x - 5 * s, y - 5 * s), (x + 5 * s, y + 5 * s)], [(x - 5 * s, y + 5 * s), (x + 5 * s, y - 5 * s)]): line(img, a, col, 3 * s)


# ---------------- casa-fôrma (cena do Shorts) ----------------
def house_pts(x, gy, w, h, roof):
    return [(x - w // 2, gy), (x - w // 2, gy - h), (x, gy - h - roof), (x + w // 2, gy - h), (x + w // 2, gy)]


def house_form(img, x, gy, w=70, h=48, roof=30, fill=0.0, t=0.0, pour=True, form=1.0):
    pts = house_pts(x, gy, w, h, roof); m = _mask(pts)
    img[m] = (img[m] * 0.55 + np.array((70, 100, 150)) * 0.45).astype(np.uint8)
    top = gy - h - roof; lvl = gy - fill * (h + roof - 6)
    yy, xx = np.mgrid[0:LH, 0:LW]
    surf = lvl + 1.5 * np.sin(xx * 0.35 + t * 5)
    f = m & (yy >= surf); img[f] = CONC[f]
    s2 = m & (yy >= surf) & (yy < surf + 2); img[s2] = CONC_L
    if pour and fill < 0.98:
        y0 = top - 16; img[y0:int(lvl), x - 1:x + 2] = (150, 150, 150)
        r = random.Random(int(t * 12))
        for _ in range(6):
            px = x + r.randint(-6, 6); py = int(lvl) - r.randint(1, 7)
            if 0 < py < LH - 2: img[py:py + 2, px:px + 2] = CONC_L
    if form > 0:
        c = WOOD if form >= 1 else tuple(int(a * form + b * (1 - form)) for a, b in zip(WOOD, (150, 150, 148)))
        rect(img, x - w // 2 - 3, gy - h, x - w // 2, gy, c, WOOD_D); rect(img, x + w // 2, gy - h, x + w // 2 + 3, gy, c, WOOD_D)
        line(img, [(x - w // 2 - 12, gy - h + 9), (x, gy - h - roof - 2)], c, 3); line(img, [(x + w // 2 + 12, gy - h + 9), (x, gy - h - roof - 2)], c, 3)


def pump_truck(img, x, gy, tip, flip=False):
    tx, ty = tip
    rect(img, x - 22, gy - 9, x + 22, gy - 3, (60, 62, 70))
    for i in range(-20, 6, 6):
        rect(img, x + i, gy - 24, x + i + 3, gy - 9, (235, 235, 235)); rect(img, x + i + 3, gy - 24, x + i + 6, gy - 9, (215, 70, 60))
    rect(img, x + 8, gy - 20, x + 22, gy - 9, (235, 110, 40), (120, 50, 20)); rect(img, x + 13, gy - 18, x + 20, gy - 13, GLASS)
    for wx in (x - 14, x + 14): ellipse(img, (wx - 4, gy - 6, wx + 4, gy + 1), (25, 25, 28))
    line(img, [(x - 8, gy - 24), (x - 14, ty - 20), (tx, ty - 20), (tx, ty - 6)], DARK, 2)


# ---------------- casas / pórticos ----------------
def house_conc(img, x, gy, w=56, h=40, roof=22, tex=None):
    tex = CONC if tex is None else tex
    tex_poly(img, house_pts(x, gy, w, h, roof), tex, (90, 90, 92))
    for wx in (x - w // 4 - 4, x + w // 4 - 3): rect(img, wx, gy - h + 8, wx + 8, gy - h + 17, GLASS, (60, 80, 100))
    rect(img, x - 4, gy - 16, x + 4, gy, (70, 46, 30))


def house_wood(img, x, gy, w=56, h=34, roof=22, burnt=0.0):
    pts = [(x - w // 2, gy), (x - w // 2, gy - h), (x + w // 2, gy - h), (x + w // 2, gy)]
    tex_poly(img, pts, WOODT if burnt < 0.5 else CHAR)
    for y in range(gy - h, gy, 5): img[y, x - w // 2:x + w // 2] = WOOD_D if burnt < 0.5 else (15, 15, 15)
    poly(img, [(x - w // 2 - 6, gy - h), (x, gy - h - roof), (x + w // 2 + 6, gy - h)], ROOF if burnt < 0.5 else (30, 26, 24), (80, 30, 24))
    for wx in (x - w // 4 - 4, x + w // 4 - 3): rect(img, wx, gy - h + 8, wx + 8, gy - h + 17, (250, 220, 120) if burnt < 0.5 else (20, 20, 20), WOOD_D)
    rect(img, x - 4, gy - 15, x + 4, gy, (90, 56, 34))


def frame_wood(img, x, gy, w=56, h=34, roof=20, prog=1.0, col=WOOD, step=5):
    x0, x1 = x - w // 2, x + w // 2
    if prog <= 0: return
    img[gy - 2:gy, x0:x1 + 1] = col
    n = int((w // step + 1) * clamp(prog / 0.7))
    for i in range(n):
        sx = x0 + i * step
        img[gy - h:gy, sx:sx + 1] = col
    if prog > 0.7:
        k = clamp((prog - 0.7) / 0.3)
        img[gy - h - 1:gy - h + 1, x0:x1 + 1] = col
        ax = x0 - 4 + (x - x0 + 4) * k; ay = gy - h - roof * k
        line(img, [(x0 - 4, gy - h), (ax, ay)], col, 1); line(img, [(x1 + 4, gy - h), (x1 + 4 - (x1 + 4 - x) * k, ay)], col, 1)
        if k >= 1:
            for i in range(1, 4): line(img, [(x0 + i * w // 4, gy - h), (x, gy - h - roof)], col, 1)


def frame_heavy(img, x, gy, w=56, h=34, col=WOOD_D):
    x0, x1 = x - w // 2, x + w // 2
    for sx in (x0, x - 2, x1 - 4): rect(img, sx, gy - h, sx + 4, gy, col, (70, 44, 24))
    rect(img, x0, gy - h, x1, gy - h + 4, col, (70, 44, 24)); rect(img, x0, gy - h // 2, x1, gy - h // 2 + 3, col, (70, 44, 24))
    line(img, [(x0 + 4, gy - h + 12), (x0 + 14, gy - h + 4)], col, 2); line(img, [(x1 - 4, gy - h + 12), (x1 - 14, gy - h + 4)], col, 2)


def frame_conc(img, x, gy, w=56, h=40, tint=None):
    x0, x1 = x - w // 2, x + w // 2
    c = (150, 150, 152) if tint is None else tint
    for sx in (x0, x - 3, x1 - 6): rect(img, sx, gy - h, sx + 6, gy, c, (80, 80, 84))
    for sy in (gy - h, gy - h // 2): rect(img, x0, sy, x1, sy + 6, c, (80, 80, 84))


def frame_steel(img, x, gy, w=56, h=40, sag=0.0, hot=0.0):
    x0, x1 = x - w // 2, x + w // 2
    c = tuple(int(a * (1 - hot) + b * hot) for a, b in zip(STEEL, (255, 120, 40)))
    lean = sag * 0.35
    line(img, [(x0, gy), (x0 + lean, gy - h)], c, 3); line(img, [(x1, gy), (x1 - lean, gy - h)], c, 3)
    pts = [(x0 + lean + (x1 - x0 - 2 * lean) * i / 12, gy - h + sag * math.sin(math.pi * i / 12)) for i in range(13)]
    line(img, pts, c, 3)
    pts2 = [(x0 + lean * 0.5 + (x1 - x0 - lean) * i / 12, gy - h // 2 + sag * 0.6 * math.sin(math.pi * i / 12)) for i in range(13)]
    line(img, pts2, c, 2)


def fire(img, x0, x1, gy, t, hmax=30, seed=0):
    for x in range(max(0, x0), min(LW - 2, x1), 2):
        n = 0.5 + 0.25 * math.sin(x * 0.9 + t * 9 + seed) + 0.25 * math.sin(x * 0.37 - t * 13 + seed * 2)
        h = int(hmax * clamp(n, 0.15, 1))
        y0 = max(0, gy - h)
        img[y0:gy, x:x + 2] = (225, 60, 30)
        img[max(0, gy - int(h * 0.68)):gy, x:x + 2] = (245, 140, 30)
        img[max(0, gy - int(h * 0.36)):gy, x:x + 2] = (255, 225, 90)


def tree(img, x, gy, s=1.0, kind="pine"):
    rect(img, x - 1, gy - int(8 * s), x + 1, gy, (100, 66, 40))
    if kind == "pine":
        for i in range(3):
            w = int((11 - i * 3) * s); y = gy - int((7 + i * 7) * s)
            poly(img, [(x - w, y), (x, y - int(10 * s)), (x + w, y)], (40, 120 + i * 12, 60))
    else:
        ellipse(img, (x - int(10 * s), gy - int(26 * s), x + int(10 * s), gy - int(6 * s)), (36, 150, 70))
        ellipse(img, (x - int(6 * s), gy - int(30 * s), x + int(8 * s), gy - int(14 * s)), (60, 175, 80))


def pile(img, x, gy, w, h, tex):
    tex_poly(img, [(x - w, gy), (x - w // 4, gy - h), (x + w // 4, gy - h), (x + w, gy)], tex)


def bags(img, x, gy, n=3):
    for i in range(n):
        y = gy - 5 * (i + 1)
        rect(img, x - 9, y, x + 9, y + 4, (200, 202, 206), (110, 112, 118)); img[y + 2, x - 6:x + 7] = (130, 132, 140)


def bucket(img, x, gy):
    poly(img, [(x - 7, gy - 12), (x + 7, gy - 12), (x + 5, gy), (x - 5, gy)], (120, 130, 150), (60, 66, 80))
    rect(img, x - 6, gy - 12, x + 6, gy - 10, (80, 160, 240))


def building(img, x, gy, floors, w=30, fh=6, tex=None, win=GLASS):
    tex = CONC if tex is None else tex
    full = int(floors); h = full * fh
    if h <= 0: return
    y0 = gy - h
    img[max(0, y0):gy, x - w // 2:x + w // 2] = tex[max(0, y0):gy, x - w // 2:x + w // 2]
    for f in range(full):
        y = gy - (f + 1) * fh
        if y < 0: break
        img[y:y + 1, x - w // 2:x + w // 2] = (95, 95, 98)
        for wx in range(x - w // 2 + 3, x + w // 2 - 3, 5): img[y + 2:y + fh - 1, wx:wx + 2] = win


def steel_tower(img, x, gy, floors, w=26, fh=6):
    for f in range(int(floors)):
        y = gy - (f + 1) * fh
        img[y:y + 1, x - w // 2:x + w // 2 + 1] = STEEL
        line(img, [(x - w // 2, y + fh), (x + w // 2, y)], (90, 110, 140), 1)
    for sx in (x - w // 2, x, x + w // 2): img[gy - int(floors) * fh:gy, sx:sx + 1] = STEEL


def pantheon(img, x, gy, s=1.0):
    r = int(44 * s)
    ellipse(img, (x - r, gy - int(46 * s) - r + 8, x + r, gy - int(46 * s) + r - 8), (200, 192, 176), (120, 112, 100))
    rect(img, x - r - 2, gy - int(46 * s), x + r + 2, gy, (214, 206, 190), (120, 112, 100))
    img[gy - int(46 * s) + 6, x - r - 1:x + r + 2] = (150, 142, 128)
    px = x - r - int(22 * s)
    rect(img, px - 2, gy - int(34 * s), px + int(30 * s), gy, (224, 216, 200), (120, 112, 100))
    poly(img, [(px - 5, gy - int(34 * s)), (px + int(14 * s), gy - int(48 * s)), (px + int(33 * s), gy - int(34 * s))], (210, 200, 184), (120, 112, 100))
    for cx in range(px, px + int(28 * s), 6): rect(img, cx, gy - int(30 * s), cx + 2, gy, (245, 240, 228), (140, 132, 118))
    rect(img, x - 3, gy - int(46 * s) - r + 8, x + 3, gy - int(46 * s) - r + 10, (120, 170, 220))


def mini(img, x, gy, col=(245, 200, 30), hat=(245, 130, 30), step=0):
    rect(img, x - 1, gy - 5, x + 1, gy - 2, col); rect(img, x - 1, gy - 7, x + 1, gy - 5, SKIN); rect(img, x - 2, gy - 8, x + 2, gy - 7, hat)
    img[gy - 2:gy, x - 1 + (step % 2):x + (step % 2)] = (60, 60, 66); img[gy - 2:gy, x + 1 - (step % 2):x + 2 - (step % 2)] = (60, 60, 66)


def heart(img, x, y, col=(240, 80, 110)):
    img[y:y + 2, x - 2:x] = col; img[y:y + 2, x + 1:x + 3] = col; img[y + 2:y + 3, x - 2:x + 3] = col; img[y + 3:y + 4, x - 1:x + 2] = col; img[y + 4:y + 5, x:x + 1] = col


def balloon(img, x, y, r=14, col=(230, 70, 70)):
    ellipse(img, (x - r, y - r, x + r, y + r), col, (120, 30, 30)); rect(img, x - 5, y - 8, x - 2, y - 4, (255, 170, 170))


def nail(img, x, y, L=40):
    rect(img, x - 6, y, x + 6, y + 3, (190, 196, 205), (70, 76, 90)); rect(img, x - 1, y + 3, x + 1, y + L, (170, 176, 188), (70, 76, 90))
    poly(img, [(x - 2, y + L), (x + 2, y + L), (x, y + L + 6)], (170, 176, 188))


def board(img, x, y, L=60, hgt=5):
    rect(img, x, y, x + L, y + hgt, WOOD_L, WOOD_D); img[y + 2, x + 3:x + L - 3] = WOOD


def factory(img, x, gy, t):
    rect(img, x - 40, gy - 30, x + 30, gy, (120, 124, 134), (60, 62, 70))
    for i in range(3): poly(img, [(x - 40 + i * 23, gy - 30), (x - 40 + i * 23, gy - 44), (x - 17 + i * 23, gy - 30)], (104, 108, 118), (60, 62, 70))
    rect(img, x + 34, gy - 78, x + 46, gy, (150, 96, 80), (80, 46, 40)); rect(img, x + 33, gy - 80, x + 47, gy - 76, (110, 70, 60))
    for i in range(7):
        ph = (t * 0.5 + i / 7) % 1
        cx = x + 40 + 34 * ph + 6 * math.sin(i * 2 + t); cy = gy - 84 - 60 * ph; r = 5 + 12 * ph
        ellipse(img, (cx - r, cy - r, cx + r, cy + r), (90, 92, 98), alpha=0.85 * (1 - ph * 0.6))


def rain(img, t, n=70, seed=5):
    r = random.Random(seed)
    for i in range(n):
        x = r.randint(0, LW - 2); y = int((r.randint(0, LH) + t * 220) % (GY + 4))
        img[y:y + 4, x:x + 1] = (150, 190, 240)


def hills(img, gy):
    poly(img, [(0, gy), (0, gy - 26), (30, gy - 44), (64, gy - 22), (96, gy - 30), (120, gy)], (70, 120, 80))
    poly(img, [(292, gy), (310, gy - 20), (330, gy - 70), (346, gy - 78), (360, gy - 60), (372, gy - 22), (384, gy - 16), (384, gy)], (80, 110, 90))
