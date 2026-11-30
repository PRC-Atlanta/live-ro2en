"""The Romanian recogniser's near-misses of stock church phrases, repaired before translating
(idea 28, 2026-11-29 morning). The phrases are boosted in the beam search (engine.CHURCH_PHRASES),
but a boost does not always win against a closer real word: «Dumnezeu și-a înoit bunătatea» came out
"God has exhausted His goodness", «N-a spus că vrea să neimicească biserica» "he wants to defile the
church", «așa cum stăm închisoare» "as we are in prison", «ocăința» "obedience", «căci îndurarea Lui
ține în viață» lost "forever".

A heard word is replaced only when the words around it say which phrase it is:
  - a boosted phrase of 2+ words whose other words were heard exactly («și-a ___ bunătatea»,
    «stăm ___»), the odd word (or two words run together) sounding nearly the same;
  - a few phrases with a rule of their own, each needing its context: «să neimicească» (a
    subjunctive), «pocăința» heard without its first letter, «în viață» after «ține / rămâne» only
    with the Lord's mercy or will in the piece and no object before «ține» («ne ține în viață» is
    "keeps us alive"), «Mar sera» before or after a time, «hrană tare» only next to «lapte».
A real word with no such context is never touched: «corectă», «cer», «sectorul», «corturi» are
boosted only. Returns the text and [(heard, fixed)]; logged as `phrases_fixed`."""
from __future__ import annotations

import difflib
import re

from names import fold, ro_key

_TOK = re.compile(r"[^\W\d_]+")


def _ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, ro_key(a), ro_key(b)).ratio()


# boosted phrases repaired by their neighbours (engine.CHURCH_PHRASES, the ones where a near-miss
# changes the meaning); each a list of words
PHRASES = ["și-a înnoit bunătatea", "își înnoiește bunătatea", "stăm în picioare", "stați în picioare",
           "ne ridicăm în picioare", "rămâne în picioare", "lovesc în nimeni", "bun venit",
           "slăvit să fie Domnul", "frați și surori", "fraților și surorilor", "vrednic de laudă"]
NEAR = 0.8                      # how close the odd word must sound (ro_key, voicing ignored)


def _inflected(a: str, b: str) -> bool:
    """The same word in another form: a shared start of 4 letters, or all of the shorter one
    («sta» / «stăm», «frații» / «frați»)."""
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return k >= min(4, len(a), len(b))


def _welcome(text: str, win: list) -> bool:
    """«Bun, veniți» as a greeting: at a sentence start, with nothing after it but an end, a comma
    or where they are welcome («la noi», «în casa Domnului», «tuturor»). 10:30:35: "Good, come"."""
    before = text[:win[0].start()].rstrip()
    after = text[win[-1].end():].lstrip()
    return (not before or before[-1] in ".!?") and (
        not after or after[0] in ",.!" or bool(re.match(r"(?:la|în|tuturor|acasă|între)\b", after, re.I)))


def _phrase_fix(text: str, known: set[str]) -> tuple[str, list[tuple[str, str]]]:
    fixes: list[tuple[str, str]] = []
    for phrase in PHRASES:
        want = _TOK.findall(phrase)
        wf = [fold(w) for w in want]
        n = len(want)
        words = list(_TOK.finditer(text))
        i = 0
        while i < len(words):
            done = False
            for m in (n, n - 1):                     # the same number of words, or two run together
                win = words[i:i + m]
                if len(win) < m or m < 1:
                    continue
                hf = [fold(w.group(0)) for w in win]
                if hf == wf:
                    break                            # already right
                gap = text[win[0].start():win[-1].end()]
                if re.search(r"[.!?;:]", gap):
                    continue                         # never across a sentence end
                if m == n:
                    odd = [k for k in range(n) if hf[k] != wf[k]]
                    if len(odd) != 1:
                        continue
                    k = odd[0]
                    heard, right = win[k].group(0), want[k]
                    if len(fold(right)) < 3 or _ratio(heard, right) < NEAR:
                        continue
                    if phrase == "bun venit":            # «Bun, veniți» only as a greeting
                        if not _welcome(text, win):
                            continue
                    elif _inflected(fold(heard), fold(right)) or fold(heard) in known:
                        continue                         # «frații», «slăviți», «stai» (the same word inflected),
                        #                                  or a real word: only an explicit rule replaces it
                else:                                # m = n - 1: one heard word for two phrase words
                    pairs = [(k, fold(want[k]) + fold(want[k + 1])) for k in range(n - 1)]
                    hit = None
                    for k, joined in pairs:
                        rest_h = hf[:k] + hf[k + 1:]
                        rest_w = wf[:k] + wf[k + 2:]
                        h = win[k].group(0)
                        if rest_h == rest_w and _ratio(h, joined) >= NEAR \
                                and _ratio(h, joined) > max(_ratio(h, want[k]), _ratio(h, want[k + 1])):
                            hit = k
                            break
                    if hit is None or fold(win[hit].group(0)) in known:
                        continue                     # «ridicăm», «închisoare» are words (the latter: _RULES)
                a, b = win[0].start(), win[-1].end()
                fixed = " ".join(want) if not text[a:a + 1].isupper() else phrase[:1].upper() + phrase[1:]
                fixes.append((text[a:b], fixed))
                text = text[:a] + fixed + text[b:]
                words = list(_TOK.finditer(text))
                done = True
                break
            i += 1 if not done else n
    return text, fixes


