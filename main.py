from PyQt6.QtCore import QTimerEvent, Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel
import sys
import subprocess
import threading

app = QApplication(sys.argv)

class MainWindow(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.show()
        self.setWindowTitle('ColorfulTerminal')
        self.output = QLabel()
        self.timer_id = self.startTimer(1, Qt.TimerType.CoarseTimer)
        self.process = subprocess.Popen(['/bin/ls'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.stdout_thread = None
        self.outchar = b''
        self.setCentralWidget(self.output)

    def stdout_thread_func(self):
        self.outchar = self.process.stdout.read(1)
    
    def timerEvent(self, a0: QTimerEvent | None) -> None:
        if self.process.returncode == None:
            if self.stdout_thread == None:
                self.stdout_thread = threading.Thread(target=self.stdout_thread_func)
                self.stdout_thread.start()
            else:
                if not self.stdout_thread.is_alive():
                    self.output.setText(self.output.text()+self.outchar.decode('latin-1'))
                    self.stdout_thread = None
            if type(a0) == QTimerEvent:
                return a0.accept()
        else:
            self.killTimer(self.timer_id)
        return None

window = MainWindow()
app.exec()