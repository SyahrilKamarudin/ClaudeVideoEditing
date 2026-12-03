#!/usr/bin/env python3
"""Cut Ril's recorded VO into scenes: drop retakes/fillers, tighten gaps.
Usage: python3 tools/edit_vo.py <isolated_audio> <scribe_json> <out_dir>
Writes out_dir/vo.mp3 and out_dir/edl.json (scene starts + word times on the output timeline).
"""
import json, subprocess, sys
src, stt, out = sys.argv[1:4]
# scene -> list of kept source ranges (seconds). Retake 41.66-43.66 and fillers (aa) are dropped.
SC = [
 ("s1", [(1.26, 6.72)]),
 ("s2", [(7.24, 13.30)]),
 ("s3", [(14.06, 17.00), (17.52, 19.56)]),
 ("s4", [(20.48, 23.06), (24.00, 26.40)]),
 ("s5", [(26.78, 32.86)]),
 ("s6", [(33.26, 36.24)]),
 ("s7", [(36.58, 41.08)]),
 ("s8", [(45.02, 49.80)]),
 ("s9", [(51.12, 55.60), (55.74, 58.34)]),
 ("s10", [(58.80, 59.88), (60.34, 61.86), (62.20, 65.64)]),
 ("s11", [(67.04, 68.90), (69.54, 71.60), (72.02, 73.96)]),
 ("s12", [(74.50, 75.50), (75.84, 78.58), (78.98, 81.22)]),
 ("s13", [(82.22, 82.98), (83.90, 86.16), (86.18, 88.74), (89.14, 91.02)]),
 ("s14", [(91.40, 95.96), (96.32, 97.82), (97.96, 98.96)]),
 ("s15", [(99.38, 102.44), (102.62, 103.28), (103.60, 105.12)]),
]
GAP_IN, GAP_SCENE, LEAD = 0.12, 0.30, 0.15
words = [w for w in json.load(open(stt))["words"] if w["type"] == "word"]
t = 0.0; parts = []; scenes = []; wout = []
for i, (sid, rngs) in enumerate(SC):
    if i: t += GAP_SCENE
    sstart = 0.0 if i == 0 else round(t - LEAD, 3)
    for j, (a, b) in enumerate(rngs):
        if j: t += GAP_IN
        parts.append((a, b, t))
        for w in words:
            if w["start"] >= a - 0.01 and w["end"] <= b + 0.01:
                wout.append({"scene": sid, "w": w["text"], "s": round(t + w["start"] - a, 3), "e": round(t + w["end"] - a, 3)})
        t += b - a
    scenes.append({"id": sid, "start": sstart})
total = round(t + 1.6, 2)
for k, sc in enumerate(scenes):
    nxt = scenes[k + 1]["start"] if k + 1 < len(scenes) else total
    sc["dur"] = round(nxt - sc["start"], 3)
inputs = []; filt = []
for k, (a, b, at) in enumerate(parts):
    filt.append(f"[0]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={int(at * 1000)}:all=1[p{k}]")
filt.append("".join(f"[p{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={total},loudnorm=I=-14:TP=-1.5:LRA=11[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "44100", "-b:a", "192k", f"{out}/vo.mp3"], check=True)
json.dump({"total": total, "scenes": scenes, "words": wout}, open(f"{out}/edl.json", "w"), ensure_ascii=False, indent=1)
print("total", total)
for sc in scenes:
    ws = [w for w in wout if w["scene"] == sc["id"]]
    print(sc["id"], sc["start"], sc["dur"], " ".join(f"{w['w']}@{w['s'] - sc['start']:.2f}" for w in ws))
