#!/bin/bash
set -eu
cd "$(dirname "$0")"
blender -b lake.blend -t 4 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=400; s.cycles.samples=12" -o //release/plate -f 1
mv release/plate0001.png release/plate.png
