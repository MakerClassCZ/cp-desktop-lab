# Real pins

`circuitpython --list-boards` shows which adapter is plugged in. Only one is used at a time.

| Adapter | `--board` | Needs | Has |
|---|---|---|---|
| Raspberry Pi Pico, Pico W, 2, 2 W | `pico` | the bridge firmware, no driver | most: I2C, SPI, UART, analog, PWM, NeoPixel |
| MCP2221A | `mcp2221` | nothing on Windows and macOS, a udev rule on Linux | I2C, 4 pins, analog |
| FT232H | `ft232h` | WinUSB driver on Windows, a udev rule on Linux, libusb | I2C, SPI, digital pins |
| a Raspberry Pi's own header | `gpiochip` | the `gpio`, `i2c`, `spi` groups | I2C, SPI, digital pins |

A user with a Pico and no adapter needs to buy nothing.

## Pico

1. Download `pico-bridge-pico.uf2` (`-picow`, `-pico2`, `-pico2w` for the others) from the lab's latest release:
   `https://github.com/MakerClassCZ/cp-desktop-lab/releases/latest/download/pico-bridge-pico.uf2`.
2. Hold BOOTSEL, plug the Pico in, copy the file to the `RPI-RP2` (`RP2350`) drive. The drive goes away and no CIRCUITPY
   appears: that is right. It replaces the CircuitPython that was there.
3. Wire the sensor with the Pico unplugged: 3V3 (pin 36), GND (38), SDA to GP4 (6), SCL to GP5 (7).
4. There is no `board.I2C()`, as on a Pico's CircuitPython: `i2c = busio.I2C(board.GP5, board.GP4)` (SCL, SDA).
5. `circuitpython --board pico --drive DRIVE`. With more Picos plugged in: `--board pico=SERIAL` from `--list-boards`.

## FT232H

- **Empty scan, no error: the "I2C Mode" switch on Adafruit's board is off.** It is the first thing to check. The chip reads SDA back
  on D2, and the switch ties D1 and D2 together; a breakout without it needs a wire between them. Drivers then say
  `No I2C device at address`.
- The STEMMA QT connector is the same bus as `board.I2C()` (SCL = D0, SDA = D1).
- `cannot open FT232H: Access denied` on Linux: add to `/etc/udev/rules.d/99-ft232h.rules`
  `SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6014", MODE="0666"`, then **unplug the board and plug it in again**.
- Windows: Zadig, Options > List All Devices, "USB Serial Converter" 0403 6014, WinUSB, Replace Driver. It is no COM port after that.
- No PWM, analog, UART or NeoPixel; inputs have fixed pull-ups.

## MCP2221A

- Linux rule, in `/etc/udev/rules.d/99-mcp2221.rules`, and then unplug and plug in:
  `KERNEL=="hidraw*", ATTRS{idVendor}=="04d8", ATTRS{idProduct}=="00dd", MODE="0666"`.
- No SPI and no pull-ups on its pins.

## When nothing answers

1. Does the lab start without an error? Then the driver and the permission are fine: do not send the user there.
2. FT232H: the switch. Pico: SDA and SCL swapped, or other pins than the code's.
3. `--trace -` shows each probe and its NACK.
4. Cable, power (3.3 V), the address (a BME280 is 0x76 or 0x77).

Details, limits and speeds: `docs/real-pins.md`.
