import sys, os
sys.path.insert(0, '/home/claude/serie')
from eps import *

TITLE = 'POR QUE CONCRETO ARMADO?'; SUB = '3 MOTIVOS EM 15 SEGUNDOS'
THUMB = 'CASA DERRAMADA'
KEYS_Y = ['DERRAMA', 'PEDRA', 'LÍQUIDA', 'FORMA', 'CONCRETO', 'APERTO', 'AÇO', 'PUXÃO', 'AREIA', 'BRITA', 'PEDREIRO', 'ESQUINA', '1', '2', '3']
TAIL = 0.35; GAPL = 0.10; MUSVOL = 0.12
GREY = (176, 176, 184); WOOD = (175, 118, 62); STEEL = (240, 125, 40)
SAND = (236, 206, 132); STONE = (150, 150, 160)
HX, HW, HH, HR = 170, 460, 360, 150   # casa do gancho

def timeline():
    lines = EPS[1]['lines']; t = 0.05; S = []; E = []; items = []
    for i in range(len(lines)):
        k = KEYS[(1, i)]; d = CL[k]['dur']
        S.append(t); E.append(t + d); items.append((k, t)); t += d + GAPL
    total = E[-1] + 0.05 + TAIL
    return S, E, items, total

def wt(c, li, prefix):
    k = KEYS[(1, li)]
    for w in CL[k]['words']:
        if re.sub(r'[^A-ZÀ-Ü0-9]', '', w['w'].upper()).startswith(prefix): return c.S[li] + w['s']
    return c.S[li] + .5

def setup(style, dur):
    S, E, items, total = timeline()
    nf = int((total + TH / FPS) * FPS) + 1
    envs = {k: np.zeros(nf) for k in ['N', 'CID']}
    for li, (k, t0) in enumerate(items):
        sp = k.split('_')[0]
        e = envelope(f'/home/claude/serie/clips/{k}.wav', int(CL[k]['dur'] * FPS) + 2)
        f0 = int((t0 + TH / FPS) * FPS)
        for i, v in enumerate(e):
            if f0 + i < nf: envs[sp][f0 + i] = v
    for k in envs:
        mx = np.percentile(envs[k][envs[k] > 0], 90) if (envs[k] > 0).any() else 1
        envs[k] = np.clip(envs[k] / (mx + 1e-9), 0, 1)
    words = []
    for li, (k, t0) in enumerate(items):
        for w in CL[k]['words']:
            words.append(dict(w=w['w'], s=t0 + w['s'], e=t0 + w['e']))
    c = Ctx(); c.S, c.E, c.total, c.nf, c.items = S, E, total, nf, items
    c.blocks = build_blocks(words); c.envs = envs; c.tarja = (style, dur)
    c.derr = wt(c, 0, 'DERRAMA')
    c.qual = wt(c, 1, 'QUALQUER')
    c.aper = wt(c, 2, 'APERTO'); c.aco = wt(c, 2, 'AÇO') - .1; c.pux = wt(c, 2, 'PUXÃO')
    c.areia = wt(c, 3, 'AREIA'); c.brita = wt(c, 3, 'BRITA'); c.ped = wt(c, 3, 'PEDREIRO'); c.ctat = wt(c, 3, 'TEM') - .05
    ev = [(0.0, 'gulp'), (.55, 'gulp'), (1.1, 'gulp'), (1.7, 'gulp'), (c.derr, 'thud'),
          (0.02, {'A': 'whoosh', 'B': 'blip', 'C': 'thud', 'D': 'whoosh', 'E': 'thud', 'F': 'stamp', 'G': 'vhs'}[style])]
    for i in range(1, len(S)): ev += [(S[i] - .18, 'whoosh'), (S[i] + .04, 'pop')]
    ev += [(S[1] + .15, 'gulp'), (S[1] + .7, 'gulp'), (S[1] + 1.2, 'gulp'), (c.qual, 'blip')]
    ev += [(S[2] + .24, 'thud'), (c.aper + .15, 'crack'), (c.aco - .5, 'riser'), (c.aco + .1, 'pop'), (c.pux, 'blip')]
    ev += [(c.areia, 'blip'), (c.brita, 'blip'), (c.ped, 'blip'), (c.ctat + .05, 'pop')]
    ev += [(total - TAIL - .1, 'whoosh'), (total - TAIL + .02, 'thud'), (total - TAIL + .03, 'gulp')]
    c.ev = ev
    return c

