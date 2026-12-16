"""A CIRCUITPY drive as a PortMaster port, for Linux handhelds (Miyoo Flip, Anbernic RG28XX, ...).

    python3 make_port.py path/to/CIRCUITPY --title "CP Ship" --program path/to/circuitpython

Writes NAME.zip: "TITLE.sh" and NAME/ with the lab's program for the handheld, the drive as
NAME/CIRCUITPY, a board file for the buttons (they get a PicoPad's names by default), port.json,
gameinfo.xml, a 640x480 screenshot and the licence. The handheld's program and the board files
are the ones beside this script in the circuitpython-linux-handheld package (--binary, the
circuitpython program of the circuitpython-linux-aarch64 package, from a clone). The screenshot
comes from --screenshot PNG, or from running the drive headless in this computer's lab
(--program) for --wait seconds. Copy the zip to PortMaster's autoinstall folder, or unpack it in
the ports folder. Standard library only.
"""

import argparse
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import time
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cpapi  # noqa: E402

SHOT_W, SHOT_H = 640, 480


def beside(*names):
    """A file of the handheld package (beside this script), else of a clone; None when neither."""
    for where in (HERE, os.path.join(HERE, "..")):
        path = os.path.join(where, *names)
        if os.path.isfile(path):
            return path
    return None


# The launcher, after PortMaster's script template. The program reads the controller through SDL
# itself, so there is no gptokeyb; SELECT+START quits.
SCRIPT = r"""#!/bin/bash
# PORTMASTER: %(name)s.zip, %(title)s.sh

XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}

if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi

source $controlfolder/control.txt
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"
get_controls

GAMEDIR="/$directory/ports/%(name)s"
# Some PortMaster versions name a 64-bit system armhf: the machine decides then.
BINARY="circuitpython.${DEVICE_ARCH}"
[ -f "$GAMEDIR/$BINARY" ] || BINARY="circuitpython.$(uname -m)"

cd "$GAMEDIR" || exit 1
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1

[ -n "$sdl_controllerconfig" ] && export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
$ESUDO chmod +x "$GAMEDIR/$BINARY"

# CIRCUITPY/ is the program's drive, buttons.toml its buttons (sticks.toml the sticks). SELECT+START quits.
type pm_platform_helper > /dev/null 2>&1 && pm_platform_helper "$GAMEDIR/$BINARY"
./$BINARY --drive ./CIRCUITPY --board-file ./buttons.toml%(sticks)s < /dev/null

type pm_finish > /dev/null 2>&1 && pm_finish
"""

README = """## Notes
%(desc)s

%(title)s runs on CP Desktop Lab, CircuitPython as a Linux program. CIRCUITPY/ in the port's folder
is the program's drive: edit code.py there and the next start runs it. The console's output goes
to log.txt.

## Controls
| Button | Action |
|--|--|
| D-pad, A, B, X, Y, L, R, START, SELECT | the program's buttons (board.SW_UP ... board.SW_R) |
| SELECT+START | quit |
"""

LICENSE = """The MIT License (MIT)

Copyright (c) 2013-2026 Damien P. George, Adafruit Industries and others

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
"""

NAME = re.compile(r"^[a-z0-9][a-z0-9._]*$")


def png_rgb(width, height, rgb):
    """RGB bytes as a PNG."""
    rows = b"".join(b"\0" + rgb[y * width * 3 : (y + 1) * width * 3] for y in range(height))

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        cpapi.PNG_SIGNATURE
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


