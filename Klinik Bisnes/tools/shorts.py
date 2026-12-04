#!/usr/bin/env python3
"""Class recording -> TikTok shorts (Klinik Bisnes funnel).

Usage:  python3 tools/shorts.py <clip_id> [--render]
Reads tools/clips.json (one entry per short) and builds videos/<clip_id>/ as a HyperFrames project:
  - screen-share panel cut from the class video (Zoom layout: share area 0..530 x 30..315 of 640x360)
  - class audio for the kept ranges + Ril's own recorded CTA (A/B/C), cleaned and loudness-normalised
  - captions from the Whisper word timings, hook headline, avatar, CTA card
Source paths come from env KELAS_VIDEO and KELAS_WORDS (transcript.json from faster-whisper).
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = os.environ.get("KELAS_VIDEO", "")
WORDS_JSON = os.environ.get("KELAS_WORDS", "")
W, H = 1080, 1920
BLUE, NAVY, CREAM, CYAN, CORAL, INK = "#2B73B4", "#14213D", "#F2F0EB", "#1EC8E1", "#FF5A5F", "#1C1A2E"
GAP = 0.18            # silence kept between ranges
PW, PH = 1080, 960    # screen panel = top half of the frame
CTA = {  # Ril's recorded CTA takes: file, kept ranges (s), card lines
    "A": ("cta_raw1.m4a", [(2.2, 6.45), (8.1, 12.05), (12.95, 18.6)]),
    "B": ("cta_raw2.m4a", [(0.0, 18.75)]),
    "C": ("cta_raw3.m4a", [(0.0, 3.95), (4.4, 9.25), (10.55, 15.5)]),
}
FIX = [  # Whisper -> on-screen spelling
    (r"\b(CET|Chat|chat|Cet|CHAT|check|Check) ?GPT\b", "ChatGPT"), (r"\bChatGPT\b", "ChatGPT"), (r"\bTumpan\b", "tuan puan"),
    (r"\bKlinik Business\b", "Klinik Bisnes"), (r"^Clinic$", "Klinik"), (r"^business$", "Bisnes"), (r"\bklinik bisnis\b", "Klinik Bisnes"), (r"\bKlinik Bisnis\b", "Klinik Bisnes"),
    (r"\bbisnen\b", "bisnes"), (r"\bSpeed ?Office\b", "Speedofis"), (r"\bKosyahri\b", "Coach Syahril"),
    (r"\bgrup\b", "group"), (r"\bleather box\b", "leaderboard"),
]


WORD_FIX = {"overworn": "overwhelmed", "Klas": "Kelas", "nomor": "nombor", "Nomor": "Nombor", "arena.ai": "arena.ai",
            "yaitu": "iaitu", "Okay": "Okey", "okay": "okey", "prom": "prompt", "Prom": "Prompt"}


def sh(*a):
    subprocess.run(a, check=True)


def fix_text(t):
    for a, b in FIX:
        t = re.sub(a, b, t)
    return t


def load_words():
    segs = json.load(open(WORDS_JSON))
    out = []
    for s in segs:
        for w in s["words"]:
            out.append(w)
    return out


def plan(clip):
    """Map kept source ranges to the short's timeline; collect words and caption groups."""
    words = load_words()
    t, parts, ws = 0.0, [], []
    for k, (a, b) in enumerate(clip["ranges"]):
        if k:
            t += GAP
        parts.append((a, b, t))
        for w in words:
            if w["s"] >= a - 0.02 and w["e"] <= b + 0.15:
                ws.append({"w": w["w"], "s": round(t + w["s"] - a, 3), "e": round(t + min(w["e"], b) - a, 3)})
        t += b - a
    body = round(t + 0.25, 3)
    cfile, cr = CTA[clip["cta"]]
    cw = json.load(open(ROOT / "assets/voice/cta_words.json"))[str("ABC".index(clip["cta"]) + 1)]
    ct, cparts = body + 0.15, []
    for k, (a, b) in enumerate(cr):
        if k:
            ct += GAP
        cparts.append((a, b, ct))
        for w in cw:
            if w["s"] >= a - 0.02 and w["s"] < b:
                ws.append({"w": w["w"], "s": round(ct + w["s"] - a, 3), "e": round(ct + min(w["e"], b) - a, 3)})
        ct += b - a
    total = round(ct + 0.8, 2)
    # merge split tokens (".ai", "-apalah", ".30") into the previous word, then fix spellings
    merged = []
    for w in ws:
        if merged and re.match(r"^[.\-]\w", w["w"]) and w["s"] - merged[-1]["e"] < 0.3:
            merged[-1]["w"] += w["w"]
            merged[-1]["e"] = w["e"]
        else:
            merged.append(dict(w))
    ws = merged
    # join multi-token mishearings: "check GPT" -> ChatGPT, "toh puan" -> tuan puan
    GPTW = re.compile(r"^(G[BP]T|J[BP]T)([.,?!]*)$", re.I)
    CHATW = {"check", "cet", "chat", "cik", "cek", "che", "ck"}
    TUAN = {"tumpuan", "rompan", "pembuan", "tumpan", "tompan", "toban", "umpan", "rumpan", "mba", "pembuan,", "toh"}
    out = []
    for w in ws:
        t = w["w"]
        core = re.sub(r"[.,?!]+$", "", t)
        tail = t[len(core):]
        if out and GPTW.match(t) and re.sub(r"[.,?!]+$", "", out[-1]["w"]).lower() in CHATW | {"chatgpt"}:
            out[-1]["w"] = "ChatGPT" + GPTW.match(t).group(2)
            out[-1]["e"] = w["e"]
            continue
        if re.match(r"^(check|cet|chat|cik|ck)(gpt|gbt|jpt|jbt)$", core, re.I):
            w = dict(w, w="ChatGPT" + tail)
        if out and core.lower() in ("puan", "perempuan", "mba", "pan") and out[-1]["w"].lower() in ("toh", "tu"):
            out[-1]["w"] = "tuan puan" + tail
            out[-1]["e"] = w["e"]
            continue
        if core.lower() in TUAN - {"toh"}:
            w = dict(w, w="tuan puan" + tail)
        out.append(w)
    ws = out
    fixes = clip.get("fix", {})
    for w in ws:
        t = fix_text(w["w"])
        core = re.sub(r"[.,?!]+$", "", t)
        tail = t[len(core):]
        if core in WORD_FIX:
            core = WORD_FIX[core]
        if core in fixes:
            core = fixes[core]
        w["w"] = core + tail
    ws = [w for w in ws if re.sub(r"[.,?!\s]", "", w["w"])]  # drop empties and orphan punctuation
    ws = [w for w in ws if not re.match(r"^h+a+h*[.,?!]*$", w["w"], re.I)]  # Haa / Haaaaa fillers
    if ws:
        ws[0]["w"] = ws[0]["w"][:1].upper() + ws[0]["w"][1:]
    groups, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        brk = len(cur) >= 4 or (len(cur) >= 2 and re.search(r"[.?!,]$", w["w"])) or nxt is None or nxt["s"] - w["e"] > 0.5
        if brk:
            end = nxt["s"] if (nxt and nxt["s"] - w["e"] <= 0.5) else w["e"] + 0.3
            groups.append({"s": cur[0]["s"], "e": end, "words": cur})
            cur = []
    for i in range(len(groups) - 1):  # never overlap the next group
        groups[i]["e"] = min(groups[i]["e"], groups[i + 1]["s"] - 0.02)
    for g in groups:  # drop filler-only groups
        g["words"] = [w for w in g["words"] if w["w"].strip(".,?!").lower() not in ("haa", "ha", "aa", "erm")] or g["words"]
    return {"parts": parts, "body": body, "cta_file": cfile, "cta_parts": cparts, "total": total, "groups": groups}


