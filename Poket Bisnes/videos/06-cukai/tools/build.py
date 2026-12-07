#!/usr/bin/env python3
"""06-cukai: owner enterprise yang takut cukai sebab tak rekod cashflow.

Ril's ElevenLabs VO (one continuous take) + HeyGen talking photo + app footage, in the
reference style: full-screen talking head for hook / turn / CTA, phone mockup with
"LANGKAH n" and a face picture-in-picture for the tutorial, problem cards in between.

Run from the project folder: python3 tools/build.py
Inputs: assets/voice/vo_raw.mp3 + words.json (faster-whisper), assets/media/avatar.mp4
(HeyGen photo avatar driven by vo_raw.mp3), assets/media/l1..l4.mp4 (app footage 592x1144).
Writes assets/voice/vo.mp3, assets/media/face_*.mp4 / pip_*.mp4, compositions/*.html, index.html.
"""
import importlib.util, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("kit", ROOT.parent / "02-invoice" / "tools" / "build.py")
kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kit)
W, H, GREEN, RED, DARK = kit.W, kit.H, kit.GREEN, kit.RED, kit.DARK
PH_X, PH_Y, PH_W = kit.PH_X, kit.PH_Y, kit.PH_W

WORDS = json.load(open(ROOT / "assets/voice/words.json"))
VO_LEN = 67.47
TOTAL = 68.2
PIP_CROP = (190, 300, 700)  # x, y, size of the square face crop in the 1080x1920 avatar

# id, start, end, kind
SCENES = [
    ("hook", 0.00, 4.30, "face"),
    ("takut", 4.30, 12.65, "face"),
    ("campur", 12.65, 19.75, "card"),
    ("lhdn", 19.75, 27.55, "card"),
    ("bank", 27.55, 32.66, "card"),
    ("solusi", 32.66, 37.00, "face"),
    ("l1", 37.00, 43.70, "phone"),
    ("l2", 43.70, 47.85, "phone"),
    ("l3", 47.85, 53.75, "phone"),
    ("l4", 53.75, 58.30, "phone"),
    ("angka", 58.30, 63.20, "face"),
    ("cta", 63.20, TOTAL, "face"),
]
ST = {s[0]: s[1] for s in SCENES}

# headline blocks per scene: (in, out or None, [lines of (word, t, key)]), times global
HEAD = {
    "hook": [(0.0, None, [[("Belum", 0.0, 0), ("rekod", 0.0, 0)], [("cashflow?", 0.0, 1)]])],
    "takut": [(5.44, 9.95, [[("Takut", 5.44, 0)], [("cukai?", 6.96, 1)]]),
              (10.0, None, [[("Tak", 10.48, 0), ("tahu", 10.76, 0)], [("untung&nbsp;sebenar", 11.06, 1)]])],
    "campur": [(12.86, None, [[("Duit", 12.86, 0), ("bisnes", 13.04, 0), ("+", 13.76, 0), ("rumah", 13.98, 0)], [("bercampur", 15.36, 1)]])],
    "lhdn": [(21.10, None, [[("LHDN", 21.10, 0), ("minta", 21.80, 0)], [("rekod?", 22.04, 1)]])],
    "bank": [(27.86, None, [[("Mohon", 27.86, 0), ("loan", 28.20, 0), ("/", 28.40, 0), ("geran?", 28.68, 0)], [("Untung&nbsp;rugi?", 30.76, 1)]])],
    "solusi": [(33.94, None, [[("Mula", 33.94, 0), ("guna", 34.36, 0)], [("Poket&nbsp;Bisnes", 34.66, 1)]])],
    "l1": [(37.08, None, [[("Tekan", 37.90, 0), ("+", 38.14, 0), ("pilih", 38.84, 0)], [("Income", 39.00, 1), ("&amp;", 40.58, 0), ("Cost", 41.10, 1)]])],
    "l2": [(43.78, None, [[("Belum", 44.08, 0), ("bayar?", 44.30, 0)], [("Debtor", 45.16, 1)]])],
    "l3": [(47.92, None, [[("Hujung", 47.92, 0), ("bulan", 48.20, 0)], [("Reports", 48.92, 1)]])],
    "l4": [(53.86, 56.05, [[("Nak", 53.86, 0), ("bagi", 53.96, 0)], [("akauntan?", 54.42, 1)]]),
           (56.1, None, [[("Download", 56.22, 0), ("untung", 57.20, 0), ("rugi", 57.42, 0)], [("PDF", 57.98, 1)]])],
    "angka": [(59.72, None, [[("Musim", 59.72, 0), ("cukai?", 60.02, 0)], [("Angka&nbsp;dah&nbsp;ada", 62.04, 1)]])],
    "cta": [],
}
STEP = {"l1": 1, "l2": 2, "l3": 3, "l4": 4}