def current(c, t):
    if t >= c.total - TAIL: return 'tail'
    li = 0
    for i in range(len(c.S)):
        if t >= c.S[i] - .12: li = i
    return li

# ---------------- helpers ----------------
def fill_shape(img, pts, level, col=GREY):
    ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    m = Image.new('L', (W, H), 0); g = ImageDraw.Draw(m)
    g.polygon([(float(x), float(y)) for x, y in pts], fill=255)
    cut = y1 - clamp(level) * (y1 - y0)
    g.rectangle([0, 0, W, cut], fill=0)
    img.paste(col + (255,), (0, 0), m)
    return cut

def form_outline(d, pts, w=10):
    line(d, pts + [pts[0]], OUT, w + 10); line(d, pts + [pts[0]], WOOD, w)

def stream(d, x, y0, y1, t, w=46):
    if y1 - y0 < 8: return
    ww = w + 8 * math.sin(t * 22)
    rect(d, x - ww / 2, y0, x + ww / 2, y1, GREY, 5)
    r = random.Random(int(t * 15))
    for i in range(5):
        ell(d, x + r.uniform(-70, 70), y1 - r.uniform(0, 45), 11, 9, GREY, 4)

def bg(d, t):
    sky(d, False, 0, GY); cloud(d, 210 + 20 * math.sin(t * .3), 760, .7); cloud(d, 860, 830, .6); ground(d, GY)

def house_pts():
    x, w, h, r = HX, HW, HH, HR
    return [(x, GY), (x + w, GY), (x + w, GY - h), (x + w * 1.08, GY - h), (x + w / 2, GY - h - r), (x - w * .08, GY - h), (x, GY - h)]

def badge(d, n, t, t0):
    if t < t0: return
    k = eout((t - t0) / .18); s = .5 + .5 * k + .15 * math.sin(clamp((t - t0) / .3) * math.pi) * (t - t0 < .3)
    ell(d, 150, 560, 96 * s, 96 * s, YEL, 8)
    text_c(d, 150, 556, str(n), F(900, int(130 * s)), OUT, 0)
    if t - t0 > .12: label(d, 392, 560, 'DE 3 MOTIVOS', 42, WHITE)

def hook_scene(d, img, th, c=None, blq=True, mouth=0.0):
    bg(d, th)
    pts = house_pts(); top = GY - HH - HR
    level = clamp(.14 + th / 2.5)
    cut = fill_shape(img, pts, level)
    if level < 1: form_outline(d, pts)
    else: line(d, pts + [pts[0]], OUT, 9)
    # porta e janelas (detalhes da fôrma)
    x, w, h = HX, HW, HH
    rect(d, x + w * .42, GY - h * .42, x + w * .58, GY, (140, 85, 50), 6)
    for fx in (.12, .68):
        rect(d, x + w * fx, GY - h * .8, x + w * (fx + .2), GY - h * .55, (130, 200, 240), 6)
    # bica do caminhão
    poly(d, [(1080, 455), (1080, 530), (440, 640), (405, 610), (425, 585)], (205, 205, 212), 7)
    poly(d, [(1080, 478), (1080, 508), (470, 610), (455, 598)], GREY, 0)
    if level < 1: stream(d, 400, 618, max(cut, top + 12), th)
    else:
        for i in range(3): ell(d, 400, 640 + ((th * 300 + i * 40) % 110), 9, 12, GREY, 4)
    if blq:
        char(d, 'BLQ', 800, FY, 1.0, eyes='wide', arm='point', arm2='up' if th > .2 else 'down', flip=True, mouth=mouth)

def sc_forms(d, img, t, c):
    S, E = c.S, c.E
    bg(d, t)
    a = S[1]; span = E[1] - S[1]
    pil = [(150, GY), (300, GY), (300, 770), (150, 770)]
    arc = [(380, GY), (380, 920)] + [(540 + 160 * math.cos(math.radians(q)), 920 + 160 * math.sin(math.radians(q))) for q in range(180, 361, 12)] + \
          [(700, GY), (615, GY), (615, 930)] + [(540 + 75 * math.cos(math.radians(q)), 930 + 75 * math.sin(math.radians(q))) for q in range(360, 179, -12)] + [(465, GY)]
    esc = [(770, GY), (1010, GY), (1010, 820), (950, 820), (950, 905), (890, 905), (890, 990), (830, 990), (830, 1075), (770, 1075)]
    for i, (pts, xs) in enumerate([(pil, 225), (arc, 540), (esc, 980)]):
        p = phase(t, a + .1 + i * span * .26, a + .1 + i * span * .26 + span * .36)
        ys = [q[1] for q in pts]
        cut = fill_shape(img, pts, p)
        form_outline(d, pts, 8)
        if 0 < p < 1: stream(d, xs, 660, cut, t, 34)
    if t >= c.qual:
        k = eout((t - c.qual) / .2)
        label(d, 600, 690, 'QUALQUER FORMA', int(40 + 22 * k), YEL)
    badge(d, 1, t, S[1] + .04)

