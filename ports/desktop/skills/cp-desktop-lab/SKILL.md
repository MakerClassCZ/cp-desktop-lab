---
name: cp-desktop-lab
description: Runs, tests and debugs CircuitPython programs on a computer with CP Desktop Lab (MakerClassCZ/cp-desktop-lab), a CircuitPython port for Windows, Linux and macOS with virtual sensors, displays, buttons, sound, Bluetooth and SD card, or with real pins through an FT232H, an MCP2221A or a Raspberry Pi Pico. Use when the user mentions CP Desktop Lab, cp-desktop-lab, cpapi or the cpdesktoplab debugger in VS Code, or wants to run, test, debug, screenshot or record CircuitPython code without a board.
---

# CP Desktop Lab

`circuitpython` is CircuitPython itself, built as a program for a computer. `code.py` runs **on the computer**; a folder is
the CIRCUITPY drive, the terminal is the serial console and a window is the display. Sensors, buttons and other parts are
virtual. With an adapter the pins are real, but the program still runs on the computer: a Pico used with `--board pico`
carries the lab's bridge firmware, not CircuitPython. Blinka has no part in it.

## Find the lab, or get it

1. The folder the user names: it holds `circuitpython` (`.exe`), `cpapi.py`, `docs/`, `boards/files/`.
2. MCP tools of a `cp-desktop-lab` server: use them; the server's instructions say how.
3. Neither: unpack `https://github.com/MakerClassCZ/cp-desktop-lab/releases/latest/download/` +
   `circuitpython-windows-x64.zip`, `circuitpython-linux-x86_64.tar.gz`, `circuitpython-linux-aarch64.tar.gz` or
   `circuitpython-macos-arm64.tar.gz`. Linux also needs SDL2 (`libsdl2-2.0-0`).

## Is the lab the right tool

| Question | Tool |
|---|---|
| does a program work; a library, a screen, a sensor, without a board | CP Desktop Lab |
| does it work on this real board; flashing, a debug probe | [devagent](https://github.com/MakerClassCZ/cp-devagent), skill `cp-devagent`: the same API, `cpapi.py` and MCP server |
| how much RAM a library's import takes on a board | the lab's `measure.py` (`docs/measuring-ram.md`) |
| the firmware's size, why a C function is in it, which line a crash address is | [circsnug](https://github.com/MakerClassCZ/circsnug), skill `circsnug`, command `csnug` |

The lab is the quickest to try on. Timing, memory limits and electrical behaviour are a real board's to show.

## Read before you answer

Read the page for the task first, also when the user only asks for advice: the causes are often the lab's own, not the usual ones.

| Task | Page |
|---|---|
| get a program running, also one written for another board | [references/run-code.md](references/run-code.md) |
| virtual sensors, buttons, LEDs, displays | [references/virtual-parts.md](references/virtual-parts.md) |
| a sensor the lab has no model of | [references/sensor-model.md](references/sensor-model.md) |
| real pins, a real sensor, an adapter that does not answer | [references/real-pins.md](references/real-pins.md) |
| checking a library, a change to one, or a change in CircuitPython itself | [references/checking-changes.md](references/checking-changes.md) |
| breakpoints in VS Code | [references/vscode.md](references/vscode.md) |
| driving the program from a script, a test or CI | [references/cpapi.md](references/cpapi.md) |
| screenshots, videos, GIFs | [references/media.md](references/media.md) |

Everything else is in the lab's own documentation: `docs/` in its folder, or
`https://raw.githubusercontent.com/MakerClassCZ/cp-desktop-lab/desktop/ports/desktop/docs/NAME.md`. Search it for the module's name.

| About | In |
|---|---|
| Wi-Fi, the web workflow, sleep and the watchdog, the window and its keys, recording sound | `running.md` |
| every part, sensor model and board file section; touchscreens, e-paper, SD card, MIDI, AirLift, 1-Wire | `board-panel.md` |
| failures on purpose (SD card, I2C, network), the playbook, what a run leaves behind, fast time, the `lab` module | `automation.md` |
| Bluetooth: the phone's side, other devices, pairing, the BLE workflow | `bluetooth.md` |
| the debugger, a crash (`hard fault`) of the lab, comparing two builds | `debugging.md` |
| how much RAM a library takes on a board | `measuring-ram.md` |
| downloads and what each package is for; building from source | `getting-started.md`, `debugging.md`, `building.md` |

## The loop

1. Put `code.py` and its libraries (`lib/`) in the drive folder. The lab includes no Adafruit library.
2. Run it without a window: `python cpapi.py run PROGRAM DRIVE --wait "TEXT" --png shot.png`. PROGRAM is the path to `circuitpython`.
   Without `--wait` it runs until `code.py` ends; a program with an endless loop needs it.
3. Read the console it prints, look at the picture, fix, run again.
4. For the user: `circuitpython --drive DRIVE` opens the window and runs until it is closed. End what you started yourself, by its
   PID or `close()`, never all `python` or `circuitpython` processes by name.

## Options by purpose

| To | Option |
|---|---|
| run a folder as the drive | `--drive DIR` (default `./CIRCUITPY`, created when missing) |
| run another file than `code.py` | `--code games/snake.py` (a file on the drive) |
| use one copy of the libraries for many projects | `--lib DIR` |
| have another board's pin names and parts | `--board-file boards/files/NAME.toml`, more than one allowed |
| use real pins | `--board ft232h`, `mcp2221`, `mcp2222`, `pico`, `gpiochip`; `--list-boards` shows what is plugged in |
| not wait for sleeps | `--fast-time` (virtual board only) |
| see what goes over the buses and to the parts | `--trace FILE`, or `-` for the terminal |
| have as little memory as a board | `--profile rp2040`, `samd51`, `esp32s3`, `rp2350` |
| record what the audio outputs play | `--audio-capture` |
| record the display | `--record run.mp4` or `.gif` (needs ffmpeg) |

`circuitpython --help` describes all of them.

## What surprises

- When `code.py` ends, the display shows the console again: a program whose picture should stay needs a loop.
- A saved file restarts `code.py` by itself.
- The program sees the drive read-only, as on a board plugged into a computer.
- A virtual sensor appears when its Adafruit library first talks to it, never in a scan.

## What it cannot show

The lab runs CircuitPython's shared code with a port of its own. It does not contain another port's `common-hal`, a board's
`pins.c` and `board.c`, USB host or a camera, and its buses and parts are models without real timing. When the question is about
one of these, say no and name what would answer it. Otherwise say with the result that it comes from the lab.
