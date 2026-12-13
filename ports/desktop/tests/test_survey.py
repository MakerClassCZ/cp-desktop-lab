"""What the Learning Guide survey counts as run: python3 test_survey.py /path/to/circuitpython

A loop, an end, an exception, a hard fault and a refused start, each run by the survey's own run().
"""

import json, os, tempfile

from harness import BIN, check

import survey_learning_guides as survey

PROGRAMS = [
    ("running", "while True:\n    pass\n"),
    ("finished", 'print("done")\n'),
    ("other error", 'raise ValueError("no")\n'),
]


def surveyed(board_file=None, **env):
    work = tempfile.mkdtemp()
    for n, (_, code) in enumerate(PROGRAMS):
        os.makedirs(os.path.join(work, "drives", "%03d" % n))
        open(os.path.join(work, "drives", "%03d" % n, "code.py"), "w").write(code)
    picked = [{"n": n, "guide": "guide%d/code.py" % n} for n in range(len(PROGRAMS))]
    json.dump({"picked": picked}, open(os.path.join(work, "index.json"), "w"))
    os.environ.update(env)
    try:
        survey.run(work, BIN, 4.0, "virtual", board_file)
    finally:
        for name in env:
            del os.environ[name]
    name = "virtual" + ("-" + os.path.basename(board_file)[:-5] if board_file else "")
    results = json.load(open(os.path.join(work, "results-%s.json" % name)))
    return [r["kind"] for r in results], [r["detail"] for r in results]


kinds, details = surveyed()
check(
    "a loop runs, an end finishes, an exception is an error",
    kinds == [k for k, _ in PROGRAMS],
    kinds,
)

# The port's test switch faults before code.py; the restart into safe mode keeps the process alive.
kinds, details = surveyed(CIRCUITPY_TEST_HARD_FAULT="1")
check(
    "a hard fault is a crash, not a run",
    kinds == ["crashed"] * 3 and all("hard fault" in d for d in details),
    (kinds, details),
)

bad = os.path.join(tempfile.mkdtemp(), "bad.toml")
open(bad, "w").write('[pins]\nD5 = "NOPE"\n')
kinds, details = surveyed(bad)
check("a board file the port refuses: not started", kinds == ["not started"] * 3, (kinds, details))

# A program with an AirLift FeatherWing's pins gets a board's file, not the add-on's alone.
files = os.path.join(os.path.dirname(os.path.abspath(survey.__file__)), "..", "boards", "files")
if not os.path.isdir(files):
    files = "board_files"  # where ci-test.sh copies them
work = tempfile.mkdtemp()
os.makedirs(os.path.join(work, "drives", "000"))
open(os.path.join(work, "drives", "000", "code.py"), "w").write(
    "import board\nprint(board.ESP_CS, board.ESP_BUSY, board.ESP_RESET)\n"
)
chosen = survey.board_for(work, {"n": 0, "guide": "guide/code.py"}, files)
check("an add-on board file is not chosen alone", chosen != "airlift_featherwing", chosen)
check(
    "the boards' own files stand alone",
    survey.stands_alone(os.path.join(files, "feather.toml"))
    and not survey.stands_alone(os.path.join(files, "airlift_featherwing.toml")),
)

# A program that ended by itself: an assertion's abort, and a power-off.
text = "code.py output:\r\nhello\r\ncircuitpython: gc.c:1696: gc_realloc: Assertion `x' failed.\n"
kind, detail = survey.classify(text, False, -6)
check(
    "an abort after the program began is a crash",
    kind == "crashed" and "Assertion" in detail,
    (kind, detail),
)
check(
    "an exit with status 0 finished",
    survey.classify("code.py output:\r\nhello\r\n", False, 0)[0] == "finished",
)
