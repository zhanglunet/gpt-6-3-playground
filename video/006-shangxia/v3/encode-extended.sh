#!/bin/bash
# The 22-second film uses each original Cycles frame once, including the opening shot.
set -euo pipefail
cd "$(dirname "$0")"
cut=$(python tools/sequence.py)
python score.py --director
for pair in score ambience; do
    ffmpeg -nostdin -y -v error -i "work/director-$pair.wav" -compression_level 8 "release/director-$pair.flac"
done
ffmpeg -nostdin -v error -y -framerate 24 -start_number 1 -i "$cut/%04d.png" -i work/director-score.wav \
 -vf 'scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p' -map 0:v -map 1:a \
 -c:v libx264 -threads 4 -preset slow -crf 15 -maxrate 31M -bufsize 40M -pix_fmt yuv420p \
 -force_key_frames '0,10,14,18' -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
 -c:a aac -b:a 224k -ar 48000 -movflags +faststart -t 22 \
 -metadata title='圆明园 · 上下天光｜第三版 · 四个镜头' release/director.mp4
ffmpeg -nostdin -v error -y -i release/director.mp4 \
 -vf "select='eq(n,0)+eq(n,225)+eq(n,240)+eq(n,328)+eq(n,336)+eq(n,425)+eq(n,432)+eq(n,527)',scale=960:408,tile=2x4" \
 -frames:v 1 -q:v 2 release/director-preview.jpg
python tools/presentation.py director
