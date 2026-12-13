"""Browser acceptance test against a local Wrangler server or the published site."""

import argparse
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def check(browser, url, mobile):
    width, height = (375, 667) if mobile else (1366, 768)
    page = browser.new_page(
        viewport={"width": width, "height": height},
        is_mobile=mobile,
        has_touch=mobile,
        locale="zh-CN",
    )
    page.set_default_timeout(30_000)
    # Do not request third-party thumbnails or embeds during a playback test.
    origin = urlsplit(url).netloc
    page.route(
        "**/*",
        lambda route: route.continue_()
        if urlsplit(route.request.url).netloc == origin
        else route.abort(),
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_selector('#items article[data-id="p6"]')
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    links = page.locator(".project-links a")
    assert links.count() == 3
    assert links.evaluate_all(
        """links => links.every(link => {
          const rect = link.getBoundingClientRect();
          return rect.width > 0 && rect.height > 0 && rect.left >= 0 &&
                 rect.right <= innerWidth && rect.top >= 0 && rect.bottom <= innerHeight &&
                 link.contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2));
        })"""
    )
    repo = "https://github.com/zhanglunet/gpt-6-3-playground"
    version = page.locator(".project-links .release strong").inner_text()
    assert version.startswith("v") and repo.removeprefix("https://") in links.nth(0).inner_text()
    assert links.nth(0).get_attribute("href") == repo
    assert links.nth(1).get_attribute("href") == f"{repo}/releases/tag/{version}"
    package = links.nth(2)
    filename = f"astra-atlas-{version}.zip"
    assert package.get_attribute("download") == filename
    href = package.get_attribute("href")
    assert href.startswith(repo + "/") and href.endswith("/" + filename)
    assert page.locator(".film video").count() == 2
    assert page.evaluate(
        """() => [...document.querySelectorAll('.film video')].every(
          v => v.paused && !v.error && v.getBoundingClientRect().bottom <= innerHeight)"""
    )

    def click(selector):
        target = page.locator(selector)
        if mobile:
            target.tap()
        else:
            target.press("Enter")

    def playing(selector, first_second):
        page.wait_for_function(
            """([selector, start]) => {
              const v = document.querySelector(selector);
              if (v?.error) throw Error(v.error.message);
              return v && !v.paused && v.readyState >= 2 && !v.seeking &&
                     v.currentTime > start + .05 && v.currentTime < start + 2;
            }""",
            arg=[selector, first_second],
        )
        assert page.evaluate(
            "[...document.querySelectorAll('video')].filter(v => !v.paused).length"
        ) == 1

    for film, dimensions in [("lake", [1280, 544]), ("compare", [960, 960])]:
        selector = f"#{film} video"
        video = page.locator(selector)
        click(f"#{film} .film-play")
        playing(selector, 0)
        assert video.evaluate(
            "v => v.playsInline && v.controls && !v.muted && v.seekable.length > 0"
        )
        assert video.evaluate(
            "v => [v.videoWidth, v.videoHeight, v.duration]"
        ) == dimensions + [10]
        rect = video.bounding_box()
        assert abs(rect["width"] / rect["height"] - dimensions[0] / dimensions[1]) < 0.02
        if mobile:
            assert rect["width"] > width * 0.8
        # Pause first so ordinary playback cannot accidentally pass the seek test.
        for second in (8, 2):
            video.evaluate("(v, t) => { v.pause(); v.currentTime = t; }", second)
            page.wait_for_function(
                """([selector, t]) => {
                  const v = document.querySelector(selector);
                  return v.paused && !v.seeking && Math.abs(v.currentTime - t) < .15
                         && v.readyState >= 2;
                }""",
                arg=[selector, second],
            )
        video.evaluate("v => { v.currentTime = v.duration - .55; return v.play(); }")
        page.wait_for_function("s => document.querySelector(s).ended", arg=selector)
        click(f"#{film} .film-play")
        playing(selector, 0)

    page.locator("#q").fill("上下天光")
    assert page.locator("#total").inner_text() == "2"
    click('[data-id="p6"] .name')
    playing("#movie", 0)
    click("#close")
    page.wait_for_function("() => !document.querySelector('#movie').hasAttribute('src')")
    assert not errors, errors
    page.close()
    print(f"{width}×{height} · {version} links, playback, switching, seeking, replay and catalogue OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--browser", choices=["chromium", "webkit"], default="chromium")
    parser.add_argument("--executable", help="Optional path to a local browser binary")
    args = parser.parse_args()
    with sync_playwright() as runtime:
        browser = getattr(runtime, args.browser).launch(
            headless=True, executable_path=args.executable
        )
        try:
            for mobile in (True, False):
                check(browser, args.url, mobile)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
