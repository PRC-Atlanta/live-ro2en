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

2026-12-27: over all logs with a `guard` field the replaced answer had been the right one nearly as
often as the wrong one (59 against 70). A number or "not" now counts as wrong only when nothing explains
it: the other recogniser's transcript has it too (`alt`), it is not a number said otherwise ("secondly",
"twice", "both"), not a verse number, not «nouă» = "to us", not "no matter how". A retry that reads worse
than the first answer ("2 there is no.") never replaces it.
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
# «nouă» is nine only when something is counted or numbered with it; anywhere else it is "to us" or "new"
# («și nouă ceea ce Dumnezeu le-a dat», «explice nouă pământenii», «o viață nouă împreună cu Hristos»)
_NINE_AFTER = set("""ani zile ore minute secunde luni săptămâni saptamani oameni persoane copii fii fiice frați frati
surori familii capitole versete cărți carti lei dolari mii milioane sute ori bărbați barbati femei coruri puncte
leproși leprosi daruri roade biserici țări tari state orașe orase mile kilometri metri grade procente locuri
grupuri echipe tineri fete băieți baieti case cântări cantari lucruri motive pași pasi trupe""".split())
_NINE_BEFORE = set("""ora orele ceasul capitolul capitolele versetul versetele psalmul numărul numarul nota pagina cu
cei cele celor ceilalți ceilalti celelalte alți alte toți toți anul data""".split())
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
    if w == "nouă" and nxt not in _NINE_AFTER and not (nxt == "de" and i + 2 < len(toks)
                                                       and toks[i + 2][0].lower() in _NINE_AFTER) \
            and (prev not in _NINE_BEFORE or nxt in _ROFUNC - {"și", "la", "din", "cu", "pentru", "am", "avem"}):
        return None                                     # "ne-a spus nouă că": "to us"; "o nouă viață": new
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
                # nu ... decât = only; «nu sunt mai grozav decât ei» is a comparison
                re.compile(r"\bnu\b(?!(?:\W+\w+){1,4}?\W+mai\W+\w+\W+dec[âa]t\b)(?=(?:\W+\w+){0,4}?\W+dec[âa]t\b)",
                           re.I)],
         "en": [re.compile(r"\bno matter\b", re.I),                              # «oricât», «indiferent»
                re.compile(r",?\s*\b(?:is|are|was|were|do|does|did|have|has|had|can|could|will|wo|"
                           r"would|should|must|ca|ai)n'?t\s+(?:it|he|she|they|we|you|i|there|that|"
                           r"this)\s*\?", re.I)]}                              # ..., isn't it?


# Romanian adjectives and participles negated by "ne-": "suflete nemântuite" is "souls that are
# not saved" in English, a "not" with no "nu". The recogniser also splits them ("ne mântuite").
_NE_STEMS = ("mantui", "credincio", "pocai", "ascultat", "ascultato", "cunoscu", "vazu", "putincio",
             "drept", "fericit", "impac", "iertat", "botezat", "nascut", "facut", "spus", "stiut",
             "lucrat", "atins", "intors", "convertit", "multumit", "maritat", "casatorit", "dorit",
             "curmat", "sfarsit", "incetat", "silit", "socotit", "schimbat", "obosit", "clintit", "prihanit",
             "masurat", "pregatit", "implinit")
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
    if lang == "ro":
        t = re.sub(r"\b[Nn]\b(?!-)", " ", t)             # «botezați în N, în mare»: a stray letter, not «n-»
    for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", t.lower()):
        if w in _NEG[lang] or (lang == "en" and w.endswith("n't")):
            return True
    return False


# --- a number or a "not" said otherwise ---------------------------------------------------------
# Found by replaying every logged guard retry (2026-12-28): each of these flagged a right answer.
_EN_OTHERWISE = {"secondly": 2, "second": 2, "twice": 2, "twofold": 2, "double": 2, "doubly": 2, "both": 2,
                 "couple": 2, "thirdly": 3, "threefold": 3, "thrice": 3, "triple": 3, "fourthly": 4,
                 "fourfold": 4, "fifthly": 5, "half": 30, "quarter": 15}
