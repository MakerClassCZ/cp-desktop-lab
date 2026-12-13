A CircuitPython program as a port on a Linux handheld: an experimental, unofficial tool of CP Desktop Lab

For handhelds that run Linux and PortMaster (https://portmaster.games) on a 64-bit ARM processor:
tried on a Miyoo Flip and an Anbernic RG28XX. A handheld with a 32-bit system does not run it.

You need Python 3 and CP Desktop Lab on your computer (the package for Windows, macOS or Linux of
the same release), where you write and try the program first. In this folder:

    python make_port.py path/to/CIRCUITPY --title "CP Ship" --program path/to/circuitpython

path/to/CIRCUITPY is the program's drive (examples/picogame/CIRCUITPY of the Lab's package, for one
to try); --program is the Lab on this computer (circuitpython.exe on Windows), which runs the drive
for three seconds without a window to take the port's screenshot. --screenshot FILE.png takes yours
instead, and no Lab is needed then.

It writes cpship.zip. Copy it to PortMaster's autoinstall folder on the handheld, or unpack it in
the ports folder. The zip holds:

    CP Ship.sh               the launcher, from PortMaster's template
    cpship/circuitpython.aarch64   the Lab's program for the handheld (the one in this folder)
    cpship/CIRCUITPY         the drive; edit code.py there on the handheld's card
    cpship/buttons.toml      the names of the buttons
    cpship/sticks.toml       the sticks and triggers as analog inputs (--sticks "" leaves it out)
    cpship/log.txt           the console's output, once the port has run

The buttons get the names a PicoPad has (board.SW_UP, SW_DOWN, SW_LEFT, SW_RIGHT, SW_A, SW_B, SW_X,
SW_Y ...), so a program written for that board runs unchanged; --board-file takes another board
file (boards/files of the Lab's package has more). START with SELECT or MENU quits.

    python make_port.py --help      the other options: --name, --desc, --genre, --porter, --license

circuitpython.aarch64 is the program of the circuitpython-linux-aarch64 package; cpapi.py is the
Lab's Python client, which make_port.py uses.

The whole guide: "A program as a handheld's port" in
https://github.com/MakerClassCZ/cp-desktop-lab/blob/desktop/ports/desktop/docs/running.md
