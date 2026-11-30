from inputoutput import *
from pathlib import Path

parent_path = Path(__file__).parent.absolute()

class TextWriter():
    def __init__(self) -> None:
        self.buffer = ''
    def check_if_buffer_is_valid(self):
        fail = False
        for i in range(len(self.buffer)-1, -1, -1):
            if self.buffer[i] == '\x1B':
                try:
                    if self.buffer[i+1] == '[':
                        i += 2
                        # Check and read parameter characters
                        param = self.buffer[i]
                        while 48 <= param.encode()[-1] and param.encode()[-1] <= 63:
                            # Read and advance until no parameter characters are left
                            i += 1
                            param += self.buffer[i]
                        param = param[:-1]

                        # Check and read intermediate characters
                        interm = self.buffer[i]
                        while 32 <= interm.encode()[-1] and interm.encode()[-1] <= 47:
                            # Read and advance until no parameter characters are left
                            i += 1
                            interm += self.buffer[i]
                        interm = interm[:-1]

                        # Check command
                        command = self.buffer[i]
                        if 64 <= command.encode()[0] and command.encode()[0] <= 127:
                            # Reached a command, can stop looking
                            i += 1       
                    elif self.buffer[i+1] == ']':
                        i += 2
                        match self.buffer[i]+self.buffer[i+1]:
                            case '0;':
                                i += 2
                                title = ''
                                while self.buffer[i] != '\x07':
                                    title += self.buffer[i]
                                    i += 1
                                i += 1
                except:
                    fail = True
                break
        return not fail

    def process_and_write(self, raw: str, textbox: IOutput, default_color: tuple[int, int, int, int], default_bg: tuple[int, int, int, int]):
        i = 0
        fcolor = default_color
        bcolor = default_bg
        bold = False
        self.buffer += raw
        self.stuckfor = 0
        self.stuckat = 0

        def len_left():
            return len(self.buffer) - i - 1
        if self.check_if_buffer_is_valid():
            while i < len(self.buffer):
                if self.buffer[i] == '\x1B':
                    if len_left() >= 1:
                        if self.buffer[i+1] == '[':
                            i += 2
                            # Check and read parameter characters
                            param = self.buffer[i]
                            while 48 <= param.encode()[-1] and param.encode()[-1] <= 63:
                                # Read and advance until no parameter characters are left
                                i += 1
                                param += self.buffer[i]
                            param = param[:-1]

                            # Check and read intermediate characters
                            interm = self.buffer[i]
                            while 32 <= interm.encode()[-1] and interm.encode()[-1] <= 47:
                                # Read and advance until no intermediate characters are left
                                i += 1
                                interm += self.buffer[i]
                            interm = interm[:-1]

                            # Check command
                            command = self.buffer[i]
                            if 64 <= command.encode()[0] and command.encode()[0] <= 127:
                                # Reached a command, can stop looking
                                i += 1
                                try:
                                    match command:
                                        case 'm': # Text style commands
                                            arguments = param.split(';')
                                            if param != '':                                            
                                                if arguments[0] == '38':
                                                    if len(arguments) > 1:
                                                        if arguments[1] == '5':
                                                            color = int(arguments[2])
                                                            if color <= 7:
                                                                fcolor = self.code_to_color(str(color), default_color)
                                                            elif color <= 15:
                                                                fcolor = self.bright_code_to_color(str(color-8), default_color)
                                                            elif color <= 231:
                                                                f = open(parent_path.joinpath('color-pallete'))
                                                                color = f.read().split('\n')[color-15]
                                                                fcolor = (int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16), 255)
                                                            else:
                                                                color -= 231
                                                                fcolor = (int(color/24), int(color/24), int(color/24), 255)
                                                elif arguments[0] == '48':
                                                    if len(arguments) > 1:
                                                        if arguments[1] == '5':
                                                            color = int(arguments[2])
                                                            if color <= 7:
                                                                bcolor = self.code_to_color(str(color), default_color)
                                                            elif color <= 15:
                                                                bcolor = self.bright_code_to_color(str(color-8), default_color)
                                                            elif color <= 231:
                                                                f = open(parent_path.joinpath('color-pallete'))
                                                                color = f.read().split('\n')[color-15]
                                                                bcolor = (int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16), 255)
                                                            else:
                                                                color -= 231
                                                                fcolor = (int(color/24), int(color/24), int(color/24), 255)
                                                else:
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
                                                            bcolor = self.code_to_color(str(num % 10), default_bg)
                                                        elif num // 10 == 9:
                                                            fcolor = self.bright_code_to_color(str(num % 10), default_color)
                                                        elif num // 10 == 10:
                                                            bcolor = self.bright_code_to_color(str(num % 10), default_bg)
                                            else:
                                                bcolor = default_bg
                                                fcolor = default_color
                                                bold = False
                                        case 'H': # Cursor movement commands
                                            if param == '':
                                                textbox.go_to(0, 0)
                                            else:
                                                arguments = param.split(';')
                                                if len(arguments) == 2:
                                                    textbox.go_to(int(arguments[1])-1, int(arguments[0])-1)
                                        case 'A':
                                            textbox.current_position[1] -= int(param)
                                        case 'B':
                                            textbox.current_position[1] += int(param)
                                        case 'C':
                                            textbox.current_position[0] += int(param)
                                        case 'D':
                                            textbox.current_position[0] += int(param)
                                        case 'G': # Skipped E and F
                                            textbox.current_position[0] = int(param) - 1
                                        case 'J': # Erase some part of the screen
                                            if param == '2': # Whole screen
                                                textbox.clear_text()
                                        case 'l':
                                            if param == '?7':
                                                textbox.autowrap = False
                                        case 'h':
                                            if param == '?7':
                                                textbox.autowrap = True
                                        case _:
                                            print('Unknown escape code:', '['+param+interm+command)
                                except:
                                    print('Escape code processing failed for:', param+interm+command)
                        elif self.buffer[i+1] == ']': # OS commands (I think)
                            i += 2
                            match self.buffer[i]+self.buffer[i+1]:
                                case '0;':
                                    i += 2
                                    title = ''
                                    while self.buffer[i] != '\x07':
                                        title += self.buffer[i]
                                        i += 1
                                    i += 1
                                    textbox.mw.setWindowTitle(title)
                                case _: # Unknown command - skip
                                    cmd = ''
                                    i += 1
                                    while self.buffer[i].encode()[0] < 64:
                                        cmd += self.buffer[i]
                                        i += 1
                                    cmd += self.buffer[i]
                                    i += 1
                                    print('Unknown escape code:', ']'+cmd)
                        elif self.buffer[i+1] == ')' or self.buffer[i+1] == '(': # Special graphics / text mode commands - skipped
                            i += 3
                        elif self.buffer[i+1] == '=' or self.buffer[i+1] == '>': # Keypad commands - skipped
                            i += 2
                        else:
                            self.stuckfor += 1
                            if self.stuckat != i:
                                self.stuckat = i
                                self.stuckfor = 0
                            if self.stuckfor >= 5:
                                print(f'Stuck at {self.buffer[i:i+2].encode()} (i = {i}) for {self.stuckfor} iterations. Skipping.')
                                i += 1
                else:
                    textbox.write_character(self.buffer[i], fcolor, bcolor, bold)
                    i += 1
            textbox.refresh()
            self.buffer = ''
            self.i = 0
    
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

    def bright_code_to_color(self, code: str, default_color: tuple[int, int, int, int]):
            match code:
                case '0':
                    return (0, 0, 0, 255)
                case '1':
                    return (255, 0, 0, 255)
                case '2':
                    return (0, 255, 0, 255)
                case '3':
                    return (255, 255, 0, 255)
                case '4':
                    return (0, 0, 255, 255)
                case '5':
                    return (255, 0, 255, 255)
                case '6':
                    return (0, 255, 255, 255)
                case '7':
                    return (255, 255, 255, 255)
                case '9':
                    return default_color
                case _:
                    return default_color