def sc_beam(d, img, t, c):
    S, E = c.S, c.E
    bg(d, t)
    tl = t - S[2]
    drop = eout(clamp(tl / .25)); load = drop
    sag = 16 * load
    y, h = 780, 140
    pillar(d, 200, y + h - 5, GY, 96); pillar(d, 880, y + h - 5, GY, 96)
    steel = t >= c.aco
    ck = 0 if steel else .75 * phase(t, c.aper - .1, c.aco)
    beam(d, 120, 960, y, h, sag, col=GREY, cracks=ck)
    # peso
    wy = lerp(-260, y + sag - 150, drop)
    rect(d, 440, wy, 640, wy + 150, (74, 74, 86), 7, r=14)
    text_c(d, 540, wy + 75, 'PESO', F(900, 54), WHITE, 0)
    # aperto em cima (azul)
    if tl > .3:
        ka = eout((tl - .3) / .25); yy = y + 42
        arrow(d, 190, yy + 6, 190 + 185 * ka, yy + 12, BLUE, 26, 52)
        arrow(d, 890, yy + 6, 890 - 185 * ka, yy + 12, BLUE, 26, 52)
    if t >= c.aper - .25:
        k = eout((t - c.aper + .25) / .2)
        label(d, 540, 1052, 'CONCRETO = APERTO', int(34 + 16 * k), LBLUE)
    # aço embaixo (laranja) + puxão (vermelho)
    if steel:
        kp = clamp((t - c.aco) / .35)
        pts = [(150, y + h - 70)] + [(lerp(150, 930, u / 30), y + h - 30 + sag * math.sin(math.pi * u / 30)) for u in range(31)] + [(930, y + h - 70)]
        m = max(2, int(len(pts) * kp))
        line(d, pts[:m], OUT, 24); line(d, pts[:m], STEEL, 13)
        if t >= c.pux - .15:
            kb = eout((t - c.pux + .15) / .22); yb = y + h + sag + 52
            arrow(d, 500, yb, 500 - 230 * kb, yb, RED, 26, 52)
            arrow(d, 580, yb, 580 + 230 * kb, yb, RED, 26, 52)
        k = eout((t - c.aco) / .2)
        label(d, 540, 1126, 'AÇO = PUXÃO', int(34 + 16 * k), (255, 150, 60))
    badge(d, 2, t, S[2] + .04)

def pile(d, cx, w, hgt, col, k, stones=False):
    if k <= 0: return
    hh = hgt * k
    poly(d, [(cx - w / 2, GY + 6), (cx - w * .14, GY - hh), (cx + w * .14, GY - hh), (cx + w / 2, GY + 6)], col, 7)
    if stones:
        r = random.Random(5)
        for i in range(9):
            u = r.uniform(-.32, .32); v = r.uniform(.1, .75)
            ell(d, cx + u * w * (1 - v * .7), GY - hh * v, 15, 11, (120, 120, 130), 4)

def trowel(d, cx, k):
    if k <= 0: return
    s = k; by = GY - 20
    pts = [(cx - 62 * s, by - 150 * s), (cx + 10 * s, by - 215 * s), (cx + 62 * s, by - 120 * s), (cx - 5 * s, by - 62 * s)]
    poly(d, pts, (205, 205, 212), 7)
    line(d, [(cx - 5 * s, by - 62 * s), (cx + 22 * s, by - 34 * s)], OUT, int(16 * s) + 2)
    line(d, [(cx + 14 * s, by - 44 * s), (cx + 58 * s, by + 4 * s)], OUT, int(34 * s) + 2); line(d, [(cx + 16 * s, by - 42 * s), (cx + 56 * s, by + 2 * s)], WOOD, int(22 * s) + 1)

