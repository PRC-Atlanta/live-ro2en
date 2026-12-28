"""English → Romanian around NLLB (docs/translation_ideas.md, ideas 13 and 41; the English sermon of
2026-12-06 evening). `before` rewrites the English NLLB is given (Bible people in their Romanian
spelling, "the spirit" that is the Holy Spirit, idioms NLLB takes word by word); `after` corrects its
Romanian by what the English said. Both see the pieces just before (`prev`), because "It's the one that
gave him strength" only names the Spirit a sentence earlier."""
from __future__ import annotations

import csv
import functools
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import gate                                              # noqa: E402
import names as namelist                                 # noqa: E402
from textnorm import fold_diacritics                     # noqa: E402

PERSONS = pathlib.Path(__file__).resolve().parents[2] / "data" / "bible_persons.csv"
_CAP = re.compile(r"\b[A-Z][a-z]+(?:-[A-Z][a-z]+)?\b")


# --- Bible people (idea 41) -------------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def persons() -> dict[str, tuple[str, bool]]:
    """English name (folded) -> (its name in Cornilescu, whether people in the church have it too)."""
    with open(PERSONS, encoding="utf-8", newline="") as f:
        return {r["en"].lower(): (r["ro"], r["church"] == "y") for r in csv.DictReader(f)}


# the English recogniser's way of hearing a rare name ("Masak and Ebenego", "Bazalel"): by sound, only for
# long names nobody in the church has, and never for an English word or another name
_RARE = [k.capitalize() for k in ("bezalel", "shadrach", "meshach", "abednego", "nebuchadnezzar", "belshazzar",
                                  "melchizedek", "mephibosheth", "jehoshaphat", "habakkuk", "methuselah",
                                  "zephaniah", "bathsheba", "nicodemus", "zacchaeus", "mordecai")]
_HEARD_AS = {"masak": "Meshach", "meshak": "Meshach", "mishak": "Meshach", "ebenego": "Abednego",
             "abendego": "Abednego", "shadrak": "Shadrach", "bazalel": "Bezalel", "bezaleel": "Bezalel"}
_PERSON_BEFORE = re.compile(r"\b(?:brother|sister|pastor|uncle|aunt|mr|mrs|miss|cousin|grandpa|grandma|"
                            r"(?:my|our|his|her|your|their)\s+(?:\w+\s+)?(?:wife|husband|son|daughter|friend|cousin|"
                            r"nephew|niece|brother|sister|pastor|kids|children)s?|name\s+is|named|call\s+me)\.?,?\s+$", re.I)


def _near_rare(word: str) -> str | None:
    """The rare Bible name `word` was heard for, or None."""
    w = word.lower()
    if w in _HEARD_AS:
        return _HEARD_AS[w]
    lex = gate.lexicon()
    if len(w) < 6 or w in lex["en"] or w in lex["names"] or w in persons():
        return None
    near = [(namelist._sounds_ratio(word, n), n) for n in _RARE if n[0] == word[0]]
    r, n = max(near, default=(0, None))
    return n if r >= 0.8 else None


def _protected(names) -> set[str]:
    return {fold_diacritics(w.lower()) for n in names or () for w in re.findall(r"[^\W\d_]+", n) if len(w) >= 3}


