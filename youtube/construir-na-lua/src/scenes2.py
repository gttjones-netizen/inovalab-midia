from scenes1 import *

_q = random.Random(21)
def shard(seed, r, n=7):
    q = random.Random(seed); return [(math.cos(i * 2 * math.pi / n + q.uniform(-0.3, 0.3)) * r * q.uniform(0.45, 1.0), math.sin(i * 2 * math.pi / n + q.uniform(-0.3, 0.3)) * r * q.uniform(0.45, 1.0)) for i in range(n)]
GR = [(_q.uniform(-1, 1), _q.uniform(-1, 1), _q.uniform(22, 44), _q.randint(0, 999)) for _ in range(40)]
DUST = [(_q.uniform(0, W), _q.uniform(0, H), _q.uniform(2, 7), _q.random()) for _ in range(260)]
def haze(g, T, a, n=260, sp=40):
    for x, y, r, v in DUST[:n]:
        g.circ((x + T * sp * (0.4 + v)) % W, (y + 24 * math.sin(T * 0.7 + x)) % H, r, GREY, a * (0.25 + 0.5 * v))

def lens(g, x, y, r, moon, a, T):
    g.circ(x, y, r, (20, 24, 36), a); g.clipc(x, y, r)
    for gx, gy, rr, sd in GR:
        px, py = x + gx * r * 0.82, y + gy * r * 0.82
        if moon:
            g.push(px, py, 1.0, sd % 360); g.path(shard(sd, rr * 1.25), (150, 154, 166), a); g.path(shard(sd, rr * 1.25), (215, 220, 230), a, stroke=3); g.pop()
        else:
            g.oval(px, py, rr, rr * 0.78, (214, 186, 130), a); g.oval(px - rr * 0.2, py - rr * 0.2, rr * 0.4, rr * 0.25, (236, 214, 166), a)
    g.pop(); g.circ(x, y, r, WHITE, a, stroke=10)

def excavator(g, x, y, ang=0.0, a=1.0):
    g.push(x, y, 1.0)
    g.rect(-190, -70, 380, 70, DGREY, a, r=34)
    for i in range(5): g.circ(-150 + i * 75, -35, 24, GREY, a)
    g.rect(-150, -190, 240, 120, YEL, a, r=14); g.rect(-20, -250, 110, 90, YEL, a, r=10); g.rect(0, -236, 76, 56, (60, 110, 170), a, r=6)
    bx, by = 90, -170; e1 = (bx + 250 * math.cos(math.radians(-48 + ang)), by + 250 * math.sin(math.radians(-48 + ang)))
    e2 = (e1[0] + 210 * math.cos(math.radians(58 + ang * 1.6)), e1[1] + 210 * math.sin(math.radians(58 + ang * 1.6)))
    g.line(bx, by, e1[0], e1[1], YEL, 34, a); g.line(e1[0], e1[1], e2[0], e2[1], YEL, 26, a)
    g.path([(e2[0] - 10, e2[1] - 20), (e2[0] + 70, e2[1] + 10), (e2[0] + 30, e2[1] + 80), (e2[0] - 40, e2[1] + 50)], DGREY, a)
    g.pop(); return (x + e1[0], y + e1[1])

def thermo(g, x, y, k, c, a):
    g.rect(x - 22, y - 360, 44, 380, (230, 232, 238), a, r=22); g.circ(x, y + 30, 46, (230, 232, 238), a)
    h = 30 + 310 * k
    g.rect(x - 10, y + 10 - h, 20, h, c, a, r=10); g.circ(x, y + 30, 32, c, a)
    for i in range(7): g.line(x + 30, y - 20 - i * 50, x + 52, y - 20 - i * 50, WHITE, 4, a)

