"""Tesoura metalica: mergulho continuo do galpao ate os atomos de ferro (mundo unico em mm), narrado."""
import math, random, sys, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
import cura as C
from cura import (W0, H0, OUTW, OUTH, FPS, clamp, ease, eout, lerp, tb, B, checker, ptext, tag,
                  counter, brackets, YEL, WHITE, PIX)

def mix(a, b, k):
    k = clamp(k); return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

NAVY = (14, 24, 46)
UM = 1e-3; NM = 1e-6
NB = 59
VD = NB * B

# ---------------- mundo (mm). P = (0,0) dentro do banzo inferior ----------------
PAN = 2000.0
XL = -380.0 - 4 * PAN; XR = XL + 10 * PAN; XM = (XL + XR) / 2
H_SUP, H_MID = 1200.0, 2000.0
GROUND = 6000.0
def htop(x): return H_SUP + (H_MID - H_SUP) * (1 - abs(x - XM) / (XR - XM))
NODES = [XL + PAN * i for i in range(11)]
WB, WW = 120.0, 70.0
MEMB = [('bi', XL, 0.0, XR, 0.0, WB), ('bs', XL, -H_SUP, XM, -H_MID, WB), ('bs', XM, -H_MID, XR, -H_SUP, WB)]
for x in NODES: MEMB.append(('mo', x, 0.0, x, -htop(x), WW))
DIAGS = []
for i in range(10):
    xa, xb = NODES[i], NODES[i + 1]
    if xb <= XM + 1: dg = ('di', xa, -htop(xa), xb, 0.0, WW)
    else: dg = ('di', xb, -htop(xb), xa, 0.0, WW)
    MEMB.append(dg); DIAGS.append(dg)
PL_B = [(-210, 75), (210, 75), (210, -150), (110, -330), (-110, -330), (-210, -150)]
PL_T = [(-210, -85), (210, -85), (210, 150), (110, 330), (-110, 330), (-210, 150)]
BO_B = [(-150, 0), (-60, 0), (60, 0), (150, 0), (0, -150), (0, -250), (-95, -190), (95, -190)]
BO_T = [(-150, 0), (-60, 0), (60, 0), (150, 0), (0, 150), (0, 250), (-95, 190), (95, 190)]
BOLT_R = 14.0

STEEL = ((196, 214, 236), (172, 192, 220), (70, 92, 130))
LIT = {'bs': ((244, 96, 84), (226, 72, 62), (120, 30, 30)),
       'bi': ((96, 170, 250), (70, 146, 236), (24, 60, 130)),
       'mo': ((250, 214, 84), (236, 192, 60), (130, 96, 20)),
       'di': ((120, 220, 130), (96, 198, 108), (30, 100, 50)),
       'ch': ((250, 160, 70), (236, 136, 50), (130, 70, 20))}
def colors(kind, lit):
    k = lit.get(kind, 0.0); L = LIT[kind]
    return mix(STEEL[0], L[0], k), mix(STEEL[1], L[1], k), mix(STEEL[2], L[2], k)

# aco por dentro
GC = 0.03                 # celula dos graos (30 um)
GR = 0.027                # grao especial G* (P no centro)
TONES = [(104, 176, 252), (84, 158, 244), (122, 192, 255), (72, 146, 234)]
BOUND = (24, 52, 120)
PERL = ((132, 108, 220), (100, 80, 184))
A_FE = 0.2866 * NM        # parametro de rede da ferrita (CCC)

# ---------------- hash vetorizado / celulas ----------------
M32 = np.uint64(0xffffffff)
def vh(i, j, salt):
    h = (i.astype(np.uint64) * np.uint64(0x9E3779B1)) ^ (j.astype(np.uint64) * np.uint64(0x85EBCA77)) ^ np.uint64(salt * 0x27D4EB2F)
    h &= M32
    h ^= h >> np.uint64(15); h = (h * np.uint64(0x2C1B3C6D)) & M32
    h ^= h >> np.uint64(12); h = (h * np.uint64(0x297A2D39)) & M32
    h ^= h >> np.uint64(15)
    return h.astype(np.float64) / 4294967296.0

def cells(vx0, vx1, vy0, vy1, cell, pad=1, maxn=900000):
    i0, i1 = int(math.floor(vx0 / cell)) - pad, int(math.floor(vx1 / cell)) + pad
    j0, j1 = int(math.floor(vy0 / cell)) - pad, int(math.floor(vy1 / cell)) + pad
    if i1 < i0 or j1 < j0 or (i1 - i0 + 1) * (j1 - j0 + 1) > maxn: return None
    I, J = np.meshgrid(np.arange(i0, i1 + 1, dtype=np.int64), np.arange(j0, j1 + 1, dtype=np.int64))
    return I.ravel(), J.ravel()

def prof_of(seed, n=8, lo=0.86, hi=1.08):
    r = random.Random(int(seed * 1e9))
    return [(k / n * 2 * math.pi + r.uniform(-0.18, 0.18), r.uniform(lo, hi)) for k in range(n)]

def gen_pits(I, J):
    u0, u1, u2, u3, u4 = (vh(I, J, k) for k in (11, 12, 13, 14, 15))
    R = 0.05 + 0.2 * u1
    x = (I + 0.15 + 0.7 * u2) * 1.5; y = (J + 0.15 + 0.7 * u3) * 1.5
    ok = (u0 < 0.55) & (np.hypot(x, y) > R + 0.7) & (np.abs(y) < 54)
    return x[ok], y[ok], R[ok], u4[ok]

def gen_scr(I, J):
    u0, u1, u2, u3, u4 = (vh(I, J, k) for k in (41, 42, 43, 44, 45))
    x = (I + u2) * 4.0; y = (J + u3) * 4.0; L = 1.5 + 3.5 * u1
    ok = (u0 < 0.6) & (np.abs(y) > 0.5) & (np.abs(y) < 54)
    return x[ok], y[ok], L[ok], (u4[ok] - 0.5) * 0.1

def gen_grain(I, J):
    u1, u2, u3, u4, u5 = (vh(I, J, k) for k in (21, 22, 23, 24, 25))
    R = (0.66 + 0.12 * u1) * GC
    x = (I + 0.5 + 0.3 * (u2 - 0.5)) * GC; y = (J + 0.5 + 0.3 * (u3 - 0.5)) * GC
    ok = np.hypot(x, y) > GR + R * 0.35
    return x[ok], y[ok], R[ok], u4[ok], u5[ok]

def gen_prec(I, J):
    u0, u1, u2, u3, u4 = (vh(I, J, k) for k in (31, 32, 33, 34, 35))
    R = (12 + 18 * u1) * NM
    x = (I + 0.2 + 0.6 * u2) * 4e-4; y = (J + 0.2 + 0.6 * u3) * 4e-4
    ok = (u0 < 0.5) & (np.hypot(x, y) > R + 70 * NM) & (np.hypot(x, y) < GR * 0.9)
    return x[ok], y[ok], R[ok], u4[ok]

def gen_nano(I, J):
    u0, u1, u2, u3, u4 = (vh(I, J, k) for k in (61, 62, 63, 64, 65))
    R = (1.0 + 2.0 * u1) * NM
    x = (I + 0.2 + 0.6 * u2) * 2e-5; y = (J + 0.2 + 0.6 * u3) * 2e-5
    ok = (u0 < 0.6) & (np.hypot(x, y) > R + 6 * NM) & (np.hypot(x, y) < GR * 0.9)
    return x[ok], y[ok], R[ok], u4[ok]

