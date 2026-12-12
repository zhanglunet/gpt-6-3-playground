#!/bin/bash
# Rebuild a test preset in a disposable directory within work/.
set -euo pipefail
cd "$(dirname "$0")/.."
case ${1:-} in
    1) variant=1; export BARE=1; frames=1,240; width=960; height=408; samples=5;;
    2) variant=1; frames=1,120,240; width=1100; height=468; samples=6;;
    3) variant=2; frames=1,120,240; width=1280; height=544; samples=9;;
    4) variant=3; frames=1,240; width=1440; height=612; samples=12;;
    5) exec python tools/scout.py;;
    6) variant=4; frames=1,49,96,97,146,192,193,240,288; width=900; height=382; samples=5;;
    7) exec python render.py 97,146,192,96,288,240,193 --size 960 408 --samples 5 --out work/close-check --project close.blend;;
    *) echo 'Choose a test number from 1 to 7.' >&2; exit 2;;
esac
root=$PWD
mkdir -p work
target=$(mktemp -d "$root/work/replay-$1-XXXXXX")
mkdir "$target/src"
cp ./*.py "$target/src/"
ln -s "$root/assets" "$target/src/assets"
ln -s "$root/../v2" "$target/v2"
cd "$target/src"
patch -p1 --batch <"$root/tests/phase-$variant.patch"
if [ "$variant" = 4 ]; then
    mkdir release
    ln -s "$root/lake.blend" lake.blend
    python extension.py
    python render.py "$frames" --size "$width" "$height" --samples "$samples" --project close.blend
else
    python build.py
    python render.py "$frames" --size "$width" "$height" --samples "$samples"
fi
echo "Frames in $PWD/work/frames"
