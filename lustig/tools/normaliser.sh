#!/bin/bash
# Normalisation pour YouTube : -14 LUFS intégrés, crête vraie -1,5 dBTP avant encodage (marge pour le dépassement AAC), en deux passes (mesure puis correction linéaire).
set -e
IN="$1"; OUT="$2"; CIBLE_I=-14; CIBLE_TP=-1.5; CIBLE_LRA=11
M=$(ffmpeg -hide_banner -nostats -i "$IN" -af loudnorm=I=$CIBLE_I:TP=$CIBLE_TP:LRA=$CIBLE_LRA:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get(){ echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$IN" -af "loudnorm=I=$CIBLE_I:TP=$CIBLE_TP:LRA=$CIBLE_LRA:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=48000" -c:a pcm_s24le "$OUT"
echo "Mesure avant : I=$(get input_i) LUFS, TP=$(get input_tp) dBTP, LRA=$(get input_lra) LU"
