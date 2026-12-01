from lib2 import *

GY = 780
def fade(t, a, b=None, d=0.3):
    k = seg(t, a, a + d)
    return k if b is None else k * (1 - seg(t, b - d, b))
def dim(g, a): g.rect(-3000, -3000, 8000, 8000, BLK, a)
def bg_view(g, T, gy=GY, e=(1560, 210, 80), hills=True):
    g.clear(); stars(g, T)
    if e: earth(g, *e)
    moon_ground(g, gy, hills=hills)
def bg_sec(g, T, gy=GY, e=None, loose=46):
    g.clear(); stars(g, T, ymax=gy)
    if e: earth(g, *e)
    moon_section(g, gy, loose=loose)
def big(g, txt, x, y, size, c, t, t0, a=1.0, anchor="mm"):
    p = pop(t, t0)
    if p <= 0: return
    g.push(x, y, p); g.text(txt, 0, 0, size, c, 900, anchor, a); g.pop()

# ============================ c0 gancho ============================
TILES = ["AR", "RADIAÇÃO", "MATERIAL", "AMBIENTE", "?"]
def sc_c0(g, t, T):
    k = "c0"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    tb = Wd(k, 1, "explodir") + 0.25; ex = max(0, t - tb)
    exs = 0 if ex <= 0 else min(ex, 0.22) * 1.5 + max(0, ex - 0.22) * 0.085
    z = lerp(1.0, 1.14, seg(t, 0, tb)) if t < tb else lerp(1.14, 0.94, seg(t, tb, tb + 1.4))
    sh = 16 * clamp(1 - ex / 0.9) if t >= tb else 4 * seg(t, tb - 1.6, tb)
    g.cam(960, 560, z, shake=sh, T=T)
    bg_view(g, T)
    if t < s(3) + 0.6:
        bul = seg(t, 0.8, tb) * (1 + (0.25 * math.sin(t * 34) if t > tb - 1.3 else 0))
        house(g, 800, GY + 8, 1.15, ex=exs, bulge=bul if t < tb else 1, grav=30)
        if tb <= t < tb + 0.5: g.circ(800, GY - 150, 600 * (ex / 0.5), WHITE, 0.55 * (1 - ex / 0.5))
        if t >= tb:
            a = fade(t, tb, s(2) + 0.3, 0.25)
            for i in range(8):
                an = i * math.pi / 4 + 0.39; L = 150 + 260 * ease(ex / 1.2)
                g.arrow(800 + math.cos(an) * 90, GY - 150 + math.sin(an) * 90, 800 + math.cos(an) * L, GY - 150 + math.sin(an) * L, CYAN, 12, a)
    bloquinho(g, 1440, GY + 40, s=7, eyes="wide" if t > tb - 1.2 else "normal", look=-1, arm="up" if tb < t < tb + 4 else "idle")
    g.pop()
    # peso x ar
    if s(2) <= t < s(3):
        a = fade(t, s(2), s(3), 0.3); tp = Wd(k, 2, "peso"); ta = Wd(k, 2, "ar")
        g.text("PESO", 520, 200, 150, GREY, a=a * fade(t, tp - 0.5))
        if t > tp + 0.25: g.line(330, 200, 330 + 380 * seg(t, tp + 0.25, tp + 0.55), 200, RED, 16, a)
        big(g, "AR", 1180, 200, 230, CYAN, t, ta, a)
    # 5 problemas
    if t >= s(3):
        a = fade(t, s(3), s(5) + 0.2, 0.4); dim(g, 0.78 * a)
        g.text("5 PROBLEMAS", 960, 190, 120, YEL, a=a)
        g.text("antes de alguém morar na Lua", 960, 290, 46, WHITE, 700, a=a, ol=None)
        dt = (e(3) - s(3) - 1.2) / 5
        for i, nm in enumerate(TILES):
            t0 = s(3) + 0.9 + i * dt; p = pop(t, t0)
            if p <= 0: continue
            x = 240 + i * 360; hot = (i == 4 and t >= s(4))
            g.push(x, 600, p * (1 + (0.06 * math.sin(t * 6) if hot else 0)))
            g.rect(-150, -170, 300, 340, YEL if hot else (22, 30, 50), a * (0.45 if (t >= s(4) and not hot) else 1), r=26)
            g.rect(-150, -170, 300, 340, YEL if not hot else WHITE, a * (0.35 if (t >= s(4) and not hot) else 1), r=26, stroke=6)
            g.text(str(i + 1), 0, -50, 150, BLK if hot else YEL, a=a * (0.4 if (t >= s(4) and not hot) else 1), ol=None)
            g.text(nm, 0, 95, 46 if nm != "?" else 90, BLK if hot else WHITE, 800, a=a * (0.4 if (t >= s(4) and not hot) else 1), ol=None)
            g.pop()
    # 2028
    if t >= s(5):
        a = fade(t, s(5), None, 0.4)
        dim(g, 0.35 * a)
        ld = seg(t, s(5), s(5) + 2.6)
        lander(g, 1430, lerp(-200, GY + 30, ld), 1.5, flame=(1 - ld) * 0.9 + 0.1 if ld < 1 else 0, a=a)
        big(g, "2028", 700, 430, 330, YEL, t, Wd(k, 5, "2028"))
        g.label("primeiro pouso previsto · NASA, Artemis IV", 700, 650, 44, a=fade(t, Wd(k, 5, "2028") + 0.4))

