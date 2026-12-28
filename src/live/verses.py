"""Bible verses recognised by their words: when a piece is part of a known verse, caption the
matching part of the published text (World English Bible for RO→EN, Cornilescu for EN→RO)
instead of the translator's guess. Psalm 71:3 "Tu ai hotărât să mă scapi" came out as "You
have decided to cast me off", Philippians 1:21 "a muri este un câștig" as "She died. | it is
a gain", Psalm 103:14 "suntem țărână" as "we are a nation".

The recent pieces (a window of WINDOW words, the current piece last) are aligned word by word
(fuzzy: "scap" ~ "scapi"; diacritics, â/î and ea/ia folded) against the verses:
  - of a reference announced a few pieces back (scripture.Reading: "Psalmul 71, versetul 3")
    or of the passage matched just before (a reading goes on for several pieces): a few
    matching words are enough (NEAR_*);
  - of the whole Bible otherwise, found through an index of word pairs: only long, clean and
    rare matches (GLOBAL_*), so "în numele lui Isus Hristos" or "slava lui Dumnezeu" (in
    hundreds of verses) never count.
Only the words of the current piece that matched are captioned, located in the target verse
through a word lexicon learned from the two texts (data/bible/lexicon.tsv.gz) and snapped to
punctuation or a conjunction: the published text does not run ahead of the speaker, and what
was captioned already is not repeated. Three or more words of the piece around the verse are
translated as usual (Match.before / after), and so are 1-2 words unless they are the verse's
own words split differently ("prea iubiților" = "Preaiubiților"). Unsure means no match: the translator then works
as before, with the reference hint of scripture.py.
Since 2026-10-26 (translation idea 27) a match is used only when the whole piece is the verse
and it matches closely (`shown`); otherwise the piece is translated as usual.

The texts are data/bible/verses.tsv.gz (scripts/fetch_bible.py; licences in data/bible/
README.md). The index takes a few seconds to build, in a background thread started with the
matcher; until it is ready nothing matches."""
from __future__ import annotations

import array
import bisect
import collections
import csv
import dataclasses
import functools
import gzip
import math
import pathlib
import re
import sys
import threading

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from textnorm import fix_cedilla, fold_diacritics, phon_key   # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import scripture   # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "bible" / "verses.tsv.gz"

WINDOW = 28             # words of the previous pieces aligned together with the current one
GLOBAL_WORDS = 6        # with no reference: matching words in the window ...
GLOBAL_OWN = 3          # ... of them in the current piece
GLOBAL_QUALITY = 0.75   # ... matching words / aligned span
SURE_WORDS = 10         # ... a quote this long may be in several verses (parallels)
GLOBAL_IDF = 15.0       # ... rarity: summed log(verses / verses with the word) of the content words
NEAR_WORDS = 3          # with an announced reference or right after a matched verse
NEAR_OWN = 2
NEAR_QUALITY = 0.6
NEAR_IDF = 4.0          # summed rarity of the current piece's matching content words
SHOW_QUALITY = 0.85     # a verse is captioned only when the whole piece is the verse and matches this well
PASSAGE_QUALITY = 0.7   # ... or this well, inside a passage read earlier in the service (idea 3, 2026-12-27)
PASSAGE_WORDS = 6       # ... and this many matching words
PASSAGE_NEXT = 3        # verses after a passage already read that still count as it
READ_QUALITY = 0.72     # ... or this well, in English, inside the announced verses (another version read, idea 13)
READ_WORDS = 8          # ... and this many matching words ("Awake, O sleeper": 5, cut at «Deșteaptă-te»)
READ_EXTRA = 2          # ... with at most this many of the reading's own words before / after the match
KEEP_LOCK = 4           # pieces a matched passage stays "near" after its last match
NEAR_VERSES = 4         # verses after the reference (or the last match) searched as "near"
MIN_SIM = 0.7           # word similarity that counts as a match
RUN_ON = 4              # words a caption may run on to its clause's end rather than stop on a little word
INSIDE_WORDS = 12       # a piece after a verse caption that is all that verse's next words (8 until 2026-12-14: «să se
#                         întoarcă și să dea slavă lui Dumnezeu», Luke 17:18, 9 words, went to the translator)
RUN_PAST = 8            # words a caption may run past its end to the published partner of a word the speaker said
MIN_DICE = 0.15         # lexicon strength that anchors a source word to a target word
CANDIDATES = 6
RECENT_PIECES = 30      # ~2 min: a verse's words captioned this recently are not captioned again (idea 3)
SHORT_CAPTION = 4       # a caption of fewer words needs a reference in force for its chapter (idea 3)
TAIL_WORDS = 3          # a verse's last source words captioned with the piece before them (idea 36)
WIDEN = 2               # target words a caption may start earlier to take in a reordered word
VOCAB_MAX = 1 << 24        # word-pair code = id * VOCAB_MAX + next id

_STOP = {
    "ro": set("a ai al ale am ar are as au ca cand care ce cel cea cei cele cu da dar de din dupa "
              "e ea ei el eu fi fie fost i iar il in insa la le li lor lui m ma mai mi ne nici nu o "
              "pe pentru prin s sa sau se si sunt suntem te ti tu un una unei unui va vom vor voi "
              "este noi iti isi ii".split()),
    "en": set("a an and are as at be been but by do does for from had has have he her him his i if "
              "in is it its me my no not of on or our shall she so that the their them they this "
              "to us was we were what when which who will with you your all".split()),
}
# where a caption piece may start or end in the target text: before these words
_CONJ = {"ro": {"si", "dar", "ci", "caci", "iar", "ca", "sa", "pentru", "care", "cand"},
         "en": {"and", "but", "for", "that", "who", "when", "because", "so", "to"}}
# words that lead into what follows: a caption does not end on them ("… our secret sins in")
_LEAD = {"ro": set("si de la in pe cu din ca sa ca care dar ci iar pentru prin un o al ale ai cel cea "
                   "cei cele spre dupa catre".split()),
         "en": set("the a an of in on to and or if for by with from at as that which who but so into "
                   "upon than my your his her our their its this these those whose".split())}
# a paraphrase, not a quote: "că el ascultă rugăciunea" (that He hears prayer) is not Psalm 65:2
# starting mid-sentence; with no announced reference a match after these words is refused
_INTO = {"ro": set("ca el ea ei ele noi voi tu eu care ce de si cum cel cea cei spunea zice spune "
                   "zicea scrie sau".split()),
         "en": set("that he she they we you who which what how says said".split())}
_NEG_SAID = {"ro": re.compile(r"\b(?:nu|n|nici|niciodata)\b"), "en": re.compile(r"\b(?:not|no|never|nor)\b")}
_NEG_TGT = {"en": {"not", "no", "never", "nor", "neither"}, "ro": {"nu", "nici", "niciodata", "n"}}
PREV_SHARE = 0.6        # the previous piece's words that must align with the verse to redo it
# archaic KJV forms, matched as the modern words a preacher says
_KJV = {"thee": "you", "thou": "you", "ye": "you", "thy": "your", "thine": "your", "hath": "has",
        "hast": "have", "doth": "does", "dost": "do", "art": "are", "shalt": "shall", "wilt": "will",
        "unto": "to", "saith": "says", "spake": "spoke", "yea": "yes"}
