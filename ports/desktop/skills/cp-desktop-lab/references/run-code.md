# Getting a program to run

1. **Drive**: a folder with `code.py`, `lib/` and the data files. Use the user's folder; do not change `code.py` unless asked.
2. **Libraries**: see which `import`s are not built in. `ImportError: no module named 'adafruit_...'` means it is missing.
   - circup: `circup --path DRIVE install --auto` (what `code.py` imports, with what those need). It reads
     `boot_out.txt`, which the lab writes at its first start on the drive, so start the lab once before.
   - A library bundle on the computer: `--lib DIR` instead of copying. A `.mpy` bundle has to be for the lab's CircuitPython
     version, the first line of `boot_out.txt`; the `.py` bundle fits any.
   - Where both `x.py` and `x.mpy` are in one folder, the `.py` is used.
3. **Pins**: `AttributeError: 'module' object has no attribute 'D5'` (or `NEOPIXEL`, `BUTTON_A`, ...) means the program
   expects another board. Pass that board's file from `boards/files/`:

   | Written for | File |
   |---|---|
   | a Feather | `feather.toml`; an AirLift FeatherWing on it: `feather.toml`, then its own |
   | Circuit Playground Express, Bluefruit | `circuitplayground.toml`, or the Bluefruit's |
   | CLUE, PyBadge, PyGamer, MagTag, PyPortal, MacroPad, Pico, PicoPad, MatrixPortal, QT Py, Metro ... | list the folder |

   No file for the board: write one, see [virtual-parts.md](virtual-parts.md).
4. **Board libraries** (`adafruit_circuitplayground`, `adafruit_pybadger`, `adafruit_magtag`) choose their code by the
   board's name. Without the board file they fail with a misleading error, such as
   `ImportError: no module named 'adafruit_circuitplayground.cp'`. The board file sets the name.
5. **Check it**: console text, `--png` for the display, `state()` in cpapi for LEDs and NeoPixels.
   NeoPixel values include the brightness: `(0, 255, 0)` at 0.2 reads `003200`.

A part's name is the board file's (`BUTTON_A`, not `A`); `state()` lists them, and `key=` in the file says which
computer key presses it.

Not there: `usb` (USB host), `espcamera`, native `.mpy` files. `docs/running.md` has the network, sleep and the drive in detail.
