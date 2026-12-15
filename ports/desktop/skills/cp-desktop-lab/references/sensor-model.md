# A model of a sensor in Python

For a chip the lab does not have. The model is a class in the computer's Python; `code.py` and its library stay unchanged.

1. From the library's source list the registers it touches: the chip id it checks, the bits it waits for
   (data ready, reset finished), the data registers, their width, byte order, sign and scale.
2. Pick the base class by the register width:
   - `cpapi.RegisterModel`: registers of 8 bits. Fill `self.registers`, override `register(reg, values)` for the data.
     Its pointer moves on by one with **each byte**.
   - `cpapi.I2CModel`: anything else. With registers of 16 bits the pointer must stay for both bytes, so
     `RegisterModel` would return the wrong second byte.
3. Each value the user changes is a `cpapi.Channel(name, unit, min, max, start)`; `values[name]` has it at each read.
   Give it the unit the program prints: set to 250, the program shows 250. Where the library returns raw counts
   (`VEML7700.light`), the channel is in counts, not in a unit you would have to convert.

An INA219 (registers of 16 bits, high byte first):

```python
import cpapi


class INA219(cpapi.I2CModel):
    channels = [cpapi.Channel("voltage", "V", 0, 26, 5), cpapi.Channel("current", "mA", -2000, 2000, 100)]

    def __init__(self):
        self.pointer = 0
        self.registers = {0x00: 0x399F}  # the configuration after power-on

    def write(self, data, values):
        if data:
            self.pointer = data[0]
        if len(data) == 3:
            self.registers[self.pointer] = data[1] << 8 | data[2]

    def read(self, n, values):
        if self.pointer == 0x02:  # bus voltage: 4 mV a count from bit 3, bit 1 = conversion ready
            raw = round(values["voltage"] / 0.004) << 3 | 0x2
        elif self.pointer == 0x04:  # current: 0.1 mA a count, signed
            raw = round(values["current"] * 10) & 0xFFFF
        else:
            raw = self.registers.get(self.pointer, 0)
        return raw.to_bytes(2, "big")[:n]
```

Attach it with a line in a board file, the path from that file's folder:

```toml
[i2c]
POWER = "python 0x40 model=ina219_model.py"
```

`circuitpython --drive CIRCUITPY --board-file board.toml` starts the model itself (Python from `CIRCUITPY_PYTHON`, else
the `PATH`) and shows its sliders. Always name the address in the board file: another model may belong to it, and would
answer before yours. From a test: `b.attach_model(INA219(), address=0x40, reload=True)`.

Over MCP a board file with `model=` is refused, since it runs a program. Use cpapi from a shell, or give the library a
small fake I2C object in `code.py`.

Check it: set at least a positive, a zero and, where the chip has them, a negative value, and compare the program's
output. `--trace -` shows each transfer. `raise cpapi.Nack` refuses one. A model shows that library and model agree on
the protocol; compare the register layout with the datasheet, not only with the library.

More: "Models in Python" in `docs/board-panel.md`.
