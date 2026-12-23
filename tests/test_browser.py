"""Plays the real page in a headless browser. Needs network access, because Pyodide comes from its CDN."""

import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from game import checker

# The browser group is optional, and plain "pytest" leaves these tests out
sync_api = pytest.importorskip("playwright.sync_api")
expect, sync_playwright = sync_api.expect, sync_api.sync_playwright
pytestmark = pytest.mark.browser

GAME = Path(__file__).resolve().parents[1] / "game"
LOAD_MS = 90_000
VIEWPORTS = {"desktop": {"width": 1280, "height": 900}, "phone": {"width": 375, "height": 740}}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


@pytest.fixture(scope="module")
def url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(GAME)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        # BROWSER_CHANNEL=msedge uses an installed Edge instead of Playwright's Chromium
        browser = playwright.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL"))
        yield browser
        browser.close()


def answer(page, source):
    page.locator("#code").fill(source)
    page.locator("#code").press("Control+Enter")


@pytest.mark.parametrize("viewport", VIEWPORTS.values(), ids=VIEWPORTS.keys())
def test_play(browser, url, viewport):
    page = browser.new_page(viewport=viewport)
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: message.type == "error" and errors.append(message.text))
    page.goto(url)
    expect(page.locator("#run")).to_be_enabled(timeout=LOAD_MS)
    output = page.locator("#output")

    answer(page, "[fruit for fruit in fruits]")
    expect(output).to_contain_text("Correct: +10 points")
    expect(page.locator("#score")).to_have_text("10")
    expect(page.locator("#worth")).to_have_text("solved · 10 pts")

    page.locator("#next").click()
    answer(page, "[fruit for fruit in fruits if 'z' in fruit]")
    expect(output).to_contain_text("Not the expected output")
    expect(output).to_contain_text("You got")

    answer(page, "[1 for _ in iter(int, 1) if False]")
    expect(output).to_contain_text("it took too long", timeout=20_000)
    expect(page.locator("#run")).to_be_enabled(timeout=LOAD_MS)

    page.reload()
    expect(page.locator("#score")).to_have_text("10")
    expect(page.locator("#title")).to_have_text(checker.find("fruits-with-a")["title"])
    expect(page.locator("#code")).to_have_value("[1 for _ in iter(int, 1) if False]")

    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert errors == []
    page.close()


def test_finish_and_reset(browser, url):
    page = browser.new_page()
    page.goto(url)
    expect(page.locator("#run")).to_be_enabled(timeout=LOAD_MS)
    for challenge in checker.load()["challenges"]:
        answer(page, challenge["solution"])
        expect(page.locator("#output")).to_contain_text("Correct")
        page.locator("#next").click()
    expect(page.locator("#finish-title")).to_be_visible()
    expect(page.locator("#final-solved")).to_have_text("20/20")

    page.locator("#again").click()
    expect(page.locator("#score")).to_have_text("0")
    page.close()


def test_blocked_storage(browser, url):
    page = browser.new_page()
    page.add_init_script(
        "Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked') } })"
    )
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    expect(page.locator("#run")).to_be_enabled(timeout=LOAD_MS)
    answer(page, "[fruit for fruit in fruits]")
    expect(page.locator("#score")).to_have_text("10")
    expect(page.locator("#storage-note")).to_be_visible()
    assert errors == []
    page.close()


def test_python_cannot_be_downloaded(browser, url):
    context = browser.new_context()
    context.route("https://cdn.jsdelivr.net/**", lambda route: route.abort())
    page = context.new_page()
    page.goto(url)
    expect(page.locator("#engine-text")).to_contain_text("Python did not load", timeout=LOAD_MS)
    expect(page.locator("#retry")).to_be_visible()
    expect(page.locator("#run")).to_be_disabled()

    context.unroute("https://cdn.jsdelivr.net/**")
    page.locator("#retry").click()
    expect(page.locator("#run")).to_be_enabled(timeout=LOAD_MS)
    context.close()
