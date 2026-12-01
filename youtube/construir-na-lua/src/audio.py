import numpy as np, sys
sys.argv = sys.argv[:1]
from lib2 import OFF, S, E, Wd, CH, TOTAL, TP
from mixer import Mixer, load, SR, ma, whoosh, pop, riser
rng = np.random.default_rng(5)
def at(k, i, d=0.0): return OFF[k] + S(k, i) + d
def wt(k, i, w, d=0.0, nth=0): return OFF[k] + Wd(k, i, w, nth) + d
def tt(d): return np.arange(int(d * SR)) / SR
def boom(d=1.6):
    t = tt(d); f = 70 * np.exp(-2.2 * t) + 32
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-2.6 * t); n = rng.standard_normal(len(t)); n = ma(n, 60) * np.exp(-9 * t) * 3
    return x + n
def hiss(d=1.6):
    n = rng.standard_normal(int(d * SR)); n = n - ma(n, 24); n = ma(n, 4); return n * np.hanning(len(n)) ** 0.6
def rumble(d=2.6):
    n = np.cumsum(rng.standard_normal(int(d * SR))); n -= ma(n, 3000); n = ma(n, 220); return n / np.abs(n).max() * np.hanning(len(n))
def hum(d=2.4):
    t = tt(d); return (np.sin(2 * np.pi * 174 * t) + 0.5 * np.sin(2 * np.pi * 348 * t) + 0.25 * np.sin(2 * np.pi * 696 * t)) * (0.75 + 0.25 * np.sin(2 * np.pi * 11 * t)) * np.hanning(len(t)) ** 0.5
def clank():
    t = tt(0.16); return (np.sin(2 * np.pi * 640 * t) + 0.6 * np.sin(2 * np.pi * 1130 * t) + 0.4 * np.sin(2 * np.pi * 1730 * t)) * np.exp(-34 * t)
def thud():
    t = tt(0.22); return np.sin(2 * np.pi * (120 * np.exp(-9 * t) + 55) * t) * np.exp(-18 * t)

def pad(dur, chords, bar=8.0, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); out = np.zeros(n, np.float32); t = np.arange(n) / SR
    i = 0; pos = 0.0
    while pos < dur:
        ch = chords[i % len(chords)]; a = int(pos * SR); b = min(n, int((pos + bar + 2.5) * SR)); tl = t[: b - a]
        env = np.clip(tl / 2.5, 0, 1) * np.clip((bar + 2.5 - tl) / 2.5, 0, 1)
        x = np.zeros(b - a, np.float32)
        for f in ch:
            for det, g in ((-0.35, 0.5), (0.0, 1.0), (0.4, 0.5)):
                x += g * np.sin(2 * np.pi * (f + det) * tl + r.uniform(0, 6.28)) * (0.8 + 0.2 * np.sin(2 * np.pi * r.uniform(0.07, 0.2) * tl))
            x += 0.18 * np.sin(2 * np.pi * 2 * f * tl)
        out[a:b] += (x * env)[: b - a]
        for j in range(int(bar / 2)):                       # notas soltas, bem suaves
            f = ch[r.integers(0, len(ch))] * 2; p0 = int((pos + j * 2 + r.uniform(0, 0.3)) * SR); tn = tt(1.6)
            note = 0.9 * np.sin(2 * np.pi * f * tn) * np.exp(-2.6 * tn) * np.clip(tn / 0.02, 0, 1)
            if p0 + len(note) < n: out[p0:p0 + len(note)] += note
        pos += bar; i += 1
    return out / np.abs(out).max() * 0.8
A2, C3, D3, E3, F3, G3, A3, B3, C4, D4, E4, G4 = 110.0, 130.81, 146.83, 164.81, 174.61, 196.0, 220.0, 246.94, 261.63, 293.66, 329.63, 392.0

m = Mixer(TOTAL)
m.voice(load("narr/narracao.wav"), 0.0)
tb = wt("c0", 1, "explodir", 0.25)
ev = [(boom(), tb, "hit"), (hiss(2.2), tb + 0.2, "amb"),
      (hiss(2.0), at("c1", 2, 1.4), "amb"), (rumble(2.0), at("c1", 5, 0.4), "amb"),
      (thud(), at("c2", 2, 1.2), "hit"), (thud(), at("c2", 2, 2.0), "hit"), (rumble(3.0), at("c2", 4, 0.4), "amb"),
      (hiss(2.4), at("c3", 3, 2.0), "amb"), (hum(2.6), wt("c3", 5, "derreter", -0.4), "amb"), (hum(4.5), at("c3", 6, 0.6), "amb"), (hum(5.0), at("c3", 7, 0.3), "amb"),
      (hiss(3.0), at("c4", 0, 0.2), "amb"), (rumble(2.2), at("c4", 8, 0.1), "amb"),
      (rumble(4.5), at("c5", 0, 0.0), "hit"), (rumble(4.0), at("c5", 3, 0.3), "amb"), (hiss(3.0), wt("c5", 4, "trincar", 0.5), "amb"),
      (rumble(3.0), at("c6", 4, 0.0), "amb"),
      (hum(4.0), at("c7", 5, 0.4), "amb"), (rumble(2.4), wt("c7", 5, "pista", 1.0), "amb")]
for i in range(4): ev.append((clank(), at("c6", 1, 0.55 * (i + 1) - 0.02), "hit"))
for i in range(4): ev.append((clank(), at("c6", 5, 0.5 + i * 0.7), "hit"))
for x, t, kd in ev: m.sfx(x, t, kd)
for k in CH[1:]: m.sfx(whoosh(0.7), OFF[k] - 0.35, "trans")
pops = [wt("c0", 5, "2028"), wt("c1", 2, "10"), wt("c2", 1, "200"), wt("c2", 3, "enterrar"), wt("c3", 2, "US$", 0.9), wt("c3", 4, "regolito"),
        wt("c4", 6, "120"), wt("c5", 1, "5,5"), wt("c6", 5, "50", 0.6), wt("c6", 9, "primeiro"), wt("c7", 0, "Dá.", 0), wt("c7", 7, "cabeça")]
for t in pops: m.sfx(riser(), t - 0.8, "trans"); m.sfx(pop(), t, "ui")
half = OFF["c4"]
m.music(pad(half + 3, [[A2, E3, A3, C4], [F3 / 2, C3, F3, A3], [C3, G3, C4, E4], [G3 / 2, D3, G3, B3]], seed=1), 0, half + 0.6)
m.music(pad(TOTAL - half + 3, [[C3, G3, C4, E4], [A2, E3, A3, C4], [F3 / 2, C3, F3, A3], [G3 / 2, D3, G3, D4]], bar=7.0, seed=2), half - 0.6, TOTAL)
m.render("mix.wav")
# conferência: pior trecho de SFX vs voz