def bible_names(text: str, names=(), prev: str = "") -> str:
    """The English with its Bible people spelled as in the Romanian Bible ("Paul, just the same." →
    "Pavel, just the same."), which NLLB then declines («scrisoarea lui Pavel»). Never one of today's or
    the saved names, a name with a surname ("Paul Costea"), or one after brother / sister / my wife…;
    a list of names with one that is not in the Bible is people of the church."""
    if not _CAP.search(text):
        return text
    table, keep, lex = persons(), _protected(names), gate.lexicon()
    exact = {w for n in names or () for w in re.findall(r"[^\W\d_]+", n)}
    # a saved «Ștefan Negoiță» must not keep the Bible's "Stefan" without its ș: the same name, better spelled
    keep -= {k for k, (ro, _) in table.items() if ro in exact and fold_diacritics(ro.lower()) == k}
    words = list(_CAP.finditer(text))
    is_bible = lambda w: w.lower() in table or w.lower() in _HEARD_AS    # noqa: E731
    plain = lambda w: w.lower() in lex["en"] and w.lower() not in lex["names"]   # noqa: E731
    inner = [m.group(0) for m in words if m.start()]
    if text.count(",") >= 2 and len(words) >= 3 and \
            any(fold_diacritics(w.lower()) in keep or not (is_bible(w) or plain(w) or _near_rare(w)) for w in inner):
        return text
    out, last, prev_cap, rare = [], 0, None, {w for w in _CAP.findall(prev) if _near_rare(w)}
    for i, m in enumerate(words):
        w, low = m.group(0), m.group(0).lower()
        new = None
        nxt = words[i + 1] if i + 1 < len(words) else None
        joined_next = nxt is not None and text[m.end():nxt.start()] == " " and not plain(nxt.group(0)) \
            and not is_bible(nxt.group(0))
        joined_prev = prev_cap is not None and text[prev_cap.end():m.start()] == " " \
            and not plain(prev_cap.group(0)) and not is_bible(prev_cap.group(0))
        if fold_diacritics(low) not in keep:
            near = _near_rare(w)
            if near is None and len(w) >= 5 and low not in table and low not in lex["en"]:
                near = next((_near_rare(r) for r in rare if r.lower().startswith(low)), None)   # "Bazal" after "Bazalel"
            if near:
                new = table[near.lower()][0]
                rare.add(w)
            elif low in table:
                ro, church = table[low]
                person = church and (joined_next or joined_prev or _PERSON_BEFORE.search(text[:m.start()]))
                new = None if person else ro
        if new and new != w:
            out.append(text[last:m.start()] + new)
            last = m.end()
        prev_cap = m
    return "".join(out) + text[last:]


# --- the Holy Spirit (idea 13) ------------------------------------------------------------------------------
_GOD_EN = re.compile(r"\b(?:God|Lord|Jesus|Christ|Holy\s+Spirit|Spirit)\b")
HOLY = re.compile(r"\b(?:Holy\s+(?:Spirit|Ghost)|Spirit\s+of\s+(?:God|the\s+Lord|Christ|truth)|(?:the|his|your)\s+Spirit)\b")
# "the spirit" / "this spirit" / "his spirit", not "the spirit of fear", "the spirit of this holiday"
_SPIRIT_LOW = re.compile(r"\b(the|this|that|his|your)\s+spirit(?P<s>['’]s)?\b(?!\s+of\s+(?!God\b|the\s+Lord\b|Christ\b|truth\b))", re.I)
_OTHER_SPIRIT = re.compile(r"\b(?:evil|unclean|human|own|broken|contrite|man['’]s|wrong|bad|dumb|same)\s+spirits?\b|\bspirits\b", re.I)
_MAN_SPIRIT = re.compile(r"\b(?:soul|body|mind)\b[^.]{0,20}\bspirit\b|\bspirit\b[^.]{0,20}\b(?:soul|body)\b", re.I)


def holy_spirit(text: str, prev: str = "") -> bool:
    """The piece's "spirit" is the Holy Spirit: named so, or «the spirit» with God or the Holy Spirit
    in this piece or the ones just before."""
    if _OTHER_SPIRIT.search(text) or _MAN_SPIRIT.search(text):
        return bool(re.search(r"\bHoly\s+(?:Spirit|Ghost)\b", text))
    if HOLY.search(text):
        return True
    if re.search(r"\bthe\s+Spirit\b", text):
        return True
    return bool(_SPIRIT_LOW.search(text) and (HOLY.search(prev) or _GOD_EN.search(text) or _GOD_EN.search(prev)))


