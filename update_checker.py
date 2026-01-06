import json
import webbrowser
import urllib.request
from PySide6.QtWidgets import QMessageBox

from core.version import APP_VERSION, APP_NAME, GITHUB_REPO


GITHUB_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"


def check_for_updates(parent=None):
    try:
        with urllib.request.urlopen(GITHUB_API, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))

        latest_version = data.get("tag_name", "").lstrip("v")
        download_url = data.get("html_url")

        if not latest_version or latest_version == APP_VERSION:
            return  # Up to date

        msg = QMessageBox(parent)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Update Available")
        msg.setText(
            f"A new version of {APP_NAME} is available.\n\n"
            f"Current version: {APP_VERSION}\n"
            f"Latest version: {latest_version}"
        )
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.button(QMessageBox.Yes).setText("Download")
        msg.button(QMessageBox.No).setText("Later")

        if msg.exec() == QMessageBox.Yes:
            webbrowser.open(download_url)

    except Exception:
        # Silent fail (offline, firewall, GitHub blocked)
        pass