# ============================ c4 poeira e temperatura ============================
def sc_c4(g, t, T):
    k = "c4"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    if t < s(1):
        g.cam(960, 540, lerp(1.08, 1.0, seg(t, 0, 3)), T=T); bg_view(g, T)
        bloquinho(g, 1180, GY + 40, s=7, eyes="sad", look=-1)
        g.pop(); haze(g, T, 1.0, sp=90)
        g.text("O PIOR INIMIGO DA OBRA", 960, 240, 96, YEL, a=fade(t, Wd(k, 0, "pior") - 0.2, s(1)))
    elif t < s(3):
        g.clear(); stars(g, T, 0.5)
        tz = Wd(k, 2, "caco"); tg = Wd(k, 2, "gruda")
        a1 = fade(t, s(1), tz - 0.2, 0.3)
        if a1 > 0:
            lens(g, 520, 540, 250, False, a1, T); g.text("TERRA", 520, 200, 70, WHITE, a=a1)
            g.label("vento e água arredondam", 520, 880, 40, a=a1 * fade(t, Wd(k, 1, "arredondam") - 0.5))
            a2 = a1 * fade(t, Wd(k, 1, "Lua") - 0.3)
            lens(g, 1400, 540, 250, True, a2, T); g.text("LUA", 1400, 200, 70, WHITE, a=a2)
            g.label("grãos cortantes", 1400, 880, 40, YEL, a=a2 * fade(t, Wd(k, 1, "nenhum")))
        a3 = fade(t, tz - 0.2, tg - 0.1, 0.3)
        if a3 > 0:
            g.push(760, 540, 1.0 + 0.04 * math.sin(T * 2), T * 6); g.path(shard(77, 330, 9), (150, 154, 166), a3); g.path(shard(77, 330, 9), (225, 230, 240), a3, stroke=7)
            for i in range(4): g.line(-120 + i * 70, -60 + i * 30, -60 + i * 70, 40 + i * 20, WHITE, 5, 0.5 * a3)
            g.pop()
            g.text("CACO DE VIDRO", 1400, 440, 84, YEL, a=a3 * fade(t, tz)); g.text("microscópico", 1400, 540, 60, WHITE, 800, a=a3 * fade(t, tz + 0.6))
        a4 = fade(t, tg - 0.1, s(3), 0.3)
        if a4 > 0:
            bloquinho(g, 760, 900, s=14, eyes="sad", a=a4)
            for i, (gx, gy, rr, sd) in enumerate(GR[:30]):
                u = seg(t, tg + i * 0.05, tg + 1.0 + i * 0.05)
                tx = 760 + gx * 100; ty = 640 + gy * 220
                px = lerp(760 + gx * 900, tx, u); py = lerp(540 + gy * 600, ty, u)
                g.push(px, py, 1.0, sd % 360); g.path(shard(sd, rr * 0.5), (170, 174, 186), a4); g.pop()
                if u < 1 and i % 3 == 0: g.text("+", px + 20, py - 20, 40, CYAN, a=a4 * 0.9, ol=None)
            g.text("GRUDA EM TUDO", 1400, 440, 84, CYAN, a=a4 * fade(t, tg)); g.text("eletricidade estática", 1400, 540, 50, WHITE, 800, a=a4 * fade(t, Wd(k, 2, "eletricidade")))
    elif t < s(4):
        g.clear(); stars(g, T, 0.5); a = fade(t, s(3), s(4), 0.3); tr = Wd(k, 3, "riscou"); tz = Wd(k, 3, "travou")
        g.circ(560, 540, 270, (232, 236, 242), a); g.circ(560, 540, 225, (30, 60, 90), a); g.arc(560, 540, 190, 200, 250, WHITE, 12, 0.6 * a)
        q = random.Random(4)
        for i in range(16):
            if t > tr + i * 0.07:
                x0 = 560 + q.uniform(-170, 150); y0 = 540 + q.uniform(-160, 150); g.line(x0, y0, x0 + q.uniform(30, 110), y0 + q.uniform(-40, 40), (220, 230, 240), 4, 0.8 * a)
            else: q.uniform(0, 1); q.uniform(0, 1); q.uniform(0, 1); q.uniform(0, 1)
        g.label("visores riscados", 560, 880, 44, a=a * fade(t, tr))
        a2 = a * fade(t, tz - 0.3)
        for i in range(12):
            y = 300 + i * 40; g.rect(1330, y, 60, 22, GREY, a2, r=6); g.rect(1410, y + 20, 60, 22, GREY, a2, r=6)
        jy = 520 + 6 * math.sin(T * 30) * (1 if t > tz else 0)
        g.rect(1350, jy, 100, 110, YEL, a2, r=16); g.rect(1385, jy + 100, 30, 90, YEL, a2, r=10)
        g.cross(1400, jy + 50, 34, a=a2 * fade(t, tz + 0.4))
        g.label("zíperes travados", 1400, 880, 44, a=a2 * fade(t, tz))
        g.label("missões Apollo", 960, 130, 40, GREY, a=a)
    elif t < s(5):
        g.clear(); stars(g, T, 0.5); a = fade(t, s(4), s(5), 0.3); t8 = Wd(k, 4, "8"); t100 = Wd(k, 4, "100")
        g.text("DESGASTE DO TRAJE", 960, 170, 84, WHITE, a=a)
        g.text("8 h", 420, 420, 110, YEL, anchor="rm", a=a * fade(t, t8)); g.text("na Lua", 420, 500, 40, WHITE, 800, "rm", a * fade(t, t8), ol=None)
        g.rect(470, 380, 1100 * seg(t, t8 + 0.2, t8 + 1.4), 100, YEL, a, r=14)
        a2 = a * fade(t, Wd(k, 4, "treino") - 0.3)
        g.text("100 h", 420, 680, 110, GREY, anchor="rm", a=a2); g.text("de treino", 420, 760, 40, WHITE, 800, "rm", a2, ol=None)
        g.rect(470, 640, 760 * seg(t, t100 - 0.6, t100 + 0.4), 100, GREY, a2, r=14)
        g.label("relato de Pete Conrad, Apollo 12 (barras ilustrativas)", 960, 930, 34, GREY, a=a2)
    elif t < s(6):
        g.cam(960, 540, 1.0, T=T); bg_view(g, T); a = fade(t, s(5), s(6), 0.3); stop = e(5) - 0.5
        ang = 10 * math.sin(min(t, stop) * 3.2) + (1.5 * math.sin(T * 40) if t > stop else 0)
        jx, jy = excavator(g, 820, GY + 30, ang, a)
        if t > stop:
            for i in range(7):
                an = i * 0.9 + T * 3; g.line(jx, jy, jx + math.cos(an) * 70, jy + math.sin(an) * 70, YEL if i % 2 else RED, 6, a * (0.5 + 0.5 * math.sin(T * 25 + i)))
            g.label("articulação travada", jx + 60, jy - 110, 44, RED, a=a * fade(t, stop))
        g.pop(); haze(g, T, 0.8 * a, n=160, sp=60)
    elif t < s(8) - 0.0:
        t120 = Wd(k, 6, "120"); t130 = Wd(k, 6, "130"); n = seg(t, t130 - 0.9, t130 - 0.1)
        g.clear(); stars(g, T, 0.3 + 0.7 * n)
        if n < 1: sun(g, lerp(1300, 2200, n), lerp(230, 500, n), 80)
        moon_ground(g, GY); g.rect(-100, GY - 60, W + 200, 600, (10, 20, 60), 0.5 * n)
        a = fade(t, s(6), s(8), 0.3)
        if t < s(7):
            kt = seg(t, t120 - 0.5, t120 + 0.5) * (1 - n) * 0.9 + 0.08
            cc = mixc(RED, CYAN, n); thermo(g, 520, 640, kt, cc, a)
            if n < 0.5: big(g, "+120 °C", 1100, 420, 200, RED, t, t120, a); g.text("de dia, perto do equador", 1100, 580, 46, WHITE, 800, a=a * fade(t, t120 + 0.3))
            else: big(g, "-130 °C", 1100, 420, 200, CYAN, t, t130, a); g.text("à noite", 1100, 580, 46, WHITE, 800, a=a * fade(t, t130 + 0.3))
        else:
            tn = Wd(k, 7, "2 semanas"); a7 = fade(t, s(7), s(8), 0.3)
            g.rect(360, 190, 600, 70, (255, 225, 140), a7, r=10); g.rect(960, 190, 600, 70, (30, 50, 110), a7, r=10)
            g.text("DIA · 2 semanas", 660, 225, 40, BLK, 800, a=a7, ol=None); g.text("NOITE · 2 semanas", 1260, 225, 40, WHITE, 800, a=a7, ol=None)
            u = ((t - s(7)) * 0.45) % 1.0; g.path([(360 + 1200 * u, 180), (345 + 1200 * u, 150), (375 + 1200 * u, 150)], WHITE, a7)
            hot = 0.5 + 0.5 * math.cos(u * 2 * math.pi - 1.0) if True else 0
            hot = 1 if u < 0.5 else 0; hs = seg(u, 0.0, 0.12) if u < 0.5 else 1 - seg(u, 0.5, 0.62)
            L = 760 * (1 + 0.06 * (hs - 0.5)); cc = mixc(CYAN, RED, hs)
            g.rect(960 - L / 2, 470, L, 90, (176, 178, 186), a7, r=8); g.rect(960 - L / 2, 470, L, 90, cc, a7, r=8, stroke=7)
            for sx in (-1, 1): g.arrow(960 + sx * (L / 2 + 20), 515, 960 + sx * (L / 2 + 20 + 90 * (1 if hs > 0.5 else -1)), 515, cc, 10, a7 * 0.9)
            ck = seg(t, Wd(k, 7, "estica"), e(7))
            g.path([(900, 470), (925, 500), (905, 525), (935, 560)], BLK, a7 * ck, stroke=6, close=False); g.path([(1120, 560), (1100, 530), (1125, 505)], BLK, a7 * ck, stroke=5, close=False)
            g.text("DILATA E CONTRAI", 960, 690, 70, YEL, a=a7 * fade(t, Wd(k, 7, "estica") - 0.2))
    else:
        sh = 10 * seg(t, s(8), s(8) + 1.5)
        g.cam(960, 540, 1.0, shake=sh, T=T); bg_view(g, T); dome(g, 900, GY, 230, air=1); g.pop()
        pts = [(200 + i * 16, 300 + 60 * math.sin(i * 0.9 + T * 14) * math.sin(i * 0.13) * seg(t, s(8), s(8) + 1.2)) for i in range(96)]
        g.path(pts, YEL, fade(t, s(8) + 0.2), stroke=6, close=False)