# --- one-word replies (idea 34) and the Lord's names alone (idea 13) -----------------------------------------
# NLLB answers a bare word with a film line: "Okay." → «Bine, să mergem.» 13 times in one evening, "Yeah." →
# «Da, e în regulă.», "No." → «Nu, nu.», "Oh." → «Oh, nu.» (2026-12-22); "Jesus." → «Doamne!» (2026-12-25)
_REPLY = {"okay": "bine", "ok": "bine", "alright": "bine", "yeah": "da", "yes": "da", "yep": "da", "yup": "da",
          "no": "nu", "nope": "nu", "oh": "oh", "amen": "amin", "hallelujah": "aleluia", "alleluia": "aleluia",
          "jesus": "Isus", "christ": "Hristos", "hey": "hei", "hello": "bună"}
_REPLY_TOK = re.compile(r"[A-Za-z']+|[^A-Za-z']+")


def reply(text: str) -> str | None:
    """The Romanian of a sentence made only of such words ("Yeah, okay." → «Da, bine.»), or None."""
    t = re.sub(r"\ball\s+right\b", "alright", text.strip(), flags=re.I)
    words = re.findall(r"[A-Za-z']+", t)
    if not words or len(words) > 6 or re.search(r"\d", t) or any(w.lower() not in _REPLY for w in words):
        return None
    out = "".join(_cap(p, _REPLY[p.lower()]) if p[0].isalpha() else p for p in _REPLY_TOK.findall(t))
    return out[:1].upper() + out[1:]


_NOT_EN = re.compile(r"\b(?:no|not|never|none|nothing|nobody|nor|neither|cannot|without|nope)\b|n't\b", re.I)


def drop_added(src: str, out: str) -> str:
    """The tail NLLB adds to a short sentence that opens with such a word: «Bine, să mergem.», «Da, e în
    regulă», a second «nu»; and a «nu» the English has not («Maria, nu.» for "Maria.")."""
    o = out
    if not re.search(r"\b(?:go|going|goes|move|leave|come)\b", src, re.I):
        o = re.sub(r"\b([Bb]ine|[Dd]a|[Oo]h)\s*,\s*(?:hai\s+)?să\s+mergem\b", r"\1", o)
    if not re.search(r"\b(?:okay|ok|fine|all\s+right|alright|good|correct)\b", src, re.I):
        o = re.sub(r"\b([Dd]a|[Bb]ine|[Oo]h)\s*,\s*(?:este|e|totul\s+e)\s+(?:în\s+regulă|bine)\b", r"\1", o)
    said = len(_NOT_EN.findall(src))
    if said <= 1 and re.match(r"^\W*no\b", src, re.I):
        o = re.sub(r"^(\W*[Nn]u)\s*,\s*nu\b(?=\s*(?:[.!?,]|$))", r"\1", o)
    if said == 0 and len(src.split()) <= 4:
        o = re.sub(r"(?<=\w)\s*,\s*nu\s*(?=[.!?]*\s*$)", "", o)
    return o


def added_people(src: str, out: str, prev: str = "") -> list[str]:
    """Bible people in the Romanian that the English never named: "he called his name." → «i-a dat numele de
    Iosif.» (2026-12-25, the child was Jesus). The Lord's names are not counted ("he" for Him is Isus)."""
    said = {fold_diacritics(w.lower()) for w in re.findall(r"[^\W\d_]+", f"{prev} {src}")}
    known = {ro: en for en, (ro, _) in persons().items()}
    bad = []
    for w in re.findall(r"[A-ZĂÂÎȘȚ][^\W\d_]+", out):
        en = known.get(w)
        if en and en != "jesus" and w not in bad and not {ro_en for ro_en, (r, _) in persons().items() if r == w} & said \
                and fold_diacritics(w.lower()) not in said and w.lower() not in ("isus", "hristos", "domnul"):
            bad.append(w)
    return bad


# "is to not have God participate" → «să nu avem parte de Dumnezeu» (to have no share of God, 2026-12-25)
_TO_NOT = re.compile(r"\bto\s+(not|never)\s+(?!only\b|just\b|to\b|the\b|a\b|an\b)(?=[a-z]+\b)", re.I)


