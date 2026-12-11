"""The Pico bridge's LZ4 decoder (tools/pico-bridge/unlz4.c): python3 test_pico_lz4.py

Builds test_unlz4.c with the host's C compiler ($CC, else cc) and checks it against bridge.py's
lz4() and unlz4(), on blocks it must read and on broken ones it must refuse. Needs no program and
no hardware.
"""

import os, random, struct, subprocess, sys, tempfile

T = os.path.dirname(os.path.abspath(__file__))
# Beside the tests when ci-test.sh copied them, else in the port's tools.
PB = os.path.join(T, "pico-bridge")
if not os.path.isdir(PB):
    PB = os.path.join(T, "..", "tools", "pico-bridge")
sys.path.insert(0, PB)
import bridge as pb


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[-500:]))


exe = os.path.join(tempfile.mkdtemp(), "test_unlz4")
cc = subprocess.run(
    [os.environ.get("CC", "cc"), "-Wall", "-Werror", "-O2", "-I", PB, "-o", exe]
    + [os.path.join(PB, f) for f in ("test_unlz4.c", "unlz4.c")],
    capture_output=True,
    text=True,
)
check("test_unlz4.c builds", cc.returncode == 0, cc.stderr)
if cc.returncode != 0:
    sys.exit(0)


def unlz4(block, cap=4096):
    r = subprocess.run([exe, str(cap)], input=block, capture_output=True)
    return r.stdout if r.returncode == 0 else None


rng = random.Random(1)
rgb = lambda r, g, b: struct.pack(">H", (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3)
row = b"".join(rgb(x, 2 * x, 255 - x) for x in range(240))
cases = {
    "one byte": b"\x42",
    "12 bytes": b"abcdefghijkl",
    "4096 zeros": bytes(4096),
    "a run of one RGB565 colour": rgb(255, 0, 0) * 2048,
    "the same row again (distance 480)": (row * 9)[:4096],
    "every byte value": bytes(range(256)) * 16,
    "noise": bytes(rng.getrandbits(8) for _ in range(4096)),
    "text": (b"The quick brown fox jumps over the lazy dog. " * 100)[:4096],
    "a batch of records": b"".join(
        bytes([pb.BATCH_PIN, 17, i & 1, pb.BATCH_SPI, 5, 0, 0x2A, 0, i, 0, (i + 1) & 0xFF])
        for i in range(256)
    )[:4096],
}
for name, data in cases.items():
    block = pb.lz4(data)
    check(
        "%s: the bridge reads it back (%d -> %d bytes)" % (name, len(data), len(block)),
        unlz4(block) == data and pb.unlz4(block) == data,
        (unlz4(block) == data, pb.unlz4(block) == data),
    )

check("a run of one colour shrinks over 50x", len(pb.lz4(rgb(255, 0, 0) * 2048)) * 50 < 4096)
check("an empty block: nothing", unlz4(b"\x00") == b"")
z = pb.lz4(bytes(4096))
check("over the cap: refused", unlz4(z, cap=4095) is None and pb.unlz4(z, cap=4095) is None)
broken = {
    "a match before the start": bytes([0x10, 0x41, 0x05, 0x00]),
    "offset 0": bytes([0x10, 0x41, 0x00, 0x00]),
    "literals past the end": bytes([0x50, 0x41, 0x42]),
    "a long length cut off": bytes([0xF0, 0xFF]),
    "half an offset": bytes([0x10, 0x41, 0x01]),
    "a match length cut off": bytes([0x1F, 0x41, 0x01, 0x00, 0xFF]),
}
for name, block in broken.items():
    check("%s: refused" % name, unlz4(block) is None and pb.unlz4(block) is None)
# Every cut of a real block reads no more than the block had, and never crashes.
z = pb.lz4(cases["text"])
cut = [unlz4(z[:k]) for k in range(len(z))]
check(
    "every cut of a block: refused or a start of the bytes",
    all(c is None or cases["text"].startswith(c) for c in cut),
)
