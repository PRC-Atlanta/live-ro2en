"""What the input sounds like: speech, singing or music (idea 18). macOS's own sound classifier
(SoundAnalysis, built in since macOS 12: offline, nothing to download), a few ms of work per window.

It runs in a process of its own, started by the engine (`SoundEar`), so a fault in the system
framework can never stop speech recognition; without it the song detector falls back to the
text and level signs (song.py). Only the standard library here: any Python can run it.

child:  python sound.py    stdin: blocks of <double time><FRAME float32>, 16 kHz mono
                           stdout: {"t0","t1","speech","singing","music"} per 3 s window, every 1.5 s"""
from __future__ import annotations

import collections
import ctypes
import json
import pathlib
import queue
import struct
import subprocess
import sys
import threading
import time

SR = 16000
FRAME = 512
BLOCK = 8 + 4 * FRAME
WINDOW_S = 3.0
OVERLAP = 0.5
LABELS = ("speech", "singing", "music")
RETRY_S = (5.0, 30.0, 120.0)            # waits before the child is started again after it died


class SoundEar:
    """Engine side: `feed` never blocks and never raises; `on_sound(dict)` is called per window."""

    def __init__(self, on_sound, on_warn=None, cmd: list[str] | None = None):
        self.on_sound, self.on_warn = on_sound, on_warn or (lambda msg: None)
        self.cmd = cmd or [sys.executable, str(pathlib.Path(__file__).resolve())]
        self.q: queue.Queue = queue.Queue(maxsize=int(20 * SR / FRAME))      # 20 s; then frames are dropped
        self.proc: subprocess.Popen | None = None
        self._stop = threading.Event()
        threading.Thread(target=self._run, name="sound-ear", daemon=True).start()

    def feed(self, ts: float, frame) -> None:
        try:
            self.q.put_nowait((ts, frame))
        except queue.Full:
            pass

    def close(self) -> None:
        self._stop.set()
        p = self.proc
        if p is not None and p.poll() is None:
            p.terminate()

    def _run(self) -> None:
        fails = 0
        while not self._stop.is_set():
            why = self._session()
            if self._stop.is_set():
                return
            if fails >= len(RETRY_S):
                self.on_warn(f"music detection by sound stopped ({why}); using the words and the level instead")
                self._stop.set()
                return
            self._stop.wait(RETRY_S[fails])
            fails += 1

    def _session(self) -> str:
        try:
            p = self.proc = subprocess.Popen(self.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                             stderr=subprocess.DEVNULL)
        except OSError as e:
            return str(e)
        threading.Thread(target=self._read, args=(p,), name="sound-read", daemon=True).start()
        try:
            while not self._stop.is_set() and p.poll() is None:
                try:
                    ts, fr = self.q.get(timeout=0.5)
                except queue.Empty:
                    continue
                p.stdin.write(struct.pack("<d", ts) + fr.astype("<f4").tobytes())
                if self.q.empty():
                    p.stdin.flush()
        except (OSError, ValueError):
            pass
        finally:
            if p.poll() is None:
                p.terminate()
            rc = p.wait()
        return f"exit {rc}"

    def _read(self, p: subprocess.Popen) -> None:
        for line in p.stdout:
            try:
                self.on_sound(json.loads(line))
            except Exception:                            # noqa: BLE001  one bad line must not end it
                continue


# --- the child: SoundAnalysis through the Objective-C runtime ---------------------------------

class _CMTime(ctypes.Structure):
    _fields_ = [("value", ctypes.c_int64), ("timescale", ctypes.c_int32),
                ("flags", ctypes.c_uint32), ("epoch", ctypes.c_int64)]


class _CMTimeRange(ctypes.Structure):
    _fields_ = [("start", _CMTime), ("duration", _CMTime)]


