# A change or a bug in CircuitPython's core

## Can the lab show it?

| The change is in | Lab |
|---|---|
| `shared-module/`, `shared-bindings/`, `py/`, `supervisor/shared/`, `extmod/` | yes: the lab is built from these files |
| `ports/PORT/common-hal/`, `ports/PORT/boards/` (a board's `pins.c`, `board.c`) | **no**: the lab has its own `common-hal` and compiles no other port's files. Build the firmware and use the board, or `native_sim` for zephyr-cp. Say so plainly |

What the lab can still do for the second row: run the test script once, so that it is right before it goes to the board; and run
Python programs for a new board with its pin names ([virtual-parts.md](virtual-parts.md)).

## Whose bug is it?

1. Reduce the program, run it, and read the pixels, the trace or the values instead of judging by eye.
2. Ask CircuitPython for the same value (a property read back) and compare it with what is drawn or sent: that separates a
   wrong program from a wrong core.
3. The lab has the core of the release named in `boot_out.txt`. Before writing an issue search adafruit/circuitpython, closed pull
   requests too: the fix may be in `main` already.
4. In the issue: the version line, "CP Desktop Lab", the short program, expected and seen. Say that a board was not tried.

## Before and after a change

Needs a git clone of cp-desktop-lab on Linux or macOS (a package has no sources). In the clone, once:

```
cd ports/desktop
tools/bootstrap.sh --submodules
make -C ../.. fetch-tags
pip install -r ../../requirements-dev.txt      # and libsdl2-dev
make                                           # build-linux/circuitpython: before
```

The change comes as a diff, since its commit is in another repository:

```
git -C PATH/TO/circuitpython diff main...BRANCH > /tmp/fix.diff      # or: gh pr diff N -R adafruit/circuitpython
tools/build-variant.sh fix /tmp/fix.diff                             # build-variants/fix/circuitpython: after
```

It is applied to the clone's HEAD, a release of CircuitPython; a branch from a later `main` may need a rebase.

- Runs, exceptions, crashes: `python3 tools/cpapi.py ab build-linux/circuitpython build-variants/fix/circuitpython code.py --names main,fix`
  prints a table for the pull request.
- Pictures: `cpapi.py run PROGRAM code.py --wait drawn --png before.png` on each, the program in a loop after `drawn`, and compare with
  `Picture.from_png(...).diff(...)`.

### displayio on LVGL

The packages have the scanline core. The other one is a build of its own, compared with itself before the change, not with the
scanline one:

```
git -C ../.. submodule update --init --depth 1 lib/lvgl
make LVGL=1                                                          # build-linux-lvgl/circuitpython
tools/build-variant.sh fix-lvgl /tmp/fix.diff -- LVGL=1
```

It has no `picogame` and no `tilepalettemapper`, and draws no display under 8 bits a pixel.

More: `AGENTS.md`, `docs/building.md`, `docs/debugging.md`.
