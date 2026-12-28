"""Whole sentences for the translator (`live.translate_sentences`), cut from the recogniser's pieces.

The pieces are cut by audio pauses, and the recogniser ends nearly every piece with a full stop, so
translating piece by piece breaks sentences at random. `SentenceCutter` joins the pieces again and
cuts them at the speaker's sentence ends, as scripts/sentence_cut.py measured offline (PR 15):

  - a sentence ends at . ! ? … only when the next word starts with a capital letter or a digit
    («…noi. | experiența» is one sentence, «…părtășie. | Este» two);
  - a gap of more than `gap_s` in the speech ends whatever is buffered;
  - a sentence longer than `cap_s` is cut at its best point: a comma before a conjunction, else a
    piece end (a pause), else a comma; never before `min_words` words;
  - the recogniser's fake full stops inside a sentence are taken out of the text the translator sees.

An English speaker's pieces are cut the same way by their English transcript (`multi`, Parakeet's
text, punctuated and capitalised like the Romanian one): `SentenceCutter(key="multi")`.

Knowing that a sentence ended needs the next word, which comes with the next piece. The pipeline
also closes a sentence that ends in . ! ? when the engine reports `quiet_s` of silence after it
(`quiet` events), and anything after `gap_s` of silence, so a sentence before a pause does not wait.

The cutter knows nothing of threads or clocks; the pipeline (pipeline.PipelineMixin) feeds it."""
from __future__ import annotations

import re

from segmenter import _CONJ, DANGLING, NEGATION_END
from textnorm import fold_diacritics

# idea 38 (2026-11-29): the conjunctions a capped sentence may be cut before even with no comma
# («…mulțumire | și închinarea noastră…»); «că» / «pentru că» too. Never after a word the next one
# completes (DANGLING, a negation, idea 35's open ends).
CUT_CONJ = {"și", "dar", "căci", "că", "iar", "însă", "and", "but", "because", "so"}
_MONTHS_EN = ("january", "february", "march", "april", "may", "june", "july", "august", "september",
              "october", "november", "december")
_DATE_END = re.compile(r"\b(?:" + "|".join(_MONTHS_EN) + r")\s+\d{1,2}\W*$", re.I)
_DAY_TAIL = re.compile(r"^\d{1,2}(?:st|nd|rd|th)\b", re.I)
_NAME_LINK = {"si", "și", "and", "familia", "familiei", "fratele", "sora", "frate", "sor"}

HARD = re.compile(r"[.!?…]+[\"»”]?$")
ENDS = ("end", "quiet", "gap", "flush")      # why a unit was closed at a real end (not cut by the cap)


def piece_words(ev: dict, key: str = "ro") -> list[str]:
    return (ev.get(key) or "").split()


def sentence_text(text: str) -> str:
    """The words without the recogniser's piece-end full stops inside a sentence (a full stop
    followed by a lower-case word); «...» and the last word's stop stay. A day split at a piece end
    is one number again: "December 1." | "4th" → "December 14th" (idea 25, 2026-11-29)."""
    ws = text.split()
    out = []
    i = 0
    while i < len(ws):
        a = ws[i]
        b = ws[i + 1] if i + 1 < len(ws) else "X"
        prev = ws[i - 1] if i else ""
        if re.fullmatch(r"\d\.?", a) and _DAY_TAIL.match(b) and prev.lower().strip(",") in _MONTHS_EN:
            out.append(a.rstrip(".") + b)            # "1." + "4th," → "14th,"
            i += 2
            continue
        if a.endswith(".") and not a.endswith("..") and b[:1].islower():
            a = re.sub(r"\.$", "", a)
        out.append(a)
        i += 1
    return " ".join(out)


def date_open(text: str) -> bool:
    """English that ends on a month and a day of one or two digits ("…are December 1."): the day may
    go on in the next piece ("4th"), so the sentence waits for it (idea 25)."""
    return bool(_DATE_END.search(text.strip()))


def _fold(w: str) -> str:
    return fold_diacritics(re.sub(r"[^\w-]", "", w).lower())


def ends_in_names(text: str, names) -> bool:
    """The text stops inside a run of today's names (idea 2, 2026-11-29: three couples «familia
    <Surname> <Husband> și <Wife>, …» cut across pieces and grouped wrongly): its last word is one
    of `names` (folded words) and the word before it is a name too, «și», «familia», «fratele»."""
    if not names:
        return False
    ws = [w for w in (_fold(x) for x in text.split()) if w]
    return len(ws) >= 2 and ws[-1] in names and (ws[-2] in names or ws[-2] in _NAME_LINK)


# idea 32 (2026-12-06 evening): English words the next one completes. "He doesn't transform | the
# outside", "we see that he had a | inward transformation", "with a false | ad" lost their meaning.
_EN_DET = frozenset("a an the my your his her our their its every".split())
_EN_AUX = frozenset("is are was were be been am has have had do does did doesn't don't didn't isn't aren't wasn't "
                    "weren't hasn't haven't hadn't will won't would can can't cannot could should shall may might "
                    "must to of with from into than as".split())