def gen_disl(I, J):
    u0, u1, u2, u3, u4 = (vh(I, J, k) for k in (51, 52, 53, 54, 55))
    L = (0.3 + 0.6 * u1) * UM
    x = (I + u2) * 1.2e-3; y = (J + u3) * 1.2e-3
    ok = (u0 < 0.7) & (np.hypot(x, y) > L / 2 + 1.2e-4) & (np.hypot(x, y) < GR * 0.85)
    return x[ok], y[ok], L[ok], u4[ok] * math.pi

STAR_R = random.Random(21)
STARS = [(STAR_R.uniform(0, W0), STAR_R.uniform(0, H0)) for _ in range(34)]
GSTAR_PROF = [(k / 60 * 2 * math.pi, 1.0 + 0.06 * math.sin(k / 60 * 2 * math.pi * 5 + 1) + 0.03 * math.sin(k / 60 * 2 * math.pi * 11)) for k in range(60)]

# ---------------- renderer ----------------
def render(t, s, cx, cy, lit, roofk, strain, pulse):
    img = Image.new('RGB', (W0, H0), NAVY)
    d = ImageDraw.Draw(img)
    def S(x, y): return ((x - cx) * s + W0 / 2, (y - cy) * s + H0 / 2)
    vx0, vx1 = cx - W0 / 2 / s, cx + W0 / 2 / s
    vy0, vy1 = cy - H0 / 2 / s, cy + H0 / 2 / s
    bi1, bi2, bio = colors('bi', lit)
    kg = clamp((0.021 * s - 0.75) / 3.0)             # graos resolvidos
    lp = A_FE * s
    ka = clamp((lp - 1.0) / 3.0)                     # rede de atomos resolvida
    inside = s >= 4.0
    if not inside:
        for i, (x, y) in enumerate(STARS):
            if (i + int(t * 2)) % 7: d.rectangle([x, y, x + 1, y + 1], fill=(200, 210, 230))
        draw_macro(img, d, S, s, lit, roofk, t)
    else:
        img.paste(checker(mix(bi1, BOUND, kg * 0.9), mix(bi2, BOUND, kg * 0.9), W0, H0))
    bgc = mix(bi1, BOUND, kg * 0.9) if inside else bi1

    def plot(sx, sy, cols, k):
        m = (sx >= 0) & (sx < W0) & (sy >= 0) & (sy < H0)
        if not m.any(): return
        arr = np.asarray(img).astype(np.float64)
        px = sx[m].astype(np.int64); py = sy[m].astype(np.int64)
        kk = k[m][:, None] if isinstance(k, np.ndarray) else k
        arr[py, px] = arr[py, px] * (1 - kk) + cols[m] * kk
        img.paste(Image.fromarray(arr.astype(np.uint8)))

    def poly(sxc, syc, rp, prof, fill, outline=None, dith=None):
        pts = [(sxc + rp * q * math.cos(a), syc + rp * q * math.sin(a)) for a, q in prof]
        if dith and rp > 9:
            mm = Image.new('L', (W0, H0), 0); ImageDraw.Draw(mm).polygon(pts, fill=255)
            img.paste(checker(fill, dith, W0, H0), (0, 0), mm)
            if outline: d.polygon(pts, outline=outline)
        else:
            d.polygon(pts, fill=fill, outline=outline)
        return pts

    # ---------- textura da superficie do aco (mm) ----------
    if 0.8 < s < 170:
        y0c, y1c = max(vy0, -56), min(vy1, 56)
        fo = 1 - clamp((s - 40) / 120)
        cc = cells(vx0, vx1, y0c, y1c, 1.5) if y1c > y0c else None
        if cc is not None:
            x, y, R, sd = gen_pits(*cc)
            sx = (x - cx) * s + W0 / 2; sy = (y - cy) * s + H0 / 2; rp = R * s
            col = (56, 124, 222)
            small = rp < 0.9
            if small.any():
                plot(sx[small], sy[small], np.tile(np.array(col, np.float64), (int(small.sum()), 1)),
                     np.minimum(1.0, math.pi * rp[small] ** 2) * 0.8 * fo)
            for xx, yy, r_, q in zip(sx[~small], sy[~small], rp[~small], sd[~small]):
                if xx + r_ < 0 or xx - r_ > W0 or yy + r_ < 0 or yy - r_ > H0: continue
                kk = clamp(0.5 + (r_ - 0.9) / 4) * fo
                if r_ < 2.4: d.ellipse([xx - r_, yy - r_, xx + r_, yy + r_], fill=mix(bgc, col, kk))
                else: poly(xx, yy, r_, prof_of(q, 7), mix(bgc, col, kk), mix(bgc, (30, 80, 170), kk))
        cc = cells(vx0, vx1, y0c, y1c, 4.0) if y1c > y0c else None
        if cc is not None:
            x, y, L, an = gen_scr(*cc)
            for xx, yy, ll, aa in zip(x, y, L, an):
                wpx = 0.045 * s
                if ll * s < 1.5: continue
                p0 = S(xx - ll / 2 * math.cos(aa), yy - ll / 2 * math.sin(aa)); p1 = S(xx + ll / 2 * math.cos(aa), yy + ll / 2 * math.sin(aa))
                if max(p0[0], p1[0]) < 0 or min(p0[0], p1[0]) > W0 or max(p0[1], p1[1]) < -8 or min(p0[1], p1[1]) > H0 + 8: continue
                d.line([p0, p1], fill=mix(bgc, (168, 214, 255), clamp(wpx) * 0.75 * fo), width=max(1, int(wpx)))

    # ---------- graos do aco ----------
    gstar_full = GR * s * 0.8 > 240
    if s >= 27 and not gstar_full:
        cc = cells(vx0, vx1, vy0, vy1, GC)
        if cc is not None:
            x, y, R, tn, pe = gen_grain(*cc)
            sx = (x - cx) * s + W0 / 2; sy = (y - cy) * s + H0 / 2; rp = R * s
            ti = (tn * 4).astype(np.int64) % 4
            tones = np.array(TONES, np.float64)[ti]
            isp = pe < 0.2
            tones[isp] = np.array(PERL[0], np.float64)
            tiny = rp < 1.6
            if tiny.any():
                plot(sx[tiny], sy[tiny], tones[tiny], np.clip(0.25 + (rp[tiny] - 0.6) / 1.4, 0, 0.9))
            midm = (~tiny) & (rp < 2.6)
            for xx, yy, r_, c_ in zip(sx[midm], sy[midm], rp[midm], tones[midm]):
                if -3 < xx < W0 + 3 and -3 < yy < H0 + 3:
                    d.ellipse([xx - r_, yy - r_, xx + r_, yy + r_], fill=tuple(int(v) for v in c_))
            big = (rp >= 2.6) & (sx + rp * 1.1 > 0) & (sx - rp * 1.1 < W0) & (sy + rp * 1.1 > 0) & (sy - rp * 1.1 < H0)
            for xx, yy, r_, c_, q, p_ in zip(sx[big], sy[big], rp[big], tones[big], tn[big], isp[big]):
                fill = tuple(int(v) for v in c_)
                ko = clamp((r_ - 2.6) / 5)
                pts = poly(xx, yy, r_, prof_of(q), fill, mix(fill, BOUND, ko), dith=(PERL[1] if p_ else mix(fill, (255, 255, 255), 0.07)))
                if p_ and 5e-4 * s >= 2.0:          # lamelas da perlita
                    mm = Image.new('L', (W0, H0), 0); ImageDraw.Draw(mm).polygon(pts, fill=255)
                    st = Image.new('RGB', (W0, H0), PERL[1]); ds = ImageDraw.Draw(st)
                    ang = q * math.pi; step = 5e-4 * s
                    ux, uy = math.cos(ang), math.sin(ang)
                    nlines = int(2 * r_ / step) + 2
                    if nlines < 400:
                        for kq in range(-nlines // 2, nlines // 2 + 1):
                            ox, oy = xx - uy * kq * step, yy + ux * kq * step
                            ds.line([(ox - ux * r_ * 1.2, oy - uy * r_ * 1.2), (ox + ux * r_ * 1.2, oy + uy * r_ * 1.2)], fill=(214, 200, 255), width=max(1, int(step * 0.4)))
                        img.paste(st, (0, 0), mm); d.polygon(pts, outline=BOUND)
    # ---------- grao especial G* (P no centro) ----------
    gcol = mix(TONES[2], (20, 38, 92), ka * 0.92)
    gcol2 = mix(mix(TONES[2], (255, 255, 255), 0.07), (26, 46, 104), ka * 0.92)
    if s >= 27:
        rp = GR * s; sxc, syc = S(0, 0)
        if gstar_full:
            img.paste(checker(gcol, gcol2, W0, H0))
        elif rp < 1.6:
            d.point((sxc, syc), fill=mix(bgc, TONES[2], clamp(0.25 + (rp - 0.6) / 1.4)))
        elif rp < 2.6:
            d.ellipse([sxc - rp, syc - rp, sxc + rp, syc + rp], fill=TONES[2])
        else:
            poly(sxc, syc, rp, GSTAR_PROF, gcol, mix(gcol, BOUND, clamp((rp - 2.6) / 5)), dith=gcol2)
    # ---------- dentro do grao: discordancias e precipitados ----------
    if s >= 3000:
        cc = cells(vx0, vx1, vy0, vy1, 1.2e-3)
        if cc is not None:
            x, y, L, an = gen_disl(*cc)
            wpx = 9 * NM * s
            fo = 1 - clamp((wpx - 30) / 200)
            for xx, yy, ll, aa in zip(x, y, L, an):
                if ll * s < 1.5: continue
                mx_, my_ = S(xx, yy)
                hl = ll * s / 2
                if mx_ + hl < 0 or mx_ - hl > W0 or my_ + hl < 0 or my_ - hl > H0: continue
                pts = []
                for q in (-1, -0.5, 0, 0.5, 1):
                    bx = xx + q * ll / 2 * math.cos(aa) - 0.12 * ll * (1 - q * q) * math.sin(aa)
                    by = yy + q * ll / 2 * math.sin(aa) + 0.12 * ll * (1 - q * q) * math.cos(aa)
                    pts.append(S(bx, by))
                d.line(pts, fill=mix(gcol, (30, 70, 170), clamp(wpx * 1.5) * 0.85 * fo), width=max(1, min(40, int(wpx))))
        cc = cells(vx0, vx1, vy0, vy1, 4e-4)
        if cc is not None:
            x, y, R, sd = gen_prec(*cc)
            sx = (x - cx) * s + W0 / 2; sy = (y - cy) * s + H0 / 2; rp = R * s
            col = (36, 60, 150)
            small = rp < 0.9
            if small.any():
                plot(sx[small], sy[small], np.tile(np.array(col, np.float64), (int(small.sum()), 1)), np.minimum(1.0, math.pi * rp[small] ** 2) * 0.85)
            for xx, yy, r_, q in zip(sx[~small], sy[~small], rp[~small], sd[~small]):
                if xx + r_ < 0 or xx - r_ > W0 or yy + r_ < 0 or yy - r_ > H0: continue
                kk = clamp(0.55 + (r_ - 0.9) / 3)
                if r_ < 2.6: d.ellipse([xx - r_, yy - r_, xx + r_, yy + r_], fill=mix(gcol, col, kk))
                else: poly(xx, yy, r_, prof_of(q, 9, 0.9, 1.05), col, (16, 30, 90), dith=(48, 76, 170))
    if s >= 2.5e5:
        cc = cells(vx0, vx1, vy0, vy1, 2e-5)
        if cc is not None:
            x, y, R, sd = gen_nano(*cc)
            sx = (x - cx) * s + W0 / 2; sy = (y - cy) * s + H0 / 2; rp = R * s
            col = (64, 116, 214)
            small = rp < 0.9
            if small.any():
                plot(sx[small], sy[small], np.tile(np.array(col, np.float64), (int(small.sum()), 1)), np.minimum(1.0, math.pi * rp[small] ** 2) * 0.8)
            for xx, yy, r_, q in zip(sx[~small], sy[~small], rp[~small], sd[~small]):
                if xx + r_ < 0 or xx - r_ > W0 or yy + r_ < 0 or yy - r_ > H0: continue
                kk = clamp(0.5 + (r_ - 0.9) / 3)
                if r_ < 2.6: d.ellipse([xx - r_, yy - r_, xx + r_, yy + r_], fill=mix(gcol, col, kk))
                else: poly(xx, yy, r_, prof_of(q, 9, 0.88, 1.06), mix(gcol, col, 0.9), mix(gcol, (30, 60, 150), 0.9), dith=mix(gcol, (80, 132, 226), 0.9))
    # ---------- rede de atomos de ferro (CCC) ----------
    if lp > 1.0:
        ax = A_FE * (1 + strain); ay = A_FE * (1 - strain * 0.3)
        i0 = int(math.floor(vx0 / ax)) - 1; i1 = int(math.floor(vx1 / ax)) + 1
        j0 = int(math.floor(vy0 / ay)) - 1; j1 = int(math.floor(vy1 / ay)) + 1
        if lp < 5.0:
            I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
            sx = ((I.ravel() + 0.5) * ax - cx) * s + W0 / 2; sy = ((J.ravel() + 0.5) * ay - cy) * s + H0 / 2
            n = len(sx)
            plot(sx, sy, np.tile(np.array((150, 204, 255), np.float64), (n, 1)), ka * 0.85)
            if lp > 2.4:
                plot(sx + lp / 2, sy + lp / 2, np.tile(np.array((90, 140, 226), np.float64), (n, 1)), ka * 0.6)
        else:
            kb = clamp((lp - 5) / 5)
            rr = lp * 0.30; r2 = lp * 0.22
            jig = 0.05 * A_FE * (0.4 + pulse)
            bondc = mix((70, 110, 200), (255, 216, 90), clamp(strain * 6))
            pos = {}
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    hh = (i * 73856093 ^ j * 19349663) & 0xffff
                    px_ = (i + 0.5) * ax + jig * math.sin(t * 9 + hh)
                    py_ = (j + 0.5) * ay + jig * math.cos(t * 7 + hh * 1.3)
                    pos[(i, j)] = S(px_, py_)
            # atomos do centro do cubo (atras)
            for (i, j), (x, y) in pos.items():
                if (i + 1, j + 1) in pos:
                    x2, y2 = pos[(i + 1, j + 1)]
                    mx_, my_ = (x + x2) / 2, (y + y2) / 2
                    d.ellipse([mx_ - r2, my_ - r2, mx_ + r2, my_ + r2], fill=mix(gcol, (84, 130, 220), 0.5 + 0.5 * kb), outline=mix(gcol, (20, 40, 110), kb))
            # ligacoes
            wl = max(1, int(lp / 10))
            for (i, j), (x, y) in pos.items():
                if (i + 1, j) in pos:
                    x2, y2 = pos[(i + 1, j)]
                    d.line([(x, y), (x2, y2)], fill=mix(gcol, bondc, 0.45 + 0.55 * kb), width=wl)
                if (i, j + 1) in pos:
                    x2, y2 = pos[(i, j + 1)]
                    d.line([(x, y), (x2, y2)], fill=mix(gcol, (60, 96, 180), 0.35 + 0.4 * kb), width=1)
            for (i, j), (x, y) in pos.items():
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 204, 255), outline=(22, 50, 130))
                if rr > 3:
                    d.ellipse([x - rr * 0.55, y - rr * 0.6, x - rr * 0.05, y - rr * 0.1], fill=(232, 246, 255))
                    d.arc([x - rr * 0.75, y - rr * 0.75, x + rr * 0.75, y + rr * 0.75], 20, 100, fill=(96, 150, 236), width=max(1, int(rr / 5)))
    return img, S