# ============================ c5 lunamotos ============================
def trace(g, x, y, w, upto, decay, amp, c, a, T):
    pts = []
    n = int(w / 6)
    for i in range(int(n * clamp(upto)) + 1):
        u = i / n; env = math.exp(-u * decay) if decay else (0.55 + 0.45 * math.exp(-u * 2))
        pts.append((x + i * 6, y + amp * env * math.sin(i * 1.7) * math.sin(i * 0.37 + 1) * (1 if u > 0.04 else 0)))
    g.path(pts, c, a, stroke=5, close=False)

def sc_c5(g, t, T):
    k = "c5"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    if t < s(2):
        sh = 12 * fade(t, s(0), s(1) + 0.5, 0.3) + 3
        g.cam(960, 540, 1.0, shake=sh, T=T); bg_view(g, T, e=None); dome(g, 620, GY, 220, air=1)
        g.rect(1240, GY - 50, 110, 50, (220, 222, 230), r=8); g.rect(1280, GY - 110, 30, 60, GREY); g.oval(1295, GY - 120, 60, 16, (214, 180, 70))
        g.pop()
        big(g, "A LUA TREME", 960, 200, 140, YEL, t, s(0), fade(t, s(0), s(1) + 0.1, 0.2))
        if t >= s(1):
            a = fade(t, s(1), s(2), 0.3); tm = Wd(k, 1, "5,5")
            g.rect(980, 180, 800, 300, (240, 236, 220), a, r=14)
            for i in range(1, 6): g.line(980, 180 + i * 50, 1780, 180 + i * 50, (200, 196, 180), 2, a)
            trace(g, 1000, 330, 760, lin(t, s(1) + 0.3, e(1)), 0, 110, RED, a, T)
            g.label("sismógrafos deixados pelas missões Apollo", 1380, 530, 34, GREY, a=a)
            big(g, "5,5", 420, 300, 260, YEL, t, tm, a); g.text("de magnitude", 420, 450, 50, WHITE, 800, a=a * fade(t, tm + 0.2))
    elif t < s(4):
        g.clear(); stars(g, T, 0.5); a = fade(t, s(2), s(4), 0.3); t1 = Wd(k, 2, "menos"); t10 = Wd(k, 3, "10")
        earth(g, 250, 330, 100, a); g.text("TERRA", 250, 480, 44, WHITE, a=a)
        g.rect(430, 200, 1000, 260, (18, 24, 40), a, r=14); trace(g, 450, 330, 960, lin(t, s(2) + 0.2, s(2) + 2.2), 9, 110, CYAN, a, T)
        g.text("menos de 1 min", 1650, 330, 60, CYAN, a=a * fade(t, t1), maxw=440)
        a2 = a * fade(t, s(3) - 0.2)
        moon_globe(g, 250, 730, 100, a2); g.text("LUA", 250, 880, 44, WHITE, a=a2)
        g.rect(430, 600, 1000, 260, (18, 24, 40), a2, r=14); trace(g, 450, 730, 960, lin(t, s(3) + 0.2, e(3) + 0.6), 0, 105, YEL, a2, T)
        m = int(10 * seg(t, s(3) + 0.4, t10 + 0.3))
        g.text(f"{m} min" + ("  +" if m >= 10 else ""), 1650, 730, 84, YEL, a=a2, maxw=440)
        g.label("sem água nas rochas pra amortecer", 930, 940, 38, GREY, a=a2 * fade(t, Wd(k, 3, "água")))
    elif t < s(5):
        tc = Wd(k, 4, "trincar"); ck = seg(t, tc - 0.2, tc + 0.8); z = lerp(1.0, 1.35, seg(t, s(4), s(4) + 2))
        g.cam(960, lerp(540, 560, z - 1), z, shake=4, T=T); bg_view(g, T); dome(g, 900, GY, 260, air=1)
        bloquinho(g, 860, GY - 8, s=4.4, space=False, eyes="wide", look=1)
        cr = [(1010, GY - 236), (1030, GY - 190), (1000, GY - 160), (1040, GY - 120), (1020, GY - 80)]
        nseg = int(ck * (len(cr) - 1) + 0.999)
        g.path(cr[:nseg + 1], BLK, 1, stroke=9, close=False)
        if ck > 0.5:
            for i in range(12):
                u = (T * 1.4 + i * 0.083) % 1.0; g.circ(1030 + u * 260, GY - 190 - u * 150 + 26 * math.sin(i * 2.1), 12 * (1 - u), CYAN, (1 - u) * 0.9)
        g.pop()
        a = fade(t, s(4), s(5), 0.3)
        g.text("NÃO É CAIR", 960, 140, 80, GREY, a=a * fade(t, Wd(k, 4, "cair") - 0.3))
        big(g, "É TRINCAR E VAZAR", 960, 250, 104, CYAN, t, tc, a)
    else:
        ti = Wd(k, 5, "incomoda"); a = fade(t, s(5), None, 0.3); dk = seg(t, ti - 0.4, ti + 0.6)
        g.clear(PAPER)
        for i in range(0, W, 60): g.line(i, 0, i, H, (40, 70, 120), 2)
        for j in range(0, H, 60): g.line(0, j, W, j, (40, 70, 120), 2)
        g.arc(560, 720, 300, 180, 360, WHITE, 7, a); g.arc(560, 720, 420, 180, 360, WHITE, 4, a); g.line(80, 720, 1040, 720, WHITE, 7, a)
        for i, nm in enumerate(["pressão", "radiação", "material", "poeira", "tremor"]):
            t0 = s(5) + 0.3 + i * 0.42; aa = a * fade(t, t0, None, 0.2)
            g.text(nm, 1320, 300 + i * 100, 60, WHITE, 800, "lm", aa, ol=None); g.check(1250, 300 + i * 100, 26 * pop(t, t0 + 0.1), a=aa)
        g.text("SOLUÇÃO NO PAPEL", 960, 140, 76, WHITE, a=a * (1 - dk), ol=None)
        dim(g, 0.95 * dk)
        g.text("O QUE ME INCOMODA", 960, 470, 100, YEL, a=dk); g.text("É OUTRA COISA", 960, 600, 100, YEL, a=fade(t, Wd(k, 5, "outra")))

