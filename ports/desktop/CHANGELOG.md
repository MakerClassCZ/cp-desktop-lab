# Changelog

## 1.2.1

Built on CircuitPython 11.0.0, as 1.2.0. The Pico bridge's firmware is the same as in 1.2.0.

### Fixed

- The virtual e-paper stayed white right of pixel 50 with `adafruit_ssd1683`, and with any driver
  that gives `ram_width` in bytes.
- Control API: a reload asked for before `code.py` ran could start the program again after the next
  Ctrl-C, and an exec sent during a reload could reach the wrong run. The status is `starting` from
  a reload to the next run, and what is asked for meanwhile waits for it.
- Control API: after `supervisor.status_bar.console = False` an exec could be refused as
  `program running` with nothing running.
- `cpapi.py run --wait` with `--png` or `--colors` showed the screen before the program's frame. It
  takes the picture once the display stands still.
- A wrong sensor line in a board file gets an error with the line's format, an example and the whole
  list of models, which was cut before its end.
- `claimed()` and the trace give the pins of `board.I2C()` and `board.SPI()` their names (`SCL`,
  `MOSI`) in place of `GPIO32` to `GPIO36`.

### Added

- The control API reads, writes, lists and deletes the drive's files, and one request writes a file
  and starts `code.py` ([Controlling the program](docs/automation.md#controlling-the-program---api)).
- `cpapi.py` has commands for a running program: `put`, `get`, `exec`, `read`, `reload`, `display`
  and more. They, `cpapi.Board` and `cp_mcp.py --attach URL` also work with a real board behind
  [devagent](https://github.com/MakerClassCZ/cp-devagent) 12
  ([AI assistants](docs/ai-assistants.md#a-real-board-or-a-lab-already-running)).
- A skill for AI agents, in every package; `python cpapi.py skill install` copies it to where the
  agents look ([A skill for agents](docs/ai-assistants.md#a-skill-for-agents)). The MCP server sends
  instructions too, so agents need fewer attempts.
- `board.STEMMA_I2C()` on the FT232H, MCP2221A and MCP2222, the same bus as `board.I2C()`.

### Changed

- `cp_mcp.py`, `measure.py` and `make_port.py` end with status 64 for wrong arguments, as `cpapi.py`
  does; `cpapi.py air` and `model` end with 69 when no program answers.

## 1.2.0

Built on CircuitPython 11.0.0, as 1.1.0. The Pico bridge needs its new firmware (protocol version 4).

### Added

- A game controller's sticks and triggers move `[analog]` sliders (`JOYSTICK_X = "axis=leftx"`),
  read with `analogio.AnalogIn` as a PyGamer's joystick is; `boards/files/sticks.toml` adds both
  sticks and the triggers to a board, and ports made by `tools/make_port.py` have them
  ([The board panel](docs/board-panel.md)).

- `tools/make_port.py` makes a CIRCUITPY drive a PortMaster port for Linux handhelds, with its
  screenshot taken in the lab ([A program as a handheld's port](docs/running.md#a-program-as-a-handhelds-port)).

- `circuitpython-linux-handheld.zip`, a package of its own for `make_port.py`, with the lab's
  program for a Linux handheld and the board files beside it, so `--binary` is no longer needed
  ([A program as a handheld's port](docs/running.md#a-program-as-a-handhelds-port)).

- `picogame3d` (`mode7`, `road`, `road_edges`, `raycast`, `project`), as the boards with room for it
  have, so picogame's 3D games run in the lab.

- `measure.py` takes a module as its file or package folder (`mylibs/*.mpy`), searched before
  `--lib`, and `--recurse` also measures each library the modules import
  ([Measuring RAM](docs/measuring-ram.md)).

- On a handheld's single screen (KMS/DRM on a Miyoo Flip, Mali fbdev on an Anbernic RG28XX),
  START held with SELECT or MENU on the game controller ends the program, as closing the window
  does on a desktop ([Running the lab](docs/running.md#display-buttons-and-sound)).

### Changed

- The Pico bridge takes up to 4 KB per USB transfer in place of one 64-byte packet: USB from the
  computer to the Pico carries about 950 KB/s, twice as much, and a program that sends much to the
  bridge is faster without `--fast-display` too (a full displayio refresh on a PicoPad
  387 → 242 ms). It needs the new bridge firmware (protocol version 4); the lab refuses older
  firmware and asks for the new `.uf2`. Every serial port write of 64·n bytes now goes as two, as
  the bridge ends a transfer only on a short packet.

- `--fast-display`: with SPI on, pin writes and SPI writes go to the Pico bridge in batches
  compressed with LZ4 (`PB_SPI_BATCH_Z`, new bridge firmware), in place of SPI writes compressed
  one by one with deflate. A display driver that sets CS and DC around every small write, as
  adafruit_rgb_display does, now gains as displayio does, and the Pico unpacks LZ4 several times
  faster than it inflated deflate, so a photo gains too. On a PicoPad (Windows), against 1.1:
  `fill()` 130 → 28 ms, `pixel()` 1.15 → 0.1 ms, a full displayio refresh 41 → 25 ms, a photo
  255 → 96 ms ([Real pins with a Pico](docs/real-pins.md#real-pins-with-a-pico---board-pico)).

- The board profiles `measure.py` uses are made again at CircuitPython 11.0.0 (they were made at
  11.0.0-beta.0), with its new built-in names such as `picogame3d`.

- The VS Code extension downloads the latest 1.x release, not only the one it was made with, and
  offers a downloaded program its newer release once a day.

### Fixed

- Windows: the first run of a drive just unpacked or filled reloaded `code.py` once or twice,
  as NTFS updates a folder's own times the first time it is opened after files were made in it.
- Windows: a control API client waiting for the console as the program reset (`wait("up")`
  after `microcontroller.reset()`) could get no answer until its time was up: the old process,
  which waits for the new one, held the request. It answers at the reset now, and the client asks
  the new process.

- `adafruit_hid` waited for USB without end (`Keyboard(usb_hid.devices)` never returned):
  `supervisor.runtime.usb_connected` is `True`, as on a board at a computer.

- Printing a pin that only a board file names (`EPD_SCK` of `feather.toml`, the bus's clock once
  `SCK` names another pin) stopped the program on an assertion; it prints as `board.EPD_SCK`.

- The GC could corrupt the heap after a buffer grew in place (`bytearray +=`, `list.append`):
  the sweep left its last block marked as used, and a later growth tripped an assertion in
  `gc_realloc` or overlapped another object. The port's own fix for the same bug doubled
  upstream's when it was merged.

- With `sys.settrace` built in, every call and generator resume made a frame object even with no
  tracer set, so programs with many calls or generators ran slower and the GC ran more often
  (generators up to hundreds of times slower). Frames are now made only while a tracer is set.

- `keypad` gave events with key numbers that no key has (`<Event: key_number 32319 pressed>`) and
  stray releases when a program read `events` in a tight loop: the timer thread queues each event
  in two parts and the VM could read between them. Reading and clearing the queue now hold the
  timer thread off, as the scan does.

- On a handheld's single screen the board panel opened as a second window: under KMS/DRM (a Miyoo
  Flip) every button press flashed an old frame over the display, under Mali's fbdev (an Anbernic
  RG28XX) the program crashed at the start. The panel stays closed on these screens now; its parts, the trace and the panel's lines work as without a window.

- SIGTERM, Ctrl-\, `/api/quit` and a closed Windows console called exit() from their own thread
  while the VM thread went on; on a Miyoo Flip the GPU driver's teardown then crashed the VM
  thread, and the program restarted in safe mode, holding the screen. The VM thread now ends the
  program, as a closed window does, and releases the pins of a real board on these paths too; a VM
  thread stuck in a call that does not return is ended after 1 s, and a crash while the program
  ends no longer restarts it.

- `CIRCUITPY_PICO_BRIDGE=PORT` with more than one W bridge plugged in gave `_bleio` the virtual
  controller in place of that bridge's Bluetooth; it now takes the Bluetooth of the bridge on that
  port.

- `asyncio` programs, `select.poll` and display frame pacing kept a CPU core busy while they
  waited; they now sleep ([#9](https://github.com/MakerClassCZ/cp-desktop-lab/issues/9)).

- A program that loops without sleeping, with no display refreshing on its own, left the window
  without events: Windows called it not responding after 5 s. The window now gets its events
  every 50 ms whatever the program does.

## 1.1.0

Built on CircuitPython 11.0.0, as 1.0.0.

### Added

- `--lib DIR` imports libraries from a folder of the computer, such as an unpacked bundle, after
  the drive's `lib/`. Python and the web workflow see it read-only at `/.lablib`; many drives
  share one copy, and the drive's edge stays where it is
  ([Running the lab](docs/running.md#run)).
- I2C models in Python: a chip the lab has no model of, written as a class in CPython
  (`cpapi.RegisterModel`), answers the virtual bus for unmodified libraries, from a test
  (`b.attach_model`), beside a running program (`cpapi.py model PORT FILE`) or started by the
  program from its board file (`"python 0x1d model=FILE"`, `--python PATH`)
  ([Models in Python](docs/board-panel.md#models-in-python)).
- A board file's `[board] display = "epaper ..."` makes `board.DISPLAY` the board's e-paper, as a
  MagTag's firmware makes it, in place of the window: its refresh at most every 5 s
  (`Refresh too soon`), `time_to_refresh`, busy time and four greys. `boards/files/magtag.toml`
  has the line commented out ([E-paper](docs/board-panel.md#e-paper)).
- I2C models of the ADXL375 (`adxl375`, by FoamyGuy) and the ADXL345 (`adxl345`, also an
  ADXL343) accelerometers, attached at 0x53 for their libraries.
- `make LVGL=1` builds the lab on CircuitPython's LVGL display core, as the ESP32-P4 boards have
  it (experimental, not in the releases; [Building the lab](docs/building.md#the-lvgl-build-experimental)).

### Changed

- The Pico bridge's firmware writes SPI by DMA while it takes in the next request, so a long SPI
  write runs at the speed of USB: 240x240 RGB565 frames 3.6 → 4.3 fps on a Pico W under Windows.
- `--board pico` gathers the requests it does not wait for (pin writes, SPI writes) into one USB
  write, sent before it waits for a reply, before a delay and from the background task: a
  displayio refresh of a 240x240 ST7789 takes 302 ms in place of 567 ms.
- `--fast-display`: a display on real pins refreshes faster with the same program. displayio sends
  bigger areas, and the Pico bridge gets SPI writes compressed (`PB_SPI_WRITE_Z`, raw deflate,
  inflated on both of the Pico's cores; new bridge firmware). On a PicoPad at 62.5 MHz a full
  320x240 displayio refresh takes 45 ms in place of 385 ms, and picowing runs at 69 frames a
  second in place of 19.5 ([Real pins with a Pico](docs/real-pins.md#real-pins-with-a-pico---board-pico)).
- The macOS packages are signed with a Developer ID and notarized by Apple, so macOS opens the
  program without `xattr -dr com.apple.quarantine`.

### Fixed

- Raspberry Pi 5: the armhf measuring programs failed to load (`ELF load command
  address/offset not page-aligned`) on its 16 KB page kernel; they no longer need SDL2 installed either.
- macOS: files written to the drive just before the start could reload a `code.py` already
  running, as FSEvents reported them late.

## 1.0.0

Built on CircuitPython 11.0.0. 1.0 freezes the lab's interfaces: the command line, the board
file, the panel's language, the `lab` module, the control API, `cpapi`, the MCP server and the
trace. Nothing renamed below keeps its old name; a script that uses one needs the new one.

### Built on CircuitPython 11

Two changes of CircuitPython 11 that a program notices:

- `board.I2C()`, `board.SPI()`, `board.UART()` and `board.STEMMA_I2C()` stay up between runs. A
  later run's `busio.I2C(board.SCL, board.SDA)` gets `SCL in use` until a reset
  (`microcontroller.reset()`) or a new start; use `board.I2C()` in every run, or `busio` in every
  run. The lab prints which bus holds the pin before the error: `board.I2C() from an earlier run
  holds SCL: use board.I2C() again, or reset`.
- A display the program makes (a display bus and a display, a board file's OLED too) is released
  when the run ends unless the program sets `supervisor.runtime.display = display`.
  `board.DISPLAY`, the window, is kept as before.

### Pico bridge protocol

- The program takes a bridge of protocol version 3 (`PB_VERSION_OLDEST`) or newer, no longer
  exactly its own version. What a bridge has comes from HELLO's capability bits (`PB_CAP_*`): a
  module the bridge's firmware lacks raises `NotImplementedError` asking for the new
  `pico-bridge-<board>.uf2`, and the bridge stays usable. A newer bridge only adds commands and
  capability bits.

### Control API, cpapi and the MCP server

- `GET /api/info`: new `api_version` (1); `board_file` (the first file only) -> `board_files`
  (every `--board-file`, in order).
- A time to wait is `timeout_ms` everywhere in the HTTP API, and `wait` is always a text:
  `/api/console` and `/api/trace` `timeout=MS` -> `timeout_ms=MS`; `/api/ble/events`,
  `/api/ble/att` and `/api/ble/smp` `wait=MS` -> `timeout_ms=MS`. `cpapi` and MCP keep seconds.
- `/api/state` part fields as `lab.parts` names them: button `on` -> `pressed`, touch pad `on` ->
  `touched`, LED `on` -> `value`, LED and PWM `colour` -> `color`, speaker `sample_rate` ->
  `rate`, mic `value` -> `level`, mic source `"host"` -> `"mic"`, CC `cc` -> `number`; new
  `pin_name` (the board's name of the pin) beside `pin`.
- `/api/ble` and `/api/state` BLE workflow state `discovery` -> `discover` (as `--ble-workflow
  discover` and `POST /api/ble/discover`).
- `GET /api/ble/crypto` -> `GET /api/ble/test-crypto`, marked test-only.
- `cpapi`: `Board.tap(x, y)` -> `Board.touch_tap(x, y)` (the panel's `tap` is a MIDI note);
  new `cpapi.API_VERSION`; `Board.launch` takes a list of board files and `profile`, `heap_kb`,
  `sockets`.
- MCP: server name `circuitpython` -> `cp-desktop-lab`, `serverInfo.version` `"1.0"` -> the API
  version (`"1"`); `panel`'s argument `commands` -> `lines`; `launch`'s `board_file` takes a list;
  `launch`'s `sockets` minimum 0 -> 1 (the command line refuses 0).
- MCP, confined to what the person who starts the server allows (an agent can be steered by what
  the program prints): `launch`'s `program` is gone (the server's `--program`,
  `CIRCUITPY_PROGRAM` or the build beside it; a bare name is looked up in PATH only, not the
  working directory). New `--root DIR` (default the working directory; a whole disk or the home
  folder is refused): `drive` (a folder in the root, not the root), `board_file` (or a bundled
  one by name), `playbook`, `record`, `audio`'s `save` and a panel `dump` path must resolve inside
  it; `code_file` on the drive; the file tools refuse an attached program's drive outside it.
  `launch`'s `args` takes only the options README lists (paths in the root, serial and GPIO
  devices by their names); `--ffmpeg`, `--api`, `--api-host`, `--debug`, `--drive` and unknown
  options are refused. `attach` takes only `http://127.0.0.1:PORT/` or `localhost`. Tools carry
  annotations (`readOnlyHint`, `destructiveHint`, `openWorldHint`) from protocol 2025-03-26, and
  the descriptions of tools that return the program's output call it untrusted.

### The lab module and sensor channels

- The drive is the program's whole filesystem: `..` above the top (`open("/../x")`, `../x`),
  a link out of the directory and, on Windows, a `:` in a name raise `OSError` (ENOENT); they
  reached the computer's files. `lab.screenshot(path)` takes a relative path without `..`
  ending in `.png` or `.bmp`, in the directory the lab started in (it took any path, and any
  other ending as a BMP); `lab.panel("dump NAME PATH")` the same with `.ppm`, also there (it
  wrote relative to the drive's working directory). `ValueError` otherwise. A new `VfsPosix`
  (`type(storage.getmount("/"))()`) raises `OSError` (EPERM), `open()` of a number EBADF. New
  `--host-files`: everything as before. The control API, a playbook and the key script still
  dump to any path.
- `lab.parts.Button(pin, pressed="low")` -> `Button(pin, active="low")`; the key that presses it
  is its own keyword, `key="Z"` (it was smuggled in as `pressed="low key=Z"`). `.pressed` is
  still the bool.
- Sensor channels have the full names the Adafruit libraries use: `temp` -> `temperature`,
  `hum` -> `humidity`, `press` -> `pressure`, `prox` -> `proximity`, `volt` -> `voltage`. They
  are `lab.parts` attributes (`env.temperature`), panel targets (`set ENV.temperature 24.5`), part
  names in `/api/state` (`ENV.temperature`) and trace lines (`PANEL ENV.temperature = ...`).
  `percent`, `moisture`, `co2`, `x`/`y`/`z` and the rest are unchanged.
- README lists the parts a board file has that `lab.parts` does not (DS18B20, gamepad, shift
  register, touchscreens, displays, SD card, AirLift); `lab.attached` never had them.

### Board files

- Section `[i2s]` -> `[speaker]`, after the part, as the other sections are (`audiobusio` and
  `audiopwmio` both play through it).
- `[board] display = "WxH"` -> `display_size = "WxH"` (`display=` elsewhere names a display).
- `[shiftreg]` `keys=B,A,...` -> `buttons=B,A,...` (they are gamepad buttons; `keys=` in
  `[gamepad]` is keyboard keys). A word a shift register does not know now stops the start.
- `[encoder]` `"b=PIN"` -> `"pin_b=PIN"`, as `lab.parts.Encoder(pin_a, pin_b)`.
- The board files in `boards/files/` and `examples/` use the new names.

### The panel's lines

- The language is "panel lines" everywhere: the error says "not a panel line" (was "not a panel
  command"), MCP's `panel` takes `lines` (see above), and README has one table of the verbs.
- `tap NAME` on anything but a MIDI keyboard now says that `tap` plays a MIDI note and names
  press and release; `cpapi`'s touchscreen tap is `touch_tap` (see above).
- The fault filter `addr=` -> `address=` (`fault i2c nack address=0x18`), as `lab.parts` and the
  board file spell it.
- `CIRCUITPY_SDL_KEYS` -> `CIRCUITPY_TEST_KEYS`, and the key script is test-only: `--playbook` is
  the way to drive a program from a file.

### The trace

- `--trace-bus PATH` -> `--trace PATH`: it traces much more than buses. README's "Tracing the
  buses" is now "The trace" and lists the first words.
- A line's first word is always its kind. What a virtual I2C device does starts with `I2CDEV`:
  `PCA9685 3 ...` -> `I2CDEV PCA9685 3 ...`, `CRICKIT SERVO1 ...` -> `I2CDEV CRICKIT SERVO1 ...`,
  `HAPTIC plays 47` -> `I2CDEV HAPTIC plays 47`.
- `NEOPIXEL` and `PULSEOUT` name the pin by the board's name, as every other line does:
  `NEOPIXEL GPIO14 ...` -> `NEOPIXEL NEOPIXEL ...`, `PULSEOUT GPIO21 ...` -> `PULSEOUT IR_TX ...`
  (`GPIOn` only for a pin with no other name).
- An analog input's slider is `ANALOG`, as an `AnalogOut` is: `PANEL A0 = 40000 (2.014 V)` ->
  `ANALOG A0 = 40000 (2.014 V)`. `PANEL` is left to sensors, the mic and the DS18B20.
- The VS Code extension passes `--trace`.

### The command line and the environment

- `--spi PATH` -> `--spidev PATH` (the gpiochip board's spidev device).
- The web workflow (`CIRCUITPY_WEB_API_PASSWORD`) and its display stream listen on 127.0.0.1;
  they listened on every interface. `--web-host ADDR` (`0.0.0.0` for every interface) puts them
  on the network again. A browser on the same computer works as before.
- Every option also takes `--opt=value`. Sizes take `K`, `M` or `G` (`--heap 512K`, `--ram 64M`,
  `--drive-size 32M`); a bare number keeps the option's unit (MB for `--ram` and
  `--drive-size`, KB for `--heap`).
- A wrong option or value prints one line naming it (`--sockets takes 1 to 1024, not 2000`,
  `--board needs a value`, `unknown option --x`) and exits 2, where it printed the whole usage. A
  ninth `--neopixel` and a non-numeric `--i2c-bus` are such errors, no longer the usage.
- `--ble on` is the virtual controller, as `[board] ble = "on"` is (it was taken for a port name).
- `CIRCUITPY_BLE_VIRTUAL_FAULT` -> `CIRCUITPY_TEST_BLE_FAULT`; with `CIRCUITPY_TEST_HARD_FAULT`,
  `CIRCUITPY_TEST_KEYS` and `GET /api/ble/test-crypto` it is test-only: for the lab's own tests,
  not a stable interface.

### Pico bridge constants

- Names only; the command values on the wire are unchanged: `I2C_DEINIT` -> `I2C_STOP`,
  `SPI_DEINIT` -> `SPI_STOP` (as `PWM_STOP`, `UART_STOP`), `ENC_*` -> `ENCODER_*`, `OW_*` ->
  `ONEWIRE_*` (with `OW_INTERNAL_PULLUP` -> `ONEWIRE_INTERNAL_PULLUP`), `PULSEIN_*` ->
  `PULSE_IN_*` and `PULSEOUT` -> `PULSE_OUT`, as their capability bits are named; `PB_` in
  `protocol.h`, bare in `bridge.py`.

### Debugging

- Conditional breakpoints, hit counts (`N`, `>= N`, `% N`, ...) and logpoints. A condition that
  raises stops and says why once in the Debug Console.
- Exception filters `raised` ("Raised Exceptions", off) and `uncaught` ("Uncaught Exceptions",
  on): the old `all` filter is `raised`. Either stops once per exception, not in each frame it
  leaves; `uncaught` stops where the exception is raised, with its variables, before `code.py`
  ends. The `exceptionInfo` request gives its type and message. Core: the settrace build keeps
  each traced frame's open try blocks (`py/vm.c`) and the frame tells whether an `except` clause
  covers it (`frame.f_catches`, `py/profile.c`).
- A breakpoint on a line without code moves to the next line with code, or is unverified with a
  message after the last one.
- Loops trace as in CPython, so breakpoints, hit counts and steps in them are right: the `for`
  line was traced twice per pass, and the last line of a `for i in range(...)` or `while` body
  once before the first pass (its test ran there). Core, settrace build only: a jump back
  retraces its line (`py/vm.c`), and while a trace function is set those loops compile with the
  test at the top (`py/compile.c`); the program runs them as before without the debugger.
- `test_dap.py` covers pause, disconnect, terminate, a breakpoint in `lib/`, expanding dicts,
  lists and objects, and step over a call.
- The debug port needs a token: the program takes `CIRCUITPY_DEBUG_TOKEN` or makes one and
  prints it (`circuitpython: debug port 5678 token ...`), and the editor's `launch` or `attach`
  request carries it as `"token"`, or as `"tokenProof"`, the hex SHA-256 of the
  `circuitpythonNonce` from the `initialize` response and the token. A connection must start with `initialize`, then `launch` or
  `attach`; the `initialized` event comes after that request, no longer after `initialize`.
  Anything but a single `Content-Length` header (an HTTP POST from a web page), a body that is
  no JSON object or longer than 64 KiB, or a wrong token closes that connection, and the adapter
  keeps waiting. The VS Code extension does this by itself for F5; attaching by hand takes the
  printed token (the extension asks for it).

### The VS Code extension

- 0.5.0, ready for the Visual Studio Marketplace and Open VSX: it finds the program (launch.json,
  `cpDesktopLab.program`, its own download, PATH) and offers to download the release it was
  packaged with, sha256-checked; `program` is optional and F5 works without a launch.json. The
  Windows zip no longer holds the `.vsix`; it is a file of its own on the release
  (`vscode/CHANGELOG.md`).

### Documentation

- README is an index; the manual is pages in `docs/` (running, the board panel, real pins,
  Bluetooth, debugging, automation, AI assistants, measuring RAM, building), with a new
  Getting started. The packages carry `docs/`, and the Linux packages a README.txt.
- The product is CP Desktop Lab in README, AGENTS.md, GLOSSARY.md and the release READMEs.
- README documents what was missing: every `--board`, `--list-usb`, `--ble on`/`virtual`,
  `CIRCUITPY_PICO_BRIDGE`, `max=` on the streams, the launch options of the command line, `cpapi`
  and MCP side by side, and which parts come only from a board file.

### Fixed

- Windows: printing an enum value (`supervisor.RunReason.STARTUP`, `busio.UART.Parity.EVEN`)
  could crash the program: `%q` read a 32-bit argument as 64 bits (`py/mpprint.c`).
- A reload while a socket waited in `accept()`, as when a file is saved while the debug adapter
  waits for the editor, crashed the program instead of running the new `code.py`.
- The board panel: long part names covered the sliders, and a slider set more decimals than the
  panel showed (27.50 shown, 27.498 read); it sets the value it shows.
