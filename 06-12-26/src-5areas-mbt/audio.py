import numpy as np, soundfile as sf
import r5
from r5 import *
D = DN; SR = 44100; N = int(D * SR); t = np.arange(N) / SR
nar, _ = sf.read("el_cut.wav", dtype="float32")
if nar.ndim > 1: nar = nar.mean(1)
nar = nar / np.abs(nar).max() * 0.89; nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
mixb = nar.copy()
def add(sig, t0, vol=1.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    if j > i: mixb[i:j] += sig[:j - i] * vol
def env(n, a=0.01, r=0.1):
    e = np.ones(n); na = int(a * SR); nr = int(r * SR); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e
rng = np.random.default_rng(56)
# trilha 8-bit própria, instrumental (sem voz)
bpm = 118; beat = 60 / bpm; mus = np.zeros(N)
prog = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
k = 0; tt = 0.0
while tt < D:
    ch = prog[(k // 8) % 4]; note = ch[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]] + 12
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
fade = np.minimum(1, t / 0.2) * np.minimum(1, (D - t) / 1.2); mixb += mus * fade * 0.085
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
def fall(d=0.35):
    tt = np.arange(int(d * SR)) / SR; return np.sign(np.sin(2 * np.pi * (700 - 1400 * tt) * tt)) * 0.5 * env(len(tt), 0.01, 0.1)
def drill(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * (70 + 8 * np.sin(2 * np.pi * 12 * tt)) * tt)) * 0.5 * env(n, 0.05, 0.2)
def gluglu(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (220 + 90 * np.sin(2 * np.pi * 7 * tt)) * tt) * 0.4 * env(n, 0.1, 0.3)
def zap(d=0.3):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * (1200 + 600 * np.sign(np.sin(2 * np.pi * 40 * tt))) * tt)) * 0.4 * env(n, 0.005, 0.1)
for k_ in range(13): add(blip(1320, 0.04), 0.07 + k_ * 0.058, 0.05)       # tarja B: máquina de escrever
for c_ in CUTS: add(whoosh(), c_ - 0.18, 0.2)
for i_ in IMPACTS: add(impact(), i_, 0.45 if i_ in (tAFU, tBURST) else 0.3)
dt = (tULT - tE - 0.3) / 5
for i in range(5): add(blip(660 + 110 * i), tE + 0.2 + dt * i, 0.1)
for t0 in (t1, t2, t3, t4, t5, tCINCO, tFIM, tQUAL, tPIL, tVIG, tLAJ, tPRAZO, tCUSTO, tOBRA, tENE + 0.55): add(pop(), t0, 0.45)
add(fall(), tSEM, 0.12)
add(riser(), tAFU - 0.77, 0.2); add(crack(), tAFU + 0.02, 0.35); add(crack(), tAFU + 0.2, 0.3)
add(drill(), tCOM + 0.1, 0.12)
add(drill(1.2), t3 + 0.15, 0.06)
for i in range(3): add(blip(990), tCAMADAS + 0.3 * i, 0.1)
r0, r1 = tTIRA + 0.05, tROOF - 0.15
for i in range(NROWS): add(blip(520 + 28 * i, 0.05), r0 + (r1 - r0) * i / NROWS, 0.07)
add(impact(), t5 + 0.85, 0.2); add(gluglu(), tAGUA, 0.08); add(zap(), tENE, 0.08)
add(riser(0.6), tFIM - 0.62, 0.15)
for i in range(5): add(blip(700 + 90 * i), tFAC + 0.22 * i, 0.09)
i = 0; tt = tESC
while tt < tQUAL: add(blip(1100, 0.03), tt, 0.06); tt += 0.2
add(riser(tBURST - tPULSE0), tPULSE0, 0.2)
sf.write("mix.wav", mixb.astype(np.float32), SR)
print("ok", float(np.abs(mixb).max()))
