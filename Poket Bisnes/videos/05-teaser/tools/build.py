#!/usr/bin/env python3
"""05-teaser: "4 benda Poket Bisnes boleh buat". Cloned VO + 2 lip-synced face shots + app footage.

Run from the project folder: python3 tools/build.py
Inputs: assets/voice/s1..s10.mp3 + words.json (tools/make_vo.py in 02-invoice),
assets/media/lips-hook.mp4 and lips-cta.mp4 (HeyGen lipsync of Ril's retouched footage), footage clips.
Writes assets/voice/vo.mp3, compositions/*.html and index.html.
"""
import importlib.util, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("kit", ROOT.parent / "02-invoice" / "tools" / "build.py")
kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kit)
W, H, GREEN, RED, DARK = kit.W, kit.H, kit.GREEN, kit.RED, kit.DARK

WORDS = json.load(open(ROOT / "assets/voice/words.json"))
LEAD, TAIL = 0.15, 0.95
KIND = ["face", "dark", "light", "dark", "light", "dark", "light", "dark", "light", "face"]
LIPS = {"s1": ("lips-hook-v", 4.77), "s10": ("lips-cta-hold", 5.17)}

SCENES, t = [], 0.0
for i, line in enumerate(WORDS):
    sid = f"s{i + 1}"
    vo_end = line["words"][-1]["e"]
    if sid in LIPS:
        lead, dur = 0.0, LIPS[sid][1]
    else:
        lead, dur = LEAD, round(vo_end + LEAD + TAIL, 2)
    SCENES.append({"id": sid, "start": round(t, 2), "dur": round(dur, 2), "lead": lead, "kind": KIND[i]})
    t += dur
TOTAL = round(t, 2)
ST = {s["id"]: s["start"] for s in SCENES}

HEAD = {
    "s1": [[("Ganti", 1.02, 0), ("buku&nbsp;555", 1.36, 1)], [("Excel", 2.5, 0), ("&amp;", 2.96, 0), ("invoice", 3.48, 0)]],
    "s2": [[("Rekod", 0.85, 0)], [("cashflow", 1.15, 1)]],
    "s3": [[("Debtor", 1.88, 1)], [("Creditor", 4.45, 1), ("+", 5.28, 0), ("stok", 5.28, 0)]],
    "s4": [[("Tekan", 2.16, 0)], [("Convert&nbsp;to&nbsp;Invoice", 2.74, 1)]],
    "s5": [[("Download", 0.74, 0)], [("PDF", 1.07, 1), ("&amp;", 1.51, 0), ("share", 1.89, 0)]],
    "s6": [[("Buka", 1.74, 0)], [("Report", 2.17, 1)]],
    "s7": [[("Ikut&nbsp;Kategori", 0.78, 1)], [("P&amp;L", 4.67, 0), ("jadi", 5.73, 0), ("PDF", 5.94, 1)]],
    "s8": [[("Bukan", 1.03, 0), ("Play&nbsp;Store", 1.64, 1)], [("Add&nbsp;to&nbsp;home&nbsp;screen", 5.79, 1)]],
    "s9": [[("Sekali", 0.58, 0), ("tekan,", 0.85, 0)], [("terus&nbsp;masuk", 1.53, 1)]],
    "s10": [[("Komen", 2.07, 0)], [("POKET", 2.54, 1)]],
}
kit.HEAD = HEAD
FOOT = {"s2": ("cash", 1), "s3": ("dcs", None), "s4": ("inv", 2), "s5": ("pdf", None), "s6": ("rep", 3),
        "s7": ("kat", None), "s8": ("home", 4), "s9": ("icon", None)}
RINGS = {  # footage px (592x1144 crop): name, x, y, w, h, t_in, t_out
    "s2": [("plus", 296, 954, 170, 170, 1.0, 1.75), ("inc", 121, 234, 190, 64, 2.84, 3.3)],
    "s3": [("deb", 118, 222, 190, 64, 1.88, 4.0), ("cre", 296, 222, 190, 64, 4.45, 5.3)],
    "s6": [("np", 296, 360, 540, 130, 2.7, 4.5)],
    "s9": [("ic", 89, 108, 120, 120, 0.7, 2.5)],
}
SMALL_KEY = {"s4": "#s4-w1", "s8": "#s8-w2"}
EXTRA_CSS = """
.bg.face{background:transparent;}
.shade{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(180deg,rgba(0,0,0,0.55) 0%,rgba(0,0,0,0.25) 55%,rgba(0,0,0,0) 100%);}
.shade2{position:absolute;left:0;right:0;bottom:0;height:700px;background:linear-gradient(0deg,rgba(0,0,0,0.5) 0%,rgba(0,0,0,0) 100%);}
.head.onface{color:#fff;text-shadow:0 4px 18px rgba(0,0,0,0.45);}
.head.onface .key{color:#3BD47A;text-shadow:0 4px 22px rgba(0,0,0,0.5),0 0 24px rgba(0,145,64,0.5);}
.pill2{position:absolute;left:0;right:0;text-align:center;opacity:0;}
.pill2 span{display:inline-block;background:#009140;color:#fff;font-size:46px;font-weight:800;padding:16px 40px;border-radius:44px;box-shadow:0 16px 40px rgba(0,0,0,0.35);}
.ccard{top:600px;}
"""


