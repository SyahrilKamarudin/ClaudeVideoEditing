#!/usr/bin/env python3
"""Generate HyperFrames scenes for 03-laporan (talking head + app footage + animation).

Run from the project folder:  python3 tools/build.py   (after tools/edl.py)
Shared look is imported from ../02-invoice/tools/build.py. The talking head (assets/media/face.mp4,
already retouched) plays as root-level clips: full screen in "face" scenes, a circle in the others.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("kit", ROOT.parent / "02-invoice" / "tools" / "build.py")
kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kit)

W, H = kit.W, kit.H
GREEN, RED, DARK = kit.GREEN, kit.RED, kit.DARK
EDL = json.load(open(ROOT / "assets" / "voice" / "edl.json"))
TOTAL = round(EDL["total"], 2)
SC = {s["id"]: s for s in EDL["scenes"]}
KIND = {"a": "face", "b1": "light", "b2": "dark", "c": "light", "d": "face", "e": "dark", "f": "light", "g": "dark", "h": "light", "i": "face"}

HEAD = {
    "a": [[("Duit", 7.22, 0), ("selalu", 7.72, 0)], [("tak&nbsp;cukup?", 8.14, 1)]],
    "b1": [[("Duit", 4.84, 0), ("habis", 5.48, 0)], [("ke&nbsp;mana?", 6.34, 1)]],
    "b2": [[("Rasa", 3.76, 0), ("untung", 4.06, 1)], [("tapi", 4.5, 0), ("tak&nbsp;cukup", 6.42, 1)]],
    "c": [[("Kos", 4.32, 0), ("kecil", 4.9, 0)], [("makan&nbsp;untung", 7.62, 1)]],
    "d": [[("Guna", 2.22, 0)], [("Poket&nbsp;Bisnes", 3.74, 1)]],
    "e": [[("Tab", 2.66, 0), ("Report", 3.48, 1)]],
    "f": [[("Ikut&nbsp;Kategori", 2.46, 1)]],
    "g": [[("Hijau", 1.02, 1), ("masuk", 3.42, 0)], [("Merah", 5.98, 1), ("keluar", 9.14, 0)]],
    "h": [[("Report", 1.62, 0), ("lengkap", 4.7, 0)], [("P&amp;L", 6.38, 1), ("&amp;", 13.38, 0), ("PDF", 14.5, 1)]],
    "i": [[("Download", 4.22, 0)], [("Poket&nbsp;Bisnes", 5.66, 1)]],
}
kit.HEAD = HEAD

FOOT = {"e": ("pnl", None), "f": ("kat", None), "g": ("bars", None), "h": ("pnlpdf", None)}
RINGS = {  # (name, x, y, w, h, t_in, t_out) in footage px
    "e": [("tab", 115, 153, 180, 64, 3.48, 5.0), ("np", 296, 360, 540, 130, 9.86, 11.3), ("cost", 376, 515, 330, 160, 11.54, 12.6), ("inc", 135, 515, 165, 160, 12.6, 13.2)],
    "f": [("tab", 295, 153, 180, 64, 2.2, 3.4)],
    "g": [("jual", 296, 270, 545, 520, 1.02, 5.2), ("kos", 296, 750, 545, 390, 5.98, 10.4)],
    "h": [("pl", 115, 153, 180, 64, 6.38, 8.1), ("bs", 477, 153, 180, 64, 8.24, 10.0), ("dl", 534, 57, 80, 80, 12.4, 13.1)],
}

EXTRA_CSS = f"""
.bg.face{{background:transparent;}}
.shade{{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(180deg,rgba(0,0,0,0.55) 0%,rgba(0,0,0,0.25) 55%,rgba(0,0,0,0) 100%);}}
.shade2{{position:absolute;left:0;right:0;bottom:0;height:700px;background:linear-gradient(0deg,rgba(0,0,0,0.5) 0%,rgba(0,0,0,0) 100%);}}
.head.onface{{color:#fff;text-shadow:0 4px 18px rgba(0,0,0,0.45);}}
.head.onface .key{{color:#3BD47A;text-shadow:0 4px 22px rgba(0,0,0,0.5),0 0 24px rgba(0,145,64,0.5);}}
.bank{{position:absolute;left:190px;top:800px;width:700px;background:#fff;border-radius:44px;padding:52px 60px;box-shadow:0 30px 70px rgba(0,0,0,0.12);opacity:0;}}
.bank .lbl{{font-size:36px;font-weight:600;color:#6B746C;}}
.bank .amt{{font-size:110px;font-weight:800;color:#1A1A1A;letter-spacing:-0.02em;}}
.bank .bar{{height:18px;border-radius:9px;background:#EEF1EC;margin-top:26px;overflow:hidden;}}
.bank .bar i{{display:block;height:100%;width:100%;background:{RED};border-radius:9px;transform-origin:left center;}}
.stamp{{position:absolute;border:7px solid {RED};color:{RED};border-radius:18px;padding:8px 26px;font-size:54px;font-weight:800;opacity:0;background:rgba(255,255,255,0.92);}}
.sym{{position:absolute;left:0;right:0;top:700px;text-align:center;font-size:40px;font-weight:700;color:#fff;opacity:0;}}
.sym span{{background:{RED};padding:10px 28px;border-radius:30px;}}
.tile{{position:absolute;top:820px;width:400px;height:330px;border-radius:40px;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;
  font-size:44px;font-weight:800;color:#1A1A1A;opacity:0;box-shadow:0 26px 60px rgba(0,0,0,0.35);}}
.tile .ic{{width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-size:70px;margin-bottom:18px;}}
.profit{{position:absolute;left:170px;top:820px;width:740px;opacity:0;}}
.profit .lbl{{font-size:40px;font-weight:700;color:#1A1A1A;margin-bottom:18px;}}
.profit .track{{height:90px;border-radius:24px;background:#E3E8E1;overflow:hidden;}}
.profit .fill{{height:100%;width:100%;background:{GREEN};border-radius:24px;transform-origin:left center;}}
.bite{{position:absolute;padding:16px 30px;border-radius:36px;background:{RED};color:#fff;font-size:44px;font-weight:800;opacity:0;white-space:nowrap;}}
.pill2{{position:absolute;left:0;right:0;top:980px;text-align:center;opacity:0;}}
.pill2 span{{display:inline-block;background:{GREEN};color:#fff;font-size:46px;font-weight:800;padding:16px 40px;border-radius:44px;box-shadow:0 16px 40px rgba(0,0,0,0.35);}}
.ccard{{top:600px;}}
"""


def tween(sel, frm, to, t):
    return f'tl.fromTo("{sel}",{frm},{to},{t:.2f});'


def scene_body(sid, kind, dur):
    bgkind = "dark" if kind == "face" else kind
    body = []
    if kind == "face":
        body.append(f'<div id="{sid}-bg" class="bg face" data-layout-ignore><div class="shade"></div><div class="shade2"></div></div>')
    else:
        body.append(kit.bg_html(kind, sid))
    head = kit.head_html(sid, bgkind)
    if kind == "face":
        head = head.replace('class="head ondark"', 'class="head onface"')
    body.append(head)
    js = [kit.head_js(sid)]

    if sid == "a":
        body.append('<div id="a-yr" class="pill2" style="top:420px"><span>2027</span></div>')
        js.append(tween("#a-yr", '{opacity:0,scale:0.6}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2.5)"}', 1.7))
        js.append('tl.to("#a-yr",{opacity:0,duration:0.25},6.9);')
    elif sid == "b1":
        body.append('<div id="b1-bank" class="bank"><div class="lbl">Baki bank hujung bulan</div><div class="amt">RM&nbsp;<span id="b1-amt">3,200</span></div><div class="bar"><i id="b1-bar"></i></div></div>')
        body.append('<div id="b1-st" class="stamp" style="left:250px;top:1140px">TAK PERNAH REKOD</div>')
        js.append(tween("#b1-bank", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.5,ease:"power3.out"}', 0.3))
        js.append('const b1c={v:3200};tl.fromTo(b1c,{v:3200},{v:85,duration:2.2,ease:"power2.in",onUpdate:()=>{document.querySelector("#b1-amt").textContent=Math.round(b1c.v).toLocaleString("en-US");}},2.4);')
        js.append(tween("#b1-bar", '{scaleX:1}', '{scaleX:0.03,duration:2.2,ease:"power2.in"}', 2.4))
        js.append(tween("#b1-st", '{opacity:0,scale:2,rotation:-6}', '{opacity:1,scale:1,rotation:-6,duration:0.3,ease:"back.out(2.5)"}', 7.9))
    elif sid == "b2":
        body.append('<div id="b2-sym" class="sym"><span>SIMPTOM</span></div>')
        body.append(f'<div id="b2-t1" class="tile" style="left:110px"><div class="ic" style="background:{GREEN}">&#10003;</div>Ada jualan</div>')
        body.append(f'<div id="b2-t2" class="tile" style="left:570px"><div class="ic" style="background:{RED}">&#10007;</div>Duit tak cukup</div>')
        js.append(tween("#b2-sym", '{opacity:0,y:20}', '{opacity:1,y:0,duration:0.3}', 0.76))
        js.append(tween("#b2-t1", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.45,ease:"back.out(1.6)"}', 4.06))
        js.append(tween("#b2-t2", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.45,ease:"back.out(1.6)"}', 5.5))
    elif sid == "c":
        body.append('<div id="c-pf" class="profit"><div class="lbl">Untung bulan ni</div><div class="track"><div id="c-fill" class="fill"></div></div></div>')
        bites = [("-RM8", 180, 1020), ("-RM15", 520, 1040), ("-RM12", 300, 1130), ("-RM25", 620, 1150), ("-RM6", 160, 1240), ("-RM30", 420, 1240)]
        for i, (txt, x, y) in enumerate(bites):
            body.append(f'<div id="c-b{i}" class="bite" data-layout-allow-overlap style="left:{x}px;top:{y}px">{txt}</div>')
            t = 4.9 + i * 0.4
            js.append(tween(f"#c-b{i}", '{opacity:0,scale:0.4,y:60}', '{opacity:1,scale:1,y:0,duration:0.3,ease:"back.out(2.5)"}', t))
            js.append(f'tl.to("#c-fill",{{scaleX:{1 - (i + 1) * 0.13:.2f},duration:0.3,ease:"power2.out"}},{t + 0.1:.2f});')
        js.append(tween("#c-pf", '{opacity:0,y:40}', '{opacity:1,y:0,duration:0.45,ease:"power3.out"}', 0.4))
        js.append(f'tl.to("#c-fill",{{backgroundColor:"{RED}",duration:0.3}},7.62);')
    elif sid == "i":
        letters = "".join(f'<span id="i-l{k}" class="lt">{c}</span>' for k, c in enumerate("POKET"))
        body.append(f'''<div id="i-card" class="ccard"><div class="av">U</div><div class="cbody"><div class="cname">Komen untuk link</div>
<div class="ctext">{letters}<span id="i-cur" class="cur2">|</span></div></div></div>''')
        body.append('<div id="i-free" class="pill2" style="top:850px"><span>Boleh mula percuma</span></div>')
        js.append(tween("#i-card", '{opacity:0,y:80,scale:0.92}', '{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.5)"}', 6.6))
        for k in range(5):
            js.append(tween(f"#i-l{k}", '{opacity:0}', '{opacity:1,duration:0.01}', 7.3 + k * 0.09))
        js.append(tween("#i-cur", '{opacity:1}', '{opacity:0,duration:0.25,yoyo:true,repeat:5,ease:"steps(1)"}', 6.6))
        js.append(tween("#i-free", '{opacity:0,scale:0.7}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}', 7.86))
    elif sid in FOOT:
        clip = FOOT[sid][0]
        foot = (clip, 0.0, dur, None)
        inner = kit.video_tag(sid, foot) + "".join(kit.ring_html(sid, x, y, round(w * kit.K), round(h * kit.K), n) for n, x, y, w, h, *_ in RINGS.get(sid, []))
        body.append(kit.phone_html(sid, inner))
        body.append(kit.sparkles(sid, kind))
        js.append(kit.phone_in_js(sid, dur, 0.0, True))
        js.append(kit.sparkle_js(sid, dur))
        for n, x, y, w, h, tin, tout in RINGS.get(sid, []):
            js.append(tween(f"#{sid}-{n}", '{opacity:0,scale:1.25}', '{opacity:1,scale:1,duration:0.28,ease:"power2.out"}', tin))
            js.append(f'tl.to("#{sid}-{n}",{{opacity:0,duration:0.2}},{min(tout, dur - 0.1):.2f});')

    body.append(f'<div id="{sid}-wm" data-layout-ignore class="wm {"wmd" if kind == "light" else ""}" style="top:1780px">poketbisnes.com</div>')
    return "\n".join(body), "\n".join(js)


def scene_file(sid, dur, kind):
    body, js = scene_body(sid, kind, dur)
    return f"""<template>
<style>
{kit.CSS}
{EXTRA_CSS}
</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}}, {{}}, {dur});
window.__timelines["{sid}"] = tl;
</script>
</template>
"""


def captions_file():
    groups, js = [], []
    for g, cap in enumerate(EDL["captions"]):
        st, du = cap["s"], max(0.3, cap["e"] - cap["s"])
        spans = "".join(f'<span id="cw{g}-{k}" class="cw">{w["w"]}</span> ' for k, w in enumerate(cap["words"]))
        groups.append(f'<div id="cg{g}" class="clip cg" data-start="{st:.2f}" data-duration="{du:.2f}" data-layout-allow-caption-zone>{spans}</div>')
        for k, w in enumerate(cap["words"]):
            js.append(f'tl.fromTo("#cw{g}-{k}",{{color:"#FFFFFF"}},{{color:"#3BD47A",duration:0.05}},{w["s"]:.2f});')
            nxt = cap["words"][k + 1]["s"] if k + 1 < len(cap["words"]) else st + du - 0.02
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


def sfx_events():
    ev = []
    for s in EDL["scenes"]:
        sid, st = s["id"], s["start"]
        if st > 0:
            ev.append(("whoosh-short", max(0, st - 0.12), 0.3))
        for t in kit.key_times(sid):
            ev.append(("pop", st + t, 0.35))
    ev += [("click", SC["f"]["start"] + 2.3, 0.7), ("pop", SC["b1"]["start"] + 7.9, 0.45), ("chime", SC["h"]["start"] + 14.5, 0.35),
           ("key-press", SC["i"]["start"] + 7.3, 0.45), ("key-press", SC["i"]["start"] + 7.5, 0.45)]
    ev.sort(key=lambda e: e[1])
    return ev


def index_file():
    vids, hosts = [], []
    zoom = {"a": (1.0, 0, 0), "d": (1.14, -76, -170), "i": (1.0, 0, 0)}
    for s in EDL["scenes"]:
        sid, st, du, src, mode = s["id"], s["start"], s["dur"], s["src"], s["mode"]
        if mode == "face":
            z, ox, oy = zoom[sid]
            style = f"left:{ox}px;top:{oy}px;width:{round(W * z)}px;height:{round(H * z)}px;z-index:1"
            cls = "face-full"
        else:
            style = "z-index:5"
            cls = "face-pip"
        vids.append(f'      <video id="v-{sid}" class="clip {cls}" src="assets/media/face.mp4" data-start="{st}" data-duration="{du}" data-media-start="{src}" data-track-index="1" muted playsinline style="{style}"></video>')
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}"\n        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')
    hosts.append(f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}"\n        data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:8"></div>')
    audio = [f'      <audio id="vo" class="clip" src="assets/voice/vo.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="1"></audio>']
    lanes = []
    for i, (n, t, v) in enumerate(sfx_events()):
        d = {"chime": 2.5, "click": 0.36, "key-press": 0.43, "whoosh-short": 0.57}.get(n, 0.6)
        lane = next((k for k, end in enumerate(lanes) if end <= t), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = t + d
        audio.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t:.2f}" data-duration="{d}" data-track-index="{4 + lane}" data-volume="{v}"></audio>')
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
      .face-full {{ position: absolute; object-fit: cover; }}
      .face-pip {{ position: absolute; left: 740px; top: 1150px; width: 290px; height: 290px; border-radius: 50%; object-fit: cover; object-position: 50% 42%;
        border: 8px solid #fff; box-shadow: 0 18px 50px rgba(0,0,0,0.45); }}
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
    for s in EDL["scenes"]:
        (ROOT / "compositions" / f"{s['id']}.html").write_text(scene_file(s["id"], s["dur"], KIND[s["id"]]))
    (ROOT / "compositions" / "captions.html").write_text(captions_file())
    (ROOT / "index.html").write_text(index_file())
    print("ok", len(EDL["scenes"]), "scenes,", len(EDL["captions"]), "captions, total", TOTAL)


if __name__ == "__main__":
    main()