# ============================ c6 o solo ============================
PM = 150   # px por metro nos cortes
APOLLO = [("11", 23.5, 0.7), ("12", -23.4, -3.0), ("14", -17.5, -3.6), ("15", 3.6, 26.1), ("16", 15.5, -9.0), ("17", 30.8, 20.2)]
def tripod(g, x, y, drop, a=1.0):
    g.line(x - 170, y, x, y - 470, GREY, 12, a); g.line(x + 170, y, x, y - 470, GREY, 12, a); g.circ(x, y - 470, 18, GREY, a)
    g.line(x, y - 470, x, y - 330 + 150 * drop, WHITE, 3, a)
    g.rect(x - 34, y - 330 + 150 * drop, 68, 90, YEL, a, r=8)
def soil_earth(g, y):
    cols = [(120, 84, 52), (150, 110, 70), (168, 132, 92), (132, 122, 110), (110, 112, 122)]
    for i, c in enumerate(cols): g.rect(-400, y + i * 110, W + 800, 112 if i < 4 else 600, c)
    g.rect(-400, y, W + 800, 22, (96, 170, 78))

def sc_c6(g, t, T):
    k = "c6"; s = lambda i: S(k, i); e = lambda i: E(k, i)
    if t < s(3):
        gy = 520; g.clear((126, 186, 240)); soil_earth(g, gy)
        for cx, cy in [(300, 130), (1560, 180)]: g.oval(cx, cy, 130, 34, WHITE, 0.9); g.oval(cx + 60, cy - 26, 80, 30, WHITE, 0.9)
        x = 760; nb = 0; dep = 0
        if t >= s(1):
            ph = (t - s(1)) / 0.55; nb = int(ph); fr = ph - nb; nb = min(nb, 12)
            drop = (fr ** 2) if nb < 12 else 0; dep = min(nb, 12) / 12 * 45 + (0 if nb >= 12 else 0)
        else: drop = 0
        tripod(g, x, gy, drop)
        g.rect(x - 9, gy - 240 + dep, 18, 240 + 150, (230, 232, 238)); g.rect(x - 26, gy - 250 + dep, 52, 20, (230, 232, 238), r=4)
        g.rect(x - 16, gy + 150 + dep, 32, 100, (200, 204, 212), r=6)
        bloquinho(g, 420, gy + 4, s=6.5, space=False, look=1, arm="point")
        g.label("SONDAGEM", 1380, 150, 60, YEL, a=fade(t, Wd(k, 0, "sondagem") - 0.2, s(2)))
        g.label("Eng. Evanndro Resende · estruturas e fundações", 1300, 990, 36, a=fade(t, s(0) + 0.2, s(1)))
        if s(1) <= t < s(2):
            a = fade(t, s(1), s(2), 0.3)
            g.label(f"golpes: {nb}", 1380, 320, 84, WHITE, a=a * fade(t, Wd(k, 1, "golpes") - 1.5))
            ya = gy + 250; a3 = a * fade(t, Wd(k, 1, "30") - 0.5)
            g.line(x + 60, ya, x + 130, ya, WHITE, 4, a3); g.line(x + 60, ya + 45, x + 130, ya + 45, WHITE, 4, a3)
            g.text("30 cm", x + 150, ya + 22, 50, WHITE, 900, "lm", a3)
        if t >= s(2):
            a = fade(t, s(2), s(3), 0.3); tc = Wd(k, 2, "chutando")
            for i, nv in enumerate([4, 7, 12, 21, 34]):
                aa = a * fade(t, s(2) + 0.15 * i, None, 0.2); y = gy + 55 + i * 110
                g.text(f"{i + 1} m", 1130, y, 44, WHITE, 800, "rm", aa); g.rect(1160, y - 26, nv * 12, 52, YEL, aa, r=8); g.text(str(nv), 1176 + nv * 12, y, 48, YEL, 900, "lm", aa)
            g.label("golpes por camada (exemplo)", 1380, 400, 36, a=a)
            g.label("com o número: cálculo", 1380, 230, 46, GRN, a=a * fade(t, Wd(k, 2, "calculo") - 0.3, tc - 0.2))
            g.label("sem o número: chute", 1380, 230, 46, RED, a=a * fade(t, tc - 0.1))
    elif t < s(4) or s(7) <= t < s(9):
        g.clear(); stars(g, T, 0.6); R = 360; cx, cy = 700, 540
        moon_globe(g, cx, cy, R)
        late = t >= s(7)
        if late:
            ab = fade(t, s(7), s(9), 0.3) * fade(t, Wd(k, 7, "faixa") - 0.4)
            g.clipc(cx, cy, R); g.rect(cx - R, cy - R * 0.5, 2 * R, R, YEL, 0.28 * ab); g.pop()
            g.label("todos na faixa central", 1420, 330, 46, YEL, a=ab * (1 - seg(t, s(8) - 0.2, s(8) + 0.2)))
        for i, (nm, lon, lat) in enumerate(APOLLO):
            t0 = s(3) + 2.4 + i * 0.3 if not late else -9
            px = cx + R * math.cos(math.radians(lat)) * math.sin(math.radians(lon)); py = cy - R * math.sin(math.radians(lat))
            p = pop(t, t0)
            if p > 0: g.circ(px, py, 16 * p, RED); g.circ(px, py, 16 * p, WHITE, stroke=4); g.text(nm, px - 24 if nm == "12" else px + 24, py + 26 if nm == "14" else py - 22, 32, WHITE, 800, "rm" if nm == "12" else "lm")
        if not late:
            g.text("6 PONTOS", 1420, 380, 120, YEL, a=fade(t, Wd(k, 3, "punhado")))
            g.text("locais de pouso da Apollo", 1420, 490, 44, WHITE, 800, a=fade(t, Wd(k, 3, "Apollo") - 0.3)); g.text("1969 a 1972", 1420, 560, 40, GREY, 800, a=fade(t, Wd(k, 3, "Apollo")))
        if t >= s(8):
            tp = Wd(k, 8, "polo"); a = fade(t, s(8)); pu = 1 + 0.2 * math.sin(T * 6)
            g.circ(cx, cy + R * 0.94, 44 * pu, YEL, a, stroke=8)
            big(g, "?", cx, cy + R * 0.94 - 6, 70, YEL, t, tp)
            g.line(cx + 60, cy + R * 0.94, 1150, 760, YEL, 5, a * fade(t, tp))
            g.text("POLO SUL", 1420, 700, 100, YEL, a=fade(t, tp)); g.text("a base vai ser aqui", 1420, 800, 46, WHITE, 800, a=fade(t, tp + 0.4))
            g.label("nenhum tubo cravado por astronauta", 1420, 890, 38, RED, a=fade(t, Wd(k, 8, "nenhum")))
    elif t < s(7):
        gy = 330; bg_sec(g, T, gy=gy, loose=20)
        # régua
        for m in range(0, 5):
            y = gy + m * PM; g.line(250, y, 290, y, WHITE, 4); g.text(f"{m} m", 230, y, 36, WHITE, 800, "rm")
        g.line(290, gy, 290, gy + 4 * PM, WHITE, 4)
        if t < s(5):
            d = seg(t, s(4), Wd(k, 4, "3") + 0.4) * 3 * PM; x = 900
            g.rect(x - 60, gy - 200, 120, 60, (220, 222, 230), r=8); g.line(x - 110, gy, x - 40, gy - 150, GREY, 10); g.line(x + 110, gy, x + 40, gy - 150, GREY, 10)
            g.rect(x - 8, gy - 150, 16, 150 + d, YEL); g.path([(x - 14, gy + d), (x + 14, gy + d), (x, gy + d + 30)], YEL)
            for i in range(int(d / 22)): g.line(x - 8, gy + i * 22 + (T * 60 % 22), x + 8, gy + i * 22 + 10 + (T * 60 % 22), (180, 130, 20), 3)
            g.text("cerca de 3 m", 1380, gy + 2.4 * PM, 96, YEL, a=fade(t, Wd(k, 4, "3") - 0.2)); g.text("o furo mais fundo da Apollo", 1380, gy + 3.0 * PM, 42, WHITE, 800, a=fade(t, Wd(k, 4, "3") + 0.2))
        else:
            x = 860; t50 = Wd(k, 5, "50"); pr = seg(t, s(5) + 0.4, t50 + 0.6) if t < s(6) else 1; nb = int(50 * pr); d = pr * 0.7 * PM
            a5 = 1 - seg(t, s(6) - 0.2, s(6) + 0.3)
            hm = (abs(math.sin(t * 9)) if pr < 1 else 0.2)
            if a5 > 0:
                g.rect(x - 13, gy - 150 + d, 26, 150, (214, 180, 70), a5, r=4); g.rect(x - 13, gy - 150 + d, 26, 150, WHITE, a5, r=4, stroke=3)
                bloquinho(g, x - 150, gy + 2, s=6.5, arm="hammer", hammer=hm, look=1, a=a5)
                g.text(f"marteladas: {nb}", 1380, 190, 80, WHITE, a=a5 * fade(t, s(5) + 0.4))
                a7 = a5 * fade(t, Wd(k, 5, "70") - 0.2)
                g.line(x + 50, gy, x + 120, gy, WHITE, 4, a7); g.line(x + 50, gy + 0.7 * PM, x + 120, gy + 0.7 * PM, WHITE, 4, a7); g.text("70 cm", x + 140, gy + 0.35 * PM, 56, YEL, 900, "lm", a7)
            if t >= s(6):
                a = fade(t, s(6), s(7), 0.3); tcpt = Wd(k, 6, "compacto"); tf = Wd(k, 6, "rasa")
                g.line(1000, gy, 1000, gy + 20, YEL, 6, a); g.line(1000, gy + 10, 1130, gy - 60, YEL, 4, a)
                g.label("poeira fofa · 10 a 15 cm", 1420, gy - 80, 42, YEL, a=a * fade(t, Wd(k, 6, "palmo") - 0.3))
                g.text("MUITO COMPACTO", 1300, gy + 2.2 * PM, 90, WHITE, a=a * fade(t, tcpt - 0.3))
                af = a * fade(t, tf - 1.2)
                g.rect(560, gy + 14, 300, 56, (176, 178, 186), af, r=6); g.rect(670, gy - 180, 80, 196, (176, 178, 186), af, r=4)
                g.label("fundação rasa", 710, gy - 240, 44, GRN, a=af); g.check(900, gy - 240, 26 * pop(t, tf), a=af)
    else:
        g.clear(PAPER)
        for i in range(0, W, 60): g.line(i, 0, i, H, (40, 70, 120), 2)
        for j in range(0, H, 60): g.line(0, j, W, j, (40, 70, 120), 2)
        a = fade(t, s(9)); t1 = Wd(k, 9, "primeiro"); t2 = Wd(k, 9, "Depois")
        earth(g, 300, 250, 90, a); moon_globe(g, 1620, 250, 90, a)
        g.text("NA TERRA OU NA LUA", 960, 250, 70, WHITE, a=a)
        big(g, "1º  INVESTIGA O SOLO", 960, 520, 120, YEL, t, t1)
        big(g, "2º  DEPOIS PROJETA", 960, 720, 120, WHITE, t, t2)

