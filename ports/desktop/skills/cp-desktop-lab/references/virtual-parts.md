# Virtual sensors, buttons and displays

With a sensor's Adafruit library nothing needs setting up: the first transfer plugs its model in. A board file is needed to name
it, to have two, for code without the library, and for pins and other parts. Two files can be combined: the board, then what is
connected to it.

```toml
[pins]
RELAY = "GPIO5"          # a name of your own for GPIO0-GPIO27
[led]
RELAY = "red"
[button]
GPIO4 = "key=Z"          # the key that presses it in the window
[neopixel]
GPIO14 = "8x8 serpentine"
[analog]
GPIO21 = ""
[i2c]
ROOM = "sht4x"           # NAME = "MODEL [ADDRESS]"
TILT = "lis3dh 0x19"
[spi]
TFT = "st7789 240x240 cs=GPIO9 dc=GPIO10"
[board]
display_size = "240x135" # board.DISPLAY
```

Every line is `NAME = "VALUE"` under its section. A wrong one stops the start, and the message lists what is possible. Pins above 27,
as on an ESP32, do not exist here: give the name to a free one. All sections and models are in `docs/board-panel.md`.

**Moving them.** The same lines work everywhere: `b.panel()` in cpapi, the `panel` tool over MCP, `lab.panel()` in the program, a playbook.

`set ROOM.temperature 24.5`, `press NAME`, `release NAME`, `turn ENC 2`, `touch DISPLAY 120 80`, `untouch DISPLAY`

Names come from the board file, or from the model for a part that appeared by itself; `state()` lists them.

- The program sees a new value at its next read: wait for what it prints, not for a fixed time.
- An unknown chip gets the first model of its address, and its library then says "Failed to find ..., check your wiring":
  see [sensor-model.md](sensor-model.md).
- `fault ...` lines make a transfer, the card or the network fail on purpose (`docs/automation.md`). `faults` lists these rules, not crashes.
