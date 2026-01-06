from PySide6.QtCore import QThread, Signal
from datetime import datetime
import time


class AlarmScheduler(QThread):
    alarm_triggered = Signal(dict)

    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.running = True

    def run(self):
        print("[SCHEDULER] Alarm scheduler started.")

        while self.running:
            now = datetime.now()
            alarms = self.manager.get_alarms()

            # current weekday key (mon, tue, wed...)
            today_key = now.strftime("%a").lower()[:3]

            for alarm in alarms:
                try:
                    # ------------------------------
                    # ENABLED CHECK
                    # ------------------------------
                    if not alarm.get("enabled", True):
                        continue

                    # ------------------------------
                    # DAY-OF-WEEK CHECK (NEW)
                    # ------------------------------
                    days = alarm.get("days")

                    # Backward compatibility:
                    # If days missing → alarm runs every day
                    if isinstance(days, list) and days:
                        if today_key not in days:
                            continue

                    # ------------------------------
                    # TIME CHECK
                    # ------------------------------
                    time_str = alarm.get("time", "").strip()
                    if not time_str:
                        continue

                    alarm_time = None
                    used_fmt = None

                    for fmt in ("%H:%M:%S", "%H:%M"):
                        try:
                            alarm_time = datetime.strptime(time_str, fmt).time()
                            used_fmt = fmt
                            break
                        except ValueError:
                            pass

                    if alarm_time is None:
                        print(f"[SCHEDULER] Bad time format: {time_str}")
                        continue

                    if now.hour != alarm_time.hour or now.minute != alarm_time.minute:
                        continue

                    if used_fmt == "%H:%M:%S" and now.second != alarm_time.second:
                        continue

                    # ------------------------------
                    # FIRE ONCE PER DAY PER ALARM
                    # ------------------------------
                    today = now.date().isoformat()
                    last_fired = alarm.get("_last_fired")

                    if last_fired == today:
                        continue

                    # mark as fired
                    alarm["_last_fired"] = today
                    try:
                        self.manager.update_alarm(
                            alarm.get("id"),
                            {"_last_fired": today}
                        )
                    except Exception as e:
                        print("[SCHEDULER] Update error:", e)

                    print(
                        f"[SCHEDULER] TRIGGERING alarm ID={alarm.get('id')} "
                        f"({today_key}) at {time_str}"
                    )

                    self.alarm_triggered.emit(alarm)

                except Exception as e:
                    print("[SCHEDULER ERROR]", e)

            time.sleep(1)

    def stop(self):
        print("[SCHEDULER] Stopping scheduler...")
        self.running = False
        self.wait()