_TOK = {"ro": re.compile(r"[0-9a-zăâîșț]+"), "en": re.compile(r"[0-9a-z]+")}
_READ_NUMBER = re.compile(r"^\W*(\d{1,3})(?:\s*[-–]\s*\d{1,2})?\s*[.,:;]?\s+(?=[^\W\d_])")
_BREAK = re.compile(r"[,;:.!?…—–]")
_END = re.compile(r"[;:.!?…][\"”’»]*$")             # a word that ends a sentence


@functools.lru_cache(maxsize=200_000)
def key(word: str, lang: str) -> str:
    """The matching key of one lower-case word."""
    if lang == "ro":
        return fold_diacritics(phon_key(word))
    return _KJV.get(word, word)


# counts are no evidence of a verse: "de două ori sau de trei ori" (twice or three times) matched
# Job 33:29 "God does all these things, twice, yes three times, with a man" (2026-10-25)
_NUMBERS = {"ro": set("doi doua trei patru cinci sase sapte opt noua zece suta sute mie mii ori oara "
                      "prima primul".split()),
            "en": set("two three four five six seven eight nine ten hundred thousand twice times "
                      "once first second third".split())}


def content(k: str, lang: str) -> bool:
    return len(k) >= 3 and k not in _STOP[lang] and k not in _NUMBERS[lang]


def _lower(text: str, lang: str) -> str:
    t = fix_cedilla(text).lower().replace("’", "'")
    return re.sub(r"'(s|t|ll|re|ve|d|m)\b", r"\1", t) if lang == "en" else t   # don't → dont


def words(text: str, lang: str) -> list[tuple[str, int, int]]:
    """(key, start, end) for each word of `text`: positions in `text` itself, also after
    "don't" → "dont" made the lowered text shorter (the caption cuts `text` at them)."""
    low = _lower(text, lang)
    if len(low) == len(text):
        return [(key(m.group(0), lang), m.start(), m.end()) for m in _TOK[lang].finditer(low)]
    at, j = [], 0                                       # at[i]: where low[i] came from in text
    plain = fix_cedilla(text).lower().replace("’", "'")
    for i, ch in enumerate(low):
        while j < len(plain) and plain[j] != ch:
            j += 1                                      # an apostrophe the rewrite dropped
        at.append(j)
        j += 1
    at.append(len(text))
    return [(key(m.group(0), lang), at[m.start()], at[m.end() - 1] + 1) for m in _TOK[lang].finditer(low)]


