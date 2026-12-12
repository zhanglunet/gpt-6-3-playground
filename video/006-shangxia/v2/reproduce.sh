#!/bin/bash
# Run within a fresh checkout. Replaces previously generated files in v2.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p release frames
blender -b -t 4 --python-exit-code 1 -P build.py
blender -b lake.blend -t 4 --python-exit-code 1 -P camera.py
blender -b lake.blend -t 4 --python-exit-code 1 -P match.py
bash still.sh
convert release/plate.png -resize 1280 -quality 94 release/cover.jpg
python3 compare.py
blender -b lake.blend -t 4 -a >render.log 2>&1
bash encode.sh
python3 check.py render.log
