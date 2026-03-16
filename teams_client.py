# teams_client.py
import requests
import os
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

API_URL = os.environ.get("FAKE_API_URL", "http://127.0.0.1:8000/status")
SESSION_FILE = os.environ.get("SESSION_FILE", "session.json")
BASE_PREFIX = "API STATE:"

def build_message(data):
    base = data.get("base_message", f"{BASE_PREFIX} {data.get('state','ERROR')}")
    cat = data.get("cat", "")
    return f"{base}\n{cat}"

def update_teams_status(message):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(storage_state=SESSION_FILE)
        page = context.new_page()
        page.goto("https://teams.microsoft.com", wait_until="domcontentloaded")

        try:
            page.wait_for_selector("button[aria-label='Profile']", timeout=5000)
            page.click("button[aria-label='Profile']")
            page.wait_for_selector("text=Set status message", timeout=5000)
            page.click("text=Set status message")
        except PWTimeout:
            try:
                page.wait_for_selector("button[aria-label='Set status message']", timeout=5000)
                page.click("button[aria-label='Set status message']")
            except PWTimeout:
                try:
                    page.keyboard.press("Control+E")
                    page.wait_for_timeout(500)
                    page.fill("input[aria-label='Search']", "Set status message")
                    page.wait_for_timeout(500)
                    page.keyboard.press("Enter")
                except Exception:
                    raise RuntimeError("Unable to open Set status message UI in Teams - selector mismatch")

        try:
            page.wait_for_selector("textarea", timeout=5000)
            page.fill("textarea", message)
        except PWTimeout:
            try:
                page.wait_for_selector("div[role='textbox']", timeout=5000)
                page.fill("div[role='textbox']", message)
            except PWTimeout:
                raise RuntimeError("Could not find status message textbox")

        for label in ["Done", "Save", "Set status message", "Apply"]:
            try:
                page.click(f"button:has-text('{label}')", timeout=3000)
                break
            except Exception:
                continue

        page.wait_for_timeout(1500)
        context.close()
        browser.close()

def main():
    try:
        resp = requests.get(API_URL, timeout=10)
        data = resp.json()
    except Exception:
        data = {"state": "ERROR", "block": "", "cat": "/\\____/\\\n( x_x )", "base_message": "API STATE: ERROR"}

    message = build_message(data)
    if not message.strip():
        return

    update_teams_status(message)
    print("Updated Teams status to:")
    print(message)

# Grande python por elegir que esto lo ejecute mas rapido -_-
if __name__ == "__main__":
    main()