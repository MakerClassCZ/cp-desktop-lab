# A BME280 without a BME280

`code.py` is the BME280 Learning Guide's example, unchanged. The virtual board has no BME280, so
one is plugged in at 0x77 when the library asks for it (the terminal says so) and the board panel
shows its temperature, humidity and pressure sliders; moving one changes what the program prints.

    ./circuitpython --drive examples/bme280/CIRCUITPY

The REPL reaches the sensor too: `import lab`, then `lab.attached["BME280"].temperature = 35`.

`graph.py` is the same sensor on the display: the temperature in large digits and the last minute
as bars, blue to red. `--code` runs it in place of `code.py`, which stays as it is:

    ./circuitpython --drive examples/bme280/CIRCUITPY --code graph.py

`lib/` has `adafruit_bme280` and `adafruit_display_text` from the bundle. The same files run on a
board with a real BME280, or here with one through an FT232H (`--board ft232h`).
