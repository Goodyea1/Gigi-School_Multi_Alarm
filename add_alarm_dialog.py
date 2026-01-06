from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTimeEdit, QLineEdit, QPushButton, QFileDialog,
    QSpinBox, QCheckBox, QGroupBox
)
from PySide6.QtCore import QTime
import uuid


class AddAlarmDialog(QDialog):
    def __init__(self, parent=None, existing=None):
        super().__init__(parent)
        self.setWindowTitle("Add / Edit Alarm")
        self.setMinimumWidth(420)

        self.existing = existing or {}

        layout = QVBoxLayout(self)

        # ---------- TIME ----------
        row = QHBoxLayout()
        row.addWidget(QLabel("Time (HH:MM or HH:MM:SS):"))
        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm:ss")
        if "time" in self.existing:
            try:
                h, m, *s = self.existing["time"].split(":")
                self.time_edit.setTime(QTime(int(h), int(m), int(s[0]) if s else 0))
            except:
                pass
        row.addWidget(self.time_edit)
        layout.addLayout(row)

        # ---------- AUDIO ----------
        row = QHBoxLayout()
        row.addWidget(QLabel("Audio file:"))
        self.audio_line = QLineEdit(self.existing.get("audio", ""))
        row.addWidget(self.audio_line)
        browse = QPushButton("Browse")
        browse.clicked.connect(self.browse_audio)
        row.addWidget(browse)
        layout.addLayout(row)

        # ---------- DURATION ----------
        row = QHBoxLayout()
        row.addWidget(QLabel("Play duration (sec, 0 = full file):"))
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(0, 3600)
        self.duration_spin.setValue(self.existing.get("duration", 0))
        row.addWidget(self.duration_spin)
        layout.addLayout(row)

        # ---------- ANNOUNCEMENT ----------
        row = QHBoxLayout()
        row.addWidget(QLabel("Announcement text:"))
        self.announce = QLineEdit(self.existing.get("announcement", ""))
        row.addWidget(self.announce)
        layout.addLayout(row)

        # ---------- REPEAT ----------
        row = QHBoxLayout()
        row.addWidget(QLabel("Announcement repeat:"))
        self.repeat_spin = QSpinBox()
        self.repeat_spin.setRange(1, 20)
        self.repeat_spin.setValue(self.existing.get("repeat", 1))
        row.addWidget(self.repeat_spin)
        layout.addLayout(row)

        # ---------- DAYS ----------
        days_group = QGroupBox("Days of week")
        days_layout = QHBoxLayout()

        self.day_checks = {}
        stored_days = set(self.existing.get("days", []))

        for d in ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]:
            chk = QCheckBox(d.capitalize())
            chk.setChecked(d in stored_days)
            self.day_checks[d] = chk
            days_layout.addWidget(chk)

        days_group.setLayout(days_layout)
        layout.addWidget(days_group)

        # ---------- ENABLE ----------
        self.enable_chk = QCheckBox("Enabled")
        self.enable_chk.setChecked(self.existing.get("enabled", True))
        layout.addWidget(self.enable_chk)

        # ---------- BUTTONS ----------
        btns = QHBoxLayout()
        save = QPushButton("Save")
        cancel = QPushButton("Cancel")
        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def browse_audio(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose audio", "", "Audio Files (*.mp3 *.wav *.ogg)"
        )
        if path:
            self.audio_line.setText(path)

    def get_data(self):
        t = self.time_edit.time()
        alarm_id = self.existing.get("id", str(uuid.uuid4()))

        selected_days = [
            d for d, chk in self.day_checks.items() if chk.isChecked()
        ]

        return {
            "id": alarm_id,
            "time": t.toString("HH:mm:ss"),
            "audio": self.audio_line.text().strip(),
            "duration": self.duration_spin.value(),
            "announcement": self.announce.text().strip(),
            "repeat": self.repeat_spin.value(),
            "days": selected_days,          # ✅ NEW
            "enabled": self.enable_chk.isChecked(),
        }
