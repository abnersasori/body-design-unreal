#!/bin/bash
# une.sh: junta las tomas montadas y nivela la voz a -16 LUFS
F=/c/ffmpeg/ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build/bin/ffmpeg; cd "$(dirname "$0")"; O="@USER_HOME@/Videos/claude/infarto"; mkdir -p "$O"
python -c "from voces import V; print('\n'.join(f\"file 'montado/{k}.mp4'\" for k, _ in V))" | tr -d '\r' > lista.txt
$F -v error -y -f concat -safe 0 -i lista.txt -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O/Un infarto, paso a paso.mp4"
$F -hide_banner -i "$O/Un infarto, paso a paso.mp4" -af ebur128 -f null - 2>&1 | grep -E "Duration|Video:|I:  |Error" | tail -4; ls -la "$O"
