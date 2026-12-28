"""Names that stay names: today's people and places (Settings → Names & words) and the
glossary's own names, kept exactly as written by the translator, and the English
recogniser's phonetic spellings mapped back to them before translating
(Dragosh / Ragosh → Dragoș, Souchava → Suceava, Vicovisus → Vicovu de Sus).

The match is conservative: a capitalised word (or 2-3 words run together), close in sound
to a listed name; anything uncertain is left as the recogniser wrote it."""
from __future__ import annotations

import difflib
import functools
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from textnorm import fix_cedilla, fold_diacritics   # noqa: E402

_WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")


def fold(text: str) -> str:
    return fold_diacritics(fix_cedilla(text).lower())


@functools.lru_cache(maxsize=4096)
def skeleton(text: str) -> str:
    """How a name sounds, in plain letters, the same for 'Dragoș' and 'Dragosh', 'Suceava' and
    'Souchava', 'Paraschiva' and 'Paraskiva'."""
    w = fix_cedilla(text).lower()
    w = w.replace("ș", "sh").replace("ț", "ts")
    w = fold_diacritics(w).replace(" ", "").replace("-", "")
    w = re.sub(r"[^a-z]", "", w)
    w = w.replace("ph", "f").replace("ck", "k").replace("ou", "u").replace("w", "v").replace("y", "i")
    w = w.replace("che", "ke").replace("chi", "ki").replace("ghe", "ge").replace("ghi", "gi")
    w = re.sub(r"c(?=[ei])", "ch", w)                     # Romanian ce/ci: Suceava → suchava
    w = re.sub(r"(?<!c)ch(?![eiaou])", "k", w)            # sch: Paraschiva → paraskiva
    w = re.sub(r"(?<=ch)e(?=[aou])", "", w)               # cea → cha
    w = re.sub(r"c(?!h)", "k", w)
    return w


def _close(heard: str, name: str) -> bool:
    a, b = skeleton(heard), skeleton(name)
    if not a or not b or a == b:
        return a == b and bool(a)
    r = difflib.SequenceMatcher(None, a, b).ratio()
    if len(b) <= 4:                                       # short names: nearly the same and same start
        return r >= 0.85 and a[0] == b[0]
    return r >= 0.9 or (r >= 0.75 and a[0] == b[0] and a[-1] == b[-1])


def _sounds_ratio(heard: str, name: str) -> float:
    return difflib.SequenceMatcher(None, skeleton(heard), skeleton(name)).ratio()


def candidates(names: list[str]) -> list[str]:
    """Full names, and each word of a person's name ('Dragoș Puha' → 'Dragoș', 'Puha');
    a place with a small word in it ('Vicovu de Sus') only as a whole."""
    out = []
    for n in names:
        out.append(n)
        words = n.split()
        if len(words) > 1 and all(w[:1].isupper() for w in words):
            out += [w for w in words if len(w) >= 3 and fold(w) not in RO_CUES]
    return list(dict.fromkeys(out))


