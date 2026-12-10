import os
import shlex
import sys
from pathlib import Path

from PyQt5.QtCore import QProcess
from PyQt5.QtGui import QTextCursor
from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class Terminal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Terminal")
        self.resize(760, 480)
        self.cwd = Path.home()
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.command = QLineEdit()
        self.command.setPlaceholderText("Komut girin")
        self.command.returnPressed.connect(self.run_command)
        run_button = QPushButton("Çalıştır")
        run_button.clicked.connect(self.run_command)

        row = QHBoxLayout()
        row.addWidget(self.command)
        row.addWidget(run_button)
        layout = QVBoxLayout()
        layout.addWidget(self.output)
        layout.addLayout(row)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self.read_stdout)
        self.process.readyReadStandardError.connect(self.read_stderr)
        self.process.finished.connect(self.command_finished)
        self.process.errorOccurred.connect(self.process_error)
        self.run_button = run_button
        self.write(f"Çalışma dizini: {self.cwd}\n")

    def write(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text)
        self.output.ensureCursorVisible()

    def run_command(self):
        command = self.command.text().strip()
        if not command or self.process.state() != QProcess.NotRunning:
            return
        self.command.clear()
        self.write(f"\n{self.cwd} $ {command}\n")
        try:
            parts = shlex.split(command)
        except ValueError as error:
            self.write(f"Komut ayrıştırılamadı: {error}\n")
            return
        if parts and parts[0] == "cd":
            self.change_directory(parts)
            return

        if os.name == "nt":
            program = os.environ.get("COMSPEC", "cmd.exe")
            arguments = ["/c", command]
        else:
            program = "/bin/sh"
            arguments = ["-c", command]
        self.process.setWorkingDirectory(str(self.cwd))
        self.run_button.setEnabled(False)
        self.command.setEnabled(False)
        self.process.start(program, arguments)

    def change_directory(self, parts):
        if len(parts) > 2:
            self.write("Kullanım: cd [klasör]\n")
            return
        target = Path(parts[1]).expanduser() if len(parts) == 2 else Path.home()
        if not target.is_absolute():
            target = self.cwd / target
        if not target.is_dir():
            self.write(f"Klasör bulunamadı: {target}\n")
            return
        self.cwd = target.resolve()
        self.write(f"Çalışma dizini: {self.cwd}\n")

    def read_stdout(self):
        self.write(bytes(self.process.readAllStandardOutput()).decode(errors="replace"))

    def read_stderr(self):
        self.write(bytes(self.process.readAllStandardError()).decode(errors="replace"))

    def command_finished(self, exit_code, exit_status):
        self.read_stdout()
        self.read_stderr()
        self.write(f"\n[Çıkış kodu: {exit_code}]\n")
        self.run_button.setEnabled(True)
        self.command.setEnabled(True)
        self.command.setFocus()

    def process_error(self, error):
        self.write(f"\nKomut başlatılamadı: {self.process.errorString()}\n")
        self.run_button.setEnabled(True)
        self.command.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Terminal()
    window.show()
    sys.exit(app.exec_())
