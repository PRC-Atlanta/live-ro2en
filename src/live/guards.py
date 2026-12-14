"""Numbers and negations guard (translation idea 5).

The translator garbles number *words* in both directions ("cei paisprezece copii" -> "fifteen
children", "October fifteenth" -> "cincizeci de octombrie") and now and then invents or drops a
"not" ("între cele două ne mișcăm" -> "we do not move between the two"). These are the errors
that change a fact on screen, and both are cheap to check:

  numbers(text, lang)      the values (>= 2) said in a phrase, number words and digits alike
  to_digits(text, lang)    number words rewritten as digits (English before EN->RO, and the
                           source of a retry), so the translator copies them instead
  negated(text, lang)      whether a phrase says "not" (tag questions like "nu-i așa?" ignored)
  check(tr, src, out, ...) compare source and translation; on a mismatch translate again
                           (without context, then with a note naming the problem, then with
                           the fallback translator) and keep the first version that matches;
                           returns the fields for the log
  unglue(text)             "4567.000" (the recogniser's "patru, cinci, șase, șapte mii") -> "4.000-7.000"
  longer_numbers(ro, alt)  "doi" -> "12" when the other recogniser heard 12 (doisprezece ⊃ doi)
  odd_figures(text)        figures no speaker says ("1.271701 milion", 271.700.000.000)
  hide_odd(src, out)       such figures in a translation replaced by "[amount unclear]"
  notes(text, lang)        warnings for the translator before it starts: a bare "mai" (more,
                           again), "nu-i așa că …?" (a question, not a negation)

2026-10-25: four reversed meanings reached the screen because the retry repeated the first
answer ("Ne-ai mai dat o zi" -> "You have not given us", "ne mai trebuie fonduri" -> "we don't
need any more funds"), and two false alarms cost 9-10 s ("a doua oară" = 2 against "a second
time"; "nemântuite" with no "nu" against "not saved").
"""
from __future__ import annotations

import re
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from textnorm import fix_cedilla, fold_diacritics   # noqa: E402