def sc_cida(d, img, t, c):
    S, E = c.S, c.E
    bg(d, t)
    # esquina: calçada
    rect(d, 430, GY - 14, 1100, GY + 26, (205, 205, 210), 6)
    ka = eout((t - c.areia) / .2) if t >= c.areia else 0
    kb = eout((t - c.brita) / .2) if t >= c.brita else 0
    kp = eout((t - c.ped) / .2) if t >= c.ped else 0
    pile(d, 540, 230, 235, SAND, ka)
    pile(d, 762, 220, 200, STONE, kb, True)
    trowel(d, 895, kp * 1.3)
    if ka > .5: label(d, 540, GY - 300, 'AREIA', 44, WHITE)
    if kb > .5: label(d, 762, GY - 265, 'BRITA', 44, WHITE)
    if kp > .5: label(d, 850, GY - 370, 'PEDREIRO', 44, WHITE)
    char(d, 'CID', 235, FY + 20, .92, mouth=c.m('CID'), eyes='normal' if t < c.ctat else 'wink', arm='point', arm2='down')
    badge(d, 3, t, S[3] + .04)

# ---------------- shots ----------------
def shot(li, t, c, d, img):
    S, E, m = c.S, c.E, c.m
    if li == 'tail':
        th = t - (c.total - TAIL)
        hook_scene(d, img, th, c, mouth=0)
        return (1.16, 560, 1010, 10 * (th < .2))
    p = phase(t, S[li], E[li])
    if li == 0:
        hook_scene(d, img, t, c, mouth=m('N'))
        z = lerp(1.16, 1.0, eout(phase(t, .5, 1.5)))
        sh = 9 * (0 < t - c.derr < .25)
        return (z, 560, 1010, sh)
    if li == 1:
        sc_forms(d, img, t, c); return (1.0 + .05 * p, 560, 960, 0)
    if li == 2:
        sc_beam(d, img, t, c)
        sh = 10 * (.22 < t - S[2] < .45) + 6 * (0 < t - c.aco < .18)
        return (1.0 + .06 * p, 540, 960, sh)
    if li == 3:
        sc_cida(d, img, t, c)
        return (lerp(1.06, 1.0, eout(p * 1.5)), 500, 990, 0)

def frame(c, t, overlays=True, blq=True):
    img = Image.new('RGBA', (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(img)
    li = current(c, t)
    fi = int((t + TH / FPS) * FPS)
    c.m = lambda who: float(c.envs[who][fi]) if fi < c.nf else 0
    if not blq:
        hook_scene(d, img, t, c, blq=False); z, cx, cy, sh = 1.0, W / 2, H / 2, 0
    else:
        z, cx, cy, sh = shot(li, t, c, d, img)
    if sh:
        r = random.Random(int(t * 60)); cx += r.uniform(-sh, sh) / z * 2; cy += r.uniform(-sh, sh) / z * 2
    if abs(z - 1) > .005 or abs(cx - W / 2) > 1 or abs(cy - H / 2) > 1:
        z = max(z, 1.0); cw, chh = W / z, H / z
        x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - chh / 2, 0, H - chh)
        img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img)
    for i in range(1, len(c.S)):
        if 0 <= t - c.S[i] + .12 < .06: d.rectangle([0, 0, W, H], fill=(255, 255, 255))
    if 0 <= t - (c.total - TAIL) < .04: d.rectangle([0, 0, W, H], fill=(255, 255, 255))
    if not overlays: return img.convert('RGB')
    if t < c.total - TAIL: draw_caption(d, c.blocks, t, KEYS_Y, [])
    if t >= c.ctat:
        k = eout((t - c.ctat) / .2); s = .7 + .3 * k
        text_c(d, W / 2, 322, 'MANDA', F(900, int(104 * s)), YEL, 10)
        who = 'PRA QUEM TÁ CONSTRUINDO'; sz = 66
        while d.textlength(who, font=F(900, sz)) > 980: sz -= 2
        text_c(d, W / 2, 422, who, F(900, int(sz * s)), WHITE, 9)
    tarja(img, d, t, c.tarja[0], c.tarja[1], TITLE, SUB)
    return img.convert('RGB')