def fit(picture):
    """A Picture as 640x480 RGB: scaled by whole pixels, centred on black."""
    scale = max(1, min(SHOT_W // picture.width, SHOT_H // picture.height))
    left = (SHOT_W - picture.width * scale) // 2
    top = (SHOT_H - picture.height * scale) // 2
    out = bytearray(SHOT_W * SHOT_H * 3)
    for y in range(min(SHOT_H, picture.height * scale)):
        src = (y // scale) * picture.width * 3
        row = bytearray()
        for x in range(picture.width):
            row += picture.rgb[src + x * 3 : src + x * 3 + 3] * scale
        start = ((top + y) * SHOT_W + left) * 3
        out[start : start + len(row)] = row[: (SHOT_W - left) * 3]
    return bytes(out)


def screenshot(program, drive, board_file, seconds):
    """The drive's display after it ran seconds, headless, as a 640x480 PNG."""
    with cpapi.Board.launch(program, drive, board_file=board_file) as b:
        time.sleep(seconds)
        return png_rgb(SHOT_W, SHOT_H, fit(b.pixels()))


def min_glibc(path):
    """The newest GLIBC_2.x a program names, as "2.x" ("" when it names none)."""
    found = [int(m) for m in re.findall(rb"GLIBC_2\.(\d+)", open(path, "rb").read())]
    return "2.%d" % max(found) if found else ""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(64, "%s: error: %s\n" % (self.prog, message))


def main():
    ap = Parser(description=__doc__.split("\n")[0])
    ap.add_argument("drive", help="the CIRCUITPY folder: code.py, lib/, settings.toml ...")
    ap.add_argument("--title", required=True, help='the name in the ports list ("CP Ship")')
    ap.add_argument(
        "--binary",
        default=beside("circuitpython.aarch64"),
        help="the lab's program for the handheld (default: circuitpython.aarch64 beside this script)",
    )
    ap.add_argument("--name", help="the port's folder, lowercase (default: the title squashed)")
    ap.add_argument("--desc", default="A CircuitPython program.", help="one or two sentences")
    ap.add_argument("--genre", action="append", help="PortMaster genre, more than once (arcade)")
    ap.add_argument("--porter", default="", help="who made the port")
    ap.add_argument(
        "--board-file",
        default=beside("boards", "files", "picopad.toml"),
        help="the board file that names the buttons (default: a PicoPad's names, board.SW_UP ...)",
    )
    ap.add_argument(
        "--sticks",
        default=beside("boards", "files", "sticks.toml"),
        help='the board file for the sticks and triggers, "" for none',
    )
    ap.add_argument("--screenshot", help="a PNG for the ports list (640x480), else one is taken")
    ap.add_argument(
        "--program", default="circuitpython", help="this computer's lab, for the screenshot"
    )
    ap.add_argument("--wait", type=float, default=3.0, help="seconds before the screenshot")
    ap.add_argument(
        "--license",
        action="append",
        default=[],
        metavar="NAME=FILE",
        help="a licence of the program, more than once: moonminer=LICENSE",
    )
    ap.add_argument("--arch", default="aarch64", help="the binary's architecture (aarch64)")
    ap.add_argument("--out", default=".", help="where NAME.zip goes")
    a = ap.parse_args()

    name = a.name or re.sub(r"[^a-z0-9]", "", a.title.lower())
    if not NAME.match(name):
        ap.error(
            "--name %r: lowercase letters, digits, . and _, starting with a letter or digit" % name
        )
    if not os.path.isfile(os.path.join(a.drive, "code.py")):
        ap.error("%s has no code.py" % a.drive)
    for item in a.license:
        if "=" not in item or not os.path.isfile(item.partition("=")[2]):
            ap.error("--license %s: NAME=FILE with an existing FILE" % item)
    if not a.binary:
        ap.error(
            "--binary: the circuitpython program of the circuitpython-linux-aarch64 package "
            "(the circuitpython-linux-handheld package has it beside this script)"
        )
    for option, path in (("--binary", a.binary), ("--board-file", a.board_file)):
        if not path or not os.path.isfile(path):
            ap.error("%s %s: no such file" % (option, path))
    if a.sticks is None:
        a.sticks = ""

    if a.screenshot:
        shot = open(a.screenshot, "rb").read()
        p = cpapi.Picture.from_png(shot)
        if (p.width, p.height) != (SHOT_W, SHOT_H):
            shot = png_rgb(SHOT_W, SHOT_H, fit(p))
    else:
        shot = screenshot(a.program, a.drive, a.board_file, a.wait)

    with tempfile.TemporaryDirectory() as tmp:
        port = os.path.join(tmp, name)
        shutil.copytree(
            a.drive,
            os.path.join(port, "CIRCUITPY"),
            ignore=shutil.ignore_patterns(
                ".git*", "__pycache__", "boot_out.txt", "*.nvm", "*.bonds"
            ),
        )
        settings = os.path.join(port, "CIRCUITPY", "settings.toml")
        text = open(settings).read() if os.path.exists(settings) else ""
        if "CIRCUITPY_DISPLAY_FULLSCREEN" not in text:
            if text and not text.endswith("\n"):
                text += "\n"
            open(settings, "w", newline="\n").write(text + "CIRCUITPY_DISPLAY_FULLSCREEN = true\n")
        shutil.copyfile(a.binary, os.path.join(port, "circuitpython." + a.arch))
        shutil.copyfile(a.board_file, os.path.join(port, "buttons.toml"))
        if a.sticks:
            shutil.copyfile(a.sticks, os.path.join(port, "sticks.toml"))
        open(os.path.join(port, "screenshot.png"), "wb").write(shot)
        os.makedirs(os.path.join(port, "licenses"))
        with open(
            os.path.join(port, "licenses", "LICENSE.circuitpython.txt"), "w", newline="\n"
        ) as f:
            f.write(LICENSE)
        for item in a.license:
            what, _, path = item.partition("=")
            shutil.copyfile(path, os.path.join(port, "licenses", "LICENSE.%s.txt" % what))
        values = {
            "name": name,
            "title": a.title,
            "desc": a.desc,
            "sticks": " --board-file ./sticks.toml" if a.sticks else "",
        }
        with open(os.path.join(port, name + ".md"), "w", newline="\n") as f:
            f.write(README % values)
        port_json = {
            "version": 4,
            "name": name + ".zip",
            "items": [a.title + ".sh", name],
            "items_opt": [],
            "attr": {
                "title": a.title,
                "porter": [a.porter] if a.porter else [],
                "desc": a.desc,
                "desc_md": None,
                "inst": "Ready to run. SELECT+START quits.",
                "inst_md": None,
                "genres": a.genre or ["other"],
                "image": {
                    "screenshot": "screenshot.png",
                    "covers": [],
                    "thumbnail": None,
                    "video": None,
                },
                "rtr": True,
                "exp": True,
                "runtime": [],
                "store": [],
                "availability": "full",
                "reqs": [],
                "arch": [a.arch],
                "min_glibc": min_glibc(a.binary),
            },
        }
        with open(os.path.join(port, "port.json"), "w", newline="\n") as f:
            json.dump(port_json, f, indent=4)
            f.write("\n")
        xml = (
            '<?xml version="1.0"?>\n<gameList>\n  <game>\n'
            "    <path>./%s.sh</path>\n    <name>%s</name>\n    <desc>%s</desc>\n"
            "    <developer>%s</developer>\n    <genre>%s</genre>\n"
            "    <image>./%s/screenshot.png</image>\n  </game>\n</gameList>\n"
        ) % (a.title, a.title, a.desc, a.porter, (a.genre or ["other"])[0], name)
        with open(os.path.join(port, "gameinfo.xml"), "w", newline="\n") as f:
            f.write(xml)

        zpath = os.path.join(a.out, name + ".zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            info = zipfile.ZipInfo(a.title + ".sh", date_time=time.localtime()[:6])
            info.external_attr = 0o755 << 16
            z.writestr(info, SCRIPT % values, zipfile.ZIP_DEFLATED)
            for root, _, files in os.walk(port):
                for f in sorted(files):
                    full = os.path.join(root, f)
                    z.write(full, os.path.relpath(full, tmp).replace(os.sep, "/"))
    print(zpath)


if __name__ == "__main__":
    main()
