import sys, subprocess
from scenes import *
from scenes import _n

TOTAL = TL["total"] + OUTRO

def locate(T):
    for i, k in enumerate(CH):
        nxt = OFF(CH[i + 1]) if i + 1 < len(CH) else TOTAL + 10
        if T < nxt - 1.2 or i + 1 == len(CH): return k, T - OFF(k), False
        if nxt - 1.2 <= T < nxt: return CH[i + 1], T - nxt, True
    return CH[-1], T - OFF(CH[-1]), False

# ---------- legendas (karaokê em blocos de até 3 palavras) ----------
KEY = set("pedra líquida madeira três terceiro pior segredo errado concreto seca cristais rocha água forte panteão quarenta aço prego ripas balão voando floresta "
          "alvenaria nove quatro forma fôrma mundo incêndio combustível seiscentos metade cobrimento horas milímetro fina espaçador enferruja oito ninguém "
          "inscreve manda motivo fogo cimento brasil noventa cem mole erro reage".split())
CAPS = []
for k in CH:
    for s in TL[k]["sents"]:
        ws = s["words"]; cur = []
        chunks = []
        for w in ws:
            cur.append(w)
            if len(cur) >= 3 or sum(len(x[0]) for x in cur) >= 16 or w[0][-1] in ",.:?!":
                chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        for i, ch in enumerate(chunks):
            end = chunks[i + 1][0][1] if i + 1 < len(chunks) else s["end"] + 0.3
            CAPS.append((ch[0][1], end, [(re.sub(r"[,.:]", "", w[0]).upper(), _n(w[0]) in KEY) for w in ch]))

def draw_caption(d, T):
    for a, b, words in CAPS:
        if a <= T < b:
            f = font(900, 66); sp = f.getlength(" ")
            tw = sum(f.getlength(w) for w, _ in words) + sp * (len(words) - 1)
            x = 960 - tw / 2
            for w, hi in words:
                d.text((x, 1000), w, font=f, fill=YEL if hi else WHITE, anchor="lm", stroke_width=9, stroke_fill=BLK)
                x += f.getlength(w) + sp
            return

_tarja = None
def tarja():
    global _tarja
    if _tarja is None:
        b = Image.new("RGBA", (2400, 200), (14, 16, 22, 255)); d = ImageDraw.Draw(b)
        for x in range(-200, 2600, 60):
            d.polygon([(x, 0), (x + 30, 0), (x + 12, 18), (x - 18, 18)], fill=YEL); d.polygon([(x, 182), (x + 30, 182), (x + 12, 200), (x - 18, 200)], fill=YEL)
        d.text((330, 82), "CONCRETO OU MADEIRA?", font=font(900, 88), fill=YEL, anchor="lm")
        d.text((330, 150), "DEPENDE DO PAÍS", font=font(800, 42), fill=WHITE, anchor="lm")
        _tarja = b.rotate(5, resample=Image.BICUBIC, expand=True)
    return _tarja

def draw_hud(fr, c, T):
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.text((1610, 70), "MOTIVOS", font=font(800, 26), fill=WHITE, anchor="rm", stroke_width=3, stroke_fill=BLK)
    for i in range(3):
        x = 1630 + i * 86; y = 36
        on = i < c.hud
        if i == 2 and c.hudshake: x += int(6 * math.sin(T * 44))
        fill = YEL + (255,) if on else ((120, 20, 20, 235) if (i == 2 and c.hudshake) else (16, 20, 28, 220))
        d.rounded_rectangle([x, y, x + 70, y + 70], 12, fill=fill, outline=(0, 0, 0, 255), width=4)
        if on or i < 2:
            d.text((x + 35, y + 36), str(i + 1), font=font(900, 46), fill=BLK if on else (150, 150, 156), anchor="mm")
        else:
            d.rounded_rectangle([x + 20, y + 32, x + 50, y + 56], 4, fill=(230, 230, 235)); d.arc([x + 24, y + 12, x + 46, y + 44], 180, 360, fill=(230, 230, 235), width=6)
    fr.alpha_composite(ov)

