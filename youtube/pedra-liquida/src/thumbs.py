from draw import *
from PIL import ImageFilter

TW, TH = 1280, 720

def scene(fn, x0=96, y0=12):
    a = np.zeros((LH, LW, 3), np.uint8); fn(a)
    return Image.fromarray(a[y0:y0 + 144, x0:x0 + 256]).resize((TW, TH), Image.NEAREST).convert("RGBA")

def outlined(layer, r=13):
    al = layer.split()[3].filter(ImageFilter.MaxFilter(r))
    blk = Image.new("RGBA", layer.size, (0, 0, 0, 255)); blk.putalpha(al)
    blk.alpha_composite(layer); return blk

def head(im, hx=70, hy=235, u=31, sweat=True):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    def R(x0, y0, x1, y1, c, o=None): d.rectangle([hx + x0 * u, hy + y0 * u, hx + x1 * u, hy + y1 * u], fill=c, outline=o, width=6 if o else 0)
    R(-2.4, 10, 12.4, 18, (245, 200, 30)); R(-2.4, 13.6, 12.4, 15.2, (215, 220, 226))
    R(3.4, 9.5, 6.6, 10.6, (205, 160, 122))
    R(0, 0, 10, 10, (228, 184, 144))
    R(-1.7, -0.9, 11.7, 0.2, (205, 100, 20)); R(-1, -3.2, 11, -0.9, (245, 130, 30)); R(1, -4.8, 9, -3.2, (245, 130, 30)); R(1.6, -4.3, 4.2, -3.6, (255, 170, 80))
    R(0.8, 2.0, 4.6, 6.2, (255, 255, 255), (0, 0, 0)); R(5.4, 2.0, 9.2, 6.2, (255, 255, 255), (0, 0, 0))
    R(3.0, 3.5, 4.1, 5.0, (0, 0, 0)); R(7.6, 3.5, 8.7, 5.0, (0, 0, 0))
    d.polygon([(hx + 0.6 * u, hy + 1.5 * u), (hx + 4.4 * u, hy + 0.7 * u), (hx + 4.4 * u, hy + 1.3 * u), (hx + 0.6 * u, hy + 2.1 * u)], fill=(90, 56, 34))
    d.polygon([(hx + 5.6 * u, hy + 0.7 * u), (hx + 9.4 * u, hy + 1.5 * u), (hx + 9.4 * u, hy + 2.1 * u), (hx + 5.6 * u, hy + 1.3 * u)], fill=(90, 56, 34))
    R(3.0, 7.0, 8.2, 9.4, (120, 30, 34), (0, 0, 0)); R(3.5, 7.1, 7.7, 7.7, (255, 255, 255)); R(4.6, 8.4, 7.2, 9.2, (236, 120, 120))
    if sweat:
        sx, sy = hx + 0.4 * u, hy + 4.2 * u
        d.polygon([(sx, sy - 1.5 * u), (sx + 0.55 * u, sy), (sx, sy + 0.6 * u), (sx - 0.55 * u, sy)], fill=(120, 195, 255), outline=(0, 0, 0))
    im.alpha_composite(outlined(L))
    M = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(M)
    for a, r0, r1 in ((-22, 7.4, 9.4), (0, 7.6, 9.9), (22, 7.4, 9.4)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); cx, cy = hx + 5 * u, hy + 4 * u
        d.line([cx + r0 * u * ca, cy + r0 * u * sa, cx + r1 * u * ca, cy + r1 * u * sa], fill=YEL + (255,), width=26)
    im.alpha_composite(outlined(M, 11))

def title(im, l1, l2, s1=118, s2=76, y1=92, y2=198, x=1252):
    d = ImageDraw.Draw(im)
    for s, y, size, col in ((l1, y1, s1, WHITE), (l2, y2, s2, YEL)):
        f = font(900, size)
        while f.getlength(s) > 820: size -= 2; f = font(900, size)
        d.text((x + 5, y + 7), s, font=f, fill=BLK, anchor="rm", stroke_width=max(10, size // 8), stroke_fill=BLK)
        d.text((x, y), s, font=f, fill=col, anchor="rm", stroke_width=max(10, size // 8), stroke_fill=BLK)

def red_arrow(im, x, y, n=7, b=26):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    def sq(cx, cy): d.rectangle([cx, cy, cx + b + 4, cy + b + 4], fill=(230, 40, 40))
    for i in range(n): sq(x + i * b, y - i * b)
    for i in range(1, 4): sq(x, y - i * b); sq(x + i * b, y)
    im.alpha_composite(outlined(L, 9))

G = 150
# 1 — igual ao Shorts, na composição da referência
def s1(a):
    base(a, gy=G); house_form(a, 250, G, 96, 50, 32, 0.66, 0.4); pump_truck(a, 328, G, (250, G - 82))
im = scene(s1); red_arrow(im, 905, 500); head(im); title(im, "PEDRA LÍQUIDA?", "POR QUE O BRASIL CONSTRÓI ASSIM")
im.convert("RGB").save("thumb1.jpg", quality=93)
# 2 — EUA x Brasil
def s2(a):
    base(a, gy=G); house_wood(a, 222, G, 66, 40, 26); house_conc(a, 306, G, 62, 46, 24); dashed(a, 264, 60, G)
    for i in range(3): tree(a, 180 + i * 0, G, 1.0)
im = scene(s2); d = ImageDraw.Draw(im)
d.text((690, 345), "94%", font=font(900, 120), fill=YEL, anchor="mm", stroke_width=14, stroke_fill=BLK)
d.text((630, 655), "EUA", font=font(900, 50), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=BLK); d.text((1050, 655), "BRASIL", font=font(900, 50), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=BLK)
head(im); title(im, "CASA DE MADEIRA", "POR QUE O BRASIL NÃO FAZ?")
im.convert("RGB").save("thumb2.jpg", quality=93)
# 3 — fogo
def s3(a):
    base(a, gy=G, night=0.55, sunset=0.5)
    frame_wood(a, 206, G, 50, 40, 20, 1.0, (30, 24, 22)); frame_steel(a, 264, G, 50, 42, 11, 0.9); frame_conc(a, 322, G, 50, 44)
    fire(a, 176, 352, G, 1.3, 34); fire(a, 180, 236, G, 2.1, 52)
im = scene(s3); d = ImageDraw.Draw(im)
L = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
dd.line([(1085, 395), (1118, 430), (1180, 350)], fill=(60, 200, 80, 255), width=24); im.alpha_composite(outlined(L, 9))
head(im); title(im, "E NO FOGO?", "MADEIRA x AÇO x CONCRETO")
im.convert("RGB").save("thumb3.jpg", quality=93)
sh = Image.new("RGB", (TW, TH * 3))
for i in range(3): sh.paste(Image.open(f"thumb{i+1}.jpg"), (0, i * TH))
sh.resize((640, 1080)).save("thumbs_sheet.jpg"); print("ok")