def draw_macro(img, d, S, s, lit, roofk, t):
    def rect(x0, y0, x1, y1, c1, c2, co=None):
        a = S(x0, y0); b = S(x1, y1)
        if b[0] < 0 or a[0] > W0 or b[1] < 0 or a[1] > H0: return
        if b[0] - a[0] < 1.3 or b[1] - a[1] < 1.3:
            d.rectangle([a[0], a[1], max(b[0], a[0] + 1), max(b[1], a[1] + 1)], fill=c1); return
        C.drect(img, [a[0], a[1], b[0], b[1]], c1, c2, co)
    gy = S(0, GROUND)[1]
    if gy < H0 + 2:
        C.drect(img, [-2, gy, W0 + 2, H0 + 4], (120, 196, 110), (104, 180, 96), (50, 110, 60))
        g2 = gy + max(3, 350 * s)
        if g2 < H0: C.drect(img, [-2, g2, W0 + 2, H0 + 4], (176, 122, 80), (160, 108, 70))
        g3 = gy + max(8, 2600 * s)
        if g3 < H0: C.drect(img, [-2, g3, W0 + 2, H0 + 4], (132, 96, 78), (118, 84, 68), (90, 62, 50))
        g4 = gy + max(14, 5600 * s)
        if g4 < H0: C.drect(img, [-2, g4, W0 + 2, H0 + 4], (84, 70, 86), (72, 60, 76), (52, 42, 58))
        rect(XL - 700, GROUND - 120, XR + 700, GROUND + 80, C.CONC1, C.CONC2, C.CONCO)
    # pilares
    for xc in (XL, XR):
        rect(xc - 150, 60, xc + 150, GROUND - 120, STEEL[0], STEEL[1], STEEL[2])
        if 300 * s > 5:
            for xo in (-95, 95):
                p0 = S(xc + xo, 60); p1 = S(xc + xo, GROUND - 120); d.line([p0, p1], fill=STEEL[2])
        rect(xc - 320, GROUND - 170, xc + 320, GROUND - 120, STEEL[1], STEEL[0], STEEL[2])
    # pessoa (escala)
    hp = 1700 * s
    if hp > 5:
        fx, fy = S(XL + 2600, GROUND - 120)
        u = hp / 17.0
        d.rectangle([fx - 2 * u, fy - 8 * u, fx - 0.3 * u, fy], fill=(52, 70, 120))
        d.rectangle([fx + 0.3 * u, fy - 8 * u, fx + 2 * u, fy], fill=(52, 70, 120))
        d.rectangle([fx - 2.6 * u, fy - 14 * u, fx + 2.6 * u, fy - 8 * u], fill=(250, 150, 60), outline=(130, 70, 20))
        d.ellipse([fx - 1.6 * u, fy - 16.6 * u, fx + 1.6 * u, fy - 13.6 * u], fill=(240, 200, 160))
        d.rectangle([fx - 1.9 * u, fy - 17.2 * u, fx + 1.9 * u, fy - 15.8 * u], fill=(250, 214, 84))
    # telha e tercas
    if roofk > 0.02:
        tc = mix(NAVY, (250, 236, 200), roofk); to = mix(NAVY, (170, 150, 110), roofk)
        for (xa, ya, xb, yb) in ((XL - 500, -H_SUP + 40, XM, -H_MID), (XM, -H_MID, XR + 500, -H_SUP + 40)):
            L = math.hypot(xb - xa, yb - ya); nx, ny = (yb - ya) / L, -(xb - xa) / L
            if ny > 0: nx, ny = -nx, -ny
            pts = [S(xa + nx * 240, ya + ny * 240), S(xb + nx * 240, yb + ny * 240), S(xb + nx * 330, yb + ny * 330), S(xa + nx * 330, ya + ny * 330)]
            if 90 * s < 1.4: d.line([pts[0], pts[1]], fill=tc)
            else: d.polygon(pts, fill=tc, outline=to)
        for x in NODES:
            a = S(x - 50, -htop(x) - 240); b = S(x + 50, -htop(x) - 60)
            if b[0] - a[0] >= 1: d.rectangle([a[0], a[1], b[0], b[1]], fill=mix(NAVY, (206, 220, 238), roofk))
    # barras
    def member(kind, x0, y0, x1, y1, w):
        c1, c2, co = colors(kind, lit)
        p0 = S(x0, y0); p1 = S(x1, y1); wp = w * s
        if max(p0[0], p1[0]) < -wp or min(p0[0], p1[0]) > W0 + wp or max(p0[1], p1[1]) < -wp or min(p0[1], p1[1]) > H0 + wp: return
        if wp < 1.5:
            d.line([p0, p1], fill=mix(NAVY, c1, clamp(0.45 + wp * 0.45)), width=1); return
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
        nx, ny = -(p1[1] - p0[1]) / L * wp / 2, (p1[0] - p0[0]) / L * wp / 2
        pts = [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)]
        pts = [(clamp(x, -400, W0 + 400), clamp(y, -400, H0 + 400)) for x, y in pts]
        if wp < 5: d.polygon(pts, fill=c1, outline=co if wp >= 3 else None)
        else:
            C.dpoly(img, pts, c1, c2, co)
            if wp > 8:
                q = 0.72
                e0 = (p0[0] - nx * q, p0[1] - ny * q) if ny > 0 else (p0[0] + nx * q, p0[1] + ny * q)
                e1 = (p1[0] - nx * q, p1[1] - ny * q) if ny > 0 else (p1[0] + nx * q, p1[1] + ny * q)
                d.line([e0, e1], fill=mix(c1, (255, 255, 255), 0.55))
    for m in MEMB:
        if m[0] in ('mo', 'di'): member(*m)
    for m in MEMB:
        if m[0] in ('bs', 'bi'): member(*m)
    # chapas e parafusos
    if 420 * s > 1.6:
        c1, c2, co = colors('ch', lit)
        kk = clamp((420 * s - 1.6) / 5)
        for x in NODES:
            for (yy, PL, BO) in ((0.0, PL_B, BO_B), (-htop(x), PL_T, BO_T)):
                ctr = S(x, yy)
                if ctr[0] < -260 * s - 4 or ctr[0] > W0 + 260 * s + 4 or ctr[1] < -400 * s - 4 or ctr[1] > H0 + 400 * s + 4: continue
                pts = [S(x + a, yy + b) for a, b in PL]
                base = colors('bi' if yy == 0 else 'bs', lit)[0]
                if 420 * s < 9: d.polygon(pts, fill=mix(base, c1, 0.35 + 0.65 * kk), outline=mix(base, co, kk))
                else: C.dpoly(img, pts, c1, c2, co)
                rp = BOLT_R * s
                if rp > 0.35:
                    for a, b in BO:
                        bx, by = S(x + a, yy + b)
                        if rp < 1.2: d.point((bx, by), fill=mix(c1, (240, 246, 255), clamp(rp)))
                        elif rp < 4: d.ellipse([bx - rp, by - rp, bx + rp, by + rp], fill=(236, 242, 252), outline=mix(c1, (60, 70, 100), clamp((rp - 1.2) / 2)))
                        else:
                            hx = [(bx + rp * math.cos(q * math.pi / 3 + 0.5), by + rp * math.sin(q * math.pi / 3 + 0.5)) for q in range(6)]
                            d.polygon(hx, fill=(236, 242, 252), outline=(60, 70, 100))
                            d.ellipse([bx - rp * 0.5, by - rp * 0.5, bx + rp * 0.5, by + rp * 0.5], fill=(200, 212, 232), outline=(90, 104, 140))

