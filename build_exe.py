# build_exe.py
# Builder script for Multi-Alarm PySide6 app (ICON + TRAY SAFE)

import subprocess
import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
main_script = os.path.join(project_root, "main.py")

# Paths to folders
ui_folder = os.path.join(project_root, "ui")
core_folder = os.path.join(project_root, "core")
data_folder = os.path.join(project_root, "data")

# ICON PATH (MUST BE REAL .ICO)
icon_path = os.path.join(project_root, "icon.ico")

# ---- ICON SAFETY CHECK ----
if not os.path.exists(icon_path):
    print(f"\n❌ ERROR: icon.ico NOT FOUND at:\n{icon_path}")
    print("➡ Fix: Place icon.ico in the project root")
    sys.exit(1)

exe_name = "MultiAlarmApp"

command = [
    "pyinstaller",
    "--onefile",
    "--windowed",
    f"--name={exe_name}",

    # 🔥 EXE FILE ICON
    f"--icon={icon_path}",

    # 🔥 RUNTIME DATA (CRITICAL FOR WINDOW + TRAY ICON)
    f"--add-data={icon_path};.",

    # Include folders
    f"--add-data={ui_folder};ui",
    f"--add-data={core_folder};core",
    f"--add-data={data_folder};data",

    # Hidden imports
    "--hidden-import=PySide6.QtWidgets",
    "--hidden-import=PySide6.QtCore",
    "--hidden-import=PySide6.QtGui",
    "--hidden-import=pygame",
    "--hidden-import=pyttsx3",

    main_script,
]

print("\nRunning PyInstaller build...\n")
print(" ".join(command))

try:
    subprocess.run(command, check=True)
    print("\n✅ Build completed successfully!")
    print(f"📦 EXE location: {os.path.join(project_root, 'dist', exe_name + '.exe')}")
except subprocess.CalledProcessError as e:
    print("\n❌ Build failed.")
    print(e)
    sys.exit(1)