# ============================ c1 o ar empurra ============================
def house_sec(g, x, y, w=520, h=300, air=0.0, push=0.0, a=1.0, wall=BRICK):
    """corte de casa: paredes, piso, telhado; push desloca as paredes pra fora"""
    th = 34; d = push * 26
    if air > 0: g.rect(x - w / 2, y - h, w, h, (60, 170, 210), 0.30 * air * a)
    g.rect(x - w / 2 - 30, y - 6, w + 60, 30, (150, 150, 152), a, r=4)            # piso
    g.rect(x - w / 2 - d, y - h, th, h, wall, a, r=4); g.rect(x + w / 2 - th + d, y - h, th, h, wall, a, r=4)
    g.path([(x - w / 2 - 50 - d, y - h - d), (x, y - h - 150 - d * 1.6), (x + w / 2 + 50 + d, y - h - d)], (120, 60, 48), a, stroke=30, close=False)

def wall_panel(g, x, y, gap=0.0, a=1.0):
    for bx, by, bw, bh, *_ in bricks_of(360, 240, 72, 40):
        off = (gap * 40 if bx + bw / 2 > 180 else -gap * 40)
        g.rect(x - 180 + bx + off, y - 120 + by, bw, bh, BRICK, a, r=3)

def sc_c1(g, t, T):
    k = "c1"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    km = seg(t, s(1) - 0.2, s(1) + 1.0)                    # terra -> lua
    if t < s(3):
        g.cam(960, 540, 1.0, shake=3 * fade(t, Wd(k, 2, "10"), s(3), 0.3), T=T)
        if km < 0.5:
            g.clear((126, 186, 240)); earth_ground(g, GY)
            for cx, cy in [(300, 180), (1500, 260), (1100, 120)]:
                g.oval(cx, cy, 130, 34, WHITE, 0.9); g.oval(cx + 60, cy - 26, 80, 30, WHITE, 0.9)
        else:
            bg_view(g, T, e=(240, 200, 70))
        hx = 760
        air = seg(t, s(1) + 2.2, s(1) + 4.2); ps = seg(t, s(2) + 1.6, s(2) + 4.0)
        house_sec(g, hx, GY, air=air, push=ps * (1 + 0.15 * math.sin(t * 22)))
        bloquinho(g, hx - 120, GY - 6, s=5, space=False, eyes="wide" if ps > 0.3 else "normal")
        if km < 0.5:
            a = fade(t, s(0) + 2.0, s(1) - 0.2)
            for i in range(5):
                x = hx - 180 + i * 90; yy = 8 * math.sin(T * 4 + i)
                g.arrow(x, GY - 150 + yy, x, GY - 22 + yy, YEL, 10, a)
            big(g, "150 kg/m²", 1420, 430, 120, YEL, t, Wd(k, 0, "150"), a)
            g.label("carga de uso do piso de uma casa", 1420, 560, 40, a=fade(t, Wd(k, 0, "150") + 0.3, s(1) - 0.2))
        else:
            g.label("sem atmosfera", 1420, 300, 52, a=fade(t, s(1) + 0.8, s(2)))
            g.label("precisa ser fechada e cheia de ar", 1420, 400, 40, CYAN, a=fade(t, s(1) + 2.6, s(2)))
            if t >= s(2):
                a = fade(t, s(2) + 1.4, s(3), 0.3); w = 6 * math.sin(T * 6)
                for i in range(3):
                    yy = GY - 240 + i * 90
                    g.arrow(hx - 150, yy, hx - 236 - w, yy, CYAN, 11, a); g.arrow(hx + 150, yy, hx + 236 + w, yy, CYAN, 11, a)
                for dx in (-110, 110):
                    g.arrow(hx + dx, GY - 230, hx + dx * 1.25, GY - 330 - w, CYAN, 11, a)
                t10 = Wd(k, 2, "10")
                # barras
                bx = 1280; base = 700; a2 = fade(t, t10 - 0.6, s(3), 0.3)
                g.rect(bx, base - 8, 120, 8, YEL, a2, r=2); g.text("150 kg", bx + 60, base + 40, 40, YEL, 800, a=a2, ol=None)
                hb = 520 * seg(t, t10 - 0.2, t10 + 1.0)
                g.rect(bx + 260, base - hb, 120, hb, CYAN, a2, r=6); g.text("10.000 kg", bx + 320, base + 40, 40, CYAN, 800, a=a2, ol=None)
                g.text("por m²", bx + 190, base + 96, 36, WHITE, 700, a=a2, ol=None)
                big(g, "10 t/m²", bx + 190, 120, 130, CYAN, t, t10, a2)
                g.label("pra fora", hx, GY - 520, 50, CYAN, a=fade(t, Wd(k, 2, "fora"), s(3)))
        if 0 < km < 1: dim(g, 1 - abs(2 * km - 1))
        g.pop()
    elif t < s(4):
        bg_view(g, T, e=None); dim(g, 0.45)
        a = fade(t, s(3), s(4), 0.3); t2 = Wd(k, 3, "Não")
        g.text("PAREDE DE TIJOLO", 960, 150, 80, WHITE, a=a)
        wall_panel(g, 520, 520, a=a)
        for sx in (-1, 1): g.arrow(520 + sx * 330, 520, 520 + sx * (200 + 8 * math.sin(T * 6)), 520, YEL, 16, a)
        g.text("APERTAR", 520, 730, 64, YEL, a=a); g.check(520, 850, 46, a=a * fade(t, s(3) + 1.6))
        a2 = a * fade(t, t2 - 0.3); gap = seg(t, t2 + 0.4, t2 + 1.6)
        wall_panel(g, 1400, 520, gap=gap, a=a2)
        for sx in (-1, 1): g.arrow(1400 + sx * (200 + gap * 40), 520, 1400 + sx * (330 + gap * 40 + 8 * math.sin(T * 6)), 520, CYAN, 16, a2)
        g.text("ESTICAR", 1400, 730, 64, CYAN, a=a2); g.cross(1400, 850, 40, a=a2 * fade(t, t2 + 1.2))
    else:
        z = lerp(1.0, 1.0, 0); tc = Wd(k, 4, "balões"); t5 = s(5)
        cy = lerp(540, 430, seg(t, t5, t5 + 1.5))
        g.cam(960, cy, 1.0, T=T)
        bg_view(g, T, e=(1640, 150, 60))
        ah = 1 - seg(t, tc - 0.6, tc + 0.3)
        if ah > 0: house_sec(g, 960, GY, a=ah)
        ab = seg(t, tc, tc + 0.6); only = seg(t, t5 - 0.3, t5 + 0.5)
        # cilindro
        ac = ab * (1 - only)
        if ac > 0:
            g.rect(240, GY - 250, 560, 240, (215, 220, 228), ac, r=120); g.rect(256, GY - 234, 528, 208, (40, 110, 150), ac, r=104)
            for i in range(4):
                x = 340 + i * 120; w = 8 * math.sin(T * 5 + i)
                g.arrow(x, GY - 150, x, GY - 228 - w * 0.4, CYAN, 8, ac); g.arrow(x, GY - 110, x, GY - 34 + w * 0.4, CYAN, 8, ac)
            g.text("CILINDRO", 520, GY - 320, 56, WHITE, a=ac * fade(t, Wd(k, 4, "cilindros")))
        dx = lerp(1340, 960, only)
        if ab > 0:
            dome(g, dx, GY, 270, a=ab, air=1); press_arrows(g, dx, GY, 254, a=ab, T=T)
            bloquinho(g, dx, GY - 8, s=4.4, space=False, a=ab, look=0)
            g.text("CÚPULA", dx, GY - 340, 56, WHITE, a=ab * (1 - only) * fade(t, Wd(k, 4, "cúpulas")))
        g.text("FORMA DE BALÃO", 960, 110, 84, YEL, a=fade(t, tc, t5 - 0.2))
        if t > t5:
            for i in range(9):
                ph = (T * 0.9 + i * 0.37) % 1.4; x0 = 300 + i * 190; a = clamp(ph * 3) * clamp((1.4 - ph) * 3) * seg(t, t5, t5 + 0.5)
                g.line(x0 + 200 - ph * 260, -260 + ph * 500, x0 + 150 - ph * 260, -160 + ph * 500, YEL, 7, a)
        g.pop()