_BOTH_COUNTED = re.compile(r"\b(?:both of|(?:you|them|us|we|they|are|were)(?: \w+)? both)\b", re.I)
_YOU_AND_I = re.compile(r"\b(?:you and (?:i|me)|me and you|he and i|she and i)\b", re.I)
_NEXT_DAY = re.compile(r"\b(?:the )?(?:next|following) (?:day|night|morning|evening)\b", re.I)
# a verse number alone: «23-2 Isus i-a zis», «cu 18, Nimeni…», «Amin. 15. Glorie», «versetul 21»; the English
# often leaves it out, which loses nothing. With its book («din Hagai 2 cu 3») it still counts.
_VERSE_NO = re.compile(r"(?:^|(?<=[.!?:]))\W*(?:cu\s+)?(\d{1,3})(?:\s*[-–:,]\s*(\d{1,3}))?"
                       r"(?=\s*[.,:;]|\s+[A-ZĂÂÎȘȚ])|\bversetele?u?l?e?\s+(\d{1,3})\b", re.U)
# «doi n-are» (two people): a small number word with nothing counted after it
_NO_NOUN = set("""n nu are am ai a au e este sunt să sa că ca și si sau dar iar ci dacă daca când cand unde care ce
se s îi ii îl il îmi imi îți iti ne vă va le mă ma te mai doar numai nici""".split())
_NUMBER_LEAD = set("""ora orele la capitolul capitolele versetul versetele psalmul numărul numarul punctul strofa
cu din pe până pana între intre peste doar numai toți toti cei cele celor""".split())


def _covers(text: str, alt: str) -> bool:
    """The other transcript is of these words (at least half of them), not noise or another language."""
    ws = [fold_diacritics(w) for w in re.findall(r"[^\W\d_]{3,}", fix_cedilla(text).lower())]
    other = {fold_diacritics(w)[:4] for w in re.findall(r"[^\W\d_]{3,}", fix_cedilla(alt or "").lower())}
    return len(ws) >= 2 and 2 * sum(w[:4] in other for w in ws) >= len(ws)


def _same_stretch(text: str, alt: str) -> str:
    """The other transcript from the first word it shares with this piece on: it often starts with the end
    of the piece before («nu le imaginăm. | Noi ne pregătim…»), whose «nu» says nothing about this one."""
    first = [fold_diacritics(w)[:4] for w in re.findall(r"[^\W\d_]{3,}", fix_cedilla(text).lower())][:3]
    for m in re.finditer(r"[^\W\d_]{3,}", fix_cedilla(alt or "").lower()):
        if fold_diacritics(m.group(0))[:4] in first:
            head = re.search(r"[^.?!]*$", alt[:m.start()]).group(0)      # «Nu doar că» of the same sentence stays
            return head + alt[m.start():]
    return ""


def _loose_numbers(src: str) -> set[int]:
    """Values of a Romanian piece that prove nothing when the English lacks them."""
    out: set[int] = set()
    for m in _VERSE_NO.finditer(src):
        out |= {int(x) for x in m.groups() if x}
    if re.search(r"\bochii\s+(?:în|in)\s+patru\b", src, re.I):
        out.add(4)                                      # "keep your eyes wide open"
    toks = _toks(src)
    for i in range(len(toks)):
        w = _word(toks, i, "ro")
        if not w or w[1] != "unit" or w[2] or w[0] < 2:
            continue
        prev = toks[i - 1][0].lower() if i else ""
        nxt = toks[i + 1][0].lower() if i + 1 < len(toks) else ""
        if (not nxt or not nxt[0].isalnum() or nxt in _NO_NOUN) and prev not in _NUMBER_LEAD:
            out.add(w[0])
    return out


