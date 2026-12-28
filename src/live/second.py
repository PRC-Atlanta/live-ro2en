"""The multilingual recogniser as a second opinion on the Romanian one, word by word (idea 44, 2026-12-27
evening: «perii taului» where it had «capului», "your days"; «are nevoie de Dumnezeu» where it had «are
nevoie Dumnezeu», "people need God" for "God needs people"). It is much the weaker recogniser, so it only
counts where the first one wrote no Romanian word.

A note to the translator where the two differ on a little word next to «Dumnezeu / Domnul» was counted too
(2026-12-28, all logs): 131 of 17,362 pieces, one of them better for it, several worse («Dumnezeu ne
vorbește» | «Dumnezeu nu vorbește»): not built; the one phrase is a rule in phrase_repair.py."""
from __future__ import annotations

import difflib
import re

import spelling
from langid import looks_romanian, score as lang_score
from names import fold, ro_key

_TOK = re.compile(r"[^\W\d_]+")
SOUNDS = 0.6                    # how alike the two words must sound


def _pairs(ro: str, multi: str):
    a, b = list(_TOK.finditer(ro)), list(_TOK.finditer(multi))
    fa, fb = [fold(m.group(0)) for m in a], [fold(m.group(0)) for m in b]
    return a, b, fa, fb, difflib.SequenceMatcher(None, fa, fb, autojunk=False).get_opcodes()


def swap(ro: str, multi: str, lex: dict, names=frozenset(), spelled=spelling.romanian) -> tuple[str, list[tuple[str, str]]]:
    """`ro` with each word that is no Romanian word (nor English, nor a name) replaced by the other
    recogniser's word in the same place, when that is one and sounds like it. Not when they share their first
    five letters («misionași»: the translator reads through a wrong ending)."""
    if not ro.strip() or not multi.strip() or lang_score(multi) <= 0:
        return ro, []
    a, b, fa, fb, ops = _pairs(ro, multi)
    maybe = []
    for tag, i, i2, j, j2 in ops:
        if tag != "replace" or i2 - i != 1 or j2 - j != 1:
            continue
        w, v, was, new = fa[i], fb[j], a[i].group(0), b[j].group(0)
        starts = i == 0 or re.search(r"[.!?:]\s*$", ro[:a[i].start()])
        if len(w) < 3 or len(v) < 4 or len(w) - len(v) > 2 or w[:5] == v[:5] or w.startswith("binecu") or w in lex["ro"] or w in lex["en"] or w in lex["names"] or w in names \
                or v in lex["names"] or v in names or was[:1].isupper() and not starts \
                or difflib.SequenceMatcher(None, ro_key(w), ro_key(v)).ratio() < SOUNDS:
            continue
        maybe.append((i, was, new[:1].lower() + new[1:]))
    if not maybe:
        return ro, []
    is_word = spelled([x for _, was, new in maybe for x in (was.lower(), new)])
    if is_word is None:
        return ro, []
    out, fixes, last = [], [], 0
    for i, was, new in maybe:
        if is_word[was.lower()] or not is_word[new]:
            continue
        if was[:1].isupper():
            new = new[:1].upper() + new[1:]
        out.append(ro[last:a[i].start()] + new)
        last = a[i].end()
        fixes.append((was, new))
    return "".join(out) + ro[last:], fixes
