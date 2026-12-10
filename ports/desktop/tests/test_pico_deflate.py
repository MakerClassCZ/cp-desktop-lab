"""The Pico bridge's deflate encoder (tools/pico-bridge/deflate.c): python3 test_pico_deflate.py

Builds test_deflate.c with the host's C compiler ($CC, else cc) and checks what it writes with
Python's zlib. Needs no program and no hardware.
"""

import os, random, struct, subprocess, sys, tempfile, zlib

T = os.path.dirname(os.path.abspath(__file__))
# Beside the tests when ci-test.sh copied them, else in the port's tools.
PB = os.path.join(T, "pico-bridge")
if not os.path.isdir(PB):
    PB = os.path.join(T, "..", "tools", "pico-bridge")


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[-500:]))


exe = os.path.join(tempfile.mkdtemp(), "test_deflate")
cc = subprocess.run(
    [os.environ.get("CC", "cc"), "-Wall", "-Werror", "-O2", "-I", PB, "-o", exe]
    + [os.path.join(PB, f) for f in ("test_deflate.c", "deflate.c")],
    capture_output=True,
    text=True,
)
check("test_deflate.c builds", cc.returncode == 0, cc.stderr)
if cc.returncode != 0:
    sys.exit(0)


def deflate(data, cap=None):
    r = subprocess.run([exe] + ([str(cap)] if cap else []), input=data, capture_output=True)
    return r.stdout if r.returncode == 0 else None


rng = random.Random(1)
rgb = lambda r, g, b: struct.pack(">H", (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3)
row = b"".join(rgb(x, 2 * x, 255 - x) for x in range(240))
cases = {
    "nothing": b"",
    "one byte": b"\x42",
    "two bytes": b"\x42\x43",
    "258 equal bytes": b"\x07" * 258,
    "259 equal bytes": b"\x07" * 259,
    "4096 zeros": bytes(4096),
    "a run of one RGB565 colour": rgb(255, 0, 0) * 2048,
    "the same row again (distance 480)": (row * 9)[:4096],
    "every byte value": bytes(range(256)) * 16,
    "noise": bytes(rng.getrandbits(8) for _ in range(4096)),
    "text": (b"The quick brown fox jumps over the lazy dog. " * 100)[:4096],
}
for name, data in cases.items():
    out = deflate(data)
    try:
        back = zlib.decompress(out, -15) if out is not None else None
    except zlib.error as e:
        back = e
    check(
        "%s: zlib reads it back (%d -> %s bytes)" % (name, len(data), len(out) if out else "-"),
        back == data,
        back,
    )

check("a run of one colour shrinks over 50x", len(deflate(rgb(255, 0, 0) * 2048)) * 50 < 4096)
check("the same row again shrinks over 4x", len(deflate((row * 9)[:4096])) * 4 < 4096)
check("noise that does not fit the cap: none", deflate(cases["noise"], cap=4000) is None)
check("over 4096 bytes: none", deflate(bytes(4097)) is None)
