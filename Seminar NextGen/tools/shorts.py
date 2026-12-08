#!/usr/bin/env python3
"""Seminar talk (phone recording, 360x640) -> simple TikTok shorts: hook title, video, word captions.

Usage:  python3 tools/shorts.py <clip_id|all>
Env:    SEM_VIDEO (source mp4), SEM_WORDS (faster-whisper transcript.json), SEM_FONTS (folder with Poppins TTFs)
Clips:  tools/clips.json  [{id, hook, ranges:[[a,b],...], crop?:[x,y,size], fix?:{word: replacement}}]
Output: Edited/<id>.mp4 (1080x1920, 30 fps, -14 LUFS). Pure ffmpeg + libass, no HyperFrames.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = os.environ.get("SEM_VIDEO", "")
WORDS_JSON = os.environ.get("SEM_WORDS", "")
FONTS = os.environ.get("SEM_FONTS", "")
W, H = 1080, 1920
GAP = 0.15
VY, VS = 460, 1080           # video square: top y, size
CROP = [0, 0, 360]           # default square crop of the 360x640 source (speaker + slide; table cut off)
# B-roll: hall atmosphere from the opening of the recording + slide close-ups at the same moment
# (file or None for the talk video, start, crop or None for a ready 1080x1080 clip)
HALL = [("assets/broll/hall.mp4", 0.0, None), (None, 0.3, [0, 110, 360]), (None, 5.0, [0, 40, 360]),
        ("assets/broll/hall.mp4", 0.6, None), (None, 17.5, [0, 40, 360])]
GROUP = ("assets/broll/group.mp4", 0.0, None)
SLIDE_CROP = [125, 0, 235]
BR_DUR, BR_EVERY = 2.4, 11.0
CYAN, YEL = "&H00E1C81E", "&H000AD6FF"   # ASS BGR
CTA_TEXT = r"Nak belajar lagi? Join {\c" + CYAN + r"}Klinik Bisnes PERCUMA{\c&H00FFFFFF}\NLink di bio"

FIX = [(r"\b[Cc]et ?G[BP]T\b", "ChatGPT"), (r"\b[Aa]ffinate\b", "affiliate"), (r"\bSemilan\b", "Sembilan"), (r"\bMDAG\b", "MDEC"),
       (r"\bBik\b", "beg"), (r"\balgoritm\b", "algoritma"), (r"\boutsoft\b", "outsource"), (r"\b[Nn]omor\b", "nombor"), (r"\bYaitu\b", "Iaitu"),
       (r"\bbusiness\b", "bisnes"), (r"\bBusiness\b", "Bisnes"), (r"\bbisnis\b", "bisnes"), (r"\bTuan-[Tt]uan\b", "tuan-tuan"), (r"\bTuan-[Pp]uan\b", "tuan-puan"), (r"\bBisnis\b", "Bisnes"), (r"\bokay\b", "okey"), (r"\bOkay\b", "Okey"),
       (r"\bAI\b", "AI"), (r"\bkos\b", "Coach"), (r"\bnomor\b", "nombor")]


def sh(*a):
    subprocess.run(a, check=True)


def words_in(clip):
    allw = [w for s in json.load(open(WORDS_JSON)) for w in s["words"]]
    t, parts, ws = 0.0, [], []
    snapped = []
    for a, b in clip["ranges"]:  # snap cut points to the spoken words
        inside = [w for w in allw if w["s"] >= a - 0.3 and w["e"] <= b + 0.3]
        if inside:
            a, b = max(a - 0.3, inside[0]["s"] - 0.12), min(b + 0.3, inside[-1]["e"] + 0.18)
        snapped.append((round(a, 2), round(b, 2)))
    for k, (a, b) in enumerate(snapped):
        if k:
            t += GAP
        parts.append((a, b, t))
        for w in allw:
            if w["s"] >= a - 0.02 and w["e"] <= b + 0.15:
                ws.append({"w": w["w"], "s": t + w["s"] - a, "e": t + min(w["e"], b) - a})
        t += b - a
    fixes = clip.get("fix", {})
    TUAN = {"umpan", "perempuan", "dombat", "dompuan", "komban", "obat", "rombohan"}
    tmp = []
    for w in ws:  # "toh umpan" / "toh perempuan" -> tuan puan
        core = re.sub(r"[.,?!]+$", "", w["w"])
        if core.lower() in TUAN and core not in fixes:
            if tmp and tmp[-1]["w"].lower() in ("toh", "tuan", "tu"):
                tmp.pop()
            w = dict(w, w="tuan puan" + w["w"][len(core):])
        tmp.append(w)
    ws = [w for w in tmp if w["w"].lower() != "toh"]
    out = []
    for w in ws:
        tx = w["w"]
        for p, r in FIX:
            tx = re.sub(p, r, tx)
        core = re.sub(r"[.,?!]+$", "", tx)
        tail = tx[len(core):]
        if core in fixes:
            core = fixes[core]
        tx = (core + tail).strip()
        if re.sub(r"[.,?!\s]", "", tx) and not re.match(r"^(h+a+h*|erm|emm|aa)[.,?!]*$", tx, re.I):
            out.append(dict(w, w=tx))
    merged = []
    for w in out:  # "kadang" + "-kadang" -> "kadang-kadang"
        if merged and w["w"].startswith("-"):
            merged[-1] = dict(merged[-1], w=merged[-1]["w"] + w["w"], e=w["e"])
        else:
            merged.append(w)
    out = merged
    KEEP = {"I", "AI", "TikTok", "ChatGPT", "Facebook", "Google", "Coach", "Syahril", "Malaysia", "MDEC", "Brendon", "Burchard", "PQO",
            "Prolific", "Quality", "Output", "Revenue", "Stream", "Recent", "Engagement", "Chief", "Everything", "Officer", "CEO", "YB",
            "Kelantan", "Terengganu", "Petronas", "December", "SMART", "Specific", "Measurable", "Achievable", "Time"}
    for i, w in enumerate(out):  # Whisper capitalises every segment start: lower-case mid-sentence words
        prev = out[i - 1]["w"] if i else "."
        core = re.sub(r"[.,?!]+$", "", w["w"])
        if i and not re.search(r"[.?!]$", prev) and core not in KEEP and re.match(r"^[A-Z][a-z\-]+$", core):
            w["w"] = w["w"][:1].lower() + w["w"][1:]
    if out:
        out[0]["w"] = out[0]["w"][:1].upper() + out[0]["w"][1:]
    return parts, out, round(t + 0.4, 2)


def groups_of(ws):
    gs, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if len(cur) >= 4 or (len(cur) >= 2 and re.search(r"[.?!,]$", w["w"])) or nxt is None or nxt["s"] - w["e"] > 0.5:
            end = nxt["s"] - 0.02 if (nxt and nxt["s"] - w["e"] <= 0.5) else w["e"] + 0.3
            gs.append({"s": cur[0]["s"], "e": end, "words": cur})
            cur = []
    for i in range(len(gs) - 1):
        gs[i]["e"] = min(gs[i]["e"], gs[i + 1]["s"] - 0.02)
    return gs


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def esc(s):
    return s.replace("{", "(").replace("}", ")")


def ass_file(clip, ws, total):
    hook =re.sub(r"\[(.+?)\]", lambda m: r"{\c" + CYAN + "}" + m.group(1) + r"{\c&H00FFFFFF}", clip["hook"]).replace("|", r"\N")
    L = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Hook,Poppins ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,4,5,70,70,0,1",
        "Style: Cap,Poppins ExtraBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1",
        "Style: Tag,Poppins SemiBold,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,3,0,1,0,0,5,40,40,0,1",
        "Style: Cta,Poppins ExtraBold,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 1,{ts(0)},{ts(total - 3.2)},Hook,,0,0,0,,{{\\pos({W // 2},270)}}{hook}",
        f"Dialogue: 1,{ts(0)},{ts(total)},Tag,,0,0,0,,{{\\pos({W // 2},1610)\\alpha&H50&}}COACH SYAHRIL  |  SPEEDOFIS99 ACADEMY",
        f"Dialogue: 2,{ts(total - 3.2)},{ts(total)},Cta,,0,0,0,,{{\\pos({W // 2},270)\\fad(250,0)}}{CTA_TEXT}",
    ]
    for g in groups_of(ws):
        texts = [w["w"] for w in g["words"]]
        for k, w in enumerate(g["words"]):
            a = g["s"] if k == 0 else w["s"]
            b = g["words"][k + 1]["s"] if k + 1 < len(g["words"]) else g["e"]
            if b <= a:
                continue
            line = " ".join((r"{\c" + YEL + "}" + t + r"{\c&H00FFFFFF}") if j == k else t for j, t in enumerate(texts))
            L.append(f"Dialogue: 3,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos({W // 2},{VY + VS - 170})}}{line}")
    return "\n".join(L) + "\n"


def src_time(parts, t):
    for a, b, at in parts:
        if at <= t < at + (b - a):
            return a + t - at
    return None


def broll_plan(clip, parts, total):
    """[(t_in_short, file, src_start, crop, dur)]: hall shots and slide close-ups every ~11 s, group photo under the CTA."""
    out, t, k, h = [], 7.0, 0, clip.get("hall_offset", 0)
    while t + BR_DUR < total - 5.0:
        if k % 2 == 0:
            f, st, cr = HALL[(h + k // 2) % len(HALL)]
            out.append((t, f, st, cr, BR_DUR))
        elif clip.get("slides"):
            sl = clip["slides"][(k // 2) % len(clip["slides"])]
            out.append((t, f"assets/broll/slides/{sl}.mp4", 0.0, None, 3.0))
        else:
            st = src_time(parts, t)
            if st is not None and src_time(parts, t + BR_DUR) is not None:
                out.append((t, None, st, SLIDE_CROP, BR_DUR))
        t += BR_EVERY
        k += 1
    f, st, cr = GROUP
    out.append((total - 3.0, f, st, cr, 3.0))
    return out


def build(clip):
    parts, ws, total = words_in(clip)
    out = ROOT / "Edited" / f"{clip['id']}.mp4"
    out.parent.mkdir(exist_ok=True)
    x, y, s = clip.get("crop", CROP)
    n = len(parts)
    fl = []
    for k, (a, b, _) in enumerate(parts):
        hold = f",tpad=stop_mode=clone:stop_duration={GAP}" if k < n - 1 else ",tpad=stop_mode=clone:stop_duration=0.4"
        fl.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={s}:{s}:{x}:{y},setsar=1,fps=30{hold}[v{k}]")
        apad = f",apad=pad_dur={GAP}" if k < n - 1 else ",apad=pad_dur=0.4"
        fl.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.3f}:d=0.05{apad}[a{k}]")
    fl.append("".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    fl.append("[cv]split[s1][s2]")
    fl.append(f"[s1]scale={H}:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.28:saturation=0.85[bg]")
    fl.append(f"[s2]hqdn3d=2:2:4:4,scale={VS}:{VS}:flags=lanczos,unsharp=5:5:0.8,eq=contrast=1.04:saturation=1.08[fg0]")
    br = broll_plan(clip, parts, total)
    ins = []
    cur = "fg0"
    for i, (t, f, st, cr, d) in enumerate(br):
        ins += ["-ss", f"{st:.2f}", "-t", f"{d + 0.1:.2f}", "-i", str(ROOT / f) if f else SRC]
        if cr:
            bx, by, bs = cr
            pre = f"crop={bs}:{bs}:{bx}:{by},setsar=1,fps=30,hqdn3d=2:2:4:4,scale={VS}:{VS}:flags=lanczos,unsharp=5:5:0.8,eq=contrast=1.04:saturation=1.08"
        else:
            pre = f"scale={VS}:{VS},setsar=1,fps=30"
        fl.append(f"[{i + 1}:v]{pre},setpts=PTS-STARTPTS+{t:.2f}/TB[b{i}]")
        fl.append(f"[{cur}][b{i}]overlay=0:0:enable='between(t,{t:.2f},{t + d:.2f})':eof_action=pass[f{i}]")
        cur = f"f{i}"
    fl.append(f"[{cur}]null[fg]")
    with tempfile.NamedTemporaryFile("w", suffix=".ass", delete=False) as f:
        f.write(ass_file(clip, ws, total))
        assp = f.name
    fl.append(f"[bg][fg]overlay=0:{VY},ass='{assp}':fontsdir='{FONTS}'[vo]")
    fl.append("[ca]highpass=f=90,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
    sh("ffmpeg", "-v", "error", "-y", "-i", SRC, *ins, "-filter_complex", ";".join(fl), "-map", "[vo]", "-map", "[ao]", "-t", str(total),
       "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-movflags", "+faststart", str(out))
    os.unlink(assp)
    print(clip["id"], total, "s", len(ws), "words", len(br), "b-roll")


def main():
    clips = json.load(open(ROOT / "tools" / os.environ.get("SEM_CLIPS", "clips.json")))
    want = sys.argv[1]
    for c in clips:
        if want in ("all", c["id"]):
            build(c)


if __name__ == "__main__":
    main()
