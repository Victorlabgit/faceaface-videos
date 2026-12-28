# Variante de gen_solo.py (28/12/2026) : debit de voix fixe (RATE, defaut +22 %), sans acceleration automatique au-dela de 68 s.
# Sert au test de duree (solo de 70-75 s au meme debit que la formule).
"""Usage: RATE=22 DUELS=solo/x.json python3 gen_solo_rythme.py <id>  -> out/<id>/timeline.json, vo.wav"""
import certifi, os, sys, json, asyncio, subprocess
certifi.where = lambda: os.path.expanduser('~/.ccr/ca-bundle.crt')
import edge_tts

D = os.path.dirname(os.path.abspath(__file__))
did = sys.argv[1]
cfg = next(c for c in json.load(open(os.environ.get("DUELS", os.path.join(D, "solo", "mel.json")))) if c["id"] == did)
OUT = os.path.join(D, "out", did); os.makedirs(os.path.join(OUT, "tts"), exist_ok=True)
script = [{"id": "hook", "s": cfg["hook"]}]
script += [{"id": f"m{i}", "s": m["s"]} for i, m in enumerate(cfg["mesures"])]
script += [{"id": "proof", "s": cfg["proof"]["s"]}, {"id": "outro", "s": cfg["outro"]["s"]}]
GAP_S, GAP_SCENE, LEAD = 0.05, 0.12, 0.1

def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).decode())

async def gen(text, path, rate):
    words = []
    c = edge_tts.Communicate(text, "fr-FR-HenriNeural", rate=rate, boundary="WordBoundary")
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "t": ch["offset"]/1e7, "d": ch["duration"]/1e7})
    return words

async def build(rate):
    t = LEAD; timeline = []; parts = []
    for sc in script:
        scene = {"id": sc["id"], "start": t, "sentences": []}
        for i, s in enumerate(sc["s"]):
            p = os.path.join(OUT, "tts", f"{sc['id']}_{i}.mp3")
            words = await gen(s, p, rate); d = dur(p)
            scene["sentences"].append({"text": s, "start": t, "dur": d,
                "words": [{"w": w["w"], "t": t + w["t"]} for w in words]})
            parts.append((p, t)); t += d + GAP_S
        t += GAP_SCENE - GAP_S; scene["end"] = t; timeline.append(scene)
    return t + max(1.2, 61.6 - t), timeline, parts

async def main():
    rate = int(os.environ.get("RATE", "22"))
    total, timeline, parts = await build(f"+{rate}%")
    json.dump({"total": total, "scenes": timeline}, open(os.path.join(OUT, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    inputs, filt = [], []
    for k, (p, off) in enumerate(parts):
        inputs += ["-i", p]; ms = int(off*1000)
        filt.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f}[out]")
    subprocess.check_call(["ffmpeg","-y","-loglevel","error",*inputs,"-filter_complex",";".join(filt),"-map","[out]","-ac","2",os.path.join(OUT,"vo.wav")])
    print(did, "TOTAL", round(total, 1), "rate", rate)

asyncio.run(main())