def draw_labels(fr, c, t):
    d = ImageDraw.Draw(fr)
    for item in c.labels:
        if item[0] == "__clock__":
            _, cx, cy, r, a, lab = item
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250), outline=BLK, width=10)
            d.line([cx, cy, cx + r * 0.8 * math.sin(a), cy - r * 0.8 * math.cos(a)], fill=BLK, width=8)
            d.line([cx, cy, cx + r * 0.5 * math.sin(a / 12), cy - r * 0.5 * math.cos(a / 12)], fill=RED, width=10)
            if lab:
                f = font(900, 60); w = f.getlength(lab)
                d.text((cx - w / 2, cy + r + 20), lab, font=f, fill=YEL, stroke_width=7, stroke_fill=BLK)
            continue
        text, x, y, size, col, w, sw, box, anchor = item
        f = font(w, size); tw = f.getlength(text)
        if tw > 1820: f = font(w, size * 1820 / tw)
        if box:
            bb = d.textbbox((x, y), text, font=f, anchor=anchor)
            ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rounded_rectangle([bb[0] - 26, bb[1] - 16, bb[2] + 26, bb[3] + 16], 18, fill=box)
            fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
            d.text((x, y), text, font=f, fill=col, anchor=anchor)
        else:
            d.text((x, y), text, font=f, fill=col, anchor=anchor, stroke_width=sw, stroke_fill=BLK)

def render_frame(T):
    k, t, gap = locate(T)
    c = Ctx(); img = blank()
    if gap: img[:] = (16, 18, 24)
    else: SCENES[k](img, c, t)
    cx, cy, z = c.cam
    left = min(max(cx - LW / 2 / z, 0), LW - LW / z); top = min(max(cy - LH / 2 / z, 0), LH - LH / z)
    pil = Image.fromarray(img).resize((W, H), Image.NEAREST, box=(left, top, left + LW / z, top + LH / z))
    if c.shake:
        sx = int(8 * math.sin(T * 61)); sy = int(6 * math.cos(T * 47))
        pil = pil.transform((W, H), Image.AFFINE, (1, 0, -sx, 0, 1, -sy), fillcolor=(0, 0, 0))
    if c.mode == "rewind":
        a = np.array(pil).astype(np.int16); r = random.Random(int(T * 30))
        for _ in range(6):
            y = r.randint(0, H - 30); a[y:y + r.randint(6, 26)] += r.randint(20, 60)
        a[:, :, 0] = np.roll(a[:, :, 0], 6, axis=1); pil = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    fr = pil.convert("RGBA")
    if c.flash == "red": fr.alpha_composite(Image.new("RGBA", (W, H), (200, 0, 0, 60)))
    if c.tarja and not gap: fr.alpha_composite(tarja(), (-260, -70))
    if not gap:
        draw_labels(fr, c, t)
        if c.hud is not None: draw_hud(fr, c, T)
    d = ImageDraw.Draw(fr)
    title = TITLES.get(k, "")
    if title and (gap or t < 2.5):
        if gap:
            d.text((960, 540), title, font=font(900, 80), fill=YEL, anchor="mm", stroke_width=6, stroke_fill=BLK)
        else:
            a = 1 - clamp((t - 1.8) / 0.7)
            ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            f = font(800, 32); tw = f.getlength(title)
            od.rounded_rectangle([40, 30, 40 + tw + 50, 92], 14, fill=(10, 12, 16, int(200 * a)))
            od.text((65, 61), title, font=f, fill=YEL + (int(255 * a),), anchor="lm")
            fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    if c.cap and not gap: draw_caption(d, T)
    return fr.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2].split(",")]
        cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4; cw = 1920 // cols; chh = cw * 9 // 16
        ims = [render_frame(x).resize((cw, chh), Image.LANCZOS) for x in ts]
        rows = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (cw * cols, chh * rows), (40, 40, 40))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols) * cw, (i // cols) * chh))
        sh.save(sys.argv[3]); print("ok")
    elif sys.argv[1] == "check":
        import time; t0 = time.time(); n = 0
        for i in range(0, int(TOTAL * 2)):
            render_frame(i / 2); n += 1
        print("frames ok", n, "s/frame", (time.time() - t0) / n)
    else:
        a, b, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        n0, n1 = int(round(a * FPS)), int(round(b * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(n0, n1): p.stdin.write(render_frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("done", out)