# ============================ c2 enterrar ============================
DX, DR, M2 = 700, 250, 120       # centro da cúpula, raio, 2 m em px
_rr = random.Random(5); RAYS = [(_rr.uniform(150, 1500), _rr.uniform(0, 1), _rr.uniform(0.7, 1.3)) for _ in range(12)]
METS = [(_rr.uniform(80, 1840), _rr.uniform(0, 1)) for _ in range(14)]
def rays(g, T, cover, a=1.0):
    R = DR + M2 * cover
    for x0, ph, sp in RAYS:
        for j in range(3):
            u = ((T * 0.55 * sp + ph + j / 3) % 1.0)
            y1 = -80 + u * (GY + 120); x1 = x0 + (GY - y1) * 0.25
            y2 = y1 + 90; x2 = x0 + (GY - y2) * 0.25
            stop = GY if cover < 0.5 else None
            d = math.hypot(x2 - DX, y2 - GY)
            if y2 > GY: continue
            if cover > 0.5 and d < R: continue
            if cover <= 0.5 or d >= R:
                g.line(x1, y1, x2, y2, YEL, 6, a * 0.85 * clamp(u * 5))
        if cover > 0.5:
            pass
def mound(g, cover):
    if cover <= 0: return
    R = DR + M2 * cover
    g.cv.save(); g.cv.clipRect(skia.Rect.MakeLTRB(-2000, -2000, 4000, GY))
    g.oval(DX, GY, R * 1.25, R, REG)
    for sx, kk, r, v in SPECK[:160]:
        px = DX + (sx / W - 0.5) * 2.2 * R; py = GY - kk * R
        if ((px - DX) / (R * 1.25)) ** 2 + ((py - GY) / R) ** 2 < 0.95: g.circ(px, py, r * 0.7, (120, 124, 134) if v > 0.5 else REG3, 0.9)
    g.cv.restore()
