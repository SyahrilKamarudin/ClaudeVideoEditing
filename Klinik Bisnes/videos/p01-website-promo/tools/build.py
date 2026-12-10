#!/usr/bin/env python3
"""p01: Klinik Bisnes weekly promo (recap Google Flow class + next week: bina website guna AI).

Ril talking head (car, retouched, mirror fixed) with B-roll from his Google Flow and linkbisnes.online
screen recordings, face PIP during B-roll, poster for next week's class, Klinik Bisnes caption style.

Run from the project folder:  SRC=<folder with face.mp4 gflow.mp4 flow.mp4 img.jpg raw_words.json> python3 tools/build.py
"""
import json, os, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(os.environ["SRC"])
W, H = 1080, 1920
TOTAL = 81.0
NAVY, CYAN, CORAL, CREAM = "#14213D", "#1EC8E1", "#FF5A5F", "#F2F0EB"
PIP = (60, 470, 860)  # face crop x, y, size in the 1080x1920 face video

# B-roll: (start, end, file, src_start)  -- gflow 10-19 s shows account emails: never used
BROLL = [
    (11.9, 16.3, "gflow", 30.0),
    (16.3, 21.5, "gflow", 0.0),
    (21.5, 27.5, "gflow", 3.6),
    (27.5, 33.4, "gflow", 44.0),
    (33.4, 39.6, "gflow", 34.3),
    (50.9, 57.1, "flow", 3.0),
    (57.1, 64.0, "flow", 9.0),
    (64.0, 70.6, "flow", 29.0),
    (70.6, 75.7, "flow", 43.0),
]
# headlines: (start, end, line1, line2) ; [word] = cyan
HEAD = [
    (0.3, 7.6, "[265 orang] join", "Klinik Bisnes malam tadi"),
    (7.6, 11.9, "Kelas", "[PERCUMA]"),
    (11.9, 16.3, "Video menjual", "[guna AI]"),
    (16.3, 21.5, "Belajar", "[Google Flow]"),
    (21.5, 27.5, "Mula dari", "[skrip]"),
    (27.5, 33.4, "Storyboard &amp;", "[setup Flow]"),
    (33.4, 39.6, "Siap", "[video menjual]"),
    (39.6, 44.3, "Edit video guna", "[Claude]"),
    (50.9, 57.1, "Bina [website]", "guna AI"),
    (57.1, 64.0, "Siap [publish]", "online"),
    (64.0, 70.6, "Siap dengan", "[subdomain]"),
    (70.6, 75.7, "Beratus orang", "[setiap minggu]"),
]
POSTER = [(44.3, 50.9, "MINGGU DEPAN"), (75.7, TOTAL, "JOIN PERCUMA")]
FIX = {"cloud": "Claude", "Cloud": "Claude", "sub": "", "domain": "subdomain", "Oii": "Oi", "attend,": "attend,"}


def sh(*a):
    subprocess.run(a, check=True)


def media():
    m = ROOT / "assets/media"
    m.mkdir(parents=True, exist_ok=True)
    enc = ["-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    sh("ffmpeg", "-v", "error", "-y", "-i", str(SRC / "face.mp4"), "-t", str(TOTAL), "-vf", "fps=30", *enc, str(m / "face.mp4"))
    x, y, s = PIP
    for i, (a, b, f, st) in enumerate(BROLL):
        d = b - a
        # status bar and nav bar cropped; fitted to full height over a blurred copy
        vf = (f"crop=iw:ih-90:0:42,split[s1][s2];[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,"
              f"eq=brightness=-0.25[bg];[s2]scale=-2:{H}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,setsar=1")
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{st}", "-t", f"{d:.2f}", "-i", str(SRC / f"{f}.mp4"), "-filter_complex", vf, *enc, str(m / f"br{i}.mp4"))
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-t", f"{d:.2f}", "-i", str(SRC / "face.mp4"), "-vf",
           f"crop={s}:{s}:{x}:{y},scale=320:320,fps=30,setsar=1", *enc, str(m / f"pip{i}.mp4"))
    sh("cp", str(SRC / "img.jpg"), str(m / "poster.jpg"))
    # voice + quiet lo-fi bed under it
    v = ROOT / "assets/voice"
    v.mkdir(exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", "-i", str(SRC / "face.mp4"), "-i", str(m / "music.mp3"), "-filter_complex",
       f"[0:a]atrim=0:{TOTAL},highpass=f=90,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,loudnorm=I=-15:TP=-2:LRA=11[v];"
       f"[1:a]atrim=0:{TOTAL},loudnorm=I=-33:TP=-9,afade=t=in:d=1,afade=t=out:st={TOTAL - 2}:d=2[mu];"
       f"[v][mu]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[o]",
       "-map", "[o]", "-ar", "44100", "-b:a", "192k", str(v / "mix.mp3"))
    sfx = ROOT / "assets/sfx"
    sfx.mkdir(exist_ok=True)
    for f in ("pop", "whoosh-short"):
        sh("cp", str(ROOT.parents[2] / "Poket Bisnes/videos/02-invoice/assets/sfx" / f"{f}.mp3"), str(sfx / f"{f}.mp3"))


