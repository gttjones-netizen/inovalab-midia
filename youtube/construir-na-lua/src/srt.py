import json
TP = json.load(open("narr/tempos.json", encoding="utf-8"))
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"
def wrap(ws):
    txt = " ".join(ws)
    if len(txt) <= 42: return txt
    best = None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        if len(a) <= 42 and len(b) <= 42 and (best is None or abs(len(a) - len(b)) < best[0]): best = (abs(len(a) - len(b)), a + "\n" + b)
    return best[1] if best else txt
out = []; n = 1
for f in TP["falas"]:
    cur = []
    for p in f["palavras"]:
        if cur and len(" ".join(x["w"] for x in cur + [p])) > 78:
            out.append(cur); cur = []
        cur.append(p)
        if p["w"][-1] in ".?!" and len(" ".join(x["w"] for x in cur)) > 30: out.append(cur); cur = []
    if cur: out.append(cur)
with open("lua.srt", "w", encoding="utf-8") as fo:
    for i, c in enumerate(out):
        end = c[-1]["end"] + 0.25
        if i + 1 < len(out): end = min(end, out[i + 1][0]["start"] - 0.02)
        fo.write(f"{i+1}\n{ts(c[0]['start'])} --> {ts(end)}\n{wrap([x['w'] for x in c])}\n\n")
print(len(out), max(len(l) for l in open("lua.srt", encoding="utf-8").read().split("\n")))
