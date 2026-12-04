"""Kit de thumbnail "rosto + gancho" (InovaLab YouTube), aprovado no vídeo Pedra líquida (04/12/2026).
Composição: rosto gigante e assustado do Bloquinho à esquerda (cortado pela borda), título em 2 linhas no
topo direito (linha 1 branca = assunto, linha 2 amarela = gancho/pergunta), cena detalhada do vídeo ao fundo,
3 riscos amarelos de susto, contorno preto grosso em tudo e, se couber, seta vermelha de pixel ou número gigante.
Uso:
    from thumb_kit import *
    def cena(a): sky(a); ground_strip(a, 150); ...        # desenha no mundo lógico 384x216
    im = scene(cena)                                       # recorta 256x144 (x0=96, y0=12) e amplia pra 1280x720
    red_arrow(im, 905, 500); head(im); title(im, "PEDRA LÍQUIDA?", "POR QUE O BRASIL CONSTRÓI ASSIM")
    im.convert("RGB").save("thumb1.jpg", quality=93)
Exemplo completo: youtube/pedra-liquida/src/thumbs.py
"""
from lib import *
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