def words():
    ws = [w for s in json.load(open(SRC / "raw_words.json")) for w in s["words"]]
    out = []
    for i, w in enumerate(ws):
        t = w["w"]
        core = re.sub(r"[.,?!]+$", "", t)
        tail = t[len(core):]
        if core == "sub" and i + 1 < len(ws) and ws[i + 1]["w"].startswith("domain"):
            continue
        if core in FIX:
            core = FIX[core]
        t = core + tail
        if out and t.startswith("-"):
            out[-1] = dict(out[-1], w=out[-1]["w"] + t, e=w["e"])
        elif t.strip(".,?! "):
            out.append({"w": t, "s": w["s"], "e": w["e"]})
    return out


def groups():
    ws, gs, cur = words(), [], []
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if len(cur) >= 4 or (len(cur) >= 2 and re.search(r"[.?!,]$", w["w"])) or nxt is None or nxt["s"] - w["e"] > 0.5:
            end = nxt["s"] - 0.02 if (nxt and nxt["s"] - w["e"] <= 0.5) else w["e"] + 0.3
            gs.append({"s": cur[0]["s"], "e": min(end, TOTAL), "words": cur})
            cur = []
    return gs


def hl(t):
    return re.sub(r"\[(.+?)\]", r'<span class="k">\1</span>', t)


def overlay_comp():
    body, js = [], []
    for i, (a, b, l1, l2) in enumerate(HEAD):
        body.append(f'<div id="h{i}" class="clip hd" data-start="{a}" data-duration="{b - a:.2f}"><div class="hbox"><div id="h{i}a" class="l1">{hl(l1)}</div><div id="h{i}b" class="l2">{hl(l2)}</div></div></div>')
        js.append(f'tl.fromTo("#h{i}a",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{a:.2f});')
        js.append(f'tl.fromTo("#h{i}b",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{a + 0.12:.2f});')
    for i, (a, b, tag) in enumerate(POSTER):
        end = i == len(POSTER) - 1
        extra = ('<div id="p1bio" class="bio">LINK DI BIO</div><div id="p1arr" class="arr">&#8595;</div>' if end else "")
        body.append(f'<div id="p{i}" class="clip pwrap" data-start="{a}" data-duration="{b - a:.2f}"><div class="dim"></div>'
                    f'<div id="p{i}t" class="ptag">{tag}</div><div id="p{i}c" class="pcard"><img src="assets/media/poster.jpg" alt="Klinik Bisnes poster"></div>{extra}</div>')
        js.append(f'tl.fromTo("#p{i}t",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{a:.2f});')
        js.append(f'tl.fromTo("#p{i}c",{{opacity:0,scale:0.7,rotation:-4}},{{opacity:1,scale:1,rotation:0,duration:0.5,ease:"back.out(1.6)"}},{a + 0.1:.2f});')
        if end:
            js.append(f'tl.fromTo("#p1bio",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2.4)"}},{a + 0.6:.2f});')
            js.append(f'tl.fromTo("#p1arr",{{y:0}},{{y:18,duration:0.45,yoyo:true,repeat:9,ease:"sine.inOut"}},{a + 0.9:.2f});')
    for i, (a, b, *_ ) in enumerate(BROLL):
        js.append(f'tl.fromTo("#pp{i}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{a + 0.05:.2f});')
        js.append(f'tl.to("#pp{i}",{{opacity:0,duration:0.12}},{b - 0.12:.2f});')
    pips = "".join(f'<div id="pp{i}" class="pip"><video id="pv{i}" class="clip" src="assets/media/pip{i}.mp4" '
                   f'data-start="{a}" data-duration="{b - a:.2f}" data-track-index="5" muted playsinline></video></div>' for i, (a, b, *_) in enumerate(BROLL))
    return f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:'Poppins',sans-serif;}}
