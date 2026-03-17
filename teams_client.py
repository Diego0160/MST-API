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
            profile_btn = page.get_by_label("Profile", exact=True)
            profile_btn.wait_for(state="visible", timeout=8000)
            profile_btn.click()

            status_btn = page.get_by_text("Set status message")
            status_btn.wait_for(state="visible", timeout=5000)
            status_btn.first.click()
        except PWTimeout:
            if "login." in page.url or page.get_by_text("Sign in").count() > 0:
                raise RuntimeError("CRITICAL: Session expired! Redirected to login page. Please generate and upload a new session.json SECRET.")

            try:
                direct_btn = page.get_by_label("Set status message")
                direct_btn.wait_for(state="visible", timeout=5000)
                direct_btn.click()
            except PWTimeout:
                try:
                    page.keyboard.press("Control+E")
                    search_input = page.get_by_placeholder("Search")
                    search_input.wait_for(state="visible", timeout=3000)
                    search_input.fill("Set status message")
                    page.wait_for_timeout(500)
                    page.keyboard.press("Enter")
                except Exception:
                    raise RuntimeError("Unable to open 'Set status message' UI in Teams - all selectors and fallbacks failed")

        try:
            textarea = page.locator("textarea")
            if textarea.count() > 0:
                textarea.first.fill(message)
            else:
                textbox = page.get_by_role("textbox")
                textbox.first.wait_for(state="visible", timeout=5000)
                textbox.first.fill(message)
        except Exception:
            raise RuntimeError("Could not find status message input field")

        saved = False
        for label in ["Done", "Save", "Set status message", "Apply"]:
            try:
                btn = page.get_by_role("button", name=label)
                if btn.count() > 0:
                    btn.first.click(timeout=3000)
                    saved = True
                    break
            except Exception:
                continue
                
        if not saved:
            page.keyboard.press("Enter")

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