# --- number words ----------------------------------------------------------------------------
# kind: "unit" 0-9, "teen" 10-19, "ten" 20-90, "scale" 100/1000/10**6
_EN = {w: (i, "unit") for i, w in enumerate("zero one two three four five six seven eight nine".split())}
_EN.update({w: (10 + i, "teen") for i, w in enumerate(
    "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())})
_EN.update({w: (20 + 10 * i, "ten") for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split())})
_EN.update({"hundred": (100, "scale"), "thousand": (1000, "scale"), "million": (10 ** 6, "scale")})
_EN_ORD = {w: (i + 1, "unit") for i, w in enumerate(
    "first second third fourth fifth sixth seventh eighth ninth".split())}
_EN_ORD.update({w: (10 + i, "teen") for i, w in enumerate(
    "tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth "
    "nineteenth".split())})
_EN_ORD.update({w: (20 + 10 * i, "ten") for i, w in enumerate(
    "twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth".split())})
_EN_ORD.update({"hundredth": (100, "scale"), "thousandth": (1000, "scale")})

_RO = {"zero": (0, "unit"), "unu": (1, "unit"), "una": (1, "unit"), "doi": (2, "unit"),
       "două": (2, "unit"), "trei": (3, "unit"), "patru": (4, "unit"), "cinci": (5, "unit"),
       "șase": (6, "unit"), "șapte": (7, "unit"), "opt": (8, "unit"), "nouă": (9, "unit"),
       "zece": (10, "teen"), "sută": (100, "scale"), "sute": (100, "scale"),
       "mie": (1000, "scale"), "mii": (1000, "scale"), "milion": (10 ** 6, "scale"),
       "milioane": (10 ** 6, "scale")}
for _n, _forms in {11: "unsprezece unșpe", 12: "doisprezece douăsprezece doișpe douășpe",
                   13: "treisprezece treișpe", 14: "paisprezece patrusprezece paișpe",
                   15: "cincisprezece cinsprezece cinșpe", 16: "șaisprezece șasesprezece șaișpe",
                   17: "șaptesprezece șapteșpe", 18: "optsprezece optișpe optșpe",
                   19: "nouăsprezece nouășpe"}.items():
    _RO.update({f: (_n, "teen") for f in _forms.split()})
for _n, _forms in {20: "douăzeci", 30: "treizeci", 40: "patruzeci", 50: "cincizeci",
                   60: "șaizeci șasezeci", 70: "șaptezeci", 80: "optzeci", 90: "nouăzeci"}.items():
    _RO.update({f: (_n, "ten") for f in _forms.split()})
# recognised text sometimes lacks diacritics; "noua" stays out ("the new", not nine)
_RO.update({fold_diacritics(k): v for k, v in list(_RO.items()) if fold_diacritics(k) not in _RO
            and fold_diacritics(k) != "noua"})
# Romanian ordinals: "al paisprezecelea" / "a paisprezecea"; 2-10 feminine forms are irregular
_RO_ORD_FEM = {"doua": 2, "treia": 3, "patra": 4, "cincea": 5, "șasea": 6, "șaptea": 7, "opta": 8,
               "noua": 9, "zecea": 10}

_MONTHS = set("january february march april june july august september october november "
              "december".split())                     # "May" only capitalised (see _month)
_BOTH = {"en": {"both"}, "ro": {"amândoi", "amândouă", "ambii", "ambele", "amandoi", "amandoua"}}
_TOK = re.compile(r"\d+(?:[.,:]\d+)*|[^\W\d_]+(?:'[^\W\d_]+)?|[^\w\s]")
_ROFUNC = set("că ce și să de la ne ni nu a ai au am este e sunt era îi îl le lor pe în cu din "
              "pentru prin dar iar sau".split())


def _toks(text: str) -> list[tuple[str, int, int]]:
    return [(m.group(0), m.start(), m.end()) for m in _TOK.finditer(fix_cedilla(text))]


def _ro_ordinal(w: str, prev: str) -> tuple[int, str] | None:
    if w.endswith("lea") and prev == "al":
        stem = w[:-3]
        for s in (stem, stem[:-1] if stem.endswith("u") else stem):   # optulea -> opt
            if s in _RO:
                return _RO[s]
    if prev == "a":
        if w in _RO_ORD_FEM:
            n = _RO_ORD_FEM[w]
            return (n, "teen" if n == 10 else "unit")
        if w.endswith("zecea"):                        # a paisprezecea, a douăzecea
            for s in (w[:-1], w[:-2] + "i"):
                if s in _RO and _RO[s][1] in ("teen", "ten"):
                    return _RO[s]
    return None


def _word(toks, i, lang) -> tuple[int, str, bool] | None:
    """(value, kind, is_ordinal) of token i, or None; the context decides the ambiguous ones."""
    raw = toks[i][0]
    w = raw.lower()
    prev = toks[i - 1][0].lower() if i else ""
    nxt = toks[i + 1][0].lower() if i + 1 < len(toks) else ""
    if w[0].isdigit():
        return 0, "digit", False                        # digits are read in _runs
    if lang == "en":
        if w in _EN:
            return (*_EN[w], False)
        if w in _EN_ORD:
            if w == "second" and (prev not in ("the", "-") or nxt in ("time", "one")) and not _month(toks, i - 1):
                return None                             # "wait a second", "(for) the second time"
            return (*_EN_ORD[w], True)
        if w in ("a", "an") and nxt in ("hundred", "thousand", "million"):
            return 1, "unit", False
        if w == "dozen":
            return 12, "teen", False
        return None
    if w in ("o", "un") and nxt in ("sută", "suta", "mie", "milion") and prev != "-":
        return 1, "unit", False                         # not "spune-o mie": "say it to me"
    ordn = _ro_ordinal(w, prev)
    if ordn:
        if nxt in ("oară", "oara", "m", "l", "i", "ne", "te", "v", "s") and ordn[0] < 11:
            return None                                 # "a doua oară" / "a doua m-a întrebat": "again"
        return (*ordn, True)
    if w == "nouă" and (not nxt or not nxt[0].isalpha() or nxt in _ROFUNC or prev in ("ne", "-")):
        return None                                     # "ne-a spus nouă că": "to us", not nine
    if w == "nouă" and prev in ("o", "una", "cea", "această", "aceasta", "acea", "mai", "foarte", "noua"):
        return None                                     # "o nouă viață": a new life, not nine
    if w in _RO:
        return (*_RO[w], False)
    return None


# "twenty thirty years ago", "fifteen twenty people": a range of counts, not a year
_EN_COUNTED = set("""years months weeks days hours minutes seconds times people men women children
kids families brothers sisters members pastors churches dollars miles pages chapters verses""".split())


def _a_range(toks, i: int, k: int, first: int, second: int) -> bool:
    """"twenty thirty years ago", "fifteen twenty people": two counts, the second the larger,
    before a counted noun. Not "in nineteen eighty times were hard" (a year after "in")."""
    nxt = toks[k + 1][0].lower() if k + 1 < len(toks) else ""
    prev = toks[i - 1][0].lower() if i else ""
    if nxt not in _EN_COUNTED or second <= first:
        return False
    # "in nineteen eighty", "since twenty ten": a year can only start 18, 19 or 20
    return not (first in (18, 19, 20) and prev in ("in", "since", "from", "by", "until"))


def _month(toks, i) -> bool:
    if i < 0:
        return False
    w = toks[i][0]
    return w.lower() in _MONTHS or w == "May"


def _runs(text: str, lang: str) -> list[dict]:
    """Number runs in reading order: {start, end, value, ordinal, year, after_month, words}."""
    toks, runs, i = _toks(text), [], 0
    while i < len(toks):
        first = _word(toks, i, lang)
        if first is None or (first[1] == "scale" and first[0] != 1):
            i += 1                                      # "sute de oameni": hundreds, not a number
            continue
        v, kind, ordinal = first
        total, cur, year, j = 0, v, False, i + 1
        if kind == "digit":
            # 2,000 / 2.000 are one number; 1:21 (a verse) and 3.5 are two
            tok, after = toks[i][0], _month(toks, i - 1)
            vals = ([int(re.sub(r"[.,]", "", tok))] if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", tok)
                    else [int(x) for x in re.split(r"[.,:]", tok)])
            runs += [{"start": toks[i][1], "end": toks[i][2], "value": x, "ordinal": False,
                      "year": False, "after_month": after, "words": False} for x in vals]
            i += 1
            continue
        end = toks[i][2]
        while j < len(toks) and not ordinal:
            k, conn = j, toks[j][0].lower()
            if conn in ("-", "and", "și", "si"):
                k = j + 1
            nxt = _word(toks, k, lang) if k < len(toks) else None
            if nxt is None or nxt[1] == "digit":
                if lang == "en" and conn == "oh" and kind in ("teen", "ten") and cur < 100:
                    after = _word(toks, j + 1, lang) if j + 1 < len(toks) else None
                    if after and after[1] == "unit":            # nineteen oh five
                        cur, year, kind, ordinal = cur * 100 + after[0], True, "unit", after[2]
                        end, j = toks[j + 1][2], j + 2
                        continue
                break
            nv, nk, no = nxt
            if k != j and not ((conn in ("-", "și", "si") and kind == "ten" and nk == "unit")
                               or (conn == "and" and kind == "scale" and nk != "scale")):
                break
            if nk == "scale":
                if nv == 100 and cur and cur < 100:
                    cur *= 100
                elif nv >= 1000 and (cur or total):
                    total, cur = total + (cur or 1) * nv, 0
                else:
                    break
            elif kind == "ten" and nk == "unit" and (k != j or lang == "en"):
                cur += nv                               # twenty-six / douăzeci și șase
            elif kind == "scale" or (kind != "scale" and total and cur == 0):
                cur += nv                               # a hundred and twenty / două mii doisprezece
            elif (lang == "en" and not year and kind in ("teen", "ten") and 10 <= cur < 100
                  and nk in ("teen", "ten") and k == j
                  and not _a_range(toks, i, k, cur, nv)):
                cur, year = cur * 100 + nv, True        # nineteen sixty / twenty twenty
            elif year and kind == "ten" and cur % 10 == 0 and nk == "unit":
                cur += nv                               # nineteen sixty three
            else:
                break
            kind, ordinal, end, j = nk, no, toks[k][2], k + 1
        runs.append({"start": toks[i][1], "end": end, "value": total + cur, "ordinal": ordinal,
                     "year": year, "after_month": _month(toks, i - 1), "words": True})
        i = j
    return runs


def numbers(text: str, lang: str) -> set[int]:
    """The values >= 2 said in a phrase: 1 is left out ("one of", "o casă", "someone")."""
    vals = {r["value"] for r in _runs(text, lang) if r["value"] >= 2}
    low = fix_cedilla(text).lower()
    if any(re.search(rf"\b{w}\b", low) for w in _BOTH[lang]):
        vals.add(2)                                     # "both" / "amândoi" = two
    return vals


def _ordinal_en(n: int) -> str:
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def to_digits(text: str, lang: str, min_value: int = 11) -> str:
    """Number words as digits: dates ("May nineteenth, nineteen sixty-three" -> "May 19, 1963"),
    years and numbers >= `min_value`. Small numbers stay words: the translator gets them right,
    and "the two of us" reads better than "the 2 of us"."""
    out, last = [], 0
    for r in _runs(text, lang):
        if not r["words"] or not (r["year"] or r["after_month"] or r["value"] >= min_value):
            continue
        if r["ordinal"] and not r["after_month"]:
            if lang != "en":
                continue                                # "al paisprezecelea": leave Romanian ordinals
            rep = _ordinal_en(r["value"])
        else:
            rep = str(r["value"])
        out += [text[last:r["start"]], rep]
        last = r["end"]
    return "".join(out) + text[last:]


# --- negations --------------------------------------------------------------------------------
_NEG = {"ro": {"nu", "n", "nici", "niciodată", "nimeni", "nimic", "nicăieri", "niciun", "nicio",
               "niciunul", "niciuna", "nicidecum"},
        "en": {"not", "no", "never", "none", "nobody", "nothing", "nowhere", "neither", "nor",
               "cannot", "unless", "lest", "noone", "dont", "doesnt", "didnt", "cant", "wont", "isnt",
               "arent", "wasnt", "werent", "havent", "hasnt", "hadnt", "couldnt", "wouldnt",
               "shouldnt", "aint"}}
_NEG["ro"] |= {fold_diacritics(w) for w in _NEG["ro"]}
_TAGS = {"ro": [re.compile(r"\bnu-i a[șs]a\b\s*\??", re.I),                    # nu-i așa (că)?
                re.compile(r"\bnu(?: e| este)? a[șs]a\s*\?", re.I),                # nu e așa?
                re.compile(r",\s*nu\s*\?", re.I),                              # e bine, nu?
                re.compile(r"\bnu\b(?=(?:\W+\w+){0,4}?\W+dec[âa]t\b)", re.I)],  # nu ... decât = only
         "en": [re.compile(r",?\s*\b(?:is|are|was|were|do|does|did|have|has|had|can|could|will|wo|"
                           r"would|should|must|ca|ai)n'?t\s+(?:it|he|she|they|we|you|i|there|that|"
                           r"this)\s*\?", re.I)]}                              # ..., isn't it?


# Romanian adjectives and participles negated by "ne-": "suflete nemântuite" is "souls that are
# not saved" in English, a "not" with no "nu". The recogniser also splits them ("ne mântuite").
_NE_STEMS = ("mantui", "credincio", "pocai", "ascultat", "ascultato", "cunoscu", "vazu", "putincio",
             "drept", "fericit", "impac", "iertat", "botezat", "nascut", "facut", "spus", "stiut",
             "lucrat", "atins", "intors", "convertit", "multumit", "maritat", "casatorit", "dorit")
# the attached form ("nemântuite"), or the recogniser's split one with a participle/adjective
# ending ("ne mântuite") and not after "să" ("să ne mântuiască", "Dumnezeu ne mântuiește" are
# the pronoun "us": a "not" in their translation is a real reversal)
_NE_ENDS = r"(?:i?t|i?ta|i?te|i?ti|at|ata|ate|ati|ut|uta|ute|uti|os|oasa|oase|osi)"   # right after the stem
_NE_RE = re.compile(r"\bne(?:" + "|".join(_NE_STEMS) + r")\w*|(?<!\bsa )\bne\s+(?:"
                    + "|".join(_NE_STEMS) + r")" + _NE_ENDS + r"\b", re.I)


def ambiguous_negation(text: str, lang: str) -> bool:
    """A Romanian "ne-" word: English may say it with "not" or with "un-"/"in-", so a negation
    mismatch on this phrase proves nothing."""
    return lang == "ro" and bool(_NE_RE.search(fold_diacritics(fix_cedilla(text).lower())))


def negated(text: str, lang: str) -> bool:
    """Does the phrase say "not"? Tag questions are not negations ("nu-i așa?", "isn't it?")."""
    t = fix_cedilla(text).replace("\u2019", "'")
    if lang == "ro":                                    # «botezați în N, în mare» (nor, 2026-12-13 evening):
        t = re.sub(r"\bN\b(?!-)", " ", t)              # a letter on its own, not «n-»
    for pat in _TAGS[lang]:
        t = pat.sub(" ", t)
    for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", t.lower()):
        if w in _NEG[lang] or (lang == "en" and w.endswith("n't")):
            return True
    return False


# --- the guard ---------------------------------------------------------------------------------
def mismatches(src: str, out: str, lang: str, tgt: str) -> dict:
    """What differs between a source phrase and its translation (empty: nothing)."""
    issues = {}
    a, b = numbers(src, lang), numbers(out, tgt)
    if a != b:
        issues["numbers"] = {"source": sorted(a), "translation": sorted(b)}
    if lang == "ro" and tgt == "en" and invented_god(src, out):
        issues["god"] = True
    na, nb = negated(src, lang), negated(out, tgt)
    if lang == "ro" and nb and not na and _CI.search(fix_cedilla(src)):
        nb = na                                         # «X ci Y» = not X but Y: the "not" is the source's
    if na != nb and not ambiguous_negation(src if lang == "ro" else out, "ro"):
        issues["negation"] = {"source": na, "translation": nb}
        if na and lang == "ro" and tgt == "en" and tag_only(out):
            issues["negation"]["tag"] = True            # "I defeated them…, didn't I?" for «n-a învins…, nu?»
        if na and lang == "ro" and (s := initial_n(src)):
            issues["negation"]["initial"] = s           # «N-am fost în gândul meu» → "I was in my thoughts"
    elif na and nb and lang == "ro" and tgt == "en" and (q := question_for_statement(src, out)):
        issues["negation"] = {"source": True, "translation": "question", "sentence": q}
    elif na and nb:
        # both say "not" somewhere, but one sentence lost its own: «n-are valoare. Soția a murit, n-a
        # putut…» → "have value. His wife died, and he couldn't…" (2026-11-08 evening, idea 35).
        # Compared sentence by sentence only when both have the same number of sentences.
        sa, sb = _sentences(src), _sentences(out)
        if len(sa) == len(sb) > 1:
            for x, y in zip(sa, sb):
                nx, ny = negated(x, lang), negated(y, tgt)
                if nx != ny and not ambiguous_negation(x if lang == "ro" else y, "ro"):
                    issues["negation"] = {"source": nx, "translation": ny, "sentence": x}
                    break
    if lang == "ro" and tgt == "en":
        issues.update(coverage(src, out))
        if lord_is_sir(src, out):
            issues["lord"] = True
    return issues


# --- coverage (idea 23 (b), 2026-12-13 evening) ------------------------------------------------------
# What a fluent caption drops or turns around without a number or a «nu» to show it: the subject (they
# → Moses), the contrast of «ci», a correction read as a command, half the piece. Each is one retry with
# a note; the first caption stays when the retry says the same.
_RO_3PL_PART = re.compile(r"\b(?:au|n-au)\s+fost\s+[a-zăâîșț]+(?:ți|ii|i)\b", re.I)    # «n-au fost plăcuți»
_EN_PLURAL = re.compile(r"\b(?:they|them|their|were|are|have|we|us|our|people|those|these|all|many|most|both|"
                        r"everyone|others)\b", re.I)
_EN_SINGULAR = re.compile(r"\b(?:was|is|has)\b", re.I)
_CI = re.compile(r"(?:^|[\s,;])ci\s+(?!și\b)", re.I)
_EN_CONTRAST = re.compile(r"\b(?:but|rather|instead|only)\b", re.I)
# «nu, să-l pun înapoi» (no, let me put him back), the recogniser's comma often lost: «zice: nu să-l pun»
_CORRECTION = re.compile(r"(?:^|[:.!?]\s*|\b(?:zice|spune|zis|răspunde|a\s+răspuns)\s*:?\s*)nu\s*,?\s+(?=să(?:-|\s))", re.I)
_EN_DONT = re.compile(r"\b(?:do\s+not|don't|don’t|not\s+to|let\s+(?:me|us)\s+not)\b", re.I)
SHORT_SHARE = 0.45       # English words / Romanian words under this, on 7+ Romanian words: half dropped
SHORT_MIN_WORDS = 7


def coverage(src: str, out: str) -> dict:
    """The coverage issues of one RO→EN caption (see above): {} when none."""
    s, o = fix_cedilla(src), fix_cedilla(out).replace("\u2019", "'")
    iss = {}
    sw, ow = re.findall(r"[^\W\d_]+", s), re.findall(r"[^\W\d_]+", o)
    if len(sw) >= SHORT_MIN_WORDS and len(ow) < SHORT_SHARE * len(sw):
        iss["coverage"] = {"short": round(len(ow) / len(sw), 2)}        # "more harm than" for 11 words
    sa, sb = _sentences(s), _sentences(o)
    pairs = list(zip(sa, sb)) if len(sa) == len(sb) else [(s, o)]
    for x, y in pairs:
        # «n-au fost plăcuți lui Dumnezeu, Cel mai bun lider, Moise» → "Moses … was not pleasing to God"
        if _RO_3PL_PART.search(x) and not re.search(r"\b(?:a|e|este|era)\b", x, re.I) \
                and _EN_SINGULAR.search(y) and not _EN_PLURAL.search(y):
            iss["plural"] = {"sentence": _RO_3PL_PART.search(x).group(0)}
            break
    if _CI.search(s) and not _EN_CONTRAST.search(o) and not re.search(r"\bci\b", o, re.I):
        iss["ci"] = True                                # «…și tu să cazi ci să poți să stai» → "and for you to fall"
    m = _CORRECTION.search(s)
    if m and _EN_DONT.search(o) and not _CI.search(s[m.end():]):   # «nu să-l judec, ci…» = not to judge
        at = m.start() + m.group(0).lower().rfind("nu")
        iss["correction"] = {"sentence": re.split(r"[,.;!?]", s[at:].replace("nu,", "nu", 1))[0].strip()}
    return iss


_EN_TAG_ANY = re.compile(r",?\s*\b(?:is|are|was|were|do|does|did|have|has|had|can|could|will|wo|would|should|"
                         r"must|ca|ai)n'?t\s+(?:it|he|she|they|we|you|i|there|that|this)\s*\?", re.I)
_NEG_QUESTION = re.compile(r"^\W*(?:wouldn't|won't|don't|doesn't|didn't|isn't|aren't|can't|couldn't|shouldn't|"
                           r"haven't|hasn't)\s+(?:you|we|he|she|it|they|i)\b", re.I)


# a sentence that starts with a contracted negation: «N-a spus că…», «N-am fost…», «N-ai…». Never the
# recogniser's stray «nu» (that one is a word on its own, mid-sentence), so the guard may ask NLLB
# for it (2026-11-29: Gemma gave the same English with the note: "He said that he wants to defile the
# church", "I was in my thoughts")
_INITIAL_N = re.compile(r"^\W*n-(?:a|am|ai|au|ați|ati|o|ar|aș|as|are|aveți|avem|avea|ați|e|i|ar)\b", re.I)


def initial_n(src: str) -> str:
    """The first sentence of `src` that starts with «N-a / N-am / N-ai…», or ""."""
    return next((x for x in _sentences(fix_cedilla(src)) if _INITIAL_N.match(x)), "")


def tag_only(out: str) -> bool:
    """The English says "not" only in a tag question ("…, didn't I?"): the source's «n-» is lost."""
    t = fix_cedilla(out).replace("\u2019", "'")
    return bool(_EN_TAG_ANY.search(t)) and not negated(t, "en")


def question_for_statement(src: str, out: str) -> str:
    """A Romanian statement with «n-» / «nu» turned into an English negative question: «N-ai vrea să
    faci parte din Laodiceea» (you would not want to) → "Wouldn't you like to be part…" (2026-11-15,
    idea 35). The Romanian sentence, or "" when there is none."""
    sa, sb = _sentences(src), _sentences(fix_cedilla(out).replace("\u2019", "'"))
    if len(sa) != len(sb):
        sa, sb = [src], [" ".join(sb)]
    for x, y in zip(sa, sb):
        if not x.rstrip().endswith("?") and re.match(r"^\W*(?:n-|nu\b)", fix_cedilla(x).strip(), re.I) \
                and not _RHETORICAL.match(fix_cedilla(x)) and _NEG_QUESTION.search(y):
            return x
    return ""


def _sentences(text: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?])\s+", text.strip()) if re.search(r"[^\W\d_]", x)]


# --- Romanian left in the English caption (idea 40) -----------------------------------------------
# «slăviți să fie Domnul Amin.» → "praise be to Domnul Amin." (2026-12-06 evening, the sermon's last line)
_LEFT = {"domnul": "the Lord", "domnului": "the Lord", "doamne": "Lord", "dumnezeu": "God", "dumnezeului": "God",
         "isus": "Jesus", "hristos": "Christ", "amin": "Amen"}
_LEFT_RE = re.compile(r"\b(?P<the>the\s+)?(?P<w>Domnul|Domnului|Doamne|Dumnezeu|Dumnezeului|Isus|Hristos|Amin)\b")


def romanian_words_left(out: str, src: str) -> str:
    """The God words the translator left in Romanian, in English. A surname after «Domnul» (Mr. …) or a
    word the Romanian does not have stays."""
    if not _LEFT_RE.search(out):
        return out
    o = re.sub(r"\b(Domnul|Dumnezeu|Isus|Hristos),?\s+Amin\b", r"\1. Amin", out)

    def sub(m):
        w = m.group("w")
        if not re.search(rf"\b{w}\b", src, re.I):
            return m.group(0)
        if w in ("Domnul", "Domnului") and re.match(r"\s+[A-Z][a-zăâîșț]+", o[m.end():]) \
                and not re.match(r"\s+(?:Isus|Hristos|Dumnezeu|Jesus|Christ|God|Amin|Amen)\b", o[m.end():]):
            return m.group(0)
        new = _LEFT[w.lower()]
        start = not o[:m.start()].strip() or re.search(r"[.!?]\s*$", o[:m.start()])
        return new[:1].upper() + new[1:] if start else new
    return _LEFT_RE.sub(sub, o)


def left_in_romanian(out: str, lex: dict) -> bool:
    """The English caption is mostly Romanian words («Sus la nord, Galileea, Samaria la mijloc…»):
    the translator gave the source back. Names (capitalised) do not count."""
    ws = [w for w in re.findall(r"[^\W\d_]+", out) if w[:1].islower() and len(w) >= 2]
    ro = [w for w in ws if fold_diacritics(w) in lex["ro"] and w not in lex["en"]]
    en = [w for w in ws if w in lex["en"]]
    return len(ro) >= 3 and len(ro) > len(en)


# --- warnings for the translator ---------------------------------------------------------------
_MAI = re.compile(r"\bmai\b", re.I)
_MAI_NEG = re.compile(r"\b(?:nu|n|nici|niciodat[ăa])\b[\s-]*(?:\w+[\s-]+){0,2}?mai\b", re.I)
# a sentence that is only «Nu este / Nu e / Nu-i + one word» (2026-11-15: «Nu este extraordinar.» → "It is not
# extraordinary."; the recogniser drops the "?"); «Nimicul … nu este forma» is a statement (not sentence-initial)
_NU_ESTE_ADJ = re.compile(r"^\W*nu(?:\s+este|\s+e|-i)\s+(?:oare\s+)?(?:așa\s+de\s+|atât\s+de\s+)?[^\W\d_]+\s*[.?!]*\s*$", re.I)
# «domnule» (sir) / «domnul B» / «domnul din America»: a man, not God (11:00-11:05, 2026-11-15)
_DOMNUL_MAN = re.compile(r"\b[Dd]omnule\b|\b[Dd]omnul(?:ui)?\s+(?:din\s+(?!cer|ceruri|slav)[^\W\d_]+|[A-ZĂÂÎȘȚ]\b|[A-ZĂÂÎȘȚ]\.|"
                         r"(?!Isus|Hristos|Dumnezeu|Domn|Iehova|Sfânt|Duh)[A-ZĂÂÎȘȚ][a-zăâîșț]+\b)|\bdomnul\s+doctor", re.U)
# «Nu vreți ca cei ce au plecat să vină înapoi?» (2026-11-29, the recogniser dropped the "?"): a
# rhetorical question, "Don't you want …?", not "You do not want …"
_RHETORICAL = re.compile(r"^\W*(?:(?:și|dar|oare)\s+)?nu\s+(?:vreți|vrei|doriți|dorești|vedeți|vezi|știți|știi)\b"
                         r"(?!\s+(?:să\s+)?(?:mai\b|nimic|niciodată))", re.I)
# idea 11 (2026-11-29): «însă domnul a spus că El este bun» (the recogniser's lower case) → "but the
# gentleman said": the 11-15 «domnul = sir» rule taken too far. «domnul» with no name / initial /
# «din <place>» / «doctor» after it is the Lord when a verb of speaking follows or the piece speaks of
# God or prays; only a vocative «domnule» and «domnul + name» are a man.
_DOMNUL_BARE = re.compile(r"\bdomnul(ui)?\b(?!\s+(?:din\b|doctor\b|[A-ZĂÂÎȘȚ]))")
_SPEAK_AFTER = re.compile(r"^\s*(?:(?:ne|mi|ți|i|v|le|ni)-?\s*|ne\s+|mi\s+|ți\s+|i\s+|v\s+|le\s+|ni\s+)?(?:a|au|o\s+să|va)?\s*"
                          r"(?:spus|zis|vorbit|promis|poruncit|descoperit|arătat|grăit|spune|zice|vorbește|promite|"
                          r"poruncește|spunea|zicea|vorbea)\b", re.I)
_PRAYER = re.compile(r"\b(?:Doamne|rugăciune\w*|ne\s+rugăm|să\s+ne\s+rugăm|Amin|descoperire|revelație|"
                     r"proorocie|profeție|Duhul|Cuvântul)\b", re.I)


# 2026-12-06: «mă rog, Domnului,» → "I pray, sir", «cuvântul, domnule, îi spune» → "the word, sir", «Cântați,
# domnule, o cântare» → "Sing, sir". The recogniser's comma made the Lord someone spoken to. «mă rog» is a
# filler too («fiind, mă rog, mai curajos»): only with «Domnului» / «domnule» right after it.
_LORD_AFTER = re.compile(r"\b(mă\s+rog|ne\s+rugăm|rugați-vă|cuvântul|numele|slava|voia|casa|cântați|lăudați|slăviți|mulțumiți|"
                         r"mulțumesc|mulțumim)\s*,?\s+(?:domnule|domnului)\b(?!\s+(?:din\b|doctor\b|profesor\b|[A-ZĂÂÎȘȚ]))\s*,?", re.I)
_LORD_VOCATIVE = re.compile(r"\b(?:te\s+rugăm|te\s+rog|îți\s+mulțumim|îți\s+mulțumesc|te\s+lăudăm|te\s+slăvim|te\s+binecuvântăm|"
                            r"binecuvântează-ne|iartă-ne)\b", re.I)
_PRAY_SIR = re.compile(r"\b([Ww]e|I)\s+pray,?\s+sir\b")


def lord_sir(out: str, src: str) -> str:
    """"I pray, sir" where the Romanian prays to the Lord (idea 11)."""
    if re.search(r"\bdomnule\b", src, re.I) or not re.search(r"\bDomnul(?:ui)?\b", src):
        return out
    return _PRAY_SIR.sub(r"\1 pray to the Lord", out)


# 2026-12-13 evening: «slăviți să fie numele Domnului,» → "blessed be the name of the gentleman". «Domnului»
# (capital, no name after it) with no «domnule» in the piece is the Lord: a "gentleman" / "sir" for it is retried
_EN_SIR = re.compile(r"\b(?:gentleman|gentlemen|sir|mister|Mr\.?)(?=\W|$)", re.I)
_PRAISE_LORD = re.compile(r"\b(?:numele|slava|casa|cuvântul|voia|ziua|îngerul)\s+Domnului\b|"
                          r"\b(?:slăvit|slăviți|slăvită|binecuvântat|binecuvântați|binecuvântată|lăudat|lăudată|lăudați|"
                          r"mărit|mărită)\s+să\s+fie\b[^.!?]{0,30}\bDomnul(?:ui)?\b", re.I)


def lord_is_sir(src: str, out: str) -> bool:
    """The English says sir / gentleman where the Romanian's «Domnul(ui)» is the Lord."""
    if not _EN_SIR.search(out) or _DOMNUL_MAN.search(src) or not re.search(r"\bDomnul(?:ui)?\b", src):
        return False
    return True


def lord_gentleman(out: str, src: str) -> str:
    """Last resort after the retry, for the stock praise phrases only: "the name of the gentleman" → "the name
    of the Lord"."""
    if not _PRAISE_LORD.search(src) or _DOMNUL_MAN.search(src):
        return out
    return re.sub(r"\b(?:the\s+)?(?:gentleman|sir|mister)\b", "the Lord", out, flags=re.I)


def lord_domnul(text: str, prev: str = "", info: dict | None = None) -> str:
    """«domnul» → «Domnul» where it is the Lord (see _DOMNUL_BARE). Logged as `domnul_lord`."""
    if not re.search(r"\bdomnul", text, re.I):
        return text
    around = f"{prev} {text}"
    said = text

    def lord(m):
        kept = bool(re.search(r"\bdomnului\b", m.group(0), re.I))
        if not kept and not re.match(r"mă\s+rog|ne\s+rug|cuvântul|cântați|lăudați|slăviți", m.group(1), re.I):
            return m.group(0)                           # «Mulțumesc, domnule.» is said to a man
        return f"{m.group(1)} Domnului" + ("," if m.end() == len(text) and m.group(0).endswith(",") else "")
    text = _LORD_AFTER.sub(lord, text)
    if _LORD_VOCATIVE.search(text):                     # spoken to God: «domnule» is «Doamne»
        text = re.sub(r"\bdomnule\b(?!\s+[A-ZĂÂÎȘȚ])", "Doamne", text)
    text = re.sub(r"\bdomnului(?=\s*(?:[.,;!?]|$))", "Domnului", text)   # alone: always the Lord
    if text != said and info is not None:
        info["domnul_lord"] = said

    def sub(m):
        after = text[m.end():]
        if _SPEAK_AFTER.match(after) or names_god(around) or _PRAYER.search(around):
            return "D" + m.group(0)[1:]
        return m.group(0)
    fixed = _DOMNUL_BARE.sub(sub, text)
    if fixed != text and info is not None:
        info.setdefault("domnul_lord", text)
    return fixed


_NUI_ASA = re.compile(r"\bnu-i a[șs]a\s+c[ăa]\b|\bnu\s+e(?:ste)?\s+a[șs]a\s+c[ăa]\b", re.I)


def notes(text: str, lang: str) -> list[str]:
    """Short warnings that go into the translator's prompt for this piece (RO→EN): Gemma read a
    bare "mai" as "nu mai" (no longer) twice on 2026-10-25, and "nu-i așa că …?" as a negation."""
    if lang != "ro":
        return []
    t = fix_cedilla(text)
    out = []
    if _MAI.search(t) and not _MAI_NEG.search(t) and not negated(t, "ro"):
        out.append("«mai» here means more / again / another / still. There is no negation in this "
                   "piece: do not write not, no longer or any more.")
    for x in re.split(r"(?<=[.!?])\s+", t.strip()):
        if _NU_ESTE_ADJ.match(x):
            out.append("«" + x.strip() + "» is the rhetorical question \"Isn't it …?\" (\"Isn't it wonderful?\"), "
                       "also without a question mark: keep it a question, never \"It is not …\".")
            break
    if _DOMNUL_MAN.search(t):
        out.append("«domnule», «domnul + a name or initial», «domnul din …», «domnule doctor» are a man: sir, "
                   "Mr. …, the gentleman from …; never the Lord. Lower case you/he for him.")
    for x in re.split(r"(?<=[.!?])\s+", t.strip()):
        if _RHETORICAL.match(x):
            out.append("«" + x.strip() + "» is a rhetorical question, \"Don't you want …?\" (\"Don't you want those who "
                       "left to come back?\"), also without a question mark: keep it a question.")
            break
    m = _CORRECTION.search(t)
    if m and not _CI.search(t[m.end():]):              # «zice: nu, să-l pun înapoi» (2026-12-13 evening)
        out.append("«nu, să …» after «zice» / «spune» is a correction, \"No, let me …\" (nu, să-l pun înapoi = No, "
                   "let me put him back), not a command \"do not …\".")
    if _NUI_ASA.search(t):
        out.append("«nu-i așa că …?» means «isn't it true that …?»: keep it a question, it is not a "
                   "negation.")
    return out


def _retranslate(tr, text: str, lang: str, tgt: str, gloss, note: str = "") -> str:
    """One more translation without the previous sentences (they may be the cause); the
    translator's context is left as it was. `note` goes into the prompt when the translator
    takes one (Gemma)."""
    kw = {"note": note} if note and _takes_note(tr, lang, tgt) else {}
    if not hasattr(tr, "context"):
        return tr.translate(text, lang, tgt, gloss, **kw)
    saved, truncated = list(tr.context), getattr(tr, "last_truncated", False)
    try:
        return tr.translate(text, lang, tgt, gloss, use_context=False, **kw)
    finally:
        tr.context, tr.last_truncated = saved, truncated


def _takes_note(tr, lang: str, tgt: str) -> bool:
    member = getattr(tr, "trs", {}).get((lang, tgt), tr)    # ByDirection: the member that would run
    return bool(getattr(member, "takes_note", False))


def _note(issues: dict, src: str, lang: str) -> str:
    """What to tell the translator on the second retry."""
    parts = []
    neg = issues.get("negation")
    if neg is not None and neg.get("translation") == "question":
        parts.append("The source is a statement, not a question: «N-ai vrea să …» means \"You would not want "
                     "to …\". Write a statement with not; do not turn it into a question.")
    elif neg is not None and neg.get("tag"):
        parts.append("The main verb of the source is negative («n-a învins» = did not win): put not in the "
                     "main clause. The «nu?» at the end only means \"right?\".")
    elif neg is not None and neg.get("initial"):
        parts.append("The sentence «" + neg["initial"].strip() + "» starts with a negation («N-a» = did not / has not, "
                     "«N-am» = I did not / I was not): the English must say not in that sentence.")
    elif neg is not None and neg["source"] and (where := _neg_clause(src)):
        parts.append("The source IS negative: «" + where + "» says not. The English must say not (not / no / "
                     "never) in that clause.")
    elif neg is not None:
        parts.append("The source has NO negation: the translation must not contain not, no, never "
                     "or no longer." if not neg["source"] else
                     "The source IS negative: keep the negation (not / no / never) in the translation.")
    if issues.get("lord"):
        parts.append("«Domnul / Domnului» here is the Lord (God): «numele Domnului» = the name of the Lord, «slăvit să fie "
                     "numele Domnului» = praised be the name of the Lord. Never sir, Mr. or gentleman.")
    if issues.get("plural"):
        parts.append("«" + issues["plural"]["sentence"] + "» is plural (they): its subject is they (the people), "
                     "not the person named after a comma. Keep who did what as in the source.")
    if issues.get("ci"):
        parts.append("«ci» means \"but (rather)\": the part before «ci» is what is NOT so, the part after it is what "
                     "is (\"not that you fall, but that you can stand\"). Keep that contrast.")
    if issues.get("correction"):
        parts.append("«" + issues["correction"]["sentence"] + "…» is a correction: \"No, let me …\" (nu, să-l pun înapoi = "
                     "No, let me put him back), not a command \"do not …\".")
    if issues.get("coverage"):
        parts.append("The translation left out part of the source: translate every part of it, also an unfinished "
                     "one, in order.")
    if issues.get("god"):
        parts.append("The source does not name God: do not add God, the Lord, Jesus or Christ; translate only "
                     "the words that are there.")
    if issues.get("names"):
        parts.append("The source names no one (" + ", ".join(issues["names"]) + " is not in it): «fratele» "
                     "alone is \"the brother\", «sora» alone \"the sister\"; a misheard word is not a Bible name. "
                     "Do not add a name.")
    if "numbers" in issues:
        want = issues["numbers"]["source"]
        parts.append("Numbers in the source: " + (", ".join(map(str, want)) if want else "none")
                     + ". Write exactly these, as digits.")
    return " ".join(parts)


_NEG_CLAUSE = re.compile(r"\b(?:ca\s+)?(?:să\s+nu|nu|n-|nici)[-\s]?\S*(?:\s+[^\s,.;:!?]+){0,3}", re.I)


def _neg_clause(src: str) -> str:
    """The source's words around its first negation («să nu ajungă în chinul acela»), or ""."""
    t = re.sub(r"\bN\b(?!-)", " ", fix_cedilla(src))
    for pat in _TAGS["ro"]:
        t = pat.sub(" ", t)
    m = _NEG_CLAUSE.search(t)
    return m.group(0).strip() if m else ""


_COVERAGE = {"coverage", "plural", "ci", "correction", "lord"}
_SA_NU = re.compile(r"\bsă\s+nu\b|\bca\s+să\s+nu\b", re.I)


def _invented_not(issues: dict) -> bool:
    """The translation says "not" and the source doesn't: the reversal Gemma makes ("Ne-ai mai
    dat o zi" -> "You have not given us", 2026-10-25)."""
    neg = issues.get("negation")
    return bool(neg) and not neg["source"] and neg["translation"]


def _fallback_may_fix(issues: dict) -> bool:
    """NLLB is asked only for numbers or an invented "not". A "not" in the source that the
    translation lacks is most often the recogniser's stray «nu» («Vă nu salută») or a "lest" said
    otherwise; NLLB put it back as "It does not greet you" and "Holy shit, let's not…" (bench on
    the corrected sermons, 2026-10-26), so Gemma's answer stays."""
    neg = issues.get("negation") or {}
    return "numbers" in issues or _invented_not(issues) or bool(neg.get("tag")) or bool(neg.get("initial")) \
        or bool(neg.get("sa_nu"))


def check(tr, src: str, out: str, lang: str, tgt: str, gloss=None, fallback=None, names=None, prev: str = "",
          common=frozenset(), bible_names=None) -> tuple[str, dict]:
    """Compare numbers and negations of `src` and its translation `out`. On a mismatch,
    translate again: (1) without context, number words as digits; (2) the same with a note
    naming the problem (Gemma); (3) with `fallback` (NLLB: literal), only for numbers or a
    "not" the translation invented. The first version that matches is kept. If none does, an
    invented "not" takes the fallback's version (never the reversed meaning of the first),
    anything else the first. Returns (translation, log fields): {} when all agreed, else {"guard": {"issues",
    "kept": "first"|"retry"|"note"|"fallback", "first"|"retry"|"tries"}}."""
    if not out.strip() or re.findall(r"\w+", src.lower()) == re.findall(r"\w+", out.lower()):
        return out, {}                                  # nothing, or the source echoed (a quote)

    def find(o):
        iss = mismatches(src, o, lang, tgt)
        if names and lang == "ro" and tgt == "en":      # idea 39: a saved name nobody said
            bad = invented_names(src, o, names, prev, common)
            if bad:
                iss["names"] = bad
        if bible_names and lang == "ro" and tgt == "en":     # idea 2: a Bible name nobody said
            bad = invented_bible_names(src, o, bible_names[0], bible_names[1], prev, names=names or ())
            if bad:
                iss["names"] = list(dict.fromkeys(iss.get("names", []) + bad))
        return iss
    issues = find(out)
    if not issues:
        return out, {}
    neg = issues.get("negation")
    if neg and neg["source"] and not neg["translation"] and lang == "ro" and _SA_NU.search(fix_cedilla(src)):
        neg["sa_nu"] = True                             # «să nu ajungă» (2026-12-13 evening): never a stray «nu»
    rec = {"issues": issues, "kept": "first"}
    text = to_digits(src, lang, min_value=2) if "numbers" in issues else src
    tries = {}

    def attempt(name, fn):
        try:
            again = (fn() or "").strip()
        except Exception as e:                          # a failed retry never loses the caption
            rec.setdefault("errors", {})[name] = f"{type(e).__name__}: {e}"
            rec.setdefault("error", rec["errors"][name])
            return None
        tries[name] = again
        return again if again and not find(again) else None

    # a translator without context (NLLB) gives the same answer to the same text: no point asking
    plain = not (text == src and not hasattr(tr, "context"))
    only_cov = set(issues) <= _COVERAGE                 # coverage alone: one retry, with its note
    got = attempt("retry", lambda: _retranslate(tr, text, lang, tgt, gloss)) if plain and not only_cov else None
    if got is None and ("negation" in issues or "god" in issues or "names" in issues or "lord" in issues or only_cov) \
            and _takes_note(tr, lang, tgt):              # numbers alone: often a false alarm
        got = attempt("note", lambda: _retranslate(tr, text, lang, tgt, gloss, note=_note(issues, src, lang)))
    if got is None and fallback is not None and fallback is not getattr(tr, "trs", {}).get((lang, tgt), tr) \
            and _fallback_may_fix(issues):
        got = attempt("fallback", lambda: fallback.translate(text, lang, tgt, gloss))
    if got is not None:
        name = next(k for k, v in tries.items() if v == got)
        rec.update(kept=name, first=out)
        if len(tries) > 1:
            rec["tries"] = tries
        return got, {"guard": rec}
    if _invented_not(issues) and tries.get("fallback") and \
            "negation" not in mismatches(src, tries["fallback"], lang, tgt):
        rec.update(kept="fallback", first=out, tries=tries, unresolved=True)
        return tries["fallback"], {"guard": rec}
    if "names" in issues:                               # still a name nobody said: it goes
        best = next((v for v in tries.values() if v and set(find(v)) <= {"names"}), out)
        rec.update(kept="names_dropped", first=out, tries=tries)
        again = find(best).get("names", [])
        return drop_names(best, again), {"guard": rec}
    if not plain:
        rec["retry"] = None
    elif len(tries) == 1:
        rec["retry"] = tries.get("retry")
    else:
        rec["tries"] = tries
    return out, {"guard": rec}


# --- «ne» glued to the next word after a hyphen ---------------------------------------------------
_GLUED_NE = re.compile(r"(?<=[^\W\d_])-ne([a-zăâîșț]{3,})\b", re.I)


def split_ne(text: str, known: set[str] = frozenset()) -> str:
    """«mărește-ne credința» (increase our faith), written by the recogniser as «mărește-necredință»
    (increase our unbelief): after a verb's hyphen «ne» is the pronoun «us», never the negating
    prefix, so the rest goes back to its own word when it is a known word (folded word list) and
    the whole is not («ducă-ne» etc. stay). The old prompt fixed it by luck; since idea 27 Gemma
    translates what it is given (bench on the corrected sermons, 2026-10-26)."""
    def fix(m):
        rest = m.group(1)
        if known and fold_diacritics(rest.lower()) not in known:
            return m.group(0)
        return "-ne " + rest
    return _GLUED_NE.sub(fix, text)


# --- numbers the recogniser mangles ------------------------------------------------------------
_GLUED = re.compile(r"\b(\d{4,6})\.000\b|\b(\d{4,6})(?=\s+(?:de\s+)?mii\b)")   # 123.000 is a real amount


def _ascending(digits: str) -> tuple[int, int] | None:
    d = [int(c) for c in digits if c != "0"]
    if len(d) >= 3 and all(b == a + 1 for a, b in zip(d, d[1:])) and len(digits) - len(d) <= 2:
        return d[0], d[-1]
    return None


def unglue(text: str) -> str:
    """A spoken range written as one number: "vreo patru, cinci, șase, șapte mii" came out as
    "4567.000", "cinci, șase, șapte mii" as "50067.000" (2026-10-25). Ascending single digits
    before thousands become a range: "4.000-7.000"."""
    def fix(m):
        digits = m.group(1) or m.group(2)
        r = _ascending(digits)
        if r is None:
            return m.group(0)
        return f"{r[0]}.000-{r[1]}.000" if m.group(1) else f"{r[0]}-{r[1]}"
    return _GLUED.sub(fix, text)


_RO_MONTHS = r"(?:ianuarie|februarie|martie|aprilie|mai|iunie|iulie|august|septembrie|octombrie|noiembrie|decembrie)"
_MONTH_NUM = re.compile(rf"\b({_RO_MONTHS})\s+(\d{{3,4}})\b|\b(\d{{3,4}})\s+({_RO_MONTHS})\b", re.I)


def month_days(text: str, alt: str = "") -> tuple[str, list]:
    """Days next to a month glued into one number by the Romanian recogniser (2026-11-08): «pe data
    de 13-27 noiembrie» came out «noiembrie 1327» ("November 1327"), «noiembrie 21… 21» came out
    «noiembrie 2021» ("in November 2021"). Two days, the first before the second, become a range
    («noiembrie 13-27»); a number that reads as a year is changed only when the other recogniser
    heard a day there instead ("noiembrie 21", "13.27"). Returns (text, [(heard, fixed)])."""
    fixes = []

    def fix(m):
        month, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        if month.lower() == "mai" and not m.group(1):
            return m.group(0)                           # «1520 mai mult»: «mai» is "more" here
        days = [(int(num[:k]), int(num[k:])) for k in (1, 2) if k < len(num) and num[k] != "0"]
        days = [(a, b) for a, b in days if 1 <= a < b <= 31]
        year = 1900 <= int(num) <= 2100
        mon = re.escape(month)
        heard_all = list(re.finditer(rf"\b{mon}\s+(\d{{1,2}})(?:[.\-–]\s?(\d{{1,2}}))?\b|\b(\d{{1,2}})(?:[.\-–]\s?(\d{{1,2}}))?\s+{mon}\b",
                                     alt or "", re.I))
        heard_day = heard_all[0] if heard_all else None
        # every day the other recogniser heard by this month, not just the first («24 decembrie … decembrie 25»)
        said_twice = next((d for h in heard_all for d in [next(x for x in h.groups() if x)]
                           if num.startswith(d) and d.endswith(num[len(d):]) and 1 <= int(d) <= 31), None)
        if year and not (heard_day and num not in (alt or "")):
            return m.group(0)
        if year:
            g = [x for x in heard_day.groups() if x]
            if len(g) == 2 and (int(g[0]), int(g[1])) in days:
                rep = f"{month} {g[0]}-{g[1]}"
            elif num.endswith(g[-1]):
                rep = f"{month} {g[-1]}"               # «noiembrie 21… 21»: the day said twice
            else:
                return m.group(0)
        elif days:
            a, b = days[-1] if len(days) > 1 and len(num) == 4 else days[0]
            rep = f"{month} {a}-{b}"
        elif said_twice:
            rep = f"{month} {said_twice}"              # «decembrie 255»: «25» said, its end heard twice at a
            #                                            join (idea 25, 2026-11-29); the other recogniser heard 25
        else:
            return m.group(0)
        fixes.append((m.group(0), rep))
        return rep
    return _MONTH_NUM.sub(fix, text), fixes


# small number words that are the start of a bigger one: doi ⊂ doisprezece / douăzeci
_GROWS = {2: (12, 20), 3: (13, 30), 4: (14, 40), 5: (15, 50), 6: (16, 60), 7: (17, 70), 8: (18, 80),
          9: (19, 90)}
_RO_UNIT_WORDS = {v: [w for w, (n, k) in _RO.items() if n == v and k == "unit"] for v in _GROWS}


def longer_numbers(ro: str, alt: str) -> tuple[str, list]:
    """The Romanian recogniser heard "Iacov, tatăl celor doi fii" where the other recogniser of
    the same audio heard "celor 12 fii" (doisprezece): a number word that is the beginning of
    the other transcript's number is replaced by it. Returns (text, [(word, value)])."""
    if not alt or not ro:
        return ro, []
    have, other = numbers(ro, "ro"), numbers(alt, "ro") | {int(x) for x in re.findall(r"\b\d{1,2}\b", alt)}
    fixes = []
    for v, bigger in _GROWS.items():
        if v not in have or v in other:                 # the other recogniser heard it too: right
            continue
        for big in bigger:
            if big in other and big not in have:
                for w in _RO_UNIT_WORDS[v]:
                    pat = re.compile(rf"\b{w}\b(?!\s+(?:sute|mii|milioane)\b)", re.I)
                    if pat.search(ro):
                        ro = pat.sub(str(big), ro, count=1)
                        fixes.append((w, big))
                        break
                break
    return ro, fixes


_ODD = re.compile(r"\b\d{1,3}[.,]\d{4,}\b|\b\d{1,3}(?:[.,]\d{3}){3,}\b|\b\d{10,}\b")
_ODD_OUT = re.compile(r"\b\d{1,3}[.,]\d{4,}(?:\s+(?:million|billion|milion|milioane))?\b"
                      r"|\b\d{1,3}(?:[.,]\d{3}){2,}\b|\b\d{7,}\b")


def odd_figures(text: str) -> bool:
    """A figure no speaker says: a decimal with 4+ places ("1.271701 milion") or 10+ digits."""
    return bool(_ODD.search(text or ""))


def hide_odd(src: str, out: str) -> str:
    """When the source has a mangled figure, the translation's big or odd figures are replaced
    by "[amount unclear]": a church loan balance came out as "1.271701 million. 271,700,000."."""
    if not odd_figures(src):
        return out
    return _ODD_OUT.sub("[amount unclear]", out)


# --- You/He for a person (idea 11) ----------------------------------------------------------------
# 2026-11-15 morning: ~13 lines capitalised a person after the 11-09 prompt rule ("what do You want…
# You saved my life" said to the preacher, "serve Him" for a neighbour, "where He was not alive" for an
# area of life). With no God word in this piece or the one before, the pronouns are a person's.
_GOD_RO = re.compile(r"\b(?:dumnezeu\w*|doamne|isus\w*|iisus\w*|hristos\w*|cristos\w*|duhul\w*|duh\s+sfant\w*|"
                     r"mantuitor\w*|creator\w*|atotputernic\w*|iehova|mielul\w*|preainalt\w*|prea\s+inalt\w*|"
                     r"stapanul|emanuel|savaot|ziditor\w*)\b")
_GOD_RO_CAP = re.compile(r"\b(?:Domnul(?:ui)?(?!\s+(?:din\b|[A-ZĂÂÎȘȚ]\b|[A-ZĂÂÎȘȚ][a-zăâîșț]+\b(?<!Isus)(?<!Hristos)))|"
                         r"Tatăl(?:ui)?|Tată|Fiul|Cuvântul|Regele|Împăratul|"
                         # the recogniser writes El / Lui / Său with a capital mid-sentence only for God
                         r"(?<=[a-zăâîșț,] )(?:El|Lui|Său|Sale|Tu|Tău|Ta|Te|Ție))\b")
_GOD_EN = re.compile(r"\b(?:God|Jesus|Christ|Holy Spirit|Spirit of God|Lord Jesus|Father in heaven|Savior|Saviour|"
                     r"Almighty|Lamb|Most High)\b")
_MID_STOP = re.compile(r"\b(?:because|that|and|but|so|if|when|for|of|to|the|with|than|as)\.$", re.I)
_PRON = re.compile(r"\b(You|Your|Yours|Yourself|Yourselves|He|Him|His|Himself)\b")


def names_god(text: str) -> bool:
    t = fix_cedilla(text or "")
    return bool(_GOD_RO.search(fold_diacritics(t.lower())) or _GOD_RO_CAP.search(t))


def lower_people(out: str, src: str, prev_src: str = "") -> str:
    """The translation with You/Your/He/Him/His in lower case where it is not the first word of a
    sentence, when neither this Romanian piece nor the previous one names God (Dumnezeu, Domnul Isus,
    Hristos, Tatăl, Duhul…) and the English doesn't either. Otherwise unchanged."""
    if not _PRON.search(out) or names_god(src) or names_god(prev_src) or _GOD_EN.search(out):
        return out

    def sub(m):
        before = out[:m.start()].rstrip()
        if before.endswith(".") and _MID_STOP.search(before):
            return m.group(0).lower()                   # "because. You saved my life": the recogniser's stop
        if not before or before[-1] in ".!?:\"“‘«(" or before.endswith(("—", "–")):
            return m.group(0)                           # starts a sentence or a quotation
        return m.group(0).lower()
    return _PRON.sub(sub, out)


# «Ce vrei să-ți fac?» (Luke 18:41) is the Lord asking a man: "what do You want me to do" put the capital on
# the man (2026-11-29 evening 18:27:26, 18:29:53, the evening's theme). The one asked is never God.
_LORD_ASKS = re.compile(r"\bvrei\s+să(?:-ți|\s+îți)\s+fac\b|\bvrei\s+să\s+fac\s+pentru\s+tine\b", re.I)
_YOU_WANT = re.compile(r"\b((?:do|did|would|will)\s+)You(\s+(?:want|wish|like))\b|\b(for\s+)You(\W*$|\?)")


def lord_asks(out: str, src: str) -> str:
    """"you" in lower case in the answer to «ce vrei să-ți fac?»: the Lord asks, a person is asked."""
    if not _LORD_ASKS.search(fix_cedilla(src or "")):
        return out
    return _YOU_WANT.sub(lambda m: (m.group(1) + "you" + m.group(2)) if m.group(1) else (m.group(3) + "you" + m.group(4)), out)


# --- God put into a sentence that doesn't name Him (idea 23, the narrow part of the coverage check) ----
# 2026-11-15 09:35 «a avut cancer… tot trupul i-a oprit de cancer» (cancer had spread through her body) →
# "God stopped the cancer in her entire body"; 11:48 «dacă nu-i f[all] e l[ove]» → "if it is not the will
# of God". On the whole service ~1 % of phrases have God / Lord / Jesus / Christ in the English and no word
# for them in the Romanian; a retry costs ~0.7 s, so < 0.01 s per phrase on average.
_GOD_ALLOW_RO = re.compile(r"\b(?:domn\w*|thomn\w*|laud\w*|slav\w*|binecuv\w*|aleluia|osana|stapan\w*|"
                           r"voievod\w*|sus|ceresc\w*|tale)\b")
_GOD_WORD_EN = re.compile(r"\b(?:God|Lord|Jesus|Christ)\b")


def invented_god(src: str, out: str) -> bool:
    """The English names God (God, Lord, Jesus, Christ) and the Romanian has no word for Him."""
    if not _GOD_WORD_EN.search(out or "") or names_god(src):
        return False
    return not _GOD_ALLOW_RO.search(fold_diacritics(fix_cedilla(src or "").lower()))


# --- a saved name the speaker did not say (idea 39) ----------------------------------------------------
# 2026-11-29 19:25:43 «Spunea fratele aici.» → "Brother Ilie Puha was saying here.": the name was in no
# part of the piece or the one before; the system prompt's own example («fratele Ilie Puha») and the
# saved names gave Gemma one to fill «fratele» with. A wrong person credited on screen.
_NAME_TOK = re.compile(r"[^\W\d_]+")
_NAME_CUES = {"frate", "fratele", "fratelui", "sora", "sorei", "familia", "familiei", "brother", "sister",
              "family", "pastor", "pastorul"}


def _nfold(w: str) -> str:
    return fold_diacritics(fix_cedilla(w).casefold())


def invented_names(src: str, out: str, names, prev: str = "", common=frozenset()) -> list[str]:
    """The words of `names` (saved and today's names) in the English that neither this Romanian piece
    nor the one before says. A word that is also an English word or a Bible name's English (`common`,
    folded) is never counted: "Peter" from «Petru», "Grace"."""
    if not names or not out:
        return []
    own = set()
    for n in names:
        for w in _NAME_TOK.findall(n):
            if len(w) >= 3 and w[:1].isupper() and _nfold(w) not in _NAME_CUES:
                own.add(_nfold(w))
    said = {_nfold(w) for w in _NAME_TOK.findall(f"{prev} {src}")}
    bad = []
    for w in _NAME_TOK.findall(out):
        f = _nfold(w)
        if w[:1].isupper() and f in own and f not in said and f not in common and w not in bad:
            bad.append(w)
    return bad


def invented_bible_names(src: str, out: str, partners: dict, key, prev: str = "", common=frozenset(),
                         names=()) -> list[str]:
    """Bible names in the English that neither this Romanian piece nor the one before says in any form
    (`partners`: English name -> Romanian matching keys, verses.Bible.name_partners; `key`: verses.key).
    2026-12-13 evening: «Și Aan s-a luat» → "And Ahithophel took it", «Petera, am zice» → "Peter, I say".
    An English word (`common`), today's or a saved name (`names`) and a name the Romanian writes the same
    way are never counted."""
    if not partners or not out:
        return []
    said_words = re.findall(r"[^\W\d_]+", f"{prev} {src}")
    said = {key(w.lower(), "ro") for w in said_words} | {_nfold(w) for w in said_words}
    own = {_nfold(w) for n in names for w in _NAME_TOK.findall(n)}

    import gate
    words = gate.lexicon()["ro"]

    def heard(k: str) -> bool:                          # «Avrame», «Isuse», «Hristosul», «Aron», «Habak»; never a
        return any(x == k or len(k) >= 4 and len(x) >= 4 and (x[:4] == k[:4] or     # word: «pentru» is no Petru
                                                             x not in words and _ratio(x, k) >= 0.75) for x in said)
    bad = []
    for w in _NAME_TOK.findall(out):
        lw = w.lower()
        if not w[:1].isupper() or lw not in partners or _nfold(w) in common or _nfold(w) in own or w in bad:
            continue
        if lw in _NOT_PERSON or _GENTILIC.search(lw):
            continue
        if _nfold(w) in said or any(heard(k) for k in partners[lw]):
            continue
        bad.append(w)
    return bad


# a book, a people or a word the WEB capitalises: never a person the translator made up
_NOT_PERSON = {"scripture", "scriptures", "eve", "asia", "jews", "hebrews", "christian", "christians", "gentiles",
               "pharisees", "sadducees", "levites", "egyptians", "israelites", "amen", "hallelujah", "sabbath",
               "passover", "pentecost", "messiah", "jew", "hebrew", "greek", "philadelphia",
               # the books not named after a person (1 Peter, Jude, Job are people too)
               "genesis", "exodus", "leviticus", "numbers", "deuteronomy", "judges", "kings", "chronicles",
               "psalms", "psalm", "proverbs", "ecclesiastes", "lamentations", "acts", "revelation", "song", "songs"}
_GENTILIC = re.compile(r"(?:ites?|ians?|ans|ese|ish)$")


def _ratio(a: str, b: str) -> float:
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio()


def drop_names(out: str, bad: list[str]) -> str:
    """`out` without the invented name words: "Brother Ilie Puha was saying here." → "The brother was
    saying here."; elsewhere the words go."""
    if not bad:
        return out
    alt = "|".join(re.escape(w) for w in sorted(bad, key=len, reverse=True))
    run = rf"(?:\b(?:{alt})\b[\s,]*)+"

    def title(m):
        t = m.group(1)
        return ("The " if t[0].isupper() else "the ") + t.lower() + m.group(2)
    o = re.sub(rf"\b(Brother|Sister|brother|sister)\s+{run}(\W)", title, out)
    o = re.sub(rf"\s*{run}", " ", o)
    o = re.sub(r"\s+([,.!?;:])", r"\1", re.sub(r"\s{2,}", " ", o)).strip()
    o = re.sub(r"\bthe the\b", "the", o, flags=re.I)
    return o[:1].upper() + o[1:] if o else o