def rover(g, x, y, s=1.0):
    g.push(x, y, s)
    g.rect(-70, -70, 140, 46, (228, 230, 236), r=10); g.rect(-30, -104, 60, 36, (60, 110, 170), r=8)
    for wx in (-52, 0, 52): g.circ(wx, -14, 22, DGREY); g.circ(wx, -14, 9, GREY)
    g.path([(74, -84), (104, -70), (104, 0), (84, 0)], YEL)
    g.pop()

def sc_c2(g, t, T):
    k = "c2"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    cover = seg(t, s(4) + 0.4, e(4) - 0.6)
    zt = seg(t, s(7), s(7) + 1.2)
    g.cam(lerp(960, DX + 130, zt), lerp(540, GY - 250, zt), lerp(1.0, 2.1, zt), T=T)
    bg_sec(g, T, e=(1790, 110, 46))
    mound(g, cover)
    dome(g, DX, GY, DR, air=1)
    press_arrows(g, DX, GY, DR - 16, a=0.9 * seg(t, s(5), s(5) + 0.8), T=T)
    bloquinho(g, DX, GY - 8, s=4.2, space=False, eyes="wide" if t < s(4) else "normal", look=0)
    rays(g, T, cover, a=fade(t, 0.2, s(7)))
    # sonda
    if s(1) - 0.3 <= t < s(2) + 0.3:
        a = fade(t, s(1) - 0.3, s(2) + 0.3); lander(g, 1240, GY + 6, 0.8, a=a)
        t2 = Wd(k, 1, "200")
        big(g, "200×", 1480, 260, 230, YEL, t, t2, a)
        g.label("mais radiação que no chão da Terra", 1480, 430, 40, a=a * fade(t, t2 + 0.3))
        g.label("medido na superfície em 2019", 1480, 510, 34, GREY, a=a * fade(t, Wd(k, 1, "2019")))
    # micrometeoritos
    if s(2) <= t < s(3) + 0.2:
        a = fade(t, s(2), s(3) + 0.2)
        for x0, ph in METS:
            u = ((t - s(2)) * 1.6 + ph * 3) % 1.0
            if abs(x0 - DX) < DR + 30: continue
            if u < 0.5:
                v = u / 0.5; g.line(x0 + 240 * (1 - v), GY - 720 * (1 - v), x0 + 240 * (1 - v) + 40, GY - 720 * (1 - v) - 120, WHITE, 5, a * 0.9)
            else:
                v = (u - 0.5) / 0.5
                for j in range(5):
                    an = math.pi * (1.15 + j * 0.18); g.circ(x0 + math.cos(an) * 70 * v, GY + math.sin(an) * 70 * v, 6 * (1 - v), GREY, a)
        g.label("micrometeoritos · 10 a 72 km/s", 1360, 300, 44, a=a * fade(t, Wd(k, 2, "micrometeoritos")))
    # enterrar
    if s(3) <= t < s(5):
        te = Wd(k, 3, "enterrar"); a = fade(t, te, s(4) + 0.2)
        big(g, "ENTERRAR", 1400, 250, 130, YEL, t, te, a)
        rx = lerp(1700, DX + DR + 190, seg(t, s(3) + 0.5, s(4) + 1.2)); ar = fade(t, s(3) + 0.3, e(4), 0.4)
        if ar > 0:
            g.cv.save(); g.cv.scale(1, 1); g.push(rx, GY + 2, 1.0); g.cv.scale(-1, 1); g.pop(); g.cv.restore()
            g.push(rx, GY + 2, 1.0); g.cv.scale(-1, 1); rover(g, 0, 0, 1.0); g.pop()
    if cover > 0.05 and t < s(5) + 1.4:
        a = seg(t, s(4) + 1.6, s(4) + 2.2) * (1 - seg(t, s(5) + 0.9, s(5) + 1.3)); x = DX - 340
        y0 = GY - DR; y1 = GY - DR - M2 * cover
        g.line(x + 300, y0, x + 380, y0, WHITE, 4, a); g.line(x + 300, y1, x + 380, y1, WHITE, 4, a)
        g.arrow(x + 340, (y0 + y1) / 2, x + 340, y0 - 3, WHITE, 5, a, head=16); g.arrow(x + 340, (y0 + y1) / 2, x + 340, y1 + 3, WHITE, 5, a, head=16)
        g.text("cerca de 2 m", x + 400, (y0 + y1) / 2, 46, WHITE, 800, "lm", a)
        g.text("de solo lunar", x + 400, (y0 + y1) / 2 + 52, 36, GREY, 700, "lm", a)
    # balança
    if s(5) + 1.2 <= t < s(7) + 0.3:
        a = fade(t, s(5) + 1.2, s(7) + 0.3); bx, by = 1560, 330
        tv = Wd(k, 6, "pesa"); tilt = 16 * seg(t, tv + 0.3, tv + 1.3) + 0.8 * math.sin(T * 3)
        g.rect(bx - 10, by, 20, 250, GREY, a, r=6); g.rect(bx - 90, by + 240, 180, 22, GREY, a, r=8)
        g.push(bx, by, 1.0, tilt); g.rect(-240, -9, 480, 18, WHITE, a, r=8); g.pop()
        for sx, nm, val, cc in ((-1, "TERRA", "0,5 t/m²", REG), (1, "AR", "10 t/m²", CYAN)):
            px = bx + sx * 230 * math.cos(math.radians(tilt)); py = by + sx * 230 * math.sin(math.radians(tilt))
            g.line(px, py, px - 80, py + 130, WHITE, 4, a); g.line(px, py, px + 80, py + 130, WHITE, 4, a)
            g.rect(px - 105, py + 128, 210, 16, WHITE, a, r=6)
            sz = 70 if sx < 0 else 110
            g.rect(px - sz / 2, py + 128 - sz, sz, sz, cc, a, r=10)
            g.text(nm, px, py + 190, 44, WHITE, 800, a=a)
            g.text(val, px, py + 250, 50, YEL if sx > 0 else WHITE, a=a * fade(t, tv + 0.2))
        g.label("na Lua tudo pesa 1/6", bx, by + 440, 40, a=a * fade(t, tv))
    g.pop()
    if t >= s(7):
        tq = Wd(k, 7, "material")
        g.text("DE QUE MATERIAL?", 960, 170, 110, YEL, a=fade(t, tq - 0.4))
        big(g, "?", 1330, 520, 300, WHITE, t, tq)