def tween(sel, frm, to, t):
    return f'tl.fromTo("{sel}",{frm},{to},{t:.2f});'


def scene_body(sc):
    sid, kind, dur, lead = sc["id"], sc["kind"], sc["dur"], sc["lead"]
    # shift headline times by the VO lead
    kit.HEAD = {k: ([[(w, tt + (lead if k == sid else 0), kk) for w, tt, kk in line] for line in v]) for k, v in HEAD.items()}
    bgk = "dark" if kind == "face" else kind
    body = []
    if kind == "face":
        body.append(f'<div id="{sid}-bg" class="bg face" data-layout-ignore><div class="shade"></div><div class="shade2"></div></div>')
    else:
        body.append(kit.bg_html(kind, sid))
    head = kit.head_html(sid, bgk)
    if kind == "face":
        head = head.replace('class="head ondark"', 'class="head onface"')
    body.append(head)
    js = [kit.head_js(sid)]
    if sid == "s10":
        letters = "".join(f'<span id="s10-l{k}" class="lt">{c}</span>' for k, c in enumerate("POKET"))
        body.append(f'''<div id="s10-card" class="ccard"><div class="av">U</div><div class="cbody"><div class="cname">Komen untuk link</div>
<div class="ctext">{letters}<span id="s10-cur" class="cur2">|</span></div></div></div>''')
        body.append('<div id="s10-free" class="pill2" style="top:1405px"><span>Boleh mula percuma</span></div>')
        js.append(tween("#s10-free", '{opacity:0,scale:0.7}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}', 0.96))
        js.append(tween("#s10-card", '{opacity:0,y:80,scale:0.92}', '{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.5)"}', 1.6))
        for k in range(5):
            js.append(tween(f"#s10-l{k}", '{opacity:0}', '{opacity:1,duration:0.01}', 2.54 + k * 0.08))
        js.append(tween("#s10-cur", '{opacity:1}', '{opacity:0,duration:0.25,yoyo:true,repeat:7,ease:"steps(1)"}', 1.6))
    elif sid in FOOT:
        clip, badge = FOOT[sid]
        inner = kit.video_tag(sid, (clip, 0.0, dur, None)) + "".join(
            kit.ring_html(sid, x, y, round(w * kit.K), round(h * kit.K), n) for n, x, y, w, h, *_ in RINGS.get(sid, []))
        body.append(kit.phone_html(sid, inner, badge))
        body.append(kit.sparkles(sid, kind))
        js.append(kit.phone_in_js(sid, dur, 0.0, True))
        js.append(kit.sparkle_js(sid, dur))
        if badge:
            js.append(tween(f"#{sid}-badge", '{opacity:0,scale:0}', '{opacity:1,scale:1,duration:0.45,ease:"back.out(2.5)"}', 0.2))
        for n, x, y, w, h, tin, tout in RINGS.get(sid, []):
            js.append(tween(f"#{sid}-{n}", '{opacity:0,scale:1.25}', '{opacity:1,scale:1,duration:0.28,ease:"power2.out"}', tin + lead))
            js.append(f'tl.to("#{sid}-{n}",{{opacity:0,duration:0.2}},{min(tout + lead, dur - 0.1):.2f});')
    body.append(f'<div id="{sid}-wm" data-layout-ignore class="wm {"wmd" if kind == "light" else ""}" style="top:1780px">poketbisnes.com</div>')
    return "\n".join(body), "\n".join(js)


def scene_file(sc):
    body, js = scene_body(sc)
    extra = f"{SMALL_KEY[sc['id']]}{{font-size:68px;}}" if sc["id"] in SMALL_KEY else ""
    if sc["id"] == "s10":
        extra += "#root .ccard{top:1160px;}"
    return f"""<template>
<style>
{kit.CSS}
{EXTRA_CSS}
{extra}
</style>
<div id="root" data-composition-id="{sc['id']}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {sc['dur']});
window.__timelines["{sc['id']}"] = tl;
</script>
</template>
"""


def caption_groups():
    out = []
    for sc, line in zip(SCENES, WORDS):
        ws = [{"w": w["w"], "s": sc["start"] + sc["lead"] + w["s"], "e": sc["start"] + sc["lead"] + w["e"]} for w in line["words"]]
        text = line["text"].split()
        if len(text) == len(ws):  # keep punctuation from the script text
            for w, tx in zip(ws, text):
                w["w"] = tx
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            last = i + 1 == len(ws)
            if len(cur) >= 4 or re.search(r"[.?!,]$", w["w"]) or last:
                end = ws[i + 1]["s"] if not last else w["e"] + 0.3
                out.append({"s": cur[0]["s"], "e": end, "words": cur})
                cur = []
    return out