# ============================ c7 fechamento ============================
YX = lambda y: 300 + (y - 2021) * (1320 / 14)
def pad(g, x, y, w, k, a=1.0):
    n = 9
    for i in range(n):
        f = clamp(k * n - i)
        if f > 0: g.rect(x - w / 2 + i * w / n + 3, y - 8, w / n - 6, 22, mixc((150, 152, 162), ORANGE, clamp(1 - (k * n - i - 1) * 0.7)), a * f, r=5)
def base(g, T, a=1.0, arrows=True, k=1.0):
    DS = [(520, 190), (980, 240), (1400, 170)]
    for i, (x, r) in enumerate(DS):
        kk = clamp(k * 3 - i)
        if kk <= 0: continue
        g.cv.save(); g.cv.clipRect(skia.Rect.MakeLTRB(-2000, -2000, 4000, GY))
        g.oval(x, GY, (r + 90) * 1.2, (r + 90) * kk, REG, a); g.oval(x, GY, (r + 90) * 1.2, (r + 90) * kk, (120, 124, 134), a, stroke=5); g.cv.restore()
    for i, (x, r) in enumerate(DS):
        kk = clamp(k * 3 - i)
        if kk <= 0: continue
        dome(g, x, GY, r * kk, a=a, air=1)
        if arrows and kk >= 1: press_arrows(g, x, GY, r - 14, n=5, L=44, a=a * 0.9, T=T, w=6)

