from PyQt6.QtCore import QTimerEvent, Qt, QSize
from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout
import sys, subprocess, threading
import pty, select, os, struct, fcntl, termios
from typing import Literal
import ansi_escape
from inputoutput import *

app = QApplication(sys.argv)

class MainWindow(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.show()
        self.setWindowTitle('ColorfulTerminal')

        self.terminal_mode: Literal['raw', 'cooked'] = 'cooked'
        self.output = IOutput(parent=self)
        self.term_size = self.output.char_size
        self.input = Input(parent=self)
        self.input.textChanged.connect(self.text_inputted)
        self.input.setMaximumSize(QSize(0, 0))
        self.timer_id = self.startTimer(1, Qt.TimerType.CoarseTimer)
        self.writer = ansi_escape.TextWriter()
        mo, so = pty.openpty()
        mi, si = pty.openpty()
        fcntl.ioctl(mo, termios.TIOCSWINSZ, struct.pack('HHHH', self.term_size[1], self.term_size[0], 0, 0))
        fcntl.ioctl(mi, termios.TIOCSWINSZ, struct.pack('HHHH', self.term_size[1], self.term_size[0], 0, 0))
        self.masters = [mo, mo, mi]

        env = os.environ.copy()
        env['TERM'] = 'xterm-256color'
        self.process = subprocess.Popen([env['SHELL']], stdin=si, stdout=so, stderr=so, close_fds=True, bufsize=1, env=env)
        self.stdout_thread = None
        self.textout = b''
        self.textin = b''

        maincontainer = QWidget()
        mainbox = QHBoxLayout()
        mainbox.setContentsMargins(0, 0, 0, 0)
        maincontainer.setLayout(mainbox)
        mainbox.addWidget(self.output)
        mainbox.addWidget(self.input)
        self.setCentralWidget(maincontainer)

    def text_inputted(self):
        if self.input.toPlainText() != '':
            self.textin += self.input.toPlainText().encode()
            if self.terminal_mode == 'raw':
                os.write(self.masters[2], self.input.toPlainText().encode())
                self.stdout_thread = None
                for i in self.input.toPlainText():
                    self.output.write_character(i, self.output.default_foreground, self.output.default_background, False)
                    self.output.refresh()
                self.textin = b''
                self.input.setPlainText('')
            elif self.terminal_mode == 'cooked':
                if self.textin.endswith(b'\n'):
                    for i in range(len(self.textin)-1):
                        self.output.backspace()
                    os.write(self.masters[2], self.textin)
                    self.stdout_thread = None
                    self.textin = b''
                if self.textin != b'':
                    self.output.write_character(chr(self.textin[-1]), self.output.default_foreground, self.output.default_background, False)
                    self.output.refresh()
                    current_position = self.output.current_position
                    constants = self.output.constants
                    pixel_position = (current_position[0] * constants[0], current_position[1] * constants[1])
                    self.output.draw.rectangle((pixel_position[0], pixel_position[1], pixel_position[0] + constants[0], pixel_position[1] + constants[1]), fill=self.output.default_foreground)
                    self.output.refresh()
                self.input.setPlainText('')

    def stdout_thread_func(self):
        r, _, _ = select.select(self.masters[:1], [], [], 0.04)
        while self.masters[0] in r:
            self.textout += os.read(self.masters[0], 512)
            r, _, _ = select.select(self.masters[:1], [], [], 0.04)

    def closeEvent(self, a0: QCloseEvent | None) -> None:
        if self.process.returncode == None:
            self.process.terminate()
            try:
                self.process.wait(0.1)
            except subprocess.TimeoutExpired:
                self.process.kill()

        return super().closeEvent(a0)
    
    def timerEvent(self, a0: QTimerEvent | None) -> None:
        if self.process.returncode == None:
            if self.stdout_thread == None:
                self.stdout_thread = threading.Thread(target=self.stdout_thread_func)
                self.stdout_thread.start()
            else:
                if not self.stdout_thread.is_alive() and self.textout != b'':
                    self.writer.process_and_write(self.textout.decode('latin-1'), self.output, self.output.default_foreground, self.output.default_background)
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