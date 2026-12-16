# AI assistants: the MCP server

[All pages](../README.md)

## For AI agents: an MCP server

`cp_mcp.py` (standard library only; beside the program in a package, `tools/cp_mcp.py` in a
clone) serves the API to an agent over MCP's stdio transport.
Its tools launch the program on a drive (or attach to one already running), run code in the REPL,
read and wait for the console, type into it, interrupt and reload, read the state, move the panel,
return a display as an image and list, read and write the drive's files (a write reloads
`code.py`, as on a board). `trace` reads the trace, `audio` what the audio outputs played,
`heap` and `claimed` the heap by type and the pins in use, `after_run` the run's result, faults
fired and leaked pins, `faults` the fault rules and their hits; `launch` takes a board's
memory limits (`profile`, `heap_kb`, `sockets`). The `ble_` tools are the phone of a BLE
program, the `ble_device_` tools the devices around a central. At the start the server sends short
instructions: the order of the steps, libraries, board files and drive paths. For Claude Code, in the
project's `.mcp.json`:

```json
{"mcpServers": {"cp-desktop-lab": {"command": "python3",
  "args": ["path/to/the/package/cp_mcp.py"]}}}
```

On Windows the command is `python`. The server launches the program beside it; from a clone
that is the port's build, and `--program PATH` names another
(`"args": ["ports/desktop/tools/cp_mcp.py", "--program", "ports/desktop/build-linux/circuitpython"]`).
Without `--program` it takes `CIRCUITPY_PROGRAM`, then the program beside it, then the build next
to `tools/`, then `circuitpython` in the PATH's directories (never the working directory). One board at a time; it runs headless unless `launch`
asks for the window. `stop`, or the server's end, quits a board it launched; one it attached to
keeps running. Console text comes without escape sequences, at most its last 20000 characters,
and a call waits at most 60 s. `tests/test_mcp.py` drives it as a host would.

### A real board, or a lab already running

With `--attach URL` the server drives one target and nothing else: a program started with `--api`,
or a real board behind a [dev agent](https://github.com/MakerClassCZ/cp-devagent), on this computer
or across the network. The token comes from `CIRCUITPY_API_TOKEN`:

```json
{"mcpServers": {"jam": {"command": "python3",
  "args": ["path/to/cp_mcp.py", "--attach", "http://192.168.1.50:8100/boards/jam/"],
  "env": {"CIRCUITPY_API_TOKEN": "SECRET"}}}}
```

The tools are the same without `launch`, `attach` and `stop`, and without those the target has no
part for (a board has no `state` or `trace`, and a `display` only with a capture card). The files go
over the API. One server for each board; the token and the traffic are not encrypted, so use a
network you trust, a VPN or an SSH tunnel.

### What the agent can reach

What the agent can reach is set by whoever starts the server, not by the agent, because text the
program prints, a file it reads or a BLE device's name can carry instructions to the agent:

- The program is the server's (`--program`); `launch` takes none.
- Every path a tool takes (`drive`, `board_file`, `playbook`, `record`, `audio`'s `save`, a
  panel line `dump NAME PATH`, the paths in `args`) must resolve, links and `..` followed, inside
  the root: `--root DIR`, default the server's working directory (Claude Code starts it in the
  project). A relative path is taken from the root; the drive is a folder in it, not the root
  itself. A root that is a whole disk or the home folder is refused: start the server with
  `--root` and a project folder (Claude Desktop starts servers in `/`). `code_file` and `--code`
  must be on the drive. After the tool `attach`, the file tools work only when a lab's drive is
  inside the root; a dev agent's board has its files over the API.
- `launch`'s `args` takes only: `--board`, `--neopixel`, `--ble` (`on`, `off`, `virtual` or a
  serial port), `--uart` (a serial port: `COM5`, `/dev/tty...`, `/dev/cu....`,
  `/dev/serial/by-id/...`), `--gpiochip /dev/gpiochipN`, `--spidev /dev/spidevN.M`,
  `--i2c-bus`, `--ble-workflow`, `--mdns`, `--drive-size`, `--ram`, `--heap`, `--profile`,
  `--sockets`, `--fast-time`, `--fast-display`, `--audio-capture`, `--record-display`, `--record-fps`,
  `--record-scale`; and with a path inside the root `--trace` (or `-`), `--record`,
  `--playbook`, `--board-file` (or a bundled one by name), `--ble-log`, `--ble-bonds`, `--nvm`.
  Refused, with a message that lists these: `--ffmpeg` (it runs a program; ffmpeg comes from
  `CIRCUITPY_FFMPEG` or the PATH of the server), `--api`, `--api-host` and `--debug` (listeners),
  `--drive` (`launch`'s `drive`), `--list-boards`, `--list-usb`, anything unknown. A board file
  with an I2C model's `model=` is refused too: it starts Python.
- The tool `attach` takes only `http://127.0.0.1:PORT/` or `http://localhost:PORT/` (and
  `/boards/ID/` there), so the token goes nowhere else. Another computer is for `--attach`, which the
  agent cannot set.
- The tools carry MCP annotations (protocol 2025-03-26 on): the ones that only look are
  `readOnlyHint`; `launch`, `exec`, `write`, `write_file`, `panel`, `audio` and
  `ble_erase_bonds` are `destructiveHint`. Leave those to ask before they run.
- What a tool returns from the program (console, `exec`, files, BLE names and values) is
  untrusted data, and its description says so; it is not filtered.

The program itself is not confined: code in the VM (`exec`, `code.py`, a playbook's `dump` line,
`lab.screenshot()`, `lab.panel('dump ...')`) writes where the program's own path checks let it.

The three ways to start the program name its options as follows:

| command line | `cpapi` `Board.launch` | MCP `launch` |
|---|---|---|
| `--drive DIR` | `drive` | `drive` |
| `--board-file FILE` (several) | `board_file` (a name or a list) | `board_file` (a path or a list) |
| `--board NAME` | `board` | `board` |
| the window (shown by default) | `headless=True` (default) | `window=False` (default) |
| `--code FILE` | `code_file` | `code_file` |
| `--fast-time`, `--audio-capture` | `fast_time`, `audio_capture` | `fast_time`, `audio_capture` |
| `--playbook`, `--record`, `--record-display` | `playbook`, `record`, `record_display` | the same |
| `--profile`, `--heap KB`, `--sockets N` | `profile`, `heap_kb`, `sockets` | `profile`, `heap_kb`, `sockets` |
| anything else | `args=[...]` | `args` (the options listed above only) |

Ending it: `lab.exit()` from the program, `POST /api/quit`, `cpapi`'s `quit()` (or `close()`, which
also waits for a video), MCP `stop`.

## A skill for agents

`skills/cp-desktop-lab` in the package (`ports/desktop/skills` in a clone) is an
[Agent Skill](https://agentskills.io): what the lab is, where to get it, and a page for each task
(running a program, virtual parts, a chip model in Python, real pins, checking a change, VS Code,
`cpapi`, screenshots and videos); for the rest it leads to these docs. An agent reads the page it
needs. `python cpapi.py skill install` copies it to `~/.claude/skills/` (Claude Code) and
`~/.agents/skills/` (Codex); `skill install .claude/skills` to one project. After an update of the lab
run it again: it replaces the copy. An agent without skills can be given its `SKILL.md` as a file to
read first. Real boards behind a dev agent have a skill of their own, in
[cp-devagent](https://github.com/MakerClassCZ/cp-devagent).

Next: [Controlling the program](automation.md)
