# Checking a change: a library, or CircuitPython itself

## What the lab can show

| The change is in | In the lab |
|---|---|
| a Python library | yes, as below |
| CircuitPython's `shared-module/`, `shared-bindings/`, `py/`, `supervisor/`, `extmod/` | yes, after building the lab with the change |
| `ports/PORT/common-hal/`, a board's `pins.c` or `board.c` | **no**, the lab does not contain them: build the firmware and use the board. The lab can only try the test script, or Python programs with the new board's pin names |

## A library

1. One drive per version with the same `code.py`: `before/lib/LIBRARY.py`, `after/lib/LIBRARY.py`. Print `LIBRARY.__file__` once to be
   sure which one was loaded.
2. Install the **real** libraries it depends on (`circup --path DRIVE install --py NAME`, or PyPI). With stand-ins of your own you
   test the stand-ins.
3. The chip: the lab's model, your own ([sensor-model.md](sensor-model.md)), or the real one ([real-pins.md](real-pins.md)).
4. Compare the evidence, not the impression: the bytes on the bus (`--trace FILE`; a write to register 0x1B of 0x68 is
   `I2C 0x68 W 1b 08`), the pixels (`pixels().diff()` in [cpapi](cpapi.md)), the values printed.
5. Try the edges too: zero, one, negative, fractional, the smallest and the largest, an option left out, a second run after a reload.

## Whose bug is it?

Reduce the program. Read the value back from CircuitPython and compare it with what is drawn or sent: that separates a wrong program from
a wrong core. Before writing an issue search adafruit/circuitpython, closed pull requests too, since the lab has the core of the
release named in `boot_out.txt` and `main` may have the fix. In the issue give that version line, the short program, expected and
seen, and say that it was CP Desktop Lab.

## A change in the core

A package has no sources: it takes a git clone of cp-desktop-lab on Linux or macOS. `docs/building.md` builds it;
`tools/build-variant.sh NAME CHANGE.diff` builds a second program with the change, and with `-- LVGL=1` at the end the displayio on LVGL,
which no package has. Then run the same script on both:

- `cpapi.py ab BEFORE AFTER code.py --names main,fix`: how the runs ended, as a table for the pull request,
- `cpapi.py run` with `--png` on each, and compare the pictures.

`AGENTS.md` beside the program is the full guide for this work.

## What to report

What each version did, on which chip (virtual, own model, real) and with which version. Whether a register bit is the right one comes
from the datasheet, not from the lab.
