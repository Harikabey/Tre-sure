import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class Tarayici(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tarayıcı")
        self.resize(640, 140)
        merkez = QWidget()
        duzen = QVBoxLayout(merkez)
        satir = QHBoxLayout()
        self.adres = QLineEdit()
        self.adres.setPlaceholderText("Web adresi girin (ör. https://example.com)")
        self.adres.returnPressed.connect(self.ac)
        git = QPushButton("Aç")
        git.clicked.connect(self.ac)
        satir.addWidget(self.adres)
        satir.addWidget(git)
        duzen.addLayout(satir)
        self.setCentralWidget(merkez)

    def ac(self):
        adres = self.adres.text().strip()
        if not adres:
            return
        if "://" not in adres:
            adres = f"https://{adres}"
        url = QUrl.fromUserInput(adres)
        if url.scheme().lower() not in ("http", "https") or not url.host():
            QMessageBox.warning(
                self, "Geçersiz adres", "Yalnızca http:// ve https:// adresleri açılabilir."
            )
            return
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(
                self,
                "Tarayıcı açılamadı",
                "Bağlantı sistemin varsayılan tarayıcısında açılamadı.",
            )


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = Tarayici()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
