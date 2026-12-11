"""The Pico bridge's protocol in Python (protocol.h, frame.c): for the tests and check_device.py."""

VID, PID = 0xCAFE, 0x4005
VERSION = 4  # what this firmware speaks
VERSION_OLDEST = 4  # the oldest the host talks to; newer ones too, by their capabilities
PAYLOAD_MAX = 4096

HELLO, RESET = 0x00, 0x01
GPIO_CONFIG, GPIO_WRITE, GPIO_READ, GPIO_READ_ALL = 0x10, 0x11, 0x12, 0x13
I2C_CONFIG, I2C_WRITE, I2C_READ, I2C_STOP = 0x20, 0x21, 0x22, 0x23
SPI_CONFIG, SPI_WRITE, SPI_TRANSFER, SPI_STOP = 0x30, 0x31, 0x32, 0x33
SPI_BATCH_Z = 0x35  # u16 len, an LZ4 block of the records
BATCH_SPI, BATCH_PIN = 0x00, 0x01  # SPI_BATCH_Z records: u16 len, data; pin, level
ADC_READ = 0x40
PWM_START, PWM_DUTY, PWM_FREQ, PWM_STOP = 0x50, 0x51, 0x52, 0x53
NEOPIXEL = 0x60
UART_START, UART_WRITE, UART_READ, UART_STOP = 0x70, 0x71, 0x72, 0x73
ENCODER_START, ENCODER_READ, ENCODER_STOP = 0x80, 0x81, 0x82
PULSE_IN_START, PULSE_IN_READ, PULSE_IN_STOP, PULSE_OUT = 0x90, 0x91, 0x92, 0x93
ONEWIRE_RESET, ONEWIRE_READ_BIT, ONEWIRE_WRITE_BIT = 0xA0, 0xA1, 0xA2
ONEWIRE_INTERNAL_PULLUP = 1
COUNT_START, COUNT_READ, COUNT_STOP = 0xB0, 0xB1, 0xB2

GPIO_OUTPUT, GPIO_OPEN_DRAIN, GPIO_PULL_SHIFT = 0x01, 0x02, 2
PULL_NONE, PULL_UP, PULL_DOWN = 0, 1, 2
NO_PIN = 0xFF
PARITY_NONE, PARITY_EVEN, PARITY_ODD = 0, 1, 2

OK, BAD_COMMAND, BAD_PIN, NACK, TIMEOUT, BAD_ARG, TOO_LONG, PIN_IN_USE = range(8)
BOARDS = ("pico", "pico_w", "pico2", "pico2_w")
CAP_GPIO, CAP_I2C, CAP_SPI, CAP_BLE = 1, 2, 4, 8
CAP_ADC, CAP_PWM, CAP_NEOPIXEL, CAP_UART, CAP_ENCODER, CAP_PULSE = 16, 32, 64, 128, 256, 512
CAP_ONEWIRE, CAP_COUNT, CAP_SPI_BATCH = 1024, 2048, 8192  # 4096 was SPI_WRITE_Z
CAP_ALL = 0x2FFF & ~CAP_BLE  # what the firmware has, Bluetooth aside (W boards only)
# The capability a command needs, by its group (cmd & 0xF0).
CAP_OF = {
    0x00: CAP_GPIO,
    0x10: CAP_GPIO,
    0x20: CAP_I2C,
    0x30: CAP_SPI,
    0x40: CAP_ADC,
    0x50: CAP_PWM,
    0x60: CAP_NEOPIXEL,
    0x70: CAP_UART,
    0x80: CAP_ENCODER,
    0x90: CAP_PULSE,
    0xA0: CAP_ONEWIRE,
    0xB0: CAP_COUNT,
}


def encode(seq, cmd, payload=b""):
    if len(payload) > PAYLOAD_MAX:
        raise ValueError("payload over %d bytes" % PAYLOAD_MAX)
    return (len(payload) + 2).to_bytes(2, "little") + bytes([seq & 0xFF, cmd]) + bytes(payload)


def write(port, data):
    """data to a serial port: a write of 64*n bytes goes as two, as the bridge ends a transfer on a
    short packet only and the hosts send no zero-length one."""
    if len(data) > 1 and len(data) % 64 == 0:
        port.write(data[:-1])
        data = data[-1:]
    port.write(data)


def lz4(data):
    """data as an LZ4 block (lz4_Block_format.md), greedy matches of a hash of 4 bytes."""
    out = bytearray()
    n = len(data)
    last = n - 12  # a match starts at least 12 bytes before the end, the last 5 are literals
    seen = {}
    lit = i = 0

    def length(v):
        while v >= 255:
            out.append(255)
            v -= 255
        out.append(v)

    while i < last:
        key = data[i : i + 4]
        j = seen.get(key)
        seen[key] = i
        if j is None or i - j > 65535:
            i += 1
            continue
        m = 4
        while i + m < n - 5 and data[j + m] == data[i + m]:
            m += 1
        nlit = i - lit
        out.append(min(nlit, 15) << 4 | min(m - 4, 15))
        if nlit >= 15:
            length(nlit - 15)
        out += data[lit:i]
        out += (i - j).to_bytes(2, "little")
        if m - 4 >= 15:
            length(m - 19)
        i += m
        lit = i
    nlit = n - lit
    out.append(min(nlit, 15) << 4)
    if nlit >= 15:
        length(nlit - 15)
    out += data[lit:]
    return bytes(out)


def unlz4(block, cap=PAYLOAD_MAX):
    """An LZ4 block's bytes, as the firmware's pb_unlz4; None when it is malformed or over cap."""
    out = bytearray()
    i = 0

    def length(v):
        nonlocal i
        while True:
            if i >= len(block):
                return None
            b = block[i]
            i += 1
            v += b
            if b != 255:
                return v

    while i < len(block):
        token = block[i]
        i += 1
        n = token >> 4
        if n == 15 and (n := length(n)) is None:
            return None
        if i + n > len(block) or len(out) + n > cap:
            return None
        out += block[i : i + n]
        i += n
        if i == len(block):
            break
        if len(block) - i < 2:
            return None
        off = int.from_bytes(block[i : i + 2], "little")
        i += 2
        if off == 0 or off > len(out):
            return None
        n = (token & 15) + 4
        if token & 15 == 15 and (n := length(n)) is None:
            return None
        if len(out) + n > cap:
            return None
        for _ in range(n):
            out.append(out[-off])
    return bytes(out)


class Reader:
    """Frames from a byte stream: feed() returns the (seq, cmd, payload) that became whole."""

    def __init__(self):
        self.buf = b""

    def feed(self, data):
        self.buf += bytes(data)
        out = []
        while len(self.buf) >= 2:
            after = int.from_bytes(self.buf[:2], "little")
            if after < 2 or after > PAYLOAD_MAX + 2:
                self.buf = b""
                raise ValueError("frame length %d" % after)
            if len(self.buf) < 2 + after:
                break
            out.append((self.buf[2], self.buf[3], self.buf[4 : 2 + after]))
            self.buf = self.buf[2 + after :]
        return out