def _number_diff(src: str, out: str, lang: str, tgt: str, alt: str = "") -> tuple[set[int], set[int]]:
    """(values the translation lost, values it added), without those said otherwise."""
    a, b = numbers(src, lang), numbers(out, tgt)
    lost, added = a - b, b - a
    if not lost and not added:
        return lost, added
    en, ro = (out, src) if lang == "ro" else (src, out)
    of_en, of_ro = (added, lost) if lang == "ro" else (lost, added)      # only in the English / the Romanian
    low, rlow = en.lower(), fix_cedilla(ro).lower()
    of_ro -= {v for w, v in _EN_OTHERWISE.items() if re.search(rf"\b{w}\b", low)}
    if 2 in of_ro and (_YOU_AND_I.search(en) or _NEXT_DAY.search(en)):
        of_ro.discard(2)                                # «noi doi», «a doua zi»
    if 2 in of_en and "both" in low and not _BOTH_COUNTED.search(en) \
            and 2 not in {r["value"] for r in _runs(en, "en")}:
        of_en.discard(2)                                # «atât … cât și», «și … și»
    if 7 in of_en and re.search(r"\b24/7\b", en) and "24" in ro:
        of_en.discard(7)
    if re.search(r"\bzeci\b", rlow):
        of_en.discard(12)                               # «câteva zeci»: "several dozen"
    if re.search(r"\bjum[ăa]tate\b", rlow):
        of_en.discard(30)
    if re.search(r"\bsfert\b", rlow):
        of_en.discard(15)
    if re.search(r"\bp\.?\s?m\b", low):               # 3:30 PM: «15:30»
        for h in [h for h in of_en if h < 12 and h + 12 in of_ro]:
            of_en.discard(h)
            of_ro.discard(h + 12)
    if lang == "ro" and lost:
        lost -= _loose_numbers(src)
        if lost and _covers(src, alt):                  # «o mie viitoare» where the other one heard «mânie»
            lost &= numbers(alt, "ro") | {int(x) for x in re.findall(r"\d+", alt)}
    return lost, added


# English that says a Romanian «nu» without "not", and the other way round
_EN_UNABLE = re.compile(r"\b(?:unable|fail(?:s|ed|ing)?\s+to|impossible|refus(?:e|es|ed|ing)|disagree\w*|"
                        r"without|of your own free will)\b", re.I)
_RO_WITHOUT = re.compile(r"\bf[ăa]r[ăa]\b", re.I)
_ESCAPES = re.compile(r"\b(?:îmi|imi|mi-a|ne|ne-a|i-a|îi)\s+sc[ăa]p(?:ă|a|at)\b.{0,12}\b(?:numele|cuvântul|titlul|acum)\b"
                      r"|\bam\s+uitat\b", re.I)
_CANT_REMEMBER = re.compile(r"\b(?:can't|cannot|can not|don't|do not|couldn't)\s+(?:quite\s+)?(?:remember|recall)\b", re.I)
_ONLY = re.compile(r"\b(?:nothing|no one|nobody|none|no other)\b[^.?!;]{0,40}?\b(?:but|except|than)\b|"
                   r"(?:\bnot|\bnever|\bcannot|n't)\b[^.?!;]{0,60}?\b(?:except|other than|otherwise than|but only|than)\b",
                   re.I)


# 2026-12-27, 18:44:23: «nu stăm în fața unui zid… nu avem un mijlocitor între noi și Dumnezeu, Domnul Isus
# Hristos» → "we do not have an intercessor". Checked on the recording: «nu avem» with no pause after «nu», a
# rhetorical "do we not have…"; the sentence names Him, so we have one. (Heb 4:15 «nu avem un Mare Preot care
# să n-aibă milă» is the verse's own double negative.)
_WE_HAVE_HIM = re.compile(r"\bnu\s+avem\s+(?:noi\s+)?(un\s+)?(mijlocitor|m[âa]ntuitor|mare\s+preot|avocat|ap[ăa]r[ăa]tor)\b"
                          r"(?!\s+(?:care\s+s[ăa]\s+n|alt|dec[âa]t))(?=[^.?!]*\b(?:Isus|Iisus|Hristos|Cristos)\b)", re.I)


def _negation_explained(src: str, out: str, lang: str, src_not: bool, alt: str = "") -> bool:
    """A "not" on one side only that is no reversal: said with other words, or a «nu» the other recogniser
    did not hear in the same words (its transcript has the sense the translation has)."""
    en, ro = (out, src) if lang == "ro" else (src, out)
    en = en.replace("\u2019", "'")
    ro_not = src_not if lang == "ro" else not src_not
    if ro_not and _WE_HAVE_HIM.search(ro):
        return True
    if ro_not:
        if _EN_UNABLE.search(en) or (_RO_WITHOUT.search(ro) and not negated(re.sub(
                r"\bf[ăa]r[ăa]\b(?:\W+\w+){0,3}?\W+n(?:iciun|icio|ici|imic|imeni)\b", " ", ro, flags=re.I), "ro")):
            return True
    else:
        if _RO_WITHOUT.search(ro):                      # "not knowing the answer": «fără să știe»
            return True
        if _ESCAPES.search(ro) and not negated(_CANT_REMEMBER.sub(" ", en), "en"):
            return True
        if re.search(r"\bdec[âa]t\b", ro, re.I) and not negated(_ONLY.sub(" ", en), "en"):
            return True                                 # «nu … decât»: "nothing but", "not … except"
    if lang != "ro" or not _covers(src, alt):
        return False
    return negated(alt if src_not else _same_stretch(src, alt), "ro") != src_not