# verbs that say nothing without their object, and adjectives left without their noun after a / the / his
_EN_VERB = frozenset("transform transforms push pushes put puts give gives gave make makes made bring brings brought "
                     "want wants need needs let lets shed sheds take takes took show shows".split())
_EN_ADJ = frozenset("false new good great little small big first last second third next single certain different same "
                    "very true holy own bad old young right wrong many".split())


def held_word_en(words: list[str]) -> bool:
    """An English head that must not end here: an article, a possessive, an auxiliary, a verb with
    no object yet, or "a / the / his + adjective" with no noun."""
    if not words or re.search(r"[,;:.!?…]\W*$", words[-1]):
        return not words
    last, before = (re.sub(r"[^\w']", "", w).lower() for w in (words[-1], words[-2] if len(words) > 1 else ""))
    return last in _EN_DET or last in _EN_AUX or last in _EN_VERB or (last in _EN_ADJ and before in _EN_DET)


_NAME_TO_COME = re.compile(r"\b(?:call|calls|called|name|names|named|gave)\s+(?:his|her|its|the\s+child'?s?)\s+name\.?\W*$|"
                           r"\b(?:shall|will|to|must|should)\s+(?:call|name)\s+(?:him|her)\.?\W*$", re.I)


def open_end_en(text: str) -> bool:
    """English whose full stop is the recogniser's, not the speaker's: the last word is an article or
    a possessive ("…he had a."); or the name is still to come ("he called his name." | "Jesus." → «i-a dat
    numele de Iosif.», 2026-12-25)."""
    if _NAME_TO_COME.search(text.strip()):
        return True
    m = re.search(r"([\w']+)\.\W*$", text.strip())
    return bool(m) and m.group(1).lower() in _EN_DET - {"his", "its", "her"}   # "It is his."


def held_word(words: list[str], key: str = "ro") -> bool:
    """A head that must not end here (idea 38's cut): on a word the next one completes (din, de, să,
    a negation) or on an open end of idea 35."""
    if not words:
        return True
    if key == "multi" and (held_word_en(words) or _NAME_TO_COME.search(" ".join(words))):
        return True
    last = _fold(words[-1])
    if last in {_fold(w) for w in DANGLING} or last in NEGATION_END:
        return True
    global _open_end
    if _open_end is None:
        try:
            from pipeline import open_end as _oe   # noqa: PLC0415 - pipeline imports this module
        except ImportError:                        # imported on its own (scripts)
            _oe = False
        _open_end = _oe
    return bool(_open_end) and _open_end(" ".join(words))


_open_end = None


def _starts_sentence(word: str) -> bool:
    w = word.lstrip("\"„“«([-–—")
    return w[:1].isupper() or w[:1].isdigit()


def split_piece(ev: dict, i: int, tail_id, key: str = "ro") -> tuple[dict, dict]:
    """Piece `ev` cut after word `i` of its `key` transcript: (head, tail). Times are spread evenly
    over the piece's speech; the other transcripts are cut at the same share of their words."""
    ws = piece_words(ev, key)
    n = len(ws)
    frac = (i + 1) / n
    a = ev.get("t_speech", ev["t_start"])
    b = ev["t_end"]
    t_cut = a + (b - a) * frac

    def cut(text: str) -> tuple[str, str]:
        w = (text or "").split()
        k = round(len(w) * frac)
        return " ".join(w[:k]), " ".join(w[k:])

    heads, tails = {key: " ".join(ws[:i + 1])}, {key: " ".join(ws[i + 1:])}
    for k in ("ro", "multi", "en"):
        if k != key:
            heads[k], tails[k] = cut(ev.get(k))
    audio = float(ev.get("audio_s") or 0)
    head = {**ev, **heads, "t_end": t_cut, "audio_s": audio * frac}
    tail = {k: v for k, v in ev.items() if k not in ("seam", "reheard", "joints")}
    tail.update({"id": tail_id, **tails, "t_start": t_cut,
                 "t_speech": t_cut, "audio_s": audio * (1 - frac), "split_of": ev.get("id")})
    return head, tail


