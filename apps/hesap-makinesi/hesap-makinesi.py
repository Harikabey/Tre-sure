import ast
import math
import operator
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QGridLayout,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QWidget,
)


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}


def calculate(expression):
    if not expression.strip() or len(expression) > 200:
        raise ValueError("Geçerli bir işlem girin.")
    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))
        raise ValueError("Desteklenmeyen işlem.")

    result = evaluate(tree)
    if not isinstance(result, (int, float)):
        raise ValueError("Sonuç bir sayı değil.")
    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("Sonuç sonlu bir sayı olmalı.")
    return result


class HesapMakinesi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hesap Makinesi")
        self.setFixedSize(300, 360)
        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignRight)
        self.display.returnPressed.connect(self.equals)

        layout = QGridLayout()
        layout.addWidget(self.display, 0, 0, 1, 4)
        keys = [
            ("7", "8", "9", "/"),
            ("4", "5", "6", "*"),
            ("1", "2", "3", "-"),
            ("0", ".", "=", "+"),
            ("(", ")", "%", "C"),
        ]
        for row, values in enumerate(keys, start=1):
            for column, value in enumerate(values):
                button = QPushButton(value)
                button.clicked.connect(lambda checked=False, key=value: self.press(key))
                layout.addWidget(button, row, column)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def press(self, key):
        if key == "C":
            self.display.clear()
        elif key == "=":
            self.equals()
        else:
            self.display.insert(key)

    def equals(self):
        try:
            result = calculate(self.display.text())
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
            self.display.setText(f"Hata: {error}")
            return
        self.display.setText(str(result))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HesapMakinesi()
    window.show()
    sys.exit(app.exec_())
