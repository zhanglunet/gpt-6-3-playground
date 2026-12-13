"""Make a local, byte-preserving backup of Cycles output after verifying each PNG.
Only the smaller render manifests belong in the Git checkout.
"""

import argparse, csv, hashlib, os
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("output", type=Path)
p.add_argument(
    "--extra", action="store_true", help="Archive the 288 additional frames."
)
args = p.parse_args()
which = "close" if args.extra else "frames"
folder = root / "work" / which
name = "close-render.csv" if args.extra else "render.csv"
rows = list(csv.DictReader((root / "release" / name).open()))
count = 288 if args.extra else 240
assert len(rows) == count
dest = args.output.resolve()
assert not dest.is_relative_to(root) and dest.suffix == ".zip"
dest.parent.mkdir(parents=True, exist_ok=True)
temp = dest.with_suffix(".temp")


def items():
    for n, r in enumerate(rows, 1):
        assert int(r["frame"]) == n
        filename = f"{n:04d}.png"
        yield filename, r["sha256"]


with ZipFile(temp, "w", compression=ZIP_STORED, allowZip64=True) as z:
    for filename, sha in items():
        data = (folder / filename).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha
        z.writestr(f"{which}/{filename}", data)
    z.write(folder / "times.csv", which + "/times.csv")
    z.write(root / "release" / name, name)
    z.writestr(
        "SHA256SUMS",
        "".join(f"{sha}  {which}/{filename}\n" for filename, sha in items()),
    )
    note = (
        "补拍 288 帧，依次为水亭、长亭和石阶。每个镜头 96 帧。加长版使用时接在第 240 帧后。"
        if args.extra
        else "主镜头 240 帧。按文件名从 0001 到 0240 排列，加长版与 10 秒版共用。"
    )
    z.writestr(
        "使用说明.md",
        f"# 上下天光 · 第三版\n\n{note}\n\n1920 × 816，24 帧每秒，RGB PNG。将 {which} 目录放回 v3/work 下，可以用仓库里的脚本重新编码。解压后运行 sha256sum -c SHA256SUMS 可逐帧验证。\n\n[来源、记录与许可](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia/v3)\n",
    )
with ZipFile(temp) as z:
    assert len(z.namelist()) == count + 4
    for filename, sha in items():
        assert hashlib.sha256(z.read(f"{which}/{filename}")).hexdigest() == sha
os.replace(temp, dest)
print(dest, count, "verified frames", dest.stat().st_size, "bytes")