def map_back(text: str, names: list[str], known: set[str] = frozenset()) -> str:
    """Replace the English recogniser's spellings of today's names with the listed form.
    `known` holds folded dictionary words: a heard word in it is a real word, not a misheard
    name ('Bethany' is not 'Botoșani', 'Sceva' is not 'Suceava'), and is only kept as is."""
    if not names or not text:
        return text
    cands = candidates(names)
    exact = {fold(c) for c in cands}
    words = list(_WORD_RE.finditer(text))
    out, last, i = [], 0, 0
    while i < len(words):
        best = None
        if words[i].group(0)[:1].isupper():
            for n in (3, 2, 1):
                win = words[i:i + n]
                if len(win) < n or (n > 1 and not all(w.group(0)[:1].isupper() for w in win)):
                    continue
                heard = " ".join(w.group(0) for w in win)
                if fold(heard) in exact:
                    best = (n, None)                     # already right: leave it
                    break
                # a dictionary word ('Bethany', 'Sceva', 'Christian') only when short and sounding
                # nearly the same as the name: 'Pua' (a Bible name too) is still Puha, 'Such Ava'
                # still Suceava
                # a possessive is the word too: "Christ's" became "Christmas" (Operation Christmas Child),
                # and NLLB wrote «Sângele Crăciunului» (bench 2026-11-29)
                strict = all(re.sub(r"['’]s$", "", fold(w.group(0))) in known for w in win)
                if strict and any(len(w.group(0)) > 4 for w in win):
                    continue                            # 'Christian' is a word, not Cristian
                hit = next((c for c in cands if len(skeleton(heard)) >= 3 and _close(heard, c)
                            and not (strict and _sounds_ratio(heard, c) < 0.85)), None)
                if hit:
                    best = (n, hit)
                    break
        if best and best[1]:
            n, hit = best
            out.append(text[last:words[i].start()] + hit)
            last = words[i + n - 1].end()
            i += n
        else:
            i += best[0] if best else 1
    return "".join(out) + text[last:]


def mentioned(text: str, names: list[str]) -> list[str]:
    """The listed names any of whose own words (capitalised, 3+ letters, not "Fratele", "Sora",
    "Familia") occur in the text. "fratele" alone used to bring in every saved "Fratele …"
    name, and Gemma answered with "Fratele Emanuel și Dumnezeu" in Romanian (2026-10-25)."""
    seen = set(fold(w) for w in _WORD_RE.findall(text))
    folded = fold(" ".join(_WORD_RE.findall(text)))
    out = []
    for n in names:
        words = n.split()
        if any(w[:1].islower() for w in words):        # a place with a small word: only as a whole,
            if re.search(r"\b" + re.escape(fold(" ".join(_WORD_RE.findall(n)))) + r"\b", folded):
                out.append(n)                          # «sus» is not «Vicovu de Sus» (2026-10-26)
        elif any(len(w) >= 3 and w[:1].isupper() and fold(w) not in RO_CUES and fold(w) in seen for w in words):
            out.append(n)
    return out


# --- the Romanian recogniser's near-misses (idea 2) ---------------------------------------

def ro_names(gloss) -> list[str]:
    """Today's and the saved names as Romanian speech has them: the capitalised Romanian side
    of the session and user rows ('Dragoș Puha', 'Petru' even where it reads 'Peter' in
    English) and the glossary's kept names. Boosted in the Romanian recogniser and repaired
    before translating."""
    rows = list(getattr(gloss, "session", None) or []) + list(getattr(gloss, "user", None) or [])
    out = [r["ro"].strip() for r in rows if r.get("ro", "").strip()[:1].isupper()]
    extra = list(getattr(gloss, "extra_names", None) or [])     # Settings → Names & words
    return list(dict.fromkeys(out + extra + list(getattr(gloss, "names", None) or [])))


# a word after one of these is a person's name more often than not ("familia Pha", "fratele Drago")
RO_CUES = {"frate", "fratele", "fratelui", "fratilor", "sora", "sorei", "sura", "surorii", "familia",
           "familiei", "familie", "familiile", "tata", "tatal", "tatei", "mama", "mamei", "fiul", "fiica",
           "pastor", "pastorul", "pastorului", "fiule", "fiului", "fiicei", "tată", "tatăl"}
# a word after these is a man's / a woman's name: on 2026-11-08 «fratele <man>» and «sora <woman>»
# were each repaired into a saved name of the other sex
_MALE_CUES = {"frate", "fratele", "fratelui", "pastor", "pastorul", "pastorului", "fiul", "tata", "tatal"}
_FEMALE_CUES = {"sora", "sorei", "sura", "surorii", "mama", "mamei", "fiica", "fiicei"}
_MALE_IN_A = {"luca", "toma", "zaharia", "mircea", "horia", "mihnea", "sava", "ilia", "iona", "iosua",
              "ezra", "noe", "costea", "nichita", "matia", "ieremia", "isaia", "ilarie"}