@functools.lru_cache(maxsize=500_000)
def sim(a: str, b: str) -> float:
    """Similarity of two keys: 1 equal, ~0.8 for an inflection or a recognition slip."""
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    short, long_ = min(la, lb), max(la, lb)
    if short < 3 or a[0] != b[0]:
        return 0.0
    if (a.startswith(b) or b.startswith(a)) and short >= max(3, long_ // 2):
        return 0.8                                         # scap ~ scapi, believ ~ believeth
    if long_ - short > 3:
        return 0.0
    prev = list(range(lb + 1))                             # Levenshtein distance
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    r = 1 - prev[lb] / long_
    return round(0.9 * r, 3) if r >= 0.75 else 0.0


class Keys:
    """A stream's words, kept as vocabulary ids (a few bytes a word); reads as strings."""

    def __init__(self, ids: np.ndarray, names: list[str]):
        self.ids, self.names = ids, names

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        if isinstance(i, slice):
            return [self.names[x] for x in self.ids[i].tolist()]
        return self.names[self.ids[i]]


@dataclasses.dataclass
class Stream:
    """One text of one language as a flat word sequence."""
    lang: str
    keys: Keys
    vocab: dict                  # key -> id (shared by the streams of a language)
    verse: np.ndarray            # verse index of each word
    first: np.ndarray            # first word of each verse (len = verses + 1)
    pairs: np.ndarray            # sorted word-pair codes (id * vocabulary + next id) ...
    where: np.ndarray            # ... and the word positions they start at
    idf: dict                    # key -> log(verses / verses containing it)


def _stream(lang: str, texts: list[str], vocab: dict, names: list) -> Stream:
    ids, first, df = array.array("i"), [], collections.Counter()
    tok = _TOK[lang].findall
    for t in texts:
        first.append(len(ids))
        ks = []
        for w in tok(_lower(t, lang)):
            k = key(w, lang)
            if k not in vocab:
                vocab[k] = len(names)
                names.append(k)
            ks.append(vocab[k])
        ids.extend(ks)
        df.update(set(ks))
    first.append(len(ids))
    first_a = np.array(first, dtype=np.int64)
    ids_a = np.frombuffer(ids, dtype=np.int32).copy()
    verse = np.repeat(np.arange(len(texts), dtype=np.int32), np.diff(first_a))
    stop = np.zeros(len(names) + 1, dtype=bool)
    stop[[vocab[k] for k in _STOP[lang] if k in vocab]] = True
    a, b = ids_a[:-1], ids_a[1:]
    where = np.nonzero(~(stop[a] & stop[b]))[0].astype(np.int32)
    code = a[where].astype(np.int64) * VOCAB_MAX + b[where]
    order = np.argsort(code, kind="stable")
    n = max(len(texts), 1)
    return Stream(lang, Keys(ids_a, names), vocab, verse, first_a, code[order], where[order],
                  {names[i]: math.log(n / c) for i, c in df.items()})


class Bible:
    """The verse texts and their word indexes: "ro" (Cornilescu), "en" (WEB, and the KJV for
    recognising English quotes)."""

    def __init__(self, path: pathlib.Path | str = DATA):
        path = pathlib.Path(path)
        self.refs, ro, web, kjv = [], [], [], []
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                self.refs.append((int(r["book"]), int(r["chapter"]), int(r["verse"])))
                ro.append(r["ro"])
                web.append(r["web"])
                kjv.append(r["kjv"])
        self.text = {"ro": ro, "en": web}                  # what is shown
        self._raw = {"ro": [ro], "en": [web, kjv]}          # each stream's own text (its punctuation)
        self._clauses: dict = {}
        vocab = {"ro": ({}, []), "en": ({}, [])}
        self.streams = {"ro": [_stream("ro", ro, *vocab["ro"])],
                        "en": [_stream("en", web, *vocab["en"]), _stream("en", kjv, *vocab["en"])]}
        self.index = {r: i for i, r in enumerate(self.refs)}
        self.lexicon: dict[tuple[str, str], float] = {}    # (ro key, en key) -> Dice
        lex = path.with_name("lexicon.tsv.gz")
        if lex.is_file():
            with gzip.open(lex, "rt", encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                    self.lexicon[(r["ro"], r["en"])] = float(r["dice"])

    def name_partners(self) -> dict[str, set[str]]:
        """English Bible names (lower case) -> the matching keys of their Romanian forms: a word the WEB writes
        capitalised mid-sentence twice or more and never in lower case, with its lexicon partners (Dice ≥ 0.5):
        "ahithophel" -> {"ahitofel"}, "peter" -> {"petru"}. For the check that the translator writes no Bible
        name the Romanian does not have (idea 2, 2026-12-13 evening: "Ahithophel" for «Aan»)."""
        if getattr(self, "_partners", None) is None:
            cap, low = collections.Counter(), set()
            for t in self.text["en"]:
                ws = t.split()
                for i, w in enumerate(ws):
                    x = re.sub(r"[^A-Za-z]", "", w)
                    if not x:
                        continue
                    if x[:1].islower():
                        low.add(x.lower())
                    elif i and not re.search(r"[.!?:;“‘\"]$", ws[i - 1]) and not w[:1] in "“‘\"":
                        cap[x.lower()] += 1
            names = {w for w, c in cap.items() if c >= 2 and w not in low and len(w) >= 3}
            part: dict[str, set[str]] = {w: set() for w in names}
            for (r, e), d in self.lexicon.items():
                if e in part and d >= 0.5:
                    part[e].add(r)
            self._partners = {w: p for w, p in part.items() if p}
        return self._partners

    def clause_starts(self, st: "Stream", v: int) -> set[int]:
        """The word indexes of verse v in stream st that follow a break («,;:.!?»): where a clause starts."""
        k = (id(st), v)
        if k not in self._clauses:
            i = next((q for q, x in enumerate(self.streams[st.lang]) if x is st), 0)
            text = _lower(self._raw[st.lang][i][v], st.lang)
            toks = list(_TOK[st.lang].finditer(text))
            self._clauses[k] = {q for q in range(1, len(toks))
                                if re.search(r"[,;:.!?]", text[toks[q - 1].end():toks[q].start()])}
        return self._clauses[k]

    def name(self, a: int, b: int) -> str:
        """'Psalms 103:14' or 'Psalms 103:14-15' for verses a..b (same chapter)."""
        bk, ch, v = self.refs[a]
        book = scripture.BOOKS[bk - 1].en if len(scripture.BOOKS) == 66 else str(bk)
        return f"{book} {ch}:{v}" + (f"-{self.refs[b][2]}" if b > a else "")

    def chapter(self, book: int, ch: int) -> tuple[int, int] | None:
        a = self.index.get((book, ch, 1))
        if a is None:
            return None
        b = a
        while b + 1 < len(self.refs) and self.refs[b + 1][:2] == (book, ch):
            b += 1
        return a, b


@dataclasses.dataclass
class Match:
    ref: str
    score: float                 # matching words / aligned span (window)
    words: int                   # matching words in the window
    caption: str                 # the published text of the words just said
    before: str = ""             # the piece's words before / after the verse, to translate
    after: str = ""
    near: bool = False           # found through an announced reference or the previous match
    replace_prev: bool = False   # the caption starts with the previous piece's words: show it in
    #                              place of the previous caption (the verse was not matched there)
    lead: str = ""               # the published words from the start of its sentence to the caption's
    #                              first word, when the caption starts mid-sentence (idea 3, 2026-11-29)
    inside: bool = False         # the piece is more words of the verse just captioned (idea 3)
    read: bool = False           # a looser match that still counts: inside a passage read in this service (idea 3),
    #                              or an English reading of the announced verses in another version (idea 13)

    def log(self) -> dict:
        d = {"ref": self.ref, "score": self.score, "words": self.words, "near": self.near}
        if self.replace_prev:
            d["replace_prev"] = True
        if self.lead:
            d["lead"] = self.lead
        if self.inside:
            d["inside"] = True
        if self.read:
            d["read"] = True
        if not self.caption and not self.inside:
            d["held"] = True
        return d


def shown(m: "Match") -> bool:
    """Only a piece that is all verse, matched closely, gets the published text. Spliced into the
    speaker's own sentence or matched loosely it broke the English translation: "says, I I have
    fought the good I am exhausted" (words around 2 Timothy 4:7), "you were with me my body" (1
    Corinthians 9:27 at 0.7) — bench on the corrected sermons, 2026-10-26. Real readings with
    recognition errors still match at 0.85-0.86 (Daniel 3:18). A held piece (no
    caption yet) is translated too: the next one may not qualify, and its words would be lost."""
    if m.inside:
        return True
    return bool(m.caption) and not m.before and not m.after and (m.score >= SHOW_QUALITY or m.read)


def align(w: list[str], r: list[str]) -> list[tuple[int, int, float]]:
    """Local alignment of the window keys `w` with the verse keys `r`: [(i, j, similarity)]."""
    n, m = len(w), len(r)
    if not n or not m:
        return []
    H = np.zeros((n + 1, m + 1))
    for i in range(1, n + 1):
        wi, row, up = w[i - 1], H[i], H[i - 1]
        for j in range(1, m + 1):
            s = sim(wi, r[j - 1])
            row[j] = max(0.0, up[j - 1] + (2 * s if s >= MIN_SIM else -1.0), up[j] - 0.8, row[j - 1] - 0.8)
    i, j = np.unravel_index(int(np.argmax(H)), H.shape)
    pairs = []
    while i > 0 and j > 0 and H[i, j] > 0:
        s = sim(w[i - 1], r[j - 1])
        if abs(H[i, j] - (H[i - 1, j - 1] + (2 * s if s >= MIN_SIM else -1.0))) < 1e-9:
            if s >= MIN_SIM:
                pairs.append((i - 1, j - 1, s))
            i, j = i - 1, j - 1
        elif abs(H[i, j] - (H[i - 1, j] - 0.8)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def _target(text: str, lang: str) -> tuple[list[str], list[set], list[int]]:
    """A target verse: its words as printed, their keys, and the positions a caption may start at."""
    ws = text.split()
    ks = [{k for k, *_ in words(x, lang)} for x in ws]
    conj = _CONJ[lang]
    breaks = [0] + [i for i in range(1, len(ws)) if _BREAK.search(ws[i - 1][-1:]) or ks[i] & conj] + [len(ws)]
    return ws, ks, breaks


def links(src: list[str], tgt: list[set], src_lang: str, lexicon: dict) -> list[tuple[int, int, float]]:
    """(source index, target index, Dice) for each source word's best partners (two at most)."""
    tl = "en" if src_lang == "ro" else "ro"
    cands = []
    for i, s in enumerate(src):
        if not content(s, src_lang):
            continue
        best = []
        for j, ks in enumerate(tgt):
            d = max((lexicon.get((s, t) if src_lang == "ro" else (t, s), 0.0) for t in ks if content(t, tl)),
                    default=0.0)
            if d >= MIN_DICE:
                best.append((d, j))
        cands += [(i, j, d) for d, j in sorted(best, reverse=True)[:2]]
    return cands


def anchors(cands: list[tuple[int, int, float]]) -> list[tuple[int, int]]:
    """The links in the same order in both texts (the heaviest such chain): (source, target)."""
    if not cands:
        return []
    score, back = [], []                                   # heaviest chain increasing in i and j
    for k, (i, j, d) in enumerate(cands):
        prev = [(score[q], q) for q in range(k) if cands[q][0] < i and cands[q][1] < j]
        s, q = max(prev, default=(0.0, -1))
        score.append(s + d)
        back.append(q)
    k, chain = int(np.argmax(score)), []
    while k >= 0:
        chain.append(cands[k][:2])
        k = back[k]
    return sorted(chain)


def project(p: int, n: int, m: int, breaks: list[int], words_: list[tuple[int, int]]) -> int:
    """The target word boundary for source word boundary p (0..n) of the same verse, between the
    boundaries of the corresponding words `words_`."""
    marks = sorted({b for i, j in words_ for b in ((i, j), (i + 1, j + 1))})
    if p <= 0 or n <= 0:
        return 0
    if p >= n:
        return m
    pts = [(0, 0)] + [(a, b) for a, b in marks if 0 < a < n and 0 < b < m] + [(n, m)]
    k = bisect.bisect_right([a for a, _ in pts], p) - 1
    (s0, t0), (s1, t1) = pts[k], pts[min(k + 1, len(pts) - 1)]
    t = t0 + (p - s0) * (t1 - t0) / max(s1 - s0, 1)
    if (p, round(t)) in marks:
        return round(t)
    near = min(breaks, key=lambda b: abs(b - t))
    return near if abs(near - t) <= 1.5 else int(round(t))


def display(text: str, lang: str) -> str:
    """The published text as captioned: the WEB's small-caps LORD/GOD written as the app's other
    captions write them."""
    if lang == "en":
        text = re.sub(r"\bLORD\b", "Lord", re.sub(r"\bGOD\b", "God", text))
    return text.strip()


_BIBLES: dict[pathlib.Path, Bible] = {}
_LOADING = threading.Lock()


class Matcher:
    """Finds the verse the speaker is reading; one per translator (it keeps the recent pieces)."""

    def __init__(self, path: pathlib.Path | str = DATA, background: bool = True):
        self.path, self.bible = pathlib.Path(path), None
        self.reset()
        if not self.path.is_file():
            return
        if background:
            threading.Thread(target=self._load, name="verses", daemon=True).start()
        else:
            self._load()

    def _load(self):
        try:
            with _LOADING:                                  # one copy for all translators (~90 MB)
                if self.path not in _BIBLES:
                    _BIBLES[self.path] = Bible(self.path)
            self.bible = _BIBLES[self.path]
        except Exception as e:                              # no verses: the translator as before
            print(f"verses: not loaded ({type(e).__name__}: {e})", file=sys.stderr)

    def reset(self):
        self.history: collections.deque = collections.deque()    # keys of the recent pieces
        self.lang = None
        self.lock = None          # (first verse, last verse) of the passage just matched
        self.lock_left = 0
        self.done = None          # (verse, target word) up to which the published text was shown
        self.next_src = None      # (stream, position) after the last source word captioned
        self.prev_n = 0           # words of the previous piece (for a verse matched one piece late)
        self.prev_verse = False   # the previous piece was captioned with the published text
        self.tail = None          # (stream, first, end): the verse's last words captioned ahead of the speaker
        self.pending_tail = None  # the same, set by the caption just made (moved to `tail` on the next piece)
        self.n = 0                # pieces seen
        self.recent: dict = {}    # verse -> (target words captioned up to, piece number)
        self.passages: list[list[int]] = []     # [first, last] verse of each passage read in this service
        self.last_span = None     # (first verse, last verse) of the caption just made
        self.shown_words: list[str] = []   # the caption just made, its lead included (idea 3)

    def _near(self, ref) -> list[tuple[int, int]]:
        """Verse ranges (first, last) of the announced reference and of the passage just matched."""
        b, out = self.bible, []
        if ref is not None and ref.book is not None:
            bk = next((i + 1 for i, x in enumerate(scripture.BOOKS) if x is ref.book), None)
            ch = b.chapter(bk, ref.chapter) if bk else None
            if ch:
                if ref.verse:
                    a = b.index.get((bk, ref.chapter, ref.verse), ch[0])
                    z = b.index.get((bk, ref.chapter, ref.verse_end or ref.verse), a)
                    out.append((max(ch[0], a - 1), min(ch[1], z + NEAR_VERSES)))
                else:
                    out.append(ch)
        if self.lock is not None and self.lock_left > 0:
            a, z = self.lock
            out.append((max(0, a - 1), min(len(b.refs) - 1, z + NEAR_VERSES)))
        return out

    def _passages(self) -> list[tuple[int, int]]:
        """The passages read so far (two verses or more captioned as published), with the next verses: a
        sermon on Luke 2:25-35 comes back to it for an hour, and a chapter goes on verse after verse."""
        last = len(self.bible.refs) - 1
        return [(max(0, a - 1), min(last, z + PASSAGE_NEXT)) for a, z in self.passages if z > a]

    def _remember(self, a: int, z: int):
        for p in self.passages:
            if p[0] - PASSAGE_NEXT - 1 <= z and a <= p[1] + PASSAGE_NEXT + 1:
                p[0], p[1] = min(a, p[0]), max(z, p[1])
                return
        self.passages.append([a, z])

    def _passage_read(self, out: "Match", said: int) -> bool:
        """A looser match counts inside a passage read in this service: the published words must cover what was
        said, and not start in the middle of one sentence and go on into the next."""
        n = len(out.caption.split())
        return bool(out.caption and not out.inside and out.score >= PASSAGE_QUALITY and out.words >= PASSAGE_WORDS
                    and self.last_span is not None and 0.7 * said <= n <= 2.2 * said
                    and not (out.caption[:1].islower() and re.search(r"[.!?][”’\"]*\s", out.caption))
                    and any(a <= self.last_span[0] and self.last_span[1] <= z for a, z in self._passages()))

    def _verse_number(self, text: str, ref=None) -> str:
        """The text without the verse number read out at its start («23-2 Isus i-a zis», John 11:23), when it
        is one of the next verses of the passage being read or of the reference in force."""
        m = _READ_NUMBER.match(text)
        if not m or self.bible is None:
            return text
        near = set()
        if self.lock is not None and self.lock_left > 0:
            a, z = self.lock
            near = {self.bible.refs[v][2] for v in range(a, min(len(self.bible.refs), z + PASSAGE_NEXT + 2))}
        if ref is not None and ref.book is not None and ref.verse:
            near.update(range(ref.verse, (ref.verse_end or ref.verse) + PASSAGE_NEXT + 1))
        return text[m.end():] if int(m.group(1)) in near else text

    def _book(self, ref) -> tuple[int, int] | None:
        """(first verse, last verse) of the announced reference's book."""
        if ref is None or getattr(ref, "book", None) is None:
            return None
        bk = next((i + 1 for i, x in enumerate(scripture.BOOKS) if x is ref.book), None)
        if bk is None:
            return None
        a = self.bible.index.get((bk, 1, 1))
        if a is None:
            return None
        z = a
        nxt = self.bible.index.get((bk + 1, 1, 1))
        z = (nxt - 1) if nxt is not None else len(self.bible.refs) - 1
        return a, z

    @staticmethod
    def _global(st: Stream, w: list[str]) -> list[int]:
        """Start positions in the stream of the regions sharing word pairs with the window."""
        stop = _STOP[st.lang]
        votes = collections.Counter()
        for i in range(len(w) - 1):
            if w[i] in stop and w[i + 1] in stop:
                continue
            a, b = st.vocab.get(w[i]), st.vocab.get(w[i + 1])
            if a is None or b is None:
                continue
            h = a * VOCAB_MAX + b
            lo, hi = np.searchsorted(st.pairs, [h, h + 1])
            if hi - lo > 3000:
                continue                                    # "a zis Domnul": everywhere
            for p in st.where[lo:hi]:
                votes[(int(p) - i) // 16] += 1
        return [d * 16 for d, c in votes.most_common(CANDIDATES) if c >= 2]

    def match(self, text: str, src: str = "ro", tgt: str = "en", ref=None, announced: bool = False) -> Match | None:
        """The published text for this piece if it is part of a verse, else None. Call once per
        piece, in order (the piece is remembered as context for the next ones). `announced`: the
        reference was named in this piece, so its verses may be captioned again."""
        text = self._verse_number(text, ref)
        piece = words(text, src)
        self.n += 1
        if announced:                                   # named again: may be read again
            self.recent, self.done = {}, None
        if self.lang != src:
            self.reset()
            self.lang = src
        hist = list(self.history)[-max(WINDOW - len(piece), 0):]
        self.history.extend(k for k, *_ in piece)
        while len(self.history) > WINDOW:
            self.history.popleft()
        self.lock_left -= 1
        if self.lock_left <= 0:
            self.done, self.next_src = None, None
        prev_n, prev_verse = self.prev_n, self.prev_verse
        self.prev_n, self.prev_verse = len(piece), False
        if self.bible is None or src not in self.bible.streams:
            return None
        next_src = self.next_src
        saved = (self.done, self.next_src, self.lock, self.lock_left)
        recent, shown_words = dict(self.recent), list(self.shown_words)
        self.pending_tail = None
        out = self._find(text, piece, hist, src, tgt, ref, prev_n, prev_verse)
        if out is None and next_src is not None and prev_verse:
            out = self._continues(piece, next_src)      # "Și iată.": held for the next caption
        if (out is None or not out.caption) and prev_verse and self.lock is not None:
            out = self._inside(text, piece, next_src, tgt) or out
        if out is not None and out.caption and len(out.caption.split()) < SHORT_CAPTION \
                and not out.inside and not self._in_ref(ref):
            out.caption = ""                            # "feet yet." for the stutter «picioare nuț» (2026-11-08)
        if out is not None and not shown(out) and src == "en":
            out = self._read_aloud(out, ref)
        if out is not None and not shown(out):
            out.read = self._passage_read(out, len(piece))
        if out is not None and not shown(out):
            self.done, self.next_src, self.lock, self.lock_left = saved
            out = None                                  # translated as usual, as if never matched
            self.pending_tail, self.recent, self.shown_words = None, recent, shown_words
            if prev_verse and self.lock is not None:
                out = self._inside(text, piece, next_src, tgt)
        if out is not None and out.caption and not out.inside and self.last_span is not None:
            self._remember(*self.last_span)
        self.prev_verse = out is not None
        self.tail, self.pending_tail = self.pending_tail, None
        return out

    def _read_aloud(self, out: "Match", ref) -> "Match":
        """An English reading of the announced verses in another version than WEB / KJV (the NKJV:
        "Look at the birds of the air, for they neither sow nor reap", Matthew 6:25-34 read in the
        2026-12-13 evening devotional, idea 13): the Cornilescu caption for a looser match (READ_QUALITY),
        with the reading's own short extra words around it taken as part of the verse ("Look at" before
        «Uitați-vă la păsările cerului», "stature?" after «la înălțimea lui?»). Only inside the
        announced verse range, so a sermon's paraphrase elsewhere is still translated."""
        if not out.caption or out.inside or out.score < READ_QUALITY or out.words < READ_WORDS or self.last_span is None \
                or ref is None or ref.book is None or not ref.verse:
            return out
        bk = next((i + 1 for i, x in enumerate(scripture.BOOKS) if x is ref.book), None)
        lo, hi = ref.verse, ref.verse_end or ref.verse
        for v in self.last_span:
            b, ch, n = self.bible.refs[v]
            if b != bk or ch != ref.chapter or not lo <= n <= hi:
                return out
        before, after = out.before.split(), out.after.split()
        # a caption from the verse's first word: the words before it are its opening, said otherwise
        # ("Look at the birds" for «Uitați-vă la păsările cerului»)
        first = self.bible._raw["ro"][0][self.last_span[0]].lstrip(" \"'„«‘")
        starts = first.startswith(out.caption[:15])
        if len(before) > (READ_EXTRA + 2 if out.lead or starts else READ_EXTRA) or len(after) > READ_EXTRA:
            return out
        # words after it only when the caption ends its clause (it says them otherwise: "stature?" for «la
        # înălțimea lui?»), not "O sleeper" after «Deșteaptă-te» (Ephesians 5:14, «tu, care dormi» left out)
        if after and not _BREAK.search(out.caption.rstrip("”’\"»")[-1:]):
            return out
        # the lead is what these words said ("Therefore do not worry" = «Nu vă îngrijorați dar,»), unless it is
        # much longer: then it was said in the piece before («Fugi de poftele tinereții…» for "along along")
        take = bool(before and out.lead) and len(out.lead.split()) <= len(before) + 2
        return dataclasses.replace(out, caption=f"{out.lead} {out.caption}" if take else out.caption, before="",
                                   after="", read=True, lead="" if take else out.lead)

    def take_tail(self, text: str, src: str = "ro") -> str:
        """The text without its first words when they are the verse's last words, already captioned
        with the previous piece (Matthew 6:30 «…pe voi. | puțin credincioșilor»): "won't he much more
        clothe you, you of little faith?" is on screen, so «puțin credincioșilor» is not translated
        again (Gemma gave "few faithful ones", 2026-11-08 evening). Call before match()."""
        tail, self.tail = self.tail, None
        if not tail or self.lang != src:
            return text
        st, a, z = tail
        piece = words(text, src)
        n = z - a
        if len(piece) < n or any(sim(piece[i][0], st.keys[a + i]) < MIN_SIM for i in range(n)):
            return text
        return text[piece[n - 1][2]:].lstrip(" ,;:.?!-–—\"”»")

    def _in_ref(self, ref) -> bool:
        """The caption just made is in the chapter of the reference in force."""
        if ref is None or ref.book is None or self.last_span is None:
            return False
        bk, ch, _ = self.bible.refs[self.last_span[0]]
        return scripture.BOOKS[bk - 1] is ref.book and ch == ref.chapter

    def _find(self, text, piece, hist, src, tgt, ref, prev_n, prev_verse) -> Match | None:
        if len(piece) < NEAR_OWN:
            return None
        w, h = hist + [k for k, *_ in piece], len(hist)
        found = []
        for st in self.bible.streams[src]:
            regions = [(int(st.first[a]), int(st.first[z + 1]), True) for a, z in self._near(ref)]
            for a, z in self._passages():               # read earlier: never on three words («dragostea lui Dumnezeu»)
                lo, hi = int(st.first[a]), int(st.first[z + 1])
                cand = self._judge(st, w, h, lo, align(w, st.keys[lo:hi]), True)
                if cand is not None and len(cand["mine"]) >= PASSAGE_WORDS:
                    found.append(cand)
            # a region found by its words in the announced book is near too: the chapter heard may be
            # wrong («Iov … capitolul 4» for 42, 2026-11-29, idea 3)
            book = self._book(ref)
            regions += [(max(0, p - 8), p + len(w) + 24,
                         book is not None and book[0] <= int(st.verse[min(p + len(w) // 2, len(st.keys) - 1)]) <= book[1])
                        for p in self._global(st, w)]
            for lo, hi, near in regions:
                cand = self._judge(st, w, h, lo, align(w, st.keys[lo:min(hi, len(st.keys))]), near)
                if cand is not None:
                    found.append(cand)
        if not found:
            return None
        best = max(found, key=lambda c: c["rank"])
        if not best["near"] and best["words"] < SURE_WORDS and \
                len({c["verse"] for c in found if c["rank"] >= best["rank"] - 1}) > 1:
            return None         # "enter into the kingdom of heaven": in several verses (a long quote is
        #                         the same text in each parallel: Deuteronomy 6:5 = Matthew 22:37)
        if not best["near"] and self._into(text, piece, best, h, src):
            return None
        return self._caption(text, piece, h, best, src, tgt, prev_n if not prev_verse else 0)

    def _continues(self, piece, next_src) -> Match | None:
        """A short piece (1-3 words) that is the next words of the verse being read ("Și iată."
        between "tot ce v-am poruncit." and "eu sunt cu voi" in Matthew 28:20): held, with no
        caption of its own, so the next caption shows it in the published wording instead of
        the translator's "And behold." before the verse's own "Behold"."""
        if self.lock_left <= 0 or not 0 < len(piece) <= 3:
            return None
        if not any(content(k, next_src[0].lang) for k, *_ in piece):
            return None                                 # "Nu.", "Și eu.": the preacher's own words
        st, at = next_src
        ahead = range(at, min(at + len(piece) + 3, len(st.keys)))
        found = [next((q for q in ahead if sim(k, st.keys[q]) >= MIN_SIM), None) for k, *_ in piece]
        if None in found:
            return None
        self.next_src = (st, max(found) + 1)
        b = self.bible
        v = int(st.verse[min(at, len(st.keys) - 1)])
        return Match(b.name(v, v), 1.0, len(piece), "", near=True)

    def _inside(self, text, piece, next_src, tgt: str) -> Match | None:
        """A piece right after a verse caption whose words are all the same verse's (idea 3,
        2026-11-29): «Duceți-vă și spuneți lui Ioan, ce ați văzut și ce ați» | «auzit?» gave
        "“Go and tell John the things which you have seen" + the translator's "heard?"; «…o veți auzi»
        after Neh 4:20's caption "you will hear." The verse's published words that come next, up to their
        break, are its caption (when they come within a few words); otherwise it is shown as nothing
        (the published text already said it)."""
        if self.lock is None or not 0 < len(piece) <= INSIDE_WORDS or self.bible is None:
            return None
        first = text.lstrip(" \"„“«([-–—")[:1]
        if not first.islower():
            return None                                 # a sentence of the speaker's own («Ce ați văzut?»)
        if not any(content(k, self.lang or "ro") for k, *_ in piece):
            return None
        if next_src is None:
            return None
        b = self.bible
        st, at = next_src
        va, vz = self.lock
        hi = int(st.first[min(vz + 2, len(st.first) - 1)])
        keys = [st.keys[q] for q in range(at, hi)]      # the verse's words not captioned yet: never a
        #                                                 repeat of what was («…să nu.» said again)
        own = [k for k, *_ in piece if content(k, st.lang)]
        if not own or any(max((sim(k, x) for x in keys), default=0) < MIN_SIM for k, *_ in piece):
            return None                                 # every word of it, not only the content words
        last = max(at + next(q for q, x in enumerate(keys) if sim(k, x) >= MIN_SIM) for k in own)
        self.next_src = (st, last + 1)
        said = {k for k, *_ in piece if content(k, st.lang)}

        def linked(got: set) -> int:
            return sum(any(b.lexicon.get((a, c) if st.lang == "ro" else (c, a), 0) >= MIN_DICE or sim(a, c) >= MIN_SIM
                           for c in got) for a in said)
        shown = {k for x in self.shown_words for k, *_ in words(x, tgt)}
        caption, on_screen = None, linked(shown)
        if self.done is not None:
            v, t0 = self.done
            ws, _, _ = _target(b.text[tgt][v], tgt)
            lim = min(len(ws), t0 + 2 * len(piece) + 6)
            for end in [q + 1 for q in range(t0, lim) if _BREAK.search(ws[q][-1:])] + ([len(ws)] if lim == len(ws) else []):
                ahead = linked({k for x in ws[t0:end] for k, *_ in words(x, tgt)})
                if end > t0 and ahead * 2 >= len(said) and (on_screen * 2 < len(said) or ahead > on_screen):
                    caption = display(" ".join(ws[t0:end]), tgt)   # the published words that say it
                    if re.search(r"[.!?]\W*$", text.strip()):
                        caption = re.sub(r"[,;:—–]$", ".", caption)
                    self.done = (v, end)
                    self.recent[v] = (max(end, self.recent.get(v, (0, 0))[0]), self.n)
                    break
        if caption is None and on_screen * 2 >= len(said):
            caption = ""                                # already on screen (Neh 4:20's "Wherever you hear")
        if caption is None:
            return None                                 # neither shown nor next: the translator, as before
        self.shown_words = self.shown_words + caption.split()
        self.lock_left = KEEP_LOCK
        return Match(b.name(va, vz), 1.0, len(own), caption, near=True, inside=True)

    @staticmethod
    def _into(text, piece, m: dict, h: int, src: str) -> bool:
        """With no announced reference: the verse begins after "că el" / "care" / "spune": the
        speaker paraphrases it inside a sentence of their own ("multe versete din Biblie spun că
        el ascultă rugăciunea"), so splicing the published text in would garble the sentence."""
        i0 = m["mine"][0][0] - h
        if i0 <= 0:
            return False
        before = text[:piece[i0][1]].rstrip()
        return bool(before) and not _BREAK.search(before[-1:]) and piece[i0 - 1][0] in _INTO[src]

    @staticmethod
    def _judge(st: Stream, w: list[str], h: int, lo: int, pairs, near: bool) -> dict | None:
        """The features of one alignment, if they are enough to call it the verse."""
        stop = _STOP[st.lang]
        while len(pairs) > 1 and w[pairs[-1][0]] in stop and (pairs[-1][0] - pairs[-2][0] > 1 or
                                                               pairs[-1][1] - pairs[-2][1] > 1):
            pairs = pairs[:-1]                              # a stray "nu" two words on: not the verse
        while len(pairs) > 1 and w[pairs[0][0]] in stop and (pairs[1][0] - pairs[0][0] > 1 or
                                                              pairs[1][1] - pairs[0][1] > 1):
            pairs = pairs[1:]
        mine = [(i, j) for i, j, _ in pairs if i >= h]
        if len(mine) < NEAR_OWN:
            return None
        span = max(pairs[-1][0] - pairs[0][0], pairs[-1][1] - pairs[0][1]) + 1
        quality = sum(s for *_, s in pairs) / span
        rare = [st.idf.get(st.keys[lo + j], 0.0) for i, j, _ in pairs if content(w[i], st.lang)]
        own_rare = sum(st.idf.get(st.keys[lo + j], 0.0) for i, j in mine if content(w[i], st.lang))
        if len(mine) / (mine[-1][0] - mine[0][0] + 1) < NEAR_QUALITY:
            return None                                     # the piece's own words: scattered
        if near:
            ok = len(pairs) >= NEAR_WORDS and quality >= NEAR_QUALITY and own_rare >= NEAR_IDF
        else:
            ok = (len(pairs) >= GLOBAL_WORDS and len(mine) >= GLOBAL_OWN and quality >= GLOBAL_QUALITY
                  and sum(rare) >= GLOBAL_IDF)
        if not ok:
            return None
        return {"rank": len(pairs) * quality + (0.5 if near else 0), "st": st, "lo": lo, "mine": mine,
                "pairs": [(i, j) for i, j, _ in pairs],
                "verse": int(st.verse[lo + mine[0][1]]),
                "quality": round(float(quality), 2), "words": len(pairs), "near": near, "idf": round(sum(rare), 1)}

    def _caption(self, text, piece, h, m: dict, src: str, tgt: str, prev_n: int = 0) -> Match | None:
        b, st, lo, mine = self.bible, m["st"], m["lo"], m["mine"]
        i0, i1 = mine[0][0] - h, mine[-1][0] - h               # piece word indexes of the verse part
        p0, p1 = lo + mine[0][1], lo + mine[-1][1]          # stream positions of those words
        # the previous piece was the verse's beginning but went to the translator (Daniel 3:18:
        # "să știi, împărate, că noi vom sluji Dumnezeu." → "we will serve God.", the opposite):
        # caption from there and show it in place of the previous caption
        redo = False
        if prev_n and i0 == 0 and self.done is None:
            prev = [(i, j) for i, j in m.get("pairs", []) if h - prev_n <= i < h]
            if len(prev) >= max(3, PREV_SHARE * prev_n) and lo + prev[0][1] < p0:
                p0, redo = lo + prev[0][1], True
        va, vz = int(st.verse[p0]), int(st.verse[p1])
        vlo, vhi = int(st.first[va]), int(st.first[vz + 1])
        edge = lambda ws, a, z: [next((q for q in range(a, z) if sim(k, st.keys[q]) >= MIN_SIM), None)  # noqa: E731
                                 for k in ws]
        # 1-2 words of the piece left out of the alignment: the verse's own words when found next
        # to it ("prea iubiților" = "Preaiubiților"; the verse word mis-heard) are captioned with it
        lead = [k for k, *_ in piece[:i0]]
        if 0 < i0 < 3:
            if p0 > vlo and sim("".join(lead), st.keys[p0 - 1]) >= MIN_SIM:
                p0, i0 = p0 - 1, 0
            elif p0 > vlo and i0 == 1 and len(lead[0]) >= 5 and lead[0][:5] == st.keys[p0 - 1][:5]:
                p0, i0 = p0 - 1, 0                      # «sloboa în pace» for «slobozește» (Luke 2:29)
            elif None not in (q := edge(lead, max(vlo, p0 - 4), p0)):
                p0, i0 = min(q), 0
        tail = [k for k, *_ in piece[i1 + 1:]]
        if 0 < len(tail) < 3 and None not in (q := edge(tail, p1 + 1, min(vhi, p1 + 5))):
            p1, i1 = max(q), len(piece) - 1
        # the piece stops 1-3 words before the end of the verse: caption to the verse's end, so its last
        # words don't go to the translator alone (Matthew 6:30 "…clothe you, you" | «puțin credincioșilor»
        # → "few faithful ones", 2026-11-08 evening, idea 36); the next piece drops them (take_tail)
        ahead = None
        if i1 == len(piece) - 1 and 0 < vhi - 1 - p1 <= TAIL_WORDS and int(st.verse[vhi - 1]) == int(st.verse[p1]):
            ahead, p1 = (st, p1 + 1, vhi), vhi - 1
        out, done, ends, shown_to, lead_ws, lost = [], self.done, False, [], [], None
        after_text = text[piece[i1][2]:]
        stops = i1 == len(piece) - 1 and bool(re.match(r"\s*[,;:.!?…]", after_text) or not after_text.strip())
        for v in range(va, vz + 1):
            f, n = int(st.first[v]), int(st.first[v + 1] - st.first[v])
            s = p0 - f if v == va else 0
            e = p1 + 1 - f if v == vz else n
            ws, ks, breaks = _target(b.text[tgt][v], tgt)
            cands = links(st.keys[f:f + n], ks, src, b.lexicon)
            marks = anchors(cands)
            t0 = project(s, n, len(ws), breaks, marks)
            t1 = project(e if e < n - 1 else n, n, len(ws), breaks, marks)
            if t0 < len(ws) - 1 and _END.search(ws[t0]) and not any(s <= i < e and j == t0 for i, j, _ in cands):
                t0 += 1                                     # landed on the end of the sentence before
            floor = max([q for q in range(1, t0 + 1) if _END.search(ws[q - 1])], default=0)
            # the speaker starts at a clause of the verse: the caption starts at the published text's sentence
            # near it. Mt 6:32 "For your heavenly Father knows…" (2026-12-13 evening, English → Romanian):
            # its "all these things" is in Cornilescu's first sentence («Fiindcă toate aceste lucruri
            # neamurile le caută.»), which the speaker never read, and was put in
            snap = None
            if v == va and not redo and s > 0 and s in self.bible.clause_starts(st, v):
                # forward only: back, the speaker's words before the caption already say it (James 4:7 "submit to
                # God resist the devil," | «Împotriviți-vă diavolului,», 2026-12-13 morning) and the lead trims them
                near = [q for q in range(t0 + 1, min(len(ws), t0 + 5)) if _END.search(ws[q - 1])]
                q = min(near, key=lambda q: abs(q - t0)) if near else None
                # never past words the speaker said («nu te teme» = "Don’t be afraid.", Isaiah 41:13)
                if q is not None and not any(s <= i < e and t0 <= j < q for i, j, _ in cands):
                    snap = t0 = q
            said = [j for i, j, _ in cands if s <= i < e and floor <= j < t0]
            if said and snap is None:                       # "le este rânduit" → "it is appointed for men"
                t0 = max(min(said), t0 - WIDEN)             # (never forward: that would run ahead)
            for _ in range(2):                              # "it is" before "appointed"
                if t0 > 0 and ks[t0 - 1] and ks[t0 - 1] <= _STOP[tgt] and not _BREAK.search(ws[t0 - 1][-1:]) \
                        and not (done is not None and done[0] == v and t0 <= done[1]):
                    t0 -= 1
            ends = t1 >= len(ws)
            # the speaker stopped at a break but the caption runs 1-2 words past the published text's
            # break: "who holds it fast; who keeps" (Isa 56:2), "do what is right, for my" (Isa 56:1,
            # 2026-11-15): end at the break
            if not ends and v == vz and ahead is None and stops:
                cut = next((q for q in (t1 - 1, t1 - 2) if t0 < q < t1 and _BREAK.search(ws[q - 1][-1:])), None)
                if cut is not None:
                    t1 = cut
            for _ in range(2):                              # never end on "… In the"
                if not ends and t1 - 1 > t0 and ks[t1 - 1] and ks[t1 - 1] <= _LEAD[tgt] \
                        and not _BREAK.search(ws[t1 - 1][-1:]):
                    t1 -= 1
            # never end on a little word with its clause's end a few words on: «îți dau stăpânire peste»
            # (Gen 41:41), "and the government will be" (Is 9:6, 2026-12-06 evening): to the clause's end.
            # Only where the speaker's own clause ends: mid-clause, what was run ahead of is said next and
            # was translated again ("My soul will be joyful in my God," | "full of joy in my God.")
            if not ends and v == vz and len(piece) - 1 - i1 < 3 and re.search(r"[,;:.!?…]\W*$", text) and t1 > t0 and ks[t1 - 1] and ks[t1 - 1] <= _STOP[tgt] \
                    and not _BREAK.search(ws[t1 - 1][-1:]):
                k = next((q + 1 for q in range(t1, min(t1 + RUN_ON, len(ws)))
                          if _BREAK.search(ws[q].rstrip("”’\"»")[-1:])), None)
                if k is None and len(ws) - t1 <= RUN_ON:
                    k = len(ws)
                if k is not None:
                    t1, ends = k, k >= len(ws)
            # never end just before the verse's negation (Ez 22:28 "saying, ‘The Lord God says,’ when the
            # Lord has" | «și Domnul nu vorbește», 2026-11-29: the opposite on screen): when the speaker's
            # last words say «nu» and a not / no / never comes within 3 words, show to its clause's end
            if v == vz and not ends and piece and \
                    _NEG_SAID[src].search(fold_diacritics(text[piece[max(0, len(piece) - 4)][1]:].lower())):
                k = next((q for q in range(t1, min(t1 + 3, len(ws))) if ks[q] and ks[q] & _NEG_TGT[tgt]), None)
                if k is not None:
                    t1 = next((q + 1 for q in range(k, min(k + 5, len(ws))) if _BREAK.search(ws[q][-1:])),
                              min(k + 2, len(ws)))
                    ends = t1 >= len(ws)
            # the speaker said words whose published partners come after the caption's end, in the same
            # sentence: the two texts order the clause differently (1 Cor 10:5 «totuși cei mai mulți dintre ei
            # n-au fost plăcuți lui Dumnezeu» → "However with most of them," and "God was not well pleased"
            # left out, twice on 2026-12-13 evening: the sermon's point lost). The caption runs on to them.
            if v == vz and not ends and t1 > t0 and not _END.search(ws[t1 - 1]):
                sent_end = next((q for q in range(t1, len(ws)) if _END.search(ws[q])), len(ws) - 1)
                by_src: dict = {}
                # not a word the verse says again later, unsaid yet ("Draw near to God, and he will draw near
                # to you": "near" ran the caption on to the second clause, then said again, 2026-12-13 morning)
                later = {st.keys[f + q] for q in range(e, n)}
                for i, j, _ in cands:
                    if s <= i < e and st.keys[f + i] not in later:
                        by_src.setdefault(i, []).append(j)
                past = [max(js) for js in by_src.values() if min(js) >= t1 and max(js) <= min(sent_end, t1 + RUN_PAST)]
                # the speaker's «nu» in the verse and none in the caption: the verse's own not / no / never
                # in the same sentence (18:49:23, «…nu au fost plăcuți lui» | «Dumnezeu»: the lexicon links
                # neither «plăcuți» nor «nu» to "pleased" / "not")
                said_neg = any(st.keys[f + i] in _NEG_TGT[src] for i in range(s, min(e, n)))
                if said_neg and not any(ks[q] & _NEG_TGT[tgt] for q in range(t0, t1)):
                    past += [q for q in range(t1, min(sent_end, t1 + RUN_PAST) + 1) if ks[q] & _NEG_TGT[tgt]][:1]
                if past:
                    k = max(past)
                    t1 = next((q + 1 for q in range(k, min(k + 5, len(ws))) if _BREAK.search(ws[q].rstrip("”’\"»")[-1:])),
                              k + 1)
                    ends = t1 >= len(ws)
            if done is not None and done[0] == v:
                t0 = done[1] if t0 - done[1] <= 2 else t0  # go on where the last caption stopped
            seen = self.recent.get(v)
            if seen and self.n - seen[1] <= RECENT_PIECES and t0 < seen[0]:
                t0 = seen[0]                            # already on screen (Ps 121:3 "to be moved. He who
                #                                         keeps you" again 36 s later, 2026-11-08 evening)
            # a caption that starts mid-sentence with 1-2 words before a break: "out, “If anyone is
            # thirsty" (John 7:37, «cried out» not said): start after the break
            if v == va and t0 > 0 and not _END.search(ws[t0 - 1]):
                lead_cut = next((q for q in (t0 + 1, t0 + 2) if q < t1 - 2 and _BREAK.search(ws[q - 1][-1:])), None)
                if lead_cut is not None and not any(s <= i < e and t0 <= j < lead_cut for i, j, _ in cands):
                    t0 = lead_cut
            # 1-2 words after the verse's (or its sentence's) start: from there ("Restore to" | "me the joy of
            # your salvation", Ps 51:12, 2026-12-06 evening), when nothing of the verse was shown yet
            if v == va and not redo and t0 in (1, 2) and ws[t0][:1].islower() and not (done and done[0] == v) \
                    and not (seen and self.n - seen[1] <= RECENT_PIECES):
                t0 = 0
            if t1 > t0:
                if v == va and not redo and ws[t0][:1].islower():
                    # the caption starts mid-sentence: its sentence's first published words, which the
                    # pipeline puts back in place of the speaker's leftover words for them (idea 3)
                    fl = max([q for q in range(1, t0 + 1) if _END.search(ws[q - 1])], default=0)
                    fl = max([q for q in range(fl, t0) if ws[q][:1] in "“‘\"«"], default=fl)
                    lead_ws = ws[fl:t0] if 0 < t0 - fl <= 12 else []
                out.append(" ".join(ws[t0:t1]))
                done = (v, t1)
                shown_to.append((v, t1))
            elif v == vz and vz > va and e > s:
                lost = v                                    # the next verse's first words said, none captioned
        # «…nu l-au primit.» | «Dar tuturor acelora care l-au primit…» (John 1:11-12, 2026-12-13 evening):
        # «Dar tuturor acelora» counted as verse 12 but captioned as nothing, so "But as many as" was lost.
        # Those words go back to the translator with the rest of the piece, and the match ends a verse before.
        back = None
        if lost is not None:
            q = next((q for q, (i, j) in enumerate(mine) if int(st.verse[lo + j]) == lost), None)
            if q is not None and (mine[q][0] - h > i0 or redo and mine[q][0] - h == i0):
                back = mine[q][0] - h
                vz = lost - 1
        self.lock, self.lock_left = (va, vz), KEEP_LOCK
        caption = display(" ".join(out), tgt)
        n_words = len(caption.split())
        whole = i0 == 0 and i1 == len(piece) - 1 and m["near"]   # all of the piece is the verse
        if n_words < 1 or n_words < 3 and not ends and not whole:
            return None                                     # "Your", "men": wait for more of the verse
        self.done = done
        self.next_src = (st, p1 + 1)
        self.pending_tail = ahead
        self.last_span = (va, vz)
        self.shown_words = (" ".join(lead_ws) + " " + caption).split()   # this caption only: an earlier
        #                                                 verse's "overcome" made «și i-ați biruit» (1 John 4:4) nothing
        for v, t1 in shown_to:
            self.recent[v] = (max(t1, self.recent.get(v, (0, 0))[0]), self.n)
        before = text[:piece[i0][1]].strip(" ,;:-–—") if i0 else ""
        after = text[piece[i1][2]:].strip(" ,;:.-–—") if i1 < len(piece) - 1 else ""
        if 0 < len(tail) < 3 and after and None not in edge(tail, vlo, vhi):
            after = ""                                      # a verse word said in another order
        if 0 < len(tail) < 3 and after and not ends:
            after = ""                                      # "am spus" for "am scăpat", "Pl[enuel]": the
            #                                                 next words of the verse, mis-heard or cut
        if 0 < i0 < 3 and before and None not in edge(lead, vlo, vhi):
            before = ""
        if back is not None:
            after = text[piece[back][1]:].strip(" ,;:-–—")
            self.next_src, self.pending_tail = (st, int(st.first[lost])), None
        return Match(b.name(va, vz), m["quality"], m["words"], caption, "" if redo else before, after,
                     m["near"], replace_prev=redo, lead=display(" ".join(lead_ws), tgt) if lead_ws else "")
