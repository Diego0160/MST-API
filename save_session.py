# save_session.py
from playwright.sync_api import sync_playwright

OUT = "session.json"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://teams.microsoft.com")
    print("Por favor inicia sesión manualmente en la ventana abierta. Cuando cierres el navegador se guardará la sesion de forma automatica")
    browser.wait_for_event("disconnected")
    context.storage_state(path=OUT)
    print(f"Saved session to {OUT}")