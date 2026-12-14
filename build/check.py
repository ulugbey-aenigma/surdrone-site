#!/usr/bin/env python3
"""Render docs/index.html in Chromium and check the things that matter.

    pip install playwright
    playwright install chromium
    python3 build/check.py

Serves the repo on a local port, loads the page at desktop and phone sizes, writes one
screenshot per section to .checks/, prints a JSON report and exits 1 if a check fails.

Environment:
    CHROME_PATH=/path/to/chrome   use an installed Chrome instead of Playwright's Chromium
    BLOCK_FORM=1                  do not load the Airtable form (for sandboxes that cannot reach airtable.com)
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / ".checks"

# A visit that looks like a Google Ads click, and the reference string the page must build from it.
QUERY = ("?utm_source=google&utm_medium=cpc&utm_campaign=check-run&utm_term=drone%20roof%20survey%20london"
         "&utm_content=ad1&gclid=TEST-gclid_123")
EXPECTED = "src=google;med=cpc;camp=check-run;term=drone roof survey london;content=ad1;cid=g:TEST-gclid_123;lp=main;dev={dev}"

SIZES = (("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844}))
SECTIONS = (("hero", ".hero"), ("scope", "#scope"), ("process", "#process"), ("report", "#report"), ("pilot", ".pilot"),
            ("enquire", "#enquire"), ("questions", "#questions"), ("privacy", "#privacy"), ("footer", "footer"))

FACTS = """() => {
  const frame = document.querySelector('#form-slot iframe');
  return {
    title: document.title,
    reference: window.__lp ? window.__lp.reference : null,
    formFrame: frame ? frame.src : null,
    formFrameHeight: frame ? frame.offsetHeight : null,
    formButton: (document.getElementById('form-open') || {}).href || null,
    setupBar: document.getElementById('setup').hidden ? null : document.getElementById('setup').textContent,
    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    fontsLoaded: [...document.fonts].filter(f => f.status === 'loaded').length,
    dockHidden: document.getElementById('dock').hidden
  };
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep the report readable
        pass


def serve() -> http.server.ThreadingHTTPServer:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> int:
    if not (ROOT / "docs" / "index.html").exists():
        print("docs/index.html is missing: run python3 build/build.py first")
        return 1
    OUT.mkdir(exist_ok=True)
    server = serve()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    page_url = base + "/docs/index.html"
    block_form = os.environ.get("BLOCK_FORM") == "1"
    failures: list[str] = []
    report: dict = {"formBlocked": block_form}

    launch: dict = {"args": ["--no-sandbox"]} if hasattr(os, "geteuid") and os.geteuid() == 0 else {}
    if os.environ.get("CHROME_PATH"):
        launch["executable_path"] = os.environ["CHROME_PATH"]

    def new_page(browser, viewport, **context_options):
        context = browser.new_context(viewport=viewport, **context_options)
        if block_form:
            context.route("**://airtable.com/**", lambda route: route.abort())
        return context, context.new_page()

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch)

        for name, viewport in SIZES:
            # 1) behaviour, with motion on
            context, page = new_page(browser, viewport)
            problems: list[str] = []
            page.on("console", lambda m, problems=problems: problems.append(m.text)
                    if m.type == "error" and (m.location or {}).get("url", "").startswith(base) else None)
            page.on("pageerror", lambda e, problems=problems: problems.append(str(e)) if "airtable" not in str(e) else None)
            page.goto(page_url + QUERY, wait_until="load")
            page.wait_for_timeout(600)
            facts = page.evaluate(FACTS)
            facts["pageErrors"] = problems
            expected = EXPECTED.format(dev=name)
            if facts["reference"] != expected:
                failures.append(f"{name}: reference is {facts['reference']!r}, expected {expected!r}")
            frame = facts["formFrame"] or ""
            if not (frame.startswith("https://airtable.com/embed/") and "prefill_Reference=" in frame and "hide_Reference=true" in frame):
                failures.append(f"{name}: form frame address looks wrong: {frame!r}")
            if facts["overflowX"] != 0:
                failures.append(f"{name}: page is {facts['overflowX']}px wider than the screen")
            if facts["fontsLoaded"] != 6:
                failures.append(f"{name}: {facts['fontsLoaded']} of 6 fonts loaded")
            if problems:
                failures.append(f"{name}: script errors: {problems}")
            if name == "mobile":
                top = facts["dockHidden"]
                page.evaluate("window.scrollTo(0, document.getElementById('process').offsetTop)")
                page.wait_for_timeout(400)
                middle = page.evaluate("document.getElementById('dock').hidden")
                page.evaluate("document.getElementById('enquire').scrollIntoView()")
                page.wait_for_timeout(400)
                at_form = page.evaluate("document.getElementById('dock').hidden")
                facts["dock"] = {"hiddenAtTop": top, "hiddenMidPage": middle, "hiddenAtForm": at_form}
                if not (top and not middle and at_form):
                    failures.append(f"mobile: action bar should show only mid-page, got {facts['dock']}")
            report[name] = facts
            context.close()

            # 2) pictures, with reduced motion so every section is in its finished state
            context, page = new_page(browser, viewport, reduced_motion="reduce", device_scale_factor=2 if name == "mobile" else 1)
            page.goto(page_url, wait_until="load")
            page.wait_for_timeout(400)
            for number, (label, selector) in enumerate(SECTIONS, start=1):
                page.locator(selector).first.screenshot(path=str(OUT / f"{name}-{number}-{label}.png"))
            context.close()

        # 3) inside a frame (previews, embeds) the page must swap the embedded form for a button
        (OUT / "framed.html").write_text(
            '<!DOCTYPE html><title>frame check</title><body style="margin:0">'
            '<iframe src="/docs/index.html?utm_source=frame-check" style="border:0;width:1280px;height:2000px"></iframe>',
            encoding="utf-8")
        context, page = new_page(browser, {"width": 1280, "height": 900})
        page.goto(base + "/.checks/framed.html", wait_until="load")
        page.wait_for_timeout(600)
        framed = page.frames[1].evaluate(FACTS)
        report["framed"] = {"formFrame": framed["formFrame"], "formButton": framed["formButton"], "reference": framed["reference"]}
        if framed["formFrame"] or not (framed["formButton"] or "").startswith("https://airtable.com/"):
            failures.append(f"framed: expected a button instead of an embedded form, got {report['framed']}")
        context.close()
        browser.close()

    server.shutdown()
    report["failures"] = failures
    print(json.dumps(report, indent=1))
    print(f"\nscreenshots: {OUT.relative_to(ROOT)}/")
    print("FAILED" if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
