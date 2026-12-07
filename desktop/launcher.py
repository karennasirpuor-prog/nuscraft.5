from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QVBoxLayout, QWidget
)

APP_NAME = "NusCraft 7"


def data_dir() -> Path:
    base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    folder = base / "NusCraft7"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def config_path() -> Path:
    return data_dir() / "settings.json"


def read_config() -> dict:
    try:
        return json.loads(config_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def write_config(data: dict) -> None:
    config_path().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class Launcher(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(560, 470)
        self.config = read_config()

        title = QLabel("NUSCRAFT 7")
        title.setObjectName("title")
        subtitle = QLabel("نسخه دسکتاپ آفلاین برای Windows 10 و 11")
        subtitle.setObjectName("subtitle")

        self.ai_path = QLineEdit(self.config.get("ai_folder", ""))
        self.ai_path.setPlaceholderText("پوشه کامل هوش مصنوعی را انتخاب کن...")
        self.ai_path.setReadOnly(True)

        choose = QPushButton("انتخاب پوشه هوش مصنوعی")
        choose.clicked.connect(self.choose_ai_folder)

        self.lan_ip = QLineEdit(self.config.get("lan_ip", ""))
        self.lan_ip.setPlaceholderText("IP هم‌بازی در شبکه محلی (برای اتصال)")
        self.lan_ip.editingFinished.connect(self.save_lan_ip)

        self.ai_status = QLabel(self.status_text())
        self.ai_status.setObjectName("status")

        start = QPushButton("شروع بازی")
        start.setObjectName("start")
        start.clicked.connect(self.start_game)

        note = QLabel("بازی برای اجرا به اینترنت نیاز ندارد. هوش مصنوعی ساخته یا دانلود نمی‌شود؛ فقط مسیر پوشه کامل آن ثبت می‌شود.")
        note.setWordWrap(True)
        note.setObjectName("note")

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(QLabel("هوش مصنوعی محلی"))
        layout.addWidget(self.ai_path)
        layout.addWidget(choose)
        layout.addWidget(QLabel("اتصال چندنفره در شبکه محلی (اختیاری)"))
        layout.addWidget(self.lan_ip)
        layout.addWidget(self.ai_status)
        layout.addStretch(1)
        layout.addWidget(start)
        layout.addWidget(note)

        panel = QWidget()
        panel.setLayout(layout)
        panel.setObjectName("panel")
        self.setCentralWidget(panel)
        self.setStyleSheet("""
            QMainWindow { background: #101820; }
            QWidget#panel { background: #172633; border: 1px solid #294454; border-radius: 18px; padding: 22px; }
            QLabel { color: #e7f2f7; font-size: 14px; }
            QLabel#title { color: #7de3c3; font-size: 30px; font-weight: 900; letter-spacing: 3px; }
            QLabel#subtitle, QLabel#note { color: #a9bfca; }
            QLabel#status { color: #7de3c3; padding: 8px; background: #203b42; border-radius: 8px; }
            QLineEdit { color: #e7f2f7; background: #0e1921; border: 1px solid #355467; border-radius: 8px; padding: 11px; }
            QPushButton { color: #eaf8f5; background: #29495a; border: 0; border-radius: 9px; padding: 12px; font-weight: 700; }
            QPushButton:hover { background: #37667a; }
            QPushButton#start { color: #10251f; background: #70dfb9; font-size: 17px; padding: 15px; }
            QPushButton#start:hover { background: #93f0d0; }
        """)

    def save_lan_ip(self):
        self.config["lan_ip"] = self.lan_ip.text().strip()
        write_config(self.config)

    def status_text(self) -> str:
        folder = self.config.get("ai_folder", "")
        if folder and Path(folder).is_dir():
            return "پوشه انتخاب شده است؛ اتصال مدل پس از مشخص‌شدن قالب پروژه هوش مصنوعی انجام می‌شود."
        return "هنوز پوشه‌ای برای هوش مصنوعی انتخاب نشده است."

    def choose_ai_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "انتخاب پوشه کامل هوش مصنوعی")
        if not folder:
            return
        self.config["ai_folder"] = folder
        write_config(self.config)
        self.ai_path.setText(folder)
        self.ai_status.setText(self.status_text())

    def start_game(self):
        try:
            if getattr(sys, "frozen", False):
                packaged_game = Path(sys.executable).parent / "game" / "NusCraft7Game.exe"
                if not packaged_game.is_file():
                    raise FileNotFoundError(f"فایل بازی پیدا نشد: {packaged_game}")
                subprocess.Popen([str(packaged_game)], cwd=str(packaged_game.parent), env=os.environ.copy())
            else:
                game_file = Path(__file__).with_name("game.py")
                subprocess.Popen([sys.executable, str(game_file)], cwd=str(game_file.parent), env=os.environ.copy())
        except OSError as exc:
            QMessageBox.critical(self, "خطا", f"اجرای بازی ناموفق بود:\n{exc}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window = Launcher()
    window.show()
    sys.exit(app.exec())
