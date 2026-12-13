#!/bin/bash
# The master PNG sequence from reproduce.sh must already exist.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p release work
python extension.py
python tools/inspect_extension.py
python tools/overhead.py >work/top.log 2>&1
python tools/tracks.py
python render.py 1-288 --project close.blend --out work/close >work/close.log 2>&1
bash encode-extended.sh
python check.py --extended
python tools/mobile.py director