# ============================ c3 material ============================
def sack(g, x, y, s=1.0, a=1.0):
    g.push(x, y, s)
    g.rect(-150, -210, 300, 420, (206, 190, 150), a, r=46); g.rect(-150, -210, 300, 420, (150, 132, 96), a, r=46, stroke=8)
    g.rect(-150, -70, 300, 150, (120, 124, 134), a)
    g.text("CIMENTO", 0, -20, 50, WHITE, a=a, ol=None); g.text("50 kg", 0, 40, 44, WHITE, 800, a=a, ol=None)
    g.pop()
def tag(g, x, y, txt, size=60, a=1.0, rot=-6):
    w = g.tw(txt, size) + 90
    g.push(x, y, 1.0, rot)
    g.path([(0, 0), (50, -size * 0.9), (w, -size * 0.9), (w, size * 0.9), (50, size * 0.9)], YEL, a)
    g.circ(34, 0, 10, BLK, a); g.text(txt, 66, 0, size, BLK, 900, "lm", a, ol=None)
    g.pop()
def tri_tile(g, x, y, r, up, k, glow=0.0):
    pts = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in ((-90, 30, 150) if up else (90, 210, 330))]
    n = len(pts); per = k * n
    for i in range(n):
        f = clamp(per - i)
        if f <= 0: break
        a_, b_ = pts[i], pts[(i + 1) % n]
        g.line(a_[0], a_[1], lerp(a_[0], b_[0], f), lerp(a_[1], b_[1], f), mixc((70, 72, 84), ORANGE, glow), r * 0.34, 1)