class Classifier:
    """`feed(ts, bytes)` with float32 samples; calls on_result(t0, t1, {label: confidence})."""

    def __init__(self, on_result):
        self.on_result = on_result
        p, sel_t = ctypes.c_void_p, ctypes.c_void_p
        o = self._objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
        for name, res, args in (("objc_getClass", p, [ctypes.c_char_p]), ("sel_registerName", p, [ctypes.c_char_p]),
                                ("objc_allocateClassPair", p, [p, ctypes.c_char_p, ctypes.c_size_t]),
                                ("objc_registerClassPair", None, [p]),
                                ("class_addMethod", ctypes.c_bool, [p, p, p, ctypes.c_char_p]),
                                ("objc_getProtocol", p, [ctypes.c_char_p]), ("class_addProtocol", ctypes.c_bool, [p, p]),
                                ("objc_autoreleasePoolPush", p, []), ("objc_autoreleasePoolPop", None, [p])):
            f = getattr(o, name)
            f.restype, f.argtypes = res, args
        self._send_addr = ctypes.cast(o.objc_msgSend, p).value
        self._protos: dict = {}
        ctypes.CDLL("/System/Library/Frameworks/AVFAudio.framework/AVFAudio")
        sa = ctypes.CDLL("/System/Library/Frameworks/SoundAnalysis.framework/SoundAnalysis")
        cls = o.objc_getClass
        # the observer: a class of ours with the two SNResultsObserving callbacks
        res_t = ctypes.CFUNCTYPE(None, p, sel_t, p, p)
        self._cb = (res_t(self._produced), res_t(self._failed))     # kept: the framework calls them
        obs = o.objc_allocateClassPair(cls(b"NSObject"), b"LiveSoundObserver%d" % id(self), 0)
        for sel, cb in ((b"request:didProduceResult:", self._cb[0]), (b"request:didFailWithError:", self._cb[1])):
            o.class_addMethod(obs, o.sel_registerName(sel), ctypes.cast(cb, p), b"v@:@@")
        o.class_addProtocol(obs, o.objc_getProtocol(b"SNResultsObserving"))
        o.objc_registerClassPair(obs)
        self.error: str | None = None
        self.labels = {k: self._m(cls(b"NSString"), b"stringWithUTF8String:", p, (ctypes.c_char_p, k.encode()))
                       for k in LABELS}
        for s in self.labels.values():
            self._m(s, b"retain", p)
        new = lambda c: self._m(cls(c), b"alloc", p)                # noqa: E731
        self.fmt = self._m(new(b"AVAudioFormat"), b"initStandardFormatWithSampleRate:channels:", p,
                           (ctypes.c_double, SR), (ctypes.c_uint32, 1))
        self.an = self._m(new(b"SNAudioStreamAnalyzer"), b"initWithFormat:", p, (p, self.fmt))
        ident = ctypes.c_void_p.in_dll(sa, "SNClassifierIdentifierVersion1").value
        self.req = self._m(new(b"SNClassifySoundRequest"), b"initWithClassifierIdentifier:error:", p, (p, ident), (p, None))
        if not (self.fmt and self.an and self.req):
            raise RuntimeError("SoundAnalysis is not available")
        self._m(self.req, b"setWindowDuration:", None, (_CMTime, _CMTime(int(WINDOW_S * SR), SR, 1, 0)))
        self._m(self.req, b"setOverlapFactor:", None, (ctypes.c_double, OVERLAP))
        self.obs = self._m(self._m(obs, b"alloc", p), b"init", p)
        if not self._m(self.an, b"addRequest:withObserver:error:", ctypes.c_bool, (p, self.req), (p, self.obs), (p, None)):
            raise RuntimeError("SoundAnalysis refused the request")
        self._pcm = new(b"AVAudioPCMBuffer")
        self._pcm = self._m(self._pcm, b"initWithPCMFormat:frameCapacity:", p, (p, self.fmt), (ctypes.c_uint32, FRAME))
        self._m(self._pcm, b"setFrameLength:", None, (ctypes.c_uint32, FRAME))
        self._chan = self._m(self._pcm, b"floatChannelData", ctypes.POINTER(p))[0]
        self.pos = 0
        self.clock: collections.deque = collections.deque(maxlen=int(30 * SR / FRAME))   # (end sample, time)

    def _m(self, obj, sel: bytes, res, *args):
        """[obj sel: args]; args are (ctype, value)."""
        key = (res, tuple(t for t, _ in args))
        f = self._protos.get(key)
        if f is None:
            f = self._protos[key] = ctypes.CFUNCTYPE(res, ctypes.c_void_p, ctypes.c_void_p, *key[1])(self._send_addr)
        return f(obj, self._objc.sel_registerName(sel), *(v for _, v in args))

    def _produced(self, _self, _sel, _req, result):
        r = self._m(result, b"timeRange", _CMTimeRange)
        end = (r.start.value / r.start.timescale + r.duration.value / r.duration.timescale) * SR
        t1 = next((t - (n - end) / SR for n, t in self.clock if n >= end - 1), None)
        if t1 is None:
            return
        conf = {}
        for k, s in self.labels.items():
            c = self._m(result, b"classificationForIdentifier:", ctypes.c_void_p, (ctypes.c_void_p, s))
            conf[k] = self._m(c, b"confidence", ctypes.c_double) if c else 0.0
        self.on_result(t1 - r.duration.value / r.duration.timescale, t1, conf)

    def _failed(self, _self, _sel, _req, _err):
        self.error = "the classifier reported an error"

    def feed(self, ts: float, samples: bytes) -> None:
        pool = self._objc.objc_autoreleasePoolPush()
        try:
            ctypes.memmove(self._chan, samples, 4 * FRAME)
            self.clock.append((self.pos + FRAME, ts))
            self._m(self.an, b"analyzeAudioBuffer:atAudioFramePosition:", None, (ctypes.c_void_p, self._pcm),
                    (ctypes.c_int64, self.pos))
            self.pos += FRAME
        finally:
            self._objc.objc_autoreleasePoolPop(pool)


def main() -> int:
    def out(t0, t1, conf):
        sys.stdout.write(json.dumps({"t0": round(t0, 3), "t1": round(t1, 3),
                                     **{k: round(v, 3) for k, v in conf.items()}}) + "\n")
        sys.stdout.flush()
    c = Classifier(out)
    while True:
        b = sys.stdin.buffer.read(BLOCK)
        if len(b) < BLOCK:                                # the engine is gone
            time.sleep(0.2)                               # results still on their way
            return 0
        c.feed(struct.unpack_from("<d", b)[0], b[8:])
        if c.error:
            return 1


if __name__ == "__main__":
    sys.exit(main())
