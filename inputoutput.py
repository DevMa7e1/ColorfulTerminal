from PyQt6.QtWidgets import QPlainTextEdit, QLabel
from PyQt6.QtGui import QFocusEvent, QKeyEvent
from PyQt6.QtCore import Qt
import os
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys
import numpy as np

if getattr(sys, 'frozen', False):
    application_path = Path(sys._MEIPASS) #type: ignore
else:
    application_path = Path(__file__).parent.absolute()

class IOutput(QLabel):
    def __init__(self, /, parent) -> None:
        super().__init__()
        self.mw = parent
        self.char_size = (110, 30)
        self.font_size = 15
        self.monospace_font = ImageFont.truetype(Path(__file__).parent.absolute().joinpath('font/terminal.ttf'), self.font_size)
        self.monospace_font_bold = ImageFont.truetype(Path(__file__).parent.absolute().joinpath('font/terminal-bold.ttf'), self.font_size)
        self.current_position = [0, 0]
        self.last_position = (0, 0)
        self.autowrap = True

        self.default_background = (0, 0, 0, 255)
        self.default_foreground = (255, 255, 255, 255)

        if application_path.joinpath('background.png').exists():
            self.background = Image.open(application_path.joinpath('background.png'))
            self.default_background = (0, 0, 0, 0)
        elif application_path.joinpath('background.jpg').exists():
            self.background = Image.open(application_path.joinpath('background.jpg'))
            self.default_background = (0, 0, 0, 0)
        else:
            self.background = None

        self.image = Image.new('RGBA', (10, 10), self.default_background)
        self.draw = ImageDraw.ImageDraw(self.image)

        ascent, descent = self.monospace_font.getmetrics()
        self.constants = (self.draw.textlength('a', font=self.monospace_font), self.monospace_font.size+descent)

        self.pixel_size = (int(self.constants[0]*self.char_size[0]), int(self.constants[1]*self.char_size[1]))
        self.image = self.image.resize(self.pixel_size, 0)
        self.draw = ImageDraw.ImageDraw(self.image)
        if self.background != None:
            self.background = self.background.resize(self.pixel_size)

        self.refresh()

    def focusInEvent(self, e: QFocusEvent | None) -> None:
            self.mw.input.setFocus(Qt.FocusReason.MouseFocusReason)
            return super().focusInEvent(e)

    def write_character(self, character: str, color: tuple[int, int, int, int], background: tuple[int, int, int, int], bold: bool):
        if self.current_position[1] >= self.char_size[1]:
            self.current_position[1] -= 1
            old = self.image.crop((0, self.constants[1], self.image.width, self.image.height))
            self.draw.rectangle((0, 0, self.image.width, self.image.height), self.default_background, width=0)
            self.image.paste(old, (0, 0))
            self.draw = ImageDraw.ImageDraw(self.image)
        if character == '\r':
            self.current_position[0] = 0
        elif character == '\n':
            self.current_position[1] += 1
            self.current_position[0] = 0
        else:
            pixel_position = (self.current_position[0] * self.constants[0], self.current_position[1] * self.constants[1])
            if not bold:
                self.draw.rectangle((pixel_position[0], pixel_position[1], pixel_position[0] + self.constants[0], pixel_position[1] + self.constants[1]), fill=background)
                self.draw.text(pixel_position, character, fill=color, font=self.monospace_font)
            else:
                self.draw.rectangle((pixel_position[0], pixel_position[1], pixel_position[0] + self.constants[0], pixel_position[1] + self.constants[1]), fill=background)
                self.draw.text(pixel_position, character, fill=color, font=self.monospace_font_bold)
            self.last_position = pixel_position
            self.current_position[0] += 1

            if self.current_position[0] >= self.char_size[0] and self.autowrap:
                self.current_position[0] = 0
                self.current_position[1] += 1
            if self.current_position[1] >= self.char_size[1]:
                self.current_position[1] -= 1
                old = self.image.crop((0, self.constants[1], self.image.width, self.image.height))
                self.draw.rectangle((0, 0, self.image.width, self.image.height), self.default_background, width=0)
                self.image.paste(old, (0, 0))
                self.draw = ImageDraw.ImageDraw(self.image)

    def go_to(self, x, y):
        self.current_position[0] = x
        self.current_position[1] = y

    def refresh(self):
        if self.background != None:
            img = self.background.copy()
            img.alpha_composite(self.image)
            self.setPixmap(img.toqpixmap())
        else:
            self.setPixmap(self.image.toqpixmap())

    def backspace(self):
        self.draw.rectangle((self.last_position[0], self.last_position[1], self.last_position[0] + self.constants[0], self.last_position[1] + self.constants[1]), fill=self.default_background)
        self.current_position[0] -= 1
        if self.current_position[0] <= 0:
            self.current_position[0] = self.char_size[0]
            self.current_position[1] -= 1
        self.last_position = ((self.current_position[0]-1) * self.constants[0], self.current_position[1] * self.constants[1])
        self.refresh()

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
                        self.mw.output.backspace()
                    elif self.mw.terminal_mode == 'raw':
                        os.write(self.mw.masters[2], b'\b')
                case _:
                    return super().keyPressEvent(a0)