_FEMALE_NOT_A = {"carmen", "beatrice", "alice", "ruth", "rut", "ester", "miriam", "noemi", "ingrid",
                 "rahel", "rachel", "agnes", "iris", "elisabet", "lidia", "dorcas"}
_ROMANIAN_ENDINGS = ("ului", "lor", "ul", "ei", "ii", "le", "a", "e", "i")


def _female(name: str) -> bool:
    f = fold(name)
    return f in _FEMALE_NOT_A or (f.endswith("a") and f not in _MALE_IN_A)


def _first_names(names: list[str], given: set[str]) -> set[str]:
    """Folded words that are a person's first name: the first word of a listed person's name
    ('Dragoș Puha' → dragoș), or a single listed word that the proper-names list knows
    (Cristina). A surname ending in -a (Puha, Popa) is not a woman's name."""
    out = set()
    for n in names:
        words = [w for w in n.split() if fold(w) not in RO_CUES]
        if len(words) > 1 and all(w[:1].isupper() for w in words):
            out.add(fold(words[0]))
        elif len(words) == 1 and fold(words[0]) in given:
            out.add(fold(words[0]))
    return out


def _is_known(f: str, known: set[str]) -> bool:
    """A dictionary word, or a case form of one: «creștină» (creștin + ă) was repaired into the
    saved name Cristina on 2026-11-08 ("Cristina's literature")."""
    if f in known:
        return True
    return any(f.endswith(e) and len(f) - len(e) >= 4 and f[:-len(e)] in known for e in _ROMANIAN_ENDINGS)
# endings of a name's case forms: 'Paraschivei', 'Dragoșului' are the name, not a near-miss
_RO_ENDINGS = ("ului", "ul", "ei", "ii", "i", "a", "u", "e")


@functools.lru_cache(maxsize=4096)
def ro_key(text: str) -> str:
    """How a Romanian word sounds, voicing ignored: 'Buha' and 'Puha', 'Drago' and 'Dragoș',
    'Parascheva' and 'Paraschiva' come out close."""
    w = fold(text)
    w = re.sub(r"[^a-z]", "", w)
    w = w.replace("sch", "sk").replace("chi", "ki").replace("che", "ke").replace("ghi", "gi").replace("ghe", "ge")
    w = w.replace("q", "k").replace("w", "v").replace("y", "i").replace("x", "ks")
    return w.translate(str.maketrans("bdgvzc", "ptkfsk"))


def _ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def _variant(heard: str, name: str) -> bool:
    """Another real name or a case form, never a near-miss: Claudia/Claudiu, Daniel/Daniela,
    Paraschiv/Paraschiva, Paraschivei."""
    h, n = fold(heard), fold(name)
    if len(h) >= 4 and len(n) >= 4 and h[:-1] == n[:-1] and h[-1] in "aeiou" and n[-1] in "aeiou":
        return True
    if min(len(h), len(n)) >= 4 and (h == n + "a" or n == h + "a"):   # Ioan/Ioana (2026-11-08)
        return True
    if abs(len(h) - len(n)) >= 2 and (h.startswith(n) or n.startswith(h)):
        return True                                     # Mariana/Maria, Cristi/Cristian
    stem = n[:-1] if n[-1] in "aeiou" else n
    return len(h) > len(n) - 1 and h.startswith(stem) and h[len(stem):] in _RO_ENDINGS


# a word right after these is a verb, never a name: 'nu înșeală', 'o să ne înșeală' (2026-10-25)
_RO_VERB_LEFT = {"nu", "ne", "te", "se", "ma", "va", "il", "ii", "isi", "le", "sa"}


# a lower-case word with no cue is a name only when it sounds nearly the same ('parascheva' →
# Paraschiva, 0.89): on 2026-10-25 the looser same-first-and-last-letter match turned «înșeală»
# into Ionela (0.77), «bambu» into Barbu and «tros» into Dragoș (0.80)
LOOSE_MIN = 0.85


