# Virtual sensors, buttons and displays

With the sensor's Adafruit library nothing needs setting up: the first transfer plugs the model in. A board
file is needed to give it a name, to have two, for code that does not use the library, and for pins and parts.

```toml
[pins]
ALARM = "GPIO5"          # a name of your own for GPIO0-GPIO27
[led]
ALARM = "red"
[button]
GPIO4 = "key=Z"
[neopixel]
GPIO14 = "8x8 serpentine"
[analog]
GPIO21 = ""
[i2c]
ENV = "bme280"           # NAME = "MODEL [ADDRESS]"
ACCEL = "lis3dh 0x19"
[spi]
TFT = "st7789 240x240 cs=GPIO9 dc=GPIO10"
```

A pin number above 27 (an ESP32-S3's GPIO48) does not exist here: give the name to a free one, programs use the name. The
size of `board.DISPLAY` is `display_size = "128x64"` under `[board]`.

E-paper: an `EPaperDisplay` on the virtual SPI bus gets a panel named `EPD` by itself. `EPD = "epaper cs=D9 refresh_ms=1500"` under
`[spi]` sets how long it is busy, `"epaper cs=D9 stuck"` one that never becomes ready. `state()` counts its `refreshes`. The minutes
between refreshes pass at once with `--fast-time`.

Every line is `NAME = "VALUE"` under its section. There is no `[[parts]]`, no `kind =` and no `address =`.
Pass the file with `--board-file`. A wrong line stops the start, and the message lists the models and sections.

Move things with panel lines (`b.panel()` in cpapi, the `panel` tool over MCP, `lab.panel()` in the program):
`set ENV.temperature 35`, `press ALARM_BUTTON`, `release ALARM_BUTTON`, `turn ENC 2`, `touch DISPLAY 120 80`.
Names come from the board file, or from the model for a part that appeared by itself; `state()` lists them.

- The program reads a new value at its next read: wait for its output, do not sleep a fixed time.
- The display holds the console until the program draws its first frame. Wait for the program's text before a picture.
- A sensor at an address with no known library gets the first model of that address (0x68 a DS3231 clock, 0x48 a
  touch controller). "Failed to find ..., check your wiring" in the lab mostly means this: see [sensor-model.md](sensor-model.md).
- Failures on purpose: `fault i2c nack address=0x44 once`, `fault sd.write error`, `fault wifi.link drop once`.
  The `faults` list shows such rules, not crashes.

All models, sections and panel lines: `docs/board-panel.md`. Faults and the playbook: `docs/automation.md`.
