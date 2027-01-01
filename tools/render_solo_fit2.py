# Variante de render_solo_fit.py (01/01/2027) : reduit aussi la police d'un titre (.mtitle) qui touche l'icone.
# render_solo_fit.py : variante de render_solo_tpl.py (21/12/2026) : comme render_solo_tpl.py (gabarit choisi par TEMPLATE, defaut solo.html),
# mais reduit la police d'une valeur (.val) qui deborde de sa carte (mots en capitales larges : AMENDE, EXAMEN...).
"""Usage: python3 render2.py <duel_id> [preview times...]"""
import json, os, subprocess, sys
import numpy as np, wave
from playwright.sync_api import sync_playwright
D = os.path.dirname(os.path.abspath(__file__))
did = sys.argv[1]; only = [float(x) for x in sys.argv[2:]]
OUT = os.path.join(D, "out", did)
CFG = next(c for c in json.load(open(os.environ.get("DUELS", os.path.join(D, "duels.json")))) if c["id"] == did)
TL = json.load(open(os.path.join(OUT, "timeline.json")))
FPS = 30

def music(T, path):
    sr = 44100; n = int(T*sr); t = np.arange(n)/sr; bpm = 96; beat = 60/bpm; out = np.zeros(n)
    chords = [[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7],[164.8,207.7,246.9]]; bar = 4*beat
    for i in range(int(T/bar)+1):
        s = int(i*bar*sr); e = min(n, int((i+1)*bar*sr)); tt = t[s:e]-i*bar
        env = np.minimum(1, tt/0.8)*np.minimum(1, (bar-tt)/0.6)
        for f in chords[i % 4]: out[s:e] += 0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*2.003*tt))
    rng = np.random.default_rng(1)
    for k in range(int(T/beat)):
        s = int(k*beat*sr); tt = np.arange(min(int(.25*sr), n-s))/sr
        out[s:s+len(tt)] += 0.5*np.sin(2*np.pi*(55+90*np.exp(-tt*30))*tt)*np.exp(-tt*12)
        h = int((k*beat+beat/2)*sr); Lh = min(int(.05*sr), n-h)
        if Lh > 0: out[h:h+Lh] += 0.06*rng.standard_normal(Lh)*np.exp(-np.arange(Lh)/sr*80)
    out *= np.minimum(1, np.minimum(t/1.5, (T-t)/2.5)); out = out/np.abs(out).max()*0.8
    w = wave.open(path, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.add_init_script(f"window.__TL={json.dumps(TL, ensure_ascii=False)};window.__CFG={json.dumps(CFG, ensure_ascii=False)}")
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.join(D, os.environ.get("TEMPLATE","solo.html"))); pg.evaluate("document.fonts.ready")
    if errs: print("JS ERRORS", errs); sys.exit(1)
    for sc in TL["scenes"]:  # ajuste les valeurs trop larges, scene par scene (valeur finale affichee)
        pg.evaluate(f"seek({sc['end']-0.3})")
        pg.evaluate("""()=>document.querySelectorAll('.val').forEach(v=>{if(v.clientWidth>0&&v.scrollWidth>v.clientWidth){
            const fs=parseFloat(getComputedStyle(v).fontSize);v.style.fontSize=Math.floor(fs*v.clientWidth/v.scrollWidth*0.97)+'px'}})""")
        pg.evaluate("""()=>document.querySelectorAll('.mtitle').forEach(h=>{if(!h.clientWidth)return;const r=document.createRange();r.selectNodeContents(h);
            const w=Math.max(0,...[...r.getClientRects()].map(x=>x.right))-h.getBoundingClientRect().left;
            if(w>716){const fs=parseFloat(getComputedStyle(h).fontSize);h.style.fontSize=Math.floor(fs*716/w)+'px'}})""")
    pg.evaluate("seek(0)")
    if only:
        for t in only:
            pg.evaluate(f"seek({t})"); pg.screenshot(path=os.path.join(OUT, f"prev_{t:05.1f}.png"))
    else:
        n = int(TL["total"]*FPS); vid = os.path.join(OUT, "v.mp4")
        ff = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-",
                               "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",vid], stdin=subprocess.PIPE)
        for f in range(n):  # 1,5 premieres s = ecran noms+VS fixe (miniature TikTok)
            pg.evaluate(f"seek({f/FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=94))
        ff.stdin.close(); ff.wait()
    b.close()
if not only:
    music(TL["total"], os.path.join(OUT, "music.wav"))
    dst = os.path.join(D, "final", CFG["file"] + ".mp4"); os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",os.path.join(OUT,"v.mp4"),"-i",os.path.join(OUT,"vo.wav"),"-i",os.path.join(OUT,"music.wav"),
      "-filter_complex","[1:a]loudnorm=I=-14:TP=-1.5,aresample=44100,apad[v];[2:a]loudnorm=I=-28,aresample=44100,aformat=channel_layouts=stereo,apad[m];[v][m]amix=inputs=2:normalize=0[a]",
      "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{int(TL['total']*FPS)/FPS:.3f}",dst])
    print("DONE", dst)