# caption word fixes (Whisper heard the TTS of the script)
FIX = {"record": "rekod", "akun": "akaun", "Resid": "Resit", "deptor.": "Debtor.", "pocket": "Poket", "grant": "geran",
       "cost": "kos", "accountant?": "akauntan?", "Comment": "Komen", "income.": "Income.", "fixed": "Fixed", "reports.": "Reports.",
       "B,": "B,", "Download": "Download"}
FIX_AT = {26.78: "entah", 26.90: "ke", 41.10: "Cost", 41.98: "Cost.", 40.80: "Fixed", 41.62: "Variable"}


def sh(*a):
    subprocess.run(a, check=True)


# ----------------------------------------------------------------------------- media

def make_media():
    m = ROOT / "assets/media"
    sh("ffmpeg", "-v", "error", "-y", "-i", str(ROOT / "assets/voice/vo_raw.mp3"), "-af",
       f"apad=whole_dur={TOTAL},atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-b:a", "192k",
       str(ROOT / "assets/voice/vo.mp3"))
    src = str(m / "avatar.mp4")
    x, y, s = PIP_CROP
    enc = ["-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    for sid, a, b, kind in SCENES:
        hold = max(0.0, b - VO_LEN)
        tp = f",tpad=stop_mode=clone:stop_duration={hold + 0.2:.2f}" if hold else ""
        if kind == "face":
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30{tp}"
            out = m / f"face_{sid}.mp4"
        else:
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},crop={s}:{s}:{x}:{y},scale=300:300,setsar=1,fps=30{tp}"
            out = m / f"pip_{sid}.mp4"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-i", src, "-t", f"{b - a:.2f}", "-vf", vf, *enc, str(out))


# ----------------------------------------------------------------------------- scenes

