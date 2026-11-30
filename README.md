# ColorfulTerminal
<img width="700" alt="image" src="https://github.com/user-attachments/assets/0bd3bd11-4d51-4259-8d10-937c83e6186a" /><br>
A basic terminal emulator built in Python with PyQt6.

## Download
 - Linux x86_64 -> [download link](https://github.com/DevMa7e1/ColorfulTerminal/releases/download/v1.0.0/ColorfulTerminal-Linux.zip)

## How to run the binary - Linux
After unzipping, you will need to open a terminal, go to the location of the binary, and run the command `chmod +x ColorfulTerminal`. Afterwards, you can run the ELF binary through the terminal or by just double-clicking it.

## Usage guide
This program is meant to be used like a regular terminal emulator. If you are already familiar with using a terminal emulator, you can skip to item 3 (which explains a feature that is not usually found in classic terminal emulators).

### 1. Inputting commands
To input a command (e.g. `echo "Hello, world!"`) and see its output, type it into the terminal and hit **Enter**. Your default OS shell should execute the command and display the output.

If nothing seems to have been outputted, try pressing **Enter** again or **CTRL**+**C** and **Enter**.

### 2. Interrupting the execution of a command
To stop the execution of a command, you can press **CTRL**+**C** to send a **SIGINT** signal (signal interrupt), or **CTRL**+**\\** (backslash) which sends a **SIGQUIT** signal (signal quit) (program quits and dumps its memory)

### 3. Change the background of the terminal
To change the background of the terminal, place a file called ***background.png*** or ***background.jpg*** in the same folder as the binary. The program will automatically detect it and apply it.

You can download the image used for the screenshot by right-clicking and selecting **Save Image As...** on the picture below:<br>
<img width="100" height="100" alt="image" src="https://github.com/user-attachments/assets/c76cd6e6-6aed-44ba-a85b-8e16e666fff2" />

Please note, the background will be stretched to the size of the terminal.

## Why I made this program
I wanted to try making a terminal emulator from scratch to see how complicated they are. Making this program, I realized that terminal emulators are much more complicated than I thought, and that making one that is decently functional is pretty hard.

To make this program, I had to learn a lot of information about how pseudo-TTYs work, how ANSI escape codes are formatted, how input and output are handled by a terminal, etc.

## What works and what does not
### Working:
 - [X] Running a shell
 - [X] Running basic command line utilities
 - [X] Running most programs that don't require raw user input from the terminal
    
    Programs that don't require setting the terminal to raw input mode and programs that don't use special terminal user interfaces can be run without any problems.

### Not (fully) working:
 - [ ] ncurses and ncurses-like programs
 - [ ] sudo (although, it will function as intended but not display correctly if `exec setsid -c *your shell*` - \*your shell\* being the path to the shell that you use - is ran in the terminal)
 - [ ] Programs that use special ANSI escape codes

    Most programs that break when being run inside of this terminal require special ANSI escape codes that are not implemented. The terminal has many failsafes against unknown ANSI escape codes, which results in either applications functioning as intended but being displayed incorrectly, applications functioning incorrectly but being displayed correctly, or applications being displayed incorrectly and not functioning.

    Because the terminal emulator does not set itself as the owner of the processes set up, **bash** and other programs will throw errors that contain the terms "Inappropriate ioctl for device".

## How to make the binary - Linux
1. Install all necessary tools
    
    Debian and Debian-based distros:
    * `sudo apt install git python3-full`

    Arch Linux and Arch-based distros:
    * `sudo pacman -S git python`
2. `git clone https://github.com/DevMa7e1/ColorfulTerminal.git`
3. `cd ColorfulTerminal`
4. `python3 -m venv venv`
5. `source venv/bin/activate` (modify for your shell)
6. `pip install -r requirements.txt`
7. `pip install pyinstaller`
8. `python3 -m PyInstaller -F -n ColorfulTerminal main.py --add-data font:font --add-data color-pallete:. --noconsole`

The resulting executable can be found in the **dist** folder.