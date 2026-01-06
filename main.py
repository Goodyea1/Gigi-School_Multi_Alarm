# main.py
import os
import sys
import ctypes

from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


# ------------------------------------------------------
# WINDOWS TASKBAR / TRAY ICON FIX (CRITICAL)
# ------------------------------------------------------
# This MUST run before QApplication
if sys.platform == "win32":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
        "gigi.multi_alarm.manager"
    )


# ------------------------------------------------------
# USE APPDATA FOR alarms.json (EXE SAFE)
# ------------------------------------------------------
APPDATA = os.getenv("APPDATA") or os.path.expanduser("~")
ALARM_DIR = os.path.join(APPDATA, "MultiAlarmApp")
ALARM_JSON = os.path.join(ALARM_DIR, "alarms.json")

# Ensure directory exists
os.makedirs(ALARM_DIR, exist_ok=True)

# Create alarms.json if missing
if not os.path.exists(ALARM_JSON):
    with open(ALARM_JSON, "w", encoding="utf-8") as f:
        f.write("[]")

# Provide path to AlarmManager
os.environ["ALARM_JSON_PATH"] = ALARM_JSON


# ------------------------------------------------------
# MAIN APPLICATION
# ------------------------------------------------------
def main():
    app = QApplication(sys.argv)

    # 🔴 REQUIRED for system tray + autostart
    app.setQuitOnLastWindowClosed(False)

    # Optional but good practice
    app.setApplicationName("GiGi Multi-Alarm Manager")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
