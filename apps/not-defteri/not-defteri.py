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
        self.current_path = None
        self.text = QTextEdit()
        self.text.textChanged.connect(self.update_title)
        self.setCentralWidget(self.text)
        self.resize(760, 520)
        self.create_menu()
        self.update_title()

    def create_menu(self):
        menu = self.menuBar().addMenu("Dosya")
        for label, shortcut, callback in (
            ("Yeni", "Ctrl+N", self.new_file),
            ("Aç...", "Ctrl+O", self.open_file),
            ("Kaydet", "Ctrl+S", self.save_file),
            ("Farklı Kaydet...", "Ctrl+Shift+S", self.save_as),
        ):
            action = QAction(label, self)
            action.setShortcut(shortcut)
            action.triggered.connect(callback)
            menu.addAction(action)
        menu.addSeparator()
        close_action = QAction("Çıkış", self)
        close_action.triggered.connect(self.close)
        menu.addAction(close_action)

    def update_title(self):
        name = self.current_path.name if self.current_path else "Adsız"
        marker = " *" if self.text.document().isModified() else ""
        self.setWindowTitle(f"{name}{marker} - Not Defteri")

    def confirm_discard(self):
        if not self.text.document().isModified():
            return True
        answer = QMessageBox.question(
            self,
            "Kaydedilmemiş değişiklikler",
            "Değişiklikleri kaydetmek ister misiniz?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
            QMessageBox.Save,
        )
        if answer == QMessageBox.Save:
            return self.save_file()
        return answer == QMessageBox.Discard

    def new_file(self):
        if self.confirm_discard():
            self.current_path = None
            self.text.clear()
            self.text.document().setModified(False)
            self.update_title()

    def open_file(self):
        if not self.confirm_discard():
            return
        filename, _ = QFileDialog.getOpenFileName(
            self, "Dosya Aç", "", "Metin dosyaları (*.txt);;Tüm dosyalar (*)"
        )
        if not filename:
            return
        try:
            content = Path(filename).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            QMessageBox.critical(self, "Dosya açılamadı", str(error))
            return
        self.current_path = Path(filename)
        self.text.setPlainText(content)
        self.text.document().setModified(False)
        self.update_title()

    def save_file(self):
        if self.current_path is None:
            return self.save_as()
        return self.write_file(self.current_path)

    def save_as(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "Dosyayı Kaydet", "", "Metin dosyaları (*.txt);;Tüm dosyalar (*)"
        )
        if not filename:
            return False
        return self.write_file(Path(filename))

    def write_file(self, path):
        try:
            path.write_text(self.text.toPlainText(), encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Dosya kaydedilemedi", str(error))
            return False
        self.current_path = path
        self.text.document().setModified(False)
        self.update_title()
        return True

    def closeEvent(self, event):
        if self.confirm_discard():
            event.accept()
        else:
            event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NotDefteri()
    window.show()
    sys.exit(app.exec_())