_CLAUSE_RO = re.compile(r"[,;:.!?]|\b(?:ce|care|că|dar|iar|ci|pentru|fiindcă|dacă|când|unde|cum|să)\b", re.I)
_CLAUSE_EN = re.compile(r"[,;:.!?]|\b(?:what|that|which|who|but|because|for|if|when|where|how|to)\b", re.I)


def reversed_clause(src: str, out: str) -> bool:
    """«Ne e frică de ce nu înțelegem.» → "We are not afraid of what we do not understand.": both say
    "not", but the first clause of the Romanian does not (2026-12-27; «ne» read as «nu»)."""
    x, y = _CLAUSE_RO.split(fix_cedilla(src).strip(), maxsplit=1), _CLAUSE_EN.split(out.strip(), maxsplit=1)
    if len(x) < 2 or len(y) < 2 or not re.match(r"\W*(?:ne|ni)\b", x[0], re.I) or len(x[0].split()) < 3:
        return False

    def count(s, lang):
        for pat in _TAGS[lang]:
            s = pat.sub(" ", s.replace("\u2019", "'"))
        return sum(w in _NEG[lang] or (lang == "en" and w.endswith("n't"))
                   for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", s.lower()))
    return not negated(x[0], "ro") and negated(y[0], "en") and count(out, "en") > count(src, "ro")


# --- the guard ---------------------------------------------------------------------------------
def mismatches(src: str, out: str, lang: str, tgt: str, alt: str = "") -> dict:
    """What differs between a source phrase and its translation (empty: nothing). `alt`: the other
    recogniser's transcript of the same audio."""
    issues = {}
    lost, added = _number_diff(src, out, lang, tgt, alt)
    if lost or added:
        issues["numbers"] = {"source": sorted(numbers(src, lang)), "translation": sorted(numbers(out, tgt))}
    if lang == "ro" and tgt == "en" and invented_god(src, out):
        issues["god"] = True
    if lang == "ro" and tgt == "en" and _ASKS_PRAYER.search(src) and not _PRAY_EN.search(out):
        issues["pray"] = True                               # «să se roage» → "must be careful" (2026-12-27)
    na, nb = negated(src, lang), negated(out, tgt)
    if lang == "ro" and nb and not na and _CI.search(fix_cedilla(src)):
        nb = na                                         # «X ci Y» = not X but Y: the "not" is the source's
    if na != nb and not ambiguous_negation(src if lang == "ro" else out, "ro") \
            and not _negation_explained(src, out, lang, na, alt):
        issues["negation"] = {"source": na, "translation": nb}
        if na and lang == "ro" and tgt == "en" and tag_only(out):
            issues["negation"]["tag"] = True            # "I defeated them…, didn't I?" for «n-a învins…, nu?»
        if na and lang == "ro" and (s := initial_n(src)):
            issues["negation"]["initial"] = s           # «N-am fost în gândul meu» → "I was in my thoughts"
    elif na and nb and lang == "ro" and tgt == "en" and (q := question_for_statement(src, out)):
        issues["negation"] = {"source": True, "translation": "question", "sentence": q}
    elif na and nb and lang == "ro" and tgt == "en" and reversed_clause(src, out):
        issues["negation"] = {"source": False, "translation": True, "clause": True}
    elif na and nb:
        # both say "not" somewhere, but one sentence lost its own: «n-are valoare. Soția a murit, n-a
        # putut…» → "have value. His wife died, and he couldn't…" (2026-11-08 evening, idea 35).
        # Compared sentence by sentence only when both have the same number of sentences.
        sa, sb = _sentences(src), _sentences(out)
        if len(sa) == len(sb) > 1:
            for x, y in zip(sa, sb):
                nx, ny = negated(x, lang), negated(y, tgt)
                if nx != ny and not ambiguous_negation(x if lang == "ro" else y, "ro") \
                        and not _negation_explained(x, y, lang, nx, alt):
                    issues["negation"] = {"source": nx, "translation": ny, "sentence": x}
                    break
    if lang == "ro" and tgt == "en":
        issues.update(coverage(src, out))
        if lord_is_sir(src, bare_lord(lord_gentleman(out, src), src)):   # what the text fix after this leaves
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
         "isus": "Jesus", "hristos": "Christ", "amin": "Amen",
         # "through grace, through har": «prin grație, prin har», where the glossary's "har = grace" was in the
         # prompt but "grace" was already taken by «grație» (2026-12-27; "this har of God", 12-20)
         "har": "grace", "harul": "the grace", "harului": "grace"}