def _ro_match(heard: str, name: str, cued: bool) -> bool:
    a, b = ro_key(heard), ro_key(name)
    if len(a) < 2 or not b or _variant(heard, name):
        return False
    if a == b:
        return True
    if abs(len(a) - len(b)) > 2:
        return False
    r = _ratio(a, b)
    if r >= 0.7 and cued and a[0] == b[0] and abs(len(a) - len(b)) <= 1:              # 'familia Puia', 'Dragoș Puma'
        return True
    if len(b) <= 4:                                     # short names only with a cue or a capital
        return r >= 0.85 and a[0] == b[0] and cued
    return r >= 0.9 or (r >= 0.75 and a[0] == b[0] and a[-1] == b[-1])


def nxt_name(nxt: str, exact: dict) -> bool:
    """The word after is a saved name: this one is a first name («Ion Dragos Pop»)."""
    return nxt in exact


# a first name that is a Bible person or a title of Christ said alone in sermons: with a church member's
# full name in the boost, «Emanuel, Dumnezeu este cu noi» came out as that member (2026-12-27 evening)
_ALONE_IN_SERMONS = {"emanuel", "emmanuel", "emanuil", "isaia", "ilie", "daniel", "david"}


def boosted(names: list[str], today: list[str]) -> list[str]:
    """The names the Romanian recogniser is given: not the full name of a saved person called like one of
    those, unless announced for today."""
    now = {fold(n) for n in today}
    return [n for n in names if " " not in n.strip() or fold(n) in now or fold(n.split()[0]) not in _ALONE_IN_SERMONS]


def repair_ro(text: str, names: list[str], known: set[str] = frozenset(),
              given: set[str] = frozenset(), alt: str = "",
              cap_cued=frozenset()) -> tuple[str, list[tuple[str, str]]]:
    """Map the Romanian recogniser's near-misses of today's names back to the name, before
    translating: 'familia Pha' → 'familia Puha', 'Drago' → 'Dragoș', 'Parascheva' → 'Paraschiva',
    'paraschiva' → 'Paraschiva'. `known` holds folded dictionary words, which are left alone
    unless short (4 letters or fewer) and capitalised inside a sentence right after a cue
    ('familia Pua', 'Dragoș Puva'): «Tată, Fiule și Duhul Sfânt» stays the Trinity (2026-11-08).
    `given` holds folded first names (the proper-names list): a heard first name is another
    person, only respelled (Vadim → Vadym), never turned into a different name (Ioan → Ioana),
    and a name after «fratele» / «sora» keeps its sex. `alt`: what the multilingual recogniser heard: a
    word both heard is what was said (74 of 186 repairs in the logs to 2026-12-27: «Florida», «Regal», «Ana»,
    nearly all wrong), only respelled. `cap_cued`: names (a Bible passage's or story's) that are repaired still,
    and for which a capitalised word inside a sentence that is no Romanian word is cue enough («Și Aan s-a luat» →
    Acan, Joshua 7, 2026-12-13 evening). Returns (text, [(heard, name)])."""
    if not names or not text:
        return text, []
    single = [c for c in candidates(names) if " " not in c and (c in names or fold(c) not in known)]
    exact = {fold(c): c for c in single}
    glued = {fold(a) + fold(b): f"{a} {b}" for a in single for b in single if a != b}
    firsts = _first_names(names, given)
    both = {fold(w) for w in _WORD_RE.findall(alt)}
    words = list(_WORD_RE.finditer(text))
    out, fixes, last = [], [], 0
    for i, m in enumerate(words):
        w = m.group(0)
        f = fold(w)
        if len(f) < 2 or f in RO_CUES:
            continue
        hit = None
        if f in glued and f not in known:
            hit = glued[f]                              # 'Sorincoban' → Sorin Coban
        elif f in exact:
            if exact[f] != w and w.islower() and f not in known:
                hit = exact[f]                          # 'sură paraschiva' → Paraschiva
        else:
            before = text[words[i - 1].end():m.start()] if i else ""
            prev = fold(words[i - 1].group(0)) if i else ""
            nxt = fold(words[i + 1].group(0)) if i + 1 < len(words) else ""
            gap_ok = i and not re.search(r"[.!?;:]", before)
            mid_cap = w[:1].isupper() and gap_ok
            cued = bool(gap_ok and (prev in RO_CUES or prev in exact)) or nxt in exact
            is_known = _is_known(f, known)
            if is_known and not (cued and mid_cap and len(f) <= 4):
                continue                                # 'Fiule', 'creștină' are words
            loose = w.islower() and not cued
            if loose and prev in _RO_VERB_LEFT:
                continue                                # 'nu înșeală' is a verb, not 'nu Ionela'
            sex = None
            if gap_ok and prev in _MALE_CUES:
                sex = "m"
            elif gap_ok and prev in _FEMALE_CUES:
                sex = "f"
            ok = [c for c in single if _ro_match(w, c, cued and (mid_cap or not is_known)
                                                 or c in cap_cued and mid_cap and not is_known)
                  and not (loose and _ratio(ro_key(w), ro_key(c)) < LOOSE_MIN)
                  and not (f in given and ro_key(w) != ro_key(c))
                  and not (sex and fold(c) in firsts and _female(c) != (sex == "f"))]
            if gap_ok and prev in given and words[i - 1].group(0)[:1].isupper() and not nxt_name(nxt, exact):     # a surname is never a first name / nickname
                ok = [c for c in ok if fold(c) not in firsts]
            if f in both:
                ok = [c for c in ok if c in cap_cued or ro_key(w) == ro_key(c) or w[:1].isupper() and _ratio(ro_key(w), ro_key(c)) >= 0.9]
            if ok:
                hit = max(ok, key=lambda c: _ratio(ro_key(w), ro_key(c)))
        if hit:
            out.append(text[last:m.start()] + hit)
            last = m.end()
            fixes.append((w, hit))
    return "".join(out) + text[last:], fixes


