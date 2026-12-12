"""Check the static build, optionally comparing it with a public Pages URL."""
import hashlib
import json
import sys
from pathlib import Path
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
for name in ["app.js","style.css","index.html","mark.svg","tennis.svg","bath.svg","ocean.svg","car.svg"] + [f"v{i}.svg" for i in range(10)]:
    assert (root / name).is_file(), name
print(f"{len(examples)} examples, {len(references)} references")
if len(sys.argv) == 2:
    origin = sys.argv[1].rstrip("/")
    def verify(path):
        url = origin + "/" + ("" if path.name == "index.html" else path.name)
        with urlopen(Request(url, headers={"User-Agent": "AstraAtlasVerifier/1.0 (https://github.com/zhanglunet/gpt-6-3-playground)"}), timeout=20) as response:
            assert response.status == 200 and response.url == url, url
            assert hashlib.sha256(path.read_bytes()).digest() == hashlib.sha256(response.read()).digest(), url
        return path.name
    with ThreadPoolExecutor(4) as workers:
        print(len(list(workers.map(verify, root.glob("*")))), "public assets verified")
