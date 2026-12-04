"""Run actual browser isolation and dashboard smoke tests against a fixed local fixture.
No URL input, no external targets, only two short-lived browser contexts.
Requires Python Playwright and installed Chromium or Google Chrome.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect
import os
import shutil
import json
import time

def wait_until(page, expression, timeout):
    deadline = time.monotonic() + timeout / 1000
    while time.monotonic() < deadline:
        if page.evaluate(expression):
            return
        page.wait_for_timeout(100)
    raise AssertionError(f'Condition timed out: {expression}; status={page.locator("#status").inner_text()}; error={page.locator("#error").inner_text()}')

ROOT = Path(__file__).resolve().parents[1] / "www"

def run():
    assert (ROOT / "demo.mp4").is_file(), "Generate original demo assets first"
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_port
    origin = f"http://127.0.0.1:{port}"
    report = []
    try:
        with sync_playwright() as p:
            chrome = os.environ.get("CHROMIUM_EXECUTABLE") or shutil.which("google-chrome") or shutil.which("chromium")
            browser = p.chromium.launch(headless=True, **({"executable_path": chrome} if chrome else {}))
            contexts = []
            def isolated():
                c = browser.new_context(service_workers="block", viewport={"width": 412, "height": 860})
                contexts.append(c)
                def guard(route):
                    u = urlsplit(route.request.url)
                    if u.scheme == "http" and u.hostname == "127.0.0.1" and u.port == port:
                        route.continue_()
                    else:
                        route.abort()
                c.route("**/*", guard)
                if hasattr(c, "route_web_socket"):
                    c.route_web_socket("**/*", lambda ws: ws.close())
                return c
            try:
                a = isolated()
                page = a.new_page()
                page.goto(origin + "/mock-reels.html")
                expect(page.locator("#views")).to_have_text("0")
                page.locator("#view").click()
                page.locator("#like").click()
                expect(page.locator("#views")).to_have_text("1")
                expect(page.locator("#likes")).to_have_text("1")
                page.locator("#next").click()
                expect(page.locator("#views")).to_have_text("0")
                page.locator("#prev").click()
                expect(page.locator("#views")).to_have_text("1")
                page.evaluate("localStorage.setItem('lab-fixture', 'a')")
                a.add_cookies([{"name": "labfixture", "value": "a", "url": origin}])
                b = isolated()
                other = b.new_page()
                other.goto(origin + "/mock-reels.html")
                assert other.evaluate("localStorage.getItem('lab-fixture')") is None
                assert not any(x["name"] == "labfixture" for x in b.cookies())
                expect(other.locator("#views")).to_have_text("0")
                report.append("Two isolated contexts: cookie, storage and mock counter isolation passed")
                a.close()
                contexts.remove(a)
                other.goto(origin + "/")
                expect(other.locator("#offlineMode")).to_have_attribute("aria-pressed", "true")
                other.locator("#demo").click()
                wait_until(other, "document.querySelector('#video').readyState >= 2", timeout=20000)
                other.locator("#play").click()
                wait_until(other, "document.querySelector('#video').currentTime > 0.1", timeout=15000)
                for n in (1000, 10000):
                    other.locator("#count").fill(str(n))
                    other.locator("#fit").click()
                    expect(other.locator("#configured")).to_have_text(str(n), timeout=15000)
                    expect(other.locator("#visible")).to_have_text(str(n), timeout=15000)
                other.locator("#pause").click()
                assert other.locator("#video").evaluate("(v) => v.paused")
                report.append("Original local video and 1,000/10,000 shared tiles passed")
                other.locator("#onlineMode").click()
                expect(other.locator("#onlineControls")).to_be_visible()
                other.locator("#url").fill("javascript:alert(1)")
                other.locator("#load").click()
                expect(other.locator("#error")).to_contain_text("valid HTTPS")
                other.locator("#previewMock").click()
                expect(other.locator("#playerMount iframe")).to_have_count(1)
                expect(other.locator("#socialPreview")).to_be_visible()
                expect(other.locator("#play")).to_be_disabled()
                other.locator("#endSession").click()
                expect(other.locator("#play")).to_be_enabled()
                expect(other.locator("#playerMount iframe")).to_have_count(0)
                expect(other.locator("#url")).to_have_value("")
                other.locator("#shareMock").click()
                wait_until(other, "mockWall && document.querySelector('#video').currentTime > 0.1", timeout=20000)
                expect(other.locator("#visible")).to_have_text("10000", timeout=15000)
                assert other.locator("#playerMount iframe").count() == 0
                assert other.evaluate("mockFrame.width === 360 && mockFrame.height === 640 && mockCtx.getImageData(10,10,1,1).data[3] === 255")
                other.locator("#pause").click()
                assert other.locator("#video").evaluate("(v) => v.paused")
                other.locator("#refreshMedia").click()
                wait_until(other, "document.querySelector('#video').readyState >= 2", timeout=20000)
                other.locator("#url").fill(origin + "/demo.mp4")
                other.locator("#load").click()
                wait_until(other, "!mockWall && document.querySelector('#video').currentTime > 0.1", timeout=20000)
                expect(other.locator("#visible")).to_have_text("10000", timeout=15000)
                other.locator("#endSession").click()
                assert other.locator("#video").evaluate("(v) => !v.hasAttribute('src') && v.paused")
                assert other.evaluate("playlist.every(p => !isOnlineEntry(p))")
                report.append("Shared first-party mock browser canvas, authorized localhost direct media, refresh and cleanup at 10,000 tiles passed")
                other.locator("#offlineMode").click()
                expect(other.locator("#onlineControls")).to_be_hidden()
                report.append("Mode switching, unsafe URL rejection, single local preview and session cleanup passed")
                other.goto(origin + "/browser-lab.html")
                other.locator("#n").fill("1000")
                other.locator("#load").click()
                other.locator("#play").click()
                expect(other.locator("#running")).to_have_text("1,000")
                other.locator("#n").fill("10000")
                other.locator("#load").click()
                other.locator("#play").click()
                expect(other.locator("#running")).to_have_text("10,000")
                report.append("Browser panel simulator: 1,000 and 10,000 local records passed")
            finally:
                for context in contexts:
                    context.close()
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print(json.dumps({"environment": "localhost Chromium headless, mobile viewport", "checks": report, "physical_android_tested": False}, indent=2))

if __name__ == "__main__":
    run()
