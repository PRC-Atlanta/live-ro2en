"""The sound listener (src/live/sound.py): its own process, never in the engine's way (idea 18)."""
import json
import pathlib
import struct
import subprocess
import sys
import time

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src" / "live"))
import sound  # noqa: E402

FAKE = ("import sys,json,struct\n"
        "while True:\n"
        " b=sys.stdin.buffer.read(%d)\n"
        " if len(b)<%d: break\n"
        " print(json.dumps({'t1':struct.unpack_from('<d',b)[0]}),flush=True)\n" % (sound.BLOCK, sound.BLOCK))


def _wait(cond, s=10.0):
    end = time.time() + s
    while time.time() < end and not cond():
        time.sleep(0.02)
    return cond()


def test_frames_go_to_the_child_and_scores_come_back():
    got = []
    ear = sound.SoundEar(got.append, cmd=[sys.executable, "-c", FAKE])
    try:
        for i in range(5):
            ear.feed(100.0 + i, np.zeros(sound.FRAME, dtype=np.float32))
        assert _wait(lambda: len(got) == 5) and [g["t1"] for g in got] == [100, 101, 102, 103, 104]
    finally:
        ear.close()


def test_a_child_that_dies_is_retried_then_reported_and_feeding_never_blocks(monkeypatch):
    monkeypatch.setattr(sound, "RETRY_S", (0.01, 0.01))
    warned = []
    ear = sound.SoundEar(lambda r: None, warned.append, cmd=[sys.executable, "-c", "raise SystemExit(3)"])
    t = time.time()
    for i in range(2000):
        ear.feed(float(i), np.zeros(sound.FRAME, dtype=np.float32))
    assert time.time() - t < 1.0
    assert _wait(lambda: warned) and len(warned) == 1 and "exit 3" in warned[0]


@pytest.mark.skipif(sys.platform != "darwin", reason="SoundAnalysis is macOS")
def test_the_macos_classifier_scores_windows_on_the_audio_clock():
    n = 10 * sound.SR // sound.FRAME
    fr = np.zeros(sound.FRAME, dtype="<f4").tobytes()
    feed = b"".join(struct.pack("<d", 1000 + (i + 1) * sound.FRAME / sound.SR) + fr for i in range(n))
    p = subprocess.run([sys.executable, sound.__file__], input=feed, capture_output=True, timeout=60)
    rows = [json.loads(x) for x in p.stdout.splitlines()]
    assert p.returncode == 0 and len(rows) >= 4, p.stderr[-500:]
    assert abs(rows[0]["t0"] - 1000) < 0.05 and abs(rows[1]["t0"] - 1001.5) < 0.05
    assert all(r["singing"] < 0.2 and r["speech"] < 0.2 for r in rows)
