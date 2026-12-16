"""The agent skill (skills/cp-desktop-lab) against the program: python3 test_skill.py PROGRAM

What it names has to exist (options, cpapi's commands and methods, files), and its examples to run.
"""

import os
import re
import subprocess
import sys
import tempfile

from harness import BIN, T, board_file, check, cpapi, launch, run

places = (os.path.join(T, "skills"), os.path.join(T, "..", "skills"))
SKILL = os.path.join(next(p for p in places if os.path.isdir(p)), "cp-desktop-lab")
names = ["SKILL.md"] + ["references/" + n for n in sorted(os.listdir(SKILL + "/references"))]
pages = {n: open(os.path.join(SKILL, n), encoding="utf-8").read() for n in names}
core = pages["SKILL.md"]


def blocks(page, language):
    return re.findall(r"```%s\n(.*?)```" % language, pages["references/" + page], re.S)


# ---- what the loaders of skills need ----

head = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n", core)
check("the header: the folder's name, a description of 1024 at most", head is not None, core[:200])
if head:
    check("the name is the folder's", head[1] == os.path.basename(SKILL), head[1])
    check("the description's length", len(head[2]) <= 1024, len(head[2]))
for name, text in pages.items():
    links = re.findall(r"\]\(([^)#]+\.md)\)", text)
    here = os.path.dirname(os.path.join(SKILL, name))
    gone = [x for x in links if not os.path.isfile(os.path.join(here, x))]
    check(name + ": its links lead somewhere", not gone, gone)
check(
    "SKILL.md leads to every reference",
    all("(%s)" % n in core for n in names[1:]),
    [n for n in names[1:] if "(%s)" % n not in core],
)

docs = next(
    (d for d in (os.path.join(T, "docs"), os.path.join(T, "..", "docs")) if os.path.isdir(d)), ""
)
named = set(re.findall(r"`(?:docs/)?([a-z-]+\.md)`", "".join(pages.values())))
gone = sorted(n for n in named if not os.path.isfile(os.path.join(docs, n)))
check("every page of the documentation it names is there", len(named) > 8 and not gone, gone)

# ---- options, commands, methods ----

r = subprocess.run([BIN, "--help"], capture_output=True, text=True, encoding="utf-8")
known = set(re.findall(r"--[a-z][a-z-]+", r.stdout + r.stderr))
tool = os.path.abspath(cpapi.__file__)
for command in ["run", "ab", "model", "air"] + list(cpapi.COMMANDS):
    r = subprocess.run([sys.executable, tool, command, "--help"], capture_output=True, text=True)
    check("cpapi.py %s is there" % command, r.returncode == 0, r.stderr)
    known |= set(re.findall(r"--[a-z][a-z-]+", r.stdout))
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run(
        [sys.executable, tool, "skill", "install", d], capture_output=True, text=True
    )
    there = os.path.join(d, "cp-desktop-lab", "references")
    check(
        "cpapi.py skill install copies it",
        r.returncode == 0
        and sorted(os.listdir(there)) == sorted(os.listdir(SKILL + "/references")),
        r.stderr,
    )
known |= {"--path", "--auto", "--py", "--install-extension"}  # circup's and VS Code's
known |= {"--submodules", "--init", "--depth"}  # bootstrap.sh's and git's
for name, text in pages.items():
    used = set(re.findall(r"(?<![\w-])--[a-z][a-z-]+", text))
    check(name + ": every option exists", not used - known, sorted(used - known))

table = pages["references/cpapi.md"].split("| For | Methods")[1].split("\n\n")[0]
methods = set(re.findall(r"`(\w+)(?:\(|`)", table)) - {"Board", "leaked_pins"}
lacking = sorted(m for m in methods if not (hasattr(cpapi.Board, m) or hasattr(cpapi.Picture, m)))
check("cpapi.md: Board has every method named", len(methods) > 25 and not lacking, lacking)

# ---- the examples ----

toml = blocks("virtual-parts.md", "toml")[0]
out, _ = run(
    "import board\nprint('names', board.RELAY is board.GPIO5, board.DISPLAY.width)\n",
    board=toml,
    expect="names",
)
check("virtual-parts.md: its board file loads", "names True 240" in out, out)

scope = {"cpapi": cpapi}
exec(blocks("sensor-model.md", "python")[0], scope)
READ = """import board, time
i2c = board.I2C()
while not i2c.try_lock():
    pass
def reg(n):
    b = bytearray(2)
    i2c.writeto_then_readfrom(0x40, bytes([n]), b)
    return b[0] << 8 | b[1]
i2c.writeto(0x40, bytes([5, 0x10, 0x00]))
while True:
    current = reg(4)
    if current & 0x8000:
        current -= 0x10000
    print("mV", (reg(2) >> 3) * 4, "mA", current / 10, "config", hex(reg(0)), hex(reg(5)), ";")
    time.sleep(0.05)
"""
with launch(READ, '[i2c]\nPOWER = "python 0x40"\n') as b:
    b.attach_model(scope["INA219"](), name="POWER", address=0x40, reload=True)
    ok = b.wait("config 0x399f 0x1000 ;", 10)
    check("sensor-model.md: the model's start values", "mV 5000 mA 100.0" in ok, ok)
    b.set("POWER.voltage", 12)
    b.set("POWER.current", -250.5)
    b.wait("mV 12000 mA -250.5", 5)
    check("sensor-model.md: the model follows its sliders, below zero too", True)

PRESSED = """import board, digitalio, displayio, time, vectorio
button = digitalio.DigitalInOut(board.BUTTON)
button.switch_to_input(digitalio.Pull.UP)
led = digitalio.DigitalInOut(board.LAMP)
led.switch_to_output(False)
palette = displayio.Palette(1)
group = displayio.Group()
group.append(vectorio.Rectangle(pixel_shader=palette, width=320, height=240))
board.DISPLAY.root_group = group
print("ready")
while True:
    if not button.value and not led.value:
        led.value = True
        palette[0] = 0x00FF00
        board.DISPLAY.refresh()
        print("pressed")
    time.sleep(0.02)
"""
example = blocks("cpapi.md", "python")[0]
demo = blocks("media.md", "python")[0]
check("media.md: the example compiles", compile(demo, "media.md", "exec") is not None)
check("cpapi.md: the example compiles", compile(example, "cpapi.md", "exec") is not None)
body = example.split("as b:\n")[1]
board = (
    '[pins]\nLAMP = "GPIO5"\nBUTTON = "GPIO4"\n[led]\nLAMP = "red"\n[button]\nBUTTON = "key=Z"\n'
)
with launch(PRESSED, board) as b:
    exec("if 1:\n" + body, {"b": b, "os": os})
    check("cpapi.md: the example passes on such a program", True)