# ---------------- linha do tempo ----------------
def beat(t):
    b = t / B
    n = math.floor(b + 1e-6); fr = max(0.0, b - n)
    return b, n, fr

ZREF = -2.01
LZ = [(0, ZREF), (3, -1.90), (7, -1.35), (13, -1.33), (14.5, -1.25), (18.5, -1.23), (20, -1.22), (25.5, -1.20), (26.5, -1.22),
      (31.8, -1.20), (34.5, -0.40), (36.5, -0.35), (49, 7.75), (52, 7.80), (57, ZREF), (59, ZREF)]
CAM = [(0, XM, 1900), (3, XM * 0.7, 1400), (7, 0, -900), (13, 0, -900), (14.5, 100, -1100), (18.5, 100, -1100), (20, 0, -650),
       (25.5, 0, -650), (26.5, -700, -950), (31.8, -700, -950), (34.5, -250, -70), (35.2, -250, -70), (37.6, 0, 0), (52, 0, 0),
       (56.8, XM, 1900), (59, XM, 1900)]

def warp(t):
    b, n, fr = beat(t)
    return n + 1 - (1 - fr) ** 2.2, n, fr

def logs(t, kick=True):
    bw, n, fr = warp(t)
    z = LZ[-1][1]
    if bw <= LZ[0][0]: z = LZ[0][1]
    else:
        for (b0, z0), (b1, z1) in zip(LZ, LZ[1:]):
            if b0 <= bw <= b1:
                k = (bw - b0) / (b1 - b0)
                if abs(z1 - z0) > 0.5: k = k * k * (3 - 2 * k) * 0.25 + k * 0.75
                z = z0 + (z1 - z0) * k; break
    if kick: z += (0.034 if n % 4 == 0 else 0.02) * math.exp(-6 * fr)
    return z