def sc_c7(g, t, T):
    k = "c7"; s = lambda i: S(k, i); e = lambda i: E(k, i); end = e(8)
    if t < s(2):
        g.cam(960, 540, lerp(1.06, 1.0, seg(t, 0, 4)), T=T); bg_view(g, T, e=(1740, 540, 70)); g.pop()
        td = Wd(k, 0, "Dá.")
        g.text("DÁ PRA CONSTRUIR NA LUA?", 960, 250, 96, WHITE, a=fade(t, s(0), s(1)))
        big(g, "DÁ.", 960, 460, 240, GRN, t, td, fade(t, td, s(1), 0.2))
        if t >= s(1):
            a = fade(t, s(1), s(2), 0.3)
            for i, (bw, bh) in enumerate([(90, 260), (120, 380), (80, 200), (140, 460), (100, 300), (110, 240)]):
                g.rect(520 + i * 150, GY - bh, bw, bh, (30, 36, 56), a, r=4)
                for j in range(int(bh / 50)): g.rect(520 + i * 150 + 16, GY - bh + 20 + j * 50, bw - 32, 14, YEL, 0.5 * a)
            g.cross(960, GY - 220, 190 * pop(t, Wd(k, 1, "cidade")), a=a, w=30)
            g.text("NÃO É CIDADE", 960, 150, 84, WHITE, a=a * fade(t, Wd(k, 1, "cidade") - 0.2)); g.text("E NÃO É PRA JÁ", 960, 250, 84, YEL, a=a * fade(t, Wd(k, 1, "logo") - 0.5))
    elif t < s(5):
        g.clear(); stars(g, T, 0.6); a = fade(t, s(2), s(5), 0.3); y0 = 560
        g.line(YX(2020.3), y0, YX(2035.7), y0, WHITE, 8, a)
        for yr in range(2021, 2036): g.line(YX(yr), y0 - 12, YX(yr), y0 + 12, WHITE, 4, a * 0.6)
        ev = [(2028, Wd(k, 2, "2028"), "pouso tripulado", "plano da NASA", YEL, -1), (2032, Wd(k, 2, "2032"), "começa a base permanente", "plano da NASA", YEL, 1),
              (2035, Wd(k, 3, "2035"), "estação básica", "plano da China", RED, -1), (2021, Wd(k, 4, "2021"), "Brasil assina os", "Acordos Artemis", GRN, 1)]
        for yr, t0, l1, l2, c, sd in ev:
            p = pop(t, t0)
            if p <= 0: continue
            x = YX(yr); aa = a
            g.circ(x, y0, 22 * p, c, aa); g.line(x, y0, x, y0 + sd * 120, c, 5, aa)
            g.text(str(yr), x, y0 + sd * 180, 96, c, a=aa)
            an = "mm" if 400 < x < 1500 else ("lm" if x <= 400 else "rm"); xx = x if an == "mm" else (x - 80 if an == "lm" else x + 80)
            g.text(l1, xx, y0 + sd * 180 + (80 if sd > 0 else -130), 42, WHITE, 800, an, aa); g.text(l2, xx, y0 + sd * 180 + (130 if sd > 0 else -80), 36, GREY, 800, an, aa)
        g.label("datas oficiais de hoje: podem atrasar", 960, 990, 34, GREY, a=a)
    elif t < s(6):
        tp = Wd(k, 5, "pista"); kp = seg(t, s(5) + 0.4, tp + 0.6); ld = seg(t, tp + 0.8, e(5) + 0.2)
        g.cam(960, 540, 1.0, T=T); bg_sec(g, T, e=(1740, 440, 60))
        pad(g, 960, GY, 760, kp)
        if 0 < kp < 1:
            hx = 960 - 380 + kp * 760; g.line(hx + 160, 200, hx, GY, (255, 150, 100), 7, 0.85); g.circ(hx, GY, 30, (255, 230, 170)); rover(g, hx + 180, GY, 0.9)
        if ld > 0: lander(g, 960, lerp(-260, GY - 8, ld), 1.25, flame=(1 - ld) * 0.9 + 0.1 if ld < 1 else 0)
        g.pop()
        g.text("1ª OBRA: PISTA DE POUSO", 960, 150, 84, YEL, a=fade(t, tp - 0.3, s(6)))
        g.label("sem pista, o motor joga poeira pra todo lado", 960, 990, 36, GREY, a=fade(t, Wd(k, 5, "poeira") - 0.3, s(6)))
    elif t < s(8):
        kb = seg(t, s(6) + 0.2, s(6) + 3.0); tu = Wd(k, 7, "cabeça")
        g.cam(960, 540, 1.0, T=T); bg_sec(g, T, e=(1700, 150, 60)); base(g, T, k=kb)
        if t >= s(7):
            ah = fade(t, s(7) + 0.2); rot = 180 * seg(t, tu - 0.2, tu + 0.7)
            g.push(1680, GY - 150, 0.62, rot); house(g, 0, 150, 1.0, a=ah); g.pop()
        g.pop()
        g.text("CÚPULAS ENTERRADAS", 960, 130, 84, WHITE, a=fade(t, s(6) + 0.3, s(7))); g.text("de poeira derretida · trabalham como balão", 960, 220, 44, CYAN, 800, a=fade(t, Wd(k, 6, "derretida") - 0.3, s(7)))
        g.text("ENGENHARIA CIVIL", 960, 120, 90, WHITE, a=fade(t, s(7), s(8))); big(g, "DE CABEÇA PRA BAIXO", 960, 230, 96, YEL, t, tu, fade(t, tu, s(8), 0.2))
    else:
        z = lerp(1.0, 1.08, seg(t, end, end + 20)); a8 = 1 - seg(t, end + 0.6, end + 1.4)
        g.cam(lerp(960, 980, seg(t, end, end + 20)), 560, z, T=T); bg_sec(g, T, e=(1700, 150, 60)); base(g, T)
        pad(g, 1750, GY, 260, 1); lander(g, 1750, GY - 8, 0.7)
        bloquinho(g, 210, GY + 2, s=5.5, arm="up" if int(T * 2) % 2 else "idle", look=1)
        g.pop()
        g.rect(700, 150, 520, 120, RED, a8 * pop(t, s(8) + 0.1), r=28); g.text("INSCREVA-SE", 960, 210, 64, WHITE, a=a8 * fade(t, s(8) + 0.1), ol=None)
        tm = Wd(k, 8, "moraria"); ab = a8 * fade(t, tm - 0.4)
        g.rect(560, 320, 800, 130, WHITE, ab, r=40); g.path([(700, 440), (660, 510), (780, 448)], WHITE, ab)
        g.text("Você moraria lá?", 960, 385, 70, BLK, a=ab, ol=None)
