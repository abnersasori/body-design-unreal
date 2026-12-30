#!/bin/bash
# ojo.sh carpeta segundo tomas...: hoja de cuadros sin montar
F=/c/ffmpeg/ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build/bin/ffmpeg; cd "$(dirname "$0")"; d=$1; s=$2; shift 2; i=0; for k in "$@"; do i=$((i+1)); $F -v error -y -ss $s -i $d/$k.mp4 -frames:v 1 f_$(printf %02d $i).png; done; $F -v error -y -i f_%02d.png -vf "scale=600:-1,tile=4x$(((i+3)/4))" -frames:v 1 hoja.png; rm f_*.png
