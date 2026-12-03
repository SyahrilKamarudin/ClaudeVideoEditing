#!/usr/bin/env python3
"""EDL for 03-laporan (talking head). Cuts Ril's video into ranges, builds the VO track and caption groups.
Usage: python3 tools/edl.py <talking_head.mp4> <whisper_words.json>
Writes assets/voice/vo.mp3 and assets/voice/edl.json.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src, wjson = sys.argv[1:3]

# (scene id, src start, src end, mode)  mode: face = full screen, anim / app = face in a circle
RANGES = [
    ("a", 0.00, 8.70, "face"),
    ("b1", 10.40, 19.70, "anim"),
    ("b2", 19.70, 26.80, "anim"),
    ("c", 28.50, 37.50, "anim"),
    ("d", 38.70, 43.50, "face"),
    ("e", 44.60, 57.80, "app"),
    ("f", 59.70, 71.95, "app"),
    ("g", 73.10, 83.50, "app"),
    ("h", 85.20, 101.20, "app"),
    ("i", 101.30, 111.60, "face"),
]
FIX = {"POKET": "Poket", "BISNES": "Bisnes", "BISNES.": "Bisnes.", "REPORT": "Report", "REPORT.": "Report.",
       "yaitu": "iaitu", "Yaitu": "Iaitu", "&L": "&L", "just": "just"}

words = json.load(open(wjson))
# merge "-simptom" style tokens and "P" + "&L"
merged = []
for w in words:
    t = FIX.get(w["w"], w["w"])
    if merged and (t.startswith("-") or t.startswith("&")):
        merged[-1]["w"] += t
        merged[-1]["e"] = w["e"]
    else:
        merged.append({"w": t, "s": w["s"], "e": w["e"]})

t = 0.0
scenes, out_words = [], []
for sid, a, b, mode in RANGES:
    scenes.append({"id": sid, "start": round(t, 3), "dur": round(b - a, 3), "src": a, "mode": mode})
    for w in merged:
        if w["s"] >= a - 0.02 and w["s"] < b:
            out_words.append({"w": w["w"], "s": round(t + w["s"] - a, 3), "e": round(t + min(w["e"], b) - a, 3), "scene": sid})
    t += b - a
total = round(t, 3)

# caption groups: up to 4 words, break on sentence end or a pause > 0.45 s
groups, cur = [], []
for i, w in enumerate(out_words):
    cur.append(w)
    nxt = out_words[i + 1] if i + 1 < len(out_words) else None
    end_sentence = re.search(r"[.?!,]$", w["w"]) is not None
    if len(cur) >= 4 or end_sentence or nxt is None or nxt["s"] - w["e"] > 0.45 or nxt["scene"] != w["scene"]:
        groups.append({"s": cur[0]["s"], "e": (nxt["s"] if nxt and nxt["s"] - w["e"] < 0.45 and nxt["scene"] == w["scene"] else w["e"] + 0.25),
                       "words": [{"w": x["w"], "s": x["s"]} for x in cur]})
        cur = []

parts = []
for k, (sid, a, b, mode) in enumerate(RANGES):
    at = scenes[k]["start"]
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.02:.3f}:d=0.02,adelay={int(at * 1000)}:all=1[p{k}]")
mix = "".join(f"[p{k}]" for k in range(len(RANGES)))
filt = ";".join(parts) + f";{mix}amix=inputs={len(RANGES)}:normalize=0,highpass=f=90,afftdn=nf=-28:nr=14,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,apad=whole_dur={total},atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", filt, "-map", "[o]", "-ar", "44100", "-b:a", "192k",
                str(ROOT / "assets/voice/vo.mp3")], check=True)
json.dump({"total": total, "scenes": scenes, "words": out_words, "captions": groups},
          open(ROOT / "assets/voice/edl.json", "w"), ensure_ascii=False, indent=1)
print("total", total, "captions", len(groups))
for s in scenes:
    print(s["id"], s["start"], s["dur"], s["mode"], " ".join(f"{w['w']}@{w['s'] - s['start']:.2f}" for w in out_words if w["scene"] == s["id"]))
