# ⏰ Multi‑Alarm Desktop Application

A modern, lightweight **desktop alarm application** built with **Python & PySide6**, designed for reliability, clean UI, and Windows integration. The app supports multiple alarms, audio playback, system tray notifications, and optional auto‑start with Windows.

---

## ✨ Features

* 🔔 Create, edit, and delete **multiple alarms**
* 🎵 Custom alarm sounds (audio playback)
* 🖥️ Clean, modern **PySide6 GUI**
* 🕒 Background alarm scheduler (non‑blocking)
* 🔔 **System tray notifications** when alarms fire
* 🚀 Optional **Start with Windows** (toggle in UI)
* 💾 Persistent alarm storage
* 📦 Buildable to a standalone **Windows .exe** using PyInstaller

---

## 🖼️ Screenshots

> *(Add screenshots here)*

```text
/screenshots/main_window.png
/screenshots/alarm_trigger.png
```

---

## 🏗️ Project Structure

```text
multi-alarm-app/
│
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── icon.ico                # Application icon
│
├── core/                   # Application logic
│   ├── __init__.py
│   ├── alarm_manager.py    # Alarm CRUD & storage handling
│   ├── alarm_scheduler.py  # Background alarm checking thread
│   ├── audio_player.py     # Audio playback logic
│   ├── storage.py          # Save/load alarms (JSON or DB)
│   └── autostart.py        # Windows startup enable/disable
│
├── ui/                     # User interface
│   ├── __init__.py
│   ├── main_window.py      # Main GUI window
│   └── styles.py           # Colors & themes
│
├── assets/                 # Static assets
│   ├── sounds/             # Alarm sounds
│   └── icons/              # App icons
│
├── screenshots/            # README images
│
├── build_exe.py            # PyInstaller build helper script
├── .gitignore              # Git ignore rules
└── LICENSE                 # Project license (MIT recommended)
```

---

## ⚙️ Installation (Development)

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/multi-alarm-app.git
cd multi-alarm-app
```

### 2️⃣ Create & activate virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Run the app

```bash
python main.py
```

---

## 📦 Build Windows Executable

Using **PyInstaller**:

```bash
python build_exe.py
```

Output:

```text
dist/MultiAlarm.exe
```

---

## 🧠 How It Works (Architecture)

* **UI Layer** (`ui/`): Handles user interaction and visuals
* **Core Layer** (`core/`): Business logic, scheduling, audio, storage
* **Scheduler Thread**: Continuously checks alarm times without freezing UI
* **Signals & Slots**: Used for safe communication between threads and UI

---

## 🛡️ Git Ignore (Important)

This project ignores:

* Virtual environments
* Python cache files
* PyInstaller build output

```gitignore
venv/
__pycache__/
*.pyc
build/
dist/
*.spec
```

---

## 🛠️ Tech Stack

* **Python 3.11+**
* **PySide6 (Qt for Python)**
* **PyInstaller**
* **Pygame / Qt Multimedia** (audio)

---

## 📌 Roadmap

* ⏱️ Snooze support
* 🌙 Dark / Light theme toggle
* 🔁 Repeat alarms (daily / weekly)
* 🌐 Cross‑platform support (Linux)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome.

1. Fork the project
2. Create your feature branch
3. Commit your changes
4. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License**.

---

## 👤 Author

**McGideon GoodYear**
Python Desktop Application Developer

---

> ⭐ If you find this project useful, please give it a star on GitHub!
