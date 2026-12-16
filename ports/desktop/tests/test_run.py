"""cpapi.py run, one run of a script from the command line: python3 test_run.py /path/to/circuitpython"""

import os, subprocess, sys, tempfile
from harness import BIN, HEADLESS, check, cpapi, launch, picture

CPAPI = os.path.join(os.path.dirname(os.path.abspath(cpapi.__file__)), "cpapi.py")
W = tempfile.mkdtemp()


def run(code, *args, timeout=90, env=None):
    """cpapi.py run on code.py: (exit status, what it printed)."""
    path = os.path.join(W, "code.py")
    open(path, "w").write(code)
    p = subprocess.run(
        [sys.executable, CPAPI, "run", BIN, path] + list(args),
        capture_output=True,
        timeout=timeout,
        env=dict(HEADLESS, **(env or {})),
    )
    return p.returncode, (p.stdout + p.stderr).decode(errors="replace")


RED = """import board, displayio
bitmap = displayio.Bitmap(board.DISPLAY.width, board.DISPLAY.height, 1)
palette = displayio.Palette(1); palette[0] = 0xff0000
group = displayio.Group(); group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
board.DISPLAY.root_group = group
board.DISPLAY.refresh()
print("drawn")
while True:
    pass
"""
png = os.path.join(W, "shot.png")
rc, out = run(RED, "--wait", "drawn", "--colors", "--png", png)
check("--colors: the pixels per colour", rc == 0 and "0xff0000 76800" in out, (rc, out[-400:]))
# The text comes before the frame: no refresh() of its own, and a slow second drawing.
LATE = """import board, displayio, time, vectorio
palette = displayio.Palette(1)
palette[0] = 0x0000FF
group = displayio.Group()
group.append(vectorio.Rectangle(pixel_shader=palette, width=320, height=240))
board.DISPLAY.root_group = group
print("drawn")
time.sleep(0.2)
palette[0] = 0x00FF00
while True:
    time.sleep(1)
"""
rc, out = run(LATE, "--wait", "drawn", "--colors")
check("--wait, then a still picture", rc == 0 and "0x00ff00 76800" in out, (rc, out[-400:]))
saved = open(png, "rb").read() if os.path.exists(png) else b""
p = cpapi.Picture.from_png(saved) if saved else None
check("--png: the display saved", p is not None and p[5, 5] == 0xFF0000, (rc, len(saved)))

rc, out = run("1/0\n")
check(
    "code.py that ends in an exception: status 3, its traceback",
    rc == 3 and "ZeroDivisionError" in out,
    (rc, out[-300:]),
)

rc, out = run('import lab\nprint("leaving")\nlab.exit(3)\n')
check(
    "a program that ends itself: status 1, its exit status, no traceback of run's",
    rc == 1 and "leaving" in out and "the program ended" in out and "Traceback" not in out,
    (rc, out[-400:]),
)

p = subprocess.run([sys.executable, CPAPI, "run", BIN], capture_output=True, env=HEADLESS)
check(
    "run without CODE: a usage error, status 64",
    p.returncode == 64,
    (p.returncode, p.stderr[-200:]),
)

rc, out = run('print("never")\nwhile True:\n    pass\n', "--wait", "nope", "--timeout", "1")
check("--wait for text that never comes: status 1", rc == 1 and "never" in out, (rc, out[-300:]))

rc, out = run('print("each run")\n', "--runs", "3")
check(
    "a script that ends, --runs 3: status 0, each run's console",
    rc == 0 and out.count("--- run ") == 3 and out.count("each run") == 3,
    (rc, out[-500:]),
)
check("the window's title escapes are left out", "\x1b]0;" not in out, repr(out[:300]))

# The port's test switch makes a real fault before code.py runs: no Python program should crash it.
rc, out = run('print("never")\n', env={"CIRCUITPY_TEST_HARD_FAULT": "1"})
check(
    "a hard fault: status 2, the backtrace for the symbolizer",
    rc == 2 and "hard fault" in out and "backtrace for " in out and "\n  0x" in out,
    (rc, out[-800:]),
)
if sys.platform.startswith("linux"):
    command = [line for line in out.splitlines() if line.startswith("  addr2line -f -e /")]
    check(
        "a hard fault on Linux: the symbolizer's command line, the program's path and addresses",
        command and os.path.realpath(BIN) in command[0] and " 0x" in command[0],
        (command, out[-800:]),
    )

# ---- the commands for a program already running that only the lab answers ----

BLINK = """import board, digitalio, time
button = digitalio.DigitalInOut(board.BUTTON)
button.switch_to_input(digitalio.Pull.UP)
print("ready")
while button.value:
    time.sleep(0.02)
print("pressed")
while True:
    time.sleep(1)
"""
with launch(BLINK, '[pins]\nBUTTON = "GPIO4"\n[button]\nBUTTON = "key=Z"\n') as b:
    b.wait("ready")
    port = b.url.rsplit(":", 1)[1].strip("/")

    def command(name, *args):
        p = subprocess.run(
            [sys.executable, CPAPI, name, port] + list(args),
            capture_output=True,
            env=dict(os.environ, CIRCUITPY_API_TOKEN=b.token),
            timeout=60,
        )
        return p.returncode, (p.stdout + p.stderr).decode(errors="replace")

    rc, out = command("state")
    check("state, the port in place of the URL", rc == 0 and '"BUTTON"' in out, (rc, out[-300:]))
    rc, out = command("panel", "press BUTTON")
    check("panel moves a part", rc == 0 and "pressed" in b.wait("pressed"), (rc, out))
    rc, out = command("panel", "press NOTHING")
    check("panel with a line that fails: 1, why", rc == 1 and "NOTHING" in out, (rc, out))
    shot = os.path.join(W, "shot.png")
    rc, out = command("display", shot)
    check(
        "display saves a PNG",
        rc == 0 and open(shot, "rb").read(8) == cpapi.PNG_SIGNATURE,
        (rc, out),
    )