EXTRA_CSS = f"""
.bg.face{{background:transparent;}}
.shade{{position:absolute;left:0;right:0;bottom:0;height:1000px;background:linear-gradient(0deg,rgba(0,0,0,0.62) 0%,rgba(0,0,0,0.3) 55%,rgba(0,0,0,0) 100%);}}
.fullface{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover;}}
.hb{{position:absolute;left:90px;right:90px;text-align:center;z-index:5;}}
.hb.top{{top:330px;}}
.hb.low{{top:1080px;}}
.hb .box{{display:inline-block;padding:22px 40px 28px;border-radius:34px;}}
.hb.low .box{{background:rgba(10,14,12,0.82);box-shadow:0 18px 50px rgba(0,0,0,0.45);}}
.hb .line{{display:block;font-weight:700;font-size:64px;line-height:1.12;letter-spacing:-0.01em;}}
.hb .w{{display:inline-block;margin:0 0.12em;opacity:0;}}
.hb .w.on{{opacity:1;}}
.hb .key{{font-weight:800;font-size:92px;color:#3BD47A;white-space:nowrap;}}
.hb.top .key{{color:{GREEN};text-shadow:0 0 26px rgba(0,145,64,0.35);}}
.hb.hd{{color:#1A1A1A;}}
.hb.hl{{color:#fff;}}
.pip{{position:absolute;left:806px;top:1190px;width:230px;height:230px;border-radius:36px;overflow:hidden;border:6px solid #fff;
  box-shadow:0 18px 44px rgba(0,0,0,0.28);z-index:8;background:#222;}}
.pip video{{display:block;width:100%;height:100%;object-fit:cover;}}
.step{{position:absolute;left:0;right:0;top:{PH_Y - 34}px;text-align:center;z-index:7;opacity:0;}}
.step span{{display:inline-block;background:#1A1A1A;color:#fff;font-weight:800;font-size:32px;letter-spacing:4px;padding:12px 30px;border-radius:30px;}}
.step b{{display:inline-block;margin-left:12px;width:42px;height:42px;line-height:42px;border-radius:50%;background:{GREEN};color:#fff;letter-spacing:0;}}
.chip{{position:absolute;background:#fff;border-radius:30px;padding:26px 40px;font-size:46px;font-weight:700;color:#1A1A1A;
  box-shadow:0 18px 44px rgba(0,0,0,0.12);opacity:0;white-space:nowrap;}}
.chip small{{display:block;font-size:28px;font-weight:600;color:#7B857C;margin-bottom:4px;}}
.chip.g{{background:{GREEN};color:#fff;}}
.chip.g small{{color:rgba(255,255,255,0.8);}}
.chip.r{{border:5px solid {RED};}}
.arrow{{position:absolute;font-size:90px;font-weight:800;color:{GREEN};opacity:0;}}
.qm{{position:absolute;width:120px;height:120px;border-radius:50%;background:{RED};color:#fff;font-size:84px;font-weight:800;
  display:flex;align-items:center;justify-content:center;opacity:0;box-shadow:0 14px 34px rgba(217,45,58,0.4);}}
.lcard{{position:absolute;left:150px;top:720px;width:780px;background:#fff;border-radius:44px;padding:44px 54px;box-shadow:0 26px 70px rgba(0,0,0,0.14);opacity:0;}}
.lrow{{display:flex;align-items:center;font-size:50px;font-weight:700;color:#1A1A1A;margin:24px 0;opacity:0;}}
.lrow .x{{width:80px;height:80px;border-radius:50%;background:{RED};color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:48px;font-weight:800;margin-right:30px;flex:none;}}
.lrow small{{display:block;font-size:32px;font-weight:600;color:#7B857C;}}
.doc2{{position:absolute;left:300px;top:700px;width:480px;height:600px;background:#fff;border-radius:30px;box-shadow:0 26px 70px rgba(0,0,0,0.16);padding:50px 48px;opacity:0;}}
.doc2 .dt{{font-size:38px;font-weight:800;color:#1A1A1A;margin-bottom:30px;line-height:1.15;}}
.doc2 i{{display:block;height:22px;border-radius:11px;background:#E8ECE6;margin:22px 0;}}
.doc2 i.s{{width:55%;}}
.stamp{{position:absolute;left:330px;top:930px;width:420px;text-align:center;border:12px solid {RED};border-radius:26px;color:{RED};font-size:110px;font-weight:800;
  letter-spacing:6px;padding:6px 0;opacity:0;background:rgba(255,255,255,0.85);}}
.pill2{{position:absolute;left:0;right:0;text-align:center;opacity:0;z-index:6;}}
.pill2 span{{display:inline-block;background:{GREEN};color:#fff;font-size:46px;font-weight:800;padding:16px 40px;border-radius:44px;box-shadow:0 16px 40px rgba(0,0,0,0.35);}}
#root .ccard{{top:1120px;}}
#root .ctext{{font-size:70px;}}
"""


def tw(sel, frm, to, t):
    return f'tl.fromTo("{sel}",{frm},{to},{t:.2f});'


