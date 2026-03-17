# api.py
from fastapi import FastAPI
from datetime import datetime
from zoneinfo import ZoneInfo
from schedules import SCHEDULE, HOLIDAYS

import os

app = FastAPI(title="Teams Status Fake API")

# Cats ascii art per state
CATS = {
    "ACTIVE":   "/\\____/\\\n( =^ω^= )",   # ocupado
    "IDLE":     "/\\____/\\\n( ^ω^ )",     # libre
    "LOADING":  "/\\____/\\\n( -ω- )",     # cargando
    "ERROR":    "/\\____/\\\n( x_x )",     # error
    "SLEEPING": "/\\____/\\\n( -.- ) zzz", # durmiendo
    "HOLIDAY":  "/\\____/\\\n( ⌐■_■ )"     # vacaciones
}

TZ_NAME = os.environ.get("TIMEZONE", "America/Bogota")
try:
    TZ = ZoneInfo(TZ_NAME)
except Exception:
    # Fallback in case of invalid timezone string
    TZ = ZoneInfo("UTC")

def now_local():
    return datetime.now(TZ)

def is_sleeping(dt):
    # sleeping from 22:00 (inclusive) to 06:00 (exclusive)
    h = dt.hour
    return (h >= 22) or (h < 6)

def is_holiday(dt):
    date_str = dt.strftime("%Y-%m-%d")
    return date_str in HOLIDAYS

@app.get("/status")
def get_status():
    """
    Returns JSON:
      { state, block, cat, base_message }
    """
    try:
        dt = now_local()
        day = dt.weekday() # 0 = Monday, ..., 6 = Sunday

        current = dt.strftime("%H:%M")

        # default
        state = "IDLE"
        block = ""

        # sleeping overrides everything
        if is_sleeping(dt):
            state = "SLEEPING"
        elif is_holiday(dt):
            state = "HOLIDAY"
        else:
            # check schedule only if day is in SCHEDULE
            if day in SCHEDULE:
                for st, ed in SCHEDULE[day]:
                    if st <= current < ed:
                        state = "ACTIVE"
                        block = f"{st}-{ed}"
                        break
                else:
                    state = "IDLE"
            else:
                # day not in schedule -> IDLE
                state = "IDLE"

        cat = CATS.get(state, CATS["ERROR"])
        base_message = f"API STATE: {state}" + (f" | {block}" if block else "")
        return {"state": state, "block": block, "cat": cat, "base_message": base_message}

    except Exception:
        return {"state": "ERROR", "block": "", "cat": CATS["ERROR"], "base_message": "API STATE: ERROR"}