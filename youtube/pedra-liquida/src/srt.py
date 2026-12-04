import json, re
TL = json.load(open("timeline.json"))
def fmt(t): h = int(t // 3600); mnt = int(t % 3600 // 60); s = t % 60; return f"{h:02d}:{mnt:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
def wrap(s):
    if len(s) <= 42: return s
    ws = s.split(); best = None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:])
        if len(a) <= 42 and len(b) <= 42 and (best is None or abs(len(a) - len(b)) < best[0]): best = (abs(len(a) - len(b)), a + "\n" + b)
    return best[1] if best else s
cues = []
for k in sorted(x for x in TL if x != "total"):
    for s in TL[k]["sents"]:
        txt = s["text"]; parts = [txt]
        if len(txt) > 72:
            ws = txt.split(); parts = []; cur = ""
            for w in ws:
                if len(cur) + len(w) + 1 > 68 or (cur.endswith(",") and len(cur) > 40): parts.append(cur); cur = w
                else: cur = (cur + " " + w).strip()
            if cur: parts.append(cur)
        tot = sum(len(p) for p in parts); t = s["start"]; dur = s["end"] - s["start"]
        for p in parts:
            d = dur * len(p) / tot; cues.append((t, t + d, wrap(p))); t += d
if cues[-1][1] - cues[-1][0] < 1: cues[-1] = (cues[-1][0], cues[-1][0] + 1.0, cues[-1][2])
out = []
for i, (a, b, t) in enumerate(cues):
    b = min(b + 0.15, cues[i + 1][0]) if i + 1 < len(cues) else b + 0.3
    out.append(f"{i + 1}\n{fmt(a)} --> {fmt(b)}\n{t}\n")
open("pedra-liquida.srt", "w").write("\n".join(out))
print(len(cues), max(len(l) for c in cues for l in c[2].split("\n")))
