"""Check that the offline HTML contains three valid local images and no network references.
Use --playwright for a synthetic desktop and mobile regression test in a disposable
headless browser process. No login, browser profile or network is used.
"""

import base64, io, re, sys
from pathlib import Path
from PIL import Image

base = Path(__file__).resolve().parents[1]
path = base / "release/compare.html"
source = path.read_text()
assert "https://" not in source and "http://" not in source
assert not re.search("@(ONE|TWO|THREE)@", source)
images = re.findall("data:image/jpeg;base64,([A-Za-z0-9+/=]+)", source)
assert len(set(images)) == 3
for pic in images:
    with Image.open(io.BytesIO(base64.b64decode(pic, validate=True))) as im:
        assert im.size == (1920, 1080)
        im.verify()
print("Three valid single-file JPEG images at matched resolution.")
if "--playwright" in sys.argv:
    from playwright.sync_api import sync_playwright
    import shutil

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("chromium"), headless=True
        )
        for width, height in [(1280, 960), (375, 810), (320, 750)]:
            page = browser.new_page(
                viewport={"width": width, "height": height}, offline=True
            )
            errs = []
            page.on("pageerror", lambda err: errs.append(str(err)))
            page.set_content(source, wait_until="load")
            page.wait_for_function(
                "document.getElementById('left').naturalWidth===1920"
            )
            assert page.evaluate("document.documentElement.scrollWidth") <= width
            for pair in ["23", "12", "13"]:
                page.click('[data-pair="' + pair + '"]')
                assert (
                    page.locator('[data-pair="' + pair + '"]').get_attribute(
                        "aria-pressed"
                    )
                    == "true"
                )
                assert (
                    page.locator("#lt").inner_text()
                    == "第" + "一二三"[int(pair[0]) - 1] + "版"
                )
                assert (
                    page.locator("#rt").inner_text()
                    == "第" + "一二三"[int(pair[1]) - 1] + "版"
                )
            for v in [1, 2, 3, 4, 0]:
                page.locator('[data-region="' + str(v) + '"]').click()
                assert page.locator("#focus").inner_text()
                assert page.locator("#details").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth") <= width
            # Simulate pointer use along the transparent native range control.
            drag = page.locator("#drag")
            drag.scroll_into_view_if_needed()
            bounds = drag.bounding_box()
            start_x = bounds["x"] + bounds["width"] / 2
            y = bounds["y"] + bounds["height"] / 2
            page.mouse.move(start_x, y)
            page.mouse.down()
            page.mouse.move(start_x + bounds["width"] * 0.25, y, steps=6)
            page.mouse.up()
            assert 72 <= float(drag.input_value()) <= 80
            assert page.locator("#view").evaluate(
                "(n)=>parseFloat(n.style.getPropertyValue('--cut'))"
            ) == float(drag.input_value())
            for cut in [0, 100, 50]:
                page.locator('[data-cut="' + str(cut) + '"]').click()
                assert page.locator("#drag").input_value() == str(cut)
                assert page.locator("#lt").is_visible() == (cut != 0)
                assert page.locator("#rt").is_visible() == (cut != 100)
            page.locator("#drag").focus()
            page.keyboard.press("ArrowRight")
            assert page.locator("#drag").input_value() == "51"
            page.locator('[data-cut="50"]').click()
            page.screenshot(
                path=str(base / "work" / f"viewer-{width}.png"), full_page=True
            )
            assert not errs, errs
            print("Viewer passed", width)
            page.close()
        browser.close()
