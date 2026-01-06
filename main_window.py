# ui/main_window.py
import sys
import os
import threading
import time
import queue

import pygame
import pyttsx3

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QCheckBox,
    QDialog, QLabel, QSystemTrayIcon, QMenu, QSlider, QGroupBox, QFormLayout
)
from PySide6.QtCore import Qt
from PySide6 import QtGui

from ui.add_alarm_dialog import AddAlarmDialog
from core.alarm_manager import AlarmManager
from core.alarm_scheduler import AlarmScheduler
from core.audio_player import AudioPlayer


# -------------------------------------------------
# PyInstaller-safe resource path
# -------------------------------------------------
def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GiGi Multi-Alarm Manager")
        self.setMinimumSize(760, 650)

        # ---------------- ICON ----------------
        self.icon_path = resource_path("icon.ico")
        self.app_icon = QtGui.QIcon(self.icon_path)
        self.setWindowIcon(self.app_icon)

        # ---------------- THEMES ----------------
        self.dark_stylesheet = """
        QMainWindow { background:#2b2b2b; }
        QPushButton { background:#ff9800; color:black; border-radius:8px; padding:6px 14px; font-weight:bold; }
        QTableWidget { background:#3c3f41; color:white; }
        QHeaderView::section { background:#9c27b0; color:white; }
        QCheckBox, QLabel { color:white; }
        QGroupBox { color:white; font-weight:bold; border:1px solid #555; margin-top:10px; }
        """

        self.light_stylesheet = """
        QMainWindow { background:#f0f8ff; }
        QPushButton { background:#2196f3; color:white; border-radius:8px; padding:6px 14px; font-weight:bold; }
        QTableWidget { background:white; color:#333; }
        QHeaderView::section { background:#9c27b0; color:white; }
        QCheckBox, QLabel { color:black; }
        QGroupBox { color:black; font-weight:bold; border:1px solid #aaa; margin-top:10px; }
        """

        self.current_theme = "dark"
        self.setStyleSheet(self.dark_stylesheet)

        # ---------------- SYSTEM TRAY ----------------
        self.tray = QSystemTrayIcon(self.app_icon, self)
        self.tray.setToolTip("GiGi Multi-Alarm Manager")
        tray_menu = QMenu()
        tray_menu.addAction("Show").triggered.connect(self.show_window)
        tray_menu.addSeparator()
        tray_menu.addAction("Exit").triggered.connect(self.exit_app)
        self.tray.setContextMenu(tray_menu)
        self.tray.show()

        # ---------------- MANAGERS ----------------
        self.manager = AlarmManager()
        self.audio = AudioPlayer()

        # ---------------- TTS (QUEUE SAFE) ----------------
        self.tts_queue = queue.Queue()
        self.tts_engine = pyttsx3.init()
        self._select_female_voice(self.tts_engine)

        threading.Thread(target=self._tts_worker, daemon=True).start()

        # ---------------- SCHEDULER ----------------
        self.scheduler = AlarmScheduler(self.manager)
        self.scheduler.alarm_triggered.connect(self.on_alarm_triggered)
        self.scheduler.start()

        # ---------------- UI ----------------
        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        logo = QLabel("GiGi Multi-Alarm Manager", alignment=Qt.AlignCenter)
        logo.setStyleSheet("font-size:22px;font-weight:bold;")
        layout.addWidget(logo)

        # ✅ ADD DAYS COLUMN (6 → 7)
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["Time", "Audio", "Duration (s)", "Repeat", "Days", "Enabled", "Announcement"]
        )
        self.table.cellChanged.connect(self.on_cell_changed)
        self.table.cellDoubleClicked.connect(self.on_edit_alarm)
        layout.addWidget(self.table)

        btns = QHBoxLayout()
        add_btn = QPushButton("Add Alarm")
        del_btn = QPushButton("Delete Alarm")
        theme_btn = QPushButton("Switch Theme")

        add_btn.clicked.connect(self.on_add)
        del_btn.clicked.connect(self.on_delete)
        theme_btn.clicked.connect(self.toggle_theme)

        btns.addWidget(add_btn)
        btns.addWidget(del_btn)
        btns.addWidget(theme_btn)
        layout.addLayout(btns)

        # ---------------- TTS SETTINGS ----------------
        tts_group = QGroupBox("TTS Settings")
        tts_layout = QFormLayout()

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(80, 250)
        self.speed_slider.setValue(160)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(100)

        tts_layout.addRow("Speed", self.speed_slider)
        tts_layout.addRow("Volume", self.volume_slider)
        tts_group.setLayout(tts_layout)
        layout.addWidget(tts_group)

        self.refresh_table()

    # =================================================
    # TTS WORKER
    # =================================================
    def _tts_worker(self):
        while True:
            announcement, repeat, rate, volume = self.tts_queue.get()
            try:
                self.tts_engine.setProperty("rate", rate)
                self.tts_engine.setProperty("volume", volume)
                for _ in range(repeat):
                    self.tts_engine.say(announcement)
                self.tts_engine.runAndWait()
            except Exception as e:
                print("[TTS ERROR]", e)
            finally:
                self.tts_queue.task_done()

    # =================================================
    # ALARM SEQUENCE
    # =================================================
    def on_alarm_triggered(self, alarm):
        threading.Thread(
            target=self._run_alarm_sequence,
            args=(alarm,),
            daemon=True
        ).start()

    def _run_alarm_sequence(self, alarm):
        audio_file = alarm.get("audio")
        duration = int(alarm.get("duration", 0))
        announcement = alarm.get("announcement", "").strip()
        repeat = max(1, int(alarm.get("repeat", 1)))

        if audio_file:
            self.audio.play(audio_file, duration_seconds=duration if duration > 0 else None)
            while not pygame.mixer.music.get_busy():
                time.sleep(0.05)
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

        if announcement:
            self.tts_queue.put((
                announcement,
                repeat,
                self.speed_slider.value(),
                self.volume_slider.value() / 100.0
            ))

    def _select_female_voice(self, engine):
        for v in engine.getProperty("voices"):
            if "zira" in v.name.lower() or "female" in v.name.lower():
                engine.setProperty("voice", v.id)
                break

    # =================================================
    # TABLE
    # =================================================
    def refresh_table(self):
        try:
            self.table.cellChanged.disconnect(self.on_cell_changed)
        except Exception:
            pass

        alarms = self.manager.get_alarms()
        self.table.setRowCount(len(alarms))

        for row, alarm in enumerate(alarms):
            self.table.setItem(row, 0, QTableWidgetItem(alarm.get("time", "")))
            self.table.setItem(row, 1, QTableWidgetItem(alarm.get("audio", "")))
            self.table.setItem(row, 2, QTableWidgetItem(str(alarm.get("duration", 0))))
            self.table.setItem(row, 3, QTableWidgetItem(str(alarm.get("repeat", 1))))

            # ✅ DAYS COLUMN (READ-ONLY)
            days = alarm.get("days", [])
            if not days:
                days_text = "Everyday"
            else:
                days_text = " ".join(d.capitalize()[:3] for d in days)

            days_item = QTableWidgetItem(days_text)
            days_item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table.setItem(row, 4, days_item)

            chk = QCheckBox()
            chk.setChecked(alarm.get("enabled", True))
            chk.stateChanged.connect(lambda s, r=row: self.on_enabled_changed(r, s))
            self.table.setCellWidget(row, 5, chk)

            self.table.setItem(row, 6, QTableWidgetItem(alarm.get("announcement", "")))

        self.table.cellChanged.connect(self.on_cell_changed)

    def on_add(self):
        dlg = AddAlarmDialog(self)
        if dlg.exec() == QDialog.Accepted:
            self.manager.add_alarm(dlg.get_data())
            self.refresh_table()

    def on_delete(self):
        row = self.table.currentRow()
        if row >= 0:
            alarm_id = self.manager.get_alarms()[row]["id"]
            self.manager.delete_alarm(alarm_id)
            self.refresh_table()

    def on_cell_changed(self, row, col):
        alarms = self.manager.get_alarms()
        if row >= len(alarms):
            return

        alarm = alarms[row]
        item = self.table.item(row, col)
        if not item:
            return

        if col == 0:
            alarm["time"] = item.text()
        elif col == 1:
            alarm["audio"] = item.text()
        elif col == 2:
            alarm["duration"] = int(item.text() or 0)
        elif col == 3:
            alarm["repeat"] = max(1, int(item.text() or 1))
        elif col == 6:
            alarm["announcement"] = item.text()

        self.manager.update_alarm(alarm["id"], alarm)

    def on_enabled_changed(self, row, state):
        alarm = self.manager.get_alarms()[row]
        alarm["enabled"] = state == Qt.Checked
        self.manager.update_alarm(alarm["id"], alarm)

    def on_edit_alarm(self, row, column):
        alarms = self.manager.get_alarms()
        if row < 0 or row >= len(alarms):
            return

        alarm = alarms[row]

        dlg = AddAlarmDialog(self, existing=alarm)
        if dlg.exec() == QDialog.Accepted:
            updated = dlg.get_data()
            self.manager.update_alarm(alarm["id"], updated)
            self.refresh_table()


    # =================================================
    # UI HELPERS
    # =================================================
    def toggle_theme(self):
        if self.current_theme == "dark":
            self.setStyleSheet(self.light_stylesheet)
            self.current_theme = "light"
        else:
            self.setStyleSheet(self.dark_stylesheet)
            self.current_theme = "dark"

    def show_window(self):
        self.showNormal()
        self.activateWindow()

    def exit_app(self):
        self.tray.hide()
        try:
            self.scheduler.stop()
        except Exception:
            pass
        try:
            self.audio.stop()
        except Exception:
            pass
        QtGui.QGuiApplication.quit()
