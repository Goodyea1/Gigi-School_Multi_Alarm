import json
import os

def get_storage_path():
    """
    Always store alarms in:
      %APPDATA%/MultiAlarm/alarms.json   (Windows)
      ~/.config/MultiAlarm/alarms.json   (Linux)
      ~/Library/Application Support/MultiAlarm/alarms.json (macOS)
    """

    base = ""
    if os.name == "nt":  # Windows
        base = os.path.join(os.getenv("APPDATA"), "MultiAlarm")
    elif os.name == "posix":
        base = os.path.expanduser("~/.config/MultiAlarm")
    else:
        base = os.path.expanduser("~/MultiAlarm")

    if not os.path.exists(base):
        os.makedirs(base, exist_ok=True)

    return os.path.join(base, "alarms.json")


STORAGE_FILE = get_storage_path()


def load_alarms():
    if not os.path.exists(STORAGE_FILE):
        return []

    try:
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_alarms(alarms):
    try:
        with open(STORAGE_FILE, "w", encoding="utf-8") as f:
            json.dump(alarms, f, indent=2)
    except Exception:
        pass
