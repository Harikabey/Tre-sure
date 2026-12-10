import ast
import math
import operator
import sys

from PyQt5.QtWidgets import (
    QApplication,
    QGridLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QWidget,
)
from PyQt5.QtCore import Qt


ISLEMLER = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def hesapla(ifade):
    agac = ast.parse(ifade, mode="eval")

    def deger_dugum(dugum):
        if isinstance(dugum, ast.Expression):
            return deger_dugum(dugum.body)
        if isinstance(dugum, ast.Constant) and type(dugum.value) in (int, float):
            return dugum.value
        if isinstance(dugum, ast.BinOp) and type(dugum.op) in ISLEMLER:
            return ISLEMLER[type(dugum.op)](
                deger_dugum(dugum.left), deger_dugum(dugum.right)
            )
        if isinstance(dugum, ast.UnaryOp) and type(dugum.op) in ISLEMLER:
            return ISLEMLER[type(dugum.op)](deger_dugum(dugum.operand))
        raise ValueError("Yalnızca sayılar ve +, -, *, / işlemleri kullanılabilir.")

    sonuc = deger_dugum(agac)
    if isinstance(sonuc, float) and not math.isfinite(sonuc):
        raise ValueError("Sonuç sonlu bir sayı olmalıdır.")
    return sonuc


class HesapMakinesi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hesap Makinesi")
        self.setFixedSize(300, 360)
        merkez = QWidget()
        duzen = QGridLayout(merkez)
        self.ekran = QLineEdit()
        self.ekran.setAlignment(Qt.AlignRight)
        self.ekran.setMinimumHeight(42)
        self.ekran.returnPressed.connect(self.sonucu_goster)
        duzen.addWidget(self.ekran, 0, 0, 1, 4)

        dugmeler = [
            ("7", "8", "9", "/"),
            ("4", "5", "6", "*"),
            ("1", "2", "3", "-"),
            ("0", ".", "=", "+"),
        ]
        for satir, grup in enumerate(dugmeler, start=1):
            for sutun, metin in enumerate(grup):
                duzen.addWidget(
                    self._dugme(metin), satir, sutun
                )
        duzen.addWidget(self._dugme("C"), 5, 0, 1, 2)
        duzen.addWidget(self._dugme("⌫"), 5, 2, 1, 2)
        self.setCentralWidget(merkez)

    def _dugme(self, metin):
        dugme = QPushButton(metin)
        dugme.setMinimumHeight(48)
        dugme.clicked.connect(lambda: self.dugmeye_bas(metin))
        return dugme

    def dugmeye_bas(self, metin):
        if metin == "=":
            self.sonucu_goster()
        elif metin == "C":
            self.ekran.clear()
        elif metin == "⌫":
            self.ekran.backspace()
        else:
            self.ekran.insert(metin)

    def sonucu_goster(self):
        try:
            self.ekran.setText(str(hesapla(self.ekran.text())))
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as hata:
            QMessageBox.warning(self, "Hesaplanamadı", str(hata))


def main():
    uygulama = QApplication(sys.argv)
    uygulama.setStyle("Fusion")
    pencere = HesapMakinesi()
    pencere.show()
    sys.exit(uygulama.exec_())


if __name__ == "__main__":
    main()
