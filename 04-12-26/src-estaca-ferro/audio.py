import numpy as np, soundfile as sf
from ee import CUTS, IMPACTS, DN, SIGNS, DE
D = DN
SR = 44100; N = int(D * SR); t = np.arange(N) / SR
nar, _ = sf.read("el_cut.wav", dtype="float32")
if nar.ndim > 1: nar = nar.mean(1)
nar = nar / np.abs(nar).max() * 0.89; nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
mix = nar.copy()
def add(sig, t0, vol=1.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); mix[i:j] += sig[:j - i] * vol
def env(n, a=0.01, r=0.1):
    e = np.ones(n); na = int(a * SR); nr = int(r * SR); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e
rng = np.random.default_rng(23)
# trilha 8-bit própria, instrumental
bpm = 126; beat = 60 / bpm; mus = np.zeros(N)
prog = [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
k = 0; tt = 0.0
while tt < D:
    ch = prog[(k // 8) % 4]; note = ch[[0, 2, 1, 2, 0, 1, 2, 1][k % 8]] + 12
    n = int(beat / 2 * SR); x = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * f(note) * x)) * 0.5 * np.exp(-x * 9)
    if k % 8 == 0:
        nb = int(beat * 4 * SR); xb = np.arange(nb) / SR; bass = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * f(ch[0] - 12) * xb)) * 0.8 * env(nb, 0.01, 0.3)
        i = int(tt * SR); j = min(N, i + nb); mus[i:j] += bass[:j - i]
    if k % 2 == 0:
        nh = int(0.03 * SR); hh = rng.standard_normal(nh) * np.exp(-np.arange(nh) / SR * 120) * 0.25
        i = int(tt * SR); j = min(N, i + nh); mus[i:j] += hh[:j - i]
    i = int(tt * SR); j = min(N, i + n); mus[i:j] += sq[:j - i]; tt += beat / 2; k += 1
mus = np.convolve(mus, np.ones(6) / 6, "same")
fade = np.minimum(1, t / 0.2) * np.minimum(1, (D - t) / 1.2); mix += mus * fade * 0.085
def whoosh():
    n = int(0.4 * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(8) / 8, "same"); x = x - np.convolve(x, np.ones(60) / 60, "same"); return x * env(n, 0.2, 0.2)
def impact():
    n = int(0.5 * SR); x = np.cumsum(rng.standard_normal(n)); x = x - np.convolve(x, np.ones(2000) / 2000, "same"); x /= np.abs(x).max(); tt = np.arange(n) / SR
    return (x * 0.7 + np.sin(2 * np.pi * (90 - 60 * tt) * tt) * 0.8) * np.exp(-tt * 8)
def blip(fr=880, d=0.08):
    tt = np.arange(int(d * SR)) / SR; return np.sign(np.sin(2 * np.pi * fr * tt)) * np.exp(-tt * 30)
def pop():
    tt = np.arange(int(0.12 * SR)) / SR; return 0.6 * np.sin(2 * np.pi * 880 * tt) * np.exp(-40 * tt)
def crack():
    n = int(0.25 * SR); return rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 18)
def riser(d=0.75):
    tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (180 + 520 * tt) * tt) * np.linspace(0, 1, len(tt))
def saw(d=0.6):   # serra cortando ferro (ruído agudo modulado)
    n = int(d * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, "same")
    return x * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 30 * tt))) * env(n, 0.02, 0.15)
def drill(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * (70 + 8 * np.sin(2 * np.pi * 12 * tt)) * tt)) * 0.5 * env(n, 0.05, 0.2)
def gluglu(d=2.2):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (220 + 90 * np.sin(2 * np.pi * 7 * tt)) * tt) * 0.4 * env(n, 0.1, 0.3)
add(whoosh(), 0.0, 0.25)                               # tarja D entra
add(whoosh(), 1.5, 0.2)                                # tarja sai
for c in CUTS: add(whoosh(), c - 0.18, 0.2)
for i_ in IMPACTS: add(impact(), i_, 0.45)
add(crack(), 17.85, 0.35); add(crack(), 18.05, 0.3)
add(riser(), 17.85 - 0.77, 0.2); add(riser(0.9), 37.89 - 0.92, 0.2)
for (t0, *_r) in SIGNS: add(pop(), t0, 0.5)
add(pop(), 17.85, 0.5); add(pop(), 37.89, 0.5); add(pop(), 38.85, 0.45)
add(drill(), 6.44, 0.12); add(gluglu(), 7.35, 0.08)
for k_ in range(5): add(blip(990), 22.55 + 0.19 * k_, 0.1)
for k_ in range(13): add(blip(1320, 0.05), 23.44 + k_ * 0.089, 0.07)
add(saw(), 29.85, 0.22)
add(pop(), 4.32, 0.4)
sf.write("mix.wav", mix.astype(np.float32), SR)
print("ok")
