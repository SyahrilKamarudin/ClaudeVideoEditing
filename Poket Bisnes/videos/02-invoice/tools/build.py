#!/usr/bin/env python3
"""Generate the HyperFrames scenes for 02-invoice.

Run from the project folder:  python3 tools/build.py
It rewrites index.html and compositions/s*.html. If you edit those HTML files by
hand (or in Studio), stop using this script or port the edit here first.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
GREEN, GREEN_D, RED = "#009140", "#00702F", "#D92D3A"
LIGHT, DARK = "#F6F8F3", "#0F1A14"

# scene id, start, duration, background
SCENES = [
    ("s1", 0.0, 2.4, "dark"),
    ("s2", 2.4, 5.8, "light"),
    ("s3", 8.2, 3.0, "dark"),
    ("s4", 11.2, 3.2, "light"),
    ("s5", 14.4, 4.6, "dark"),
    ("s6", 19.0, 3.6, "light"),
    ("s7", 22.6, 5.2, "dark"),
    ("s8", 27.8, 5.5, "green"),
]
TOTAL = 33.3
ST = {s[0]: s[1] for s in SCENES}
# VO line N starts at its scene start + 0.15 s (s1 at 0.0); see tools/make_vo.py

# Headline lines per scene: list of lines, each a list of (word, time, is_keyword)
# Times are local to the scene and come from the VO word boundaries (assets/voice/words.json).
HEAD = {
    "s1": [[("Jangan", 0.0, 0), ("buat", 0.6, 0), ("invoice", 0.78, 1)], [("dari", 1.1, 0), ("kosong!", 1.29, 0)]],
    "s2": [[("Taip", 1.37, 0), ("semula?", 1.64, 1)], [("Buang", 4.23, 0), ("masa!", 4.45, 1)]],
    "s3": [[("Pergi", 1.32, 0), ("menu", 1.6, 0)], [("Invoice", 1.86, 1)]],
    "s4": [[("Pilih", 0.15, 0)], [("quotation", 0.44, 1), ("anda", 1.12, 0)]],
    "s5": [[("Tekan", 0.15, 0)], [("Convert&nbsp;to&nbsp;Invoice", 0.76, 1)]],
    "s6": [[("Semua", 0.15, 0), ("auto", 1.79, 1), ("masuk", 2.02, 0)]],
    "s7": [[("Nak", 0.15, 0), ("hantar?", 0.38, 0)], [("Download", 0.84, 0), ("PDF", 1.22, 1), ("&", 1.68, 0), ("share", 1.97, 0)]],
    "s8": [[("Komen", 2.3, 0), ("POKET", 2.68, 1)], [("kat", 3.16, 0), ("bawah!", 3.34, 0)]],
}

# Footage per scene: (file, scene-local start, duration, badge number)
FOOT = {
    "s3": ("menu", 0.0, 3.0, 1),
    "s4": ("quote", 0.0, 3.2, 2),
    "s5": ("convert", 0.0, 4.6, 3),
    "s6": ("docs", 0.0, 3.6, None),
    "s7": ("pdf", 0.0, 2.8, None),
}

# Phone geometry (screen shows cropped footage 592x1144)
PH_W, BEZ = 440, 14
SC_W = PH_W - 2 * BEZ
SC_H = round(SC_W * 1144 / 592)
PH_H = SC_H + 2 * BEZ
PH_X, PH_Y = (W - PH_W) // 2, 660
K = SC_W / 592  # footage px -> screen px


def fp(x, y):
    """Footage (cropped) coords -> phone-local coords."""
    return BEZ + x * K, BEZ + y * K


SPARK = '<svg viewBox="0 0 40 40"><path d="M20 0 C22 14 26 18 40 20 C26 22 22 26 20 40 C18 26 14 22 0 20 C14 18 18 14 20 0Z" fill="{c}"/></svg>'


def bg_html(kind, sid):
    if kind == "light":
        return f'''<div id="{sid}-bg" class="bg light" data-layout-ignore><div class="arc a1"></div><div class="arc a2"></div></div>'''
    if kind == "dark":
        return f'''<div id="{sid}-bg" class="bg dark" data-layout-ignore><div class="glow"></div></div>'''
    return f'''<div id="{sid}-bg" class="bg green" data-layout-ignore><div class="arc a1 w"></div><div class="arc a2 w"></div></div>'''


def head_html(sid, kind):
    lines = HEAD.get(sid, [])
    out = [f'<div id="{sid}-head" class="head {"onlight" if kind == "light" else "ondark"}">']
    n = 0
    for li, line in enumerate(lines):
        out.append('<div class="line">')
        for w, t, key in line:
            cls = "w key" if key else "w"
            if sid == "s1" and n == 0:
                cls += " on"
            out.append(f'<span id="{sid}-w{n}" class="{cls}">{w}</span>')
            n += 1
        out.append("</div>")
    out.append("</div>")
    return "\n".join(out)


def head_js(sid):
    js, n = [], 0
    first_static = sid == "s1"
    for line in HEAD.get(sid, []):
        for w, t, key in line:
            sel = f"#{sid}-w{n}"
            if first_static and n == 0:
                n += 1
                continue
            if key:
                js.append(f'tl.fromTo("{sel}",{{opacity:0,scale:0.9,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.35,ease:"power3.out"}},{t});')
            else:
                js.append(f'tl.fromTo("{sel}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.25,ease:"power2.out"}},{t});')
            n += 1
    return "\n".join(js)


def key_times(sid):
    return [t for line in HEAD.get(sid, []) for (_, t, k) in line if k]


def phone_html(sid, inner, badge=None):
    b = f'<div id="{sid}-badge" class="badge">{badge}</div>' if badge else ""
    return f'''<div id="{sid}-phone" class="phone">
  <div class="screen">{inner}</div>
  <div class="island"></div>
</div>{b}'''


def sparkles(sid, kind):
    c = "#FFFFFF" if kind != "light" else GREEN
    pos = [(PH_X - 70, PH_Y + 120, 46), (PH_X + PH_W + 30, PH_Y + 60, 34), (PH_X + PH_W + 10, PH_Y + 520, 26)]
    return "\n".join(
        f'<div id="{sid}-sp{i}" class="spark" data-layout-ignore style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SPARK.format(c=c if i != 1 else GREEN)}</div>'
        for i, (x, y, s) in enumerate(pos)
    )


def sparkle_js(sid, dur):
    js = []
    for i in range(3):
        st = 0.3 + i * 0.35
        reps = max(1, int((dur - st - 0.2) / 1.2))
        js.append(f'tl.fromTo("#{sid}-sp{i}",{{opacity:0,scale:0.3,rotation:0}},{{opacity:1,scale:1,rotation:45,duration:0.6,ease:"sine.inOut",yoyo:true,repeat:{reps*2-1}}},{st});')
    return "\n".join(js)


def phone_in_js(sid, dur, t0=0.0, zoom=True):
    js = [f'tl.fromTo("#{sid}-phone",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{t0});']
    if zoom:
        js.append(f'tl.fromTo("#{sid}-phone",{{scale:1}},{{scale:1.04,duration:{dur - t0 - 0.6:.2f},ease:"none"}},{t0 + 0.5});')
    if f"#{sid}-badge":
        pass
    return "\n".join(js)


def video_tag(sid, foot):
    f, st, du, _ = foot
    return f'<video id="{sid}-vid" class="clip vid" src="assets/media/{f}.mp4" data-start="{st}" data-duration="{du}" data-track-index="1" muted playsinline></video>'


def ring_html(sid, x, y, w, h, name="ring"):
    px, py = fp(x, y)
    return f'<div id="{sid}-{name}" class="ring" style="left:{px - w / 2:.0f}px;top:{py - h / 2:.0f}px;width:{w}px;height:{h}px"></div>'


# ----------------------------------------------------------------------------
# Scene bodies
# ----------------------------------------------------------------------------

def scene_body(sid, kind, dur):
    body, js = [], []
    body.append(bg_html(kind, sid))
    body.append(head_html(sid, kind))
    js.append(head_js(sid))

    if sid == "s1":
        doc = f'''<div class="blank">
  <svg id="s1-doc" class="doc" viewBox="0 0 200 250"><rect x="10" y="10" width="180" height="230" rx="18" fill="#fff" stroke="#D5DBD3" stroke-width="6"/>
  <rect x="40" y="50" width="90" height="14" rx="7" fill="#E3E8E1"/><rect x="40" y="85" width="120" height="10" rx="5" fill="#EEF1EC"/>
  <rect x="40" y="110" width="120" height="10" rx="5" fill="#EEF1EC"/><rect x="40" y="135" width="80" height="10" rx="5" fill="#EEF1EC"/></svg>
  <svg id="s1-x" class="xmark" viewBox="0 0 100 100"><path d="M20 20 L80 80 M80 20 L20 80" stroke="{RED}" stroke-width="16" stroke-linecap="round"/></svg>
  <div id="s1-cap" class="blankcap">Invoice baru (kosong)</div>
</div>'''
        body.append(phone_html(sid, doc))
        body.append(sparkles(sid, kind))
        js.append(f'tl.fromTo("#s1-phone",{{opacity:1,scale:0.92,y:20}},{{opacity:1,scale:1,y:0,duration:0.45,ease:"back.out(1.6)"}},0);')
        js.append('tl.fromTo("#s1-doc",{opacity:1,y:20},{opacity:1,y:0,duration:0.4,ease:"power2.out"},0.15);')
        js.append('tl.fromTo("#s1-cap",{opacity:0},{opacity:1,duration:0.3},0.4);')
        js.append('tl.fromTo("#s1-x",{opacity:0,scale:2.2,rotation:-20},{opacity:1,scale:1,rotation:0,duration:0.35,ease:"back.out(2)"},1.29);')
        js.append('tl.fromTo("#s1-phone",{x:0},{x:-10,duration:0.05,yoyo:true,repeat:5,ease:"none"},1.4);')
        js.append(sparkle_js(sid, dur))

    elif sid == "s2":
        papers = []
        for i in range(6):
            lab = ["QUO", "INV", "QUO", "INV", "QUO", "INV"][i]
            rot = [-8, 6, -3, 9, -6, 4][i]
            papers.append(f'''<div id="s2-p{i}" class="paper" data-layout-allow-overlap style="--r:{rot}deg;z-index:{i + 1}"><div class="plab" data-layout-allow-overlap>{lab}</div><i></i><i></i><i class="s"></i><i></i><i class="s"></i></div>''')
        body.append('<div id="s2-stack" class="stack">' + "".join(papers) + "</div>")
        body.append(f'''<div id="s2-clock" class="clock"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="88" fill="#fff" stroke="{RED}" stroke-width="12"/>
<line id="s2-hh" x1="100" y1="100" x2="100" y2="55" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round"/>
<line id="s2-mh" x1="100" y1="100" x2="100" y2="35" stroke="{RED}" stroke-width="7" stroke-linecap="round"/><circle cx="100" cy="100" r="9" fill="#1A1A1A"/></svg></div>''')
        body.append('<div id="s2-typing" class="typing">Nama pelanggan... alamat... item... harga...<span class="cur">|</span></div>')
        for i in range(6):
            rot = [-8, 6, -3, 9, -6, 4][i]
            js.append(f'tl.fromTo("#s2-p{i}",{{opacity:0,y:-500,rotation:{rot * 3}}},{{opacity:1,y:{-i * 18},rotation:{rot},duration:0.45,ease:"power2.in"}},{0.15 + i * 0.42:.2f});')
        js.append('tl.fromTo("#s2-typing",{opacity:0},{opacity:1,duration:0.3},0.3);')
        js.append('tl.fromTo("#s2-typing",{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:2.6,ease:"none"},0.3);')
        js.append('tl.to("#s2-typing",{opacity:0,duration:0.3},3.4);')
        js.append('tl.fromTo("#s2-clock",{opacity:0,scale:0.4},{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"},3.75);')
        js.append('tl.fromTo("#s2-mh",{rotation:0},{rotation:1080,svgOrigin:"100 100",duration:1.8,ease:"power1.in"},3.85);')
        js.append('tl.fromTo("#s2-hh",{rotation:0},{rotation:90,svgOrigin:"100 100",duration:1.8,ease:"power1.in"},3.85);')
        js.append('tl.fromTo("#s2-stack",{x:0},{x:8,duration:0.06,yoyo:true,repeat:7,ease:"none"},4.23);')

    elif sid in FOOT:
        foot = FOOT[sid]
        inner = video_tag(sid, foot)
        extra = ""
        if sid == "s3":
            extra = ring_html(sid, 296, 237, 150, 150)
        if sid == "s5":
            extra = ring_html(sid, 296, 260, 330, 62)
        if sid == "s6":
            extra = ring_html(sid, 296, 327, 380, 100)
        body.append(phone_html(sid, inner + extra, foot[3]))
        body.append(sparkles(sid, kind))
        zoom = sid != "s5"
        js.append(phone_in_js(sid, dur, 0.0, zoom))
        if foot[3]:
            js.append(f'tl.fromTo("#{sid}-badge",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(2.5)"}},0.25);')
        js.append(sparkle_js(sid, dur))
        if sid == "s3":
            js.append('tl.fromTo("#s3-ring",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:0.3,ease:"power2.out"},1.86);')
            js.append('tl.to("#s3-ring",{scale:1.12,duration:0.3,yoyo:true,repeat:1,ease:"sine.inOut"},2.2);')
        if sid == "s5":
            ox, oy = fp(296, 269)
            js.append(f'tl.fromTo("#s5-phone",{{scale:1,transformOrigin:"{ox:.0f}px {oy:.0f}px"}},{{scale:1.3,duration:0.5,ease:"power3.inOut"}},0.35);')
            js.append('tl.fromTo("#s5-ring",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:0.25,ease:"power2.out"},0.45);')
            js.append('tl.to("#s5-ring",{scale:0.92,duration:0.12,yoyo:true,repeat:1},0.75);')
            js.append('tl.to("#s5-ring",{opacity:0,duration:0.2},1.0);')
            js.append('tl.to("#s5-phone",{scale:1,duration:0.6,ease:"power3.inOut"},2.9);')
            js.append('tl.fromTo("#s5-done",{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.4,ease:"back.out(2.5)"},4.1);')
            body.append('<div id="s5-done" class="donepill">&#10003; Invoice siap!</div>')
        if sid == "s6":
            js.append('tl.fromTo("#s6-ring",{opacity:0},{opacity:1,duration:0.3},1.5);')
            js.append('tl.to("#s6-ring",{scale:1.05,duration:0.35,yoyo:true,repeat:1,ease:"sine.inOut"},1.85);')
            js.append('tl.fromTo("#s6-tag",{opacity:0,x:-30},{opacity:1,x:0,duration:0.35,ease:"power3.out"},1.9);')
            body.append('<div id="s6-tag" class="sidetag">Tak payah<br><b>taip lagi</b></div>')
        if sid == "s7":
            items = ["Quotation", "Invoice", "Receipt"]
            card = ['<div id="s7-card" class="card"><div class="ctitle">Satu app, semua dokumen</div>']
            for i, it in enumerate(items):
                card.append(f'<div class="crow"><span id="s7-c{i}" class="tick">&#10003;</span><span>{it}</span></div>')
            card.append("</div>")
            body.append("".join(card))
            js.append('tl.to("#s7-phone",{opacity:0,y:30,duration:0.3,ease:"power2.in"},2.45);')
            js.append('tl.fromTo("#s7-card",{opacity:0,y:60,scale:0.9},{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.6)"},2.6);')
            for i in range(3):
                js.append(f'tl.fromTo("#s7-c{i}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(3)"}},{2.85 + i * 0.35:.2f});')

    elif sid == "s8":
        body.append('<div id="s8-pill" class="pill">Boleh mula <b>percuma</b> untuk bisnes kecil</div>')
        body.append('<div id="s8-ask" class="ask">Nak link?</div>')
        letters = "".join(f'<span id="s8-l{i}" class="lt">{c}</span>' for i, c in enumerate("POKET"))
        body.append(f'''<div id="s8-card" class="ccard"><div class="av">U</div><div class="cbody"><div class="cname">Usahawan &middot; baru sahaja</div>
<div class="ctext">{letters}<span id="s8-cur" class="cur2">|</span></div></div>
<svg class="hrt0" viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1 8.4 3.2 5 6.6 5c2 0 3.4 1.1 4.1 2.3h2.6C14 6.1 15.4 5 17.4 5 20.8 5 23 8.4 21.5 11.8 19.5 16.4 12 21 12 21z" fill="#C9CFC7"/></svg></div>''')
        hearts = "".join(
            f'<svg id="s8-h{i}" class="heart" style="left:{x}px" viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1 8.4 3.2 5 6.6 5c2 0 3.4 1.1 4.1 2.3h2.6C14 6.1 15.4 5 17.4 5 20.8 5 23 8.4 21.5 11.8 19.5 16.4 12 21 12 21z" fill="{RED}"/></svg>'
            for i, x in enumerate([820, 880, 770, 850])
        )
        body.append(hearts)
        body.append('<div id="s8-url" class="url">poketbisnes.com</div>')
        js.append('tl.fromTo("#s8-pill",{opacity:0,y:30},{opacity:1,y:0,duration:0.4,ease:"power3.out"},0.15);')
        js.append('tl.fromTo("#s8-card",{opacity:0,y:80,scale:0.92},{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.5)"},0.5);')
        js.append('tl.fromTo("#s8-ask",{opacity:0,scale:0.7},{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"},1.72);')
        js.append('tl.to("#s8-pill",{opacity:0.0,y:-20,duration:0.25},2.1);')
        js.append('tl.to("#s8-ask",{opacity:0,duration:0.25},2.1);')
        for i in range(5):
            js.append(f'tl.fromTo("#s8-l{i}",{{opacity:0}},{{opacity:1,duration:0.01}},{2.68 + i * 0.08:.2f});')
        js.append('tl.fromTo("#s8-cur",{opacity:1},{opacity:0,duration:0.25,yoyo:true,repeat:7,ease:"steps(1)"},0.6);')
        for i in range(4):
            st = 3.2 + i * 0.3
            js.append(f'tl.fromTo("#s8-h{i}",{{opacity:0,y:0,scale:0.5}},{{opacity:1,y:-60,scale:1,duration:0.3,ease:"back.out(2)"}},{st:.2f});')
            js.append(f'tl.to("#s8-h{i}",{{opacity:0,y:-380,x:{[-30, 25, -10, 40][i]},duration:1.2,ease:"power1.out"}},{st + 0.3:.2f});')
        js.append('tl.fromTo("#s8-url",{opacity:0},{opacity:1,duration:0.4},0.8);')

    if sid != "s8":
        body.append(f'<div id="{sid}-wm" data-layout-ignore class="wm {"wmd" if kind == "light" else ""}">poketbisnes.com</div>')
    return "\n".join(body), "\n".join(js)


CSS = f"""
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Poppins',sans-serif;}}
.bg{{position:absolute;inset:0;overflow:hidden;}}
.bg.light{{background:{LIGHT};}}
.bg.dark{{background:{DARK};}}
.bg.green{{background:linear-gradient(170deg,{GREEN} 0%,{GREEN_D} 100%);}}
.bg .glow{{position:absolute;left:-260px;top:420px;width:1600px;height:1600px;border-radius:50%;
  background:radial-gradient(circle,rgba(0,145,64,0.42) 0%,rgba(0,145,64,0.12) 40%,rgba(15,26,20,0) 70%);}}
