from inputoutput import *

class TextWriter():
    def process_and_write(self, raw: str, textbox: IOutput, default_color: tuple[int, int, int, int], default_bg: tuple[int, int, int, int]):
        i = 0
        fcolor = default_color
        bcolor = default_bg
        bold = False

        def len_left():
            return len(raw) - i - 1
        while i < len(raw):
            if raw[i] == '\x1B':
                if len_left() >= 1:
                    if raw[i+1] == '[':
                        i += 2
                        # Check and read parameter characters
                        param = raw[i]
                        while 48 <= param.encode()[-1] and param.encode()[-1] <= 63:
                            # Read and advance until no parameter characters are left
                            i += 1
                            param += raw[i]
                        param = param[:-1]

                        # Check and read intermediate characters
                        interm = raw[i]
                        while 32 <= interm.encode()[-1] and interm.encode()[-1] <= 47:
                            # Read and advance until no parameter characters are left
                            print(interm.encode()[-1], i)
                            print(interm.encode())
                            i += 1
                            interm += raw[i]
                        interm = interm[:-1]

                        # Check command
                        command = raw[i]
                        if 64 <= command.encode()[0] and command.encode()[0] <= 127:
                            # Reached a command, can stop looking
                            i += 1
                            match command:
                                case 'm': # Text style commands
                                    arguments = param.split(';')
                                    if param != '':
                                        for argument in arguments:
                                            num = int(argument)
                                            if num == 0:
                                                bcolor = default_bg
                                                fcolor = default_color
                                                bold = False
                                            elif num == 1:
                                                bold = True
                                            elif num // 10 == 3:
                                                fcolor = self.code_to_color(str(num % 10), default_color)
                                            elif num // 10 == 4:
                                                bcolor = self.code_to_color(str(num % 10), default_color)
                                case _:
                                    print((command, param, interm))
                    elif raw[i+1] == ']':
                        i += 2
                        match raw[i]+raw[i+1]:
                            case '0;':
                                i += 2
                                title = ''
                                while raw[i] != '\x07':
                                    title += raw[i]
                                    i += 1
                                i += 1
                                textbox.mw.setWindowTitle(title)
            else:
                textbox.write_character(raw[i], fcolor, bcolor, bold)
                i += 1
        textbox.refresh()
    
    def code_to_color(self, code: str, default_color: tuple[int, int, int, int]):
        match code:
            case '0':
                return (0, 0, 0, 255)
            case '1':
                return (190, 0, 0, 255)
            case '2':
                return (0, 190, 0, 255)
            case '3':
                return (190, 190, 0, 255)
            case '4':
                return (0, 0, 190, 255)
            case '5':
                return (190, 0, 190, 255)
            case '6':
                return (0, 190, 190, 255)
            case '7':
                return (190, 190, 190, 255)
            case '9':
                return default_color
            case _:
                return default_color

