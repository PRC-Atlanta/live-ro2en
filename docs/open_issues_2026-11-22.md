# Open service issues — consolidated 2026-11-22

Pulled from every service note in `docs/translation_ideas.md` (services 10-24 through 11-15 evening, plus the
10-30 rehearsal and 11-06 Friday), checked against the code on `main` at 3ea20e2. Items that have been fixed are
left out; the list of what was cleared is at the end.

**Caveat:** no service has been logged since 11-15. The 11-17/18 releases turned on the sentence buffer
(`live.translate_sentences`: whole sentences are translated, the recogniser's fake full stops are removed) and flowing
caption pages. That should fix most of the "cut at a piece boundary" problems, but nobody has seen it in a live
service yet. Items marked *(sentence buffer — verify)* should be checked at the next service before more work goes in.

Effort: **Q** = quick win (an hour or two: a list row, a rule, a few lines and a test) · **M** = medium (a day or so,
needs a bench) · **S** = significant (design work, several days, or open research).

---

## 1. Meaning reversed: negations and idioms (worst for the audience)

| Issue | Seen | Suggestion | Effort |
|---|---|---|---|
| A fear verb followed by «să nu (mai)» means *lest*: «temut să nu mai păcătuim» → "afraid that we would **no longer** sin" | 11-15 ev | An idiom row plus a rule that the negation guard does not count this as a flip | Q |
| «Fie ca» at the start of a sentence → "**Shame on** the unity of Christ" (Gemma read it as the English *fie*) | 11-15 ev | An idiom row: «Fie ca» = "May" | Q |
| An interjection «nu,» → «nu, vine norul» → "the cloud **does not** come" | 11-15 ev | Prompt/idiom rule: «nu,» followed by a comma is "no," and doesn't negate the verb | Q |
| EN→RO has no negation guard: «**Nu reînnoiți-vă** mintea», «**Nu intra** în moarte», "power to sin \| no more" → «puterea de a păcătui» | 11-08, 11-15 ev | Port the RO→EN guard (idea 5) to EN→RO: a Romanian «nu» with no not/don't/never on the verb in the English means one retry, otherwise hide the line | M |
| Merged pieces still carry the recogniser's full stop ("loves Him. sin."); pieces ending on «?», «nu ne este.» or «cea mai lungă.» not merged | 11-15 | *(sentence buffer — verify)*: the buffer removes fake full stops and cuts at real sentence ends | — |
| The recogniser invents «nici» («Nici aici el ne va binecuvânta» → "nor will He bless us") | 11-15 ev | Check a «nici» at the start of a clause against the multilingual transcript; trust it only if both recognisers heard it | M |

## 2. Bible verses doubled, spliced or missed (idea 3): the most frequent visible fault

Seen 7+ times on 11-08, 12+ on 11-15 morning, and still 4 times on 11-15 evening after that morning's fixes. Examples:
"I am the door, I am the door"; "Do not be anxious about anything, In nothing be anxious"; a verse's tail spliced onto
the preacher's own sentence.

- **Likely cause** (from the notes): Gemma has already translated the verse from the speaker's words, then the
  matcher shows the published verse *as well*. Each fix so far has patched one shape of this.
- **Suggestion:** treat it as a design change, not another patch. A matched verse **replaces** the caption that
  covers the same words, never follows it. One verse is one caption. Never splice a verse into the middle of a
  sentence. Bench it on all the marked 11-08 and 11-15 clips together. **S**
- Verses not matched (paraphrased: Judg 6:23, Rom 2:4, 2 Tim 4:8; English readings such as Phil 3:18-20 not matched
  to Cornilescu): look at the threshold for paraphrase and add the NIV/ESV wording on the English side. **M**

## 3. The Romanian recogniser mishears church words (idea 28)

| Issue | Suggestion | Effort |
|---|---|---|
| «untdelemn» → «un de lemn / un demn» ×5 ("a spare piece of wood"), «neprihăniți» → «ne prihăniți» ("you rebuke us"), «nunta Mielului» → "Honey", «credincioși» → "credits", «Erevan» → "Ivan" | Add `CHURCH_PHRASES` rows (untdelemn, untdelemn de rezervă, candela, neprihăniți/neprihănire, nunta Mielului), a non-word repair «un de lemn» near «candela» → «untdelemn», and Erevan plus the guests' home state in the standing names | Q |
| A speaker's catchphrase «mărit să fie numele Lui în veci» never heard right (×6). It needs boost weight 2, which writes it into garbled audio | Repair after recognition (match the garbled shapes «mărească, ei sunt numele», «Măria că ei sunt…») rather than a stronger boost | M |
| «imanența» → "His Eminence", «falimentul» → "the thread": the boost loses to a closer real word | Acoustic adaptation. The 11-16 fine-tune (st1) showed no gain, so this is research | S |
| English inside Romanian from bilingual preachers: *fall in love* → "the lava", *cheating* → "citing", *abortion* → «baută borș» ("drink borscht") | Add each one to the loanword list as it turns up (Q). Real code-switching support is S (see 8) | Q / S |

## 4. «Christmas» for Christ

- **RO→EN:** the 11-15 morning rule («Christmas» → «Hristos») is in place and runs after name repair, yet on 11-15
  evening «Cristos este tare» was shown as "**Christmas** is powerful" ×2 with `christmas = None` in the log. The
  cause is still unknown. Reproduce it from `2026-11-15_175815` (piece at 18:50:39), then move the rule to run on the
  final source, and change «Cristos» → «Hristos» before anything else. **Q–M**
- **EN→RO:** "Christ's enemies" → «Dușmanii **Crăciunului**» (NLLB). Post-edit: allow «Crăciun» only when the English
  said "Christmas". **Q**

## 5. English → Romanian quality (NLLB) — the largest stretch of bad lines on 11-15 evening

| Issue | Suggestion | Effort |
|---|---|---|
| Church register: kingdom → «regat» (6 times; «împărăție» 3 times), worship → «venerăm», saved → «salvați», sacrifice → «sacrificiu», wilderness → «sălbăticie», Father → «părinte», Paul → «Paul», Peter/Job/Joseph left in English | An EN→RO church glossary applied as a post-edit or forced decode: împărăție, închinare, mântuit, jertfă, pustie, Tatăl, Pavel, Petru, Iov, Iosif | Q |
| Wrong gender for a male speaker («voi fi mântuit**ă**», «dependentă», «frustrată») | A speaker-gender setting (Live screen toggle) that the post-edit uses; male by default for the pulpit | Q–M |
| Missing diacritics («pentru ca devenim o noua creatie») | Widen the «si» → «și» fix-up to a short list of common words | Q |
| Invented sentences («Ei sunt cu ochii lui Dumnezeu»), literal idioms ("see eye to eye", "take a toll"), wordplay | Bench Gemma for EN→RO again **on whole sentences** (NLLB won 21/22 vs 20/22 on pieces in October; sentence mode changes that comparison) | S |
| Short pieces ("why?" → «- De ce nu?») and fragments cut at a piece end | *(sentence buffer — verify)* | — |

## 6. Capital You/He for people and things (idea 11)

Still on 11-15 evening after the 11-15 fix: "fire, are **You** the strongest?", "death, **You** are…", the wind "And
then **He** said", a question to the listener "when **You** went…".
**Suggestion:** a vocative noun (focule, moarte, vântule, omule) or «tu» addressed to the hearer keeps "you" in lower
case. A post-edit rule plus a prompt line, with test cases from the log. **Q–M**

## 7. Names

- «fratele Iosif» kept twice but "brother **Joseph**" twice on the same evening. Find which path skips the 11-15
  keep-name rule (probably the verse/no-context retry). **Q**
- A second guest's name dropped at a boundary («fratele. | <name>»). *(sentence buffer — verify)*
- A US state heard as a woman's name ("America, **who** is named…, **she** is still a republican"): add the guests' home
  state to the standing names. **Q**

## 8. Language detection and code-switching (idea 12)

- **Possible bug:** with Hide on, English pieces seem to go through the Romanian recogniser even in mode = en
  (19:46-19:53 on 11-15 evening, all garbage in the log). Check this first: it may be a quick fix. **Q** (investigation)
- An English Bible reading stayed in Romanian mode until the prayer began. Romanian references and asides inside an
  English sermon came out as garbage. **Suggestion:** run both recognisers on low-scoring pieces, or drop low-score
  English. **S**

## 9. Garbage and ghost lines

| Issue | Suggestion | Effort |
|---|---|---|
| **Ghost duplicate:** the empty-phrase fallback took the multilingual text from 0.03 s of audio, which was the *previous* piece's text, so the line showed twice (11-15 ev) | Reject fallback text on < 0.3 s of audio, or text equal to the previous source | Q |
| **Portuguese in a communion prayer** (idea 29, open since 11-01): "We can finish at the barbecue" | The fallback takes the multilingual text only if most of its words are in the Romanian lexicon, not merely "not English" | Q |
| Garbage passes when the rest of the piece is clean (child's names, Romanian asides in English) | Gate per clause rather than per piece (idea 17, open since 11-08) | M |
| Scraps still shown ("Lorenbl.", "col.", "D.", "9,") | Add them to the scrap test as they turn up | Q |

## 10. The translator invents content (idea 23)

- "God stopped the cancer", "the will of God", "His blood is not enough". The narrow God-word check is done. The full
  coverage check (an English content word with no source behind it) flags 20-41 % of phrases with the Bible lexicon
  and goes over the 0.1 s budget. It needs a better RO↔EN word lexicon first. **S**
- "A fruitful **cow**": Gemma carried its own earlier wrong word forward even though the next piece heard «viță»
  right. Add a prompt line: "the source wins over your earlier translation". **Q**

## 11. Numbers

- "between a hundred and hundred and fifty" → «între 100 și 100 și 50»; "ninety-two thousand away" (a fundraising goal)
  → «92.000 de **kilometri**». Join English compound numbers before NLLB; treat an amount with no unit as having no
  unit. **Q–M**

## 12. Quickest profile only

- NLLB produced "you're gonna get **laid**" from a cut fragment (idea 30). `blocklist.txt` matches single words only.
  Add multi-word phrases (get laid, screw…) and drop the whole line on a hit. **Q** (only matters if Quickest is used)

## 13. Operator tools

| Issue | Suggestion | Effort |
|---|---|---|
| `livectl monitor` digest prints hidden pieces without their English (idea 33) | Print the RO/EN pair for hidden pieces that were translated, marked "hidden" | Q |
| `pp_health` every 5 s floods `livectl summary` | Filter it out like the other non-phrase events | Q |
| 1-2 word song pieces took 9-10 s each during rehearsal (the cause of the "captions behind" alerts) | Find the hold that waits and times out; may also be gone with the sentence buffer | M |
| A sermon's key word wrong every time («sintagmă» ×15, «puțin credincioșilor» ×11 before the fix) | Count unknown or repaired words live; at 3 or more, suggest a Names & words entry to the operator (idea 36c) | M |

---

## Quick wins (do first: small effort, visible on screen)

1. Idiom rows: «Fie ca» = May, fear verb + «să nu» = lest, «nu,» = no (§1)
2. Ghost-duplicate and Portuguese fallback checks (§9)
3. EN→RO church glossary + «Crăciun» post-edit + diacritics list (§4, §5)
4. `CHURCH_PHRASES`: untdelemn, neprihăniți, nunta Mielului, Erevan; «un de lemn» repair (§3)
5. Vocative/listener "you" lower case (§6)
6. "Source wins" prompt line (§10)
7. Check the Hide + mode = en recogniser routing (§8): possibly a bug
8. `livectl` digest shows hidden English; filter `pp_health` (§13)
9. Quickest phrase blocklist (§12)

## Significant work

1. **Bible verse doubling (§2):** redesign so a verse replaces the caption, after three rounds of patches
2. **EN→RO translator choice (§5):** bench Gemma against NLLB on whole sentences
3. **Coverage check for invented content (§10):** needs a better word lexicon first
4. **Code-switching speakers (§8):** both recognisers on uncertain pieces
5. **Acoustic adaptation for misheard words (§3):** research; the first fine-tune showed no gain

## Watch at the next service (may already be fixed by the sentence buffer)

Negations split across pieces, open-piece merges keeping the full stop, short English pieces ("why?"), the English
unfinished-tail carry (idea 32), dropped names at boundaries, and the rehearsal song-piece delay. First words now
arrive about 6 s later in sentence mode. Watch that too.

---

## Cleared (fixed and not seen again, or replaced by later work)

Ideas 1-22, 24 (all done or dropped); 26 name repair turning words into names (no wrong repairs on 11-15 after the
11-08 fix); 27 the October bench gap (replaced by the 11-16 baseline); 32 NLLB dropping sentences (sentence-by-sentence
NLLB since 11-08; the tail carry is now the sentence buffer); 34 NLLB subtitle dashes (stripped 11-08); 35 negation
holds (done 11-09 and 11-15; the remaining shapes are listed in §1); 36 (a, b); idea 6 Bible names for people (11-15);
idea 11 «domnule» = sir (11-15); idea 20 2-3 word echoes (11-15); «N cu M» across pieces (11-15); RO «Christmas» in the
morning (11-15; the evening miss is in §4); dates «noiembrie 13-27» (11-08).
