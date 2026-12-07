#!/bin/bash
# Assemble les plans rendus (ordre de la chronologie) et la piste son normalisée -> MP4 H.264 + AAC pour YouTube.
set -e
cd "$(dirname "$0")/.."
python3 -c "
import sys; sys.path.insert(0,'tools')
from chronologie import PLANS
open('render/liste_plans.txt','w').write(''.join(f\"file 'shots/{p[0]}.mov'\n\" for p in PLANS))"
ffmpeg -v error -y -f concat -safe 0 -i render/liste_plans.txt -i audio/gen/mix_final_youtube.wav \
  -map 0:v -map 1:a -vf "fade=t=out:st=19.4:d=0.6" \
  -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -r 30 -g 15 -bf 2 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$1"
