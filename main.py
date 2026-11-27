from PyQt6.QtCore import QTimerEvent, Qt, QSize
from PyQt6.QtGui import QCloseEvent, QFocusEvent, QKeyEvent, QTextCursor, QTextCharFormat, QFont, QBrush, QColor
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QTextEdit, QPlainTextEdit, QHBoxLayout
import sys, subprocess, threading
import pty, select, os, struct, fcntl, termios
import colorama
from typing import Literal

app = QApplication(sys.argv)
default_color = 'white'

class Output(QTextEdit):
    def __init__(self, parent: MainWindow) -> None:
        super().__init__(None, parent)
        self.mw = parent
        self.setStyleSheet('background-color: black')
    def focusInEvent(self, e: QFocusEvent | None) -> None:
        self.mw.input.setFocus(Qt.FocusReason.MouseFocusReason)
        return super().focusInEvent(e)

class Input(QPlainTextEdit):
    def __init__(self, parent: MainWindow) -> None:
        self.mw = parent
        super().__init__('', parent)
    def keyPressEvent(self, a0: QKeyEvent | None) -> None:
        if type(a0) == QKeyEvent:
            match a0.key():
                case Qt.Key.Key_Backspace:
                    if self.mw.terminal_mode == 'cooked' and self.mw.textin != b'':
                        self.mw.textin = self.mw.textin[:-1]
                        cursor = self.mw.output.textCursor()
                        cursor.movePosition(QTextCursor.MoveOperation.End)
                        cursor.deletePreviousChar()
                    elif self.mw.terminal_mode == 'raw':
                        os.write(self.mw.masters[2], b'\b')
                case _:
                    return super().keyPressEvent(a0)

class MainWindow(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.show()
        self.setWindowTitle('ColorfulTerminal')

        self.terminal_mode: Literal['raw', 'cooked'] = 'cooked'
        self.output = Output(parent=self)
        self.term_size = (20, 20)
        self.output.setReadOnly(True)
        self.input = Input(parent=self)
        self.input.textChanged.connect(self.text_inputted)
        self.input.setMaximumSize(QSize(0, 0))
        self.timer_id = self.startTimer(1, Qt.TimerType.CoarseTimer)
        mo, so = pty.openpty()
        me, se = pty.openpty()
        mi, si = pty.openpty()
        fcntl.ioctl(mo, termios.TIOCSWINSZ, struct.pack('HHHH', self.term_size[0], self.term_size[1], 0, 0))
        fcntl.ioctl(me, termios.TIOCSWINSZ, struct.pack('HHHH', self.term_size[0], self.term_size[1], 0, 0))
        fcntl.ioctl(mi, termios.TIOCSWINSZ, struct.pack('HHHH', self.term_size[0], self.term_size[1], 0, 0))
        self.masters = [mo, me, mi]

        env = os.environ.copy()
        self.process = subprocess.Popen(['/bin/sh'], stdin=si, stdout=so, stderr=se, close_fds=True, bufsize=1, env=env)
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
                cursor = QTextCursor(self.output.textCursor())
                cursor.movePosition(cursor.MoveOperation.End)
                f = QTextCharFormat()
                f.setFontWeight(QFont.Weight.DemiBold)
                f.setForeground(QBrush(QColor(default_color)))
                cursor.setCharFormat(f)
                cursor.insertText(self.textin.decode('latin-1'))
                self.textin = b''
                self.input.setPlainText('')
            else:
                if self.textin.endswith(b'\n'):
                    os.write(self.masters[2], self.textin)
                    self.stdout_thread = None
                    self.textin = b''
                cursor = QTextCursor(self.output.textCursor())
                cursor.movePosition(cursor.MoveOperation.End)
                f = QTextCharFormat()
                f.setFontWeight(QFont.Weight.DemiBold)
                f.setForeground(QBrush(QColor(default_color)))
                cursor.setCharFormat(f)
                if self.textin != b'':
                    cursor.insertText(chr(self.textin[-1]))
                self.input.setPlainText('')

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
                if self.textout != b'':
                    cursor = QTextCursor(self.output.textCursor())
                    cursor.movePosition(cursor.MoveOperation.End)
                    f = QTextCharFormat()
                    f.setFontWeight(QFont.Weight.DemiBold)
                    f.setForeground(QBrush(QColor(default_color)))
                    cursor.setCharFormat(f)
                    cursor.insertText(self.textout.decode('latin-1'))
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