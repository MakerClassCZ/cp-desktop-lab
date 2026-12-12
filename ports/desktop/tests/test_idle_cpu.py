"""Idle CPU: python3 test_idle_cpu.py /path/to/circuitpython

A program that waits in select.poll (asyncio waits there) or in a display's frame pacing leaves the
host's processor alone, as time.sleep does: it uses well under the time it waits.
"""

import ctypes, os, subprocess, sys, time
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
    h, m, s = out.stdout.strip().replace("-", ":").split(":")[-3:]
    return int(h) * 3600 + int(m) * 60 + float(s)


def idle(name, wait_code, seconds=3):
    """Runs wait_code for seconds between "go" and "done"; checks the CPU time it took."""
    code = "import time\nprint('go')\nt_end = time.monotonic() + %d\n%s\nprint('done')\n" % (
        seconds,
        wait_code,
    )
    with launch(code) as b:
        try:
            b.wait("go", timeout=10)
            start = cpu_seconds(b.process.pid)
            b.wait("done", timeout=seconds + 10)
            used = cpu_seconds(b.process.pid) - start
        except TimeoutError as e:
            check(name, False, e)
            return
    print("  %s: %.2f s of CPU in %d s" % (name, used, seconds))
    check(name, used < seconds * 0.25, "%.2f s of CPU in %d s" % (used, seconds))


idle("time.sleep", "while time.monotonic() < t_end:\n    time.sleep(0.1)")
idle(
    "select.poll with a timeout",
    "import select\np = select.poll()\nwhile time.monotonic() < t_end:\n    p.poll(100)",
)
idle(
    "a display's frame pacing",
    "import board\nd = board.DISPLAY\nd.auto_refresh = False\n"
    "while time.monotonic() < t_end:\n    d.refresh(target_frames_per_second=10)",
)