def head_html(sid, kind):
    out, js = [], []
    pos = "low" if kind == "face" else "top"
    col = "hl" if kind == "face" else "hd"
    a = ST[sid]
    for bi, (tin, tout, lines) in enumerate(HEAD[sid]):
        bid = f"{sid}-h{bi}"
        out.append(f'<div id="{bid}" class="hb {pos} {col}"><div class="box">')
        n = 0
        for line in lines:
            out.append('<div class="line">')
            for w, t, key in line:
                static = sid == "hook"
                cls = "w key" if key else "w"
                if static:
                    cls += " on"
                out.append(f'<span id="{bid}-w{n}" class="{cls}">{w}</span>')
                if not static:
                    lt = max(0.0, t - a)
                    if key:
                        js.append(tw(f"#{bid}-w{n}", '{opacity:0,scale:0.85}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}', lt))
                    else:
                        js.append(tw(f"#{bid}-w{n}", '{opacity:0,y:20}', '{opacity:1,y:0,duration:0.25,ease:"power2.out"}', lt))
                n += 1
            out.append("</div>")
        out.append("</div></div>")
        if kind == "face":
            js.append(tw(f"#{bid} .box", '{opacity:0,scale:0.9}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(1.8)"}', max(0.0, tin - a)) if sid != "hook" else "")
        if tout:
            js.append(f'tl.to("#{bid}",{{opacity:0,duration:0.2}},{tout - a:.2f});')
    return "\n".join(out), js


def card_body(sid, a):
    h, js = [], []
    L = lambda t: max(0.0, t - a)
    if sid == "campur":
        h += ['<div id="campur-c1" class="chip" style="left:120px;top:720px"><small>Duit</small>Bisnes</div>',
              '<div id="campur-c2" class="chip" style="left:640px;top:720px"><small>Duit</small>Rumah</div>',
              '<div id="campur-ar" class="arrow" style="left:500px;top:860px">&#8595;</div>',
              '<div id="campur-c3" class="chip g" style="left:300px;top:990px"><small>Semua masuk</small>1 akaun bank</div>',
              '<div id="campur-c4" class="chip r" style="left:120px;top:1240px"><small>Hujung tahun</small>Borang B</div>',
              '<div id="campur-qm" class="qm" style="left:520px;top:1250px">?</div>']
        js += [tw("#campur-c1", '{opacity:0,x:-60}', '{opacity:1,x:0,duration:0.4,ease:"power3.out"}', L(13.04)),
               tw("#campur-c2", '{opacity:0,x:60}', '{opacity:1,x:0,duration:0.4,ease:"power3.out"}', L(13.98)),
               tw("#campur-ar", '{opacity:0,y:-20}', '{opacity:1,y:0,duration:0.3}', L(15.10)),
               tw("#campur-c3", '{opacity:0,scale:0.8}', '{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}', L(15.36)),
               tw("#campur-c4", '{opacity:0,y:40}', '{opacity:1,y:0,duration:0.4,ease:"power3.out"}', L(17.64)),
               tw("#campur-qm", '{opacity:0,scale:0,rotation:-30}', '{opacity:1,scale:1,rotation:0,duration:0.45,ease:"back.out(3)"}', L(19.02))]
    elif sid == "lhdn":
        h += ['<div id="lhdn-card" class="lcard"><div class="ctitle">Bukti rekod bisnes anda?</div>',
              '<div id="lhdn-r0" class="lrow"><span class="x">&#10005;</span><div>Resit<small>dah hilang</small></div></div>',
              '<div id="lhdn-r1" class="lrow"><span class="x">&#10005;</span><div>Buku 555<small>entah ke mana</small></div></div></div>']
        js += [tw("#lhdn-card", '{opacity:0,y:50}', '{opacity:1,y:0,duration:0.45,ease:"power3.out"}', L(22.8)),
               tw("#lhdn-r0", '{opacity:0,x:-40}', '{opacity:1,x:0,duration:0.35,ease:"power3.out"}', L(24.34)),
               tw("#lhdn-r1", '{opacity:0,x:-40}', '{opacity:1,x:0,duration:0.35,ease:"power3.out"}', L(25.46))]
    elif sid == "bank":
        h += ['<div id="bank-doc" class="doc2"><div class="dt">Penyata<br>Untung Rugi</div><i></i><i class="s"></i><i></i><i></i><i class="s"></i><i></i></div>',
              '<div id="bank-st" class="stamp">TAKDE</div>']
        js += [tw("#bank-doc", '{opacity:0,y:50}', '{opacity:1,y:0,duration:0.45,ease:"power3.out"}', L(30.06)),
               tw("#bank-st", '{opacity:0,scale:1.8,rotation:-14}', '{opacity:1,scale:1,rotation:-10,duration:0.3,ease:"power4.in"}', L(31.75))]
    return h, js