_LEFT_RE = re.compile(r"\b(?P<the>the\s+)?(?P<w>Domnul|Domnului|Doamne|Dumnezeu|Dumnezeului|Isus|Hristos|Amin|[Hh]ar(?:ul(?:ui)?)?)\b")
_SPUN = re.compile(r"^\W*[Ss]pun\b,?\s*(?=\S)")


def romanian_words_left(out: str, src: str) -> str:
    """The God words the translator left in Romanian, in English. A surname after «Domnul» (Mr. …) or a
    word the Romanian does not have stays."""
    if _SPUN.match(out) and re.match(r"\W*spun\b", src, re.I):      # «predicatorii… | spun, acesta este…»: "spun, this
        out = _SPUN.sub("they say, ", out)                        # is": an English word too, so not caught (2026-12-27)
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
        if w.lower() == "harul" and (m.group("the") or re.search(r"\b(?:this|that|his|your|my|our|their)\s+$", o[:m.start()], re.I)):
            new = f"{m.group('the') or ''}grace"
        elif w.lower() == "har" and m.group("the"):
            new = "the grace"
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


_GENTLEMAN = re.compile(r"\b(the\s+)?gentlem[ae]n(['’]s?)?(?!\s+(?:and\s+ladies|from|named|who))", re.I)


def bare_lord(out: str, src: str) -> str:
    """"The advice of the gentleman" for «Sfatul Domnului», "thank the gentleman" for «să-i mulțumim
    Domnului» (4 lines in three weeks to 2026-12-27): a bare capital «Domnul / Domnului» is the Lord."""
    if not _GENTLEMAN.search(out) or _DOMNUL_MAN.search(src) or not re.search(r"\bDomnul(?:ui)?\b", src) \
            or re.search(r"\b[Dd]omn(?:i|ii|ilor|ule)\b", src):
        return out

    def sub(m):
        the = "The" if m.group(0)[:1].isupper() else "the"
        return f"{the} Lord" + ("'s" if m.group(2) else "")
    return _GENTLEMAN.sub(sub, out)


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


# «da, dar n-ai vrea să treci la viață din belșug.» (2026-12-27, a full stop for the "?") → "you wouldn't want to
# move into a life of abundance": after dar / da / și / oare, or with «tu», it invites. A bare «N-ai vrea să faci
# parte din Laodiceea» stays a statement (2026-11-15, question_for_statement).
_INVITES = re.compile(r"(?:\b(?:dar|da|și|oare)\b[\s,]+(?:n-a(?:i|ți)\s+vrea|nu\s+(?:ți|v)-ar\s+plăcea|nu\s+vr(?:ei|eți))\s+(?:și\s+)?(?:tu\s+)?"
                      r"(?:să|ca)\b|\bn-a(?:i|ți)\s+vrea\s+(?:și\s+)?(?:tu|voi)\s+să\b)[^.?!]*", re.I)
_NUI_ASA = re.compile(r"\bnu-i a[șs]a\s+c[ăa]\b|\bnu\s+e(?:ste)?\s+a[șs]a\s+c[ăa]\b", re.I)


_NATIVITY = re.compile(r"\b(?:Betleem\w*|iesle\w*|ciobani\w*|magi\w*|turm\w*|oștir\w*\s+cerească|Crăciun\w*|colind\w*|staul\w*|"
                       r"prunc\w*|naștere\w*|îngeri\w*|îngerul|vestea\s+bun\w*)\b", re.I)
_SHEPHERDS = re.compile(r"\bpăstori(?:i|lor)?\b", re.I)
_EMANUEL = re.compile(r"\bEmm?anuel\b(?=.*\b(?:Hristos|Dumnezeu|Isus|tălm[ăa]cit)\b)|\b(?:Hristos|Isus|Dumnezeu|numele)\b.*\bEmm?anuel\b", re.S)
_USE_IT = re.compile(r"\b(?:cer\w*|dă-n\w*|dea|darul?|bani\w*|timpul?|lucr\w*)\b.*\bsă-l\s+folosi\w*", re.I | re.S)
_ASKS_PRAYER = re.compile(r"\bse\s+roag[ăe]\b", re.I)
_PRAY_EN = re.compile(r"\b(?:pray|prayer|praying|prays|prayed|prayers|ask|asks|asking|asked|plead\w*|beg\w*|interced\w*|implor\w*|beseech\w*)\b", re.I)