# rules of their own: (pattern, replacement, a context the piece must have or None)
_GOD_CONTEXT = re.compile(r"\b(?:îndurare\w*|bunătate\w*|milă|mila|credincioșie|voia|Cuvântul|Domnul\w*|"
                          r"Dumnezeu\w*|lui Dumnezeu|neprihănire\w*|adevărul|slava)\b", re.I)
_RULES = [
    # «înoit», «înoiește», «înoire»: no Romanian word starts «înoi»; it is «înnoi-»
    (re.compile(r"\b([Îî])noi(?=[a-zăâîșț])"), r"\1nnoi", None),
    # «să neimicească» / «să nimicescă»: the subjunctive of «a nimici»
    (re.compile(r"\b(să\s+(?:o\s+|-o\s+|îl\s+|le\s+|ne\s+|vă\s+)?)n[ei]{1,2}mic(?:e|i)?asc[ăa]\b", re.I), r"\1nimicească", None),
    # «ocăința»: «pocăința» with its first letter lost («căința», remorse, is a word of its own)
    (re.compile(r"(?<![^\W\d_])oc[ăa]in[țt](a|ă|ei)\b", re.I), lambda m: "pocăinț" + m.group(1), None),
    # «stăm închisoare» (as we stand) - after a verb of standing only («în închisoare» is a prison)
    (re.compile(r"\b(stăm|stați|stau|stăteam|stând|stăm\s+cu\s+toții|ne\s+ridicăm|ridicați-vă|rămâne|rămân|rămânem)"
                r"\s+închisoare\b", re.I), r"\1 în picioare", None),
    # «ține / rămâne în viață» for «în veac» (Ps 106:1, 1 Jn 2:17): only about God's mercy / will,
    # and never «ne ține în viață» (keeps us alive)
    (re.compile(r"(?<!\bne )(?<!\bte )(?<!\bîl )(?<!\bvă )(?<!\bmă )(?<!\bîi )(?<!\bo )(?<!\ble )(?<!-l )"
                r"\b(ține|rămâne)\s+în\s+viață\b(?!\s+(?:pe|prin|și\s+pe)\b)", re.I), r"\1 în veac", "god"),
    (re.compile(r"\bîn\s+viață\s+(ține)\b", re.I), r"în veac \1", "god"),
    # «Mar sera», «Marsera», «Marți sera»: Tuesday evening (the prayer meeting)
    (re.compile(r"\bMar(?:ți|ti)?\s*,?\s*sera\b|\bMarsera\b|\bMar\s+seara\b"), "Marți seara", None),
    # «Bine, ar fi toată viața noastră…» (it would be good if…): the recogniser's comma made it "Well, …"
    (re.compile(r"(^\W*|[.!?]\s+)(Bine),\s+(ar\s+(?:fi|trebui))\b"), r"\1\2 \3", None),
    # «hranatare», «hrana tare», and «rana ta(re)» next to «lapte» (1 Cor 3:2, Heb 5:12)
    (re.compile(r"\bhranatare\b", re.I), "hrană tare", None),
    (re.compile(r"\b[hȘ]?ran[aă]\s+ta(?:re)?\b", re.I), "hrană tare", "_milk"),
]


def repair(text: str, known: set[str] = frozenset(), prev: str = "") -> tuple[str, list[tuple[str, str]]]:
    """`known`: folded Romanian dictionary words; `prev`: the piece before (its context counts too)."""
    if not text:
        return text, []
    fixes: list[tuple[str, str]] = []
    around = f"{prev} {text}"
    for pat, rep, need in _RULES:
        if need == "god" and not _GOD_CONTEXT.search(around):
            continue
        if need == "_milk" and not re.search(r"\blapte\b|\bhrană\b", around, re.I):
            continue

        def sub(m, rep=rep):
            new = rep(m) if callable(rep) else m.expand(rep)
            if new != m.group(0):
                fixes.append((m.group(0), new))
            return new
        text = pat.sub(sub, text)
    text, more = _phrase_fix(text, known)
    return text, fixes + more
