# Screenshots and videos, for a guide, a README or an issue

| To get | Do |
|---|---|
| one picture of the display | `cpapi.py run PROGRAM DRIVE --wait "TEXT" --png shot.png`; `--display OLED` for a board file's display |
| pictures at chosen steps | `b.display()` after each step in the script below, or `dump` in a playbook ([cpapi.md](cpapi.md)) |
| a video | `--record run.mp4` (`.webm`, `.mov`, `.mkv`; with the program's sound) |
| an animation for a web page | `--record run.gif`, smaller with `--record-fps 10 --record-scale 1` |
| the sound alone | `cpapi.py run ... --wav sound.wav` |
| a picture by hand | F12 in the window |

Recording needs ffmpeg in the `PATH`. It starts with the program and the file is complete only when the program has ended; ending
it is enough, also for an endless loop.

## A demo with something happening in it

Write the demo as a script: it can be repeated after the code or the text of the guide changes, and the pictures fit the video.

```python
import os, sys, time
LAB = os.environ["CP_DESKTOP_LAB"]
sys.path.insert(0, LAB)
from cpapi import Board

program = os.path.join(LAB, "circuitpython.exe" if os.name == "nt" else "circuitpython")
with Board.launch(program, "CIRCUITPY", board_file="board.toml", record="demo.mp4") as b:
    b.wait("ready")
    time.sleep(1.5)                          # time for the viewer to look
    open("step1.png", "wb").write(b.display())
    b.press("BUTTON")                        # or b.set("ROOM.temperature", 30), b.turn("ENC", 2), b.touch(120, 80)
    time.sleep(0.5)
    b.release("BUTTON")
    time.sleep(2)
    open("step2.png", "wb").write(b.display())
```

- Keep the normal clock for a demo. `--fast-time` is for a recording of something slow: ten minutes of the program are ten minutes of
  video, made in seconds; shorten it afterwards with `ffmpeg -i long.mp4 -vf setpts=PTS/60 -an short.mp4`.
- Options without a name in `launch()` go in `args=["--record-fps", "10"]`.
- The display shows the console before the program's first frame and after `code.py` ends. Cut it off:
  `ffmpeg -ss 0.5 -i demo.mp4 -t 8 cut.mp4`; stop the recording while the program still runs.
- Pictures have the display's own size. For a guide enlarge them in whole pixels, without blur:
  `ffmpeg -i step1.png -vf scale=iw*3:ih*3:flags=neighbor step1-large.png`.
- **Look at the result** before handing it over: open the PNG, and from a video take some frames
  (`ffmpeg -i demo.mp4 -vf "fps=2,scale=160:-1,tile=8x2" -frames:v 1 sheet.png`).

## What is not in the picture

Only the display is recorded. NeoPixels, LEDs, buttons and the sensors' sliders are in the window "CircuitPython board": take that with
the system's screen recorder, or ask the user to. Their values are in `state()` and in the trace.

In a guide for a real board say that the pictures come from CP Desktop Lab. They show what the program draws, not how the panel looks,
how fast it redraws, or the wiring: a photo of the board is still needed for those.

More: "Recording a video" in `docs/running.md`.
