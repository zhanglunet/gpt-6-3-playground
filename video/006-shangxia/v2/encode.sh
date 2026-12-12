#!/bin/bash
set -eu
cd "$(dirname "$0")"
for f in $(seq 1 240); do test -s "$(printf 'frames/%04d.png' "$f")"; done
python3 ../sound.py
ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i frames/%04d.png -i score.wav -vf 'hqdn3d=2.2:1.8:3.5:2.8,scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 15 -threads 4 -c:a aac -b:a 192k -movflags +faststart -t 10 release/lake.mp4
ffmpeg -loglevel error -y -i release/lake.mp4 -vf "select='eq(n,0)+eq(n,48)+eq(n,96)+eq(n,144)+eq(n,192)+eq(n,239)',scale=640:272,tile=2x3" -frames:v 1 -q:v 2 release/preview.jpg
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels -of json release/lake.mp4 > release/probe.json