def build_media(clip, p, out):
    media, voice = out / "assets/media", out / "assets/voice"
    media.mkdir(parents=True, exist_ok=True)
    voice.mkdir(parents=True, exist_ok=True)
    # screen panel: full shared content (Zoom sidebar, browser bar, Zoom captions and the webcam tile trimmed off),
    # fitted to the panel width over a blurred, darkened copy of itself; face: Ril's live webcam tile for the circle
    x, y, cw, ch = clip.get("crop", [134, 62, 466, 242])
    fh = round(PW * ch / cw / 2) * 2
    fx, fy, fs = clip.get("face", [554, 0, 54])
    fl, ff, n = [], [], len(p["parts"])
    for k, (a, b, _) in enumerate(p["parts"]):
        hold = f",tpad=stop_mode=clone:stop_duration={GAP}" if k < n - 1 else ""
        fl.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={cw}:{ch}:{x}:{y},setsar=1,fps=30{hold}[v{k}]")
        ff.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={fs}:{fs}:{fx}:{fy},scale=240:240:flags=lanczos,setsar=1,unsharp=5:5:0.8,eq=saturation=1.1:contrast=1.04,fps=30{hold}[f{k}]")
    seq = "".join(f"[v{k}]" for k in range(n))
    fl.append(f"{seq}concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration=30,split[s1][s2]")
    fl.append(f"[s1]scale=-2:{PH},crop={PW}:{PH},boxblur=24:2,eq=brightness=-0.22:saturation=0.8[bg]")
    fl.append(f"[s2]scale={PW}:{fh}:flags=lanczos,unsharp=5:5:0.6[fg]")
    fl.append(f"[bg][fg]overlay=0:{(PH - fh) // 2 - 40}[o]")
    enc = ["-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    sh("ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(fl), "-map", "[o]", "-t", str(p["total"]), *enc, str(media / "panel.mp4"))
    ff.append("".join(f"[f{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[o]")
    sh("ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(ff), "-map", "[o]", *enc, str(media / "face.mp4"))
    # audio: class ranges + CTA take
    ins = ["-i", SRC, "-i", str(ROOT / "assets/voice" / p["cta_file"])]
    fa = []
    k = 0
    for a, b, at in p["parts"]:
        fa.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,highpass=f=90,afftdn=nf=-25,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.04:.3f}:d=0.04,adelay={int(at * 1000)}:all=1[p{k}]")
        k += 1
    for a, b, at in p["cta_parts"]:
        fa.append(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,pan=mono|c0=c0,highpass=f=90,afftdn=nf=-30,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.04:.3f}:d=0.04,adelay={int(at * 1000)}:all=1[p{k}]")
        k += 1
    fa.append("".join(f"[p{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,apad=whole_dur={p['total']},atrim=0:{p['total']},loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fa), "-map", "[o]", "-ac", "1", "-ar", "44100", "-b:a", "192k", str(voice / "vo.mp3"))
    for f in ("avatar.png", "logo.png"):
        sh("cp", str(ROOT / "assets/img" / f), str(media / f))
    sfx = out / "assets/sfx"
    sfx.mkdir(exist_ok=True)
    for f in ("pop", "whoosh-short", "chime"):
        sh("cp", str(ROOT.parent / "Poket Bisnes/videos/02-invoice/assets/sfx" / f"{f}.mp3"), str(sfx / f"{f}.mp3"))


BASE_CSS = f"""
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Poppins',sans-serif;}}
.bg{{position:absolute;inset:0;background:linear-gradient(170deg,{BLUE} 0%,#1F5A94 55%,{NAVY} 100%);}}
.ring1{{position:absolute;width:1300px;height:1300px;left:-640px;top:-520px;border-radius:50%;border:80px solid rgba(30,200,225,0.10);}}
.ring2{{position:absolute;width:900px;height:900px;left:560px;top:1340px;border-radius:50%;border:70px solid rgba(255,90,95,0.10);}}
.top{{position:absolute;left:0;right:0;top:1000px;display:flex;justify-content:center;align-items:center;gap:18px;}}
.top img{{width:76px;height:72px;object-fit:contain;}}
.tag{{background:{CORAL};color:{INK};font-weight:800;font-size:30px;letter-spacing:3px;padding:10px 28px;border-radius:40px;}}
.hook{{position:absolute;left:90px;right:90px;top:1100px;text-align:center;color:{CREAM};font-weight:800;font-size:66px;line-height:1.08;letter-spacing:-1px;}}
.hook .k{{color:#7DEBFA;}}
.panel{{position:absolute;left:0;top:0;width:1080px;height:960px;overflow:hidden;background:#000;border-bottom:8px solid {CYAN};}}
.panel video{{display:block;width:1080px;height:960px;}}
.av{{position:absolute;left:60px;top:800px;width:220px;height:220px;border-radius:50%;border:7px solid {CYAN};overflow:hidden;background:#000;box-shadow:0 14px 40px rgba(0,0,0,0.4);}}
.av video{{display:block;width:100%;height:100%;object-fit:cover;}}
.nm{{position:absolute;left:295px;top:880px;background:{CREAM};color:{BLUE};font-weight:800;font-size:32px;padding:10px 26px;border-radius:34px;}}
.ft{{position:absolute;left:0;right:0;top:1760px;text-align:center;color:rgba(242,240,235,0.7);font-weight:600;font-size:28px;letter-spacing:2px;}}
"""


def body_comp(clip, p):
    hook = clip["hook"]
    hook_html = re.sub(r"\[(.+?)\]", r'<span class="k">\1</span>', hook)
    dur = p["body"]
    return f"""<template>
<style>{BASE_CSS}</style>
<div id="root" data-composition-id="body" data-width="{W}" data-height="{H}">
<div class="bg" data-layout-ignore><div class="ring1"></div><div class="ring2"></div></div>
<div id="b-top" class="top"><img src="assets/media/logo.png" alt="Speedofis99"><span class="tag">KELAS KLINIK BISNES</span></div>
<div id="b-hook" class="hook">{hook_html}</div>
<div id="b-panel" class="panel"><video id="b-vid" class="clip" src="assets/media/panel.mp4" data-start="0" data-duration="{dur}" data-track-index="1" muted playsinline></video></div>
<div id="b-av" class="av"><video id="b-face" class="clip" src="assets/media/face.mp4" data-start="0" data-duration="{dur}" data-track-index="2" muted playsinline></video></div>
<div id="b-nm" class="nm">Coach Syahril</div>
<div id="b-ft" class="ft" data-layout-ignore>SPEEDOFIS99 ACADEMY</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-hook",{{opacity:1,scale:0.94}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.8)"}},0);
tl.fromTo("#b-panel",{{opacity:1}},{{opacity:1,duration:0.1}},0);
tl.fromTo("#b-av",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},0.4);
tl.fromTo("#b-nm",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.35,ease:"power3.out"}},0.55);
tl.set({{}}, {{}}, {dur});
window.__timelines["body"] = tl;
</script>
</template>
"""


def cta_comp(p):
    dur = round(p["total"] - p["body"], 2)
    rows = [("SETIAP SELASA", "Klinik Bisnes mingguan"), ("9:00 - 10:30 MALAM", "Online, live bersama Coach Syahril"), ("JOIN GROUP WHATSAPP", "Link ada di bio")]
    rh = "".join(f'<div id="c-r{i}" class="row"><div class="n">{i + 1}</div><div><p class="a">{a}</p><p class="b">{b}</p></div></div>' for i, (a, b) in enumerate(rows))
    return f"""<template>
<style>{BASE_CSS}
.ctitle{{position:absolute;left:80px;right:80px;top:300px;text-align:center;}}
.ctitle .s{{color:#7DEBFA;font-weight:800;font-size:44px;letter-spacing:4px;}}
.ctitle .h{{color:{CREAM};font-weight:800;font-size:120px;line-height:1;letter-spacing:-2px;margin-top:10px;}}
.free{{display:inline-block;margin-top:24px;background:{CORAL};color:{INK};font-weight:800;font-size:64px;padding:10px 46px;border-radius:60px;}}
.rows{{position:absolute;left:110px;right:110px;top:760px;display:flex;flex-direction:column;gap:22px;}}
.row{{display:flex;align-items:center;gap:30px;background:{CREAM};border-radius:30px;padding:26px 34px;opacity:0;}}
.row .n{{width:76px;height:76px;border-radius:20px;background:{BLUE};color:{CREAM};font-weight:800;font-size:40px;display:flex;align-items:center;justify-content:center;flex:none;}}
.row .a{{color:{BLUE};font-weight:800;font-size:44px;line-height:1.1;}}
.row .b{{color:#1F5A94;font-size:30px;font-weight:600;margin-top:4px;}}
.bio{{position:absolute;left:0;right:0;top:1290px;text-align:center;}}
.bio span{{display:inline-block;background:{CYAN};color:{NAVY};font-weight:800;font-size:58px;padding:16px 50px;border-radius:60px;box-shadow:0 16px 40px rgba(0,0,0,0.35);}}
.arrow{{position:absolute;left:510px;top:1410px;width:60px;height:60px;opacity:0;}}
</style>
<div id="root" data-composition-id="cta" data-width="{W}" data-height="{H}">
<div class="bg" data-layout-ignore><div class="ring1"></div><div class="ring2"></div></div>
<div id="c-title" class="ctitle"><p class="s">JOM JOIN</p><p class="h">KLINIK BISNES</p><span id="c-free" class="free">PERCUMA</span></div>
<div class="rows">{rh}</div>
<div id="c-bio" class="bio"><span>LINK DI BIO</span></div>
<svg id="c-arrow" class="arrow" viewBox="0 0 24 24"><path d="M12 4v14M5 12l7 7 7-7" stroke="{CYAN}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div id="c-ft" class="ft" data-layout-ignore>SPEEDOFIS99 ACADEMY</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#c-title",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.45,ease:"power3.out"}},0);
tl.fromTo("#c-free",{{scale:0.4}},{{scale:1,duration:0.45,ease:"back.out(2.5)"}},0.35);
{''.join(f'tl.fromTo("#c-r{i}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{0.9 + i * 0.5:.2f});' for i in range(3))}
tl.fromTo("#c-bio",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},2.6);
tl.fromTo("#c-arrow",{{opacity:0,y:0}},{{opacity:1,y:18,duration:0.45,yoyo:true,repeat:{max(1, int((dur - 3) / 0.45)) - (max(1, int((dur - 3) / 0.45)) % 2 == 0)},ease:"sine.inOut"}},2.9);
tl.set({{}}, {{}}, {dur});
window.__timelines["cta"] = tl;
</script>
</template>
"""


def captions_comp(p):
    groups, js = [], []
    for g, cap in enumerate(p["groups"]):
        du = max(0.1, cap["e"] - cap["s"])
        spans = "".join(f'<span id="cw{g}-{k}" class="cw">{w["w"]}</span> ' for k, w in enumerate(cap["words"]))
        top = 1430 if cap["s"] < p["body"] else 1520
        groups.append(f'<div id="cg{g}" class="clip cg" data-start="{cap["s"]:.2f}" data-duration="{du:.2f}" style="top:{top}px" data-layout-allow-caption-zone>{spans}</div>')
        for k, w in enumerate(cap["words"]):
            js.append(f'tl.fromTo("#cw{g}-{k}",{{color:"#FFFFFF"}},{{color:"{CYAN}",duration:0.05}},{w["s"]:.2f});')
            nxt = cap["words"][k + 1]["s"] if k + 1 < len(cap["words"]) else cap["s"] + du - 0.02
            js.append(f'tl.to("#cw{g}-{k}",{{color:"#FFFFFF",duration:0.05}},{max(w["s"] + 0.06, nxt - 0.03):.2f});')
    return f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:'Poppins',sans-serif;}}
.cg{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:900px;text-align:center;background:rgba(20,33,61,0.78);
  padding:12px 32px 16px;border-radius:26px;font-size:60px;font-weight:800;line-height:1.18;color:#fff;}}
.cw{{color:#fff;}}
</style>
<div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(groups)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {p["total"]});
window.__timelines["captions"] = tl;
</script>
</template>
"""


def index_html(p):
    body, total = p["body"], p["total"]
    sfx = [("pop", 0.05, 0.35), ("whoosh-short", body - 0.1, 0.35), ("pop", body + 0.35, 0.35), ("chime", body + 2.6, 0.3)]
    au = "\n".join(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t:.2f}" data-duration="{0.6 if n != "chime" else 2.4}" data-track-index="{4 + i % 2}" data-volume="{v}"></audio>' for i, (n, t, v) in enumerate(sfx))
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {NAVY}; }}
      #main {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: 'Poppins', sans-serif; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
      <div id="body" data-composition-id="body" data-composition-src="compositions/body.html" data-start="0" data-duration="{body}"
        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="cta" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="{body}" data-duration="{round(total - body, 2)}"
        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{total}"
        data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:8"></div>
      <audio id="vo" class="clip" src="assets/voice/vo.mp3" data-start="0" data-duration="{total}" data-track-index="3" data-volume="1"></audio>
{au}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {total});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def scaffold(out):
    tpl = ROOT.parent / "Poket Bisnes/videos/02-invoice"
    for f in ("hyperframes.json", "AGENTS.md", "CLAUDE.md"):
        sh("cp", str(tpl / f), str(out / f))
    (out / "package.json").write_text((tpl / "package.json").read_text().replace("02-invoice", out.name))
    (out / "meta.json").write_text(json.dumps({"id": out.name, "name": out.name}))


def main():
    cid = sys.argv[1]
    clip = next(c for c in json.load(open(ROOT / "tools/clips.json")) if c["id"] == cid)
    out = ROOT / "videos" / cid
    (out / "compositions").mkdir(parents=True, exist_ok=True)
    p = plan(clip)
    scaffold(out)
    build_media(clip, p, out)
    (out / "compositions/body.html").write_text(body_comp(clip, p))
    (out / "compositions/cta.html").write_text(cta_comp(p))
    (out / "compositions/captions.html").write_text(captions_comp(p))
    (out / "index.html").write_text(index_html(p))
    (out / "plan.json").write_text(json.dumps({"body": p["body"], "total": p["total"], "captions": [" ".join(w["w"] for w in g["words"]) for g in p["groups"]]}, ensure_ascii=False, indent=1))
    print(cid, "body", p["body"], "total", p["total"], "captions", len(p["groups"]))


if __name__ == "__main__":
    main()