def campos(t):
    bw, n, fr = warp(t)
    if bw <= CAM[0][0]: return CAM[0][1], CAM[0][2]
    for (b0, x0, y0), (b1, x1, y1) in zip(CAM, CAM[1:]):
        if b0 <= bw <= b1:
            k = ease((bw - b0) / (b1 - b0))
            if b0 >= 52:                       # na volta, o centro acompanha a escala
                z = logs(t, False); k = ease(clamp((-1.0 - z) / (-1.0 - ZREF)))
            return lerp(x0, x1, k), lerp(y0, y1, k)
    return CAM[-1][1], CAM[-1][2]

def states(b, fr):
    pulse = math.exp(-5 * fr)
    lit = dict(bs=0.0, bi=0.0, mo=0.0, di=0.0, ch=0.0)
    def on(bb, dur=0.3): return clamp((b - bb) / dur)
    if b < 7:
        if b >= 0.25: lit['bi'] = (0.55 + 0.45 * pulse) * on(0.25, 0.4)
    elif b < 14:
        for k, kind in enumerate(('bs', 'bi', 'mo', 'di', 'ch')): lit[kind] = on(7 + k)
    elif b < 19:
        f = on(14)
        for kd in lit: lit[kd] = lerp(1.0, 0.22, f)
        lit['bs'] = 1.0
    elif b < 26:
        f = on(19)
        for kd in lit: lit[kd] = 0.22
        lit['bs'] = lerp(1.0, 0.22, f); lit['bi'] = lerp(0.22, 1.0, f)
    elif b < 32.3:
        for kd in lit: lit[kd] = 0.22
        lit['bi'] = lerp(1.0, 0.22, on(26))
        lit['mo'] = lerp(0.22, 1.0, on(26)) * (0.8 + 0.2 * pulse)
        lit['di'] = lerp(0.22, 1.0, on(28)) * (0.8 + 0.2 * pulse)
    elif b < 36.5:
        f = on(32.3, 0.6)
        lit.update(bs=0.22, bi=0.22, mo=lerp(1.0, 0.3, f), di=lerp(1.0, 0.3, f), ch=f)
    elif b < 53:
        f = on(36.5, 1.0)
        lit.update(bs=0.22, bi=lerp(0.22, 1.0, f), mo=0.3, di=0.3, ch=lerp(1.0, 0.35, f))
    elif b < 56:
        lit.update(bs=1.0, bi=1.0, mo=1.0, di=1.0, ch=1.0)
    else:
        f = on(56, 1.6)
        for kd in lit: lit[kd] = 1.0 - f
    roofk = 1.0
    if 7 <= b < 56: roofk = lerp(1.0, 0.16, on(7, 0.6))
    elif b >= 56: roofk = lerp(0.16, 1.0, on(56, 1.6))
    strain = 0.05
    if b >= 49.6: strain = lerp(0.05, 0.28, eout(on(49.6, 1.2)))
    if b >= 52: strain = 0.05
    strain *= (1 + 0.35 * pulse)
    return lit, roofk, strain, pulse

def zoom_label(z):
    m = 10 ** (z - ZREF)
    def sig(v):
        if v < 10: return '%d' % max(1, round(v))
        e = 10 ** (len(str(int(v))) - 2); return '%d' % (round(v / e) * e)
    if m < 1000: return 'ZOOM %sX' % sig(m)
    if m < 1e6: return 'ZOOM %s MIL X' % sig(m / 1e3)
    if m < 1e9:
        v = sig(m / 1e6); return 'ZOOM %s %s X' % (v, 'MILHÃO' if v == '1' else 'MILHÕES')
    v = sig(m / 1e9); return 'ZOOM %s %s X' % (v, 'BILHÃO' if v == '1' else 'BILHÕES')