def captions_file():
    groups, js = [], []
    for g, cap in enumerate(caption_groups()):
        du = max(0.3, cap["e"] - cap["s"])
        spans = "".join(f'<span id="cw{g}-{k}" class="cw">{w["w"]}</span> ' for k, w in enumerate(cap["words"]))
        groups.append(f'<div id="cg{g}" class="clip cg" data-start="{cap["s"]:.2f}" data-duration="{du:.2f}" data-layout-allow-caption-zone>{spans}</div>')
        for k, w in enumerate(cap["words"]):
            js.append(f'tl.fromTo("#cw{g}-{k}",{{color:"#FFFFFF"}},{{color:"#3BD47A",duration:0.05}},{w["s"]:.2f});')
            nxt = cap["words"][k + 1]["s"] if k + 1 < len(cap["words"]) else cap["s"] + du - 0.02
            js.append(f'tl.to("#cw{g}-{k}",{{color:"#FFFFFF",duration:0.05}},{max(w["s"] + 0.06, nxt - 0.03):.2f});')
    return f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:'Poppins',sans-serif;}}
.cg{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:860px;top:1540px;text-align:center;
  background:rgba(0,0,0,0.55);padding:10px 30px 14px;border-radius:24px;font-size:58px;font-weight:800;line-height:1.2;color:#fff;
  text-shadow:0 0 6px rgba(0,0,0,0.9),0 4px 14px rgba(0,0,0,0.7);}}
.cw{{color:#fff;}}
</style>
<div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(groups)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {TOTAL});
window.__timelines["captions"] = tl;
</script>
</template>
"""


def make_vo():
    ins, filt = [], []
    for k, sc in enumerate(SCENES):
        ins += ["-i", str(ROOT / f"assets/voice/{sc['id']}.mp3")]
        filt.append(f"[{k}]adelay={int((sc['start'] + sc['lead']) * 1000)}:all=1[a{k}]")
    mix = "".join(f"[a{k}]" for k in range(len(SCENES)))
    filt.append(f"{mix}amix=inputs={len(SCENES)}:normalize=0,apad=whole_dur={TOTAL},atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "44100", "-b:a", "192k",
                    str(ROOT / "assets/voice/vo.mp3")], check=True)


def sfx_events():
    ev = []
    for sc in SCENES:
        if sc["start"] > 0:
            ev.append(("whoosh-short", max(0, sc["start"] - 0.12), 0.3))
        for _, tt, k in [x for line in HEAD[sc["id"]] for x in line]:
            if k:
                ev.append(("pop", sc["start"] + sc["lead"] + tt, 0.35))
        if sc["id"] in FOOT and FOOT[sc["id"]][1]:
            ev.append(("pop", sc["start"] + 0.2, 0.3))
    ev += [("click", ST["s2"] + 1.6, 0.7), ("click", ST["s4"] + 2.8, 0.7), ("chime", ST["s4"] + 6.2, 0.35),
           ("key-press", ST["s10"] + 2.54, 0.45), ("key-press", ST["s10"] + 2.75, 0.45)]
    return sorted(ev, key=lambda e: e[1])


def index_file():
    vids, hosts = [], []
    for sc in SCENES:
        if sc["id"] in LIPS:
            clip, d = LIPS[sc["id"]]
            vids.append(f'      <video id="v-{sc["id"]}" class="clip face-full" src="assets/media/{clip}.mp4" data-start="{sc["start"]}" data-duration="{min(d, sc["dur"])}" data-track-index="1" muted playsinline style="z-index:1"></video>')
        hosts.append(f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" data-start="{sc["start"]}" data-duration="{sc["dur"]}"\n        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')
    hosts.append(f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}"\n        data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:8"></div>')
    audio = [f'      <audio id="vo" class="clip" src="assets/voice/vo.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="1"></audio>']
    lanes = []
    for i, (n, tt, v) in enumerate(sfx_events()):
        d = {"chime": 2.5, "click": 0.36, "key-press": 0.43, "whoosh-short": 0.57}.get(n, 0.6)
        lane = next((k for k, end in enumerate(lanes) if end <= tt), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = tt + d
        audio.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{tt:.2f}" data-duration="{d}" data-track-index="{4 + lane}" data-volume="{v}"></audio>')
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {DARK}; }}
      #main {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: 'Poppins', sans-serif; }}
      .face-full {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
{chr(10).join(hosts)}
{chr(10).join(audio)}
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
    (ROOT / "compositions").mkdir(exist_ok=True)
    make_vo()
    for sc in SCENES:
        (ROOT / "compositions" / f"{sc['id']}.html").write_text(scene_file(sc))
    (ROOT / "compositions" / "captions.html").write_text(captions_file())
    (ROOT / "index.html").write_text(index_file())
    print("ok total", TOTAL, [(s["id"], s["start"], s["dur"]) for s in SCENES])


if __name__ == "__main__":
    main()
