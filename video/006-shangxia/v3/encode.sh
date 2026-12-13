#!/bin/bash
# The master contains no text. Each header in the square comparison has its own row.
set -euo pipefail
cd "$(dirname "$0")"
dirs=work/frames
for i in $(seq 1 240); do test -s "$(printf '%s/%04d.png' "$dirs" "$i")"; done
python score.py
python tools/presentation.py labels contact
for pair in score ambience; do
    ffmpeg -nostdin -y -v error -i "work/$pair.wav" -compression_level 8 "release/$pair.flac"
done
common=(-c:v libx264 -threads 4 -preset slow -crf 14 -maxrate 48M -bufsize 64M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -ar 48000 -movflags +faststart -t 10)
ffmpeg -nostdin -v error -y -framerate 24 -start_number 1 -i "$dirs/%04d.png" -i work/score.wav \
 -vf 'scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p' \
 -map 0:v -map 1:a "${common[@]}" -metadata title='圆明园 · 上下天光｜第三版' release/lake.mp4
ffmpeg -nostdin -v error -y -i ../v2/release/lake.mp4 -i release/lake.mp4 \
 -loop 1 -framerate 24 -i work/title02.png -loop 1 -framerate 24 -i work/title03.png \
 -filter_complex_threads 3 -filter_complex '[2:v]scale=out_color_matrix=bt709,format=yuv420p,setsar=1[top];[3:v]scale=out_color_matrix=bt709,format=yuv420p,setsar=1[mid];[0:v]setsar=1[v2];[1:v]scale=1280:544:flags=lanczos,setsar=1[v3];[top][v2][mid][v3]vstack=inputs=4:shortest=1[board]' \
 -map '[board]' -map 1:a "${common[@]}" -c:a copy -metadata title='上下天光｜二、三版同步对照' release/compare.mp4
ffmpeg -nostdin -v error -y -i release/lake.mp4 -vf "select='eq(n,0)+eq(n,48)+eq(n,96)+eq(n,144)+eq(n,192)+eq(n,239)',scale=960:408,tile=2x3" -frames:v 1 -q:v 2 release/preview.jpg