_CHRIST_NEAR = re.compile(r"\b(?:Hristos|Dumnezeu\s+(?:este\s+)?cu\s+noi|tălm[ăa]c\w*|t[ăa]lmăcit|fecioar\w*)\b", re.I)


def bible_names(text: str, alt: str, prev: str, book: str, names: list[str]) -> tuple[str, list[tuple[str, str]]]:
    """Two names a sermon says that the recogniser turned into someone else (2026-12-24 to 27): a saved
    surname put after «Emanuel» where He is Christ («Emanuel <surname> este cu noi» for «Emanuel, Dumnezeu este
    cu noi»), and «Isaac» for the prophet of the book being read («îl trimite pe Isaac» to Ahaz, Isaiah 7)."""
    fixes = []
    surnames = {fold(n.split()[-1]) for n in names if len(n.split()) > 1 and fold(n.split()[0]).startswith(("emanu", "emmanu"))}
    heard = {fold(w) for w in _WORD_RE.findall(alt)}
    m = re.search(r"\b(Emm?anuel)\s+([^\W\d_]+)", text)
    if m and fold(m.group(2)) in surnames and fold(m.group(2)) not in heard and _CHRIST_NEAR.search(f"{text} {alt}"):
        rest = text[m.end():].lstrip(" ,")
        god = "Dumnezeu " if re.match(r"(?:este|e)\s+cu\s+noi\b", rest) else ""
        fixes.append((m.group(0), f"{m.group(1)}, {god}".strip(" ,")))
        text = f"{text[:m.end(1)]}, {god}{rest}".rstrip(" ,")
    if fold(book) == "isaia" and "isaac" not in heard and re.search(r"\bIsaac\b", text) \
            and not re.search(r"\b(?:Avraam|Rebeca|Iacov|Sara|Ismael|Esau)\w*\b", f"{prev} {text}"):
        text = re.sub(r"\bIsaac\b", "Isaia", text)
        fixes.append(("Isaac", "Isaia"))
    return text, fixes
