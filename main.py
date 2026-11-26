from PyQt6.QtCore import QTimerEvent, Qt
from PyQt6.QtGui import QCloseEvent, QKeyEvent
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel
import sys
import subprocess
import threading
import pty
import select
import os

app = QApplication(sys.argv)

class MainWindow(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.show()
        self.setWindowTitle('ColorfulTerminal')
        self.output = QLabel()
        self.timer_id = self.startTimer(1, Qt.TimerType.CoarseTimer)
        mo, so = pty.openpty()
        me, se = pty.openpty()
        mi, si = pty.openpty()
        self.masters = [mo, me, mi]

        self.process = subprocess.Popen(['/bin/sh'], stdin=si, stdout=so, stderr=se, close_fds=True, bufsize=1)
        self.stdout_thread = None
        self.textout = b''
        self.setCentralWidget(self.output)

    def stdout_thread_func(self):
        r, _, _ = select.select(self.masters[:2], [], [], 0.04)
        if self.masters[0] in r:
            self.textout = os.read(self.masters[0], 512)
        if self.masters[1] in r:
            self.textout += os.read(self.masters[1], 512)

    def closeEvent(self, a0: QCloseEvent | None) -> None:
        if self.process.returncode == None:
            self.process.terminate()
            try:
                self.process.wait(0.5)
            except subprocess.TimeoutExpired:
                self.process.kill()

        return super().closeEvent(a0)

    def keyPressEvent(self, a0: QKeyEvent | None) -> None:
        if type(a0) == QKeyEvent:
            match a0.key():
                case 16777220:
                    os.write(self.masters[2], b'\n')
                    self.textout = b'\n'
                case _:
                    os.write(self.masters[2], a0.key().to_bytes(1).lower())
                    self.textout = a0.key().to_bytes(1).lower()
        return super().keyPressEvent(a0)
    
    def timerEvent(self, a0: QTimerEvent | None) -> None:
        if self.process.returncode == None:
            if self.stdout_thread == None:
                self.stdout_thread = threading.Thread(target=self.stdout_thread_func)
                self.stdout_thread.start()
            else:
                if not self.stdout_thread.is_alive() and self.textout != b'':
                    self.output.setText(self.output.text()+self.textout.decode('latin-1'))
                    self.textout = b''
                    self.stdout_thread = None
            if type(a0) == QTimerEvent:
                return a0.accept()
        else:
            self.killTimer(self.timer_id)
            sys.exit(0)
        return None

window = MainWindow()
app.exec()