def scene_file(sid, a, b, kind):
    dur = round(b - a, 2)
    body, js = [], []
    if kind == "face":
        body.append(f'<video id="{sid}-face" class="clip fullface" src="assets/media/face_{sid}.mp4" data-start="0" data-duration="{dur}" data-track-index="1" muted playsinline></video>')
        body.append(f'<div id="{sid}-bg" class="bg face" data-layout-ignore><div class="shade"></div></div>')
    else:
        body.append(kit.bg_html("light", sid))
    hh, hj = head_html(sid, kind)
    body.append(hh)
    js += [j for j in hj if j]
    if kind == "card":
        ch, cj = card_body(sid, a)
        body += ch
        js += cj
    if kind == "phone":
        inner = kit.video_tag(sid, (sid, 0.0, dur, None))
        body.append(kit.phone_html(sid, inner, None))
        body.append(f'<div id="{sid}-step" class="step"><span>LANGKAH<b>{STEP[sid]}</b></span></div>')
        js.append(kit.phone_in_js(sid, dur, 0.0, True))
        js.append(tw(f"#{sid}-step", '{opacity:0,y:-20}', '{opacity:1,y:0,duration:0.35,ease:"back.out(2)"}', 0.15))
    if kind in ("card", "phone"):
        body.append(f'<div id="{sid}-pip" class="pip"><video id="{sid}-pv" class="clip" src="assets/media/pip_{sid}.mp4" data-start="0" data-duration="{dur}" data-track-index="2" muted playsinline></video></div>')
        js.append(tw(f"#{sid}-pip", '{opacity:0,scale:0.6}', '{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}', 0.1))
    if sid == "cta":
        letters = "".join(f'<span id="cta-l{k}" class="lt">{c if c != " " else "&nbsp;"}</span>' for k, c in enumerate("POKET BISNES"))
        body.append('<div id="cta-free" class="pill2" style="top:960px"><span>Boleh mula percuma</span></div>')
        body.append(f'<div id="cta-card" class="ccard"><div class="av">U</div><div class="cbody"><div class="cname">Komen untuk link</div>'
                    f'<div class="ctext">{letters}<span id="cta-cur" class="cur2">|</span></div></div></div>')
        js.append(tw("#cta-free", '{opacity:0,scale:0.7}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}', 64.06 - a))
        js.append(tw("#cta-card", '{opacity:0,y:80,scale:0.92}', '{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.5)"}', 65.36 - a))
        for k in range(12):
            js.append(tw(f"#cta-l{k}", '{opacity:0}', '{opacity:1,duration:0.01}', 66.0 - a + k * 0.07))
        js.append(tw("#cta-cur", '{opacity:1}', '{opacity:0,duration:0.25,yoyo:true,repeat:7,ease:"steps(1)"}', 65.5 - a))
    wm_cls = "wm wmd" if kind != "face" else "wm"
    body.append(f'<div id="{sid}-wm" data-layout-ignore class="{wm_cls}" style="top:1800px">poketbisnes.com</div>')
    return f"""<template>
<style>
{kit.CSS}
{EXTRA_CSS}
</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {dur});
window.__timelines["{sid}"] = tl;
</script>
</template>
"""


# ----------------------------------------------------------------------------- captions