def station(g, x, y, a=1.0):
    for sx in (-1, 1):
        g.rect(x + sx * 330 - 150, y - 110, 300, 220, (40, 70, 130), a, r=6)
        for i in range(1, 5): g.line(x + sx * 330 - 150 + i * 60, y - 110, x + sx * 330 - 150 + i * 60, y + 110, (90, 130, 200), 3, a)
        g.rect(x + sx * 150 - 40, y - 8, 80, 16, GREY, a)
    g.rect(x - 150, y - 70, 300, 140, (222, 225, 232), a, r=50); g.rect(x - 60, y - 70, 120, 140, (190, 194, 204), a)
    for i in (-1, 0, 1): g.circ(x + i * 90, y, 16, (40, 70, 110), a)

def sc_c3(g, t, T):
    k = "c3"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    if t < s(3):
        g.clear(); stars(g, T)
        earth(g, 300, 800, 260); moon_globe(g, 1600, 250, 130)
        P = lambda u: (lerp(480, 1490, u), lerp(640, 330, u) - 260 * math.sin(u * math.pi))
        for i in range(40):
            if i % 2 == 0: g.line(*P(i / 40), *P((i + 1) / 40), GREY, 4, 0.7)
        u = seg(t, 0.2, s(2) - 0.4) * 0.92; x, y = P(u); x2, y2 = P(u + 0.01)
        rocket(g, x, y, 0.9, rot=math.degrees(math.atan2(y2 - y, x2 - x)) + 90)
        tn = Wd(k, 0, "não")
        g.text("LEVAR DA TERRA?", 960, 120, 84, WHITE, a=fade(t, 0.4, s(1)))
        if tn <= t < s(1): g.cross(960, 300, 70 * pop(t, tn), a=fade(t, tn, s(1), 0.2))
        tp = Wd(k, 1, "US$")
        if t >= tp - 0.2 and t < s(2):
            a = fade(t, tp - 0.2, s(2), 0.25)
            big(g, "US$ 1,2 milhão", 960, 150, 150, YEL, t, tp, a); g.text("por quilo entregue na superfície da Lua", 960, 270, 46, WHITE, 800, a=a * fade(t, tp + 0.5))
            g.label("preço de tabela de uma empresa de módulos lunares", 960, 990, 34, GREY, a=a * fade(t, tp + 0.8))
        if t >= s(2):
            a = fade(t, s(2), s(3), 0.3); dim(g, 0.6 * a)
            sack(g, 640, 560, 1.0 * pop(t, s(2) + 0.05), a)
            tc = Wd(k, 2, "US$"); v = int(60 * seg(t, tc, tc + 0.9))
            if t > tc - 0.2:
                tag(g, 830, 430, f"US$ {v} milhões", 84, a * fade(t, tc - 0.2, None, 0.2))
                g.text("50 kg × US$ 1,2 milhão", 1300, 640, 44, WHITE, 700, a=a * fade(t, tc + 0.9), ol=None)
    elif t < s(4):
        g.cam(960, 540, 1.0, T=T); bg_view(g, T, e=(1560, 200, 70))
        a = fade(t, s(3), s(4), 0.3); tv = Wd(k, 3, "vácuo"); dry = seg(t, tv, tv + 3.2)
        cx, cy = 820, GY
        g.rect(cx - 190, cy - 250, 380, 250, mixc((120, 124, 132), (176, 176, 172), dry), a, r=10)
        rr = random.Random(9)
        for i in range(46):
            px = cx - 170 + rr.random() * 340; py = cy - 235 + rr.random() * 220; r0 = 6 + rr.random() * 12; th_ = rr.random()
            g.circ(px, py, r0 * clamp((dry - th_ * 0.7) * 3), (56, 58, 66), a)
        if dry > 0.75:
            c_ = seg(dry, 0.75, 1.0)
            g.path([(cx - 60, cy - 250), (cx - 20, cy - 170), (cx - 70, cy - 100), (cx - 10, cy - 100 + 100 * c_)], BLK, a * c_, stroke=7, close=False)
            g.path([(cx + 90, cy - 250), (cx + 60, cy - 190), (cx + 110, cy - 130)], BLK, a * c_, stroke=6, close=False)
        for i in range(22):
            ph = (T * 0.5 + i * 0.137) % 1.0; px = cx - 170 + (i * 97 % 340) + 16 * math.sin(T * 2 + i)
            g.circ(px, cy - 250 - ph * 330, 9 * (1 - ph), CYAN, a * (1 - ph) * seg(t, s(3) + 1.8, s(3) + 2.4) * (1 - dry * 0.7))
        g.text("CONCRETO COMUM", cx, cy - 310, 50, WHITE, a=a * (1 - seg(t, tv - 0.3, tv)))
        g.label("concreto precisa de água", 1400, 330, 44, CYAN, a=a * fade(t, Wd(k, 3, "água")))
        g.label("no vácuo, a água vai embora", 1400, 430, 44, a=a * fade(t, tv))
        g.label("fica poroso e fraco", 1400, 530, 44, RED, a=a * fade(t, Wd(k, 3, "endurecer") - 0.4))
        bloquinho(g, 1330, GY + 40, s=6.5, eyes="sad", look=-1)
        g.pop()
    elif t < s(6):
        tm = s(5); zz = seg(t, s(4), s(4) + 1.6)
        g.cam(960, lerp(540, 700, zz), lerp(1.0, 1.25, zz), T=T)
        bg_sec(g, T, gy=640, e=(1560, 200, 70), loose=60)
        bloquinho(g, 520, 640, s=6, arm="point", look=1)
        tr = Wd(k, 4, "regolito")
        g.rect(700, 646, 900, 300, YEL, 0.0)
        a = fade(t, tr - 0.2, tm)
        g.rect(690, 642, 920, 300, YEL, a * (0.6 + 0.4 * math.sin(T * 5)), r=8, stroke=7)
        big(g, "REGOLITO", 1150, 790, 120, YEL, t, tr, a)
        g.text("a poeira que cobre a Lua inteira", 1150, 890, 40, WHITE, 800, a=a * fade(t, Wd(k, 4, "poeira")))
        if t >= tm - 0.2:
            a = fade(t, tm - 0.2); td = Wd(k, 5, "derreter"); hot = seg(t, td - 0.4, td + 0.8)
            g.oval(1150, 300, 190, 26, (170, 220, 255), 0.5 * a); g.oval(1150, 300, 190, 26, WHITE, a, stroke=5)
            for i in range(-3, 4):
                g.line(1150 + i * 56, 120, 1150 + i * 56, 290, YEL, 5, a * 0.6); g.line(1150 + i * 56, 310, 1150 + i * 6, 640, YEL, 5, a * 0.75)
            g.oval(1150, 646, 130 * hot, 30 * hot, ORANGE, a); g.oval(1150, 646, 70 * hot, 16 * hot, (255, 240, 180), a)
            g.text("luz do Sol concentrada", 1150, 230, 34, WHITE, 700, a=a * fade(t, tm + 0.3), ol=BLK)
            big(g, "DERRETER", 1150, 460, 96, ORANGE, t, td, 1.0)
        g.pop()
    elif t < s(7):
        g.clear((40, 42, 50))
        for sx, kk, r, v in SPECK: g.circ((sx + 600) * 0.62, kk * H, r, (52, 54, 62) if v > 0.5 else (32, 34, 40))
        a = fade(t, s(6), s(7), 0.3); n = 0; prog = lin(t, s(6) + 0.6, e(6) - 0.3) * 14; rx = 92
        last = None
        for row in range(2):
            for c_ in range(7):
                x = 430 + c_ * (rx * 1.75) ; y = 470 + row * (rx * 1.52) + (0 if (c_ % 2 == 0) else 0)
                up = (c_ + row) % 2 == 0; yy = y + (rx * 0.25 if up else -rx * 0.25)
                kq = clamp(prog - n);
                if kq > 0:
                    tri_tile(g, x, yy, rx, up, kq, glow=clamp(1 - (prog - n - 1) * 0.6))
                    if kq < 1: last = (x, yy)
                n += 1
        if last:
            g.line(last[0] + 300, -40, last[0], last[1], (255, 120, 90), 7, a * 0.85); g.circ(last[0], last[1], 34, (255, 230, 170), a); g.circ(last[0], last[1], 60, ORANGE, 0.4 * a)
        g.text("VISTA DE CIMA", 960, 110, 44, GREY, 800, a=a, ol=None)
        g.label("laser funde poeira lunar simulada", 960, 200, 46, a=a * fade(t, Wd(k, 6, "laser")))
        g.label("peças que se encaixam, tipo piso de calçada", 960, 860, 44, YEL, a=a * fade(t, Wd(k, 6, "peças")))
        g.label("ESA · projeto PAVER", 1560, 990, 34, GREY, a=a)
    elif t < s(8):
        g.cam(960, 540, 1.0, T=T); bg_view(g, T, e=(1620, 170, 60))
        a = fade(t, s(7), s(8), 0.3); pr = lin(t, s(7) + 0.3, e(7)); L = 12; nl = pr * L
        for i in range(L):
            f = clamp(nl - i)
            if f <= 0: break
            y = GY - 24 - i * 30; g.rect(520, y, 520 * f, 26, mixc((150, 152, 160), ORANGE, clamp(1 - (nl - i - 1) * 0.5)), a, r=12)
        i = min(int(nl), L - 1); f = clamp(nl - i); nx = 520 + 520 * f; ny = GY - 24 - i * 30
        g.line(1240, GY, 1240, 250, GREY, 22, a); g.line(1240, 250, nx, 250, GREY, 18, a); g.line(nx, 250, nx, ny - 6, GREY, 10, a)
        g.rect(1190, GY - 40, 100, 44, DGREY, a, r=8); g.circ(nx, ny, 16, (255, 230, 170), a); g.circ(nx, ny, 30, ORANGE, 0.4 * a)
        tp = Wd(k, 7, "US$")
        big(g, "US$ 57 milhões", 960, 130, 110, YEL, t, tp, a)
        g.label("contrato da NASA para imprimir com regolito derretido", 960, 990, 36, GREY, a=a * fade(t, Wd(k, 7, "3D")))
        g.text("IMPRESSÃO 3D", 780, GY - 430, 54, WHITE, a=a * fade(t, Wd(k, 7, "3D")))
        g.pop()
    else:
        g.clear(); stars(g, T); earth(g, 960, 1900, 1000)
        a = fade(t, s(8), None, 0.3); bob = 8 * math.sin(T * 0.8)
        station(g, 900, 430 + bob, a)
        g.line(900, 500 + bob, 900, 600 + bob, GREY, 8, a); g.rect(800, 596 + bob, 200, 16, GREY, a, r=4)
        for i in range(4): g.rect(812 + i * 46, 566 + bob, 38, 28, (150, 110, 96), a, r=4)
        g.rect(790, 540 + bob, 220, 90, YEL, a * (0.5 + 0.5 * math.sin(T * 5)), r=10, stroke=5)
        t1 = Wd(k, 8, "1 ano"); mo = int(12 * seg(t, t1 - 0.6, t1 + 1.6))
        g.label(f"exposto ao espaço: {mo} meses", 1380, 640, 46, a=a * fade(t, t1 - 0.6, s(9) + 0.3))
        g.label("tijolos de solo lunar simulado", 1380, 730, 36, GREY, a=a * fade(t, Wd(k, 8, "tijolos"), s(9) + 0.3))
        tv = Wd(k, 8, "Voltaram")
        if s(9) > t >= tv:
            g.text("VOLTARAM INTEIROS", 900, 160, 96, GRN, a=a * fade(t, tv, s(9), 0.25)); g.check(1560, 160, 50 * pop(t, tv + 0.3), a=fade(t, tv, s(9), 0.25))
        if t >= s(9):
            a9 = fade(t, s(9), None, 0.5); dim(g, 0.8 * a9)
            for sx, kk, r, v in SPECK[:240]:
                g.circ((sx * 1.3 + T * 60 * (0.5 + v)) % W, (kk * H + 20 * math.sin(T + sx)) % H, r * 1.4, GREY, 0.55 * a9)
            g.text("SÓ TEM UM DETALHE...", 960, 540, 110, YEL, a=a9)
