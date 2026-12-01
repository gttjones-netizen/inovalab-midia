import sys, subprocess
from lib2 import *
import scenes1, scenes2
SC = {k: getattr(scenes1, "sc_" + k, None) or getattr(scenes2, "sc_" + k) for k in CH}
TITLES = {"c1": ("PROBLEMA 1 DE 5", "O AR EMPURRA"), "c2": ("PROBLEMA 2 DE 5", "O QUE VEM DE CIMA"), "c3": ("PROBLEMA 3 DE 5", "O MATERIAL"),
          "c4": ("PROBLEMA 4 DE 5", "O AMBIENTE"), "c6": ("PROBLEMA 5 DE 5", "O SOLO"), "c7": ("", "DÁ PRA FAZER?")}
LOGO = skia.Image.open(f"{D}/logo_icon.png")
def locate(T):
    k = CH[0]
    for c in CH:
        if OFF[c] <= T: k = c
    return k, T - OFF[k]
def frame(g, T):
    k, t = locate(T)
    n = g.cv.save(); g.clear(); SC[k](g, t, T); g.cv.restoreToCount(n)
    for c in CH[1:]:
        d = abs(T - OFF[c])
        if d < 0.3: g.rect(0, 0, W, H, BLK, 1 - d / 0.3)
    if k in TITLES and 0.25 < t < 3.6:
        a = seg(t, 0.25, 0.6) * (1 - seg(t, 3.2, 3.6)); top, name = TITLES[k]
        w = max(g.tw(name, 54), g.tw(top, 30)) + 70; x = 40 - (1 - a) * 60
        g.rect(x, 40, w, 130 if top else 92, (12, 16, 28), 0.92 * a, r=18); g.rect(x, 40, 10, 130 if top else 92, YEL, a, r=4)
        if top: g.text(top, x + 36, 76, 30, YEL, 800, "lm", a, ol=None)
        g.text(name, x + 36, 126 if top else 86, 54, WHITE, 900, "lm", a, ol=None)
    hh = 60; ww = LOGO.width() * hh / LOGO.height()
    g.cv.drawImageRect(LOGO, skia.Rect.MakeXYWH(36, H - 36 - hh, ww, hh), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=0.9))
    g.text("@inovalab_projetos", 36 + ww + 16, H - 36 - hh / 2, 32, WHITE, 800, "lm", 0.9, ow=5)
    if T > TOTAL - 0.6: g.rect(0, 0, W, H, BLK, (T - (TOTAL - 0.6)) / 0.6)
    return g.array()

if __name__ == "__main__":
    g = G(); mode = sys.argv[1]
    if mode == "sheet":
        from PIL import Image, ImageDraw
        ts = [float(x) for x in sys.argv[2].split(",")]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        tw, th = 640, 360; rows = (len(ts) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, rows * th))
        for i, T in enumerate(ts):
            im = Image.fromarray(frame(g, T)[:, :, :3]).resize((tw, th), Image.LANCZOS)
            ImageDraw.Draw(im).text((8, 6), f"{T:.1f}s {locate(T)[0]}", fill=(255, 80, 80))
            sh.paste(im, ((i % cols) * tw, (i // cols) * th))
        sh.save(sys.argv[3])
    elif mode == "one":
        from PIL import Image
        Image.fromarray(frame(g, float(sys.argv[2]))[:, :, :3]).save(sys.argv[3])
    else:
        a = int(sys.argv[2]); b = int(TOTAL * FPS) if sys.argv[3] == "FIM" else int(sys.argv[3])
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", sys.argv[4]], stdin=subprocess.PIPE)
        for f in range(a, b):
            ff.stdin.write(frame(g, f / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print("ok", a, b)
