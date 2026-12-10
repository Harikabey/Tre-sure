import sys
from pathlib import Path

from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QTextEdit,
)


class NotDefteri(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dosya_yolu = None
        self.metin = QTextEdit()
        self.setCentralWidget(self.metin)
        self.setWindowTitle("Not Defteri")
        self.resize(760, 520)
        self.metin.document().modificationChanged.connect(self._basligi_guncelle)
        self._menu_olustur()
        self._basligi_guncelle()

    def _menu_olustur(self):
        dosya_menu = self.menuBar().addMenu("Dosya")
        islemler = (
            ("Yeni", self.yeni, "Ctrl+N"),
            ("Aç...", self.ac, "Ctrl+O"),
            ("Kaydet", self.kaydet, "Ctrl+S"),
            ("Farklı Kaydet...", self.farkli_kaydet, "Ctrl+Shift+S"),
        )
        for baslik, islev, kisayol in islemler:
            eylem = QAction(baslik, self)
            eylem.setShortcut(kisayol)
            eylem.triggered.connect(islev)
            dosya_menu.addAction(eylem)
        dosya_menu.addSeparator()
        cikis = QAction("Çıkış", self)
        cikis.triggered.connect(self.close)
        dosya_menu.addAction(cikis)

    def _basligi_guncelle(self, *_):
        ad = Path(self.dosya_yolu).name if self.dosya_yolu else "Adsız"
        degisti = self.metin.document().isModified()
        self.setWindowTitle(f"{'*' if degisti else ''}{ad} - Not Defteri")

    def _kaydetmeden_devam(self):
        if not self.metin.document().isModified():
            return True
        secim = QMessageBox.question(
            self,
            "Kaydedilmemiş değişiklikler",
            "Değişiklikleri kaydetmek istiyor musunuz?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
            QMessageBox.Save,
        )
        if secim == QMessageBox.Save:
            return self.kaydet()
        return secim == QMessageBox.Discard

    def yeni(self):
        if not self._kaydetmeden_devam():
            return
        self.dosya_yolu = None
        self.metin.clear()
        self.metin.document().setModified(False)
        self._basligi_guncelle()

    def ac(self):
        if not self._kaydetmeden_devam():
            return
        yol, _ = QFileDialog.getOpenFileName(
            self, "Metin dosyası aç", "", "Metin dosyaları (*.txt);;Tüm dosyalar (*)"
        )
        if not yol:
            return
        try:
            icerik = Path(yol).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as hata:
            QMessageBox.critical(self, "Açılamadı", f"Dosya açılamadı:\n{hata}")
            return
        self.metin.setPlainText(icerik)
        self.metin.document().setModified(False)
        self.dosya_yolu = yol
        self._basligi_guncelle()

    def kaydet(self):
        if not self.dosya_yolu:
            return self.farkli_kaydet()
        return self._dosyaya_yaz(self.dosya_yolu)

    def farkli_kaydet(self):
        yol, _ = QFileDialog.getSaveFileName(
            self,
            "Metin dosyasını kaydet",
            self.dosya_yolu or "",
            "Metin dosyaları (*.txt);;Tüm dosyalar (*)",
        )
        if not yol:
            return False
        return self._dosyaya_yaz(yol)

    def _dosyaya_yaz(self, yol):
        try:
            Path(yol).write_text(self.metin.toPlainText(), encoding="utf-8")
        except OSError as hata:
            QMessageBox.critical(self, "Kaydedilemedi", f"Dosya kaydedilemedi:\n{hata}")
            return False
        self.dosya_yolu = yol
        self.metin.document().setModified(False)
        self._basligi_guncelle()
        return True

    def closeEvent(self, event):
        if self._kaydetmeden_devam():
            event.accept()
        else:
            event.ignore()


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = NotDefteri()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
