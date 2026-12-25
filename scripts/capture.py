"""Headless, local-only MLflow trace capture. Inspect the resulting PNG before using it."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

folder = Path("../evidence/final")
tid = json.loads((folder / "trace.json").read_text(encoding="utf8"))["info"]["trace_id"]
with sync_playwright() as engine:
    browser = engine.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1680, "height": 980})
    page.route(
        "**/*", lambda route: route.continue_() if route.request.url.startswith("http://localhost:5000/") else route.abort()
    )
    page.goto(f"http://localhost:5000/#/experiments/1/traces?selectedTraceId={tid}", timeout=120000)
    page.wait_for_timeout(15000)
    dismiss = page.get_by_text("Got it", exact=True)
    if dismiss.count():
        dismiss.first.click(timeout=4000)
    if not page.get_by_text("predict_churn", exact=True).count():
        prompt = "Call predict_churn now." if (folder / "explicit.json").exists() else "Will a customer with 5 months"
        page.get_by_text(prompt, exact=False).first.click(timeout=15000)
    page.wait_for_timeout(5000)
    print(page.url, page.locator("body").inner_text()[-1800:])
    page.screenshot(path=str(folder / "trace.png"))
    tool = page.get_by_text("predict_churn", exact=True)
    if tool.count():
        tool.first.click()
        page.wait_for_timeout(1500)
        page.screenshot(path=str(folder / "tool.png"))
    browser.close()
