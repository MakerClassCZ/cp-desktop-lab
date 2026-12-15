# Breakpoints in VS Code

The extension is **CP Desktop Lab** (`makerclass.cp-desktop-lab`; `code --install-extension makerclass.cp-desktop-lab`). It starts the
program itself and offers to download it when there is none.

The user: open the **drive folder, the one with `code.py`** (File > Open Folder), trust it, click left of a line number in `code.py`, press F5.
No `launch.json` is needed for that. You can prepare the files; opening the folder, trusting it and F5 are the user's.

With a `launch.json`, in `.vscode/` **of the folder that is open** (VS Code reads no other):

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "cpdesktoplab",
      "request": "launch",
      "name": "CP Desktop Lab: run code.py",
      "drive": "${workspaceFolder}"
    }
  ]
}
```

Optional: `"program"` (path to `circuitpython`), `"board"` (`virtual`, `ft232h`, `mcp2221`, `pico`, `auto`, `ask`), `"boardFile"`,
`"code"` (another file of the drive), `"args"` (any other option, `["--fast-time"]`).

With real pins `"board": "pico"` (or another) makes F5 use it without asking. Every I2C, SPI and UART transfer then appears in
the **CircuitPython bus** output panel; `"traceBus": true` turns that on for the virtual board too. With several Picos plugged
in: `"args": ["--board", "pico=SERIAL"]`. The wiring and the adapter's setup are in [real-pins.md](real-pins.md): read it as well.

## When it does not work

| Seen | Cause |
|---|---|
| F5 does nothing, or the debug type is not supported | `"type": "circuitpython"`: the name before version 0.4.0. It is `cpdesktoplab` now, and the settings start with `cpDesktopLab.` |
| the same | `launch.json` is in a subfolder of the open folder. Open the drive folder, or put the file in the open one with `"drive": "${workspaceFolder}/CIRCUITPY"` |
| breakpoints in a library never stop, no variables | it is a `.mpy`. Put the `.py` in its place: command **CP Desktop Lab: Install library…**, or `circup --path DRIVE install --py NAME`. The same for the libraries it uses, if the user wants to step into them |
| it stops in a library, at an exception | "Uncaught Exceptions" in the Breakpoints view is on; that is the error itself |
| after saving it waits or starts again | right: a saved file restarts the program and the debugger joins again |

Check both first causes: a project can have them together. If a tool refuses to write in `.vscode/`, give the user the whole file to paste.

To check without VS Code that the program itself runs: `python cpapi.py run PROGRAM DRIVE --wait TEXT`.
Conditions, hit counts, attaching to a running program: `docs/debugging.md` and the extension's page in the Marketplace.