def scale_bar(d, s):
    target = 50 / s
    units = [(10000, '10 m'), (5000, '5 m'), (1000, '1 m'), (500, '50 cm'), (100, '10 cm'), (50, '5 cm'), (10, '1 cm'), (5, '5 mm'), (1, '1 mm'),
             (0.5, '0,5 mm'), (0.1, '0,1 mm'), (0.05, '50 µm'), (0.01, '10 µm'), (0.005, '5 µm'), (0.001, '1 µm'), (5e-4, '500 nm'),
             (1e-4, '100 nm'), (5e-5, '50 nm'), (1e-5, '10 nm'), (5e-6, '5 nm'), (1e-6, '1 nm'), (5e-7, '0,5 nm')]
    for v, lab in units:
        if v <= target * 1.6:
            L = v * s; x0, y0 = 10, 360
            d.rectangle([x0 - 1, y0 - 1, x0 + L + 1, y0 + 3], fill=(0, 0, 0))
            d.rectangle([x0, y0, x0 + L, y0 + 2], fill=WHITE)
            ptext(d, x0, y0 - 14, lab)
            return

def bigtext(ov, cx_, y, s_, fill=YEL, sc=3):
    w = int(PIX.getlength(s_)) + 4
    im = Image.new('RGBA', (w, 16), (0, 0, 0, 0)); ptext(ImageDraw.Draw(im), 2, 1, s_, fill=fill)
    im = im.resize((w * sc, 16 * sc), Image.NEAREST)
    ov.paste(im, (int(cx_ - w * sc / 2), int(y)), im)

def arrow(d, x, y, dirx, col, sz=5):
    x, y = int(x), int(y)
    pts = [(x + dirx * sz, y), (x - dirx * 1, y - sz + 1), (x - dirx * 1, y + sz - 1)]
    d.rectangle([min(x - dirx * sz, x - dirx), y - 1, max(x - dirx * sz, x - dirx), y + 1], fill=col, outline=(0, 0, 0))
    d.polygon(pts, fill=col, outline=(0, 0, 0))

def hud_truss(d, hk, show20, show2, hot=False):
    x0, y0, x1, y1 = 102, 50, 210, 112
    d.rectangle([x0, y0, x1, y1], fill=(6, 12, 28, 215), outline=(235, 240, 238, 255))
    xa, xb, yb = x0 + 9, x1 - 9, y0 + 40
    hm = 26 * hk; hs = 15 * hk; xm = (xa + xb) / 2
    col = (150, 204, 255)
    d.line([(xa, yb), (xb, yb)], fill=(96, 170, 250), width=2)
    d.line([(xa, yb - hs), (xm, yb - hm), (xb, yb - hs)], fill=col)
    n = 6
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n; h = hs + (hm - hs) * (1 - abs(x - xm) / (xm - xa))
        d.line([(x, yb), (x, yb - h)], fill=col)
        if i < n:
            xn = xa + (xb - xa) * (i + 1) / n; hn = hs + (hm - hs) * (1 - abs(xn - xm) / (xm - xa))
            if i < n / 2: d.line([(x, yb - h), (xn, yb)], fill=col)
            else: d.line([(xn, yb - hn), (x, yb)], fill=col)
    if show20 > 0:
        d.line([(xa, yb + 5), (xb, yb + 5)], fill=WHITE); d.line([(xa, yb + 3), (xa, yb + 7)], fill=WHITE); d.line([(xb, yb + 3), (xb, yb + 7)], fill=WHITE)
        ptext(d, xm, yb + 8, '20 m'[:max(1, int(4 * clamp(show20 * 2.5)))], anchor='ma')
    if show2 > 0:
        c = YEL if hot else WHITE
        d.line([(xm, yb - 1), (xm, yb - hm + 1)], fill=c, width=1)
        d.line([(xm - 2, yb - hm + 1), (xm + 2, yb - hm + 1)], fill=c)
        ptext(d, x0 + 5, y0 + 2, 'ALTURA 2 m'[:max(1, int(10 * clamp(show2 * 2.5)))], fill=c)

def varal(d, k):
    x0, y0, x1, y1 = 118, 40, 210, 92
    d.rectangle([x0, y0, x1, y1], fill=(6, 12, 28, 215), outline=(235, 240, 238, 255))
    for x in (x0 + 10, x1 - 10): d.rectangle([x - 1, y0 + 12, x + 1, y1 - 6], fill=(236, 160, 86), outline=(132, 78, 36))
    yr = y0 + 16
    d.line([(x0 + 10, yr), (x1 - 10, yr)], fill=WHITE)
    cxm = (x0 + x1) // 2
    d.polygon([(cxm - 9, yr + 1), (cxm + 9, yr + 1), (cxm + 13, yr + 7), (cxm + 8, yr + 9), (cxm + 8, yr + 22), (cxm - 8, yr + 22), (cxm - 8, yr + 9), (cxm - 13, yr + 7)], fill=(244, 96, 84), outline=(120, 30, 30))
    off = 2 * k
    arrow(d, x0 + 26 - off, yr + 30, -1, (96, 170, 250)); arrow(d, x1 - 26 + off, yr + 30, 1, (96, 170, 250))

# ---------------- legenda palavra por palavra (tempos da ElevenLabs, take 1) ----------------
TF = 1.12; NAR0 = 0.05
WST = [0.0, 0.32, 0.64, 1.04, 1.52, 1.8, 1.92, 2.08, 2.28, 2.4, 2.8, 3.76, 4.0, 4.32, 5.04, 5.36, 5.68, 5.84, 6.0, 6.64, 6.8, 7.6, 7.84, 8.32, 8.48,
       8.8, 9.64, 10.48, 11.12, 11.2, 11.52, 12.32, 12.96, 13.28, 13.6, 13.76, 14.32, 14.88, 15.12, 15.24, 15.36, 15.92, 16.64, 17.0, 17.12,
       17.44, 17.6, 18.32, 18.56, 18.88, 18.96, 19.36, 19.76, 20.4, 20.64, 20.88, 21.28, 21.36, 21.68, 21.84, 22.08, 22.36, 22.84, 22.96,
       23.28, 23.76, 23.92, 24.24, 24.36, 24.56, 24.8, 25.12, 25.56, 25.64, 25.76, 26.04, 26.16, 26.8, 27.253, 27.52, 28.04, 28.48, 29.04,
       29.467, 29.52, 29.92, 30.12, 30.8, 31.12, 31.24, 31.413, 31.64, 31.88, 32.04]
