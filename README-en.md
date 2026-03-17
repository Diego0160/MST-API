# Teams Status Automator (MST-API) | WIP!!!

*[Español](README.md) | [日本語](README-jp.md)*

Keep your Microsoft Teams status automatically in sync with your real-life schedule!

This project is an automated system that updates your Microsoft Teams status message based on a defined schedule. It features a modular architecture, splitting the decision logic from the execution, allowing it to run in the cloud without needing Office 365 Admin API Keys or Microsoft Graph API.

## Architecture
The project is built on 3 core parts:
1. **Fake API (`api.py`)**: Calculates what your status should be at the current moment depending on your availability, timezone, and holidays.
2. **Schedules (`schedules.py`)**: A configuration file detailing your availability schedule by weekday and known holiday dates.
3. **Teams Client (`teams_client.py`)**: A Playwright bot that opens Teams in a *headless* browser and runs a simulation to update your status message with the information provided by the Fake API.

---

## How to use this project

Anyone can have this system running 24/7 without needing an always-on server by leveraging GitHub Actions containers. Just follow these steps:

### 1. Fork this repository
Click the **"Fork"** button at the top right of this page to copy this project into your own GitHub account.

### 2. Configure your Schedule (`schedules.py`)
Clone your Fork to your computer or edit the `schedules.py` file directly on GitHub.
Weekdays are represented by integers, where `0` is Monday and `6` is Sunday.
Adjust the times of your blocks (in 24-hour `HH:MM` format).

### 3. Generate your Teams Session
The bot needs access to your Teams account, but it won't store your credentials. This is handled via a temporary Session.
1. Run the following locally on your computer:
   ```bash
   pip install playwright
   playwright install chromium
   python save_session.py
   ```
2. A browser window will open. Log into your Microsoft Teams account (completing 2FA if required).
3. Once you are fully logged in, manually close the browser window.
4. A file named `session.json` will be generated in your folder.
> **⚠️ RECOMMENDATION:** Never commit `session.json` to GitHub. Make sure your `.gitignore` is implementing it correctly.

### 4. Configure the GitHub Secret
To securely provide your session to GitHub Actions:
1. Open your repository on GitHub.
2. Navigate to **Settings > Secrets and variables > Actions**.
3. Click on **New repository secret**.
4. Set the name to exactly `SESSION_JSON`.
5. Open the `session.json` file you generated in step 3, copy absolutely all the text, and paste it into the value field.
6. Save the Secret.

### 5. Set the Timezone (Optional)
By default, the API uses the `America/Bogota` timezone. You can change this by editing the environment variables in `.github/workflows/status.yml` and adding the `TIMEZONE` in the step that starts the Fake API or by modifying the `.env` file if running locally.

---

## Local Play & Lua usage

You can also use the API for things outside of Teams (e.g., Showing your status on a Desktop Widget via Lua or Discord RPC).
Simply run:
```bash
uvicorn api:app --reload
```
And send a GET request to `http://127.0.0.1:8000/status`. You'll receive a JSON Payload and an ASCII cat within your status.