_N = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
      "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred").replace(" ", "|")
_BARE_NUMBER = re.compile(rf"^\W*(?:\d{{1,3}}|(?:{_N})(?:[-\s](?:{_N}))?)[.]?\W*$", re.I)


def before(text: str, names=(), prev: str = "") -> str:
    """The English sentence as NLLB should read it."""
    t = text
    # "verse 50 and 52" | "fifty-two. And to Joseph were born": the verse, not «52 de ani»
    if _BARE_NUMBER.match(t) and re.search(r"\bverses?\b", prev, re.I):
        t = "Verse " + t[:1].lower() + t[1:]
    t = _TO_NOT.sub(lambda m: f"{m.group(1)} to ", t)
    if holy_spirit(t, prev):
        t = _SPIRIT_LOW.sub(lambda m: f"{m.group(1)} Spirit{m.group('s') or ''}", t)
    # "shed his past" → «își pierde trecutul» (loses), «să ne dăm viața trecutului»
    t = re.sub(r"\b(shed|sheds|shedding)\s+(?:\w+\s+)?(his|her|our|my|your|their)\s+past\b",
               lambda m: {"shed": "leave", "sheds": "leaves", "shedding": "leaving"}[m.group(1).lower()]
               + f" {m.group(2)} past behind", t, flags=re.I)
    return bible_names(t, names, prev)


# --- the Romanian ---------------------------------------------------------------------------------------------
def _cap(word: str, new: str) -> str:
    return new[:1].upper() + new[1:] if word[:1].isupper() else new


_DUH = {"spiritul": "Duhul", "spiritului": "Duhului", "spirit": "Duh"}
_VENER = {"venerez": "mă închin", "venerezi": "te închini", "venerează": "se închină", "venerăm": "ne închinăm",
          "venerați": "vă închinați", "adorăm": "ne închinăm", "adorați": "vă închinați"}
_ASK = {"întrebăm": "cerem", "întreb": "cer", "întrebați": "cereți", "întrebe": "ceară", "întreabă": "cere",
        "întrebi": "ceri"}
_APART = {"separat": "pus deoparte", "separată": "pusă deoparte", "separați": "puși deoparte", "separate": "puse deoparte"}
# never Romanian words: NLLB's plain-ASCII Romanian («o singura trecere … ani de tacere»)
_ASCII = {"si": "și", "tacere": "tăcere", "asa": "așa", "fara": "fără", "daca": "dacă", "dupa": "după",
          "catre": "către", "cand": "când", "atat": "atât", "inca": "încă", "imi": "îmi", "iti": "îți", "isi": "își",
          "toti": "toți", "multi": "mulți", "pamant": "pământ", "sfant": "sfânt", "cuvant": "cuvânt",
          "putin": "puțin", "astazi": "astăzi", "marturie": "mărturie", "inteles": "înțeles", "esti": "ești",
          "stiu": "știu", "stii": "știi", "vorbesti": "vorbești"}
_ASCII_RE = re.compile(r"\b(" + "|".join(_ASCII) + r")\b", re.I)


