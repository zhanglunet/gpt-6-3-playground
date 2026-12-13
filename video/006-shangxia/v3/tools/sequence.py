"""Give FFmpeg a single lossless PNG sequence. Never re-encode the ten-second MP4."""

from pathlib import Path
import os, tempfile

base = Path(__file__).resolve().parents[1]
work = base / "work"
dest = Path(tempfile.mkdtemp(prefix="join-", dir=work))
n = 0
for directory, count in [("frames", 240), ("close", 288)]:
    for f in range(1, count + 1):
        n += 1
        path = work / directory / f"{f:04d}.png"
        assert path.is_file() and path.stat().st_size > 0, path
        os.symlink(os.path.relpath(path, dest), dest / f"{n:04d}.png")
assert n == 528
print(dest)
