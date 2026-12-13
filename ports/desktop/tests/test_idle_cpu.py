"""Idle CPU: python3 test_idle_cpu.py /path/to/circuitpython

A program that waits in select.poll (asyncio waits there) or in a display's frame pacing leaves the
host's processor alone, as time.sleep does: it uses well under the time it waits.
"""

import ctypes, os, re, subprocess, sys, time
from harness import check, launch


def cpu_seconds(pid):
    """The process's user + system time so far."""
    if sys.platform.startswith("linux"):
        fields = open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    if sys.platform == "win32":
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        t = [ctypes.c_ulonglong() for _ in range(4)]
        k32.GetProcessTimes(h, *[ctypes.byref(x) for x in t])
        k32.CloseHandle(h)
        return (t[2].value + t[3].value) / 1e7
    out = subprocess.run(["ps", "-o", "cputime=", "-p", str(pid)], capture_output=True, text=True)
    # [[dd-]hh:]mm:ss[.cc]: macOS writes 0:00.05
    days, _, rest = out.stdout.strip().rpartition("-")
    seconds = 0.0
    for part in rest.split(":"):
        seconds = seconds * 60 + float(part)
    return seconds + int(days or 0) * 86400


def idle(name, wait_code, seconds=3, files=None):
    """Runs wait_code for seconds between "go" and "done"; checks the CPU time it took and
    returns what the program printed meanwhile."""
    code = "import time\nprint('go')\nt_end = time.monotonic() + %d\n%s\nprint('done')\n" % (
        seconds,
        wait_code,
    )
    with launch(code, files=files) as b:
        try:
            b.wait("go", timeout=10)
            start = cpu_seconds(b.process.pid)
            out = b.wait("done", timeout=seconds + 10)
            used = cpu_seconds(b.process.pid) - start
        except TimeoutError as e:
            check(name, False, e)
            return ""
    print("  %s: %.2f s of CPU in %d s" % (name, used, seconds))
    check(name, used < seconds * 0.25, "%.2f s of CPU in %d s" % (used, seconds))
    return out


idle("time.sleep", "while time.monotonic() < t_end:\n    time.sleep(0.1)")
idle(
    "select.poll with a timeout",
    "import select\np = select.poll()\nwhile time.monotonic() < t_end:\n    p.poll(100)",
)
LIB = os.environ.get("CIRCUITPY_LIB")  # a lib directory with asyncio and adafruit_ticks
if not LIB or not os.path.isdir(os.path.join(LIB, "asyncio")):
    print("SKIP asyncio: set CIRCUITPY_LIB to a lib directory with asyncio and adafruit_ticks")
else:
    files = {}
    for root, _, names in os.walk(LIB):
        for n in names:
            if n.endswith((".py", ".mpy")):
                path = os.path.join(root, n)
                files[os.path.join("lib", os.path.relpath(path, LIB))] = open(path, "rb").read()
    # A button polled every 2 ms: each short wait sleeps too.
    idle(
        "asyncio.sleep(0.002) in a loop",
        "import asyncio\nasync def poll():\n    while time.monotonic() < t_end:\n"
        "        await asyncio.sleep(0.002)\nasyncio.run(poll())",
        files=files,
    )
out = idle(
    "a display's frame pacing",
    "import board\nd = board.DISPLAY\nd.auto_refresh = False\nn = 0\n"
    "while time.monotonic() < t_end:\n    n += d.refresh(target_frames_per_second=10)\n"
    "print('frames', n)",
)
# A sleep that ends late would make the next call skip its frame to catch up: half the frames.
m = re.search(r"frames (\d+)", out)
check("frame pacing draws its frames", m is not None and int(m.group(1)) >= 24, out[-200:])
