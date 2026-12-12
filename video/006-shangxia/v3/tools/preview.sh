#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
for i in $(seq 1 120); do test -s "$(printf 'work/frames/%04d.png' "$i")"; done
nice -n 5 ffmpeg -v error -y -nostdin -framerate 24 -start_number 1 -i 'work/frames/%04d.png' -i release/score.flac \
 -vf 'scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p' -af 'afade=t=out:st=4.54:d=0.46' \
 -map 0:v -map 1:a -t 5 -c:v libx264 -threads 2 -preset medium -crf 16 -maxrate 28M -bufsize 32M -pix_fmt yuv420p \
 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -ar 48000 -movflags +faststart \
 -metadata title="圆明园 · 上下天光｜第三版 5 秒试映" work/first-5s.mp4
python - <<'PY'
from check import root, frames, release, Image, np, probe, plane, summary, compare_pixels, sound
file=root/'work/first-5s.mp4'
print('media',probe(file,(1920,816),120))
x=plane(file,240,102)
print(summary(x,[0]))
orig=np.asarray([np.asarray(Image.open(frames/f"{i:04d}.png").convert('L').resize((240,102),Image.Resampling.BOX),dtype='f') for i in range(1,121)])
print(compare_pixels(x,orig))
mix=sound(file); score=sound(release/'score.flac')
n=48000*4
assert len(mix)>=48000*5 and np.abs(mix).max()<1 and np.corrcoef(mix[:n].ravel(),score[:n].ravel())[0,1]>.97
print('5s, 120 frames, audio OK')
PY
cp work/first-5s.mp4 tests/first-5s.mp4
