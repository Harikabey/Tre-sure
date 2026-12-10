import getpass
import shlex
import sys
from datetime import datetime
from pathlib import Path

from PyQt5.QtGui import QTextCursor
from PyQt5.QtWidgets import (
    QApplication,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


YARDIM = """Kullanılabilir komutlar:
  pwd                 Geçerli klasörü göster
  ls [klasör]         Klasör içeriğini listele
  cd [klasör]         Klasör değiştir (argümansız: ana klasör)
  cat <dosya>         Metin dosyasını göster
  echo <metin>        Metni yazdır
  date                Tarih ve saati göster
  whoami              Kullanıcı adını göster
  clear               Ekranı temizle
  help                Bu yardımı göster

Komutlar yerleşiktir; kabuk yönlendirmeleri ve diğer komutlar çalıştırılmaz."""


class Terminal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.gecerli_klasor = Path.home()
        self.setWindowTitle("Terminal")
        self.resize(760, 480)
        merkez = QWidget()
        duzen = QVBoxLayout(merkez)
        self.cikti = QTextEdit()
        self.cikti.setReadOnly(True)
        self.komut = QLineEdit()
        self.komut.setPlaceholderText("Komut yazın (yardım için: help)")
        self.komut.returnPressed.connect(self.komutu_calistir)
        duzen.addWidget(self.cikti)
        duzen.addWidget(self.komut)
        self.setCentralWidget(merkez)
        self._yaz("Tre-sure Terminali — kullanılabilir komutlar için help yazın.\n")

    def _yaz(self, metin):
        self.cikti.moveCursor(QTextCursor.End)
        self.cikti.insertPlainText(metin)
        self.cikti.ensureCursorVisible()

    def _yol(self, girdi):
        yol = Path(girdi).expanduser()
        return yol if yol.is_absolute() else self.gecerli_klasor / yol

    def komutu_calistir(self):
        satir = self.komut.text()
        self.komut.clear()
        self._yaz(f"{self.gecerli_klasor}> {satir}\n")
        try:
            parcalar = shlex.split(satir)
        except ValueError as hata:
            self._yaz(f"Hata: {hata}\n")
            return
        if not parcalar:
            return

        komut, *argumanlar = parcalar
        try:
            if komut == "pwd" and not argumanlar:
                sonuc = f"{self.gecerli_klasor}\n"
            elif komut == "ls" and len(argumanlar) <= 1:
                klasor = self._yol(argumanlar[0]) if argumanlar else self.gecerli_klasor
                if klasor.is_file():
                    sonuc = f"{klasor.name}\n"
                elif klasor.is_dir():
                    sonuc = "".join(
                        f"{'[Klasör]' if oge.is_dir() else '[Dosya]'}  {oge.name}\n"
                        for oge in sorted(klasor.iterdir(), key=lambda oge: oge.name.casefold())
                    )
                else:
                    raise FileNotFoundError(f"Klasör bulunamadı: {klasor}")
            elif komut == "cd" and len(argumanlar) <= 1:
                hedef = self._yol(argumanlar[0]) if argumanlar else Path.home()
                if not hedef.is_dir():
                    raise NotADirectoryError(f"Klasör bulunamadı: {hedef}")
                self.gecerli_klasor = hedef.resolve()
                sonuc = ""
            elif komut == "cat" and len(argumanlar) == 1:
                sonuc = self._yol(argumanlar[0]).read_text(encoding="utf-8")
                if not sonuc.endswith("\n"):
                    sonuc += "\n"
            elif komut == "echo":
                sonuc = f'{" ".join(argumanlar)}\n'
            elif komut == "date" and not argumanlar:
                sonuc = f"{datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}\n"
            elif komut == "whoami" and not argumanlar:
                sonuc = f"{getpass.getuser()}\n"
            elif komut == "help" and not argumanlar:
                sonuc = f"{YARDIM}\n"
            elif komut == "clear" and not argumanlar:
                self.cikti.clear()
                return
            else:
                sonuc = f"Bilinmeyen komut veya hatalı argüman: {komut}. help yazın.\n"
        except (OSError, UnicodeError) as hata:
            sonuc = f"Hata: {hata}\n"
        self._yaz(sonuc)


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = Terminal()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