def capa(c):
    base = frame(c, 1.25, overlays=False, blq=False).convert('RGBA')
    base = base.crop((0, 250, 900, 1850)).resize((W, H), Image.BILINEAR)
    base = ImageEnhance.Brightness(base).enhance(.82)
    vig = Image.new('L', (W, H), 0); g = ImageDraw.Draw(vig)
    g.ellipse([-300, -200, W + 300, H + 200], fill=255); vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255)); base = Image.composite(base, dark, vig)
    d = ImageDraw.Draw(base)
    char(d, 'BLQ', 830, 1640, 1.3, eyes='wide', arm='point', arm2='face', flip=True, mouth=.8)
    arrow(d, 640, 1230, 500, 1090, RED, 34, 70)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    l1, l2 = THUMB.split(); sz = 170
    while max(g.textlength(l1, font=F(900, sz)), g.textlength(l2, font=F(900, sz))) > 940: sz -= 4
    g.rectangle([-100, 760 - sz * 1.25, W + 100, 760 + sz * 1.25], fill=(10, 12, 16, 238))
    g.text((W / 2, 760 - sz * .6), l1, font=F(900, sz), fill=WHITE, stroke_width=11, stroke_fill=(0, 0, 0), anchor='mm')
    g.text((W / 2, 760 + sz * .6), l2, font=F(900, sz), fill=YEL, stroke_width=11, stroke_fill=(0, 0, 0), anchor='mm')
    L = L.rotate(4, center=(W / 2, 760), resample=Image.BICUBIC); base.alpha_composite(L)
    return base.convert('RGB')

def sheet(c, ts, out):
    ims = [capa(c)] + [frame(c, t) for t in ts]
    cols = 6; rows = math.ceil(len(ims) / cols); tw, th = 270, 480
    Sh = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for i, im in enumerate(ims):
        Sh.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        ImageDraw.Draw(Sh).text(((i % cols) * tw + 5, (i // cols) * th + 5), f'{ts[i-1]:.1f}' if i else 'capa', fill=(255, 0, 0), font=F(800, 20))
    Sh.save(out)

def mix_audio(c, music, sfxp, outwav):
    inputs = []; filt = []; total = c.total
    for j, (k, t) in enumerate(c.items):
        inputs += ['-i', f'/home/claude/serie/clips/{k}.wav']
        ms = int((t + TH / FPS) * 1000); filt.append(f'[{j}:a]adelay={ms}|{ms}[v{j}]')
    nv = len(c.items)
    filt.append(''.join(f'[v{j}]' for j in range(nv)) + f'amix=inputs={nv}:normalize=0:duration=longest[voice]')
    inputs += ['-ss', '17', '-i', music]
    filt.append(f'[{nv}:a]atrim=0:{total + TH / FPS},asetpts=PTS-STARTPTS,volume={MUSVOL},afade=t=in:d=0.2,afade=t=out:st={total - 1.0}:d=1.0[mus]')
    inputs += ['-i', sfxp]
    filt.append(f'[{nv + 1}:a]volume=0.9[sfx]')
    filt.append(f'[voice][mus][sfx]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{total + TH / FPS}[out]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-t', str(total + TH / FPS), '-ar', '44100', '-ac', '2', outwav], check=True)

def render_all(style, dur, music, out, capa_out):
    c = setup(style, dur)
    sfxp = '/home/claude/serie/out/sfx.wav'; aud = '/home/claude/serie/out/aud.wav'
    write_sfx(c.ev, c.total, sfxp); mix_audio(c, music, sfxp, aud)
    cp = capa(c); cp.save(capa_out)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', aud, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-t', str(c.nf / FPS), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in range(c.nf):
        im = cp if f < TH else frame(c, (f - TH) / FPS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    return c

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sheet':
        c = setup('D', 1.5)
        S, E = c.S, c.E
        print('total', round(c.total + TH / FPS, 2), 'S', [round(x, 2) for x in S], 'E', [round(x, 2) for x in E])
        ts = [0.05, 0.5, 1.0, 1.7, c.derr + .3, E[0] - .05, S[1] + .5, S[1] + 1.3, c.qual + .4, E[1] - .05, S[2] + .5, c.aper + .2, c.aco + .3, c.pux + .4,
              S[3] + .4, c.areia + .3, c.brita + .3, c.ped + .35, c.ctat + .4, E[3] - .05, c.total - TAIL + .1, c.total - .03]
        sheet(c, ts, '/home/claude/serie/out/sheet.png')
    else:
        c = render_all('D', 1.5, sys.argv[2], sys.argv[3], sys.argv[4])
        print('ok', round(c.total + TH / FPS, 2))
