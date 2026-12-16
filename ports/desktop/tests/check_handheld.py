"""The handheld package makes a port: python3 check_handheld.py PACKAGE_DIRECTORY /path/to/circuitpython

make_port.py runs from the unpacked package with no option for its own files; the program given
takes the screenshot.
"""

import json, os, subprocess, sys, tempfile, zipfile

T = os.path.dirname(os.path.abspath(__file__))
PACKAGE, PROGRAM = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
failed = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else ": %s" % (detail,)))
    if not ok:
        failed.append(name)


have = set(os.listdir(PACKAGE))
want = {"make_port.py", "cpapi.py", "circuitpython.aarch64", "boards", "README.txt"}
check("the package's files", have == want, sorted(have ^ want))

with tempfile.TemporaryDirectory() as tmp:
    drive = os.path.join(tmp, "CIRCUITPY")
    os.mkdir(drive)
    with open(os.path.join(drive, "code.py"), "w") as f:
        f.write(
            "import board, time\nprint(board.SW_A, board.JOYSTICK_X)\nwhile True:\n    time.sleep(1)\n"
        )
    r = subprocess.run(
        [sys.executable, os.path.join(PACKAGE, "make_port.py"), drive]
        + ["--title", "Zq Port", "--program", PROGRAM, "--wait", "1", "--out", tmp],
        capture_output=True,
        text=True,
        timeout=120,
    )
    path = os.path.join(tmp, "zqport.zip")
    check(
        "make_port.py from the package",
        r.returncode == 0 and os.path.isfile(path),
        r.stdout + r.stderr,
    )
    if os.path.isfile(path):
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            want = {"Zq Port.sh", "zqport/CIRCUITPY/code.py", "zqport/port.json"}
            want |= {"zqport/buttons.toml", "zqport/sticks.toml", "zqport/screenshot.png"}
            check("the port's files", want <= names, sorted(want - names))
            same = (
                z.read("zqport/circuitpython.aarch64")
                == open(os.path.join(PACKAGE, "circuitpython.aarch64"), "rb").read()
            )
            check("the port has the package's program", same)
            check("the buttons have a PicoPad's names", b"SW_A" in z.read("zqport/buttons.toml"))
            port = json.loads(z.read("zqport/port.json"))
            check(
                "port.json names the architecture",
                port["attr"]["arch"] == ["aarch64"],
                port["attr"],
            )
            check(
                "a 640x480 screenshot",
                z.read("zqport/screenshot.png")[16:24] == b"\0\0\x02\x80\0\0\x01\xe0",
            )

    r = subprocess.run(
        [sys.executable, os.path.join(PACKAGE, "make_port.py"), drive, "--title", "Zq Port"]
        + ["--program", PROGRAM, "--binary", os.path.join(tmp, "none")],
        capture_output=True,
        text=True,
        timeout=120,
    )
    check(
        "a missing --binary is refused",
        r.returncode == 64 and "no such file" in r.stderr,
        r.stderr,
    )

print("%d failed" % len(failed) if failed else "all passed")
sys.exit(1 if failed else 0)
