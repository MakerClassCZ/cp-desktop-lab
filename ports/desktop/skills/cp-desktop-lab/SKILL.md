---
name: cp-desktop-lab
description: Runs, tests and debugs CircuitPython programs on a computer with CP Desktop Lab (MakerClassCZ/cp-desktop-lab), a CircuitPython port for Windows, Linux and macOS with virtual sensors, displays and buttons, or with real pins through an FT232H, an MCP2221A or a Raspberry Pi Pico. Use when the user mentions CP Desktop Lab, cp-desktop-lab, cpapi, the cpdesktoplab debugger in VS Code, --board ft232h or --board pico, or wants to run, test or debug CircuitPython code, or make screenshots and videos of it for a guide, without a board.
---

# CP Desktop Lab

`circuitpython` is CircuitPython itself, built as a program for a computer. `code.py` runs **on the
computer**; a folder is the CIRCUITPY drive, the terminal is the serial console and a window is the
display. Sensors, buttons and NeoPixels are virtual. With an adapter the pins are real, but the
program still runs on the computer: a Pico used with `--board pico` carries the lab's bridge
firmware, not CircuitPython. Blinka and its variables (`BLINKA_FT232H`) have no part in it.

## Find the lab, or get it

1. The folder the user names: it holds `circuitpython` (`.exe`), `cpapi.py`, `docs/`, `boards/files/`.
2. MCP tools of a `cp-desktop-lab` server: use them; the server's instructions say how.
3. Neither: download and unpack the package for the system from
   `https://github.com/MakerClassCZ/cp-desktop-lab/releases/latest/download/` +
   `circuitpython-windows-x64.zip`, `circuitpython-linux-x86_64.tar.gz`, `circuitpython-linux-aarch64.tar.gz`
   or `circuitpython-macos-arm64.tar.gz`. Linux also needs SDL2 (`libsdl2-2.0-0`). The release's other packages
   (debug, 32-bit, measure, handheld) are for special jobs: [references/packages.md](references/packages.md).

The full documentation is `docs/` in that folder, or
`https://raw.githubusercontent.com/MakerClassCZ/cp-desktop-lab/desktop/ports/desktop/docs/NAME.md`.

## Read the reference for the task first

Also when the user only asks for advice: the causes are often the lab's own, not the usual ones.

| The user wants to | Read |
|---|---|
| get a program running, also one written for another board | [references/run-code.md](references/run-code.md) |
| use virtual sensors, buttons, LEDs, displays | [references/virtual-parts.md](references/virtual-parts.md) |
| use a sensor the lab has no model of | [references/sensor-model.md](references/sensor-model.md) |
| use real pins or a real sensor; a scan is empty, a device does not open | [references/real-pins.md](references/real-pins.md) |
| check a library, or a change to one | [references/library-debugging.md](references/library-debugging.md) |
| test a change in CircuitPython's C code, find whose bug it is, add a board to CircuitPython | [references/core.md](references/core.md) |
| use breakpoints in VS Code; F5 does nothing | [references/vscode.md](references/vscode.md) |
| drive the program from a script, a test or CI | [references/cpapi.md](references/cpapi.md) |
| make screenshots, a video or a GIF, for a guide or an issue | [references/media.md](references/media.md) |
| know which download to take, measure a library's RAM, read a hard fault | [references/packages.md](references/packages.md) |

## The loop

1. Put `code.py` and its libraries (`lib/`) in the drive folder. The lab includes no Adafruit library.
2. Run it without a window and look at the result:
   `python cpapi.py run ./circuitpython DRIVE --wait "TEXT" --png shot.png` (the first argument is the lab's program,
   `circuitpython.exe` on Windows; below and in the references it is PROGRAM).
   Without `--wait` it runs until `code.py` ends; a program with an endless loop needs `--wait`.
3. Read the console it prints, look at the picture, fix, run again.
4. For the user: `circuitpython --drive DRIVE` opens the window. It runs until it is closed, so do not
   leave one behind from a check of your own. End only what you started, by its PID or `close()`: never all `python` or
   `circuitpython` processes by name, others may be the user's.

## Options by purpose

| To | Option |
|---|---|
| run a folder as the drive | `--drive DIR` (default `./CIRCUITPY`, created when missing) |
| run another file than `code.py` | `--code games/snake.py` (a file on the drive) |
| use one copy of the libraries for many projects | `--lib DIR` (a bundle; `.mpy` must fit the lab's CircuitPython version) |
| have another board's pin names and parts | `--board-file boards/files/NAME.toml`, more than one allowed |
| use real pins | `--board ft232h`, `mcp2221`, `mcp2222`, `pico`, `gpiochip`; `--list-boards` shows what is plugged in |
| not wait for `time.sleep()` | `--fast-time` (virtual board only) |
| see the bus traffic | `--trace FILE`, or `-` for the terminal |
| have as little memory as a board | `--profile rp2040`, `samd51`, `esp32s3`, `rp2350` (the sockets too) |
| set the memory by hand | `--heap 200K` limits what the program may use; `--ram` is the whole pool, seldom needed |
| give `busio.UART` a real port | `--uart COM5` |
| record the display as a video or a GIF | `--record run.mp4`, `run.gif` (needs ffmpeg) |

`circuitpython --help` describes all of them.

## What surprises

- When `code.py` ends, the display shows the console again: a program whose picture should stay needs a loop.
- A saved file restarts `code.py` by itself; no reload is needed.
- The program sees the drive read-only, as on a board plugged into a computer.
- A virtual sensor appears by itself when its Adafruit library first talks to it, never in a scan.
- It can do nothing for code it does not contain: another port's `common-hal`, a board's `pins.c`, USB host, a camera. Say no, and what would do.
- The lab shows what the program does and what goes over the bus, not a real chip's timing or analog behaviour. Say so in the result.
