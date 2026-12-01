from scenes2 import *
from PIL import Image
def save(g, name):
    Image.fromarray(g.array()[:, :, :3]).resize((1280, 720), Image.LANCZOS).save(name, quality=93)
def T2(g, lines, x=70, y=250, size=190, cols=None):
    for i, s_ in enumerate(lines):
        g.text(s_, x, y + i * size * 1.08, size, (cols or [YEL] * 9)[i], 900, "lm", ow=size * 0.2)
T = 3.0
# 1
g = G(); g.clear(); stars(g, T); earth(g, 1740, 170, 110); moon_ground(g, 820)
g.circ(1330, 560, 520, (90, 215, 240), 0.10); g.circ(1330, 560, 330, (90, 215, 240), 0.12)
house(g, 1330, 830, 1.5, ex=0.34, bulge=1, grav=0)
for i in range(8):
    an = i * math.pi / 4 + 0.39; g.arrow(1330 + math.cos(an) * 90, 600 + math.sin(an) * 90, 1330 + math.cos(an) * 330, 600 + math.sin(an) * 330, CYAN, 22)
bloquinho(g, 760, 1010, s=13, eyes="wide", look=1, arm="up")
T2(g, ["EXPLODE,", "NÃO CAI"], y=190, size=170, cols=[YEL, WHITE]); save(g, "thumb1.jpg")
# 2
g = G(); g.clear(); stars(g, T); earth(g, 1700, 200, 130); moon_ground(g, 800)
g.push(1380, 640, 1.0, 6); sack(g, 0, 0, 1.45); g.pop()
tag(g, 1010, 250, "NA LUA", 80, rot=-8)
bloquinho(g, 880, 1000, s=10, eyes="wide", look=1)
T2(g, ["US$ 60", "MILHÕES"], y=230, size=200); save(g, "thumb2.jpg")
# 3
import scenes1
g = G(); g.clear(); stars(g, T, ymax=820); moon_section(g, 820)
X, R, M = 1330, 330, 170
g.cv.save(); g.cv.clipRect(skia.Rect.MakeLTRB(0, 0, W, 820)); g.oval(X, 820, (R + M) * 1.15, R + M, REG); g.oval(X, 820, (R + M) * 1.15, R + M, (150, 154, 164), stroke=8); g.cv.restore()
dome(g, X, 820, R, air=1); press_arrows(g, X, 820, R - 20, n=7, L=90, w=14, T=T)
bloquinho(g, X, 812, s=6.5, space=False)
for i in range(7):
    x0 = 900 + i * 150; g.line(x0 + 120, 20, x0 + 30, 250 + (i % 3) * 30, YEL, 14)
g.line(X - 60, 820 - R, X + 60, 820 - R, WHITE, 8); g.line(X - 60, 820 - R - M, X + 60, 820 - R - M, WHITE, 8)
g.arrow(X, 820 - R - M / 2, X, 820 - R - 4, WHITE, 9, head=26); g.arrow(X, 820 - R - M / 2, X, 820 - R - M + 4, WHITE, 9, head=26)
T2(g, ["2 m DE", "POEIRA"], y=300, size=190, cols=[WHITE, YEL]); save(g, "thumb3.jpg")
im = Image.new("RGB", (1280 * 3, 720))
for i in range(3): im.paste(Image.open(f"thumb{i+1}.jpg"), (i * 1280, 0))
im.resize((1920, 360)).save("thumbs_sheet.jpg")