WEND = {10: 3.68, 13: 4.92, 20: 7.36, 26: 10.4, 35: 14.08, 46: 18.2, 52: 20.24, 61: 22.8, 76: 26.68, 81: 28.92, 86: 30.72, 93: 32.64}
BLOCKS = [(0, 2, 'ESSA BARRA FINA', 'BARRA'), (3, 4, 'AGUENTA MAIS', 'MAIS'), (5, 7, 'QUE O PESO', 'PESO'), (8, 10, 'DO TELHADO INTEIRO', 'TELHADO'),
          (11, 13, 'SÃO 5 PEÇAS', '5'), (14, 16, 'CADA UMA SÓ', ''), (17, 18, 'É PUXADA', 'PUXADA'), (19, 20, 'OU EMPURRADA', 'EMPURRADA'),
          (21, 22, 'EM CIMA,', ''), (23, 25, 'O BANZO SUPERIOR', 'BANZO SUPERIOR'), (26, 26, 'EMPURRADO', 'EMPURRADO'), (27, 27, 'EMBAIXO,', ''),
          (28, 30, 'O BANZO INFERIOR', 'BANZO INFERIOR'), (31, 31, 'PUXADO,', 'PUXADO,'), (32, 33, 'IGUAL CORDA', 'CORDA'), (34, 35, 'DE VARAL', 'VARAL'),
          (36, 38, 'MONTANTES EM PÉ', 'MONTANTES'), (39, 40, 'E DIAGONAIS', 'DIAGONAIS'), (41, 41, 'INCLINADAS', ''), (42, 44, 'LEVAM O PESO', 'PESO'),
          (45, 46, 'PROS APOIOS', 'APOIOS'), (47, 50, 'A CHAPA DO NÓ', 'CHAPA NÓ'), (51, 52, 'JUNTA TUDO', 'TUDO'), (53, 55, 'COM 20 METROS', '20'),
          (56, 57, 'DE VÃO', 'VÃO'), (58, 61, 'E 2 DE ALTURA', '2 ALTURA'), (62, 64, 'O PUXÃO EMBAIXO', 'PUXÃO'), (65, 70, 'É 25%', '25%'),
          (71, 71, 'MAIOR', 'MAIOR'), (72, 74, 'QUE O PESO', 'PESO'), (75, 76, 'DO TELHADO', 'TELHADO'), (77, 79, 'TESOURA MAIS BAIXA', 'BAIXA'),
          (80, 81, 'PUXÃO MAIOR', 'PUXÃO MAIOR'), (82, 84, 'CONFERE A ALTURA', 'ALTURA'), (85, 86, 'NO PROJETO', 'PROJETO'),
          (87, 89, 'MANDA PRA QUEM', 'MANDA'), (90, 91, 'VAI COBRIR', ''), (92, 93, 'UM GALPÃO', 'GALPÃO')]
