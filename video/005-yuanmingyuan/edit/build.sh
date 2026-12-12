#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
python3 edit/music.py
python3 edit/film.py
ffmpeg -v error -i release/garden.mp4 -vf "select='eq(n,60)+eq(n,180)+eq(n,320)+eq(n,480)+eq(n,640)+eq(n,780)+eq(n,900)+eq(n,1050)+eq(n,1180)+eq(n,1320)+eq(n,1470)+eq(n,1600)+eq(n,1776)+eq(n,1944)+eq(n,2100)+eq(n,2256)',scale=384:216,tile=4x4" -frames:v 1 -q:v 2 -y release/preview.jpg
