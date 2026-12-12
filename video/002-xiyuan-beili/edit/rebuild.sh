#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python edit/music.py
python edit/film.py
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration edit/build/xiyuan.mp4
for name in track.wav xiyuan.mp4; do
    if cmp -s "release/$name" "edit/build/$name"; then
        echo "$name 与归档版逐字节一致"
    else
        echo "$name 与归档版有差异，请核对字体、依赖版本及编码环境" >&2
        exit 1
    fi
done
