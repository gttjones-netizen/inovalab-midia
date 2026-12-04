from mixer import *
from scenes import TL, CH, OFF, S, E, WT, OUTRO
TOTAL = TL["total"] + OUTRO; m = Mixer(TOTAL)
rng = np.random.default_rng(7)
def lp(x, win): return ma(x, win)
def fire_s(d=3.0):
    n = int(d * SR); x = lp(np.cumsum(rng.standard_normal(n)) * 0.01, 30); x -= lp(x, 2000)
    x = x / (np.abs(x).max() + 1e-9) * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 5))
    for _ in range(int(d * 9)):
        i = rng.integers(0, n - 400); x[i:i + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * 0.8
    e = np.ones(n); f = int(0.3 * SR); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f); return (x * e).astype(np.float32)
def impact(d=0.9):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * (75 - 30 * t) * t) * np.exp(-5 * t) + 0.5 * lp(rng.standard_normal(len(t)), 12) * np.exp(-14 * t)).astype(np.float32)
def pour(d=2.4):
    n = int(d * SR); x = lp(rng.standard_normal(n), 40); x /= np.abs(x).max(); e = np.hanning(n) ** 0.5; return (x * e).astype(np.float32)
def tap():
    t = np.arange(int(0.07 * SR)) / SR; return (np.sin(2 * np.pi * 300 * t) * np.exp(-60 * t) + 0.3 * rng.standard_normal(len(t)) * np.exp(-90 * t)).astype(np.float32)
def burst():
    t = np.arange(int(0.12 * SR)) / SR; return (lp(rng.standard_normal(len(t)), 4) * np.exp(-35 * t)).astype(np.float32)

for k in CH: m.voice(load(f"aud/{k}.mp3"), OFF(k))
for k in CH[1:]: m.sfx(whoosh(0.7), OFF(k) - 1.0, "trans")
def at(k, t): return OFF(k) + t
def rp(k, t): m.sfx(riser(), at(k, t) - 0.8, "trans"); m.sfx(pop(), at(k, t), "ui")
def p(k, t): m.sfx(pop(), at(k, t), "ui")
# c0
m.sfx(pour(), at("c0", 0.1), "amb"); p("c0", WT("c0", "noventa")); p("c0", S("c0", 3)); rp("c0", WT("c0", "três")); m.sfx(alarm(), at("c0", WT("c0", "pior")), "ui"); rp("c0", WT("c0", "segredo"))
# c1
for w in ("cimento", "areia", "água"): p("c1", WT("c1", w))
p("c1", WT("c1", "pedra", 1)); m.sfx(pour(2.0), at("c1", S("c1", 2)), "amb"); m.sfx(impact(), at("c1", S("c1", 5)), "hit"); rp("c1", WT("c1", "rocha") - 0.2); p("c1", WT("c1", "quarenta"))
# c2
m.sfx(sweep(1.4), at("c2", 0.0), "ui"); p("c2", WT("c2", "prego")); p("c2", WT("c2", "madeira"))
for i in range(4): m.sfx(tap(), at("c2", S("c2", 7) + 0.15 + i * 0.3), "ui")
m.sfx(burst(), at("c2", S("c2", 10) - 0.05), "ui"); m.sfx(impact(0.7), at("c2", S("c2", 10)), "hit"); rp("c2", S("c2", 11) + 1.1)
# c3
rp("c3", 0.1); p("c3", WT("c3", "nove") - 0.2); rp("c3", S("c3", 6))
for w in ("viga", "laje", "arco", "curva"): p("c3", WT("c3", w))
m.sfx(fire_s(1.6) * 0 + pour(1.6), at("c3", WT("c3", "umidade") - 0.3), "amb")
# c4
rp("c4", WT("c4", "mil") - 0.2); rp("c4", S("c4", 4)); m.sfx(alarm(), at("c4", S("c4", 7)), "ui")
# c5
for t0 in (0.2, 3.2, 6.2): m.sfx(fire_s(), at("c5", t0), "amb")
m.sfx(fire_s(), at("c5", S("c5", 7)), "amb"); m.sfx(impact(), at("c5", S("c5", 1) + 1.8), "hit"); rp("c5", S("c5", 6) - 0.1); rp("c5", S("c5", 13))
# c6
m.sfx(impact(), at("c6", WT("c6", "arranca")), "hit"); p("c6", WT("c6", "espaçador")); rp("c6", WT("c6", "oito") - 0.2)
# c7
p("c7", 0.1); p("c7", S("c7", 4)); rp("c7", WT("c7", "inscreve") - 0.2)
m.music(load("aud/m1.mp3"), 0, OFF("c4") - 0.4)
m.music(load("aud/m2.mp3"), OFF("c4") - 1.2, TOTAL)
m.render("mix.wav")
# conferência: pior trecho de SFX vs voz (janelas de 0,5 s)
vo = m.vo; fx = np.zeros(m.N, np.float32)
vref = active_db(vo[np.abs(vo) > 0])
for x, t, kind, trim in m.ev:
    g = 10 ** ((vref + REL[kind] + trim - active_db(x)) / 20); i = int(t * SR); x = x[:m.N - i]; fx[i:i + len(x)] += x * g
w = int(0.5 * SR); n = m.N // w
r = np.sqrt((fx[:n * w].reshape(n, w) ** 2).mean(1)); worst = 20 * np.log10(r.max() + 1e-9)
print(f"pior janela de SFX: {worst - vref:+.1f} dB vs voz (antes do ducking)")
