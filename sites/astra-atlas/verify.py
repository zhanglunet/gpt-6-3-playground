"""Check the static build, optionally comparing it with a public Pages URL."""
import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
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
# Keep the two paths to a film (the featured player and its searchable record) in sync.
class FeaturedFilms(HTMLParser):
    def __init__(self):
        super().__init__()
        self.players = []
        self.buttons = []
        self.includes = set()

    def handle_starttag(self, tag, attrs):
        item = dict(attrs)
        if tag == "video":
            self.players.append(item)
        elif tag == "button" and "film-play" in item.get("class", "").split():
            self.buttons.append(item)
        elif tag == "script":
            self.includes.add(item.get("src"))
        elif tag == "link" and item.get("rel") == "stylesheet":
            self.includes.add(item.get("href"))


home = FeaturedFilms()
home.feed((root / "index.html").read_text(encoding="utf-8"))
home.close()
assert {"app.js", "style.css", "screening.js", "screening.css", "project-links.css"} <= home.includes
for name in home.includes:
    assert (root / name).is_file(), name
assert len(home.players) == len(home.buttons) > 0
durations = {"media/shangxia-lake.mp4": 10, "media/shangxia-compare.mp4": 10}
assert [v["src"] for v in home.players] == list(durations)
sizes = json.loads((root.parent / "lib/movie-sizes.json").read_text())
assert sizes == {"/" + name: (root / name).stat().st_size for name in durations}
for name in durations:
    assert (root.parent / "functions" / (name + ".js")).is_file()
for video, button in zip(home.players, home.buttons):
    assert {"controls", "playsinline"} <= video.keys() and "autoplay" not in video
    assert video["preload"] == "none" and video["aria-label"]
    film, = [e for e in examples if e.get("video") == video["src"]]
    assert film["img"] == video["poster"] and (root / video["poster"]).is_file()
    assert film["seconds"] == durations[video["src"]]
    assert str(film["seconds"]) in button["aria-label"]
    assert film["s"] == "本站实验" and film["links"][0][1].endswith(".mp4")
print("Featured films:", ", ".join(durations))
for name in ["index.html","mark.svg","tennis.svg","bath.svg","ocean.svg","car.svg"] + [f"v{i}.svg" for i in range(10)]:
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

    identity = {"User-Agent": "AstraAtlasVerifier/1.0 (https://github.com/zhanglunet/gpt-6-3-playground)"}

    def verify(relative):
        # Pages canonicalizes /index.html to / and /path/page.html to /path/page.
        public_path = relative
        if relative == "index.html" or relative.endswith("/index.html"):
            public_path = relative.removesuffix("index.html")
        elif relative.endswith(".html"):
            public_path = relative.removesuffix(".html")
        url = origin + "/" + quote(public_path)
        request = Request(url, headers=identity)
        with urlopen(request, timeout=20) as response:
            assert response.status == 200 and response.url == url, url
            expected = hashlib.sha256((root / relative).read_bytes()).digest()
            assert hashlib.sha256(response.read()).digest() == expected, url
        return relative

    with ThreadPoolExecutor(4) as workers:
        print(len(list(workers.map(verify, assets))), "public assets verified")

    # A normal 200 for the entire file can look correct but fail on WebKit.
    for name in durations:
        url = origin + "/" + name
        raw = (root / name).read_bytes()
        size = len(raw)
        for start, end in [(0, 1), (size // 2, size // 2 + 511), (size - 32, size - 1)]:
            request = Request(url, headers={**identity, "Range": f"bytes={start}-{end}"})
            with urlopen(request, timeout=30) as response:
                assert response.status == 206, (url, response.status)
                assert response.headers["Content-Range"] == f"bytes {start}-{end}/{size}", url
                assert int(response.headers["Content-Length"]) == end - start + 1, url
                assert response.read() == raw[start:end + 1], url
        try:
            with urlopen(Request(url, headers={**identity, "Range": f"bytes={size}-"}), timeout=30):
                raise AssertionError(f"Range beyond EOF was accepted for {url}")
        except HTTPError as error:
            assert error.code == 416 and error.headers["Content-Range"] == f"bytes */{size}", url
        print(name, "byte ranges verified")
