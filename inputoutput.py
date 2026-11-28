from PyQt6.QtWidgets import QTextEdit, QPlainTextEdit, QLabel
from PyQt6.QtGui import QFocusEvent, QKeyEvent, QTextCursor
from PyQt6.QtCore import Qt
import os
from PIL import Image, ImageDraw, ImageFont

class Output(QTextEdit):
    def __init__(self, parent) -> None:
        super().__init__(None, parent)
        self.mw = parent

        font = self.font()
        font.setFamily('monospace')
        self.setFont(font)
        self.setWordWrapMode(self.wordWrapMode().WrapAnywhere)

        self.setStyleSheet('background-color: black')
    def focusInEvent(self, e: QFocusEvent | None) -> None:
        self.mw.input.setFocus(Qt.FocusReason.MouseFocusReason)
        return super().focusInEvent(e)

class IOutput(QLabel):
    def __init__(self, /, parent) -> None:
        super().__init__()
        self.mw = parent
        self.char_size = (80, 20)
        self.font_size = 15
        self.monospace_font = ImageFont.truetype('./font/terminal.ttf', self.font_size)
        self.current_position = [0, 0]

        self.image = Image.new('RGBA', (10, 10), (0, 0, 0, 255))
        self.draw = ImageDraw.ImageDraw(self.image)

        self.pixel_size = (int(self.draw.textlength('a'*self.char_size[0], font=self.monospace_font)), int(self.monospace_font.size*self.char_size[1]))
        self.image = self.image.resize(self.pixel_size, 0)
        self.draw = ImageDraw.ImageDraw(self.image)

        self.draw.text((0, 0), 'abcdefghijklmnopqrst', fill=(255, 255, 255, 255), font=self.monospace_font)
        self.setPixmap(self.image.toqpixmap())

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