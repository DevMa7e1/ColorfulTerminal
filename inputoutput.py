from PyQt6.QtWidgets import QTextEdit, QPlainTextEdit
from PyQt6.QtGui import QFocusEvent, QKeyEvent, QTextCursor
from PyQt6.QtCore import Qt
import os

class Output(QTextEdit):
    def __init__(self, parent) -> None:
        super().__init__(None, parent)
        self.mw = parent
        self.setStyleSheet('background-color: black')
    def focusInEvent(self, e: QFocusEvent | None) -> None:
        self.mw.input.setFocus(Qt.FocusReason.MouseFocusReason)
        return super().focusInEvent(e)

class Input(QPlainTextEdit):
    def __init__(self, parent) -> None:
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