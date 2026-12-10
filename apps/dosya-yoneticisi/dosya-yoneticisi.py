import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class DosyaYoneticisi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dosya Yöneticisi")
        self.resize(800, 520)
        self.location = QLineEdit(str(Path.home()))
        self.location.returnPressed.connect(self.navigate)
        go_button = QPushButton("Git")
        go_button.clicked.connect(self.navigate)
        up_button = QPushButton("Üst Klasör")
        up_button.clicked.connect(self.go_up)
        top = QHBoxLayout()
        top.addWidget(self.location)
        top.addWidget(go_button)
        top.addWidget(up_button)

        self.listing = QTreeWidget()
        self.listing.setHeaderLabels(["Ad", "Tür", "Boyut", "Değiştirilme"])
        self.listing.itemDoubleClicked.connect(self.open_item)

        copy_button = QPushButton("Kopyala...")
        copy_button.clicked.connect(self.copy_item)
        delete_button = QPushButton("Sil...")
        delete_button.clicked.connect(self.delete_item)
        refresh_button = QPushButton("Yenile")
        refresh_button.clicked.connect(self.refresh)
        actions = QHBoxLayout()
        actions.addWidget(copy_button)
        actions.addWidget(delete_button)
        actions.addWidget(refresh_button)

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.listing)
        layout.addLayout(actions)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.refresh()

    def navigate(self):
        path = Path(self.location.text()).expanduser()
        if not path.is_dir():
            QMessageBox.warning(
                self, "Klasör bulunamadı", f"Geçerli bir klasör değil:\n{path}"
            )
            return
        self.location.setText(str(path.resolve()))
        self.refresh()

    def go_up(self):
        current = Path(self.location.text())
        parent = current.parent
        self.location.setText(str(parent))
        self.refresh()

    def refresh(self):
        current = Path(self.location.text()).expanduser()
        self.listing.clear()
        try:
            entries = sorted(
                current.iterdir(),
                key=lambda item: (not item.is_dir(), item.name.casefold()),
            )
            for path in entries:
                try:
                    info = path.lstat()
                    is_directory = path.is_dir() and not path.is_symlink()
                    kind = "Klasör" if is_directory else "Dosya"
                    size = "" if is_directory else str(info.st_size)
                    modified = datetime.fromtimestamp(info.st_mtime).strftime(
                        "%Y-%m-%d %H:%M"
                    )
                    item = QTreeWidgetItem([path.name, kind, size, modified])
                    item.setData(0, Qt.UserRole, str(path))
                    self.listing.addTopLevelItem(item)
                except OSError as error:
                    QMessageBox.warning(
                        self, "Öğe okunamadı", f"{path}: {error}"
                    )
        except OSError as error:
            QMessageBox.critical(self, "Klasör açılamadı", str(error))

    def selected_path(self):
        items = self.listing.selectedItems()
        return Path(items[0].data(0, Qt.UserRole)) if items else None

    def open_item(self, item, column):
        path = Path(item.data(0, Qt.UserRole))
        if path.is_dir() and not path.is_symlink():
            self.location.setText(str(path))
            self.refresh()

    def copy_item(self):
        source = self.selected_path()
        if source is None:
            QMessageBox.information(self, "Kopyalama", "Önce bir öğe seçin.")
            return
        destination_dir = QFileDialog.getExistingDirectory(self, "Hedef Klasörü Seç")
        if not destination_dir:
            return
        destination_dir = Path(destination_dir)
        destination = destination_dir / source.name
        if source.is_dir() and not source.is_symlink():
            try:
                source_path = str(source.resolve())
                target_path = str(destination_dir.resolve())
                if os.path.commonpath((source_path, target_path)) == source_path:
                    QMessageBox.warning(
                        self,
                        "Kopyalanamadı",
                        "Bir klasörü kendi içine kopyalayamazsınız.",
                    )
                    return
            except ValueError:
                pass
        if destination.exists() or destination.is_symlink():
            QMessageBox.warning(
                self, "Kopyalanamadı", f"Hedef zaten var:\n{destination}"
            )
            return
        try:
            if source.is_dir() and not source.is_symlink():
                shutil.copytree(source, destination, symlinks=True)
            else:
                shutil.copy2(source, destination, follow_symlinks=False)
        except OSError as error:
            QMessageBox.critical(self, "Kopyalama başarısız", str(error))
            return
        self.refresh()

    def delete_item(self):
        path = self.selected_path()
        if path is None:
            QMessageBox.information(self, "Silme", "Önce bir öğe seçin.")
            return
        answer = QMessageBox.question(
            self,
            "Silme Onayı",
            f"Bu öğeyi kalıcı olarak silmek istiyor musunuz?\n{path}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
        except OSError as error:
            QMessageBox.critical(self, "Silme başarısız", str(error))
            return
        self.refresh()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DosyaYoneticisi()
    window.show()
    sys.exit(app.exec_())
