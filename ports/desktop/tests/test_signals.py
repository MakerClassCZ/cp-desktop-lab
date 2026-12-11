"""The termination signals: python3 test_signals.py /path/to/circuitpython

SIGTERM ends the program on its VM thread, as a closed window does: status 143, no hard fault and
no safe mode. A VM thread that cannot take it (a blocking call in C) is ended after 1 s.
"""

import os, signal, sys, time
from harness import Run, check, drive

if sys.platform == "win32":
    print("SKIP the termination signals are POSIX")
    sys.exit(0)

DRAW = """import board, displayio
bitmap = displayio.Bitmap(board.DISPLAY.width, board.DISPLAY.height, 2)
palette = displayio.Palette(2); palette[1] = 0xffffff
group = displayio.Group(); group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
board.DISPLAY.root_group = group
print("drawing")
x = 0
while True:
    bitmap.fill(0)
    bitmap[x, 10] = 1
    x = (x + 1) % board.DISPLAY.width
"""

SLEEP = 'import time\nprint("sleeping")\ntime.sleep(600)\n'

# open() of a FIFO with no writer waits in the kernel, where no background task runs.
BLOCKED = 'print("blocked")\nopen("fifo").read()\n'


def term(code, ready, files=None):
    """(exit status, seconds from SIGTERM to the end, console) of code.py stopped by SIGTERM."""
    d = drive(code)
    for name in files or ():
        os.mkfifo(os.path.join(d, name))
    b = Run(["--drive", d])
    if not b.wait_for(ready, 15):
        b.stop()
        return None, None, b.text()
    start = time.time()
    b.p.send_signal(signal.SIGTERM)
    try:
        rc = b.p.wait(timeout=10)
    except Exception:
        rc = None
    took = time.time() - start
    b.stop()
    return rc, took, b.text()


for name, code, ready, files in (
    ("drawing", DRAW, "drawing", None),
    ("sleeping", SLEEP, "sleeping", None),
):
    rc, took, out = term(code, ready, files)
    check(
        "SIGTERM while %s: status 143 on the VM thread, at once" % name,
        rc == 143 and took < 0.9 and "hard fault" not in out and "safe mode" not in out,
        (rc, took, out[-400:]),
    )

rc, took, out = term(BLOCKED, "blocked", ["fifo"])
check(
    "SIGTERM while code.py waits in C: status 143 after 1 s",
    rc == 143 and 0.9 <= took < 3 and "hard fault" not in out,
    (rc, took, out[-400:]),
)
