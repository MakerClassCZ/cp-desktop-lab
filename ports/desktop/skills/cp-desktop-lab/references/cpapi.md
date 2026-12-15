# cpapi.py: driving the lab from a script

Beside the program, standard library only. Use it without MCP, for a test that stays in the project, and for your own chip models.

## Command line

| Command | Does |
|---|---|
| `cpapi.py run PROGRAM CODE` | one run without a window; CODE is a `.py` file or a drive folder. `--wait TEXT`, `--png FILE`, `--colors`, `--runs N`, `--board-file F`, `--fast-time`, `--playbook F` |
| `cpapi.py ab A B CODE` | the same script on two builds of the lab, a table of how the runs ended |
| `cpapi.py model PORT FILE` | serves a chip model to a running program |
| `cpapi.py air PORT PORT` | puts running programs in one Bluetooth air |

`run` ends with 0; 1 not in time, or the program ended; 2 a hard fault; 3 an exception in `code.py`; 4 `lab.result("fail")`; 64 wrong arguments.
`cpapi.py run --help` has the rest.

A playbook changes values during a run without any Python, one line each: `wait "ready"`, `set ENV.temperature 35`,
`expect "ALARM"`, `sleep 500`. A failed `expect` ends `run` with 4 once `code.py` has ended; for a program with an
endless loop write the test in Python.

**A picture at an exact moment**, also with `--fast-time`, where the program is long past it before a script can look: a
playbook's line after a `wait` runs before the program's next statement.

```
wait "shown 0" 900000
dump EPD step0.ppm
wait "shown 150" 900000
dump EPD step1.ppm
```

The number is the longest wait in ms of the program's time (10000 without it). `lab.screenshot("x.png")` in a copy of the
program does the same.

## A test in Python

```python
import os, sys
LAB = os.environ["CP_DESKTOP_LAB"]           # the unpacked package
sys.path.insert(0, LAB)
from cpapi import Board

program = os.path.join(LAB, "circuitpython.exe" if os.name == "nt" else "circuitpython")
with Board.launch(program, "CIRCUITPY", board_file="board.toml") as b:
    b.wait("ready")                          # TimeoutError, with the output, when it does not come
    b.set("ENV.temperature", 35)
    b.wait("ALARM")                          # text that came after the last wait
    assert b.part("LAMP")["value"]
    assert b.pixels().count_colors() == {0xFF0000: 320 * 240}
    open("alarm.png", "wb").write(b.display())
```

An uncaught error ends the script with status 1 and `with` ends the program. Make the test fail once on a broken
`code.py` before trusting it.

## What Board can do

| For | Methods |
|---|---|
| starting | `launch(program, drive, board_file=, board=, args=[...], fast_time=, code_file=, profile=, headless=)`, `attach(url, token)`, `close()` |
| the console | `wait(text)`, `read()`, `skip()`, `console(since=0)["data"]` for all of it, `write(keys)` |
| the REPL | `exec(code)`, `eval(expr)`, with `interrupt=True` while `code.py` runs; `interrupt()`, `reload()` |
| parts | `state()`, `part(name)`, `set()`, `press()`, `release()`, `turn()`, `touch()`, `panel(line)` |
| the display | `display()` a PNG, `pixels()` with `p[x, y]`, `count_colors()`, `diff()` |
| the buses | `trace(since=0)["data"]`, `trace_wait(text)`, `attach_model(model)` |
| after a run | `after_run()`, `result()`, `claimed()`, `heap()`, `faults()`, `fired()` |
| sound, Bluetooth | `audio_start()`, `audio()`; `ble` |

`python -c "import cpapi; help(cpapi.Board)"` describes each one.

- Wait for text instead of sleeping. A program prints before its frame is on the display: `cpapi.py run --wait` waits for a
  still picture by itself, in Python poll `pixels()` or `part()` for a second or two before calling it a failure.
- Colours pass through RGB565: `0x000040` reads back `0x000042`.
- The display shows the console until the program's first frame.
- `claimed()` after a run still lists GPIO32-GPIO36 when the program used `board.I2C()` or `board.SPI()`: those are the virtual
  board's own bus pins (32 SCL, 33 SDA, 34 SCK, 35 MOSI, 36 MISO), and these buses stay up between runs, as on a board. A leak is in
  `after_run()["leaked_pins"]`.

Details and the HTTP API under it: `docs/automation.md`.
