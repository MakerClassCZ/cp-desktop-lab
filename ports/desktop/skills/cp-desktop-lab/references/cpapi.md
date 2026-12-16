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

On a program that is already running, or a real board behind a [dev agent](https://github.com/MakerClassCZ/cp-devagent), each command
takes its URL first (`http://HOST:8100/boards/ID/`, or just the port of a lab on this computer), with the token in `CIRCUITPY_API_TOKEN`:

| Command | Does |
|---|---|
| `info`, `state` | the version, status and what it `can`; the virtual parts |
| `list URL [FOLDER]`, `get URL FILE [LOCAL]`, `put URL LOCAL [REMOTE]`, `rm`, `mkdir` | the drive's files; `put` takes a folder too, and `--reload` starts `code.py` |
| `exec URL CODE` | code in the REPL (`-` reads stdin); `--interrupt` stops a running `code.py` for it |
| `read URL` | the console from now on, `--timeout S`; `--wait TEXT` ends at the text, with 1 when it does not come; `--since N` from a run's start: `reload` prints N, `put --reload` has it as `next` |
| `interrupt`, `reload`, `write URL TEXT` | Ctrl-C, Ctrl-D, typing |
| `display URL [FILE.png]`, `panel URL "press A"` | a picture of the display; a virtual part moved |

`devagent_client.py` has the same commands without the URL. They end with 0; 1 refused or failed, with why on stderr; 64; 69.

`run` ends with 0; 1 not in time, or the program ended; 2 a hard fault; 3 an exception in `code.py`; 4 a failed `lab.result` or playbook;
64 wrong arguments; 69 nothing at the URL.

PROGRAM can be such a URL too. CODE then replaces the `code.py` on its drive. In Python that is `Board.attach(url, token)`; `info()["can"]` says what the other end has (a board: no parts, no trace).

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
| files on the drive | `write_file(path, data, reload=True)` writes and starts `code.py`; `run_file(source)` also returns what it printed; `read_file()`, `list_files()`, `delete_file()` |
| the buses | `trace(since=0)["data"]`, `trace_wait(text)`, `attach_model(model)` |
| after a run | `after_run()` with its `leaked_pins`, `result()`, `claimed()`, `heap()`, `fired()` |
| sound, Bluetooth | `audio()`: recordings with their frequency, level and gaps; `ble`: the phone's side |

`python -c "import cpapi; help(cpapi.Board)"` describes each one.

- Wait for text instead of sleeping. A program prints before its frame is on the display: `run --wait` waits for a still picture by
  itself, in Python poll `pixels()` or `part()` for a second before calling it a failure.
- Colours pass through RGB565, so `0x000040` reads back `0x000042`.
