import json, re
from texts import T
NUM = {"noventa e quatro":"94","mil oitocentos e trinta":"1830","mil novecentos e vinte e nove":"1929","quase mil e novecentos anos":"quase 1.900 anos",
 "quarenta e três metros":"43 metros","cem casas":"100 casas","nove em cada dez":"9 em cada 10","quatro em cada cem":"4 em cada 100","cem metros":"100 metros",
 "seiscentos graus":"600 graus","oito por cento":"8%","três motivos":"3 motivos"}
raw = open("status.json").read()
st = json.loads(raw[raw.index("{"):])
media = st["media"]
res = {}; GAP = 1.2; off = 0.0; urls = {}
for k in sorted(T):
    m = [x for x in media if x["prompt"].strip() == T[k].strip()]
    assert len(m) == 1, (k, len(m))
    m = m[0]; words = [w for w in m["words"] if w.get("type", "word") == "word"]
    sents = [s.strip() for s in re.split(r"(?<=[\.\?\!:])\s+", T[k]) if s.strip()]
    assert sum(len(s.split()) for s in sents) == len(words), (k, sum(len(s.split()) for s in sents), len(words))
    i = 0; S = []
    for s in sents:
        n = len(s.split()); ws = words[i:i+n]; i += n
        disp = s
        for kk in sorted(NUM, key=len, reverse=True): disp = disp.replace(kk, NUM[kk])
        S.append({"text": disp, "start": round(off + ws[0]["start"], 3), "end": round(off + ws[-1]["end"], 3),
                  "words": [[w["text"], round(off + w["start"], 3), round(off + w["end"], 3)] for w in ws]})
    dur = m["duration_secs"]
    res[k] = {"offset": round(off, 3), "dur": dur, "sents": S}
    urls[k] = m["url"]
    off += dur + GAP
res["total"] = round(off - GAP + 1.5, 3)
json.dump(res, open("timeline.json", "w"), ensure_ascii=False, indent=1)
json.dump(urls, open("urls.json", "w"), indent=1)
print("total", res["total"])
for k in sorted(T):
    print(k, res[k]["offset"], res[k]["dur"], len(res[k]["sents"]))
    for j, s in enumerate(res[k]["sents"]): print("  ", j, round(s["start"]-res[k]["offset"],2), round(s["end"]-res[k]["offset"],2), s["text"][:70])
