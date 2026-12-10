import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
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
        self.resize(560, 160)
        self.address = QLineEdit()
        self.address.setPlaceholderText("https://example.com")
        self.address.returnPressed.connect(self.open_address)
        open_button = QPushButton("Varsayılan Tarayıcıda Aç")
        open_button.clicked.connect(self.open_address)
        row = QHBoxLayout()
        row.addWidget(self.address)
        row.addWidget(open_button)

        layout = QVBoxLayout()
        layout.addLayout(row)
        layout.addWidget(
            QLabel("Web sayfaları sistemin varsayılan tarayıcısında açılır.")
        )
        layout.addStretch()
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def open_address(self):
        text = self.address.text().strip()
        if not text:
            return
        if "://" not in text:
            text = f"https://{text}"
        url = QUrl(text)
        if url.scheme() not in ("http", "https") or not url.host():
            QMessageBox.warning(
                self,
                "Geçersiz adres",
                "Geçerli bir HTTP veya HTTPS adresi girin.",
            )
            return
        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(
                self, "Adres açılamadı", "Varsayılan tarayıcı başlatılamadı."
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Tarayici()
    window.show()
    sys.exit(app.exec_())
