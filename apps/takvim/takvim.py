import json
import sys
from pathlib import Path

from PyQt5.QtCore import QStandardPaths
from PyQt5.QtWidgets import (
    QApplication,
    QCalendarWidget,
    QInputDialog,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class Takvim(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Takvim")
        self.resize(600, 500)
        data_dir = Path(QStandardPaths.writableLocation(QStandardPaths.AppDataLocation))
        self.events_path = data_dir / "events.json"
        self.events = self.load_events()

        self.calendar = QCalendarWidget()
        self.calendar.selectionChanged.connect(self.show_events)
        self.event_list = QListWidget()
        add_button = QPushButton("Etkinlik Ekle")
        add_button.clicked.connect(self.add_event)

        layout = QVBoxLayout()
        layout.addWidget(self.calendar)
        layout.addWidget(self.event_list)
        layout.addWidget(add_button)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.show_events()

    def load_events(self):
        try:
            with self.events_path.open(encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict) or any(
                not isinstance(key, str)
                or not isinstance(value, list)
                or not all(isinstance(item, str) for item in value)
                for key, value in data.items()
            ):
                raise ValueError("Etkinlik dosyasının biçimi geçersiz.")
            return data
        except FileNotFoundError:
            return {}
        except (OSError, json.JSONDecodeError, ValueError) as error:
            QMessageBox.warning(
                self, "Etkinlikler yüklenemedi", f"Etkinlikler okunamadı: {error}"
            )
            return {}

    def save_events(self):
        try:
            self.events_path.parent.mkdir(parents=True, exist_ok=True)
            self.events_path.write_text(
                json.dumps(self.events, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as error:
            QMessageBox.critical(
                self, "Etkinlikler kaydedilemedi", f"Dosya yazılamadı: {error}"
            )

    def selected_date(self):
        return self.calendar.selectedDate().toString("yyyy-MM-dd")

    def show_events(self):
        self.event_list.clear()
        self.event_list.addItems(self.events.get(self.selected_date(), []))

    def add_event(self):
        title, accepted = QInputDialog.getText(
            self, "Etkinlik Ekle", f"{self.selected_date()} için etkinlik:"
        )
        if not accepted or not title.strip():
            return
        self.events.setdefault(self.selected_date(), []).append(title.strip())
        self.save_events()
        self.show_events()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Takvim()
    window.show()
    sys.exit(app.exec_())
