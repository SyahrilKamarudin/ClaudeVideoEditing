#!/usr/bin/env bash
# Render every clip in tools/clips.json (run from "Klinik Bisnes")
cd "$(dirname "$0")/.."
for id in $(python3 -c "import json;print(' '.join(c['id'] for c in json.load(open('tools/clips.json'))))"); do
  if [ -f "Edited/$id.mp4" ] && [ -z "${FORCE:-}" ]; then echo "skip $id"; continue; fi
  tools/render.sh "$id" || echo "FAILED $id"
done