.arc{{position:absolute;border-radius:50%;border:70px solid rgba(0,145,64,0.07);}}
.arc.w{{border-color:rgba(255,255,255,0.08);}}
.arc.a1{{width:1500px;height:1500px;left:300px;top:900px;}}
.arc.a2{{width:1100px;height:1100px;left:-700px;top:-300px;}}
.head{{position:absolute;left:130px;right:130px;top:340px;text-align:center;font-weight:600;font-size:66px;line-height:1.15;letter-spacing:-0.01em;z-index:5;}}
.head .line{{display:block;}}
.head .w{{display:inline-block;margin:0 0.13em;opacity:0;}}
.head .w.on{{opacity:1;}}
.head.onlight{{color:#1A1A1A;}}
.head.ondark{{color:#FFFFFF;}}
.head .key{{white-space:nowrap;font-weight:800;font-size:96px;color:{GREEN};text-shadow:0 0 28px rgba(0,145,64,0.45);line-height:1.1;}}
.phone{{position:absolute;left:{PH_X}px;top:{PH_Y}px;width:{PH_W}px;height:{PH_H}px;border-radius:66px;background:#0B0B0B;
  box-shadow:0 40px 80px rgba(0,0,0,0.35),0 0 0 3px #2A2A2A inset;z-index:3;}}
.bg.dark ~ .phone{{box-shadow:0 40px 90px rgba(0,0,0,0.6),0 0 120px rgba(0,145,64,0.35),0 0 0 3px #2A2A2A inset;}}
.screen{{position:absolute;left:{BEZ}px;top:{BEZ}px;width:{SC_W}px;height:{SC_H}px;border-radius:52px;overflow:hidden;background:#fff;}}
.screen .vid{{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;}}
.island{{position:absolute;left:{PH_W / 2 - 58:.0f}px;top:{BEZ + 12}px;width:116px;height:32px;border-radius:16px;background:#000;}}
.badge{{position:absolute;left:{PH_X - 36}px;top:{PH_Y - 36}px;width:92px;height:92px;border-radius:50%;background:{GREEN};color:#fff;
  font-weight:800;font-size:54px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,145,64,0.5);z-index:6;border:5px solid #fff;}}
.ring{{position:absolute;border:6px solid {GREEN};border-radius:28px;box-shadow:0 0 0 8px rgba(0,145,64,0.25),0 0 30px rgba(0,145,64,0.6);opacity:0;}}
.spark{{position:absolute;opacity:0;z-index:4;}}
.spark svg{{width:100%;height:100%;display:block;}}
.wm{{position:absolute;left:0;right:0;top:1700px;text-align:center;font-weight:600;font-size:30px;color:rgba(255,255,255,0.6);z-index:5;}}
.wm.wmd{{color:rgba(26,26,26,0.45);}}
.blank{{position:absolute;inset:0;background:#F3F5F1;display:flex;flex-direction:column;align-items:center;justify-content:center;}}
.doc{{width:240px;height:300px;}}
.xmark{{position:absolute;left:{SC_W / 2 - 110:.0f}px;top:{SC_H / 2 - 160:.0f}px;width:220px;height:220px;opacity:0;}}
.blankcap{{margin-top:26px;font-size:28px;font-weight:600;color:#5F6A60;opacity:0;}}
.stack{{position:absolute;left:290px;top:820px;width:500px;height:600px;}}
.paper{{position:absolute;left:0;top:120px;width:500px;height:440px;background:#fff;border-radius:26px;box-shadow:0 14px 40px rgba(0,0,0,0.12);padding:44px 46px;opacity:0;}}
.paper .plab{{display:inline-block;background:{GREEN};color:#fff;font-weight:800;font-size:34px;padding:6px 22px;border-radius:14px;margin-bottom:30px;}}
.paper i{{display:block;height:20px;border-radius:10px;background:#E8ECE6;margin:18px 0;}}
.paper i.s{{width:60%;}}
.clock{{position:absolute;left:640px;top:720px;width:250px;height:250px;opacity:0;z-index:9;filter:drop-shadow(0 14px 30px rgba(217,45,58,0.35));}}
.clock svg{{width:100%;height:100%;}}
.typing{{position:absolute;left:130px;right:130px;top:690px;text-align:center;font-size:36px;font-weight:600;color:#6B746C;white-space:nowrap;opacity:0;}}
.cur{{color:{GREEN};}}
.donepill{{position:absolute;left:340px;top:1530px;width:400px;height:96px;border-radius:48px;background:{GREEN};color:#fff;font-weight:800;font-size:44px;
  display:flex;align-items:center;justify-content:center;box-shadow:0 16px 40px rgba(0,145,64,0.5);opacity:0;z-index:7;}}
.sidetag{{position:absolute;left:70px;top:1100px;background:#fff;border-radius:26px;padding:22px 30px;font-size:34px;font-weight:600;color:#1A1A1A;
  box-shadow:0 16px 40px rgba(0,0,0,0.12);opacity:0;z-index:7;line-height:1.2;}}
.sidetag b{{color:{GREEN};font-weight:800;}}
.card{{position:absolute;left:190px;top:760px;width:700px;background:#fff;border-radius:44px;padding:56px 64px;box-shadow:0 30px 80px rgba(0,0,0,0.45),0 0 120px rgba(0,145,64,0.35);opacity:0;z-index:6;}}
.ctitle{{font-size:40px;font-weight:800;color:#1A1A1A;margin-bottom:26px;}}
.crow{{display:flex;align-items:center;font-size:52px;font-weight:600;color:#1A1A1A;margin:22px 0;}}
.tick{{width:76px;height:76px;border-radius:50%;background:{GREEN};color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:44px;font-weight:800;margin-right:30px;opacity:0;}}
.pill{{position:absolute;left:110px;right:110px;top:360px;text-align:center;font-size:40px;font-weight:600;color:#fff;opacity:0;z-index:5;}}
.pill b{{font-weight:800;}}
.ask{{position:absolute;left:0;right:0;top:470px;text-align:center;font-size:72px;font-weight:800;color:#fff;opacity:0;z-index:5;}}
.head.ongreen .key{{color:#fff;}}
.ccard{{position:absolute;left:140px;top:860px;width:800px;min-height:220px;background:#fff;border-radius:44px;padding:44px 48px;display:flex;align-items:center;
  box-shadow:0 30px 70px rgba(0,60,25,0.45);opacity:0;z-index:6;}}
.av{{width:110px;height:110px;border-radius:50%;background:#E3F1E8;color:{GREEN};font-weight:800;font-size:56px;display:flex;align-items:center;justify-content:center;flex:none;margin-right:34px;}}
.cname{{font-size:30px;color:#7B857C;font-weight:600;}}
.ctext{{font-size:88px;font-weight:800;color:#1A1A1A;letter-spacing:0.04em;line-height:1.1;min-height:96px;}}
.lt{{opacity:0;}}
.cur2{{color:{GREEN};font-weight:400;}}
.hrt0{{position:absolute;right:44px;top:50%;width:54px;height:54px;margin-top:-27px;}}
.heart{{position:absolute;top:960px;width:90px;height:90px;opacity:0;z-index:8;}}
.url{{position:absolute;left:0;right:0;top:1180px;text-align:center;font-size:44px;font-weight:800;color:#fff;opacity:0;letter-spacing:0.01em;}}
"""


def scene_file(sid, dur, kind):
    body, js = scene_body(sid, kind, dur)
    extra_css = "#s5-w1{font-size:72px;}" if sid == "s5" else ""
    if kind == "green":
        body = body.replace('class="head ondark"', 'class="head ondark ongreen"')
        extra_css = "#root .head{top:340px;}"
        # CTA headline sits above the comment card
    return f"""<template>
<style>
{CSS}
{extra_css}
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


def sfx_events():
    ev = []  # (name, abs time, volume)
    for sid, st, du, kind in SCENES:
        if st > 0:
            ev.append(("whoosh-short", max(0, st - 0.15), 0.35))
        for t in key_times(sid):
            ev.append(("pop", st + t, 0.4))
        if FOOT.get(sid, (0, 0, 0, None))[3]:
            ev.append(("pop", st + 0.25, 0.3))
    ev += [
        ("pop", 1.29, 0.5),  # red X on blank invoice (s1)
        ("click", ST["s5"] + 0.8, 0.8),  # tap Convert to Invoice
        ("chime", ST["s5"] + 4.1, 0.45),  # invoice created
        ("pop", ST["s7"] + 2.85, 0.3), ("pop", ST["s7"] + 3.2, 0.3), ("pop", ST["s7"] + 3.55, 0.3),  # ticks
        ("key-press", ST["s8"] + 2.68, 0.5), ("key-press", ST["s8"] + 2.84, 0.5), ("key-press", ST["s8"] + 3.0, 0.5),
        ("sparkle", ST["s8"] + 3.2, 0.35),
    ]
    ev.sort(key=lambda e: e[1])
    return ev


def index_file():
    hosts = []
    for sid, st, du, kind in SCENES:
        hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}"
        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>''')
    audio = [f'      <audio id="vo" class="clip" src="assets/voice/vo.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-volume="1"></audio>']
    # assign sfx lanes so overlapping clips never share one
    lanes = []
    for i, (n, t, v) in enumerate(sfx_events()):
        d = {"chime": 2.5, "sparkle": 1.8, "click": 0.36, "key-press": 0.43, "whoosh-short": 0.57}.get(n, 0.6)
        lane = next((k for k, end in enumerate(lanes) if end <= t), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = t + d
        audio.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t:.2f}" data-duration="{d}" data-track-index="{3 + lane}" data-volume="{v}"></audio>')
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {DARK}; }}
      #main {{ position: relative; width: 100%; height: 100%; font-family: 'Poppins', sans-serif; }}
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
    (ROOT / "compositions").mkdir(exist_ok=True)
    for sid, st, du, kind in SCENES:
        (ROOT / "compositions" / f"{sid}.html").write_text(scene_file(sid, du, kind))
    (ROOT / "index.html").write_text(index_file())
    print("ok", len(SCENES), "scenes,", len(sfx_events()), "sfx")


if __name__ == "__main__":
    main()
