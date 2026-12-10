import json
import sys
from pathlib import Path

from PyQt5.QtCore import QTime
from PyQt5.QtWidgets import (
    QApplication,
    QCalendarWidget,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)


class Takvim(QMainWindow):
    def __init__(self):
        super().__init__()
        self.veri_yolu = Path.home() / ".tre-sure" / "takvim-etkinlikleri.json"
        self.etkinlikler = {}
        self.setWindowTitle("Takvim")
        self.resize(640, 500)

        merkez = QWidget()
        duzen = QVBoxLayout(merkez)
        self.takvim = QCalendarWidget()
        self.liste = QListWidget()
        self.etkinlik_ekle = QPushButton("Etkinlik ekle...")
        duzen.addWidget(self.takvim)
        duzen.addWidget(QLabel("Seçili günün etkinlikleri:"))
        duzen.addWidget(self.liste)
        duzen.addWidget(self.etkinlik_ekle)
        self.setCentralWidget(merkez)

        self.takvim.selectionChanged.connect(self.listeyi_guncelle)
        self.etkinlik_ekle.clicked.connect(self.etkinlik_ekle_dialogu)
        self._yukle()
        self.listeyi_guncelle()

    def _yukle(self):
        if not self.veri_yolu.exists():
            return
        try:
            veri = json.loads(self.veri_yolu.read_text(encoding="utf-8"))
            if not isinstance(veri, dict) or any(
                not isinstance(gun, str)
                or not isinstance(kayitlar, list)
                or any(
                    not isinstance(kayit, dict)
                    or not isinstance(kayit.get("saat"), str)
                    or not isinstance(kayit.get("baslik"), str)
                    for kayit in kayitlar
                )
                for gun, kayitlar in veri.items()
            ):
                raise ValueError("Etkinlik dosyasının biçimi geçersiz.")
            self.etkinlikler = veri
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as hata:
            QMessageBox.warning(self, "Takvim verisi okunamadı", str(hata))

    def _kaydet(self):
        try:
            self.veri_yolu.parent.mkdir(parents=True, exist_ok=True)
            self.veri_yolu.write_text(
                json.dumps(self.etkinlikler, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as hata:
            QMessageBox.critical(
                self, "Etkinlik kaydedilemedi", f"Takvim verisi yazılamadı:\n{hata}"
            )
            return False
        return True

    def listeyi_guncelle(self):
        gun = self.takvim.selectedDate().toString("yyyy-MM-dd")
        kayitlar = sorted(
            self.etkinlikler.get(gun, []), key=lambda kayit: kayit["saat"]
        )
        self.liste.clear()
        for kayit in kayitlar:
            self.liste.addItem(f'{kayit["saat"]}  {kayit["baslik"]}')

    def etkinlik_ekle_dialogu(self):
        baslik, tamam = QInputDialog.getText(
            self, "Etkinlik ekle", "Etkinlik adı:"
        )
        if not tamam or not baslik.strip():
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Etkinlik saati")
        duzen = QFormLayout(dialog)
        saat = QTimeEdit(QTime.currentTime())
        saat.setDisplayFormat("HH:mm")
        duzen.addRow("Saat:", saat)
        dugmeler = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        dugmeler.accepted.connect(dialog.accept)
        dugmeler.rejected.connect(dialog.reject)
        duzen.addRow(dugmeler)
        if dialog.exec_() != QDialog.Accepted:
            return

        gun = self.takvim.selectedDate().toString("yyyy-MM-dd")
        kayitlar = self.etkinlikler.setdefault(gun, [])
        kayitlar.append(
            {"saat": saat.time().toString("HH:mm"), "baslik": baslik.strip()}
        )
        if self._kaydet():
            self.listeyi_guncelle()
        else:
            kayitlar.pop()
            if not kayitlar:
                del self.etkinlikler[gun]


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = Takvim()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
