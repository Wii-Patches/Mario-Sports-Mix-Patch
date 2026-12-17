"""Classic Controller check on a patched image: every button, both sticks.
Inputs are polled for (Dolphin.wait_kpad), not read after a fixed sleep, so a busy host cannot fake a failure."""

import os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dolphin import Dolphin, CC_PIPE

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
region = sys.argv[1] if len(sys.argv) > 1 else "RMKE01"
EXPECT = {
    "A": 0x800,
    "B": 0x80,
    "X": 0xC00,
    "Y": 0x40,
    "ZL": 0x2000,
    "ZR": 0x400,
    "+": 0x10,
    "-": 0x1000,
    "Up": 8,
    "Down": 4,
    "Left": 1,
    "Right": 2,
}
bad = 0
with Dolphin(
    os.environ.get("LAB_IMAGE") or os.path.join(ROOT, "work", "test_%s.wbfs" % region), wiimote="classic", region=region
) as d:
    d.wait_boot(int(os.environ.get("LAB_BOOT", 50)))
    print("idle", d.wait_kpad(lambda k: k["dev"] == 2, 60))
    for b, want in EXPECT.items():
        d.wii.press(CC_PIPE[b])
        k = d.wait_kpad(lambda k: (k["hold"] & 0xFFFF) == want)
        ok = (k["hold"] & 0xFFFF) == want
        bad += not ok
        print("%-5s hold=%08X want=%04X dev=%d %s" % (b, k["hold"], want, k["dev"], "ok" if ok else "FAIL"), flush=True)
        d.wii.release(CC_PIPE[b])
        d.wait_kpad(lambda k: (k["hold"] & 0xFFFF) == 0)
    for name, axis, test in (
        ("left stick right", ("MAIN", 1.0, 0.5), lambda k: k["nk"][0] > 0.5),
        ("left stick up", ("MAIN", 0.5, 1.0), lambda k: k["nk"][1] > 0.5),
        ("right stick right", ("C", 1.0, 0.5), lambda k: k["rs"][0] > 0.5),
    ):
        d.wii.axis(*axis)
        k = d.wait_kpad(test)
        ok = test(k)
        bad += not ok
        print("%-17s stick=%s rs=%s ptr=%s %s" % (name, k["nk"], k["rs"], k["ptr"], "ok" if ok else "FAIL"), flush=True)
        d.wii.axis(axis[0], 0.5, 0.5)
print("FAILED" if bad else "ok")
sys.exit(1 if bad else 0)