class SentenceCutter:
    """Pieces in (`add`), sentences out: each a list of pieces (the first and last may be parts of a
    piece) and why it closed: "end" (the next word starts a sentence), "cap", "gap", or whatever the
    caller passes to `flush` ("quiet", "wait", "flush")."""

    def __init__(self, cap_s: float = 12.0, gap_s: float = 2.5, min_words: int = 3, key: str = "ro",
                 cap_words: int = 0, names=frozenset(), hold_open: bool = True):
        self.cap_s, self.gap_s, self.min_words = cap_s, gap_s, min_words
        self.cap_words = cap_words          # idea 38: a sentence of more words is cut too (0 = no word cap)
        self.names = names                  # today's names, folded: a run of them is not cut at its full stops
        self.hold_open = hold_open          # never cut the cap after a word the next one completes
        self.key = key                      # the transcript cut by: "ro", or "multi" for an English speaker
        self.evs: list[dict] = []
        self._splits = 0

    # --- state --------------------------------------------------------------------------------
    def _words(self) -> list[tuple[int, int, str, float]]:
        """(piece index, word index in the piece, word, time) of every buffered word."""
        out = []
        for k, e in enumerate(self.evs):
            ws = piece_words(e, self.key)
            a, b = e.get("t_speech", e["t_start"]), e["t_end"]
            for i, w in enumerate(ws):
                out.append((k, i, w, a + (b - a) * (i + 1) / len(ws)))
        return out

    @property
    def waiting_end(self) -> bool:
        """The buffer ends in . ! ? …: the sentence is over unless the next word starts in lower case."""
        ws = self._words()
        return bool(ws) and bool(HARD.search(ws[-1][2]))

    @property
    def last_end(self) -> float | None:
        return self.evs[-1]["t_end"] if self.evs else None

    # --- in and out ---------------------------------------------------------------------------
    def add(self, ev: dict) -> list[tuple[list[dict], str]]:
        out = []
        if self.evs and ev.get("t_speech", ev["t_start"]) - self.evs[-1]["t_end"] > self.gap_s:
            out.append(self._take(len(self.evs), "gap"))      # the speaker stopped: send what there is
        self.evs.append(ev)
        while True:
            cut = self._next_cut()
            if cut is None:
                break
            out.append(cut)
        return [u for u in out if u[0]]

    def flush(self, why: str = "flush") -> tuple[list[dict], str] | None:
        if not self.evs:
            return None
        return self._take(len(self.evs), why)

    def _next_cut(self) -> tuple[list[dict], str] | None:
        ws = self._words()
        if not ws:
            return None
        t0 = ws[0][3]
        cap = next((m for m, x in enumerate(ws) if x[3] - t0 >= self.cap_s
                    or (self.cap_words and m >= self.cap_words)), None)
        for j in range(len(ws) - 1):
            if cap is not None and j > cap:
                break
            if j + 1 >= self.min_words and HARD.search(ws[j][2]) and _starts_sentence(ws[j + 1][2]) \
                    and not self._joined(ws[j][2], ws[j + 1][2], ws[j - 1][2] if j else ""):
                return self._cut_after(ws, j, "end")
        if cap is None or (cap == len(ws) - 1 and HARD.search(ws[cap][2])):
            return None                     # under the cap, or the cap fell on a possible end: wait for the next word
        # best point by rank: a comma before a conjunction 3, a pause (piece end) before one 2.5, a pause
        # 2, a conjunction with no comma or pause 1.5 (idea 38), any comma 1; never after a held word
        best, rank = None, 0
        for i in range(cap - 1, self.min_words - 2, -1):
            r = 0
            nxt = ws[i + 1][2].lower().strip(",.;:")
            conj = nxt in CUT_CONJ or (nxt == "pentru" and i + 2 < len(ws) and ws[i + 2][2].lower().strip(",.;:") == "că")
            if ws[i][2].endswith((",", ";", ":")):
                r = 3 if nxt in _CONJ else 1
            elif ws[i][0] != ws[i + 1][0]:
                r = 2.5 if conj else 2
            elif conj:
                r = 1.5
            if r > rank and not (self.hold_open and held_word([x[2] for x in ws[:i + 1]], self.key)):
                best, rank = i, r
        if best is None and self.hold_open and self.key == "multi":   # idea 32: nor at the cap itself
            best = next((i for i in range(cap, max(cap - 5, self.min_words - 1), -1)
                         if not held_word([x[2] for x in ws[:i + 1]], self.key)), None)
        return self._cut_after(ws, best if best is not None else cap, "cap")

    def _joined(self, a: str, b: str, before: str) -> bool:
        """A full stop the next word does not start a sentence after: inside a run of today's names
        («… Pop Ion. | Maria …», idea 2) or a day split in two («December 1.» | «4th», idea 25)."""
        if _DAY_TAIL.match(b) and before.lower().strip(",") in _MONTHS_EN and re.fullmatch(r"\d\.", a):
            return True
        if self.names:
            fa, fb = _fold(a), _fold(b)
            return fa in self.names and (fb in self.names or fb in _NAME_LINK)
        return False

    def _cut_after(self, ws, j: int, why: str) -> tuple[list[dict], str]:
        k, i = ws[j][0], ws[j][1]
        if i < len(piece_words(self.evs[k], self.key)) - 1:          # the cut falls inside piece k
            self._splits += 1
            head, tail = split_piece(self.evs[k], i, f"{self.evs[k].get('id')}.{self._splits}", self.key)
            self.evs[k:k + 1] = [head, tail]
        return self._take(k + 1, why)

    def _take(self, n: int, why: str) -> tuple[list[dict], str]:
        unit, self.evs = self.evs[:n], self.evs[n:]
        return unit, why