def after(src: str, out: str, prev: str = "") -> str:
    """NLLB's Romanian, corrected by the English `src` (and the pieces before it)."""
    o = out
    if not o:
        return o
    has = lambda p: re.search(p, src, re.I)              # noqa: E731
    o = drop_added(src, o)
    if has(r"\ball\s+hail\b"):                          # «toată grindina» (hailstones), «toate zăpadă» (2026-12-22)
        o = re.sub(r"\b(?:(?:în|la|că)\s+)?(?:toată|toate|tot|totul)\s+(?:grindina|grindină|zăpada|zăpadă|salut\w*)\b", "slavă", o,
                   flags=re.I)
        o = re.sub(r"^slavă", "Slavă", o)
    around = f"{prev} {src}"
    # the Holy Spirit: Duhul, never spiritul; He, never she
    o = re.sub(r"\b([Ss])pirit(ul|ului)?\s+Sfânt(ului)?\b",
               lambda m: "Duh" + (m.group(2) or "") + " Sfânt" + (m.group(3) or ""), o)
    if holy_spirit(src, prev):
        mixed = re.search(r"\ba\s+spirit\b|\bspirit\s+of\s+(?!God|the\s+Lord|Christ|truth)", src, re.I)
        o = re.sub(r"\b(spiritului|spiritul|spirit)\b(?!\s+de\b)" if not mixed else r"\b(spiritului|spiritul)\b(?!\s+de\b)",
                   lambda m: _DUH[m.group(1).lower()], o, flags=re.I)
        o = re.sub(r"\bprin\s+Duhul\s+său\b", "prin Duhul Său", o)
    spirit_near = HOLY.search(src) or holy_spirit(src, prev)
    if not spirit_near and has(r"^\W*(?:and\s+)?it(?:'s)?\b"):     # "It helped him…" after the Spirit's sentence
        spirit_near = re.search(r"\b(?:Spirit|spirit|advocate|comforter)\b", re.split(r"(?<=[.!?])\s+", prev.strip())[-1])
    if spirit_near and has(r"\bit\b|\bit's\b|\bthe\s+one\b|\bthe\s+(?:holy\s+)?spirit\b"):
        o = re.sub(r"\b(Este|este|e)\s+cea\s+care\b", r"\1 Cel care", o)
        o = re.sub(r"^Ea\s+(?=l-|îl|ne\b|te\b|mă\b|a\b|îi|vă\b)", "El ", o)
        o = re.sub(r"\b(Este|este)\s+cel\s+care\b", r"\1 Cel care", o)
    if has(r"\badvocate\b|\bcounsel+or\b|\bcomforter\b|\bconsoler\b") and (spirit_near or HOLY.search(around)
                                                                          or re.search(r"\bspirit\b", prev, re.I)):
        for stem, new in (("avocat", "Mijlocitor"), ("consilier", "Sfătuitor"), ("consolator", "Mângâietor")):
            o = re.sub(rf"\b{stem}(ul|ului)?\b", lambda m, new=new: new + (m.group(1) or ""), o, flags=re.I)
        o = re.sub(r"\b([Mm]ângâietor(?:ul)?)(?:,\s+\1)+\b", r"\1", o)
    # church words
    if has(r"\b(?:my|your|our|his|her|their)\s+(?:\w+\s+)?character\b"):
        o = re.sub(r"\b(p)ersonaj(ul|ului)?\b", lambda m: _cap(m.group(0), "caracter" + (m.group(2) or "")), o, flags=re.I)
    if has(r"\bworship(?:s|ped|ping|ing|ed)?\b"):
        v = "|".join(_VENER)
        o = re.sub(rf"\b(?:([Ss]ă)-l|([Îî]l))\s+({v})\b(?!\s+pe\b)",
                   lambda m: _cap(m.group(0), (f"{m.group(1)} " if m.group(1) else "") + _VENER[m.group(3)] + " Lui"), o)
        o = re.sub(rf"\b(?:([Ss]ă)-l\s+|([Îî]l)\s+)?({v})\s+pe\s+Dumnezeu\b",
                   lambda m: _cap(m.group(0), (f"{m.group(1)} " if m.group(1) else "") + _VENER[m.group(3)] + " lui Dumnezeu"), o)
        o = re.sub(rf"\b[Tt]e\s+(venerăm|venerez|adorăm)\b", lambda m: _cap(m.group(0), _VENER[m.group(1)] + " Ție"), o)
    if has(r"\bden(?:y|ies|ied|ying)\b"):
        o = re.sub(r"\b[Ll]-(a|au)\s+negat((?:\s+de\s+trei\s+ori)?)\s+pe\s+(Isus|Hristos|Domnul|El|Dumnezeu)\b",
                   lambda m: _cap(m.group(0), f"s-{m.group(1)} lepădat{m.group(2)} de {m.group(3)}"), o)
    if has(r"\bset(?:s|ting)?\s+(?:\w+\s+)?apart\b"):
        o = re.sub(r"\b(să-l|îl|l-a|să-i)\s+(?:facă|face|făcut)\s+separați?\b",
                   lambda m: {"să-l": "să-l pună", "îl": "îl pune", "l-a": "l-a pus", "să-i": "să-i pună"}[m.group(1)] + " deoparte", o)
        o = re.sub(r"\b(să-l|să-i|să-ne|îl|îi)\s+(?:separe|separă)\b",
                   lambda m: m.group(1) + (" pună" if m.group(1).startswith("să") else " pune") + " deoparte", o)
        o = re.sub(r"\b(separați|separat|separată|separate)\b", lambda m: _APART[m.group(1)], o)
    if has(r"\bask(?:s|ed|ing)?\s+(?:the\s+Lord|God)\b(?!,?\s+(?:why|what|how|who|when|where|if|whether)\b)"):
        v = "|".join(sorted(_ASK, key=len, reverse=True))
        o = re.sub(rf"\b([Ss]ă-l|[Îî]l)\s+({v})\s+pe\s+(Domnul|Dumnezeu)\b",
                   lambda m: ("să-I" if m.group(1)[1:] == "ă-l" else "îi")
                   + f" {_ASK[m.group(2)]} " + ("Domnului" if m.group(3) == "Domnul" else "lui Dumnezeu"), o)
    if has(r"\bPentecost\b"):
        o = re.sub(r"\bRusali(?:ei|ilor)\b", "Cincizecimii", o)
        o = re.sub(r"\bRusali(?:ile|a)\b", "Cincizecimea", o)
        o = re.sub(r"\bRusalii\b", "Cincizecime", o)
    if has(r"\bspeech\b"):
        o = re.sub(r"\bvorbări(e|a|i)\b", r"vorbir\1", o)
    if has(r"\bBezalel\b|\bBa?e?zalel\b|\bBețaleel\b"):
        o = re.sub(r"\bBe(?:z|ț|ts)ale+l\b", "Bețaleel", o)
    # idioms taken word by word
    if has(r"\byou\s+and\s+I\b"):
        o = re.sub(r"\b([Nn])oi\s+doi\b", r"\1oi", o)
    if has(r"\bwent\s+through\b|\bgone\s+through\b"):
        o = re.sub(r"\btot\s+(?:ceea\s+)?ce\s+(am|ai|a|ați|au)\s+trecut\s+prin(?=\s*(?:[.,;!?]|$))", r"tot prin ce \1 trecut", o)
    if has(r"\bleave\s+it\s+(?:all\s+)?(?:up\s+)?to\s+you\b") and re.search(r"\b(?:Lord|God|Father)\b", around):
        o = re.sub(r"\bTe\s+las\s+pe\s+tine\b", "Las totul în mâna Ta", o)
        o = re.sub(r"\bte\s+las\s+pe\s+tine\b", "las totul în mâna Ta", o)
    if has(r"\bworks?\s+for\s+us\b") and (_GOD_EN.search(src) or _GOD_EN.search(prev)):
        o = re.sub(r"\bfuncționează\s+pentru\s+noi\b", "lucrează pentru noi", o)
    if has(r"\bcar\s*wash\b"):
        o = re.sub(r"\bla\s+spălătorie\b(?!\s+auto)", "la spălătoria auto", o)
        o = re.sub(r"\bspălători(e|a)\b(?!\s+auto)", r"spălători\1 auto", o)
    if has(r"\binspirational\b"):
        o = re.sub(r"\binspirativă?\b", "inspirator", o)
    o = _ASCII_RE.sub(lambda m: _cap(m.group(0), _ASCII[m.group(1).lower()]), o)
    return re.sub(r"\bo\s+singura\b", "o singură", o)
