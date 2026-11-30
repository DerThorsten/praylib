"""Load every entry of a page written by praylib.deploy in headless chromium, let it
run a moment, fail on errors. Screenshots go next to the page (<entry>.png in
--screenshots).

    pixi run -e web-test web-test
    python scripts/test_page.py build/pages --screenshots build/screenshots
"""

import argparse
import functools
import http.server
import json
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

READY = "praylib running:"  # main.js logs it when the entry runs


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    handler = functools.partial(QuietHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}/"


def run_entry(page, url, timeout, screenshot=None):
    """open `url`, wait until the entry runs, drag the mouse over the canvas, run a
    moment more: the problems"""
    problems, ready = [], []

    def on_console(message):
        if message.type == "error":
            problems.append(f"console error: {message.text}")
        # raylib's log: a missing file, a shader that does not compile / link, ...
        if message.text.startswith("WARNING:") and "Failed" in message.text:
            problems.append(f"raylib: {message.text}")
        if message.text.startswith(READY):
            ready.append(True)

    page.on("console", on_console)
    page.on("pageerror", lambda error: problems.append(f"page error: {error}"))
    start = time.perf_counter()
    page.goto(url)
    while not ready and not problems and time.perf_counter() - start < timeout:
        page.wait_for_timeout(200)
    if ready:
        # a mouse drag over the canvas (input reaches raylib), then some frames:
        # errors in the frame callback show up
        box = page.locator("#canvas").bounding_box()
        x, y = box["x"] + box["width"] * 0.2, box["y"] + box["height"] * 0.5
        page.mouse.move(x, y)
        page.mouse.down()
        for i in range(30):
            page.mouse.move(x + i * box["width"] * 0.02, y + 40 * (-1) ** i, steps=2)
            page.wait_for_timeout(10)
        if screenshot:  # while dragging (a trail fades quickly)
            page.screenshot(path=str(screenshot))
        page.mouse.up()
        page.wait_for_timeout(1000)
    elif not problems:
        problems.append(f"not running after {timeout:.0f} s, status: {page.inner_text('#status')!r}")
    page.remove_listener("console", on_console)
    return time.perf_counter() - start, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("page", type=Path, help="the page directory")
    parser.add_argument("--screenshots", type=Path, help="directory for a screenshot per entry")
    parser.add_argument("--timeout", type=float, default=120.0, help="seconds per entry")
    parser.add_argument("--only", nargs="*", help="test only these entries (file names)")
    args = parser.parse_args()

    entries = json.loads((args.page / "config.json").read_text())["entries"]
    if args.only:
        entries = [e for e in entries if e in args.only or e.removesuffix(".py") in args.only]
    base = serve(args.page)
    failed = False
    with sync_playwright() as p:
        # webgl without a gpu: swiftshader
        browser = p.chromium.launch(args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
        page = browser.new_context().new_page()
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=True)
        for entry in entries:
            screenshot = args.screenshots / f"{Path(entry).stem}.png" if args.screenshots else None
            seconds, problems = run_entry(page, f"{base}?main={entry}", args.timeout, screenshot)
            print(f"{entry}: {seconds:.1f} s{'' if problems else ', ok'}")
            for problem in problems:
                print(f"   {problem}")
            failed |= bool(problems)
        browser.close()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
