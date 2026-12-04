from draw import *
import re

TL = json.load(open("timeline.json"))
CH = ["c%d" % i for i in range(8)]
OUTRO = 8.0
def OFF(k): return TL[k]["offset"]
def DUR(k): return TL[k]["dur"]
def S(k, i): return TL[k]["sents"][i]["start"] - OFF(k)
def E(k, i): return TL[k]["sents"][i]["end"] - OFF(k)
def _n(s): return re.sub(r"[^\wà-ú']", "", s.lower())
def WT(k, pref, nth=0, d=0.0):
    hits = [w for s in TL[k]["sents"] for w in s["words"] if _n(w[0]).startswith(pref)]
    return hits[nth][1] - OFF(k) + d

TITLES = {"c0": "", "c1": "O SEGREDO DA PEDRA LÍQUIDA", "c2": "POR QUE OS EUA ESCOLHERAM A MADEIRA",
          "c3": "POR QUE O BRASIL FOI PRO OUTRO LADO", "c4": "O RECORDE DO RIO", "c5": "O PIOR DIA",
          "c6": "O DETALHE QUE PROTEGE A SUA OBRA", "c7": "QUEM ESTÁ CERTO?"}
BOX = (16, 20, 28, 215)


class Ctx:
    def __init__(s):
        s.labels = []; s.cam = (LW / 2, LH / 2, 1.0); s.shake = 0; s.mode = None; s.flash = False
        s.hud = None; s.hudshake = False; s.tarja = False; s.cap = True
    def L(s, text, x, y, size=70, col=WHITE, t=0, t0=0, t1=1e9, w=900, sw=None, box=None, anchor="mm"):
        if t0 <= t < t1:
            k = 0.7 + 0.3 * ease((t - t0) / 0.14)
            s.labels.append((text, x, y, size * k, col, w, sw if sw is not None else max(3, int(size * 0.09)), box, anchor))
    def clock(s, t, cx, cy, r, speed, t0, t1, label=None):
        if t0 <= t < t1: s.labels.append(("__clock__", cx, cy, r, (t - t0) * speed, label))


def pop(t, t0, d=0.25): return ease((t - t0) / d) if t >= t0 else 0.0


# ---------- peças compartilhadas ----------
def arch(img, x, gy, R, r, fill=1.0, form=1.0, t=0.0):
    yy, xx = np.mgrid[0:LH, 0:LW]
    d2 = (xx - x) ** 2 + (yy - gy) ** 2
    m = (d2 <= R * R) & (d2 >= r * r) & (yy < gy)
    lvl = gy - fill * R
    f = m & (yy >= lvl); img[f] = CONC[f]
    img[m & (yy >= lvl) & (yy < lvl + 2)] = CONC_L
    if form > 0:
        for rr in (R + 1, r - 2):
            ring = (d2 <= (rr + 1.5) ** 2) & (d2 >= (rr - 0.5) ** 2) & (yy < gy)
            img[ring] = (np.array(WOOD) * form + img[ring] * (1 - form)).astype(np.uint8)


