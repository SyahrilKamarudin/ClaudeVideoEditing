#!/usr/bin/env python3
"""Generate the HyperFrames scenes for 01-cashflow (Ril's own recorded VO).

Run from the project folder:  python3 tools/build.py
Shared look (CSS, phone, headline, rings, sparkles) is imported from ../02-invoice/tools/build.py.
Scene starts/durations come from assets/voice/edl.json (made by tools/edit_vo.py).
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
TOTAL = EDL["total"]
KIND = ["dark", "light"] * 7 + ["green"]
SCENES = [(s["id"], s["start"], s["dur"], KIND[i]) for i, s in enumerate(EDL["scenes"])]
ST = {s[0]: s[1] for s in SCENES}
DUR = {s[0]: s[2] for s in SCENES}

# On-screen headline: (word, scene-local time from Ril's VO, keyword?)
HEAD = {
    "s1": [[("Masih", 0.0, 0), ("catat", 0.5, 0), ("dalam", 1.7, 0)], [("buku&nbsp;manual?", 2.18, 1)]],
    "s2": [[("Untung", 4.61, 1), ("ke", 5.01, 0), ("rugi?", 5.17, 1)]],
    "s3": [[("Duit", 0.23, 0), ("masuk,", 0.49, 0), ("keluar", 1.37, 0)], [("semua", 1.83, 0), ("bercampur", 2.41, 1)]],
    "s4": [[("Guna", 1.31, 0)], [("Poket&nbsp;Bisnes", 1.67, 1)]],
    "s5": [[("Semua", 4.03, 0), ("dalam", 4.97, 0)], [("satu&nbsp;skrin", 5.21, 1)]],
    "s6": [[("Tekan", 1.17, 0), ("butang", 1.65, 0), ("+", 1.99, 1)]],
    "s7": [[("Duit", 0.23, 0), ("masuk", 0.45, 0)], [("Income", 1.29, 1)]],
    "s8": [[("Gaji,", 1.17, 0), ("sewa", 1.99, 0)], [("Fixed&nbsp;Cost", 4.27, 1)]],
    "s9": [[("Kos", 0.23, 0), ("naik", 0.63, 0), ("turun", 0.91, 0)], [("Variable&nbsp;Cost", 6.25, 1)]],
    "s10": [[("Customer", 1.43, 0), ("belum", 2.09, 0), ("bayar?", 2.31, 0)], [("Debtor", 4.37, 1)]],
    "s11": [[("Hutang", 0.73, 0), ("supplier?", 1.29, 0)], [("Creditor", 3.37, 1)]],
    "s12": [[("Stok", 1.31, 0), ("masuk,", 1.67, 0), ("keluar", 2.51, 0)], [("Track", 3.63, 1)]],
    "s13": [[("Semua", 1.09, 0), ("naik", 2.01, 0), ("ke", 2.21, 0)], [("dashboard", 2.51, 1)]],
    "s14": [[("Tak", 0.75, 0), ("payah", 0.95, 0), ("buku&nbsp;manual", 2.01, 1)], [("Tak", 2.87, 0), ("payah", 3.05, 0), ("Excel", 4.07, 1)]],
    "s15": [[("Komen", 4.19, 0)], [("Poket&nbsp;Bisnes", 4.75, 1)]],
}
kit.HEAD = HEAD  # kit.head_html / head_js / key_times read this

# footage: scene -> (clip, start, duration, badge)
FOOT = {
    "s4": ("dash1", 0.0, DUR["s4"], None),
    "s5": ("dash2", 0.0, DUR["s5"], None),
    "s6": ("plus", 0.0, DUR["s6"], 1),
    "s7": ("income", 0.0, DUR["s7"], None),
    "s8": ("fixed", 0.0, DUR["s8"], 2),
    "s9": ("variable", 0.0, DUR["s9"], None),
    "s10": ("debtor", 0.0, DUR["s10"], 3),
    "s11": ("creditor", 0.0, DUR["s11"], None),
    "s12": ("stock", 0.0, DUR["s12"], 4),
    "s13": ("dash3", 0.0, DUR["s13"], None),
}
# rings: scene -> list of (name, x, y, w, h, t_in, t_out) in cropped-footage px (592x1144)
RINGS = {
    "s5": [("bal", 185, 262, 290, 100, 0.23, 1.1), ("tgt", 300, 393, 500, 100, 1.17, 2.9), ("cf", 296, 590, 560, 150, 2.97, 4.0)],
    "s6": [("plus", 296, 954, 170, 170, 1.5, 2.3)],
    "s7": [("tab", 121, 234, 190, 64, 1.29, 2.2), ("cat", 296, 650, 570, 170, 2.27, 4.8)],
    "s8": [("tab", 296, 234, 190, 64, 0.5, 1.1), ("cat", 296, 628, 570, 120, 1.17, 3.9), ("tab2", 296, 234, 190, 64, 4.2, 5.1)],
    "s9": [("tab", 470, 234, 190, 64, 0.6, 2.3), ("cat", 296, 660, 570, 170, 2.39, 5.9), ("tab2", 470, 234, 190, 64, 6.2, 7.5)],
    "s10": [("tab", 118, 222, 190, 64, 3.87, 6.6)],
    "s11": [("tab", 296, 222, 190, 64, 2.81, 6.4)],
    "s12": [("io", 296, 354, 560, 80, 1.31, 4.1), ("val", 296, 213, 560, 180, 4.21, 6.5)],
    "s13": [("bal", 296, 323, 560, 300, 3.49, 4.6), ("rec", 296, 778, 560, 150, 4.75, 6.0), ("pay", 296, 962, 560, 150, 6.17, 8.1)],
}
TAGS = {  # side tags: scene -> list of (html, top px, t_in)
    "s10": [("Senang nak<br><b>kejar nanti</b>", 1120, 4.9)],
    "s11": [("Tak lupa<br><b>bila nak bayar</b>", 1120, 4.39)],
    "s13": [("Siapa<br><b>belum bayar</b>", 1150, 4.75), ("Kita<br><b>hutang siapa</b>", 1300, 6.17)],
}

EXTRA_CSS = f"""
.note{{position:absolute;inset:0;background:#FFF8E1;}}
.note svg{{position:absolute;left:0;top:0;width:100%;height:100%;}}
.bank{{position:absolute;left:190px;top:820px;width:700px;background:#fff;border-radius:44px;padding:52px 60px;box-shadow:0 30px 70px rgba(0,0,0,0.12);opacity:0;}}
.bank .lbl{{font-size:36px;font-weight:600;color:#6B746C;}}
.bank .amt{{font-size:110px;font-weight:800;color:#1A1A1A;letter-spacing:-0.02em;}}
.bank .bar{{height:18px;border-radius:9px;background:#EEF1EC;margin-top:26px;overflow:hidden;}}
.bank .bar i{{display:block;height:100%;width:100%;background:{RED};border-radius:9px;transform-origin:left center;}}
.month{{position:absolute;left:0;right:0;top:700px;text-align:center;font-size:46px;font-weight:600;color:#1A1A1A;opacity:0;}}
.qm{{position:absolute;top:1280px;width:150px;height:150px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:96px;font-weight:800;color:#fff;opacity:0;}}
.chip{{position:absolute;left:0;top:0;padding:18px 34px;border-radius:40px;font-size:46px;font-weight:800;color:#fff;opacity:0;white-space:nowrap;}}
.chip.in{{background:{GREEN};}} .chip.out{{background:{RED};}}
.sticky{{position:absolute;left:250px;top:1180px;width:580px;background:#FFF3B0;border-radius:18px;padding:40px 46px;font-size:46px;font-weight:700;color:#1A1A1A;
  box-shadow:0 24px 60px rgba(0,0,0,0.45);opacity:0;z-index:6;line-height:1.25;}}
.sticky s{{text-decoration-color:{RED};text-decoration-thickness:6px;}}
.sticky .stamp{{display:inline-block;margin-top:18px;border:6px solid {RED};color:{RED};border-radius:14px;padding:4px 20px;font-size:42px;font-weight:800;opacity:0;}}
.icon{{position:absolute;top:760px;width:330px;height:400px;opacity:0;}}
.icon svg{{width:100%;height:100%;}}
.icon .x{{position:absolute;left:50px;top:70px;width:230px;height:230px;opacity:0;}}
"""

NOTE_SVG = f"""<svg viewBox="0 0 412 796">
<g stroke="#E8C9C0" stroke-width="3">{''.join(f'<line x1="20" y1="{y}" x2="392" y2="{y}"/>' for y in range(150, 760, 52))}</g>
<line x1="70" y1="0" x2="70" y2="796" stroke="#F2A7A0" stroke-width="4"/>
<g font-family="Poppins" font-weight="600" font-size="30" fill="#3A4A8C">
<text x="90" y="140">Jual nasi lemak  +50</text><text x="90" y="192">Beli telur  -18</text>
<text x="90" y="244">Gas?  -</text><text x="90" y="296">Ali hutang 30</text>
<text x="90" y="348">Jual  +?</text><text x="90" y="400">Minyak  -22</text></g>
<path d="M90 440 C140 470 190 420 240 455 S330 430 360 470" stroke="#3A4A8C" stroke-width="5" fill="none"/>
<path d="M95 500 C150 520 200 480 260 515" stroke="#3A4A8C" stroke-width="5" fill="none"/>
</svg>"""
X_SVG = f'<svg viewBox="0 0 100 100"><path d="M20 20 L80 80 M80 20 L20 80" stroke="{RED}" stroke-width="14" stroke-linecap="round"/></svg>'
BOOK_SVG = """<svg viewBox="0 0 330 400"><rect x="20" y="20" width="290" height="360" rx="26" fill="#3A4A8C"/><rect x="45" y="20" width="16" height="360" fill="#2B3870"/>
<rect x="90" y="70" width="180" height="70" rx="12" fill="#fff"/><text x="180" y="118" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="40" fill="#3A4A8C">555</text></svg>"""
SHEET_SVG = f"""<svg viewBox="0 0 330 400"><rect x="20" y="20" width="290" height="360" rx="26" fill="#fff" stroke="#D5DBD3" stroke-width="6"/>
<rect x="20" y="20" width="290" height="70" rx="26" fill="#1E7A46"/>{''.join(f'<line x1="20" y1="{y}" x2="310" y2="{y}" stroke="#D5DBD3" stroke-width="4"/>' for y in range(140, 380, 50))}
{''.join(f'<line x1="{x}" y1="90" x2="{x}" y2="380" stroke="#D5DBD3" stroke-width="4"/>' for x in (110, 210))}</svg>"""


def tween(sel, frm, to, t):
    return f'tl.fromTo("{sel}",{frm},{to},{t:.2f});'


def ring_js(sid, name, tin, tout):
    return [tween(f"#{sid}-{name}", '{opacity:0,scale:1.25}', '{opacity:1,scale:1,duration:0.28,ease:"power2.out"}', tin),
            f'tl.to("#{sid}-{name}",{{opacity:0,duration:0.2}},{tout:.2f});']


def scene_body(sid, kind, dur):
    body = [kit.bg_html(kind, sid), kit.head_html(sid, kind)]
    js = [kit.head_js(sid)]

    if sid == "s1":
        inner = f'<div class="note">{NOTE_SVG}</div><div id="s1-x" class="xmark">{X_SVG}</div>'
        body.append(kit.phone_html(sid, inner))
        body.append(kit.sparkles(sid, kind))
        js.append(tween("#s1-phone", '{opacity:1,scale:0.92,y:20}', '{opacity:1,scale:1,y:0,duration:0.45,ease:"back.out(1.6)"}', 0))
        js.append(tween("#s1-x", '{opacity:0,scale:2.2,rotation:-20}', '{opacity:1,scale:1,rotation:0,duration:0.35,ease:"back.out(2)"}', 4.56))
        js.append(tween("#s1-phone", '{x:0}', '{x:-10,duration:0.05,yoyo:true,repeat:5,ease:"none"}', 4.7))
        js.append(kit.sparkle_js(sid, dur))

    elif sid == "s2":
        body.append('<div id="s2-month" class="month">Hujung bulan...</div>')
        body.append('<div id="s2-bank" class="bank"><div class="lbl">Baki bank</div><div class="amt">RM&nbsp;<span id="s2-amt">3,200</span></div><div class="bar"><i id="s2-bar"></i></div></div>')
        body.append(f'<div id="s2-q1" class="qm" style="left:250px;background:{GREEN}">?</div><div id="s2-q2" class="qm" style="left:680px;background:{RED}">?</div>')
        js.append(tween("#s2-month", '{opacity:0,y:20}', '{opacity:1,y:0,duration:0.3}', 0.23))
        js.append(tween("#s2-bank", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.5,ease:"power3.out"}', 0.5))
        js.append('const s2c={v:3200};tl.fromTo(s2c,{v:3200},{v:120,duration:1.4,ease:"power2.in",onUpdate:()=>{document.querySelector("#s2-amt").textContent=Math.round(s2c.v).toLocaleString("en-US");}},2.09);')
        js.append(tween("#s2-bar", '{scaleX:1}', '{scaleX:0.04,duration:1.4,ease:"power2.in"}', 2.09))
        js.append(tween("#s2-bank", '{x:0}', '{x:8,duration:0.06,yoyo:true,repeat:5,ease:"none"}', 3.5))
        js.append('tl.to("#s2-month",{opacity:0,duration:0.3},4.3);')
        js.append(tween("#s2-q1", '{opacity:0,scale:0.3,rotation:-30}', '{opacity:1,scale:1,rotation:0,duration:0.4,ease:"back.out(2.5)"}', 4.61))
        js.append(tween("#s2-q2", '{opacity:0,scale:0.3,rotation:30}', '{opacity:1,scale:1,rotation:0,duration:0.4,ease:"back.out(2.5)"}', 5.17))

    elif sid == "s3":
        chips = [("+RM50", "in", 140, 760), ("-RM18", "out", 640, 820), ("+RM120", "in", 380, 940), ("-RM22", "out", 140, 1060),
                 ("+RM35", "in", 660, 1080), ("-RM40", "out", 420, 1180)]
        for i, (txt, c, x, y) in enumerate(chips):
            body.append(f'<div id="s3-c{i}" class="chip {c}" data-layout-allow-overlap style="left:{x}px;top:{y}px">{txt}</div>')
            t = 0.4 + i * 0.22
            js.append(tween(f"#s3-c{i}", '{opacity:0,y:-200,rotation:-20}', '{opacity:1,y:0,rotation:%d,duration:0.4,ease:"back.out(1.6)"}' % [-6, 5, -3, 8, -7, 4][i], t))
            dx, dy = [(260, 120), (-300, 160), (120, -180), (300, -60), (-260, -120), (-80, -220)][i]
            js.append(f'tl.to("#s3-c{i}",{{x:{dx},y:{dy},rotation:{[20, -25, 15, -10, 30, -18][i]},duration:0.9,ease:"power2.inOut"}},2.41);')
        body.append('<div id="s3-note" class="sticky">Hutang customer?<br><span id="s3-stamp" class="stamp">LUPA KUTIP!</span></div>')
        js.append(tween("#s3-note", '{opacity:0,y:80,rotation:-6}', '{opacity:1,y:0,rotation:-3,duration:0.45,ease:"back.out(1.6)"}', 3.29))
        js.append(tween("#s3-stamp", '{opacity:0,scale:2}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(2.5)"}', 4.35))

    elif sid == "s14":
        body.append(f'<div id="s14-book" class="icon" style="left:200px">{BOOK_SVG}<div id="s14-x1" class="x">{X_SVG}</div></div>')
        body.append(f'<div id="s14-sheet" class="icon" style="left:550px">{SHEET_SVG}<div id="s14-x2" class="x">{X_SVG}</div></div>')
        body.append('<div id="s14-card" class="card"><div class="ctitle">Cukup satu tabiat</div><div class="crow"><span id="s14-t0" class="tick">&#10003;</span><span>Record setiap hari</span></div></div>')
        js.append(tween("#s14-book", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.45,ease:"power3.out"}', 1.8))
        js.append(tween("#s14-x1", '{opacity:0,scale:2}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}', 2.4))
        js.append(tween("#s14-sheet", '{opacity:0,y:60}', '{opacity:1,y:0,duration:0.45,ease:"power3.out"}', 3.6))
        js.append(tween("#s14-x2", '{opacity:0,scale:2}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}', 4.1))
        js.append('tl.to(["#s14-book","#s14-sheet"],{opacity:0,y:40,duration:0.3,ease:"power2.in"},4.75);')
        js.append(tween("#s14-card", '{opacity:0,y:60,scale:0.9}', '{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.6)"}', 4.91))
        js.append(tween("#s14-t0", '{opacity:0,scale:0}', '{opacity:1,scale:1,duration:0.3,ease:"back.out(3)"}', 5.95))

    elif sid == "s15":
        body.append('<div id="s15-pill" class="pill">Bisnes kecil pun boleh mula <b>percuma</b></div>')
        body.append('<div id="s15-ask" class="ask">Nak link?</div>')
        letters = "".join(f'<span id="s15-l{i}" class="lt">{c if c != " " else "&nbsp;"}</span>' for i, c in enumerate("POKET BISNES"))
        body.append(f'''<div id="s15-card" class="ccard"><div class="av">U</div><div class="cbody"><div class="cname">Usahawan &middot; baru sahaja</div>
<div class="ctext" style="font-size:68px">{letters}<span id="s15-cur" class="cur2">|</span></div></div></div>''')
        heart = '<path d="M12 21s-7.5-4.6-9.5-9.2C1 8.4 3.2 5 6.6 5c2 0 3.4 1.1 4.1 2.3h2.6C14 6.1 15.4 5 17.4 5 20.8 5 23 8.4 21.5 11.8 19.5 16.4 12 21 12 21z" fill="%s"/>' % RED
        body.append("".join(f'<svg id="s15-h{i}" class="heart" style="left:{x}px" viewBox="0 0 24 24">{heart}</svg>' for i, x in enumerate([820, 880, 770, 850])))
        body.append('<div id="s15-url" class="url">poketbisnes.com</div>')
        js.append(tween("#s15-pill", '{opacity:0,y:30}', '{opacity:1,y:0,duration:0.4,ease:"power3.out"}', 0.23))
        js.append(tween("#s15-card", '{opacity:0,y:80,scale:0.92}', '{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(1.5)"}', 0.6))
        js.append(tween("#s15-url", '{opacity:0}', '{opacity:1,duration:0.4}', 0.9))
        js.append(tween("#s15-ask", '{opacity:0,scale:0.7}', '{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}', 3.41))
        js.append('tl.to("#s15-pill",{opacity:0,y:-20,duration:0.25},4.0);')
        js.append('tl.to("#s15-ask",{opacity:0,duration:0.25},4.0);')
        for i in range(12):
            js.append(tween(f"#s15-l{i}", '{opacity:0}', '{opacity:1,duration:0.01}', 4.75 + i * 0.05))
        js.append(tween("#s15-cur", '{opacity:1}', '{opacity:0,duration:0.25,yoyo:true,repeat:9,ease:"steps(1)"}', 0.6))
        for i in range(4):
            st = 5.4 + i * 0.25
            js.append(tween(f"#s15-h{i}", '{opacity:0,y:0,scale:0.5}', '{opacity:1,y:-60,scale:1,duration:0.3,ease:"back.out(2)"}', st))
            js.append(f'tl.to("#s15-h{i}",{{opacity:0,y:-380,x:{[-30, 25, -10, 40][i]},duration:1.0,ease:"power1.out"}},{st + 0.3:.2f});')

    elif sid in FOOT:
        foot = FOOT[sid]
        inner = kit.video_tag(sid, foot) + "".join(kit.ring_html(sid, x, y, round(w * kit.K), round(h * kit.K), name) for name, x, y, w, h, *_ in RINGS.get(sid, []))
        body.append(kit.phone_html(sid, inner, foot[3]))
        body.append(kit.sparkles(sid, kind))
        js.append(kit.phone_in_js(sid, dur, 0.0, True))
        if foot[3]:
            js.append(tween(f"#{sid}-badge", '{opacity:0,scale:0}', '{opacity:1,scale:1,duration:0.45,ease:"back.out(2.5)"}', 0.25))
        js.append(kit.sparkle_js(sid, dur))
        for name, x, y, w, h, tin, tout in RINGS.get(sid, []):
            js += ring_js(sid, name, tin, min(tout, dur - 0.1))
        for i, (html, top, t) in enumerate(TAGS.get(sid, [])):
            body.append(f'<div id="{sid}-tag{i}" class="sidetag" style="top:{top}px">{html}</div>')
            js.append(tween(f"#{sid}-tag{i}", '{opacity:0,x:-30}', '{opacity:1,x:0,duration:0.35,ease:"power3.out"}', t))

    if sid != "s15":
        body.append(f'<div id="{sid}-wm" data-layout-ignore class="wm {"wmd" if kind == "light" else ""}">poketbisnes.com</div>')
    return "\n".join(body), "\n".join(js)


def scene_file(sid, dur, kind):
    body, js = scene_body(sid, kind, dur)
    if kind == "green":
        body = body.replace('class="head ondark"', 'class="head ondark ongreen"')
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


def sfx_events():
    ev = []
    for sid, st, du, kind in SCENES:
        if st > 0:
            ev.append(("whoosh-short", max(0, st - 0.15), 0.35))
        for t in kit.key_times(sid):
            ev.append(("pop", st + t, 0.4))
        if sid in FOOT and FOOT[sid][3]:
            ev.append(("pop", st + 0.25, 0.3))
    ev += [
        ("pop", ST["s1"] + 4.56, 0.5),
        ("click", ST["s6"] + 2.2, 0.8),
        ("chime", ST["s13"] + 2.51, 0.4),
        ("pop", ST["s14"] + 2.4, 0.4), ("pop", ST["s14"] + 4.1, 0.4), ("pop", ST["s14"] + 5.95, 0.4),
        ("key-press", ST["s15"] + 4.75, 0.5), ("key-press", ST["s15"] + 4.95, 0.5), ("key-press", ST["s15"] + 5.15, 0.5),
        ("sparkle", ST["s15"] + 5.4, 0.35),
    ]
    ev.sort(key=lambda e: e[1])
    return ev


def index_file():
    hosts = [f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}"
        data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>''' for sid, st, du, kind in SCENES]
    audio = [f'      <audio id="vo" class="clip" src="assets/voice/vo.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-volume="1"></audio>']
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
    print("ok", len(SCENES), "scenes,", len(sfx_events()), "sfx, total", TOTAL)


if __name__ == "__main__":
    main()
