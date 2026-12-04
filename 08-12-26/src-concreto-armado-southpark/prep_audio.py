"""Corta as falas pelos tempos das palavras, encurta pausas internas e gera clips.json."""
import subprocess, re, json, sys

SRC = {'N': sys.argv[1], 'CID': sys.argv[2]}
TEMPO = {'N': 1.08, 'CID': float(sys.argv[3]) if len(sys.argv) > 3 else 1.0}
W_N = [("No", .137, .16), ("Brasil", .2, .48), ("a", .56, .6), ("gente", .64, .88), ("não", .96, 1.12), ("monta", 1.24, 1.44), ("a", 1.48, 1.52),
       ("casa.", 1.6, 2.267), ("A", 2.293, 2.32), ("gente", 2.4, 2.64), ("derrama!", 2.72, 3.68),
       ("1:", 7.6, 8.24), ("pedra", 8.36, 8.56), ("líquida", 8.64, 9.04), ("toma", 9.12, 9.36), ("qualquer", 9.44, 9.92), ("forma.", 10.0, 10.88),
       ("2:", 10.96, 11.76), ("o", 11.8, 11.84), ("concreto", 11.92, 12.4), ("aguenta", 12.48, 12.72), ("aperto.", 12.84, 13.6),
       ("O", 13.64, 13.68), ("aço", 13.76, 14.24), ("aguenta", 14.32, 14.64), ("puxão.", 14.72, 15.36)]
W_C = [("3:", .206, .88), ("areia,", .96, 1.6), ("brita", 1.72, 1.92), ("e", 1.947, 1.973), ("pedreiro", 2.0, 2.56), ("tem", 2.64, 2.8),
       ("em", 2.92, 3.04), ("toda", 3.08, 3.28), ("esquina!", 3.36, 4.4)]
LINES = [('N_0', 'N', W_N[0:11]), ('N_1', 'N', W_N[11:17]), ('N_2', 'N', W_N[17:26]), ('CID_0', 'CID', W_C)]
KEEP = 0.09  # pausa interna que sobra

def silences(f, th=-36, d=0.16):
    r = subprocess.run(['ffmpeg', '-i', f, '-af', f'silencedetect=n={th}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    return list(zip(st, en))

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

out = {}
for key, sp, ws in LINES:
    a = max(0, ws[0][1] - .06); b = ws[-1][2] + .12
    raw = f'/home/claude/serie/clips/{key}_raw.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a), '-to', str(b), '-i', SRC[sp], '-ac', '1', '-ar', '44100', raw], check=True)
    L = dur(raw); sil = silences(raw)
    # segmentos a manter
    cuts = []  # (start, end) removidos
    for s, e in sil:
        s = max(0, s); e = min(L, e)
        if s <= 0.01: cuts.append((0, max(0, e - .03)))           # silêncio inicial
        elif e >= L - 0.01: cuts.append((s + .06, L))            # silêncio final
        elif e - s > KEEP + .04: cuts.append((s + KEEP / 2, e - KEEP / 2))
    cuts = [c for c in cuts if c[1] - c[0] > .01]
    keep = []; cur = 0
    for s, e in cuts:
        if s > cur: keep.append((cur, s))
        cur = e
    if cur < L: keep.append((cur, L))
    def remap(t):
        acc = 0
        for s, e in keep:
            if t < s: return acc
            if t <= e: return acc + (t - s)
            acc += e - s
        return acc
    filt = ';'.join(f'[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[s{i}]' for i, (s, e) in enumerate(keep))
    filt += ';' + ''.join(f'[s{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,atempo={TEMPO[sp]},afade=t=in:d=0.01[o]'
    fin = f'/home/claude/serie/clips/{key}.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-filter_complex', filt, '-map', '[o]', '-ar', '44100', fin], check=True)
    D = dur(fin); k = TEMPO[sp]
    words = [dict(w=w, s=round(max(0, remap(s - a)) / k, 3), e=round(min(D, remap(e - a) / k), 3)) for w, s, e in ws]
    out[key] = dict(dur=round(D, 3), words=words)
    print(key, 'raw', round(L, 2), '->', round(D, 2), [(x['w'], x['s']) for x in words])
json.dump(out, open('/home/claude/serie/clips.json', 'w'), ensure_ascii=False)
print('fala total', round(sum(v['dur'] for v in out.values()), 2))
