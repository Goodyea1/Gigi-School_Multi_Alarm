# core/alarm_manager.py
from PySide6.QtCore import QObject, Signal
import uuid
from .storage import load_alarms, save_alarms

class AlarmManager(QObject):
    alarms_changed = Signal(list)

    def __init__(self):
        super().__init__()

        # Load alarms safely
        try:
            self.alarms = load_alarms()
        except Exception:
            self.alarms = []
            save_alarms(self.alarms)

    def add_alarm(self, alarm):
        alarm.setdefault('id', str(uuid.uuid4()))
        alarm.setdefault('enabled', True)

        self.alarms.append(alarm)
        save_alarms(self.alarms)
        self.alarms_changed.emit(self.alarms)

    def update_alarm(self, alarm_id, updates):
        for a in self.alarms:
            if a.get('id') == alarm_id:
                a.update(updates)
                save_alarms(self.alarms)
                self.alarms_changed.emit(self.alarms)
                return

    def delete_alarm(self, alarm_id):
        """ FIXED: matches name used in MainWindow """
        self.alarms = [a for a in self.alarms if a.get('id') != alarm_id]
        save_alarms(self.alarms)
        self.alarms_changed.emit(self.alarms)

    def get_alarms(self):
        return self.alarms
