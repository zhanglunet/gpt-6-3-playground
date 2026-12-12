"""Check the static build, optionally comparing it with a public Pages URL."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor

root = Path(__file__).parent / "public"
examples, references = json.loads((root / "data.json").read_text(encoding="utf8"))
records = examples + references
assert len({item["id"] for item in records}) == len(records)
for item in records:
    assert item["url"].startswith("https://") and item["t"]
    if item["img"].endswith(".webp"):
        assert (root / item["img"]).exists()
    if item.get("video"):
        source = item["video"]
        if source.startswith("media/"):
            path = root / source
            assert path.is_file() and path.stat().st_size < 25 * 1024**2, source
            with path.open("rb") as movie:
                assert movie.read(8)[4:] == b"ftyp", source
        else:
            assert source.startswith("https://"), source
    if item.get("cover"):
        assert item["cover"].startswith("https://"), item["id"]
print(sum(bool(item.get("video")) for item in examples), "video entries")
for name in ["app.js","style.css","index.html","mark.svg","tennis.svg","bath.svg","ocean.svg","car.svg"] + [f"v{i}.svg" for i in range(10)]:
    assert (root / name).is_file(), name
print(f"{len(examples)} examples, {len(references)} references")
assets = []
for path in root.rglob("*"):
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink in public directory: {path}")
    if path.is_file():
        assets.append(path.relative_to(root).as_posix())

if len(sys.argv) == 2:
    origin = sys.argv[1].rstrip("/")

    def verify(relative):
        # Pages canonicalizes /index.html to / and /path/page.html to /path/page.
        public_path = relative
        if relative == "index.html" or relative.endswith("/index.html"):
            public_path = relative.removesuffix("index.html")
        elif relative.endswith(".html"):
            public_path = relative.removesuffix(".html")
        url = origin + "/" + quote(public_path)
        request = Request(url, headers={
            "User-Agent": "AstraAtlasVerifier/1.0 (https://github.com/zhanglunet/gpt-6-3-playground)"
        })
        with urlopen(request, timeout=20) as response:
            assert response.status == 200 and response.url == url, url
            expected = hashlib.sha256((root / relative).read_bytes()).digest()
            assert hashlib.sha256(response.read()).digest() == expected, url
        return relative

    with ThreadPoolExecutor(4) as workers:
        print(len(list(workers.map(verify, assets))), "public assets verified")
