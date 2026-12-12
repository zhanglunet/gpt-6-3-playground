"""Verify embedded assets by name and hash. No internet is needed to rebuild."""

import json, hashlib, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
assets = json.loads((root / "assets/catalog.json").read_text())
for entry in assets:
    f = root / entry["file"]
    assert (
        f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == entry["sha256"]
    ), f
print(len(assets), "CC0 files matched.")
