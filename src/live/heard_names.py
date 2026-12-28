"""Names the service itself teaches (idea 2, 2026-11-29 evening).

  - When a passage is announced (book + chapter), its main names join today's names, for the
    Romanian recogniser's boost and the near-miss repair: Luke 19 was announced at 19:32:35 and
    Zacchaeus came out «Zak», «Zaku», «Izaku»; Jonah «Ionute!», «Ioana».
  - A name said with «fratele» / «sora» and a surname («fratele prezbiter, Mitică Maftean», the
    guest welcomed at 18:16:10, later "brother Mitrik" 3×) is learned for the rest of the service:
    boosted and kept as written, never used to rewrite other words.

Both are kept for SERVICE_S, so the next service starts clean."""
from __future__ import annotations

import collections
import re
import time

from textnorm import fix_cedilla, fold_diacritics

SERVICE_S = 3 * 60 * 60
MAX_PASSAGE = 8                       # names of one chapter (the most frequent)
MAX_WELCOME = 12

_CAP = r"[A-ZĂÂÎȘȚ][a-zăâîșț]+(?:-[A-ZĂÂÎȘȚ][a-zăâîșț]+)?"
_TITLES = r"(?:prezbiter\w*|prezbite|pastor\w*|păstor\w*|diacon\w*|evanghelist\w*|predicator\w*|frate|dirijor\w*)"
_WELCOME = re.compile(rf"\b(?:fratele|fratelui|sora|sorei|sorii|familia|familiei)\s+(?:{_TITLES}[,]?\s+){{0,2}}"
                      rf"({_CAP})\s+({_CAP})\b")
# God, the church and the words a chapter capitalises that are not people or places
_NOT_NAME = {"dumnezeu", "dumnezeul", "dumnezeului", "domnul", "domnului", "doamne", "isus", "hristos",
             "cristos", "duhul", "duhului", "tatal", "tatalui", "fiul", "fiului", "sfant", "sfantul",
             "sfantului", "atotputernicul", "cel", "biserica", "bisericii", "evanghelia", "philadelphia",
             "amin", "aleluia", "fratele", "sora", "familia", "pastor", "pastorul"}


def _fold(w: str) -> str:
    return fold_diacritics(fix_cedilla(w).casefold())


def welcome_names(text: str, lexicon=frozenset()) -> list[str]:
    """«fratele [title] Name Surname» in the Romanian: "Name Surname". The surname must not be a
    Romanian word (`lexicon`, folded) nor a God word: «fratele Ilie Vine» is not learned."""
    out = []
    for m in _WELCOME.finditer(fix_cedilla(text or "")):
        first, last = m.group(1), m.group(2)
        if _fold(first) in _NOT_NAME or _fold(last) in _NOT_NAME or _fold(last) in lexicon:
            continue
        out.append(f"{first} {last}")
    return out


_LOWER: dict[int, set] = {}


def _lower_words(bible) -> set[str]:
    """Folded words the Romanian Bible writes in lower case somewhere (so not names)."""
    got = _LOWER.get(id(bible))
    if got is None:
        got = set()
        for t in bible.text["ro"]:
            for w in re.findall(r"[a-zăâîșțş]+", t):
                if w[:1].islower():
                    got.add(_fold(w))
        _LOWER[id(bible)] = got
    return got


def passage_names(bible, book: int, chapter: int, top: int = MAX_PASSAGE) -> list[str]:
    """The names of a chapter (Romanian, as printed): capitalised words not at a sentence start and
    not Romanian words, most frequent first. Luke 19 → Zacheu, Ierihon, Ierusalim, …"""
    if bible is None:
        return []
    ch = bible.chapter(book, chapter)
    if ch is None:
        return []
    count: collections.Counter = collections.Counter()
    shown: dict[str, str] = {}
    for v in range(ch[0], ch[1] + 1):
        ws = (bible.text["ro"][v] or "").split()
        for i, w in enumerate(ws):
            word = re.sub(r"^[\W\d_]+|[\W\d_]+$", "", w)
            if len(word) < 3 or not word[:1].isupper() or "-" in word:
                continue
            if i == 0 or re.search(r"[.!?:;\"„“«]$", ws[i - 1]) or ws[i - 1][-1:] in "„“«\"":
                continue                                  # a sentence's first word
            if word[:1] in "„“«\"":
                continue
            f = _fold(word)
            if f in _NOT_NAME or f in _lower_words(bible):
                continue                                  # «Templu», «Lui», «Cuvântul»: written small elsewhere
            count[f] += 1
            shown.setdefault(f, word)
    return [shown[f] for f, _ in count.most_common(top)]


MAX_WORDS = 6                         # rare words of one chapter, boosted