def nt(x): return x / TF + NAR0
_CAP = {}
def cap_img(k):
    if k in _CAP: return _CAP[k]
    txt, hot = BLOCKS[k][2], BLOCKS[k][3].split()
    size = 74
    while True:
        f = ImageFont.truetype(C.MONT % 800, size)
        if f.getlength(txt) <= 940 or size <= 48: break
        size -= 4
    st = max(4, int(size * 0.09))
    w = int(f.getlength(txt)) + 4 * st; h = int(size * 1.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    x = 2 * st
    for wd in txt.split(' '):
        col = (245, 190, 45) if wd in hot else (255, 255, 255)
        dd.text((x, h // 2), wd, font=f, fill=col, stroke_width=st, stroke_fill=(0, 0, 0), anchor='lm')
        x += f.getlength(wd + ' ')
    _CAP[k] = im
    return im
def caption(big, t):
    for k, (a, e, _, _) in enumerate(BLOCKS):
        t0 = nt(WST[a])
        t1 = nt(WST[BLOCKS[k + 1][0]]) if k + 1 < len(BLOCKS) else nt(WEND[93]) + 0.3
        if e in WEND: t1 = min(t1, nt(WEND[e]) + 0.22)
        if t0 <= t < t1:
            im = cap_img(k)
            z = lerp(0.7, 1.0, eout(clamp((t - t0) / 0.12)))
            if z < 0.999: im = im.resize((max(2, int(im.size[0] * z)), max(2, int(im.size[1] * z))), Image.BICUBIC)
            big.paste(im, (540 - im.size[0] // 2, 1480 - im.size[1] // 2), im)
            return

# ---------------- quadro ----------------
def frame(t, cap=True):
    b, n, fr = beat(t)
    down = n % 4 == 0
    lit, roofk, strain, pulse = states(b, fr)
    z = logs(t); s = 10 ** z
    cx, cy = campos(t)
    out, S = render(t, s, cx, cy, lit, roofk, strain, pulse)
    ov = Image.new('RGBA', (W0, H0), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def on(bb, dur=0.35): return clamp((b - bb) / dur)
    if 3 <= b < 57:
        counter(d, zoom_label(logs(t, False)))
        scale_bar(d, s)
    zooming = (0 <= b < 2) or (32 <= b < 34.5) or (37.5 <= b < 49) or (52 <= b < 56.5)
    if 0.5 <= b < 7:
        p = S(0, 0); brackets(d, p[0], p[1], int(lerp(40, 13, eout(on(0.5, 0.4))) + 5 * math.exp(-6 * fr)), YEL)
        tag(d, 'ESSA BARRA', 74, 96, p[0], p[1] - 3, on(1))
    elif 37.5 <= b < 49 or 52 <= b < 56.5:
        brackets(d, 108, 192, int(15 + 9 * math.exp(-6 * fr)), YEL if down else WHITE)
    if 7 <= b < 14:
        bigtext(ov, 108, 58, 'CINCO PEÇAS', YEL, 2)
        if b >= 11:
            ptext(d, 40, 104, 'PUXADA', fill=(150, 204, 255)); arrow(d, 30 - 2 * pulse, 110, -1, (96, 170, 250)); arrow(d, 88 + 2 * pulse, 110, 1, (96, 170, 250))
        if b >= 12:
            ptext(d, 126, 104, 'EMPURRADA', fill=(255, 160, 150)); arrow(d, 116 + 2 * pulse, 110, 1, (244, 96, 84)); arrow(d, 198 - 2 * pulse, 110, -1, (244, 96, 84))
    elif 14 <= b < 19:
        if b >= 15:
            p = S(-900, -htop(-900)); tag(d, '1 BANZO SUPERIOR', 14, 78, p[0], p[1], on(15))
        if b >= 17: ptext(d, 14, 92, 'EMPURRADO', fill=(255, 160, 150))
        if b >= 16.5:
            for sg in (-1, 1):
                xw = cx + sg * (1250 - 220 * (1 - pulse)); p = S(xw, -htop(xw) - 330)
                arrow(d, p[0], p[1], -sg, (244, 96, 84), 6)
    elif 19 <= b < 26:
        if b >= 20:
            p = S(-900, 0); tag(d, '2 BANZO INFERIOR', 14, 250, p[0], p[1] + 2, on(20))
        if b >= 22:
            ptext(d, 14, 264, 'PUXADO', fill=(150, 204, 255))
            for sg in (-1, 1):
                xw = cx + sg * (1050 + 220 * (1 - pulse)); p = S(xw, -260)
                arrow(d, p[0], p[1], sg, (96, 170, 250), 6)
        if b >= 23: varal(d, 1 - pulse)
    elif 26 <= b < 32.3:
        p = S(-380, -900); tag(d, '3 MONTANTE', 12, 70, p[0], p[1], on(26))
        if b >= 28:
            p = S(-380 - 1000, -htop(-2380) / 2); tag(d, '4 DIAGONAL', 122, 266, p[0], p[1], on(28))
        if b >= 30:
            for dg in DIAGS:
                _, xa, ya, xb, yb, _ = dg
                if xb > XM + 1 or xa < cx - 4500 or xa > cx + 4500: continue
                u = ((b - 30) * 0.5 + xa * 0.00013) % 1.0
                if u < 0.6:
                    q = u / 0.6; px_, py_ = lerp(xb, xa, q), lerp(yb, ya, q)
                else:
                    q = (u - 0.6) / 0.4; px_, py_ = xa, lerp(ya, 0, q)
                p = S(px_, py_)
                d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(255, 255, 255), outline=(0, 0, 0))
            arrow(d, 20 - 3 * (1 - pulse), 140, -1, YEL, 7)
    elif 33 <= b < 37:
        p = S(-380 - 60, -230); tag(d, '5 CHAPA DO NÓ', 100, 96, p[0], p[1], on(33))
        if b >= 35: ptext(d, 100, 110, 'JUNTA TUDO', fill=YEL)
    if 37 <= b < 55:
        hk = 1.0
        if b >= 49: hk = lerp(1.0, 0.5, eout(on(49, 0.8)))
        if b >= 52: hk = lerp(0.5, 1.0, eout(on(52, 0.6)))
        hot = b >= 52.6 and (fr < 0.5)
        hud_truss(d, hk, on(37), on(39) if b < 49 or b >= 52.6 else 0, hot)
        if 41 <= b < 42.9:
            tag(d, 'GRÃOS DO AÇO', 12, 236, 64, 212, on(41))
        if 49 <= b < 52:
            ax = A_FE * (1 + strain); p = S(ax * 0.5, A_FE * 0.5 * (1 - strain * 0.3))
            tag(d, 'ÁTOMOS DE FERRO', 12, 240, p[0], p[1] + 3, on(49))
            kbar = lerp(0.5, 1.0, eout(on(50, 1.0)))
            ptext(d, 10, 62, 'PUXÃO', fill=YEL)
            d.rectangle([10, 76, 92, 84], fill=(0, 0, 0, 255), outline=(235, 240, 238, 255))
            d.rectangle([12, 78, 12 + 78 * kbar, 82], fill=mix((250, 214, 84), (244, 96, 84), (kbar - 0.5) * 2) + (255,))
            ptext(d, 104, 116, 'MAIS BAIXA', fill=YEL)
        if 52.6 <= b < 55: ptext(d, 104, 116, 'CONFERE A ALTURA', fill=YEL)
    if b >= 55:
        bigtext(ov, 108, 62, 'MANDA PRA QUEM'[:max(1, int(14 * clamp(on(55) * 2.5)))], WHITE, 2)
        if b >= 56: bigtext(ov, 108, 88, 'COBRE GALPÃO'[:max(1, int(12 * clamp(on(56) * 2.5)))], YEL, 2)
    # ---------- batida: clarao, tremida e onda ----------
    a = (0.22 if down else 0.11) * math.exp(-10 * fr)
    if a > 0.01:
        arr = np.asarray(out).astype(np.float32)
        out = Image.fromarray(np.clip(arr * (1 + a), 0, 255).astype(np.uint8))
    if down and fr * B < 0.07: out = ImageChops.offset(out, 0, 2)
    rr = 10 + fr * (170 if down else 70); al = int((230 if down else 130) * (1 - fr) ** 2)
    if al > 8 and 7 <= b < 56.5:
        d.ellipse([108 - rr, 192 - rr, 108 + rr, 192 + rr], outline=(255, 255, 255, al))
        if down: d.ellipse([108 - rr + 2, 192 - rr + 2, 108 + rr - 2, 192 + rr - 2], outline=(250, 206, 70, al))
    big = out.resize((OUTW, OUTH), Image.NEAREST)
    o2 = ov.resize((OUTW, OUTH), Image.NEAREST)
    big.paste(o2, (0, 0), o2)
    if cap:
        caption(big, t)
        if 41 <= b < 49:
            f = ImageFont.truetype(C.MONT % 800, 48); dd = ImageDraw.Draw(big)
            x = 520; kk = clamp((b - 41) / 0.3)
            for wd, col in (('20 ÷ (8 × 2) = ', (255, 255, 255)), ('1,25', (245, 190, 45))):
                if kk < 1 and col != (255, 255, 255): break
                dd.text((x, 612), wd, font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0), anchor='lm'); x += f.getlength(wd)
        if 43 <= b < 49:
            zz = lerp(1.35, 1.0, eout(clamp((b - 43) / 0.3)))
            f = ImageFont.truetype(C.MONT % 900, int(150 * zz)); dd = ImageDraw.Draw(big)
            dd.text((262, 400), '+25%', font=f, fill=(245, 190, 45), stroke_width=int(12 * zz), stroke_fill=(0, 0, 0), anchor='mm')
    return big

def capa():
    lit = dict(bs=0.3, bi=1.0, mo=0.3, di=0.3, ch=0.35)
    img, _ = render(0.0, 10 ** 3.05, 0.0, 0.0, lit, 0.16, 0.05, 0.0)
    out = img.resize((OUTW, OUTH), Image.NEAREST)
    d = ImageDraw.Draw(out, 'RGBA'); d.rectangle([0, 0, OUTW, OUTH], fill=(0, 0, 0, 60))
    t1 = Image.new('RGBA', (1300, 440), (0, 0, 0, 0)); dt = ImageDraw.Draw(t1)
    dt.rectangle([0, 30, 1300, 410], fill=(8, 8, 10, 235))
    dt.text((650, 140), 'MAIS QUE O', font=ImageFont.truetype(C.MONT % 900, 130), fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
    dt.text((650, 300), 'TELHADO INTEIRO', font=ImageFont.truetype(C.MONT % 900, 104), fill=(245, 190, 45), stroke_width=9, stroke_fill=(0, 0, 0), anchor='mm')
    t1 = t1.rotate(4, expand=True, resample=Image.BICUBIC)
    out.paste(t1, (540 - t1.size[0] // 2, 760 - t1.size[1] // 2), t1)
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'test':
        ts = [float(x) for x in sys.argv[2].split(',')]
        ims = [frame(tb(x)) for x in ts]
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 270, rows * 500), (255, 255, 255))
        dd = ImageDraw.Draw(sheet)
        for k, im in enumerate(ims):
            sheet.paste(im.resize((270, 480)), ((k % cols) * 270, (k // cols) * 500))
            dd.text(((k % cols) * 270 + 4, (k // cols) * 500 + 482), 'b %.2f' % ts[k], fill=(0, 0, 0))
        sheet.save(sys.argv[3]); print(VD)
    elif mode == 'one':
        frame(tb(float(sys.argv[2]))).save(sys.argv[3])
    elif mode == 'seq':
        n0 = int(sys.argv[2]); ims = [frame((n0 + k) / FPS) for k in range(10)]
        sheet = Image.new('RGB', (10 * 216, 384))
        for k, im in enumerate(ims): sheet.paste(im.resize((216, 384)), (k * 216, 0))
        sheet.save(sys.argv[3])
    elif mode == 'capa':
        capa().save(sys.argv[2])
    else:
        n0, n1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, int(round(VD * FPS)))
        outf = sys.argv[4] if len(sys.argv) > 4 else 'video_noaudio.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p', outf], stdin=subprocess.PIPE)
        if n0 == 0:
            cp = capa(); cp.save('capa.png')
            for _ in range(2): p.stdin.write(cp.tobytes())
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait(); print('done', n0, n1)
