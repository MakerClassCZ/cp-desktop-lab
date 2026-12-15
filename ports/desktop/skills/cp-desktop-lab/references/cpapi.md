# cpapi.py: driving the lab from a script

Beside the program, standard library only. For a test that stays in the project, for CI, for your own chip models, and wherever there
is no MCP.

## Command line

| Command | Does |
|---|---|
| `cpapi.py run PROGRAM CODE` | one run without a window; CODE is a `.py` file or a drive folder. `--wait TEXT`, `--png FILE`, `--colors`, `--runs N`, `--board-file F`, `--fast-time`, `--playbook F`, `--wav F` |
| `cpapi.py ab A B CODE` | the same script on two builds of the lab |
| `cpapi.py model PORT FILE` | serves a chip model to a running program |
| `cpapi.py air PORT PORT` | puts running programs in one Bluetooth air |

`run` ends with 0; 1 not in time, or the program ended; 2 a hard fault; 3 an exception in `code.py`; 4 a failed `lab.result` or playbook;
64 wrong arguments.

A **playbook** does things during a run without any Python: panel lines, `wait "TEXT"`, `sleep MS`, `expect "TEXT"`,
`dump DISPLAY shot.ppm`. A line after a `wait` runs before the program's next statement, also with `--fast-time`, where a script would
come too late (`docs/automation.md`).

## In Python

```python
import os, sys
LAB = os.environ["CP_DESKTOP_LAB"]           # the unpacked package
sys.path.insert(0, LAB)
from cpapi import Board

program = os.path.join(LAB, "circuitpython.exe" if os.name == "nt" else "circuitpython")
with Board.launch(program, "CIRCUITPY", board_file="board.toml") as b:
    b.wait("ready")                          # TimeoutError, with the output, when it does not come
    b.press("BUTTON")
    b.wait("pressed")                        # looks only at what came after the last wait
    b.release("BUTTON")
    assert b.part("LAMP")["value"]
    assert b.pixels()[10, 20] == 0x00FF00
```

An uncaught error ends the script with status 1, and `with` ends the program. See a test fail on a broken program before trusting it.

| For | Methods of `Board` |
|---|---|
| starting | `launch(program, drive, board_file=, board=, args=[...], fast_time=, code_file=, profile=, audio_capture=, record=)`, `attach(url, token)`, `close()` |
| the console | `wait(text)`, `read()`, `skip()`, `console(since=0)["data"]` for all of it, `write(keys)` |
| the REPL | `exec(code)`, `eval(expr)`, with `interrupt=True` while `code.py` runs; `interrupt()`, `reload()` |
| parts | `state()`, `part(name)`, `set()`, `press()`, `release()`, `turn()`, `touch()`, `untouch()`, `panel(line)` |
| the display | `display()` a PNG, `pixels()` with `p[x, y]`, `count_colors()`, `diff()` |
| the buses | `trace(since=0)["data"]`, `trace_wait(text)`, `attach_model(model)` |
| after a run | `after_run()` with its `leaked_pins`, `result()`, `claimed()`, `heap()`, `fired()` |
| sound, Bluetooth | `audio()`: recordings with their frequency, level and gaps; `ble`: the phone's side |

`python -c "import cpapi; help(cpapi.Board)"` describes each one.

- Wait for text instead of sleeping. A program prints before its frame is on the display: `run --wait` waits for a still picture by
  itself, in Python poll `pixels()` or `part()` for a second before calling it a failure.
- Colours pass through RGB565, so `0x000040` reads back `0x000042`.