def notes(text: str, lang: str, prev: str = "") -> list[str]:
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
    if m := _INVITES.search(t):
        out.append("«" + m.group(0).strip(" ,") + "» is a question that invites: \"wouldn't you like to …?\", also "
                   "without a question mark; never \"you wouldn't want to\".")
    if _WE_HAVE_HIM.search(t):
        out.append("«nu avem un …» is rhetorical here: the sentence names Christ, so we have Him. Write \"we have a "
                   "…\", never \"we do not have\".")
    if _SHEPHERDS.search(t) and _NATIVITY.search(f"{prev} {t}"):
        out.append("«păstorii» here are the shepherds of the Christmas story, never pastors.")
    if _EMANUEL.search(t):
        out.append("«Emanuel» here is the title of Christ: Immanuel.")
    if _USE_IT.search(t):
        out.append("«să-l folosim» is about the thing asked for or given: use it, never use Him.")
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
    elif neg is not None and neg.get("clause"):
        parts.append("Only the second part of the source is negative. In the first part «ne» means \"us / we\", it is "
                     "not a negation («ne e frică» = we are afraid): write no \"not\" there.")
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
    if issues.get("pray"):
        parts.append("«se roagă / să se roage» means to pray: the English must say pray.")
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
    return "people" in issues or "numbers" in issues or _invented_not(issues) or bool(neg.get("tag")) or bool(neg.get("initial")) \
        or bool(neg.get("sa_nu"))


_BAD_DIGIT = re.compile(r"(?<![\d:.,])\b(\d+)\s+(?:there|what|that|which|give|gives|of the|is|are|the|this|and what)\b", re.I)


def worse(again: str, first: str, src: str) -> bool:
    """A retry that is no better than the answer it would replace: it ends on a digit, or has one standing
    where no number can («… into confrontation, 2 there is no.», "and 9 what God has given them",
    "life 9 with Christ"), and the first answer did not. The retry's source has its numbers as digits."""
    def bad(s):
        for m in _BAD_DIGIT.finditer(s):
            before = s[:m.start()].rstrip().rsplit(" ", 1)[-1].lower()
            if before.strip(",") not in ("verse", "verses", "chapter", "at", "until", "to", "in", "psalm", "through", "and") \
                    or before.endswith(","):
                return True
        tail = re.search(r"(\w+)?\W*\b(\d+)\W*$", s)
        if tail and not re.search(r"\d\W*$", src) and (tail.group(1) or "").lower() not in (
                "verse", "verses", "chapter", "psalm", "at", "until", "to", "than", "number", "and"):
            return True
        return "(ly)" in s
    return bad(again) and not bad(first)


