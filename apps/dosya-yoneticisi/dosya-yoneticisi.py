import shutil
import sys
from pathlib import Path

from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DosyaYoneticisi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dosya Yöneticisi")
        self.resize(720, 500)
        merkez = QWidget()
        ana_duzen = QVBoxLayout(merkez)
        yol_duzeni = QHBoxLayout()
        self.yol = QLineEdit(str(Path.home()))
        self.yol.returnPressed.connect(self.dizini_ac)
        git = QPushButton("Git")
        git.clicked.connect(self.dizini_ac)
        yol_duzeni.addWidget(self.yol)
        yol_duzeni.addWidget(git)
        ana_duzen.addLayout(yol_duzeni)

        self.liste = QListWidget()
        self.liste.itemDoubleClicked.connect(self.oge_ac)
        ana_duzen.addWidget(self.liste)

        dugme_duzeni = QHBoxLayout()
        self.kopyala_dugmesi = QPushButton("Dosyayı kopyala...")
        self.sil_dugmesi = QPushButton("Dosyayı sil")
        yenile = QPushButton("Yenile")
        self.kopyala_dugmesi.clicked.connect(self.dosyayi_kopyala)
        self.sil_dugmesi.clicked.connect(self.dosyayi_sil)
        yenile.clicked.connect(self.listele)
        self.liste.currentItemChanged.connect(
            lambda *_: self._dugmeleri_guncelle()
        )
        dugme_duzeni.addWidget(self.kopyala_dugmesi)
        dugme_duzeni.addWidget(self.sil_dugmesi)
        dugme_duzeni.addWidget(yenile)
        ana_duzen.addLayout(dugme_duzeni)
        self.setCentralWidget(merkez)
        self.dizini_ac()

    def dizini_ac(self):
        yol = Path(self.yol.text()).expanduser()
        if not yol.is_dir():
            QMessageBox.warning(self, "Geçersiz klasör", "Bu klasör bulunamadı.")
            return
        self.yol.setText(str(yol.resolve()))
        self.listele()

    def listele(self):
        klasor = Path(self.yol.text())
        try:
            ogeler = sorted(
                klasor.iterdir(),
                key=lambda oge: (not oge.is_dir(), oge.name.casefold()),
            )
        except OSError as hata:
            QMessageBox.critical(self, "Klasör okunamadı", str(hata))
            return
        self.liste.clear()
        for oge in ogeler:
            simge = "[Klasör]" if oge.is_dir() else "[Dosya]"
            satir = QListWidgetItem(f"{simge}  {oge.name}")
            satir.setData(Qt.UserRole, str(oge))
            self.liste.addItem(satir)
        self.setWindowTitle(f"{klasor} - Dosya Yöneticisi")
        self._dugmeleri_guncelle()

    def _secili_yol(self):
        oge = self.liste.currentItem()
        return Path(oge.data(Qt.UserRole)) if oge else None

    def _dugmeleri_guncelle(self):
        oge = self._secili_yol()
        dosya_secili = oge is not None and oge.is_file()
        self.kopyala_dugmesi.setEnabled(dosya_secili)
        self.sil_dugmesi.setEnabled(dosya_secili)

    def oge_ac(self, oge):
        yol = Path(oge.data(Qt.UserRole))
        if yol.is_dir():
            self.yol.setText(str(yol))
            self.listele()
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(yol)))

    def dosyayi_kopyala(self):
        kaynak = self._secili_yol()
        if not kaynak or not kaynak.is_file():
            return
        hedef, _ = QFileDialog.getSaveFileName(
            self, "Kopyanın konumunu seç", str(kaynak.parent / kaynak.name)
        )
        if not hedef:
            return
        if Path(hedef).resolve() == kaynak.resolve():
            QMessageBox.information(self, "Kopyalama", "Kaynak ve hedef aynı dosya.")
            return
        if Path(hedef).exists():
            secim = QMessageBox.question(
                self,
                "Dosyanın üzerine yaz",
                f'"{hedef}" zaten var. Üzerine yazılsın mı?',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if secim != QMessageBox.Yes:
                return
        try:
            shutil.copy2(kaynak, hedef)
        except OSError as hata:
            QMessageBox.critical(self, "Kopyalanamadı", str(hata))
            return
        self.listele()

    def dosyayi_sil(self):
        kaynak = self._secili_yol()
        if not kaynak or not kaynak.is_file():
            return
        secim = QMessageBox.question(
            self,
            "Dosyayı sil",
            f'"{kaynak.name}" dosyası kalıcı olarak silinsin mi?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if secim != QMessageBox.Yes:
            return
        try:
            kaynak.unlink()
        except OSError as hata:
            QMessageBox.critical(self, "Silinemedi", str(hata))
            return
        self.listele()


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = DosyaYoneticisi()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
