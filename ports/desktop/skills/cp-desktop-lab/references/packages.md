# Which package

All are files of one [release](https://github.com/MakerClassCZ/cp-desktop-lab/releases); take those you use together from the
same one.

| Package | For |
|---|---|
| `circuitpython-windows-x64.zip`, `circuitpython-macos-arm64.tar.gz` (Apple silicon), `circuitpython-linux-x86_64.tar.gz`, `circuitpython-linux-aarch64.tar.gz` (a 64-bit Raspberry Pi OS) | everyday use. **The default**: take another only for a reason below |
| the same names with `-debug` | the same program with its symbols: a `hard fault`'s addresses become functions and lines. Not needed to debug `code.py` |
| `circuitpython-linux-i386.tar.gz` | 32 bits, as the boards are: a suspected bug of `size_t` or pointer size in CircuitPython's core, object sizes as on a board. Needs the 32-bit SDL2 (`libsdl2-2.0-0:i386`) |
| `circuitpython-measure-windows.zip`, `-measure-linux.tar.gz`, `-measure-linux-armhf.tar.gz` (a Raspberry Pi) | `measure.py`: how many bytes of RAM importing a library takes on a given board. Not for running programs; none for macOS |
| `circuitpython-linux-handheld.zip` | `make_port.py`: a drive as a PortMaster port for a 64-bit Linux handheld |
| `pico-bridge-*.uf2` | firmware that lends a Pico's pins to the lab ([real-pins.md](real-pins.md)) |
| `cp-desktop-lab-*.vsix` | the VS Code extension, where the Marketplace cannot be used ([vscode.md](vscode.md)) |

Not in any package: the sources, and displayio on LVGL ([core.md](core.md)).
No package for Intel Macs, Windows on ARM and 32-bit ARM Linux: build from source (`docs/building.md`).

## Memory: three different questions

| Question | Answer |
|---|---|
| Does the program run out of memory on the board? | the usual package with `--profile rp2040` (or another); an estimate on the safe side, as small objects take up to twice the room in 64 bits |
| How much does **a library** take? | the measure package: `python measure.py adafruit_scd30 --lib BUNDLE/lib --board pybadge`. The library has to be a `.mpy`. Do not read it from `heap()` in the usual package |
| What fills the heap, does it leak? | `b.heap()` at the same point of two runs, see [cpapi.md](cpapi.md) |

## A crash of the lab itself

`hard fault` with addresses is a bug in the core, not in `code.py`. Take the `-debug` package **of the same release** and run the
`addr2line` command the message prints on its program (`llvm-addr2line` on Windows, `atos` on macOS): the addresses fit.

More: `docs/getting-started.md`, `docs/debugging.md`, `docs/measuring-ram.md`, and "A program as a handheld's port" in `docs/running.md`.
