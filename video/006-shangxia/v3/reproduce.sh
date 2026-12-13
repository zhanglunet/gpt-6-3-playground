#!/bin/bash
# Run this in a fresh checkout of the full repository; generated files are replaced.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p release work
python tools/verify_assets.py
python build.py
python tools/inspect_scene.py
python render.py 1,120,240 > work/master-key.log 2>&1
python render.py 1 --still --size 3840 1632 --samples 36 --out work/plate >work/plate.log 2>&1
python render.py 1 --still --match --size 1920 1080 --samples 32 --out work/matched >work/matched.log 2>&1
python tools/presentation.py
python tools/stills.py
python tools/check_viewer.py
python render.py 2-119,121-239 >work/animation.log 2>&1
bash encode.sh
python check.py
python tools/mobile.py lake compare