.hd{{position:absolute;left:60px;right:60px;top:230px;text-align:center;z-index:6;}}
.l1{{color:#fff;font-weight:700;font-size:58px;line-height:1.15;text-shadow:0 4px 18px rgba(0,0,0,0.75),0 0 3px rgba(0,0,0,0.9);}}
.l2{{color:#fff;font-weight:800;font-size:84px;line-height:1.08;letter-spacing:-1px;text-shadow:0 6px 22px rgba(0,0,0,0.75),0 0 3px rgba(0,0,0,0.9);}}
.k{{color:#7DEBFA;}}
.hbox{{display:inline-block;background:rgba(20,33,61,0.80);padding:18px 40px 22px;border-radius:30px;box-shadow:0 14px 40px rgba(0,0,0,0.35);}}
.pip{{position:absolute;left:720px;top:1110px;width:320px;height:320px;border-radius:50%;overflow:hidden;border:8px solid {CYAN};
  box-shadow:0 16px 40px rgba(0,0,0,0.5);background:#000;z-index:7;opacity:0;}}
.pip video{{display:block;width:100%;height:100%;object-fit:cover;}}
.pwrap{{position:absolute;inset:0;z-index:8;}}
.dim{{position:absolute;inset:0;background:rgba(10,18,36,0.72);}}
.ptag{{position:absolute;left:0;right:0;top:250px;text-align:center;}}
.ptag{{color:{CREAM};font-weight:800;font-size:64px;letter-spacing:3px;}}
.pcard{{position:absolute;left:110px;top:370px;width:860px;height:860px;border-radius:34px;overflow:hidden;border:6px solid #fff;box-shadow:0 30px 80px rgba(0,0,0,0.6);}}
.pcard img{{display:block;width:100%;height:100%;object-fit:cover;}}
.bio{{position:absolute;left:330px;top:1265px;width:420px;text-align:center;background:{CYAN};color:{NAVY};font-weight:800;font-size:54px;padding:12px 0;border-radius:50px;}}
.arr{{position:absolute;left:0;right:0;top:1360px;text-align:center;color:{CYAN};font-size:60px;font-weight:800;}}
</style>
<div id="root" data-composition-id="overlay" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
{pips}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {TOTAL});
window.__timelines["overlay"] = tl;
</script>
</template>
"""


def captions_comp():
    gs, js = [], []
    for g, cap in enumerate(groups()):
        du = max(0.1, cap["e"] - cap["s"])
        spans = "".join(f'<span id="cw{g}-{k}" class="cw">{w["w"]}</span> ' for k, w in enumerate(cap["words"]))
        top = 1560 if any(a <= cap["s"] < b for a, b, _ in POSTER) else 1480
        gs.append(f'<div id="cg{g}" class="clip cg" data-start="{cap["s"]:.2f}" data-duration="{du:.2f}" style="top:{top}px" data-layout-allow-caption-zone>{spans}</div>')
        for k, w in enumerate(cap["words"]):
            js.append(f'tl.fromTo("#cw{g}-{k}",{{color:"#FFFFFF"}},{{color:"{CYAN}",duration:0.05}},{w["s"]:.2f});')
            nxt = cap["words"][k + 1]["s"] if k + 1 < len(cap["words"]) else cap["s"] + du - 0.02
            js.append(f'tl.to("#cw{g}-{k}",{{color:"#FFFFFF",duration:0.05}},{max(w["s"] + 0.06, nxt - 0.03):.2f});')
    return f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:'Poppins',sans-serif;}}
.cg{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:900px;text-align:center;background:rgba(20,33,61,0.82);
  padding:12px 32px 16px;border-radius:26px;font-size:58px;font-weight:800;line-height:1.18;color:#fff;z-index:9;}}
.cw{{color:#fff;}}
</style>
<div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(gs)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {TOTAL});
window.__timelines["captions"] = tl;
</script>
</template>
"""


def index_html():
    vids = [f'      <video id="face" class="clip full" src="assets/media/face.mp4" data-start="0" data-duration="{TOTAL}" data-track-index="0" muted playsinline style="z-index:1"></video>']
    for i, (a, b, *_ ) in enumerate(BROLL):
        vids.append(f'      <video id="br{i}" class="clip full" src="assets/media/br{i}.mp4" data-start="{a}" data-duration="{b - a:.2f}" data-track-index="1" muted playsinline style="z-index:2"></video>')
    ev = [("pop", a + 0.12, 0.3) for a, *_ in HEAD] + [("whoosh-short", max(0, a - 0.1), 0.3) for a, *_ in BROLL] + [("pop", a + 0.1, 0.4) for a, *_ in POSTER]
    ev.sort(key=lambda e: e[1])
    au = [f'      <audio id="mix" class="clip" src="assets/voice/mix.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="1"></audio>']
    lanes = []
    for i, (n, t, v) in enumerate(ev):
        d = 0.57 if n == "whoosh-short" else 0.6
        lane = next((k for k, e in enumerate(lanes) if e <= t), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = t + d
        au.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t:.2f}" data-duration="{d}" data-track-index="{6 + lane}" data-volume="{v}"></audio>')
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@700;800&display=swap" rel="stylesheet">
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #main {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .full {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
      <div id="overlay" data-composition-id="overlay" data-composition-src="compositions/overlay.html" data-start="0" data-duration="{TOTAL}"
        data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}"
        data-track-index="4" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:9"></div>
{chr(10).join(au)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def main():
    import sys
    if "--no-media" not in sys.argv:
        media()
    (ROOT / "compositions").mkdir(exist_ok=True)
    (ROOT / "compositions/overlay.html").write_text(overlay_comp())
    (ROOT / "compositions/captions.html").write_text(captions_comp())
    (ROOT / "index.html").write_text(index_html())
    print("ok", TOTAL, len(groups()), "caption groups")


if __name__ == "__main__":
    main()
