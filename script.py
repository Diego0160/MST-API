from playwright.sync_api import sync_playwright
import datetime

hora = datetime.datetime.now().hour
min = datetime.datetime.now().minute

if 8 <= hora < 12:
    mensaje = "Disponible ☀️"
elif 12 <= hora < 13:
    mensaje = "Almorzando 🍽️"
elif 13 <= hora < 18:
    mensaje = "Trabajando 💻"
else:
    mensaje = "Fuera de horario 🌙"

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(storage_state="session.json")
    page = context.new_page()

    page.goto("https://teams.microsoft.com")

    page.click("button[aria-label='Set status message']")
    page.fill("textarea", mensaje)
    page.click("button:has-text('Done')")

    browser.close()