#!/usr/bin/env bash
# Usage: tools/render.sh <clip_id>   (run from "Klinik Bisnes"; needs KELAS_VIDEO and KELAS_WORDS)
set -euo pipefail
id="$1"
python3 tools/shorts.py "$id"
cd "videos/$id"
node /root/.claude/skills/hyperframes/scripts/plugin-cli.mjs render -o "../../Edited/$id.raw.mp4" >/dev/null 2>&1
cd ../../Edited
ffmpeg -v error -y -i "$id.raw.mp4" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$id.mp4"
rm -f "$id.raw.mp4"
echo "$id $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$id.mp4")s"
