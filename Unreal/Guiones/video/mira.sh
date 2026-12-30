#!/bin/bash
# mira.sh toma:seg ...: hoja de cuadros ya montados
F=/c/ffmpeg/ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build/bin/ffmpeg; cd "$(dirname "$0")"; rm -f g_*.png; i=0; for z in "$@"; do k=${z%:*}; $F -v error -y -ss ${z#*:} -i montado/$k.mp4 -frames:v 1 g_$(printf %02d $((i+1))).png 2>/dev/null && i=$((i+1)); done; $F -v error -y -i g_%02d.png -vf "scale=800:-1,tile=3x$(((i+2)/3))" -frames:v 1 hoja.png; rm -f g_*.png; echo $i
