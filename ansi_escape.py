from PyQt6.QtGui import QTextCursor, QTextCharFormat, QFont, QBrush, QColor
from PyQt6.QtWidgets import QTextEdit

class TextWriter():
    def process_and_write(self, raw: str, textbox: QTextEdit, default_color: QColor):
        i = 0
        cursor = QTextCursor(textbox.textCursor())
        cursor.movePosition(cursor.MoveOperation.End)
        f = QTextCharFormat()
        f.setFontWeight(QFont.Weight.Normal)
        f.setForeground(QBrush(default_color))
        cursor.setCharFormat(f)
        inside_sequence = False

        def len_left():
            return len(raw) - i - 1
        while i < len(raw):
            if raw[i] == '\x1B':
                inside_sequence = True
                if len_left() >= 1:
                    if raw[i+1] == '[':
                        i += 2
                        while(inside_sequence):
                            match raw[i]:
                                case '3':
                                    f.setForeground(QBrush(self.code_to_color(raw[i+1], default_color)))
                                    i += 3
                                case '4':
                                    f.setBackground(QBrush(self.code_to_color(raw[i+1], default_color)))
                                    i += 3
                                case '0':
                                    f.setForeground(QBrush(default_color))
                                    f.setBackground(QBrush(QColor('black')))
                                    f.setFontWeight(QFont.Weight.Normal)
                                    i += 2
                                    if i < len(raw):
                                        if raw[i] == 'm':
                                            i += 1
                                case _:
                                    if raw[i+2] == 'm':
                                        i += 3
                                    else:
                                        i += 2
                            if len_left() >= 0:
                                if raw[i] != ';':
                                    inside_sequence = False
                                else:
                                    i += 1

            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.setCharFormat(f)
            cursor.insertText(raw[i])
            i += 1
    def code_to_color(self, code: str, default_color: QColor):
        match code:
            case '0':
                return QColor(0, 0, 0)
            case '1':
                return QColor(190, 0, 0)
            case '2':
                return QColor(0, 190, 0)
            case '3':
                return QColor(190, 190, 0)
            case '4':
                return QColor(0, 0, 190)
            case '5':
                return QColor(190, 0, 190)
            case '6':
                return QColor(0, 190, 190)
            case '7':
                return QColor(190, 190, 190)
            case '9':
                return default_color
            case _:
                return default_color

