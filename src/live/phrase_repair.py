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
    (re.compile(r"\bMar(?:ți|ti)?\s*,?\s*sera\b|\bMarsera\b|\b(?:Mar|Madian)\s+seara\b"), "Marți seara", None),
    # «Mari seara» (2026-11-29 evening, 19:16 → "Tonight … prayer at 7:30"): «Mari» is no day; only before
    # «seara» / «sera» and capitalised or at a sentence start (never «mari» = big)
    (re.compile(r"(?:(?<=^)|(?<=[.!?]\s))Mari\s+(?:seara|sera)\b|\bMari\s+(?:seara|sera)\b(?=[^.!?]{0,60}\b(?:rugăciune|ora|ne\s+întâlnim))"),
     "Marți seara", None),
    # «Copiii de la Sandiscul» (Sunday school, said in English, 18:16:47 → "the children from Sandiscul")
    (re.compile(r"\bSand[ei]?s(?:c|k)(?:ul|u|ului)?\b", re.I), "Sunday school", None),
    # «un ora 11» (la ora 11, 19:39:48: "ended at one o'clock | 11"): «un ora» is never Romanian
    (re.compile(r"\bun\s+ora(?=\s*(?:\d|$|[.,]))", re.I), "la ora", None),
    # «Domnul Francisurori» (fraților și surorilor, 19:45:05 → "Mr. Francisurori")
    (re.compile(r"\bFra\w{0,6}sur(?:ori|orilor)\b", re.I), "fraților și surorilor", None),
    # «în interiorul inimidale» (inimii dumitale, 19:31:37 → "inside the immediate")
    (re.compile(r"\binimi{1,2}dale\b", re.I), "inimii dumitale", None),
    # «acesta o log» (olog, the lame man at the Beautiful gate, 19:30:01): «log» is no Romanian word
    (re.compile(r"\b(acest(?:a|ui)?|un|acel(?:a)?|omul|săracul)\s+o\s+log\b", re.I), r"\1 olog", None),
    # «îți scapeți vederea» (îți capeți vederea, 19:25:35 → "you change your vision")
    (re.compile(r"\b(îți|să-ți|ți-ai|să-mi|îmi|și-a)\s+s?capeți\s+vederea\b", re.I), r"\1 capeți vederea", None),
    (re.compile(r"\bscapeți\s+vederea\b", re.I), "capeți vederea", None),
    # «când el s-a cumpărat direct cu Dumnezeu» (s-a comparat, Job 42, 19:29:13): only with whom he was
    # compared after it («s-a cumpărat cu bani» stays)
    (re.compile(r"\b(s-a|se|te|mă|ne)\s+cumpăra(t|i|m)?\b(?=(?:\s+\w+)?\s+cu\s+(?:Dumnezeu|Domnul|prietenii|ceilalți|alții|el|ea|fratele|sora|mine|tine)\b)", re.I),
     lambda m: m.group(1) + " compara" + (m.group(2) or ""), None),
    # «Bine, ar fi toată viața noastră…» (it would be good if…): the recogniser's comma made it "Well, …"
    (re.compile(r"(^\W*|[.!?]\s+)(Bine),\s+(ar\s+(?:fi|trebui))\b"), r"\1\2 \3", None),
    # 2026-12-06 evening. «Bine cuvântată să fie» → "Be well spoken of", «bine cuvântarea», «bine cuvântăm»: one
    # word; «ascultați bine cuvântul» (listen well to the word) stays
    (re.compile(r"\b([Bb])ine\s+cuvânt(?=(?:at|ată|ați|ate|ează|eze|ăm|are|area|ării)\b)"), r"\1inecuvânt", None),
    # «Nevestești o slobozenie» (Ne vestește, Is 61:1) → "I feel a restlessness": «nevestești» is no word
    (re.compile(r"\bNeveste(?:ști|ște)\b"), "Ne vestește", None),
    (re.compile(r"\bneveste(?:ști|ște)\b"), "ne vestește", None),
    (re.compile(r"\bslob+ozen(ia|ie|iei)\b", re.I), r"slobozen\1", None),
    # «să fiu un prinț de război» (prins, the captives of Is 61) → "a prince of war"
    (re.compile(r"\b(un\s+)?prinț(ul|i|ii|ilor)?\s+de\s+război\b", re.I),
     lambda m: (m.group(1) or "") + "prin" + {"": "s", "ul": "sul", "i": "și", "ii": "șii", "ilor": "șilor"}[(m.group(2) or "").lower()]
     + " de război", None),
    # «Fiul Satu» (Său, 4 times since the town Satu Mare joined the boost)
    (re.compile(r"\b([Ff]iul(?:ui)?)\s+Satu\b(?!\s+Mare)"), r"\1 Său", None),
    # «bucuria mândrii» (mântuirii, ~25 times right in the same sermon) → "the joy of pride"
    (re.compile(r"\bbucuri(a|ei)\s+mândri(?:i|ei)\b", re.I), r"bucuri\1 mântuirii", None),
    # «Țul de lângă mare» (ținutul, Is 9:1) → "the peninsula by the sea"
    (re.compile(r"\bȚul\s+de\s+lângă\s+mare\b"), "Ținutul de lângă mare", None),
    # 2026-12-13 evening. «în versetul 2» heard «Universetul 2» → "with the Universe 2"
    (re.compile(r"\b(?:cu\s+)?[Uu]niversetul(?=\s+\d)"), "în versetul", None),
    (re.compile(r"\b(?:cu\s+)?[Uu]niversetele(?=\s+\d)"), "în versetele", None),
    # «Numeri capitolul 24» heard «nu merg capitolul 24» → "do not go to chapter 24"
    (re.compile(r"\b[Nn]u\s+merg(?:i)?(?=,?\s+(?:la\s+)?capitolul\s+\d)"), "Numeri", None),
    # «nu-i greu lui Dumnezeu» heard «nu-i răvă» → "it is not God's will": «răvă» is no word
    (re.compile(r"\b(nu-i|nu\s+e|nu\s+este)\s+răv[ăa]\b", re.I), r"\1 greu", None),
    # Luke 16: «ajunge acest bogat în chin, în foc» heard «închin în foc» → "bows in the fire"
    (re.compile(r"\bînchin(?=,?\s+(?:în|și\s+în)\s+(?:foc|flăcări|flacără))", re.I), "în chin", None),
    # «să pribegească în pustie 40 de ani» heard «să privescă» → "look upon the wilderness": «privescă» is no word
    (re.compile(r"\bsă\s+privesc[ăa]\b", re.I), "să pribegească", None),
    # «conjunctură» heard «cojocură» → "a game"
    (re.compile(r"\bcojocur(ă|a|i|ile|ii)\b", re.I), lambda m: "conjunctur" + {"a": "a"}.get(m.group(1), m.group(1)), None),
    # 1 Cor 10:2 «botezați în nor și în mare» heard «în N, în mare» → "in the sea, in the sea"
    (re.compile(r"\b(botezați|botezat)\s+în\s+N\b,?\s+(?:și\s+)?în\s+mare\b"), r"\1 în nor și în mare", None),
    # «Biserica primară» (the early church, Acts 2:47) heard «Biserica Briana» (12-08, 12-13): no such church
    (re.compile(r"\b([Bb]iserica|[Bb]isericii)\s+Brian[ae]i?\b"), lambda m: m.group(1) + (" primare" if m.group(1).lower() == "bisericii" else " primară"), None),
    # «pentru ca să-și proslăvească numele» heard «Petru ca» → "Peter so that" (2026-12-13 evening): only with no
    # Peter in the piece or the one before («l-a trimis pe Petru ca să…» stays)
    (re.compile(r"(?<!\bpe )(?<!\blui )\bPetru\s+ca(?=\s+(?:să|să-|sa)\b|\s+să-)"), "pentru ca", "_no_peter"),
    # «hranatare», «hrana tare», and «rana ta(re)» next to «lapte» (1 Cor 3:2, Heb 5:12)
    (re.compile(r"\bhranatare\b", re.I), "hrană tare", None),
    (re.compile(r"\b[hȘ]?ran[aă]\s+ta(?:re)?\b", re.I), "hrană tare", "_milk"),
    # 2026-12-22 to 12-27. «Binecuvântat să fie în numele Lui», said every service → "blessed be in His name"
    (re.compile(r"\b((?:pre)?(?:binecuvânta|slăvi|lăuda|mări|înălța|proslăvi))(?:t|tă|ți|te)\s+să\s+fie\s+în\s+numele\b", re.I),
     r"\1t să fie numele", None),
    # «vom lăuda în numele Domnului»: the other recogniser heard «numele» without «în»
    (re.compile(r"\b(lăud(?:a|ăm|ați|ând|at)|laudă|laude|laud|slăvi|slăvim|binecuvântăm|binecuvânta)\s+în\s+numele\b", re.I),
     r"\1 numele", "_no_in"),
    # «împotriviți-vălui în credință» (1 Pet 5:9) → "resist the tide"
    (re.compile(r"\b([Îî])mpotriviți-?\s?vălui\b"), r"\1mpotriviți-vă lui", None),
    # «îndrăzniți, Eu am biruit lumea» (John 16:33) → "the overcomers have overcome the world"
    (re.compile(r"\b([Îî])ndrăzniți\s*,?\s+(?:au|am)\s+biruit\b"), r"\1ndrăzniți, Eu am biruit", None),
    (re.compile(r"\bLe?n+oie(?:ște|sc)\b"), "Le înnoiește", None),                    # Lam 3:23
    (re.compile(r"\be\s+rupe\b(?!\s*-)"), "erupe", None),                             # «entuziasmul e rupe»
    # «mă agăț, mă prind de credincioșia Ta» → "it warns me, it catches me by the faithful ones"
    (re.compile(r"\b([Mm])ăgăți?\s*,?\s+mă\s+prinde?\b"), r"\1ă agăț, mă prind", None),
    (re.compile(r"\bcredincioși\s*,?\s+și-a\s+ta\b", re.I), "credincioșia Ta", None),
    # «căci Tu ești tatăl nostru» → "for You are not our father"
    (re.compile(r"\b([Cc])ăci\s+nu\s+ești\s+(?=(?:tatăl|dumnezeul|domnul|mântuitorul|stânca|păstorul|ajutorul|scăparea)\s+(?:nostru|noastră|meu|mea)\b)", re.I),
     r"\1ăci Tu ești ", None),
    (re.compile(r"\bpe\s+scrinuri(le)?\b", re.I), lambda m: "pe ecrane" + (m.group(1) or ""), None),    # "on the caskets"
    # «vă spunem bine ați venit» → "we tell you clearly, you have come"
    (re.compile(r"\b((?:spun|spunem|zic|zicem|urăm|urez|spune|zice)\s+)(?:un\s+)?bine\s*,\s+ați\s+venit\b", re.I), r"\1bine ați venit", None),
    (re.compile(r"\b([Bb])uricii\b(?=\s+(?:și|noștri|voștri|mei|tăi|lor)\b)"), r"\1unicii", None),        # "the donkeys"
    (re.compile(r"\bF(?:ra)?tele\b(?=\s+(?:tău|meu|său|nostru|lui)\b)"), "Fratele", None),              # John 11:23
    (re.compile(r"\bftele\b"), "fratele", None),
    (re.compile(r"\b([Vv])otez(at|ați|e|i|a|ată)?\b(?=\s+(?:cu|în|cu\s+un)\s+(?:Duh|apă|apa|foc|numele))"),
     lambda m: ("B" if m.group(1) == "V" else "b") + "otez" + (m.group(2) or ""), None),
    (re.compile(r"\b(locaș(?:ul|ului)?)\s+Suceav[aă]\b(?:\s+[Ss]f\w*)?"), r"\1 Său cel Sfânt", None),       # "the abode Suceava"
    # «un duc de amânare» (duh) → "a duke of procrastination"; «duhul de hârtie» (cârtire)
    (re.compile(r"\b(un)\s+duc\s+de\s+(?=[a-zăâîșț]+(?:re|ie|tate|ință|eală|ire)\b)", re.I), r"\1 duh de ", None),
    (re.compile(r"\b([Dd]uh(?:ul)?)\s+de\s+hârtie\b"), r"\1 de cârtire", None),
    # «căci un Mântuitor ni s-a dat» (Is 9:6): "was not given"
    (re.compile(r"\b(Mântuitor|Fiu|Copil|Prunc)\s+nu\s+s-a\s+dat\b", re.I), r"\1 ni s-a dat", None),
    # «lăudat și binecuvântați, să fie în numele Domnului» → "those who praise us and those who curse us"
    (re.compile(r"\b((?:[Ll]ăudat|[Ss]lăvit)\s+și\s+binecuvântat)i?,?\s+să\s+fie\s+(?:în\s+)?numele\b".replace("tat)i?", "ta)(?:t|ți)")), r"\1t să fie numele", None),
    (re.compile(r"\bVlad\s+să\s+fie\s+(?=Isus\b|Domnul\b|numele\b|Dumnezeu\b)"), "Slăvit să fie ", None),
    # «Când Natalia a devenit împărăteasă»: the queen (2 Kings 11); not boosted, Natalia is a common name
    (re.compile(r"\bN(atalia|ataliei)\b(?=[^.!?]{0,60}\b(?:împărăteas|regin|Ioas\b|Ahazia))"), lambda m: "A" + m.group(1)[1:], None),
    # idea 44: «de oameni de ăștia are nevoie [de] Dumnezeu» → "people like these need God"
    (re.compile(r"\b([Dd]e\s+(?:oameni|bărbați|femei|tineri)\b[^.!?]{0,40}\bare\s+nevoie)\s+de(?=\s+(?:Dumnezeu|Domnul)\b)"), r"\1", "_god_needs"),
    # «Dumnezeu să te binecuvinteze, [fratele] X, [și] să ne…» → "may X bless us all"
    (re.compile(r"(\b(?:Dumnezeu|Domnul)\s+să\s+(?:te|vă)\s+binecuvinteze,\s+(?:(?:frate(?:le)?|soră|sora)\s+)?[A-ZĂÂÎȘȚ][a-zăâîșț]+),?\s+(?=să\s+ne\s+binecuvinteze\b)"),
     r"\1, și ", None),
]