def check(tr, src: str, out: str, lang: str, tgt: str, gloss=None, fallback=None, names=None, prev: str = "",
          common=frozenset(), alt: str = "", bible_names=None) -> tuple[str, dict]:
    """Compare numbers and negations of `src` and its translation `out`. On a mismatch,
    translate again: (1) without context, number words as digits; (2) the same with a note
    naming the problem (Gemma); (3) with `fallback` (NLLB: literal), only for numbers or a
    "not" the translation invented. The first version that matches is kept. If none does, an
    invented "not" takes the fallback's version (never the reversed meaning of the first),
    anything else the first. Returns (translation, log fields): {} when all agreed, else {"guard": {"issues",
    "kept": "first"|"retry"|"note"|"fallback", "first"|"retry"|"tries"}}.
    `alt`: the other recogniser's transcript; a number or "not" it did not hear is no reason to retry."""
    if not out.strip() or re.findall(r"\w+", src.lower()) == re.findall(r"\w+", out.lower()):
        return out, {}                                  # nothing, or the source echoed (a quote)

    def find(o):
        iss = mismatches(src, o, lang, tgt, alt)
        if names and lang == "ro" and tgt == "en":      # idea 39: a saved name nobody said
            bad = invented_names(src, o, names, prev, common)
            if bad:
                iss["names"] = bad
        if lang == "en" and tgt == "ro":                # idea 13: «Iosif» where the English named no one
            import en_ro
            bad = en_ro.added_people(src, o, prev)
            if bad:
                iss["people"] = bad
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
        if again and "numbers" in issues and worse(again, out, src):
            rec.setdefault("worse", []).append(name)
            return None
        return again if again and not find(again) else None

    # a translator without context (NLLB) gives the same answer to the same text: no point asking
    plain = not (text == src and not hasattr(tr, "context"))
    only_cov = set(issues) <= _COVERAGE                 # coverage alone: one retry, with its note
    got = attempt("retry", lambda: _retranslate(tr, text, lang, tgt, gloss)) if plain and not only_cov else None
    if got is None and ("negation" in issues or "god" in issues or "names" in issues or "lord" in issues or only_cov) \
            and _takes_note(tr, lang, tgt):              # numbers alone: often a false alarm
        got = attempt("note", lambda: _retranslate(tr, text, lang, tgt, gloss, note=_note(issues, src, lang)))
    if got is None and fallback is not None and fallback is not getattr(tr, "trs", {}).get((lang, tgt), tr) \
            and (_fallback_may_fix(issues) or lang == "en"):
        # a fallback with a context of its own (Gemma for English → Romanian) keeps it
        got = attempt("fallback", lambda: _retranslate(fallback, text, lang, tgt, gloss) if hasattr(fallback, "context")
                      else fallback.translate(text, lang, tgt, gloss))
    if got is not None:
        name = next(k for k, v in tries.items() if v == got)
        rec.update(kept=name, first=out)
        if len(tries) > 1:
            rec["tries"] = tries
        return got, {"guard": rec}
    if _invented_not(issues) and tries.get("fallback") and \
            "negation" not in mismatches(src, tries["fallback"], lang, tgt, alt):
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


_NOTHING_THEN = re.compile(r"(^|[.!?,;]\s*)(nimic|nimeni)\s+(?=(?:au|a|am|ați|ai|s-au|s-a|ne-au|ne-a|le-au|i-au)\b)", re.I)


def split_nothing(ro: str, alt: str) -> str:
    """«nimic au confiscat tot» where the other recogniser wrote «nimic. Au confiscat tot.»: two sentences;
    as one it came out "they confiscated nothing" (2026-12-27)."""
    def fix(m):
        if not re.search(rf"\b{m.group(2)}\s*[.!?]", alt or "", re.I):
            return m.group(0)
        return f"{m.group(1)}{m.group(2)}. \0"
    out = _NOTHING_THEN.sub(fix, ro)
    return re.sub("\0(.)", lambda m: m.group(1).upper(), out)


_SMALL_WORD = re.compile(r"\b(doi|două|trei|patru|cinci|șase|șapte|opt|nouă|zece|mie)\b", re.I)


def number_or_word(ro: str, alt: str, known=frozenset()) -> tuple[str, list]:
    """«Există o mie prezentă aici» where the other recogniser heard «mânie» (wrath) → "1,000 present here"
    (2026-12-24): a number word that is a real, longer word there, with the same first and last letters and
    its own letters in order, between the same neighbours. Returns (text, [(heard, fixed)])."""
    if not alt:
        return ro, []
    said, other, fixes = _toks(ro), _toks(alt), []

    def inside(a, b):
        it = iter(b)
        return all(c in it for c in a)

    def key(tok):
        return fold_diacritics(tok[0].lower())
    for i in range(len(said) - 1, -1, -1):
        w, x, y = said[i]
        if not _SMALL_WORD.fullmatch(w):
            continue
        near = {key(t) for t in (said[max(0, i - 1):i] + said[i + 1:i + 2]) if t[0][0].isalpha()}
        for j, (v, _, _) in enumerate(other):
            fv, fw = fold_diacritics(v.lower()), fold_diacritics(w.lower())
            if not (len(fw) < len(fv) <= len(fw) + 3 and fv[0] == fw[0] and fv[-1] == fw[-1] and inside(fw, fv)) \
                    or fv not in known or _word(other, j, "ro"):
                continue
            around = {key(t) for t in other[max(0, j - 1):j] + other[j + 1:j + 2]}
            if near & around and not any(key(t) == fw for t in other):
                ro = ro[:x] + v.lower() + ro[y:]
                fixes.append((w, v.lower()))
                break
    return ro, fixes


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