def words():
    out = []
    for seg in WORDS:
        for w in seg["words"]:
            t = w["w"]
            key = round(w["s"], 2)
            if key in FIX_AT:
                p = re.search(r"[.,?!]$", t)
                t = FIX_AT[key] + (p.group(0) if p and not FIX_AT[key].endswith(p.group(0)) else "")
            else:
                core = t.rstrip(".,?!")
                tail = t[len(core):]
                if t in FIX:
                    t = FIX[t]
                elif core in FIX:
                    t = FIX[core] + tail
            out.append({"w": t, "s": w["s"], "e": w["e"]})
    out[0]["w"] = "Ada"
    return out


def caption_groups():
    ws, out, cur = words(), [], []
    for i, w in enumerate(ws):
        cur.append(w)
        last = i + 1 == len(ws)
        gap = (ws[i + 1]["s"] - w["e"]) if not last else 1
        if len(cur) >= 4 or re.search(r"[.?!,]$", w["w"]) or gap > 0.45 or last:
            end = min(ws[i + 1]["s"] - 0.02, w["e"] + 0.5) if not last else w["e"] + 0.6
            out.append({"s": cur[0]["s"], "e": end, "words": cur})
            cur = []
    return out


def captions_file():
    groups, js = [], []
    for g, cap in enumerate(caption_groups()):
        du = max(0.1, cap["e"] - cap["s"])
        spans = "".join(f'<span id="cw{g}-{k}" class="cw">{w["w"]}</span> ' for k, w in enumerate(cap["words"]))
        groups.append(f'<div id="cg{g}" class="clip cg" data-start="{cap["s"]:.2f}" data-duration="{du:.2f}" data-layout-allow-caption-zone>{spans}</div>')
        for k, w in enumerate(cap["words"]):
            js.append(f'tl.fromTo("#cw{g}-{k}",{{color:"#FFFFFF"}},{{color:"#3BD47A",duration:0.05}},{w["s"]:.2f});')
            nxt = cap["words"][k + 1]["s"] if k + 1 < len(cap["words"]) else cap["s"] + du - 0.02
            js.append(f'tl.to("#cw{g}-{k}",{{color:"#FFFFFF",duration:0.05}},{max(w["s"] + 0.06, nxt - 0.03):.2f});')
    return f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:'Poppins',sans-serif;}}
.cg{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:860px;top:1500px;text-align:center;
  background:rgba(0,0,0,0.62);padding:10px 30px 14px;border-radius:24px;font-size:54px;font-weight:800;line-height:1.2;color:#fff;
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


# ----------------------------------------------------------------------------- index

def sfx_events():
    ev = []
    for sid, a, b, kind in SCENES:
        if a > 0:
            ev.append(("whoosh-short", max(0, a - 0.12), 0.25))
        for _, _, lines in HEAD[sid]:
            for _, t, k in [x for line in lines for x in line]:
                if k and sid != "hook":
                    ev.append(("pop", t, 0.3))
    ev += [("click", 38.14, 0.6), ("pop", 19.02, 0.35), ("pop", 31.75, 0.45), ("chime", 62.04, 0.3),
           ("key-press", 66.0, 0.4), ("key-press", 66.35, 0.4), ("key-press", 66.7, 0.4)]
    return sorted(ev, key=lambda e: e[1])


def index_file():
    hosts = []
    for sid, a, b, kind in SCENES:
        hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a}" data-duration="{round(b - a, 2)}"\n'
                     f'        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')
    hosts.append(f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}"\n'
                 f'        data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:9"></div>')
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
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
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
    import sys
    if "--no-media" not in sys.argv:
        make_media()
    (ROOT / "compositions").mkdir(exist_ok=True)
    for sid, a, b, kind in SCENES:
        (ROOT / "compositions" / f"{sid}.html").write_text(scene_file(sid, a, b, kind))
    (ROOT / "compositions" / "captions.html").write_text(captions_file())
    (ROOT / "index.html").write_text(index_file())
    print("ok total", TOTAL, len(caption_groups()), "caption groups")


if __name__ == "__main__":
    main()
