# Checking a library or a change to one

1. **One drive per version**, with the same `code.py`: `before/lib/LIBRARY.py` and `after/lib/LIBRARY.py`.
   Remove the installed copy of it, and print `LIBRARY.__file__` once to see which one was loaded.
2. **The real dependencies.** Install `adafruit_bus_device` and `adafruit_register` (`circup --path DRIVE install --py NAME`,
   or PyPI); do not write stand-ins for them, or the test checks the stand-in. The lab has neither.
3. **The chip**: a virtual model when the lab has one, your own when not ([sensor-model.md](sensor-model.md)),
   the real one through an adapter when the user has it ([real-pins.md](real-pins.md)).
4. **Compare what goes over the bus**: `--trace before.txt` and `--trace after.txt`, or `b.trace(since=0)["data"]`. A write to
   register 0x1B reads `I2C 0x68 W 1b 08`; `(no stop)` and an `R` line are a register read.
5. **Breakpoints in the library** need its `.py`: [vscode.md](vscode.md).

`cpapi.py ab A B code.py` compares two builds **of the lab** (a change in CircuitPython's core), not two versions of a library.

- Try the edges, not only the usual values: 0, 1, negative, fractional, the smallest and the largest size, an option left out.
  A change that looks the same at usual sizes can raise at the edge.
- A failure that needs a second run: `cpapi.py run ... --runs 5`; it also prints pins left claimed.
- `MemoryError` on a small board: `--profile rp2040`. Objects take up to twice the room here, so the board has a little more.
- What to report: the bytes each version sent, and which chip it was (virtual, own model, real). Whether a bit is the right one
  comes from the datasheet, not from the lab.
