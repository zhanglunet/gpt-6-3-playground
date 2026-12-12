#!/bin/bash
# Execute in a fresh copy. Generated files will be replaced.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p frames release
blender -b -t 4 --python-exit-code 1 -P build.py -a > render.log 2>&1
bash still.sh
convert release/plate.png -resize 1100 -quality 92 release/cover.jpg
blender -b lake.blend -t 4 --python-exit-code 1 -P overhead.py
python3 diagram.py
bash encode.sh
python3 check.py render.log
