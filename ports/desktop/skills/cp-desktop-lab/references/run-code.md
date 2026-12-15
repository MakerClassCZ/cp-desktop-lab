# Getting a program to run

1. **Drive**: a folder with `code.py`, `lib/` and the data files. Use the user's folder; do not change `code.py` unless asked.
2. **Libraries**: `ImportError: no module named 'adafruit_...'` means one is missing.
   - `circup --path DRIVE install --auto` installs what `code.py` imports, with what those need. It reads `boot_out.txt`, which the
     lab writes at its first start on the drive, so start the lab once before.
   - `--lib DIR` uses a library bundle on the computer instead. A `.mpy` bundle has to be for the lab's CircuitPython version
     (the first line of `boot_out.txt`); the `.py` bundle fits any.
   - Where `x.py` and `x.mpy` are in one folder, the `.py` is used.
3. **Pins**: `'module' object has no attribute 'D5'` (or `NEOPIXEL`, `BUTTON_A`, ...) means the program expects another board.
   `boards/files/` has the pins and parts of two dozen boards (Feather, Pico, CLUE, PyPortal, PicoPad ...): pass the one it was
   written for with `--board-file`. None for the board: write one, see [virtual-parts.md](virtual-parts.md).
4. **Libraries for one board** (`adafruit_circuitplayground`, `adafruit_pybadger`, `adafruit_magtag` ...) choose their code by the board's
   name, which the board file sets. Without it they fail with a misleading `ImportError`.
5. **Check it**: the console, `--png` for the display, `state()` in [cpapi](cpapi.md) for LEDs, NeoPixels and other parts.

Not there: `usb` (USB host), `espcamera`, native `.mpy` files.