def passage_words(bible, book: int, chapter: int, top: int = MAX_WORDS) -> list[str]:
    """The long, rare words of a chapter (idea 28, 2026-12-06 evening: Isaiah 61 «prinșilor», «slobozenia»
    heard «prinț», «slobbozenie»): 8+ letters, in at most 12 verses of the Bible, the rarest first."""
    ch = bible.chapter(book, chapter) if bible is not None else None
    if ch is None:
        return []
    key = id(bible)
    if key not in _DF:
        df: collections.Counter = collections.Counter()
        for t in bible.text["ro"]:
            df.update({w.lower() for w in re.findall(r"[^\W\d_]+", t or "")})
        _DF[key] = df
    df, seen = _DF[key], {}
    for v in range(ch[0], ch[1] + 1):
        for w in re.findall(r"[^\W\d_]+", bible.text["ro"][v] or ""):
            if len(w) >= 8 and w[:1].islower() and df[w] <= 12:
                seen.setdefault(w, df[w])
    return sorted(seen, key=lambda w: -seen[w])[:top]   # the commoner of the rare: the ones said aloud


_DF: dict[int, collections.Counter] = {}


# --- a Bible story's names, learned when its anchor words are said (idea 2, 2026-12-13 evening) -----------
# Lev 10 (Nadab and Abihu) told from memory, no chapter announced: «Aaron» and «foc» said, then «Nadab și
# Abihu» heard «cahni pe Iași»; Joshua 7: «Iosua», «nimicire», then «Acan» heard «Aan» → "Ahithophel". The
# story's chapter names join the boost and the near-miss repair, as an announced chapter's do.
import csv
import pathlib

STORIES_CSV = pathlib.Path(__file__).resolve().parents[2] / "data" / "bible_stories.csv"
STORY_WINDOW_S = 15 * 60              # the anchor words may be said this far apart


def load_stories(path=STORIES_CSV) -> list[dict]:
    if not pathlib.Path(path).is_file():
        return []
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            groups = [[w.strip() for w in g.split("+") if w.strip()] for g in r["anchors"].split("|")]
            out.append({"story": r["story"], "book": int(r["book"]), "chapter": int(r["chapter"]),
                        "anchors": [g for g in groups if g]})
    return out


STORIES = load_stories()


class StoryWatch:
    """The anchor words said in the last STORY_WINDOW_S: `said(text)` returns the stories they now complete
    (each once a service). An anchor is the start of a folded word (4+ letters: «nimicirea», «Ierihonului»), or
    the whole word for a short one («ai»)."""

    def __init__(self, stories=None):
        self.stories = STORIES if stories is None else stories
        self.seen: dict[str, float] = {}               # anchor -> when last said
        self.done: set[str] = set()
        self._anchors = {a for st in self.stories for g in st["anchors"] for a in g}

    def said(self, text: str, now: float | None = None) -> list[dict]:
        now = time.time() if now is None else now
        for w in {_fold(x) for x in re.findall(r"[^\W\d_]+", text or "")}:
            for a in self._anchors:
                if w == a or len(a) >= 4 and w.startswith(a):
                    self.seen[a] = now
        fresh = {a for a, t in self.seen.items() if now - t <= STORY_WINDOW_S}
        got = []
        for st in self.stories:
            if st["story"] not in self.done and any(all(a in fresh for a in g) for g in st["anchors"]):
                self.done.add(st["story"])
                got.append(st)
        return got


class Heard:
    """The names learned in this service: `passage` (boost + repair), `welcome` (boost + kept)."""

    def __init__(self):
        self.passage: list[str] = []
        self.words: list[str] = []    # the passage's rare words: boosted, never used to rewrite
        self.welcome: list[str] = []
        self._seen_refs: set = set()
        self._t = time.time()

    def _fresh(self):
        if time.time() - self._t > SERVICE_S:
            self.__init__()

    def add_passage(self, names: list[str], ref) -> bool:
        self._fresh()
        if ref in self._seen_refs:
            return False
        self._seen_refs.add(ref)
        new = [n for n in names if n not in self.passage]
        self.passage = (self.passage + new)[-3 * MAX_PASSAGE:]
        self._t = time.time()
        return bool(new)

    def add_words(self, words: list[str]) -> None:
        self._fresh()
        self.words = list(dict.fromkeys(words + self.words))[:2 * MAX_WORDS]

    def add_welcome(self, names: list[str]) -> bool:
        self._fresh()
        new = [n for n in names if n not in self.welcome]
        self.welcome = (self.welcome + new)[-MAX_WELCOME:]
        if new:
            self._t = time.time()
        return bool(new)

    def boost(self) -> list[str]:
        self._fresh()
        return list(dict.fromkeys(self.passage + self.welcome + self.words))
