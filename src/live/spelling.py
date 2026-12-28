"""Is this a Romanian word? macOS's own spelling checker (offline, Romanian built in), asked about a few
words at a time: the app's word list (data/lexicon) lacks everyday words such as «cablul» (idea 44).

Asked in a short process of its own, so a fault in the system framework never touches the captions; it is
needed for about one phrase in a hundred. No answer = None: the caller then changes nothing."""
from __future__ import annotations

import ctypes
import json
import subprocess
import sys

_KNOWN: dict[str, bool] = {}
TIMEOUT_S = 1.5


def romanian(words) -> dict[str, bool] | None:
    """{word: is it Romanian} or None when the checker is not there."""
    todo = [w for w in dict.fromkeys(words) if w not in _KNOWN]
    if todo:
        try:
            r = subprocess.run([sys.executable, __file__], input=json.dumps(todo), capture_output=True, text=True,
                               timeout=TIMEOUT_S)
            got = json.loads(r.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
        if len(got) != len(todo):
            return None
        if len(_KNOWN) > 5000:
            _KNOWN.clear()
        _KNOWN.update(zip(todo, got))
    return {w: _KNOWN[w] for w in words}


class _Range(ctypes.Structure):
    _fields_ = [("location", ctypes.c_ulong), ("length", ctypes.c_ulong)]


def _check(words: list[str]) -> list[bool]:
    p = ctypes.c_void_p
    o = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
    ctypes.CDLL("/System/Library/Frameworks/AppKit.framework/AppKit")
    o.objc_getClass.restype = o.sel_registerName.restype = p
    o.objc_getClass.argtypes = o.sel_registerName.argtypes = [ctypes.c_char_p]
    addr = ctypes.cast(o.objc_msgSend, p).value

    def send(obj, sel, res, *args):
        return ctypes.CFUNCTYPE(res, p, p, *(t for t, _ in args))(addr)(obj, o.sel_registerName(sel), *(v for _, v in args))

    text = lambda s: send(o.objc_getClass(b"NSString"), b"stringWithUTF8String:", p, (ctypes.c_char_p, s.encode()))   # noqa: E731
    checker = send(o.objc_getClass(b"NSSpellChecker"), b"sharedSpellChecker", p)
    langs, ro = send(checker, b"availableLanguages", p), text("ro")
    if not send(langs, b"containsObject:", ctypes.c_bool, (p, ro)):
        return []
    sel = b"checkSpellingOfString:startingAt:language:wrap:inSpellDocumentWithTag:wordCount:"
    return [send(checker, sel, _Range, (p, text(w)), (ctypes.c_long, 0), (p, ro), (ctypes.c_bool, False),
                 (ctypes.c_long, 0), (p, None)).length == 0 for w in words]


if __name__ == "__main__":
    print(json.dumps(_check(json.load(sys.stdin))))