def slab(img, x, gy, w=120, h=10, form=True, wet=0.0):
    img[gy - h:gy, x - w // 2:x + w // 2] = CONC[gy - h:gy, x - w // 2:x + w // 2]
    if wet > 0: img[gy - h:gy - h + 2, x - w // 2:x + w // 2] = (np.array((90, 150, 230)) * wet + np.array(CONC_L) * (1 - wet)).astype(np.uint8)
    if form:
        rect(img, x - w // 2 - 3, gy - h - 2, x - w // 2, gy, WOOD, WOOD_D); rect(img, x + w // 2, gy - h - 2, x + w // 2 + 3, gy, WOOD, WOOD_D)


def split(img, t, wprog=1.0, night=0.0, houses=False):
    base(img, night=night)
    if houses:
        house_wood(img, 96, GY, 64, 36, 24); house_conc(img, 288, GY, 64, 42, 24)
    else:
        frame_wood(img, 96, GY, 70, 44, 24, wprog); frame_conc(img, 288, GY, 70, 50)
    dashed(img, 192, 0, GY)


def section(img, t, x0=132, x1=252, y0=36, y1=150, heat=0.0, cover=13, rust=0.0, bars=True, exposed=False):
    img[y0:y1, x0:x1] = CONC[y0:y1, x0:x1]
    rect(img, x0, y0, x1, y1, None, (70, 70, 74))
    if heat > 0:
        hh = int(34 * heat)
        for i in range(hh):
            a = (1 - i / max(hh, 1)) * 0.75
            row = img[y1 - 1 - i, x0 + 1:x1].astype(float)
            img[y1 - 1 - i, x0 + 1:x1] = (row * (1 - a) + np.array((255, 90, 30)) * a).astype(np.uint8)
    if bars:
        by = y1 - cover - 5 if not exposed else y1 - 5
        r = 5 + 3 * rust
        col = tuple(int(a * (1 - rust) + b * rust) for a, b in zip((60, 70, 90), (170, 80, 30)))
        for bx in (x0 + 18, x0 + 46, x1 - 46, x1 - 18):
            ellipse(img, (bx - r, by - r, bx + r, by + r), col, (20, 20, 24))
        for bx in (x0 + 18, x1 - 18): ellipse(img, (bx - 4, y0 + 12, bx + 4, y0 + 20), (60, 70, 90), (20, 20, 24))


def log(img, x, y, r, char=0.0):
    yy, xx = np.mgrid[0:LH, 0:LW]; d2 = (xx - x) ** 2 + (yy - y) ** 2
    m = d2 <= r * r; img[m] = WOODT[m]
    for rr in range(4, r, 5):
        ring = (d2 <= (rr + 0.6) ** 2) & (d2 >= (rr - 0.6) ** 2); img[ring] = WOOD_D
    if char > 0:
        c = m & (d2 >= (r - char) ** 2); img[c] = CHAR[c]
        gl = m & (d2 >= (r - char - 1.5) ** 2) & (d2 < (r - char) ** 2); img[gl] = (240, 120, 40)


def uform(img, x0, x1, y0, y1):
    rect(img, x0 - 5, y0, x0, y1 + 5, WOOD, WOOD_D); rect(img, x1, y0, x1 + 5, y1 + 5, WOOD, WOOD_D); rect(img, x0 - 5, y1, x1 + 5, y1 + 5, WOOD, WOOD_D)


# ---------- c0 · gancho ----------
def sc_c0(img, c, t):
    k = "c0"
    if t >= S(k, 4): c.hud = 0
    if t < S(k, 1):
        base(img)
        house_form(img, 196, GY, 84, 52, 34, lerp(0.3, 0.86, seg(t, 0, S(k, 1))), t)
        pump_truck(img, 322, GY, (196, GY - 86))
        bloquinho(img, 66, GY, eyes="wide", scale=2)
        z = lerp(1.35, 1.0, seg(t, 0, 2.2)); c.cam = (lerp(196, 192, seg(t, 0, 2.2)), lerp(118, 108, seg(t, 0, 2.2)), z)
        c.tarja = True
        c.L("PEDRA", 1560, 440, 96, WHITE, t, WT(k, "pedra"), S(k, 1)); c.L("LÍQUIDA?", 1560, 545, 96, YEL, t, WT(k, "líquida"), S(k, 1))
    elif t < S(k, 4):
        split(img, t, seg(t, S(k, 1), S(k, 1) + 1.6))
        pose = "shrug" if t >= S(k, 2) else "idle"
        bloquinho(img, 192, GY, pose=pose, eyes="wide" if t < S(k, 3) else "normal")
        c.L("EUA", 480, 150, 76, WHITE, t, S(k, 1)); c.L("BRASIL", 1440, 150, 76, WHITE, t, S(k, 1) + 0.3)
        c.L("94%", 480, 300, 190, YEL, t, WT(k, "noventa"), S(k, 2))
        c.L("DAS CASAS NOVAS SÃO DE MADEIRA", 480, 430, 36, WHITE, t, WT(k, "casas"), S(k, 2), w=800)
        c.L("CONCRETO E TIJOLO", 1440, 300, 54, YEL, t, WT(k, "madeira") - 0.6, S(k, 2))
        c.L("?", 480, 330, 230, YEL, t, S(k, 2), S(k, 3)); c.L("?", 1440, 330, 230, YEL, t, S(k, 2) + 0.25, S(k, 3))
        if t >= S(k, 3):
            check(img, 96, 70, 3); check(img, 288, 64, 3)
            c.L("NINGUÉM", 960, 430, 110, WHITE, t, S(k, 3), box=BOX)
    elif t < S(k, 6):
        split(img, t); dim(img, lerp(0.4, 0.22, seg(t, S(k, 5), S(k, 5) + 1.5)))
        c.L("3 MOTIVOS", 960, 250, 150, YEL, t, WT(k, "três"), S(k, 5))
        late = t >= S(k, 5)
        for i in range(3):
            t0 = WT(k, "três") + 0.25 + i * 0.3
            if i < 2: c.L(str(i + 1), 660 + i * 300, 560, 150, (120, 120, 126) if late else WHITE, t, t0, box=BOX)
            else:
                wob = int(10 * math.sin(t * 40)) if late and t >= WT(k, "pior") else 0
                c.L("3" if not late else "?", 1260 + wob, 560, 150, RED if late else WHITE, t, t0, box=(90, 14, 14, 235) if late else BOX)
        c.L("O 3º SÓ APARECE", 960, 220, 70, WHITE, t, S(k, 5)); c.L("NO PIOR DIA", 960, 330, 110, RED, t, WT(k, "pior"))
        if WT(k, "pior") <= t < WT(k, "pior") + 0.5: c.shake = 1; c.flash = "red"
    else:
        base(img)
        house_form(img, 196, GY, 84, 52, 34, 0.9, t, pour=False)
        bloquinho(img, 66, GY, eyes="wide", scale=2)
        u = seg(t, S(k, 6), S(k, 7) + 1.5)
        c.cam = (lerp(192, 196, u), lerp(108, 112, u), lerp(1.0, 2.5, u))
        c.L("MAS ANTES...", 960, 200, 80, WHITE, t, S(k, 6), S(k, 7))
        c.L("O SEGREDO DA PEDRA LÍQUIDA", 960, 200, 80, YEL, t, WT(k, "segredo"), box=BOX)
        c.L("QUASE TODO MUNDO ENTENDE ERRADO", 960, 860, 50, WHITE, t, WT(k, "quase", 1), box=BOX)


# ---------- c1 · o segredo ----------
GRAINS = [(60, 60, 20), (130, 120, 22), (200, 56, 18), (270, 126, 24), (330, 60, 18), (84, 160, 16), (200, 170, 18), (320, 180, 16)]
def micro(img, t, t_cr, t_lock, t_rock):
    img[:] = (22, 44, 96)
    r0 = random.Random(3)
    for _ in range(40):
        x = r0.randint(0, LW - 3); y = int((r0.randint(0, LH) - t * 6) % LH); img[y:y + 2, x:x + 2] = (60, 110, 190)
    g = seg(t, t_cr, t_lock + 2.0)
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    rr = random.Random(9)
    for (x, y, r) in GRAINS:
        for j in range(18):
            a = rr.uniform(0, 6.283); L = (r + rr.uniform(14, 62)) * g
            if g > 0: d.line([x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), x + (r + L) * math.cos(a), y + (r + L) * math.sin(a)], fill=(225, 232, 240), width=1 if j % 3 else 2)
    for (x, y, r) in GRAINS:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 152, 158), outline=(84, 86, 94))
        d.ellipse([x - r // 2, y - r // 2, x, y], fill=(176, 178, 184))
    img[:] = np.array(pil)
    k = seg(t, t_rock, t_rock + 0.9)
    if k > 0: img[:] = (img * (1 - k) + CONC * k).astype(np.uint8)


def sc_c1(img, c, t):
    k = "c1"; c.hud = 0
    if t < S(k, 1):
        base(img); house_form(img, 196, GY, 84, 52, 34, 1.0, t, pour=False); bloquinho(img, 96, GY, pose="point")
        c.L("CONCRETO", 960, 200, 150, YEL, t, WT(k, "concreto") - 0.3)
    elif t < S(k, 2):
        base(img); c.cam = (192, 126, 1.5)
        items = [("cimento", 96, "CIMENTO"), ("areia", 160, "AREIA"), ("pedra", 224, "PEDRA"), ("água", 288, "ÁGUA")]
        for i, (w, x, lab) in enumerate(items):
            t0 = WT(k, w, 1 if w == "pedra" else 0); p = pop(t, t0)
            if p <= 0: continue
            y = int(GY - 40 * (1 - p))
            if i == 0: bags(img, x, y, 4)
            elif i == 1: pile(img, x, y, 26, 22, SANDP)
            elif i == 2: pile(img, x, y, 26, 22, GRAV)
            else: bucket(img, x, y)
            c.L(lab, (x - 64) * 7.5, 470, 64, YEL if i % 2 == 0 else WHITE, t, t0)
            if i < 3: c.L("+", (x - 64) * 7.5 + 240, 650, 90, WHITE, t, t0 + 0.2)
    elif t < S(k, 3):
        base(img)
        u = seg(t, S(k, 2), WT(k, "vira")); fo = 1 - seg(t, WT(k, "forma"), WT(k, "forma") + 0.6)
        arch(img, 176, GY, 58, 40, u, fo, t)
        if fo > 0.5: pump_truck(img, 322, GY, (176, GY - 62))
        bloquinho(img, 176, GY, eyes="wide" if fo < 0.5 else "normal")
        c.L("CHEGA MOLE", 960, 170, 90, WHITE, t, WT(k, "mole") - 0.3, WT(k, "vira"))
        c.L("VIRA QUALQUER FORMA", 960, 170, 84, YEL, t, WT(k, "vira"))
    elif t < S(k, 6):
        base(img); slab(img, 192, GY, 150, 12); c.cam = (192, 118, 1.3)
        ellipse(img, (296, 44, 326, 74), (255, 220, 70))
        for i in range(5):
            x = 130 + i * 30; yb = GY - 16 - int((t * 16 + i * 7) % 26)
            line(img, [(x, yb), (x + 3, yb - 5), (x, yb - 10)], (255, 255, 255), 1)
        no = t >= S(k, 5)
        c.L("TODO MUNDO FALA:", 960, 200, 60, WHITE, t, S(k, 3), S(k, 5))
        c.L("“O CONCRETO SECA”", 960, 340, 110, YEL if not no else (150, 150, 150), t, WT(k, "seca") - 0.5)
        if no:
            cross(img, 192, 68, 6); c.L("NÃO SECA!", 960, 520, 130, RED, t, S(k, 5), box=BOX)
            if t < S(k, 5) + 0.45: c.shake = 1
    elif t < S(k, 7):
        micro(img, t, WT(k, "cristais") - 0.4, WT(k, "entrelaçam"), WT(k, "rocha") - 0.2)
        c.L("ZOOM NO CIMENTO", 960, 130, 44, WHITE, t, S(k, 6), WT(k, "cristais"), box=BOX)
        c.L("CIMENTO + ÁGUA = REAÇÃO QUÍMICA", 960, 880, 54, WHITE, t, WT(k, "reage"), WT(k, "cristais"), box=BOX)
        c.L("NASCEM CRISTAIS", 960, 130, 80, YEL, t, WT(k, "cristais"), WT(k, "entrelaçam"), box=BOX)
        c.L("ELES SE ENTRELAÇAM", 960, 130, 80, WHITE, t, WT(k, "entrelaçam"), WT(k, "rocha") - 0.2, box=BOX)
        c.L("VIRA ROCHA", 960, 480, 180, YEL, t, WT(k, "rocha") - 0.2)
    elif t < S(k, 8):
        base(img)
        rect(img, 112, GY - 86, 272, GY, None, (220, 235, 250))
        u = seg(t, S(k, 7), S(k, 7) + 0.8); top = int(GY - 78 * u)
        img[top:GY, 114:271] = (img[top:GY, 114:271] * 0.45 + np.array((40, 110, 200)) * 0.55).astype(np.uint8)
        uform(img, 160, 224, GY - 34, GY - 6); img[GY - 32:GY - 6, 160:224] = CONC[GY - 32:GY - 6, 160:224]
        for i in range(8):
            bx = 126 + i * 19; by = int(GY - 6 - ((t * 30 + i * 13) % 74))
            if by > top: img[by:by + 2, bx:bx + 2] = (200, 230, 255)
        if t > S(k, 7) + 1.4: check(img, 192, GY - 50, 3)
        c.L("ENDURECE ATÉ DEBAIXO D'ÁGUA", 960, 180, 72, YEL, t, S(k, 7) + 0.2, box=BOX)
    elif t < S(k, 9):
        base(img); u = seg(t, S(k, 8), S(k, 8) + 3.5)
        slab(img, 220, GY, 150, 12, wet=min(1, u * 2))
        bloquinho(img, 60, GY, pose="point", scale=2)
        for i in range(28):
            ph = (t * 1.6 + i / 28) % 1
            x = 92 + 150 * ph; y = GY - 44 - 34 * math.sin(math.pi * ph) + 38 * ph
            img[int(y):int(y) + 3, int(x):int(x) + 3] = (90, 170, 255)
        rect(img, 340, GY - 110, 356, GY - 20, (30, 34, 44), WHITE); hh = int(88 * lerp(0.25, 1, u))
        rect(img, 342, GY - 21 - hh, 354, GY - 21, GRN)
        c.L("MOLHAR = MAIS FORTE", 960, 170, 84, YEL, t, WT(k, "molhar"), box=BOX)
        c.L("O NOME DISSO É CURA", 960, 290, 46, WHITE, t, WT(k, "forte"))
        c.L("FORÇA", 1740, 190, 40, WHITE, t, S(k, 8) + 0.5)
    elif t < S(k, 11):
        base(img, sunset=0.55); pantheon(img, 214, GY, 1.25)
        bloquinho(img, 330, GY)
        u = seg(t, S(k, 9), S(k, 10)); c.cam = (lerp(214, 192, u), lerp(96, 108, u), lerp(1.3, 1.0, u))
        c.L("ROMA", 400, 200, 130, YEL, t, WT(k, "romanos") - 0.2, S(k, 10))
        if t >= WT(k, "quarenta"):
            y = GY - 57 - 47 - 8
            arrow(img, 214, y, 159, y, YEL); arrow(img, 214, y, 269, y, YEL)
            c.L("43 m", 1070, 130, 100, YEL, t, WT(k, "quarenta"))
        c.L("0 BARRAS DE AÇO", 400, 330, 64, WHITE, t, WT(k, "barra") - 0.4, box=BOX)
        t0 = WT(k, "pé") - 0.4
        if t >= t0:
            yrs = int(lerp(0, 1900, seg(t, t0, t0 + 2.2)) / 10) * 10
            c.L(f"{yrs:,}".replace(",", ".") + " ANOS DE PÉ", 960, 860, 90, YEL, t, t0, box=BOX)
            c.clock(t, 400, 520, 90, 30, t0, 1e9)
    else:
        base(img); house_wood(img, 262, GY, 76, 42, 28); bloquinho(img, 110, GY, pose="shrug", scale=2, eyes="wide")
        c.L("EUA", 1310, 330, 60, WHITE, t, S(k, 11) + 0.3)
        c.L("ENTÃO POR QUE MADEIRA?", 960, 170, 84, YEL, t, WT(k, "por", 1) - 0.2, box=BOX)


# ---------- c2 · EUA ----------
def town(img, n, gy=GY):
    r = random.Random(5)
    for i in range(n):
        x = 20 + ((i * 5) % 13) * 28; w = r.choice([20, 22, 24]); h = r.choice([14, 16, 18])
        house_wood(img, x, gy, w, h, 10)


def sc_c2(img, c, t):
    k = "c2"; c.hud = 0
    if t < S(k, 1):
        base(img, sunset=0.3); town(img, 3); c.mode = "rewind" if t < 1.6 else None
        yr = int(lerp(2026, 1830, seg(t, 0, 1.6)))
        c.L(str(yr), 960, 330, 260, YEL, t, 0); c.L("CHICAGO", 960, 520, 80, WHITE, t, 1.6)
    elif t < S(k, 2):
        base(img); town(img, int(lerp(3, 13, seg(t, S(k, 1), S(k, 2)))))
        c.L("CHICAGO CRESCIA RÁPIDO DEMAIS", 960, 180, 64, WHITE, t, S(k, 1), box=BOX)
    elif t < S(k, 3):
        base(img)
        for i in range(18): tree(img, 14 + i * 21, GY, 1.0 + 0.5 * ((i * 7) % 3) / 2)
        c.L("SOBRAVA FLORESTA", 960, 170, 84, GRN, t, S(k, 2), box=BOX)
        if t >= WT(k, "faltava"):
            mini(img, 180, GY); mini(img, 204, GY, step=int(t * 6))
            c.L("FALTAVA QUEM SOUBESSE CONSTRUIR", 960, 290, 50, WHITE, t, WT(k, "faltava"), box=BOX)
    elif t < S(k, 5):
        img[:] = (24, 30, 44); c.cam = (192, 92, 1.18)
        c.L("2 COISAS FICARAM BARATAS", 960, 130, 70, WHITE, t, S(k, 3))
        t1 = WT(k, "prego"); t2 = WT(k, "madeira")
        if t >= t1:
            p = pop(t, t1)
            for i in range(4): nail(img, 60 + i * 26, int(50 - 30 * (1 - p)) + (i % 2) * 6, 56)
            arrow(img, 164, 60, 164, 110, GRN, 3)
            c.L("PREGO DE MÁQUINA", 480, 700, 54, YEL, t, t1); c.L("$", 870, 300, 110, GRN, t, t1 + 0.3)
        if t >= t2:
            p = pop(t, t2)
            for i in range(6): board(img, int(220 + 60 * (1 - p)), 60 + i * 9, 100, 6)
            arrow(img, 350, 60, 350, 110, GRN, 3)
            c.L("MADEIRA EM TAMANHO PADRÃO", 1380, 700, 50, YEL, t, t2); c.L("$", 1800, 300, 110, GRN, t, t2 + 0.3)
    elif t < S(k, 7):
        base(img); dashed(img, 192, 0, GY)
        if t >= WT(k, "vigas") - 0.3:
            frame_heavy(img, 96, GY, 90, 56); mini(img, 30, GY, (120, 90, 60), (90, 60, 40))
            c.L("VIGAS ENORMES + MESTRE CARPINTEIRO", 480, 170, 38, WHITE, t, WT(k, "vigas") - 0.3, box=BOX, w=800)
        tr = WT(k, "ripas") - 0.3
        if t >= WT(k, "usar"): cross(img, 96, 100, 5)
        if t >= tr:
            frame_wood(img, 288, GY, 90, 56, 26, seg(t, tr, S(k, 7)))
            c.L("RIPAS FINAS", 1440, 150, 70, YEL, t, tr, box=BOX); c.L("+ PREGO", 1440, 250, 60, WHITE, t, WT(k, "prego", 1), box=BOX)
    elif t < S(k, 8):
        base(img); frame_wood(img, 192, GY, 130, 60, 30, 1.0)
        for i, x in enumerate((110, 150, 236, 280)): mini(img, x, GY - (2 if int(t * 8 + i) % 2 else 0), step=int(t * 8 + i))
        c.L("QUALQUER PESSOA MONTAVA", 960, 150, 76, YEL, t, S(k, 7), box=BOX)
    elif t < S(k, 9):
        base(img); frame_wood(img, 262, GY, 110, 56, 28, 1.0)
        b = int(2 * abs(math.sin(t * 14)))
        bloquinho(img, 70, GY - b, helmet=(110, 80, 50), vest=(150, 110, 70), scale=2); bloquinho(img, 128, GY - (2 - b), helmet=(90, 70, 50), vest=(120, 100, 80), scale=2, flip=True)
        for i in range(3): c.L("HA", 250 + i * 190, 260 - (i % 2) * 70, 90, WHITE, t, S(k, 8) + 0.25 * i)
    elif t < S(k, 11):
        base(img); popd = t >= S(k, 10)
        lift = 0 if popd else 5 + 4 * math.sin(t * 3)
        hx = 192 + (0 if popd else 3 * math.sin(t * 2.1))
        frame_wood(img, int(hx), int(GY - lift), 100, 50, 26, 1.0)
        if not popd:
            line(img, [(hx, GY - lift - 76), (hx, GY - lift - 96)], (240, 240, 240), 1); balloon(img, int(hx), int(GY - lift - 112), 18)
            for i in range(6):
                y = 40 + i * 20; x = int((t * 160 + i * 70) % 460) - 60
                img[y:y + 1, max(0, x):max(0, min(LW, x + 34))] = (240, 246, 255)
            c.L("“CASA BALÃO”", 400, 200, 84, YEL, t, WT(k, "casa") - 0.2, box=BOX)
            c.L("PARECIA QUE IA SAIR VOANDO", 400, 310, 40, WHITE, t, WT(k, "voando") - 0.8)
        else:
            if t < S(k, 10) + 0.4: c.shake = 1
            dust(img, t, S(k, 10), 192, GY, 30, 2, (200, 190, 170))
            c.L("NÃO SAIU.", 960, 260, 150, WHITE, t, S(k, 10), box=BOX)
    elif t < S(k, 12):
        base(img); u = seg(t, S(k, 11), S(k, 11) + 2.4); n = int(lerp(1, 33, u)); i = 0
        for row in range(3):
            for col in range(11):
                if i < n: house_wood(img, 20 + col * 34 + (row % 2) * 10, GY - 44 + row * 22, 24, 13, 9)
                i += 1
        c.L("94%", 960, 240, 220, YEL, t, S(k, 11) + 1.1, box=BOX); c.L("DAS CASAS NOVAS DOS EUA (2025)", 960, 400, 44, WHITE, t, S(k, 11) + 1.4, box=BOX)
    else:
        base(img)
        for i in range(24): tree(img, 8 + i * 16, GY + (i % 3), 1.2 + 0.5 * ((i * 5) % 4) / 3, "round")
        q = t >= S(k, 15)
        if q: bloquinho(img, 192, GY, pose="shrug", eyes="wide", scale=2)
        c.L("BRASIL", 960, 160, 130, YEL, t, WT(k, "brasil") - 0.2, box=BOX)
        c.L("FLORESTA NÃO FALTAVA", 960, 300, 54, WHITE, t, WT(k, "floresta", 1), S(k, 15), box=BOX)
        c.L("ENTÃO POR QUE FOI DIFERENTE?", 960, 300, 60, WHITE, t, S(k, 15), box=BOX)


# ---------- c3 · Brasil ----------
def colonial(img, x, gy):
    rect(img, x - 44, gy - 8, x + 44, gy, (130, 126, 120), (70, 70, 70))
    img[gy - 40:gy - 8, x - 42:x + 42] = WHITEW[gy - 40:gy - 8, x - 42:x + 42]
    poly(img, [(x - 50, gy - 40), (x - 30, gy - 58), (x + 30, gy - 58), (x + 50, gy - 40)], (190, 90, 60), (110, 50, 34))
    for wx in (x - 32, x - 12, x + 20): rect(img, wx, gy - 32, wx + 9, gy - 16, (60, 110, 170), (40, 60, 110))
    rect(img, x + 4, gy - 30, x + 13, gy - 8, (40, 80, 140))


def forms4(img, t, fills, form):
    xs = (56, 146, 236, 328)
    # viga
    if form > 0: uform(img, xs[0] - 28, xs[0] + 28, GY - 48, GY - 36)
    for px in (xs[0] - 24, xs[0] + 20): rect(img, px, GY - 31, px + 3, GY, WOOD_D)
    h = int(12 * fills[0]); img[GY - 36 - h:GY - 36, xs[0] - 28:xs[0] + 28] = CONC[GY - 36 - h:GY - 36, xs[0] - 28:xs[0] + 28]
    # laje
    for px in range(xs[1] - 30, xs[1] + 31, 15): rect(img, px, GY - 38, px + 2, GY, WOOD_D)
    if form > 0: rect(img, xs[1] - 36, GY - 41, xs[1] + 36, GY - 38, WOOD, WOOD_D)
    w = int(36 * fills[1]); img[GY - 47:GY - 41, xs[1] - w:xs[1] + w] = CONC[GY - 47:GY - 41, xs[1] - w:xs[1] + w]
    # arco
    arch(img, xs[2], GY, 30, 21, fills[2], form, t)
    # curva
    n = int(40 * fills[3])
    for i in range(40):
        x = xs[3] - 30 + int(i * 1.5); y = GY - 8 - int(i * 1.1) - int(10 * math.sin(i * 0.2))
        if form > 0: img[y - 1:y, x:x + 2] = WOOD; img[y + 9:y + 10, x:x + 2] = WOOD
        if i < n: img[y:y + 9, x:x + 2] = CONC[y:y + 9, x:x + 2]


def sc_c3(img, c, t):
    k = "c3"; c.hud = 1 if t >= 0.4 else 0
    if t >= S(k, 6): c.hud = 2
    if t < S(k, 2):
        base(img); dim(img, 0.3)
        c.L("MOTIVO 1", 960, 300, 190, YEL, t, 0.1); c.L("MATERIAL EM TODO CANTO", 960, 480, 76, WHITE, t, S(k, 1))
    elif t < S(k, 3):
        base(img); hills(img, GY)
        seq = [(WT(k, "cimento"), 0), (WT(k, "areia"), 1), (WT(k, "pedra"), 2)] + [(WT(k, "existem") + i * 0.32, i % 3) for i in range(8)]
        xs = [50, 120, 190, 260, 330, 85, 155, 225, 295, 20, 365]
        for i, (t0, kind) in enumerate(seq):
            p = pop(t, t0)
            if p <= 0: continue
            x = xs[i]; y = int(GY - 30 * (1 - p))
            if kind == 0: bags(img, x, y, 3)
            elif kind == 1: pile(img, x, y, 18, 15, SANDP)
            else: pile(img, x, y, 18, 15, GRAV)
        c.L("CIMENTO · AREIA · PEDRA", 960, 180, 76, YEL, t, S(k, 2), box=BOX)
        c.L("EM PRATICAMENTE TODO O PAÍS", 960, 300, 46, WHITE, t, WT(k, "praticamente"), box=BOX)
    elif t < S(k, 4):
        tc = WT(k, "cupim") - 0.3
        if t < tc:
            base(img); colonial(img, 192, GY); bloquinho(img, 320, GY)
            c.L("TRADIÇÃO PORTUGUESA", 960, 160, 76, YEL, t, WT(k, "tradição") - 0.3, box=BOX)
            c.L("PEDRA E TIJOLO", 960, 280, 60, WHITE, t, WT(k, "pedra", 1) - 0.2, box=BOX)
        else:
            tu = WT(k, "umidade") - 0.3; tf = WT(k, "fama") - 0.3
            base(img, night=0.35 if t >= tu else 0); house_wood(img, 192, GY, 110, 60, 34)
            r = random.Random(4)
            for i in range(26):
                hx = 142 + r.randint(0, 100); hy = GY - 56 + r.randint(0, 50)
                if i < (t - tc) * 14: img[hy:hy + 2, hx:hx + 2] = (60, 38, 22)
            for i in range(7):
                bx = 140 + int((t * 22 + i * 17) % 104); by = GY - 50 + (i * 9) % 46
                img[by:by + 2, bx:bx + 3] = (240, 225, 190); img[by, bx + 3] = (60, 30, 20)
            if t >= tu: rain(img, t)
            c.L("CUPIM", 400, 250, 110, RED, t, tc, box=BOX); c.L("UMIDADE", 1520, 250, 100, LBLUE, t, tu, box=BOX)
            c.L("FAMA DE CASA PROVISÓRIA", 960, 480, 74, WHITE, t, tf, box=(150, 20, 20, 235))
    elif t < S(k, 6):
        base(img); t0 = WT(k, "nove") - 0.2; mad = t >= S(k, 5)
        for i in range(10):
            x = 28 + i * 36.5; on = t >= t0 + i * 0.16
            if i < 9: house_conc(img, int(x), GY, 28, 20, 12, BRICK if on else CONC)
            else: house_wood(img, int(x), GY, 28, 18, 12)
            if i < 9 and not on: dim_box = img[GY - 34:GY, int(x) - 15:int(x) + 15]; dim_box[:] = (dim_box * 0.55).astype(np.uint8)
        if mad: arrow(img, 356, GY - 70, 356, GY - 36, YEL, 3)
        c.L("QUASE 9 EM CADA 10", 960, 200, 120, YEL, t, t0, S(k, 5), box=BOX)
        c.L("TÊM PAREDE DE ALVENARIA", 960, 340, 56, WHITE, t, WT(k, "parede") - 0.2, S(k, 5), box=BOX)
        c.L("DE MADEIRA: 3,6%", 960, 220, 120, YEL, t, S(k, 5), box=BOX)
        c.L("FONTE: IBGE, PNAD CONTÍNUA 2024", 960, 890, 30, (230, 230, 230), t, S(k, 4) + 0.6, w=800)
    elif t < S(k, 8):
        base(img); dim(img, 0.3)
        c.L("MOTIVO 2", 960, 300, 190, YEL, t, S(k, 6)); c.L("VIRA QUALQUER FORMA", 960, 480, 76, WHITE, t, WT(k, "vira"))
    elif t < S(k, 10):
        base(img)
        ws = [WT(k, "viga"), WT(k, "laje"), WT(k, "arco"), WT(k, "curva")]
        fills = [seg(t, w, w + 0.6) for w in ws]
        fo = 1 - seg(t, WT(k, "copia") - 0.4, WT(k, "copia") + 0.3)
        forms4(img, t, fills, fo)
        for i, lab in enumerate(("VIGA", "LAJE", "ARCO", "CURVA")): c.L(lab, (56, 146, 236, 328)[i] * 5, 420, 60, YEL if i % 2 == 0 else WHITE, t, ws[i])
        c.L("O QUE COUBER NA FÔRMA, ELA COPIA", 960, 170, 64, WHITE, t, S(k, 9), box=BOX)
    else:
        base(img, sunset=0.6); hills(img, GY)
        rect(img, 236, GY - 104, 262, GY, (30, 34, 50)); bloquinho(img, 120, GY, pose="point", scale=2)
        c.L("?", 1245, 170, 140, YEL, t, WT(k, "brasileiro"))
        c.L("UM BRASILEIRO FOI MAIS LONGE", 540, 150, 44, WHITE, t, WT(k, "brasileiro"), box=BOX)
        c.L("QUE QUALQUER UM NO MUNDO", 540, 240, 44, YEL, t, WT(k, "qualquer"), box=BOX)


# ---------- c4 · A Noite ----------
def rio(img, night=0.0, extra=0):
    base(img, night=night, sunset=0.25 * (1 - night)); hills(img, GY)
    img[GY - 4:GY, 0:120] = SEA[GY - 4:GY, 0:120]
    for x, f in ((140, 3), (166, 2), (300, 3), (326, 4)): building(img, x, GY, f, 20, 6, WHITEW)
    r = random.Random(8)
    for i in range(extra):
        building(img, [130, 162, 296, 330, 108, 352, 70][i % 7], GY, r.randint(7, 13), 20, 6)


def sc_c4(img, c, t):
    k = "c4"; c.hud = 2
    night = 0.65 * seg(t, S(k, 6), S(k, 7) + 0.5)
    fl = lerp(0, 21, seg(t, S(k, 2), S(k, 3) + 2.4)) if t >= S(k, 2) else 0
    rio(img, night, int(lerp(0, 7, seg(t, S(k, 5), S(k, 5) + 1.8))) if t >= S(k, 5) else 0)
    if S(k, 1) <= t < S(k, 2) + 0.6:
        steel_tower(img, 60, GY, int(lerp(1, 20, seg(t, S(k, 1), S(k, 1) + 1.4))), 26, 5)
        c.L("ARRANHA-CÉU ERA DE AÇO", 380, 170, 46, WHITE, t, S(k, 1), S(k, 2), box=BOX, w=800)
    if fl >= 1:
        building(img, 222, GY, fl, 44, 5)
        top = GY - int(fl) * 5
        img[top:GY, 252:253] = WHITE
        for y in range(GY, top, -10): img[y:y + 1, 252:258] = WHITE
        if t < S(k, 4): c.L(f"{int(int(fl) / 21 * 103)} m", 1400, max(120, top * 5), 70, YEL, t, S(k, 2) + 0.4, anchor="lm")
    if t < S(k, 1):
        c.L("RIO DE JANEIRO", 960, 200, 90, WHITE, t, 0.1, box=BOX); c.L("1929", 960, 400, 240, YEL, t, WT(k, "mil") - 0.2)
    c.L("EDIFÍCIO A NOITE", 560, 300, 64, YEL, t, WT(k, "edifício") - 0.3, S(k, 4), box=BOX)
    c.L("PROJETO: EMÍLIO BAUMGART", 560, 400, 40, WHITE, t, WT(k, "emílio") - 0.3, S(k, 4), box=BOX, w=800)
    c.L("100% CONCRETO ARMADO", 560, 490, 44, WHITE, t, WT(k, "inteiro") - 0.2, S(k, 4), box=BOX, w=800)
    if S(k, 4) <= t < S(k, 6):
        c.L("Nº 1 DO MUNDO", 620, 260, 120, YEL, t, S(k, 4), S(k, 5), box=BOX)
        c.L("EM CONCRETO ARMADO · 1929", 620, 390, 46, WHITE, t, S(k, 4) + 0.5, S(k, 5), box=BOX, w=800)
        c.L("O BRASIL VIROU ESCOLA DE CONCRETO", 960, 150, 60, WHITE, t, S(k, 5), box=BOX)
        if t < S(k, 4) + 0.35: c.flash = "red" if False else None
    if t >= S(k, 6):
        c.hudshake = True
        c.L("FALTA O MOTIVO 3", 960, 200, 80, WHITE, t, S(k, 6), S(k, 7), box=BOX)
        c.L("O DO PIOR DIA", 960, 420, 180, RED, t, S(k, 7))
        if t >= S(k, 7): c.flash = "red"; c.shake = 1 if t < S(k, 7) + 0.5 else 0


# ---------- c5 · fogo ----------
def sc_c5(img, c, t):
    k = "c5"; c.hud = 3 if t >= 0.5 else 2; c.hudshake = t < 0.5
    if t < S(k, 4):
        base(img, night=0.6, sunset=0.4)
        fh = lerp(0, 30, seg(t, 0, 1.6))
        wb = seg(t, S(k, 1), S(k, 1) + 2.0)
        if wb < 1:
            col = tuple(int(a * (1 - wb) + b * wb) for a, b in zip(WOOD, (20, 18, 18)))
            frame_wood(img, 80, GY, 64, max(4, int(44 * (1 - 0.85 * wb))), int(22 * (1 - wb)), 1.0, col)
        hot = seg(t, S(k, 2), WT(k, "seiscentos") + 0.5); sag = 14 * seg(t, WT(k, "metade") - 0.5, WT(k, "metade") + 1.2)
        frame_steel(img, 192, GY, 64, 46, sag, hot); frame_conc(img, 304, GY, 64, 46)
        fire(img, 30, 354, GY, t, fh); fire(img, 44, 118, GY, t + 3, fh * (1 + wb))
        c.L("MOTIVO 3: FOGO", 960, 150, 120, YEL, t, 0.5, S(k, 2), box=BOX)
        c.L("MADEIRA FINA", 400, 400, 46, WHITE, t, 0.2, S(k, 2)); c.L("AÇO", 960, 400, 46, WHITE, t, 0.4); c.L("CONCRETO", 1520, 400, 46, WHITE, t, 0.6)
        c.L("VIRA COMBUSTÍVEL", 400, 300, 50, RED, t, WT(k, "combustível") - 0.3, S(k, 2), box=BOX)
        if t >= S(k, 2):
            temp = int(lerp(20, 600, seg(t, S(k, 2), WT(k, "seiscentos") + 0.5)) / 10) * 10
            c.L(f"{temp} °C", 960, 150, 130, YEL if temp >= 600 else WHITE, t, S(k, 2), S(k, 3), box=BOX)
            f = int(lerp(100, 50, seg(t, WT(k, "metade") - 0.5, WT(k, "metade") + 1.0)))
            c.L(f"FORÇA: {f}%", 960, 290, 70, RED, t, WT(k, "perde") - 0.2, S(k, 3), box=BOX)
        if t >= S(k, 3):
            check(img, 304, GY - 66, 3)
            c.L("NÃO QUEIMA", 1500, 170, 80, GRN, t, S(k, 3), box=BOX)
            c.L("O CALOR PASSA DEVAGAR", 1500, 290, 46, WHITE, t, WT(k, "calor") - 0.2, box=BOX, w=800)
    elif t < S(k, 7):
        img[:] = (26, 22, 30)
        u = seg(t, S(k, 4), S(k, 6))
        section(img, t, heat=lerp(0.25, 0.75, u))
        fire(img, 110, 274, 190, t, 34)
        c.L("VIGA EM CORTE", 300, 240, 44, WHITE, t, S(k, 4), box=BOX)
        if t >= WT(k, "aço"):
            arrow(img, 100, 110, 142, 130, YEL, 2); c.L("AÇO LÁ DENTRO", 300, 500, 54, YEL, t, WT(k, "aço"), box=BOX)
        tc = WT(k, "capa") - 0.3
        if t >= tc:
            for x in range(134, 252, 6): img[136:137, x:x + 3] = YEL
            arrow(img, 268, 143, 268, 137, YEL, 2); arrow(img, 268, 143, 268, 150, YEL, 2)
            c.L("POUCOS CENTÍMETROS", 1620, 610, 44, WHITE, t, WT(k, "poucos") - 0.2, box=BOX, w=800)
        c.L("COBRIMENTO", 960, 110, 130, YEL, t, S(k, 6) - 0.1, box=BOX)
        c.cam = (192, lerp(108, 120, u), lerp(1.0, 1.25, u))
    elif t < S(k, 9):
        base(img, night=0.6, sunset=0.4)
        building(img, 250, GY, 9, 70, 8); fire(img, 216, 284, GY, t, 16); fire(img, 222, 250, GY - 16, t + 2, 9); c.cam = (236, 116, 1.25)
        t1 = WT(k, "uma", 1); t2 = WT(k, "duas"); t3 = WT(k, "mais")
        lab = "OU MAIS" if t >= t3 else ("2 HORAS" if t >= t2 else ("1 HORA" if t >= t1 else None))
        c.clock(t, 440, 330, 120, 26, S(k, 7), 1e9, lab)
        c.L("BEM PROJETADA", 440, 130, 50, WHITE, t, S(k, 7) + 0.4, box=BOX)
        if t >= S(k, 8):
            for i in range(7):
                x = 286 + int((t - S(k, 8)) * 26) - i * 12
                if 286 <= x < LW - 3: mini(img, x, GY, (90, 150, 230) if i % 2 else (230, 120, 160), (80, 60, 40), int(t * 9 + i))
            c.L("TEMPO PRAS PESSOAS SAÍREM", 1330, 150, 54, GRN, t, S(k, 8), box=BOX, w=800)
    elif t < S(k, 12):
        base(img, night=0.6, sunset=0.4); fire(img, 0, LW, GY, t, 24)
        ch = lerp(0, 12, seg(t, WT(k, "queima"), S(k, 12)))
        log(img, 192, 92, 50, ch)
        c.L("PRA SER JUSTO:", 800, 100, 54, WHITE, t, S(k, 9), S(k, 10) + 0.2, box=BOX)
        c.L("MADEIRA GROSSA TAMBÉM RESISTE", 800, 100, 52, YEL, t, S(k, 10) + 0.2, box=BOX)
        c.L("< 1 mm POR MINUTO", 380, 400, 60, WHITE, t, WT(k, "menos") - 0.2, box=BOX)
        if t >= WT(k, "carvão"):
            arrow(img, 286, 70, 242, 82, WHITE, 2); c.L("CARVÃO PROTEGE", 1600, 300, 50, WHITE, t, WT(k, "carvão"), box=BOX)
        if t >= WT(k, "miolo") - 0.3:
            c.L("MIOLO INTEIRO", 960, 460, 50, GRN, t, WT(k, "miolo") - 0.3, box=BOX)
    else:
        base(img, night=0.6, sunset=0.4); fire(img, 0, LW, GY, t, 18)
        log(img, 112, 98, 40, 9); fin = t >= S(k, 13)
        for sx in (262, 280, 298): rect(img, sx, GY - 86, sx + 4, GY, (24, 20, 20) if fin else WOOD, (10, 10, 10))
        if fin:
            line(img, [(262, GY - 86), (290, GY - 60), (302, GY - 86)], (24, 20, 20), 3)
            check(img, 112, 40, 3); cross(img, 282, 112, 5)
        c.L("O PROBLEMA NUNCA FOI A MADEIRA", 800, 100, 50, WHITE, t, S(k, 12), box=BOX)
        c.L("É A PEÇA FINA", 1190, 250, 100, YEL, t, S(k, 13), box=BOX)
        c.L("GROSSA", 560, 720, 46, WHITE, t, S(k, 12) + 0.4); c.L("FINA", 1640, 560, 46, WHITE, t, S(k, 12) + 0.6)


# ---------- c6 · na sua obra ----------
def beam_form(img, t, fill, spacer, form=1.0, rust=0.0, spall=0.0):
    x0, x1, y0, y1 = 190, 340, 50, 138
    h = int((y1 - y0) * fill)
    if h > 0: img[y1 - h:y1, x0:x1] = CONC[y1 - h:y1, x0:x1]
    by = y1 - (14 if spacer else 5); r = 5 + 2.5 * rust
    col = tuple(int(a * (1 - rust) + b * rust) for a, b in zip((60, 70, 90), (176, 84, 30)))
    if spall > 0:
        yy = y1 - 12; img[yy:y1, x0 + 22:x1 - 22] = (img[yy:y1, x0 + 22:x1 - 22] * 0.35 + np.array((120, 70, 40)) * 0.65).astype(np.uint8)
        poly(img, [(x0 + 40, y1 + 6 + 60 * spall), (x0 + 90, y1 + 2 + 60 * spall), (x0 + 70, y1 + 16 + 60 * spall)], (140, 140, 138), (60, 60, 60))
    for bx in (x0 + 24, x0 + 62, x1 - 62, x1 - 24):
        if spacer: rect(img, bx - 4, by + 5, bx + 4, y1, (245, 200, 40), (120, 90, 10))
        ellipse(img, (bx - r, by - r, bx + r, by + r), col, (20, 20, 24))
    if rust > 0.5:
        for bx in (x0 + 24, x0 + 62, x1 - 62): line(img, [(bx + 4, by - 6), (bx + 12, by - 18), (bx + 9, by - 30)], (50, 44, 40), 1)
    if form > 0: uform(img, x0, x1, y0, y1)


def sc_c6(img, c, t):
    k = "c6"; c.hud = 3
    if t < S(k, 1):
        img[:] = (26, 22, 30); section(img, t, heat=0.4)
        for x in range(134, 252, 6): img[136:137, x:x + 3] = YEL
        u = seg(t, 0, S(k, 1)); c.cam = (192, lerp(108, 138, u), lerp(1.0, 2.2, u))
        c.L("UM DETALHE", 960, 200, 130, YEL, t, WT(k, "detalhe") - 0.4, box=BOX)
    elif t < S(k, 4):
        base(img)
        sp = t >= S(k, 3); ex = t >= S(k, 2)
        fill = seg(t, WT(k, "concretada") - 0.6, WT(k, "sem"))
        rust = seg(t, WT(k, "enferruja") - 0.3, WT(k, "incha") + 0.6) if sp else 0
        spall = seg(t, WT(k, "arranca"), WT(k, "arranca") + 0.9) if sp else 0
        beam_form(img, t, fill, False, 0.0 if ex else 1.0, rust, spall)
        if ex and not sp:
            for px in (200, 326): rect(img, px, 138, px + 5, GY, (150, 150, 152), (80, 80, 84))
        if sp:
            for px in (200, 326): rect(img, px, 138, px + 5, GY, (150, 150, 152), (80, 80, 84))
        bloquinho(img, 78, GY, pose="point", eyes="wide" if ex else "normal", scale=2)
        c.L("EU JÁ VI ISSO EM OBRA", 400, 150, 54, WHITE, t, WT(k, "vi") - 0.2, S(k, 2), box=BOX, w=800)
        c.L("SEM ESPAÇADOR", 1330, 150, 80, RED, t, WT(k, "sem"), S(k, 2), box=BOX)
        if WT(k, "encostado") <= t < S(k, 2):
            arrow(img, 160, 120, 208, 134, RED, 2); c.L("FERRO ENCOSTADO NA FÔRMA", 500, 520, 40, WHITE, t, WT(k, "encostado"), S(k, 2), box=BOX, w=800)
        c.L("FERRO EXPOSTO", 1330, 150, 86, RED, t, S(k, 2), S(k, 3), box=BOX)
        if sp:
            yrs = int(lerp(0, 10, seg(t, S(k, 3), WT(k, "arranca"))))
            c.L(f"+{yrs} ANOS", 400, 150, 90, YEL, t, S(k, 3), box=BOX)
            c.L("ENFERRUJA", 1040, 150, 50, WHITE, t, WT(k, "enferruja"), box=BOX); c.L("INCHA", 1390, 150, 50, WHITE, t, WT(k, "incha"), box=BOX)
            c.L("DESPLACA", 1690, 150, 50, RED, t, WT(k, "arranca"), box=BOX)
            if WT(k, "arranca") <= t < WT(k, "arranca") + 0.5: c.shake = 1
            dust(img, t, WT(k, "arranca"), 260, 150, 24, 6)
    elif t < S(k, 5):
        base(img); beam_form(img, t, seg(t, S(k, 4) + 1.2, S(k, 4) + 2.6), True)
        bloquinho(img, 78, GY, pose="thumb", scale=2)
        if t >= WT(k, "espaçador"): arrow(img, 160, 150, 206, 136, YEL, 2); check(img, 150, 76, 4)
        c.L("ESPAÇADOR", 1330, 140, 96, GRN, t, WT(k, "espaçador") - 0.2, box=BOX)
        c.L("CONFIRA ANTES DE CONCRETAR", 560, 150, 46, WHITE, t, WT(k, "confira") - 0.2, box=BOX, w=800)
    else:
        base(img, sunset=0.7); factory(img, 250, GY, t)
        c.L("O CUSTO DA PEDRA LÍQUIDA", 620, 160, 56, WHITE, t, S(k, 5), box=BOX)
        c.L("8%", 560, 380, 260, YEL, t, WT(k, "oito") - 0.2)
        c.L("DO CO2 DO MUNDO VEM DO CIMENTO", 560, 560, 40, WHITE, t, WT(k, "gás") - 0.3, box=BOX, w=800)
        c.L("FONTE: CHATHAM HOUSE", 560, 650, 28, (230, 230, 230), t, WT(k, "gás"), w=800)


# ---------- c7 · fechamento ----------
def sc_c7(img, c, t):
    k = "c7"; c.hud = 3 if t < S(k, 4) else None
    if t < S(k, 4):
        split(img, t, houses=True)
        if t >= S(k, 2):
            for i in range(4): tree(img, 14 + i * 14, GY, 1.2 + (i % 2) * 0.4)
            for i in range(3): tree(img, 144 + i * 14, GY, 1.1 + (i % 2) * 0.3)
        if t >= S(k, 3):
            bags(img, 212, GY, 3); pile(img, 240, GY, 12, 10, SANDP); pile(img, 346, GY, 14, 12, GRAV)
        check(img, 96, 72, 3); check(img, 288, 66, 3)
        c.L("NINGUÉM TÁ ERRADO", 960, 150, 90, YEL, t, 0.1, S(k, 1), box=BOX)
        c.L("CADA PAÍS USOU O QUE TINHA SOBRANDO", 960, 150, 54, WHITE, t, S(k, 1), box=BOX)
        c.L("FLORESTA + PRESSA", 480, 860, 50, YEL, t, WT(k, "floresta") - 0.2, box=BOX)
        c.L("PEDRA + AREIA + TRADIÇÃO", 1440, 860, 44, YEL, t, WT(k, "pedra") - 0.2, box=BOX, w=800)
    elif t < S(k, 5):
        base(img, sunset=0.35); house_wood(img, 220, GY, 90, 46, 30)
        bloquinho(img, 96, GY, vest=(70, 130, 220), helmet=(100, 70, 44), scale=2); bloquinho(img, 330, GY, pose="point", flip=True)
        for i in range(5):
            ph = (t * 0.5 + i / 5) % 1; heart(img, int(110 + 20 * math.sin(i * 2 + t)), int(70 - 46 * ph))
        c.L("MANDA PRA QUEM QUERIA", 960, 130, 72, WHITE, t, S(k, 4), box=BOX); c.L("CASA DE MADEIRA", 960, 240, 90, YEL, t, WT(k, "casa") - 0.3, box=BOX)
    else:
        base(img, sunset=0.35); img[:, 150:] = (img[:, 150:] * 0.22).astype(np.uint8)
        bloquinho(img, 74, GY, pose="thumb", scale=3); c.cap = t < E(k, 5) + 0.3
        c.L("INSCREVA-SE", 370, 150, 86, YEL, t, WT(k, "inscreve") - 0.2, box=BOX)
        c.L("ASSISTA TAMBÉM", 1340, 120, 56, WHITE, t, E(k, 5) + 0.3)


SCENES = {k: globals()["sc_" + k] for k in CH}