def repair(text: str, known: set[str] = frozenset(), prev: str = "", alt: str = "") -> tuple[str, list[tuple[str, str]]]:
    """`known`: folded Romanian dictionary words; `prev`: the piece before (its context counts too);
    `alt`: what the multilingual recogniser heard for this piece."""
    if not text:
        return text, []
    fixes: list[tuple[str, str]] = []
    around = f"{prev} {text}"
    for pat, rep, need in _RULES:
        if need == "god" and not _GOD_CONTEXT.search(around):
            continue
        if need == "_no_in" and (not re.search(r"\bnumele\b", alt, re.I) or re.search(r"\b[îi]n\s+numele\b", alt, re.I)):
            continue
        if need == "_god_needs" and not re.search(r"\bnevoie\s+(?:Dumnezeu|Domnul)\b", alt, re.I):
            continue
        if need == "_milk" and not re.search(r"\blapte\b|\bhrană\b", around, re.I):
            continue
        if need == "_no_peter" and (len(re.findall(r"\bPetr(?:u|e|ule)\b", around)) > 1
                                    or re.search(r"\b(?:apostol\w*|Simon|ucenic\w*)\b", around, re.I)):
            continue

        def sub(m, rep=rep):
            new = rep(m) if callable(rep) else m.expand(rep)
            if new != m.group(0):
                fixes.append((m.group(0), new))
            return new
        text = pat.sub(sub, text)
    text, more = _phrase_fix(text, known)
    return text, fixes + more
