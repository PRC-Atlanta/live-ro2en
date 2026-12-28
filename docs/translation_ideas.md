# Translation ideas

A running list kept by Claude while monitoring sessions (`/monitor`). Each idea has the
evidence that prompted it (log, time, the phrase), what it would change, and a rough effort.
Nothing here is done unless marked **done**. Newest evidence is added to an existing idea
instead of repeating it.

Status: `idea` → `next` (worth doing soon) → `done` / `dropped`.

---

## 1. Quickest: use Gemma with short phrases instead of NLLB — `dropped` — benched 2026-10-24: Gemma on Quickest 3/4 vs NLLB 4/4 on the sermon stretch and 4× slower; Quickest stays on NLLB (the option remains, stream E)

- **Evidence (2026-10-23_203552):** almost every nonsense line came from NLLB on correct
  Romanian fragments: "Cântări au fost foarte" → "Weights were very"; "La revedere, frate
  Dragoș" → "See you. Brother, Sweetie."; "Isus Hristos." → "Jesus Christ. What are you
  doing?"; Hebrews 6:10 split into 10 pieces read "So that they may forget your striving"
  (the opposite of the verse). Best (Gemma) on the same kind of speech was faithful.
- **Change:** profile `fast` → `translator: mlx:…gemma…`, keep the short phrases (2-3.5 s),
  `context_clauses` 4. Gemma took ~2 s on 5 s phrases; on 2-3 s phrases expect ~1-1.5 s, so
  first word ~4-5 s instead of ~3.2 s.
- **Check:** replay the 21:02-21:12 stretch (audio needed) or A/B in a rehearsal; compare
  first-word time and read both transcripts.
- **Effort:** small (config + test), plus a memory check (one model instead of two loaded).

## 2. Today's names should reach the Romanian recognizer — `done` — stream G: today's names boosted in the Romanian beam search + near-miss repair before translation (35 fixes, 0 false on four logs) · 2026-10-25: stock church phrases boosted with the names (`engine.CHURCH_PHRASES`) · 2026-11-29 morning: a standing places list (keywords_en.txt: states, Georgia towns, guests' cities) for the English side, only Georgia / Atlanta boosted in Romanian (the whole list there made up "Wisconsin", «Carolina» for «Colinda»); «Christmas» kept next to Operation / Child / shoebox; a sentence ending inside a run of today's names waits; bench: place lines 2 / 4 → 3 / 4 («Macon» still «Make») · 2026-12-01 (11-29 evening) `done`: an announced chapter's names (Luke 19 → Zacheu, Ierihon…) join the boost and the near-miss repair; «fratele [title] Name Surname» learned for the service (boosted, kept as written, never used to rewrite); Satu Mare in the places list and the glossary; «Sandiscul» → Sunday school; bench: name lines 1 + 2? → 4 + 2? of 8 · 2026-12-28 `done`: Bible first names from the list or a singer are not boosted or repaired into on their own; Emanuel = Immanuel

- **Evidence:** names were the main recognition error in both modes: Puha → Pha / Puia / Gua /
  Puma / "Buha" ("Friends"); Paraschiva → Prascheva / "s-a parascheva" ("a parachute") /
  Răscreva; Dragoș → Drago, "frate de Dragoș" → "Brother Dragon".
- **More evidence (2026-10-24 11:42, one prayer):** Puha → Puca, PA, Pva, PUV.
- **Today:** Names & words (terms) feed the glossary, spellings and the *English* recognizer
  (Whistle keywords). The Romanian recognizer (Jackrabbit CTC + 4-gram LM, beam 8) gets nothing.
- **Change:** boost today's names in the CTC beam search (word boosting / hotwords in the LM
  decoder), and add fuzzy spelling fixes for near-misses (Pha → Puha) before translation.
- **Effort:** medium (decoder support needs checking in NeMo's beam decoder).
- **Church phrases, not just names (2026-10-25):** "slăvit să fie Domnul" is heard as "**să vii
  să fie Domnul**" again and again (09:50:46 → "come let the Lord be", 10:47:16 → "that the
  Lord should come"), "Frați și surori" as "Fra și surori" (09:27, 09:21:53), "Lăudat" as
  "Ludați" (10:10:18), "Doamne" as "domnule" → "sir" (09:55:42, 11:11:33), "vrednic de laudă"
  as "vremii de laudă" (11:32:23, Ps 145:3), "Slăviți să fie Domnul" as "**Loviți** să fie
  Domnul" → "may the Lord be with us" (10:58:37), "**Iov** a fost" as "Eu v-a fost" → "**I** was
  blessed… His flocks" (11:45:18; Bible names, not only today's). **Change:** add a short list of stock church phrases (slăvit/lăudat să
  fie Domnul, frați și surori, binecuvântat să fie, pace vouă…) to the same beam boost and
  near-miss repair as today's names. Small; bench on today's clips.

- **More evidence (2026-10-25 evening, recogniser; captions were paused so nothing was shown;
  marked):** 18:35:24–18:35:44 "vino afară… **Ești** din confortul tău, **Ești** din
  religiozitatea ta, **ești** din nebunia…" — the speaker says «**ieși** din…» (come out of…),
  a Lazarus call; translated as heard it becomes "You are from your comfort". 18:35:55
  "botezați cu **un sân**" for «cu Duh Sfânt»; 18:30:27 / 18:36:10 «**Dul**» for «Duhul» /
  «Domnul». Candidates for the church-phrase boost: «Duh Sfânt», «Duhul Sfânt», «ieși afară»,
  «vino afară», **«m-am pocăit» / «pocăință»** (19:26:30 and 19:26:43 «când **m-am păcălit**» = «m-am pocăit», "when I repented" → would read "when I was fooled", twice; also «Modim» for «Nicodim» 19:26:17; but 19:42:05 «numai tu **pocăită**? tu ești **păcălită**» is a real taunt, pocăit/păcălit wordplay: boost «pocăit», never rewrite «păcălit»); and a repair rule: «Ești din» at the start of a piece after «vino afară» → «Ieși
  din». Effort: tiny for the phrases; bench on the marked clip.
  Also the sermon's own topic word: «mânie» heard as «mie» (19:45:20 «piciorul pe frână la
  mie», 19:52:41 «la mie aprinsă», 19:53:01 «nu se mie») and «îmbăie» (19:52:53 «să nu se
  mânie»). Too common to boost alone (the comment in `engine.CHURCH_PHRASES`); phrases would do:
  «la mânie», «se mânie», «iute la mânie», «încet la mânie». «Iacov» heard as «Iov» (19:44:43,
  James → Job) and «ca Nabal» as «canabal» (19:51:08): the day's Bible names could join today's
  names when a reference is announced (James 1, 1 Samuel 25).

- **Bench (2026-10-25 evening): the church-phrase boost costs accuracy on the corrected
  sermons.** The 521 human-verified segments (br-random-1, nelu-suciu; 5,585 words) re-decoded
  with the live recogniser: no boost 3.96 % WER, saved names + `CHURCH_PHRASES` 4.08 % (+7
  errors). «Slăvit să fie Domnul», heard right without the boost, becomes «slăviți să fie
  Domnul» 3× (the «slăviți să fie» phrase wins); «frați, surori» / «frații surori» get an
  inserted «și» 2× («frați și surori»); «Frate, la același Domn» loses «Frate». Adding
  «Cornilescu» changed nothing (identical output; the word isn't in these sermons). **Change:**
  drop «slăviți să fie» (or only «Slăviți să fie Domnul» whole) and bench the rest phrase by
  phrase on these segments plus the clips where the phrases were misheard.
- **More evidence (2026-11-01 09:13:07, log `2026-11-01_090734`, paused, marked):** the prayer
  list «familia [A], … sora [B] și sora [C], [first name]. Haideți…» came out
  as «sora [C], **[first name]aideți** împreună»: the name and the next word glued (the «H»
  of «Haideți» swallowed), so neither the name repair nor the glossary would match it. Today's
  names were not entered (Names & words empty); the family names are unchecked ([A]?
  [C]?). The glue is a recogniser artefact: a name followed by a vowel-initial word.
  Same service: 09:22:56 «slăvit să fie Domnul **Domnului**» (the boosted phrase plus a stray
  word; again 10:57:15 «lăudat să fie Domnul **lui Dumnezeu**» → "praise the Lord of God"), 09:22:26 «**einerarul**» (itinerarul, the start cut off), 09:23:13 «Târgu Jiu, de la
  **Rovare**» (Rovinari?), 09:21:40 «județul **Cluj-gădej**» (Cluj, la Dej?; marked). Place
  names could go in Names & words like people's names.
  Announcements 10:23:33-10:24:24 (shown, marked) are the clearest case for a standing list of
  the church's own names: «[local park], [local town]» → «la **[garbled]** … **[park misspelt]**, în
  **[town misspelt]**»; «fratele [first] [surname]» → «fratele [first]. **[surname]** și…» → "brother [first]. **join
  us**" (the surname translated as a verb); an English event name came out as «CRM 2020 …
  2027. Aur Gold. Goldh, Age, în Dallas» (unreadable); and «la părtășie» heard «părtăși» →
  "at the **defense**". A **standing** names list (local places, a park
  Hill Park; members; ministries), not only today's names, would fix most of these.
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P2): the same announcement words
  as on 11-01, misheard the same way.** 11:08:35-11:08:49 «Samaritan's Purse, Operation Christmas
  Child, shoebox-urile» → "**Ser Spars. Stens Spst, Aon Christmas Child, The Shubaks Ghes**";
  «în **hallway** B3» → "in **Hollywood** B3" (11-01: "Hollywood" too); «balanța la **loan**» →
  "the balance at **Lon**" (11-01: «Lan»); 10:57:58 «first baby» → "the **Forst Baby** family";
  11:06:13 «Fund raser»; 11:06:53 the group «Talantul în negoț» → "the talent for business".
  A standing list (fundraiser, bake sale, hallway, loan, shoebox, Samaritan's Purse, Operation
  Christmas Child, B3, the church's group names) for the decoder boost and the glossary would end
  the repeats; they come every few weeks.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): a standing names list would have fixed the guest's home.** «<city>, **<US state>**» heard as a Romanian woman's name 3× (10:25:30 "brother <surname> comes from **<name>**", 10:42:23 "the church in <city>, <name>", 11:41:32 "<name>'s pineapple"); Bible-name and people's-name slips are under idea 6. Places the guests come from could go in Names & words with the guests' names.
- **More evidence (2026-11-22 morning, log `2026-11-22_090956`, P2):** the shoebox drive's English names garbled for the third time in a month (10:39:01-17, idea 28); a guest's name made from «pentru» (10:20:49 "**Peter's** driver's license"); garbled names shown as is (11:03:29 "Măslin, Suceavaciune", 11:03:38 "fluistortaviu"). The standing list (programmes, the church's groups, places) is still the fix.
- **Seen again after done (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): places and programme names in the announcements.** 11:19:42 / 11:19:54 «<pastor> este plecat în **Nashville(?), Tennessee**» heard «Nul Tennes», «Iașiul Tennessi»; 11:24:17 «AG… în **Macon, Georgia**» → "**God**, who is the center in Make in **Gheorghiță**"; 10:31:09 the guest's home «<city>, Pennsylvania» heard «Red, Pennyvia»; 11:20:16 «Operation Christmas Child» / «shoebox» → "Aration Christ Charles Shubaks Ghes", "203 **subs**", "Hristos Chal" (the 11-15 «Christmas → Hristos» rule breaks the programme name); 09:15:44 three couples' names cut across pieces (idea 15/20); 11:19:12 «frate <name>» → «brategiani» → "brothers". **Change:** a standing places list (US states, Georgia towns, the cities guests come from) in Names & words; «Christmas» kept next to Operation / Child / shoebox; hold a piece that ends inside a run of today's names. Effort: small.
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): Bible names of the passage and the welcome's names misheard, ~14.** Luke 19 was announced (19:32:35) and Zacchaeus heard «Zaheu», «Izaku», «Zak», «Zaku» → "**Zak**, come down quickly" (19:34:02), "I don't know what religion it would have been, **Zaku**" (19:34:53); Jonah (Nineveh's humility) heard «Ionute!», «Ioana», «Ion» → "**Son!** To no one.", "what **Ioana** says" (19:50:34-40); the guest preacher, welcomed by name at 18:16:10 («fratele Mitică Maftean»), → "brother **Mitrik**" 3× (19:17:02, 19:41:24, 19:45:38); the death announcement 18:33:44 «Tatăl fratelui Mihăiță Chira… a plecat la Domnul» (likely) → "Regarding brother Mihaiță, **Kira**, brother **Vin** with Kira has gone to the Lord" (who died is lost), then «familia Chira / Ker» (18:33:49, 18:34:47); «Satu Mare» → "from **the big village**" (19:53:35); «Copiii de la Sunday school» → «Sandiscul» → "the children from **Sandiscul**" (18:16:47; «Sunday school» was boosted on 11-09). **Change:** when a passage is announced (book + chapter), its main names (Luke 19 → Zaheu/Zacheu, Jonah → Iona) join today's names for the decoder boost and the repair (the 10-25 note above); the names said in the welcome (fratele + Name Surname) are learned for the rest of the service; Satu Mare and the church's place names in the standing list. Effort: small.
- **Done 2026-12-01 (2026-11-29 evening):** `heard_names.py`: an announced book + chapter → its names (capitalised words of the chapter the Bible never writes small: Luke 19 → Ierusalim, Zacheu, Ierihon, Avraam, Betfaghe, Betania; Jonah 3 → Ninive, Iona) join the Romanian boost and `names.repair_ro`; «fratele / sora [pastor, prezbiter, diacon…] Name Surname» (the surname not a Romanian word) is boosted and on the Names line for 3 h, never used to repair. Satu Mare in keywords_en.txt, a glossary row (kept as written) and the boost; «Sandiscul» → «Sunday school». Bench (clips): Zak / Zaku / Ioana / Sandiscul / the big village right; «Mitrik» still 2× (P05, P06: the boost did not change what was heard).
- **Seen again after done (2026-12-13 evening, log `2026-12-13_182923`, Quality, P1): Bible story names misheard and then replaced by a different Bible name or a place, ~9.** Lev 10 (Nadab and Abihu): 19:00:04 «o slujbă **cahni pe Iași**» → "a shameful service to **Iași**", 19:00:29 «omul și **din Iași** au pus ei foc» → "those **from Iași** set fire", 19:00:25 «fiii lui Aaron… cădelnița» → "you will be like Aaron, who did not bring **the rod**", 19:00:07 «foc **străin** pe altar» heard «**trăim** pe altar» → "**we live** on the altar"; Joshua 7: 19:45:08 «Și **Acan** s-a luat, a furat» heard «Aan» → "And **Ahithophel** took it" (a name the speaker never said); Num 22-24: 18:53:24 «Balaam… chemat de **Balac** să blesteme» → "called by Balak **or curses**", 18:53:56 «de când a **prorocit Balaam**» heard «proruși Baban» → "from the time **Babai** prophesied"; «pentru» / «pe pământ» heard as a name: 19:38:12 «**Petru** ca să-și proslăvească numele» → "**Peter** so that He may glorify His name", 19:49:28 «**Petera**, am zice» → "**Peter**, I say"; 18:54:12 «pentru **Costel** luminează» → "for **Costel** shines" (the star); 19:30:37 «Biserica **primară**» heard «Biserica **Briana**» → "about **Biserica Briana**" (Acts 2:47; «Briana» also 12-08). **Change:** when a story's anchor names are said (Aaron + foc, Iosua + Ierihon / nimicire, Balaam / Moab), its other names join the boost (Nadab, Abihu, Acan, Balac) like an announced chapter's names; the translator never writes a Bible name the Romanian does not have (Ahithophel, Peter from «Petru ca»); «Petru ca» / «Petera» with no cue = «pentru ca» / garbled; «Biserica primară» boosted, «Biserica Briana» → primară. **Effort:** medium.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `heard_names.StoryWatch` + `data/bible_stories.csv`: a story's anchor words said within 15 min (Aaron + foc / cădelniță, Iosua + Ierihon / nimicire, Balaam / Moab…) put its names in the boost and the near-miss repair, as an announced chapter's (Aan → Acan); `guards.invented_bible_names`: a Bible person in the English the Romanian does not have, not even misheard (Ahithophel, Peter), is retried; «Petru ca» → «pentru ca» with no Peter in this piece or the one before; «Biserica Briana» → primară. 2 + 3? → 5 of 5. Recogniser-only WER on the corrected sermons unchanged (luigi-mitoi 3.40 %, br-random-1 5.50 %, nelu-suciu 2.82 %).
- **New side effect of the names boost (2026-12-27 evening, log `2026-12-27_174828`, Quality, installed app, P1): "Emmanuel" in Scripture turned into a church member.** The names list (`keywords_en.txt`) has a person «Emanuel + a surname of three letters»; the boosted Romanian recogniser wrote that full name for the biblical title, 2×: 18:52:46 «Îl primim pe Domnul Isus Hristos, în prezent. Emanuel, Dumnezeu este cu noi» → "We receive the Lord Jesus Christ, **currently Emmanuel [surname], is with us**"; 18:42:00 «Emanuel, care tălmăcit înseamnă» heard as the name + «măcit» (saved only because the verse, Mt 1:23, was matched). The other recogniser (`multi`) heard «Dumnezeu este cu noi» and «care tălmăcit» right both times. **Change:** don't boost a full name whose first name is a biblical title or person used alone in sermons (Emanuel, Isaia, Ilie, Daniel, David…) unless the person was announced today; or drop the surname when `multi` has none after the same first name; «Emanuel» next to Hristos / «Dumnezeu (este) cu noi» = Immanuel. Effort: small.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) `names.boosted()`: a first name that is also a Bible person or an everyday sermon name reaches the recogniser only with its surname; the glossary note says Immanuel for the name of Jesus. All logs: ~35 wrong name repairs gone with idea 26's rule. In the replayed services six wrong names became the right ones.

## 3. Bible references: show the published verse — `done` — stream D: announced references tell Gemma the verse (step 1); stream H: verses recognised by their words are captioned with WEB / Cornilescu (step 2) · 2026-10-25: paraphrase not spliced, short verse words held, a verse matched one piece late redoes the previous caption, trailing mis-heard verse words dropped · 2026-11-09: no verse twice within ~30 pieces, tail completed, «N cu M» · 2026-11-15: a verse matched one part late replaces it, caption ends at the speaker's break, «N cu M» across a stop or a piece · 2026-11-29 morning: «versetul N» with no chapter keeps the announced chapter (never 4:7), an announced span is the verse source for the pieces after it, a caption never ends just before the verse's negation (Ez 22:28), a truncated book name kept («1 Tesalonic» → 1 Thessalonians 5:18), a verse already on screen not repeated; bench: verse lines 2 / 6 → 5 / 6 (Ps 106:47b still not matched) · 2026-12-01 (11-29 evening) `done`: a verse caption is the published text from its first word (the speaker's own rendering of the verse's first words goes, the published ones take its place; a short piece still inside the verse gets the next published words or nothing; a lead-in goes when the verse has its own speech tag; a wrong chapter is matched across the announced book); bench re-check of the verse stretches: 12 → 8 of 21 still wrong · 2026-12-10 (12-06 evening) `done`: no stop on a little word, the verse's first words kept · 2026-12-28 `done`: long clauses, passages read out, repeated verses

- **Evidence:** readings are announced ("Evrei, capitolul 6, versetul 10", "Proverbe,
  capitolul 19, versetul 22", "2 Corinteni 5 cu 7") and then read slowly in fragments, the case
  where translation is worst. `data/mt/bible_verses.jsonl` already holds RO/EN verse pairs.
- **More evidence (2026-10-24 11:40):** "Romani, capitolul 14 … versetul 7 până la versetul
  9" announced clearly, then read in 5 chunks. Best kept the meaning but not the published
  text: "none of us dies for himself", "if we live for the Lord, we live" (NKJV: "no one dies
  to himself. For if we live, we live to the Lord"). Exactly the case this would cover.
- **Unannounced quotes too (12:01, video greeting):** Philippians 1:21, "Hristos este viața și
  a muri este un câștig", came through as "I am a great Christian, Paul was saying. | **She
  died.** | it is a gain." Matching well-known verses by their words (not only after an
  announced reference) would catch the famous ones.
- **(12:02):** "Psalmul 139, versetul 16" and "Psalmul 56 … versetul 8" announced, then read
  in 5-6 chunks: "your eyes saw me, and in the book. | All the days that were allotted to me
  were written." and "sunt scrise … și au | fost scrise" → "are been written" (ungrammatical
  English from a split). The published NKJV text would have been clean.
- **Gemma already knows the verses (12:03):** for Revelation 14:13 it produced the published
  wording, and even ran ahead: "who said, 'Write: Blessed are the dead who die in the Lord
  from now on.'" then the next chunk repeated "of those who die in the Lord". Psalm 56:8
  ("You collect our tears in your bottle") was right too. A cheaper first step than a verse
  database: after an announced reference, tell Gemma the reference in the prompt ("the
  speaker is reading Revelation 14:13; use the NKJV wording, translate only this part") so
  it stays aligned instead of running ahead.
- **(12:16, Psalm 103:14-17, not announced):** "își aduce aminte că suntem țărână" (that we are
  dust; recognised "țări. | țărm") → "that we are **a nation** … earth"; "bunătatea Domnului
  ține în veci peste cei ce se tem de El" → "we hold fast to what we fear Him". A famous
  funeral psalm: matching by its words would have given the published text.
- **(12:21):** Job 5:7 quoted in a sermon, "Omul se naște ca să sufere, precum | scânteia ca să
  zboare" → "Man is born to suffer. … just as | the spark, so that it may fly" (NKJV: "man is
  born to trouble, as the sparks fly upward").
- **His favourite verse, reversed (12:28):** Psalm 71:3, "Fii o stâncă de adăpost pentru mine,
  unde să pot fugi totdeauna! Tu ai hotărât să mă scapi" (You have decided to *save* me),
  recognised "să mă scap" → "You have decided to **cast me off**": the opposite, about the
  verse the family chose for him. And Psalm 103:17 "ține în veci" (recognised "în vechi") →
  "holds in the old **[testament]**": Gemma added a bracketed guess of its own.
- **Wrong books (13:36):** Isaiah 34:16 ("Căutați în cartea Domnului și citiți! Niciuna nu va
  lipsi") was announced as "34 cu 16 din cartea **Poc**" (recognised) → "from the book of
  **Revelation**", then "pe Poc, capitolul 3, versetul 16" → "the book of **Job**, chapter 3,
  verse 16": two different wrong references on screen. When the book name is unclear, better to
  show the numbers only, or match the verse text ("Niciuna nu va lipsi") to find the book.
- **Change:** detect a reference in the Romanian, then match the next phrases against that
  verse's Romanian text and caption the published English (NKJV/ESV-style) instead of
  translating fragment by fragment.
- **Effort:** medium; needs a full RO/EN Bible text with a license that allows it.
- **A verse's first chunk misses the match (2026-10-25 09:48:32, Quality, Daniel 3:17-18,
  announced: "versetul 17 din 3, Daniel", "versetul 18 spune așa"):** "să știi, împărate, că
  noi vom sluji Dumnezeu." → "know, **emperor**, that we will serve God." then the verse
  matcher caught the next chunk: "your gods or worship the golden | image which you have set
  up." On screen: "we will serve God. your gods or worship the golden image": the verse's
  meaning ("we will **not** serve your gods") reversed. The recogniser dropped "nu" and heard
  "dumnezeilor" as "Dumnezeu." on the chunk boundary. **Change:** when a verse is matched,
  look back one chunk: if the previous chunk overlaps the verse's opening words (here "să
  știi, împărate, că noi"), replace/retract it (Remove last) and caption the verse from its
  start; also glossary `împărat(e)` = king (Bible usage). Small-medium (stream H code).
- **A paraphrase spliced with the published verse (09:49:32):** "și 139 și multe versete din
  Biblie sunt care. că el ascultă rugăciunea, de aceea, toți oam[enii]" matched Psalm 65:2
  (score 0.97, 9 words, no reference announced) and came out "…many verses in the Bible are
  which that **He You who hear prayer, all men will come to you. the**": third person turned
  to "You", the verse glued mid-sentence. **Change:** with no announced reference, take a
  matched verse only when the chunk *is* the verse (covers most of the chunk, starts near a
  clause start), else translate normally; never splice a verse into the middle of a chunk.
  Small (stream H thresholds), bench on this clip.
- **Junk where the spoken chunk and the verse don't line up (2026-10-25):** Genesis 32:28-31
  (10:11:59-10:12:21): "but you will be called Israel. **who fights against God but Israel**";
  "called the name of the place **on Him**, the face of God"; "as he passed over **Please**"
  (a cut "Pl[enuel]"); "the man touched **conclusions**" (the reader's self-correction
  "încheieri… încheietura"). Matthew 28:20 (10:43:39): "all things that I commanded **And
  behold.** | **you.** Behold, I am with you always": the chunk's own "Și iată" translated and
  then the verse's "Behold" again. **Change:** inside a matched verse, caption only verse
  text; drop the chunk's leftover words that fall within the verse span (keep words before
  its start / after its end), and never mix Gemma's output into the verse.

- **More evidence (2026-10-25 evening, marked):** 18:10:14 "Să nu vă înșelați, prea iubiții mei
  frați." → "**Let** Don’t be deceived, my beloved brothers.": the verse caption (James 1:16 WEB)
  was put after a stray "Let" left from the previous piece. Also 18:10:36 «Știți bine lucrul
  acesta, prea iubiții mei frați?» (James 1:19a) → "So, then, my beloved brothers, let": the
  verse text runs one clause ahead of the speaker, fine here but it reads as cut off.

- **(2026-10-25 evening, shown) 18:16:05** «să facem tot ce este bine și plăcut înaintea
  Domnului» → "to do everything **that which was** good and right in the Lord": a verse
  (Deuteronomy 12:28-style wording) spliced into a prayer phrase, its tense and its cut-off end
  ("…in the Lord['s sight]") kept. The no-reference rule in this idea's 09:49:32 entry would
  have translated it normally.
- **Verse pre-empted (2026-11-01 10:01:07, shown, marked):** after "1 Corinteni 11 … începând
  cu versetul 23." the next words were the preacher's own, «să fie cu luare aminte la Cuvântul
  Domnului» (let us pay attention to the Word of the Lord), but the caption was "**for I
  received from the Lord...**": the verse's opening, which the next piece then gave again in
  full. Announced-reference mode let Gemma put the verse in place of a phrase that wasn't it.
  Check: a piece shares few words with the verse → translate it, don't use the verse. Same
  passage, good: v. 23-24 then came out in the published wording. Also: the recogniser's
  mid-phrase periods carry into the caption ("God honors. our desire", "Scripture to. 1
  Corinthians"); drop a period followed by a lower-case word.
- **Same sermon, 10:45:05-10:45:09 (shown, marked):** the preacher retold v. 23-24: «în noaptea
  în care a fost **vândut**» → "on the night he was **sold**" (the verse's "betrayed" wasn't
  used: the retelling missed the verse match), then «El a luat o pâine. și după ce a mulțumit…»
  → "He took a loaf of bread. **took bread.** When he had given thanks, he broke it": the
  verse spliced in after the paraphrase, so "took bread" twice. When the verse is spliced,
  drop the paraphrase's matching words. Glossary: «vândut» near «noaptea» + Isus = betrayed.
- **More evidence (2026-10-30 rehearsal replay, logs `2026-10-30_172253` Best / `_172815`
  Quickest, P1):** Scripture read in pieces and not matched came out wrong: 17:27:52 John 15:2
  «pe orice **mlădiță** care este în mine» → "in every **young woman** who is in me" (Jesus'
  words; the next piece matched the verse, "Every branch that bears fruit"); 17:27:46 «adevărata
  **viză**» [viță] → "the true vine" (fine in Best) but Quickest 17:33:05 "the real **visa**",
  «vierul» → "**The owl**"; 17:25:25 John 6:32 «pâinea din **germana**» [din cer, mana?] → "the
  bread from **Germany**"; 17:24:50 «în **număr**, capitolul 21» (Numeri = Numbers 21) → "in 21"
  (book dropped; Quickest "in the number"); 17:25:47 «de 11 ori este scris» (written 11 times)
  → "chapter 15, **verse 11**" (an invented reference); «Moise și la **Ron**» (Aaron) → "Ron".
  Book names said in the plural/inflected form (Numeri/număr) and well-known verse words
  (mlădiță, vier, viță) could feed the verse matcher's book table and the decoder boost.
- **Seen again after done (2026-11-08 morning, log `2026-11-08_090143`, P2): verses doubled or
  spliced 10 times** (the full list is in "Rest of Sunday 2026-11-08" below). EN→RO: 10:34:30 Luke 7:47
  «…păcatele ei, **De aceea îți spun: Păcatele ei**…»; 10:43:08 Eph 4:30 «pecetluiți pentru ziua
  răscumpărării» twice; 10:45:24 John 8:11 NLLB's line then the Cornilescu with a stray «”)». RO→EN:
  11:43:06 Prov 27:18 "who takes care of a fig tree. Whoever tends the fig tree shall eat its fruit.
  **He** And there is"; 11:53:00 Luke 24:17 "What kind of words are these that to them, "What are you
  talking about"; 11:54:02 Luke 24:21 "we were hoping, But we were hoping"; 11:58:43 Phil 4:6 "Do not be
  anxious about anything, In nothing be anxious". Friday 2026-11-06 too (19:56:57 Mark 6:41, 20:38:36
  Ps 23:4). Missed matches that left Scripture wrong: 09:26:42-48 Luke 17:20-21 → "will not strike
  it… they are in joy"; 10:58:41-43 Gen 22:17 «sămânța ta va umple pământul» → "**a little land**".
- **Seen again after done (2026-11-08 evening, log `2026-11-08_173244`, Best, P2; clone run started 17:32, so probably with the afternoon's 40 % rule):**
  verse words still shown twice or as tails, ~10 times: 18:54:21 «cum mi se poruncise» → "**and in the evening my wife
  died.** So I did in the morning…" (Ezek 24:18 repeated from the line before); 19:40:55 "**to be moved. He who keeps
  you** will not slumber" (Ps 121:3 repeated 36 s later); 19:49:52 "**as the psalmist says.** “Be still…" (repeated);
  20:02:28 "**the elders obtained approval.** By faith…" and 20:02:50 "even though he is dead. **being dead, still
  speaks**" (Heb 11); 18:54:06 «picioare nuț» → "**feet yet.**" (a stutter got a verse fragment). Isaiah 8:18 caught one
  piece late ("**me** are for signs…", 18:52:49). References split at a piece end stay unconverted: 18:48:53 «[Matei 24] /
  cu 3» → "**with 3**", 20:04:18 «Proverbe 12. / 24 cu 10» → "**24 with 10**" (Prov 24:10). **Change:** remember the
  last captioned verse span and never caption it again within ~2 min unless re-announced; a verse fragment under 4 words
  needs an announced reference; map «X cu Y» to X:Y also when X ends the previous piece. Effort: small.
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** a verse shown in the last ~30 pieces is not captioned again (unless the reference is announced again); when a verse match ends 1-3 words before the verse's end, the caption takes the verse to its end and those words are dropped from the next piece; «N cu M» after the book = chapter N verse M, «cu M» after an announced chapter = verse M; a fragment under 4 words is captioned only inside the announced reference. **Bench** (19:13:55 clips, 39 marked errors): still wrong 17 → 16 (Heb 11:2 tail no longer repeated; Proverbe 24 cu 10 still uncertain, the replay starts after the book was named); luigi-mitoi chrF++ 62.56 → 62.51, BLEU 35.11 → 35.15 (noise); Gemma 0.64/1.04 → 0.64/1.05 s, recogniser 0.23/0.26 s.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): verses doubled, spliced or mis-referenced ~16 times** (full list in "Rest of Sunday 2026-11-15" below). Doubled: 09:54:12 John 7:37-38 ("I am the living water," He said, … “If anyone is thirsty…”), 09:55:50 John 10:9 "I am the door, I am the door", 10:41:57 Eph 1:3 "the Father of our Lord Jesus Christ, be the God and Father of our Lord Jesus Christ", 11:51:56 Jer 31:3, 11:55:12 John 1:18, 11:59:59 Rev 2:4 "But what I have against you is that But I have this against you". Spliced: 09:12:39 / 09:32:32 Isa 56:1 "…do what is right, **for my**" (verse tail where the speaker stopped), 09:15:53 "who holds it fast; **who keeps** And may God help…", 09:54:52 "John 6:35 **to them,** “I am the bread of life". References: 09:33:37 «26 cu 24» → "26 with 24", 10:41:36 «Coloseni 1 cu. 13 și 14» → "1 with. 13 and 14", 11:55:07 «cu 18» → "with 18", 11:51:10 «Romani 2 cu 4» heard «Romani 4, 2 cu 4» → "**Romans 4:2, 4**" (the wrong verse), 11:49:36 «Efeseni 5» → "**FS 5**". The doubles look like Gemma translating the verse from the source and the matcher then adding the published text: the published verse should *replace* Gemma's caption of the same words, not follow it; and «N cu M» needs to survive a full stop or a piece break between the numbers.
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P1): with the morning fixes installed, verses still doubled 4×.** 18:34:55 1 Cor 13:13 «dar rămân aceste trei» → "and now, but these three remain: **But now faith, hope, and love**"; 18:39:53 / 18:39:58 Eph 2:8-9 "is the gift of God, not through works." | "**it is the gift of God, not of works**, that no one would boast"; 18:44:26 / 18:44:27 John 17:20 "and, please, not only for them, but also for those who want." | "**and, please, not only for them**, but for those also who will believe in me"; 18:46:36 / 18:46:40 John 13:35 "By this the world will know, brother Joseph said, if we love one another." | "**By this the world will know, brother Joseph said, at any time.** If we love one another…" (the previous caption re-emitted with "at any time" invented). The good stretch: John 17:16-23 (18:36:15-18:37:15) came out clean in the published wording, one piece each.
- **Seen again after done (2026-11-15 evening, P1): references split at a piece end, both directions.** 18:35:14 / 18:35:18 «Deschidem Evanghelia lui Ioan, la capitolul **7.**» | «**17**, pentru că…» (capitolul 17) → "the Gospel of John, **chapter 7**." | "17, for…" (the wrong chapter on screen); 19:58:20 / 19:58:24 EN→RO "Ephesians 4." | "17. You must no longer live." → «Efeseni 4.» | «**17 ani.** Nu trebuie să mai trăiești.» (17 years old; "you must not live anymore"); 18:39:32 / 18:39:37 «și **Nefeseni.** | **28 cu 9**» (și în Efeseni 2, 8 cu 9) → "and **the breath**." | "**28:9** says…" (Ephesians has 6 chapters); 18:36:08 / 18:36:15 «pagina Cornilescu. | 1049.» → the page number dropped. **Change:** before translating, join a number that opens a piece with a «capitolul N.» / «<Carte> N.» / "<Book> N." that closed the previous one (and hold a piece ending on «capitolul N» or a book + number for ~0.7 s); a chapter beyond the book's last («Efeseni 28») read as chapter + verse (2:8); «Nefeseni» = «în Efeseni» in the book table.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** a verse matched one part late (`replace_prev` on a later part of the same phrase) drops the translator's caption of the part before it when that part says the verse again (John 10:9, Eph 1:3, Rev 2:4); a redo across phrases keeps only the previous parts that don't repeat the verse (John 7:37); a caption ends at the published text's break when the speaker stopped there and never on my/your/his… ("for my", "who keeps"), and doesn't start on a 1-2 word fragment ("out, “If anyone"); «Geneza.» | «26 cu 24» and «Ioan 1, 18» | «cu 18» keep the reference, «1 cu. 13» loses the recogniser's stop, "N with M" in the English becomes N:M. The bench now scores a caption a redo replaced as not shown (it was counted twice). **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 6 → 0: no doubled verse, "Genesis 26:24".
- **Seen again after done (2026-11-22 morning, log `2026-11-22_090956`, P1): Scripture wrong or cut 7×** (details in "Live notes, Sunday 2026-11-22"). 10:07:50 Heb 13:11 «trupul **dobitoacelor**» → "the bodies of the **blasphemers**" (not matched: the speaker put «în versetul 11» inside the verse); 09:42:44 Heb 13:14 "an enduring city, **is that which is to come**" ("but we seek" lost); 09:21:35 Luke 17:16 "at **Jesus’ giving** him thanks" ("feet" lost); 09:21:00 Luke 17:11 "Jesus was going to **As he was on his way** to Jerusalem" (splice); 09:42:36 Heb 13:12 "therefore also Jesus," then "Therefore Jesus also…" (doubled after a 4-word piece); 11:20:04 «1 Ioan 2 cu 27» (book not heard) → "**Read 1, 2, and 27**"; 11:25:31 «Psalmul 116, 12-19» → "**Psalm 116:219**". **Change:** fill a 1-4 word gap against the full WEB verse; tolerate an inserted «în versetul N» when matching; redo a previous caption of < 5 words when the next piece matches the verse; a verse number above the chapter's length is a range (116:12-19).
- **Seen again after done (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): an invented verse and two garbled verse splices.** 16:22:51 «Solomon spune în Eclesiastul, capitolul 4, versetul 4, că tot ce se întâmplă în lumea asta e din pizma unuia împotriva altuia» (no verse match) → "Solomon says in Ecclesiastes 4:4, \"**For all that is in the world is vanity**\"" (invented; WEB 4:4: "…all the labor and achievement that is the envy of a man's neighbor"); 16:14:45 1 Cor 7:28 matched twice (`replace_prev` + `near`) → "…If a virgin marries, she has not sinned. **but these things Yet such will have oppression**" (the doubled splice of 11-15 evening again); 16:27:07 Prov 2:3 (`replace_prev`) → "…if you ask for wisdom **yes**, if you call out for discernment…" (preacher's paraphrase and the verse both kept). **Change:** when a reference is announced and not matched by words, put the WEB text of that verse in Gemma's note (step 1), or caption the speaker's words without a quoted verse; one verse per reference per caption (drop the `near` copy when a `replace_prev` of the same ref is in the caption). Effort: small.
- **Seen again after done (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): verses mis-referenced, doubled, cut or not matched, ~12.** 09:40:16 «cum spune Psalmul în versetul 47» (Ps 106 announced 09:35:37) → "Psalm **4:7**", then 09:41:44 Ps 106:47b not matched → "let us **draw near** from the midst of the Gentiles"; 09:21:29 Ps 102:1-2 began with "Let my cry come to you." already on screen, tail "Answer me quickly" added though the speaker ended «când strig: Amin»; 09:36:59 Ps 106:1 shown twice ("for He is good." | "for he is good, for his loving kindness endures forever"); 10:05:12 Ez 22:28 cut before the negation → "saying, ‘The Lord God says,’ when the Lord has" (reads as the opposite); 10:25:39 Mt 9:13 «ci pe cei păcătoși» heard «și pe» → "for I came not to call the righteous, **and the sinners**" though Mt 9:1-13 was announced at 10:23:32; 09:59:43 1 Jn 2:17 «cine face voia lui Dumnezeu rămâne în veac» (heard «în viață») → "the will of God remains **in life**" ("whoever does" lost, not matched); 11:51:58 1 Thes 5:18 matched but the caption began "5:18 says:" (the book dropped). EN→RO: 11:05:14 Ps 73:3 Cornilescu spliced onto a partial, 11:07:22 Ps 73:25 twice + «Dar tu.», 11:05:53 "Psalm 73" heard "33". **Change:** «versetul N» with no chapter keeps the announced chapter (never split 47 into 4:7); an announced reading (book + chapter + verse span) is the verse source for the pieces that follow; never end a verse caption just before the verse's negation; a matched verse keeps the reference words the speaker said; boost «în veac» (often heard «în viață»). Effort: small.
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): Luke 7 and Nehemiah spliced into broken English, Job 42 not matched, ~10.** 19:53:14 Luke 7:23 «fericit de acela pentru care eu nu voi fi un prilej de poticnire» → "blessed is the one who **I will not be a no occasion** for stumbling in me."; 19:52:29 Luke 7:19 → "**You you he who comes**, or should we look for another?"; 19:52:47 Luke 7:22 → "Go and tell John the things which you have seen **heard?**"; 19:53:36 Neh 4:20 → "rally there to us. **you will hear.**"; 18:30:18 Luke 18:42 → "And the Lord Jesus says to him: **And Jesus said to him:** Receive your sight."; 19:49:02 Luke 22:32 → "when you turn to God **when once you have turned again**, establish your brothers"; Job 42:4-6 announced as «capitolul 4» (heard; 42) and read 19:28:38-19:29:13 not matched → "**when he was bought directly by God**… to repent. **in and in ashes**"; 18:29:10 1 Kings 3:5 «Cere ce vrei» (heard «Cerem») → "**I desire.**". EN→RO: 19:07:24 Ps 100:3 caption gave vv. 1-3 again after vv. 1-2 were shown; 19:10:59 Gal 4:7 cut at «Așa că nu mai ești rob,»; 19:11:03 «Și dacă un fiu **și dacă ești fiu**». **Change:** a verse caption is the published text alone from its first matched word (never the speaker's leftover words inside the span, as idea 3 asked on 10-25: "You you", "I will not be a no", "seen heard?"); a speaker's lead-in («Și Domnul Isus îi spune:») is dropped when the verse starts with its own speech tag; «capitolul 4» right after «Iov» with verse words from 42 → match by words across the whole book. Effort: small.
- **Done 2026-12-01 (2026-11-29 evening):** `verses.Matcher` gives a caption that starts mid-sentence its sentence's first published words (`lead`); the pipeline takes out the speaker's own rendering of them before it (more than half its words in the verse, or 1-2 words) and puts the lead in («…ucenicii săi, Tu ești» → "…His disciples, “Are you he who comes…"; Luke 22:32 "He says, You, when once you have turned again…"). A piece of 1-8 words right after a verse caption, all words in the verse not yet captioned and starting in lower case, gets the next published words that say it («auzit?» → "and heard.") or nothing when the caption just shown said it (Neh 4:20 «o veți auzi»); otherwise it is translated. A lead-in ("And the Lord Jesus says to him:") goes when the caption starts with its own speech tag. A region found by its words inside the announced book counts as near («Iov … capitolul 4» → Job 42:5-6 matched). Two regressions seen on luigi-mitoi and fixed before the commit: 1 John 4:4 «și i-ați biruit» shown as nothing, Ez 3:18 "If I say to the wicked," taken out. Bench (verse stretches re-check, 10 min): 12 → 8 of 21 still wrong; Luke 7:22, 22:32, Neh 4:20, Job 42 right; Luke 7:23 kept "whom I will not be" (fixed after the run: «whom» a stop word).
- **Seen again after done (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P1): a wrong verse spliced, verses spliced mid-sentence, the Lord read as "sir".** 10:59:33 / 10:59:41 «…de la Philadelphia, 2» / «Corinthen 13 cu 11 … fraților, fiți sănătoși, desăvârșiți-vă, trăiți în pace» (2 Cor 13:11, the book number at the end of the piece before) → the published **1 Cor 13:11** "When I was a child, I spoke as a child…" (a verse the speaker did not say, matched on the reference alone); 10:59:55 Prov 17:1 spliced onto the speaker's lead-in → "that you are the Lord's Supper today **than a is a** dry morsel with quietness…" («mai ales că e și cina Domnului astăzi» lost); 09:22:35 Mt 15:27 → "But she said, “Yes, Lord, … masters’ table.” **of the master.**" after "But, Lord," she said. (trailing words not dropped, the address twice); 11:13:39 Ps 96:1 «Cântați Domnului o cântare / nouă» heard «Cântați, domnule» → "Sing, **sir**, a song." / "**to us.**" (not matched, cut before «nouă»); 11:01:28 Jn 21:2 «Toma, zis Geamăn» → "Thomas said: **James**… from the town of **Capernaum**" (not matched although John 21:1-14 was announced at 10:56:19 and read at 10:56-10:58); the reading itself (paused) matched only some verses (10:56:47 "a Petru Toma of Capernaum", 10:58:02 «nu s-a rupt mreaja» → "they would not have been ashamed"). **Change:** join a bare book number at a piece end to the next piece's book name before matching; a verse is spliced only if ≥ 3 of its content words are in the speech (1 Cor 13:11 shares none with «fiți sănătoși, desăvârșiți-vă»); drop the speaker's partial words before the splice point; never end on words that repeat the verse end; an announced reading (Jn 21:1-14, 1 Cor 10:16-17) stays the verse source through the sermon's re-quotes; «Cântați Domnului» never "sir" (idea 11). Effort: medium.
- **Monthly check 2026-12 (live services, 2026-11-16 → 12-13 vs 10-19 → 11-15):** first word on screen 5.7 → 10.5 s, caption latency 2.2 → 4.9 s; short captions 14 % → 5 %. Most likely the sentence buffer turned on by default (f9a4afe, 2026-11-18: "first words ~6 s later"), a trade for whole-sentence translation; the bench (3× replay) shows translation better (luigi-mitoi chrF++ 65.5, BLEU 40.6). A hint only: live numbers move with the speakers.
- **Seen again after done (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1): verses unmatched, cut, doubled or wrong, ~8, both directions.** RO→EN: 19:22:54 Is 9:4 read again («versetul 4 spune în continuare», 19:22:24), «care îi lovea spinarea, nu iaua celui» (nuiaua split in two) not matched → "who **loved the spinach**, did not take any." (the verse was captioned at 19:11:39, so the no-repeat rule probably blocked it); 19:35:28 Ps 51:12 «dă-mi iarăși bucuria mântuirii tale» (verse 12 announced at 19:35:19) → "He says one thing, **create in me a clean heart**, me the joy of your salvation" (v. 10 put in; the `lead` "Restore to" not used); 19:24:19 Is 61:1 (`replace_prev`) → "He sent me to heal **He has sent me** to bind up the broken hearted"; 19:16:31 Is 9:1 spliced into the speaker's paraphrase → "the darkness will not reign forever on the earth **for her who was in anguish**"; 19:32:58 Is 9:6 cut → "and the government will be" ("on his shoulders" lost though said). EN→RO: 18:28:28 Gen 41:41 said whole ("…over all the land of Egypt") → «Uite, îți dau stăpânire **peste**» (cut before «toată țara Egiptului»); 18:44:44 Gen 41:50 in two pieces: the first by NLLB «**52 de ani.** Iosif **a născut** doi fii…» (the verse number read as years; Joseph gave birth), then the Cornilescu spliced «pe care Asenat și care i-a născut Asnat…» (the `lead` did not replace the first piece); 18:28:00 Gen 41:37-38 (`replace_prev`) began mid-verse «au plăcut lui Faraon…». **Change:** a re-announced verse («versetul N spune», "verse N says") lifts the no-repeat block; a caption is never cut before the verse end when the speech covers it (Gen 41:41, Is 9:6); a `lead` replaces the previous piece's translation across pieces (Gen 41:50) and the translator's own verse words (Ps 51:12); one copy per `replace_prev` (Is 61:1); "fifty-two." right before the verse's words = verse 52, never «52 de ani». Effort: medium.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) a verse caption that would stop on a little word ("…will be", «…peste») runs on up to 4 words to its clause's end where the speaker's clause ends too (Is 9:6 → "on his shoulders."); a caption 1-2 words after the verse's start begins at the start ("Restore to me the joy"); a short piece inside the verse prefers the published words not shown yet; when a verse replaces the piece before, only that piece's last clause goes if it says the verse (Is 61:1: coded, the doubling did not reproduce); a bare "fifty-two." after "verse…" is "Verse fifty-two." Mid-clause running on doubled Is 61:10 and lost Is 9:7's David's throne in the first run; limited, both right in the rerun of the stretch. Not done: Is 9:4 (pieces too short and misheard, not the no-repeat rule), "create in me a clean heart" (Gemma), Gen 41:50's doubled «pe care Asenat și», Is 9:1 spliced into a paraphrase. Gen 41:41 was not matched at all in the replay, so its cut is covered only by the code.
- **Seen again after done (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, P1): the speaker's words and the verse both on screen, a verse that contradicts the preacher, book names dropped, ~7.** 11:55:29 Phil 2:4 «Fiecare din voi să nu se uite la foloasele lui» → WEB "each of you not just looking to his own things, but each of you **also**" while the preacher's point (11:55:52-11:56:38) is that this «și» / "also" is not in the early manuscripts (shown); 11:54:38 «1 Corint, versul, capitolul 10, versetul 24» → "again, **10:24**." and 11:56:58 «Capitolul 1 Corinthini, capitolul 13» → "where, **chapter 13**" (the book lost, shown); 09:47:08 2 Chr 7:14 «Îl voi asculta din ceruri» (announced 09:46:11) → "**I will listen to You**." (not matched, shown); log `2026-12-13_090814` 09:09:51 1 John 1:9 → "and righteous to forgive us **the sins us** from all unrighteousness", 09:10:23 1 John 2:1 «avem la Tatăl un Mijlocitor, pe Isus Hristos» → "we have **the Father as an Intercessor**, in the righteous Jesus Christ" (not matched; paused). Before the fix (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality): 1 Pet 1:3-4 read three times and each time the verse caption repeats what the speaker just said: 19:36:48 / 20:39:36 "**Blessed be the God and Father** of our Lord Jesus Christ, who…" after "Blessed be God, the Father…"; 21:20:51-53 (shown) "You are guarded by the power of God through faith, | **who by the power of God are guarded through faith** for a salvation…". **Change:** a verse caption never repeats words the previous caption already showed (trim its lead to the first new word); «Corint», «Corinthini», «Corinteni» (any case) in `data/bible_books.csv`; an announced reference (2 Cronici 7:14) is matched to the end of its verse; when the speaker then discusses a word of the Romanian verse, prefer the speaker's rendering (or Cornilescu's wording) over WEB. Bench on the corrected sermons and these lines. **Effort:** medium.
- **Seen again after done (2026-12-13 evening, log `2026-12-13_182923`, Quality, shown, P1): 1 Cor 10:5 cut before its negation twice, verses spliced into the speaker's words, a book name lost again, ~8.** 18:49:33 / 18:49:38 «Totuși, cei mai mulți dintre ei nu au fost plăcuți lui | Dumnezeu, căci au pierit în pustiu» → "**However with most of them,**" | "God, for they were destroyed" and 19:24:32 «…în versetul 5, totuși cei mai mulți dintre ei n-au fost plăcuți lui Dumnezeu» → "…in verse 5, **However with most of them,**" (WEB's "God was not well pleased" dropped both times: the point of the sermon lost); 18:59:17 «1 Corinthen, capitolul 10, despre idolatrie» → "**10**, about idolatry." (book and "chapter" lost, as 12-13 morning); 18:53:01 Num 24:17 → "I see him, but not now. **I see him, but not now.** I see him, but not near." (the half already shown repeated); 18:55:00 John 1:11-12 → "**and those who were his own didn’t receive him.** who received Him were given the right…" (v. 11 repeated, "But as many as" lost); 18:35:32 Mt 6:33 → "God, Jesus says: **seek But seek first** God’s Kingdom"; 18:35:41 "and all **and all** these things"; 19:43:23 1 Cor 10:13 spliced mid-sentence → "the Jews had the same privilege **No temptation has taken you**…". EN→RO (log `2026-12-13_181558`, shown): 18:25:27 "verse thirty two he says For your heavenly father knows…" → «…el spune **Fiindcă toate aceste lucruri neamurile le caută.** Tatăl vostru cel ceresc știe…» (Mt 6:32a, which the speaker did not read, put in). **Change:** a verse caption never ends on a WEB fragment that stops before the verse's main verb / negation ("However with most of them," → run on to "God was not well pleased"); trim the verse's words already on screen (Num 24:17, John 1:11); drop the speaker's partial words before the splice point ("seek But seek"); «Corinthen» in `data/bible_books.csv` (the morning's change); EN→RO: splice only the part of the verse the speaker said. **Effort:** medium.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `verses.Matcher`: a caption runs past a WEB fragment that stops before its verb or negation (1 Cor 10:5 "God was not well pleased"), never on into words the verse says again later (James 4:8 doubled in the first try), snaps forward only (James 4:7); the speaker's partial words before a splice go ("seek But seek", "and all and all"); EN→RO: an English reading of the announced passage in another version (NKJV Mt 6:25-34) gets Cornilescu's words for the part read, only inside the announced verses, ≤ 2 extra words each side, the lead put in only when it is not longer than what it replaces (2 Tim 2:22 "along along" in the first try). 0 + 1? → 6 + 1? of 7 (E05 John 1:11 ok?); English Mt 6:25-34 3 → 10 verses captioned. Num 24:17 "I see him, but not now" twice is the WEB's own text ("I see him, but not now. I see him, but not near."), not a bug: taken out of the list.
- **Seen again after done (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P2): verses doubled, cut or not matched after 09:28.** 09:41:20 / 09:41:24 Ex 32:1 (English devotion, EN→RO): the speaker's piece and then the whole Cornilescu verse, so «s-au adunat la Aaron» is on screen twice; 10:29:14 / 10:29:17 1 Jn 4:9 given twice in a row ("but the love of God toward us was manifested…" both times); 10:20:57 / 10:21:07 and 10:48:27 Gal 4:6 cut: "And because you are children," / "God sent out the Spirit who calls, Abba" ("of his Son into our hearts" lost; the speaker said it, as «Fiului Samu», idea 28); 10:51:34 «Ava, adică Tată, binecuvântat să fie…» → only "blessed be in the name of the Lord" (the verse tail already given). Not matched: 10:20:22 Is 9:6 repeated by the preacher → "they will call Him Wonderful, **Counselor of God mighty**!" / "**The Father of the eternal ones**" though Is 9:6 had been matched 20 min before (10:01:34); 10:35:25 Mt 11:29 ("Laugh at me, for I am blind", idea 28); 10:26:47 Heb 10:6 "you have not received **any burning at all**" (burnt offerings). Book lost: 10:25:35 «Efeseni 1:9» heard «Efeni» → "in 1:9". **Change:** after a verse is spliced, the next piece drops the verse words already shown (no repeat) and a split verse keeps its middle; a verse matched earlier in the service is tried first when its words come again; «Efeni» → Efeseni in the Bible-book repair. Effort: medium.
- **Seen again after done (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, English sermon EN→RO 19:21-19:47, P1): Scripture cut, doubled, garbled or not matched, ~9.** 19:34:52 Gen 49:10 "The scepter shall not depart from Judah, nor a lawgiver from between his feet until Shiloh comes" not matched → «Sceptrul nu se va îndepărta de Iuda, **și șeful nu se va îndepărta de la șeful lui** până când nu va veni Șilo.» (Cornilescu: «nici toiagul de cârmuire dintre picioarele lui»), then «și el și la el va fi **opusă** ascultarea de» / «oameni.»; 19:35:32 2 Sam 7:12 → «Când ți se vor împlini zilele și vei fi culcat cu părinții tăi, **Eu îți voi ridica Tu,**» ("your seed after you" cut off; «sămânța ta după tine»); 19:37:32 Lam 3:22 → «Spune, prin mila Domnului, **noi Lui nu sunt la capăt, pentru că compasiunea lui Nu da greș.**» (published words and NLLB's mixed; «Bunătățile Domnului nu s-au sfârșit, îndurările Lui nu sunt la capăt»); 19:40:01 Is 7:14 → «Iată, fecioara va rămâne însărcinată, va naște un fiu **Și o vei face. Spune-i Emmanuel.**» («și-i va pune numele Emanuel»); 19:33:40 / 19:33:44 Gen 12:1-2: the published verse spliced after NLLB had already said it, with a phrase doubled: «din rudenia ta și din casa tatălui tău și vino în țara pe care ți-o voi arăta… **îți voi face un nume mare îți voi face un nume mare**»; 19:28:59 / 19:29:03 Gen 3:15 → «15 și **I** Vrăjmășie voi pune între tine și femeie,» / «între sămânța ta și sămânța» (stray "I", verse cut before «ei»); 19:45:21 Phil 4:6 «…cu mulțumiri. **către Dumnezeu.**» (tail doubled). Also in the children's program (EN→RO, paused): 18:38:14 / 18:38:19 Mt 2:3 given twice («Când a auzit… regele Irod s-a îngrijorat» then «Când a auzit împăratul Irod acest lucru, s-a tulburat…»), 18:39:42 Mt 2:9-10 twice. Right: Micah 5:2 (19:40:32), Prov 21:1 (19:42:18), Is 64:6 (19:32:20). **Change (EN→RO path):** one published copy per verse: when a verse is spliced, drop the words already shown by the piece before (and do not splice what NLLB has already given); never end a verse caption before the verse end when the speech covers it (2 Sam 7:12, Gen 3:15); a partial match is the published text or the translation, never a mix (Lam 3:22, Is 7:14); a verse matched on a misheard line ("north a lawgiver") tried with a looser match when the reference was just announced ("Genesis chapter 49, verse 10" at 19:34:45). Effort: medium.
- **Seen again after done (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P1): in a chapter being read aloud, single verses fall back to Gemma and come out wrong; others are shown twice.** Not matched: Ez 12:22-23, right after 12:21-22 was shown as published: 11:23:20 «a vedeniile rămâne **împlinite**» (neîmplinite) → "the prophecies remain **fulfilled**"; 11:23:29 «**Voi face** să înceteze acest cuvânt» → "**You** will cause…" (I will); 11:23:40 → "the fulfillment of every **judgments**, and they will come" (every vision). John 11:23 after 11:21: 11:17:28 «23-2 Isus i-a zis: Ftele tău, va învia!» → "Your **son** will rise!". Luke 4:29, announced as «Pune-te, 4, 28 și 29» two pieces of talk earlier: 11:45:31 «l-au dus până la sprânceana multe pe care le-a cetatea rog ca să-l arunce în prăpastie» → "They took many of the things she had asked the city to throw into the abyss.". Twice: 11:19:13 + 11:19:21 (John 11:25), 11:20:52 "it does not seem like anything Isn’t it in your eyes as nothing?" (Haggai 2:3); 11:37:56 "and he adds no trouble followed by no case" (Prov 10:22, «niciun **caz**» for necaz); EN→RO 10:36:19 «pentru cel care voiește, Fiindcă oricine va voi să-și scape viața» (Mt 16:25). **Change:** (a) while a passage is being read (two or more verses shown in order), try the next 1-3 verses first with a lower match score, and read «23-2» as 23; (b) when a published verse is spliced in, drop the piece's own words that cover the same part of the verse. Effort: medium. **More (2026-12-27 evening, log `2026-12-27_174828`, Quality, P2):** the message's key verses, both spliced: 18:31:12 «Hristos este același Ieri, astăzi» → "**Christ is Jesus Christ is** the same yesterday," (Heb 13:8); 18:31:55 + 18:32:03 «vom vedea că nădejdea aceasta nu înșală pentru că dragostea lui Dumnezeu a fost turnată | în inimile noastre» → "this hope **because God’s love has been was poured out** | **poured into** our hearts" (Rom 5:5: "does not disappoint" lost).
- **Seen again after done (2026-12-24 evening, log `2026-12-24_164540`, Quality, installed app, P2): verses given twice or spliced into the speaker's words, 4×.** 17:48:22 Heb 12:2 «să ne uităm țintă la Căpetenia…» → "let us **look at the target looking to Jesus**,"; 17:52:07 / 17:52:09 Mt 1:21 the promise given whole twice ("she will bear a son, and you shall call His name Jesus," | "She shall give birth to a son. You shall name him Jesus, for it is he who shall save…"); 17:57:44 / 17:57:47 Luke 3:7 the same ("John said to the people… “You brood of vipers!" | "He said therefore to the multitudes… “You offspring of vipers…"); 2026-12-25 18:45:02 "says that all these things happened **Now all this has happened** that it might be fulfilled". **Change:** (b) of the 2026-12-27 entry above covers these. Effort: medium (same change).
- **More evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, P1; besides Heb 13:8 and Rom 5:5 above): 12 more verse lines spliced, cut or not matched, shown.** Spliced: 18:37:45 Lam 3:22 «bunătățile. | Domnului nu s-au sfârșit» → "The mercies. | **of the Lord’s loving kindnesses that we are not consumed**," (the `lead` "It is because" was there and not used); 18:38:21 Rom 2:4 → "do you not see that **the goodness God is prompting you**"; 18:46:49 Rom 8:38 → "says that **neither the things nor things to come**, nor powers" ("present" lost); 19:40:34 Hab 2:1 → "**I have gone I will stand** at my watch"; 19:42:28 Luke 2:25 → "he did not live a life **This man was righteous**" | "looking for the consolation of Israel" ("and devout" lost); 19:51:44 Luke 2:31 replaced the speaker's own «era un cuvânt al salvării». Cut: 18:42:04 / 18:42:11 Mt 1:23 the birth given twice; 18:45:45 Rom 8:35 «Cine ne va despărți pe noi de dragostea lui Dumnezeu?» → "Who shall separate us from the love"; 19:46:12 Luke 2:27 «a venit în Templu, mânat de Duhul» → "He came in the Spirit" ("into the temple" lost). Not matched: 18:43:15 / 18:43:26 Mt 9:13 → "to repentance for the righteous, but for the lost"; 18:46:13 Rom 8:38 «că sunt bine încredințați nici moartea» → "**that we are kept safe even from death**" (invented; the guard flagged it, `kept: first`), 8:39 matched 36 s later; 19:49:29 / 19:49:35 Luke 2:29, the talk's own verse, «sloboa în pace pe robul tău, stăpâni. | după cuvântul tău» → "grant your servant peace, Lord." | "**after** Your word" (let depart; according to), though the reading at 18:10:43 matched it. **Change:** (a) and (b) of the morning entry above; plus: a `lead` is always used when the caption starts mid-sentence; a published caption covers every clause the speaker said (Rom 8:35, Luke 2:27); the passage read earlier in the service (Luke 2:25-35) stays the verse source for the sermon on it, with a lower match score. Effort: medium.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) a piece read out inside a verse found by its words is matched from 6 words, the next verses of the passage from 3, and a verse already on the screen is not shown twice. 6 logs through the matcher alone: ~27 pieces changed for the published text (Mt 2, John 5:3, Is 9:6, 1 Tim 1:15, Ps 116:8, Ez 12, Luke 2, Rom 8:35, John 11:23), short generic phrases kept out, 4-11 ms a piece as before. Still translated: Rom 8:38 said once, Mt 9:13 paraphrased. Not solved: Rom 8:35 ends "of the love" | "of Christ"; a lead-in is not always kept (Lam 3:22). Clause coverage (Luke 2:27) came with the branch `fix/2026-12-13-evening`.

## 4. Give Gemma its own previous translations as context — `done` — stream D: Gemma sees its own previous (source, translation) pairs and continues cut sentences · 2026-11-09: an echo of the previous caption is retranslated without context

- **Today:** the prompt shows the previous Romanian chunks only ("context only, do not
  translate again"), not how they were translated.
- **Evidence:** consistency slips across chunks, e.g. "Sorei, Pareschiva" left untranslated,
  "Brother"/"brother" and "the church Elim" vs "Elim Church" in the same speech.
- **More evidence (2026-10-24 service, 11:38):** "Este un rând. | la care la toți ne vine
  rândul" (a turn that comes to all of us) → "It is your turn. | at which time it is everyone's
  turn": a sentence cut across two chunks, each translated as if complete. "sora Paraschiva" →
  "Sora Paraschiva" again (Sister left untranslated at a chunk start).
- **More evidence (2026-10-24 11:43, prayer):** "cât de trecători suntem" → "how fleeting we
  are" (correct); a few chunks later the recogniser wrote "trăgători" and Gemma guessed "how
  prone we are to wander". With its own earlier "fleeting" in the prompt it would likely repeat it.
- **More (11:56, obituary in Romanian):** "împreună cu soția sa, Paraschiva, | mama noastră,
  au crescut toți cei 14 copii" (together with his wife … they raised all 14 children) →
  "our mother, all 14 children grew up": the subject sat in the previous chunk, so "au
  crescut" was read as intransitive. "El amintea mereu soției" (he always reminded his wife)
  → "He always remembered his wife". Both meaning changes; the English version a few minutes
  earlier had them right.
- **(11:57):** the idiom "în | repetate rânduri" (repeatedly) was cut after "în", and the next
  chunk "repetate rânduri în spitale" → "repeated **rows** in hospitals".
- **(11:58):** "Vegheat de iubita | sa soție, Paraschiva" (watched over by his beloved wife)
  → "He was a beloved husband. | his wife, Paraschiva."; "a călătorit" (he travelled) → "I
  traveled" (the subject, Dragoș, was chunks back).
- **(12:01):** "În opinia noastră, da, este de vreme. | devreme" (it is too early) → "it is
  about time"; "de ce a plecat așa devreme" → "why **she** left" (about Dragoș).
- **(12:06):** "Una dintre dorințele | fratelui Dragoș a fost să cânt cu fata" (to sing with
  my daughter; "fata" = the girl, "fața" = the face) → "One of the desires. | one of the
  desires of brother Dragoș was to sing with **his face**": the first chunk repeated, and the
  diacritic-less word read the wrong way. With the previous pair in the prompt it can
  continue instead of repeating.
- **(12:20):** "viața noastră … este extrem. | extrem de fragilă" → "is **fleeting**. |
  extremely fragile.": Gemma completed the cut-off chunk with a word of its own, despite the
  prompt's "translate it as a piece". Keeping its previous output in view (or holding a chunk
  that ends on an adverb like "extrem") would avoid inventing the end.
- **(12:50):** about a business deal he refused, "dar nu a fost ok cu Biblia, a zis, nu vreau"
  (but it wasn't right by the Bible; he said, I don't want it) → "but **he** wasn't okay with
  the Bible; he said, I don't want it": the subject (the deal) was in English a phrase
  earlier, and the caption now says he rejected the Bible. Context across the language switch
  matters too.
- **(13:08):** "n-a ținut ură" (he held no hatred; said three times a minute earlier and
  translated right) was recognised once as "n-a ținut **tură**" → "did not keep his **watch**";
  "pe scaunul din spate" (the chair at the back of the room, his usual place) → "in the back
  **seat**". With the previous pairs in the prompt both would likely have been repaired.
- **(13:26):** "Dacă nu știm asta, nu suntem | pregătiți pentru momentul morții" (we are not
  prepared) → "If we don't know this, **we don't exist**. | prepared for the moment of death."
- **Change:** include the last 2-4 (source, translation) pairs so names, register and sentence
  flow carry over; ask it to continue the sentence when the previous chunk ended mid-sentence.
- **Effort:** small; check the prompt stays short enough for ~2 s.
- **Seen again after done (2026-11-08 evening, log `2026-11-08_173244`, Best, P2):** 18:56:17 «poporului tău, poate chiar în biserica noastră, poate chiar în
  comunitatea noastră» → "a living sign before You and before" (the previous caption repeated word for word, the new
  sentence dropped). Gemma copied its own previous translation instead of translating the piece. **Change:** when the
  output equals (or is ≥ 80 % contained in) the previous pair's translation and the source differs, retranslate without
  the context pairs. Effort: tiny.
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** a translation of ≥ 3 words whose words are ≥ 80 % in the previous translation, while its source shares < 60 % with the previous source, is translated again without context. **Bench:** no marked error changed (the 18:44 / 18:56 echoes are before the recording); luigi-mitoi chrF++ 62.64 → 62.65, BLEU 35.36 → 35.38; Gemma 0.64/1.04 → 0.64/1.03 s, recogniser 0.23/0.26 s. Kept: no harm, and it targets a failure the clips can't replay.

## 5. Numbers, negations and facts: a guard — `done` — stream A: `src/live/guards.py` (numbers to digits before EN→RO, number/negation check with one re-translation) · 2026-10-25 follow-up `done`: retry with a note, NLLB fallback, a still-flagged negation never shown; «mai» / «nu-i așa că» notes; no false alarm on «a doua oară» / «ne-» words; glued and longer numbers, odd figures hidden · 2026-11-29 morning: «N-a / N-am» at a sentence start flagged (idea 35); a day said twice after a month («decembrie 255» → 25) fixed from the other recogniser's day · 2026-12-28 `done`: the guard keeps a right first answer

- **Evidence:** "Nouă copii au rămas" (nine children were left) → "They left behind two
  children"; "în urmă cu aproximativ 9 ani" kept correctly in another chunk.
- **EN→RO (2026-10-24 11:51):** "on the morning of october fifteenth" → "în dimineața zilei de
  **cincizeci** de octombrie" (fifty, not fifteen): the date of his death, wrong on screen.
  Number words both ways are the risk: write dates and numbers as digits first ("October 15"),
  then translate.
- **Recogniser side (11:53):** "cel mai mare dintre cei doisprezece frați" was recognised as
  "cei **doi** frați" → "the eldest of the two brothers and sisters" (the English reading a
  minute earlier said twelve). A guard can't catch that; boosting number words in the
  Romanian decoder or comparing with the earlier English reading could.
  **Again 2026-10-25 11:53:50**, same word: "Iacov, tatăl celor **doisprezece** fii" → primary
  recogniser "celor **doi** fii" → "the father of the **two** sons"; the second recogniser
  (the `multi` field in the log) heard "celor **12** fii". **Change:** when the two transcripts
  disagree on a number, prefer the longer number word (doisprezece ⊃ doi, paisprezece ⊃
  patru…) or the multi transcript's digits; cheap and both are already computed.
- **RO→EN, translator side (11:58):** "cei paisprezece copii" → "their **fifteen** children"
  (fourteen; the next chunk "celor 14 nepoți" → "14" was right). Number *words* are the risk
  in both directions; a guard comparing number words/digits would have caught this one.
- **Negation invented (12:22):** "Și a pus hotarul acesta | ca locuință, între cele două ne
  mișcăm" (between the two we move) → "that we do **not** move between the two as a dwelling
  place". A "not" with no "nu" in the source reverses the meaning; the same guard can count
  negations (nu/n-/nici ↔ not/no/never).
- **(13:29):** "dar privită de sus, nu-i așa?" (but seen from above, isn't it [different]?) →
  "but seen from above, **it isn't**, is it?": the tag question "nu-i așa" read as a negation.
  Again 2026-10-25 11:44:47: "**nu-i așa că** uneori avem impresia că binecuvântare înseamnă
  doar…?" (isn't it true that sometimes…?) → "**it is not that** sometimes we have the
  impression…". And 11:10:35 "nu de asta v-am cumpărat adidași, [să-i] purtați?" (isn't that
  why…?) → "I didn't buy you these sneakers just to wear them". The guard ignores tag
  questions (so it can't catch these); an idiom row "nu-i așa că … ?" = "isn't it true that
  …?" and a prompt line on rhetorical "nu … ?" questions would.
- **Change:** compare digits / number words in source and translation; on a mismatch,
  re-translate once or log it for review.
- **Effort:** small.
- **After the guard, both tries wrong (2026-10-25 09:10:26, Quality, prayer):** "Ne-ai **mai**
  dat o zi binecuvântată." (You have given us **another** blessed day) → "You have **not** given
  us a blessed day." The guard flagged it (source false, translation true), the retry said
  "You haven't given a blessed day." too, and `kept: first` showed the reversed meaning.
  Gemma reads "mai" as "nu mai". **Follow-up:** when the retry fails the same check, (a) retry
  with a hint in the prompt ("the source has no negation; 'mai' here means again/another"),
  or (b) fall back to the other translator (NLLB) for that line, or (c) strip the "not" and
  show the result; never show a flagged negation unchanged. Also an idiom row: "ne-ai mai dat"
  → "you have given us another". Small.
- **Again, on ProPresenter (2026-10-25 11:00:50):** "Doamne, dacă tu ne-ai chemat să ne mutăm
  în Filipine, dacă tu ne-ai arătat… terenul" → "Lord, if **You didn't call us** to move to
  the Philippines, if **You didn't show us**…". The guard flagged it; the retry was negative
  too; `kept: first` put the reversed meaning on screen. Likely cause: the same prayer a
  minute earlier (10:59:19) was misheard as "dacă tu **nu** ne-a chemat" (the second
  recogniser even heard "tu nu ai chemat" now), and Gemma followed its context. Three
  occurrences today → the follow-up above is worth doing first: retry *without* context and
  with the "no negation in the source" hint, and never show a still-flagged negation.
- **"mai" = "nu mai" again (11:04:56, ProPresenter):** "domnule Manuel, ne **mai** trebuie fonduri"
  (we need **more** funds) → "we **don't need any more** funds"; flagged, retry identical, kept.
  Two of today's four reversals are bare "mai" (more/again/another). **Change:** before
  translating, when "mai" has no "nu"/"n-" before it, add the hint "'mai' here means
  more/again, not 'no longer'" — or substitute "încă" for the translator.

- **Negation inside a verse-matched chunk (2026-10-25 10:13:47, prayer):** "pentru ascultă
  rugăciunea. de aceea. toți oamenii vor reveni la tine, **de ne putere** să ascultăm" (dă-ne
  putere: give us strength) → "for hear the prayer. all men will come to you. that we have
  **no power** to listen" (Psalm 65:2 matched). The guard skips phrases with a verse
  (`pipeline.py`: "a published verse is not checked"), so the invented "no" in the
  non-verse part passed. **Change:** check the part of a chunk outside the matched verse.

- **A spoken range run together (10:51:41):** "sunt în jur de vreo patru, cinci, șase, șapte
  mii de copii" (about 4-7 thousand) was written by the recogniser as "**4567.000**" →
  "about **4,567,000** children". The guard flagged it (4567 vs 4567000), the retry said the
  same, `kept: first`. Two fixes: the recogniser's number formatting should not glue a list of
  single digits ("4567" from "patru cinci șase șapte"), and when guard and retry both fail on
  a number, show the digits as heard ("4-7 thousand") or drop the number rather than keep it.
  Again on ProPresenter at 11:07:55: "cinci, șase, șapte mii de dolari" → "50067.000" →
  "worth **50,067.000 dollars**" (the next chunk said "5.000-6.000 7.000" correctly). Same
  speaker habit twice in 15 minutes: worth fixing in the number formatting.
- **A money figure in the announcements (11:22:01, hidden):** the church loan balance, said
  slowly in pieces ("un milion două sute șaptezeci și unu de mii șapte sute"), came out across
  three chunks as "1,207." | "1.271701 million. 271,700,000." | "dollars." (likely
  $1,271,700). Numbers spoken over a chunk boundary need to be joined before formatting;
  failing that, a figure the recogniser formats oddly (decimal point inside "milion",
  9+ digits) should be flagged, not shown.

- **False alarm that costs seconds (11:03:09):** "Domnul a [întrebat] a **doua** oară" → "the
  Lord asked me a **second** time" was right, but the guard counts "doua" as 2 and finds no
  "2"/"two" in the English (ordinals not mapped) → retry, translation 8.9 s, first word 19 s.
  **Change:** map ordinals both ways (prima/primul = first/1st, a doua = second, a treia =
  third… and "1st/2nd") before comparing. Tiny; cuts guard retries (idea 24).
- **Another false alarm (12:05:20, closing prayer):** "dacă sunt suflete nete. ne mântuite"
  (= nemântuite, unsaved; split by the recogniser) → first answer "souls who are **not** saved"
  was right, but the guard saw no "nu" in the source, retried (translation 10.2 s, first word
  22 s) and kept the retry "souls lost". **Change:** count the Romanian "ne-" prefix of a
  known adjective (nemântuit, necredincios, nepocăit, neascultător…) and a lone "ne" before
  a participle as a negation; also skip the retry when the only "not" in the English is
  "not" + a participle matching such a word.

- **More evidence (2026-10-25 evening, captions paused so nothing was shown; marked):**
  - 19:25:43 Ezekiel 36:26 «Vă voi da o inimă nouă… Vă voi da inima **nouă**» came out of the
    recogniser as «Vă voi dau inima **9**.»: Jackrabbit itself writes the digit, so the guard's
    «nouă» = new rules (o nouă viață, ne-a spus nouă) never see the word. Would read "I will give
    you heart 9" (or a number-guard retry). **Change:** before translation, a lone «9» right after
    a noun/adjective and not followed by a counted noun (zile, ani, oameni, capitolul, versetul…)
    goes back to «nouă»; same for «a 9-a» style only with a counted noun. Tiny.
  - 19:19:30 «ca **un** păcătos» (as a sinner) → recognised «ca și **nu** păcătos»; 19:20:44
    «**Noi am** fost vânduți robi păcatului» (likely) → «**N-am** fost vânduți…». Two negations
    the speaker didn't say, in one sermon; the guard checks that RO and EN agree, so it would pass
    both. The verse matcher could catch the second (Romans 7:14 «vândut rob păcatului»). Nothing
    simple for the first; note for the recogniser fine-tune list.
- **Money (2026-11-01 10:25:21-10:25:26, shown, marked; check against the audio):** «donațiile
  care se vor face la **cotă** [cutie?], fie online, vor fi folosite pentru a mai plăti din
  împrumutul de la bancă pentru. **B3**. Balanța de la **Lan** [loan] este de [suma] de
  **euro**» → "…made will be **at the quota**… for. B3. The balance from Lan is **[amount]
  euros**." An Atlanta church's loan is in dollars: if «euro» is the recogniser's, that is a
  wrong figure on screen. The guard checks numbers, not currencies; listen to the clip first.
- **Negation lost (2026-11-01 10:46:33, shown, marked):** «Aproape că nici **n-ar fi. trebui**[t]
  să facem această subliniere» (we hardly need to point this out) → "It would have been almost
  as if there were not. **we would need** to make this emphasis": the recogniser's period
  split «n-ar fi trebuit» and the «nu» went to the wrong half. The guard saw a «nu» in both
  (sort of) and let it through. Dropping mid-phrase periods (idea 3 note) would help first.
- **Romanian double negative read literally (2026-11-01 10:53:42, shown, marked):** «**Niciunul**
  dintre noi știm că **nu** putem fi plăcuți lui Dumnezeu prin abilitățile noastre» (we all
  know none of us can please God by our own abilities; Romanian negative concord) → "**None of
  us know** that we **cannot** be pleasing to God": the sense flips to "nobody knows". Prompt
  note: Romanian «niciunul… nu» / «nimeni… nu» / «nimic… nu» is ONE negation; the guard's
  negation count should treat negative concord as one.
- **More evidence (2026-11-01 morning, log `2026-11-01_090734`, captions page, P1):** two more
  negation slips the per-piece count let through. 09:11:04 «căile care ne. El ne **pune**
  înainte, să mergi, nici una nu-i strâmbă, nici una nu este» (the ways He sets before you, none
  is crooked) → "the paths that we He **does not put forward**, to walk, not one is crooked, not
  one is": a "not" invented on the first clause, hidden by the two real «nu» later in the piece.
  09:08:49 / 09:08:53 «Nu că Dumnezeu. | **n-are** suficienți înger[i] în cer» (not that God
  doesn't have enough angels) → "Not that God. | **are** sufficient angels in heaven": the
  negation lost across the cut. **Change:** compare negations per clause (split on the
  recogniser's periods and commas), not per piece; hold a piece that ends on «Nu că + subject».
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P2): dates and amounts glued.**
  11:06:40 «pe data de 13-27 noiembrie» → "on November **1327**"; 11:07:57 / 11:08:02 «în noiembrie
  21… 21» → "in November **2021**"; 10:28:17 EN→RO "between a hundred and hundred and fifty verses" →
  «între **100 și 100 și 50**»; 11:51:45 «o sută și o mie de prieteni» → "**100,000** friends"; 10:28:54
  "now that I'm fifty years on the path" → «acum că **am 50 de ani**» (his age, not his years in faith).
  A day-month range («13-27 noiembrie» → "November 13-27") and a day repeated after the month need a
  rule before the digits are joined; "a hundred and fifty" should become 150 before NLLB.
- **More evidence (2026-11-22 morning, log `2026-11-22_090956`, P1): facts wrong on screen 6×.** 10:38:34 «**Marți** seara» heard «Mari» → "**this evening**" (the guest's evening is Tuesday); 11:32:28 the wedding «la ora 3» said twice, then heard «ora 13.00» → "**1:00 PM**"; 11:31:27 «rămâne **nouă**, Bisericii» (to us) → "remains **9** of the Church"; 09:49:10 / 09:49:16 scraps «B, venit 3» / «prin mesaj la 2» → "Welcome **3**", "through the message **at 2**"; 10:19:10 «câteva sute» heard «câteva 3» → "**a few 3 people**". **Change:** the guard checks weekdays and times (a weekday in the source must reach the English; a time contradicting one in the last 3 pieces retries or is held); «nouă» after a verb / before a dative is the pronoun; «câteva + digit» is never valid.
- **More evidence (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, English sermon by NLLB, shown, P1): English → Romanian negations flipped or invented, and the devil's "His" written as God, 4×.** 10:22:22 "We drift away from God. We don't we can't drift to God." → «Nu putem **să nu** ne îndreptăm spre Dumnezeu» (we can't *not* drift to God); 10:42:16 "he's here and he's t giving you commands" → «el **nu** vă da comenzi» (a negation the speaker did not say); 10:35:22 "and God forgave you but the enemy" → «Dumnezeu v-a iertat pe voi, **în afară de dușmani**»; 10:35:36 "Don't listen to **His** voice" (the enemy's; the English recogniser's capital) → «Nu asculta vocea **Lui**» (reads: don't listen to God). **Change:** the number / negation guard also for EN→RO: count negations (not, n't, never, no / nu, n-, nici, niciodată) on both sides and retranslate once on a mismatch; a stray "t" before a verb is not "not"; His / Him capitalised by the English recogniser with no God word in the piece is lower-cased before NLLB. Tests on these lines. **Effort:** small.
- **Seen again after done (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P2):** 11:36:01 «să ne dea Dumnezeu putere să trăim o viață **nouă** împreună cu Hristos» → "But it is God who gives us the power to live **a life 9** with Christ" — «nouă» (new) turned into the digit after a noun, the case this idea's «nouă» rule should have covered (also the wish «să ne dea» read as a statement). **Change:** «nouă» after a feminine noun (viață, inimă, creatură, poruncă) or before one is always "new"; never digits unless a counted noun follows. Tests on this line. Effort: tiny.
- **Seen again after done (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P2): «nouă» = "to us" read as 9.** 10:46:39 / 10:46:44 «slujitorii lui care ne-au dat | și **nouă** ceea ce Dumnezeu le-a dat lor» → "and **9** what God has given them". The rule in `guards.py` returns "to us" only before a word of `_ROFUNC` or after «ne»; here the next word is «ceea» and the clue «ne-au dat» is in the piece before. **Change:** «ceea / ce / tot / toate» after «nouă», and «și nouă» at the start of a piece, mean "to us" (a real 9 is followed by a counted noun). Effort: tiny.
- **Seen again after done (2026-12-24 evening and 2026-12-27 morning, logs `2026-12-24_164540` and `2026-12-27_092519`, Quality, installed app, P1): the guard itself replaced a right translation with a wrong one, 5×, all shown** (`guard.first` is Gemma's first answer, `kept: retry` what went on screen). 17:57:01 «există o **mie** viitoare a lui Dumnezeu» (mânie; the multilingual recogniser wrote «mânie») first "there is a **future wrath of God**" → shown "there are **1000 futures of God**"; 17:57:23 «o mie veșnică» first "there is an **eternal wrath**" → "there are **1000 eternal ones**"; 17:57:06 «o mie prezentă» first "a present millennium" (wrong too) → "There are 1,000 present here"; 12-27 11:35:18 «nimic au confiscat tot» (multilingual: «nimic. Au confiscat tot.») first "they confiscated **everything**" → "they confiscated **nothing**"; 11:17:35 «23-2 Isus i-a zis: Ftele tău, va învia!» first "Your **brother** will rise again!" → "23-2 Jesus said: Your **son** will rise!". The 10:46:51 «și nouă» line above is the same: first "and **to us**" → "and 9". **Change:** before a retry, check the flagged number or negation against the multilingual transcript: if that one does not have it («mânie», no «mie»), take its word in the source and keep the first answer; «mie» after «o» and before an adjective or «a lui Dumnezeu» = «mânie»; «nimic» followed by «au / a … tot» is a sentence of its own; a verse number missing from the English («23-2», «4 cu 20») is not a reason to retry. Tests on these six lines, and replay all logs with a `guard` field to count first-right / retry-right. Effort: small.
- **Seen again after done (2026-12-27 evening, log `2026-12-27_174828`, Quality, P1): the number guard made a line about the Holy Spirit worse.** 19:46:34 «dar să călăuzească Duhul Domnului să intre în confruntare, doi n-are.» (He cannot lead two people into a conflict) first "but for the Spirit of the Lord to lead them into conflict, there are none." → shown (`kept: retry`) "**but let the Spirit of the Lord lead into confrontation, 2 there is no.**": the opposite, and a bare digit. The missing number was «doi» = two people, not a figure. **Change:** a number word (doi / două / trei) with no counted noun after it is not a reason to retry; a retry that ends on a digit or is not a sentence never replaces the first answer (with the 2026-12-24 / 27 entry above). False alarms, harmless but each costs a retry: «necurmat» → "never ends", «îmi scapă numele» → "can't remember", «al doilea rând» → "Secondly", «trei ori» → "threefold", «câteva zeci» → "several dozen". Effort: small.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) the guard no longer replaces a right answer: «nouă» = to us, «doi / unu» as people, a number both answers have, a "not" carried by another word; the other recogniser is a second opinion. 119 logs, 235 labelled replacements: wrong ones 59 → 12, right ones kept 70 → 67; captions flagged 400 → 218 of 19,286, so fewer second translations.

## 6. Words that are also names — `done` — stream D: today's names and glossary names are kept as written · 2026-10-25: «Fratele» alone no longer brings in saved names; «fratele Ilie Puha» kept; Iacov = Jacob in Old Testament context · 2026-11-15: a Bible first name after fratele/sora or before a surname kept, put back where the English used the Bible form · 2026-12-01 (11-29 evening): the second «cu fratele Ilie» of a list and «fratele pastor Iosif» kept (the installed 0.1.4 has the 11-15 fix; base replay already right on all 3)

- **Evidence:** "Dragoș" (name, also "dear") → "Sweetie"; "Casa Dânșiilor" (their house,
  capitalised by the recogniser) → "the House of Dancers"; "Hayomin".
- **More (2026-10-24):** "Zaharia" → "Zechariah" and "Bala" → "Paul" (people's names turned into
  Bible names); in EN→RO, "Jonathan" → "Ionatan", "Joseph" → "Iosif" for the family's children.
- **Change:** a do-not-translate list (people, churches, places) built from terms + the
  glossary, passed to the translator as names; lower-case recogniser capitals on common words
  ("Dânșiilor") before translation.
- **Effort:** small.
- **(2026-10-25, announcements, on ProPresenter):** 11:18:42 "fratele Benu și fratele **Ilie**
  Puha" → "Brother **Elijah** Puha" (a person's name, translated as the prophet); 11:17:27
  "luați legătură cu fratele Emmanuel și Dumnezeu [să binecuvinteze]" → "get in touch with
  **Fratele Emanuel și Dumnezeu**" — left in Romanian, as if "Fratele Emanuel … și …" were one
  of today's names (the name repair matched "Fratele Emanuel Pop" and swallowed "și
  Dumnezeu"). **Change:** Romanian given names before a surname (Ilie, Ioan, Petru, Pavel,
  Iacov…) stay as written when preceded by frate/sora or followed by a capitalised surname;
  the near-miss repair must not extend a name across "și" + a common word.
- **Iacov = Jacob or James (2026-10-25 11:57:18, sermon on Genesis 32):** after 20 minutes of
  "Iacov" = Jacob, "în versetul 30, Iacov a pus locului acelui numele" → "**James** changed
  that name" (Gemma's other reading of Iacov). **Change:** today's context decides: when the
  announced/matched passage is Old Testament (or "Iacov" co-occurs with Israel, Esau, Laban,
  Isaac), hint "Iacov = Jacob"; with apostle/epistle context, "Iacov = James". A one-line
  prompt hint from the last matched verse's book.
- **Regression? (2026-11-01 11:07:02, shown):** «fratele păstor **Ilie** [surname]» → "brother pastor
  **Elijah** [surname]", although "fratele Ilie Puha" stays Ilie (the rule needs the name in Names
  & words or the glossary; today's were empty). Same list: «**pe** fratele păstor Mihai…» →
  "**for** / **on** brother pastor…" (the accusative «pe» translated as a preposition), and «următorii
  **frați**» → "the following **brothers and sisters**" (only men were named). The list itself
  is good material for a standing names file (12 full names; kept in the local log, not here).
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): people's names turned into Bible names again, ~14 times.** «Iosif <surname>» / «cu Iosif» → "**Joseph**" 3× (10:42:48, 10:46:08, 11:10:09; the same name kept as Iosif at 10:25:24 and 11:18:28, so it was known), «fratele Ilie» → "brother **Elijah**" (10:45:02), a child «Moise, Ilie <surname>» → "**Moses, Elijah**" (10:44:18), «Iulian» → "Julian" once (10:45:56, kept elsewhere). Invented or misheard names: 11:57:39 «pe tata» → "**Doru**", 12:02:15 «a transformat apa» (P…) → "**Pamphil**", 09:34:54 «Ghedeon» → "**Cheon**", 09:57:52 Charlie Kirk → "Charlie **Crick**", 09:50:33 / 09:51:08 a quoted preacher "Raal" / "Rael". **Change (still open from the 11-01 entry):** a first name after «fratele / sora / pe / cu» or before a capitalised surname stays as said; the welcome's names (guests named at 10:25) could be learned for the rest of the service like idea 26's repair, but only to keep them, never to rewrite other words.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** a Bible first name after «fratele / sora» (also alone: «fratele Ilie,»), before a capitalised surname anywhere («cu Iosif <surname>»), or listed just before such a person («pe Moise, Ilie <surname>») goes on the Names line, and is put back where the English still has the Bible form ("brother Joseph" → "brother Iosif"); a surname ending -ul/-lui (Tișbitul) is an epithet. **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 3 → 0: "brother Ilie", "Iosif <surname>", "brother Iosif".
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): «Ilie» → Elijah and «Iosif» → Joseph again.** 19:29:38 «nu te compara cu fratele Iulian, cu fratele Ilie» → "with brother Iulian, **with Elijah**" (18:26:46 «Frate Ilie» stayed Ilie); 19:47:17 a garbled «după planul lucrate Ilie el» → "according to the plan worked out by **Elijah**"; 19:16:48 «fratele pastor Iosif» → "brother pastor **Joseph**". The 11-15 fix covers «fratele Ilie» and «fratele <Bible name>»: check the installed app has it; if it does, the second «cu fratele X, cu fratele Ilie» of a list and «fratele pastor Iosif» (title between) slip through. Effort: tiny.
- **Done 2026-12-01 (2026-11-29 evening):** the installed 0.1.4 has the 11-15 fix. `keep_persons`: every Bible form goes back to the person's name when each «Ilie» of the piece follows a cue («cu fratele Iulian, cu fratele Ilie»); a title between («fratele pastor Iosif»). «după planul lucrate Ilie el» (no cue) not covered.
- **Seen again after done (2026-12-13 evening, log `2026-12-13_180719`, Quality, paused, P2): «Ilie» with no cue → Elijah.** 18:12:13 «ca să ne asemănăm cu Domnul nostru Isus Hristos, să nu mai fie **Ilie**, să nu mai fie **Mihai**» → "so that it is no longer **Elijah**, so that it is no longer Mihai" (two people's names side by side; Mihai kept, Ilie turned into the prophet). Also (log `2026-12-13_182923`, Quality, shown) 18:56:01 «Și i-am spus: **Emil**» heard «Emily» → "**Emily**". **Change:** a Bible form stays the person's name when the piece pairs it with a common Romanian first name (Ilie … Mihai) or uses it as an example of a person; «Emily» in a Romanian piece → «Emil». **Effort:** tiny.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `keep_persons`: «Ilie» next to a common Romanian first name (Ilie … Mihai) stays Ilie; «Emily» in a Romanian piece → «Emil». 1 → 1 of 1 (Emil; the Ilie line was paused, tests only).

## 7. Glossary misses in Quickest — `done` — via the glossary rows (stream D) and NLLB only where it is good

- **Evidence:** "fratele Iacov … fratele Vasile" → "the brother James … the brother Vasile"
  (glossary says Brother X); 107/112 glossary terms kept overall, the 5 misses were NLLB.
- **Change:** goes away with idea 1; otherwise a post-edit rule "the brother <Name>" →
  "Brother <Name>".
- **Effort:** tiny.

## 8. Strip model control tokens from translations — `done` — stream A: special tokens banned at generation (mlx-lm ignored the model's suppress list), output cleanup

- **Evidence (2026-10-24_112256, rehearsal, 11:24:2x, EN→RO, Best):** "the school is pushing
  out as a sexual e education." → "școala<image|>împinge ca o educație sexuală." Gemma
  emitted a special token (`<image|>`) and it went straight to the caption.
- **Live service too (2026-10-24 11:50, EN→RO):** "following our many prayers, your many
  prayers." → "în urma multor rugăciuni ale noastre, multor rugăciuni ale vo<image|><|channel>thought
  <channel|>în urma multor rugăciuni ale noastre, multor rugăciuni ale voastră." on screen:
  Gemma 4 opened its *thinking channel* (`<|channel>thought … <channel|>`), and the half
  answer, the tokens and the full answer all went up. The current cleanup only removes
  `<think>…</think>` (another model's format).
- **Not only Romanian (12:38, RO→EN):** "We, as a family, the Barbus,<image|>value you very much."
- **Pattern (11:50-11:52, 5 times, in Romanian output):** "în<image|>eternitate",
  "năde<image|>jde", "școala<image|>împinge": the token stands where a space or a word piece
  should be. That looks like a tokenizer/decoding mismatch for this Gemma build rather than
  the model choosing it; simply deleting it would leave "năde jde" / "îneternitate". Check
  the mlx-lm and tokenizer versions against the model card, and test-decode Romanian text.
- **Change (Gemma 4):** keep only the text after the last `<channel|>`, then strip leftover
  tokens; also disable thinking in the chat template for this model.
- **Change:** in `MLXLLMTranslator.translate`, remove anything shaped like a chat/control
  token (`<…|>`, `<|…|>`, `<start_of_…>`, `<end_of_…>`) and squeeze the spaces; better,
  decode with special tokens skipped. Add a test.
- **Effort:** tiny.

## 9. Church terms the translator gets wrong: add them to the glossary — `done` — stream D: glossary rows + `data/bible_books.csv` · 2026-10-25: inflected forms matched (after exact ones); rows fiori, cântare, minister, Gosen, împărat · 2026-11-09: evening rows (rânduit, trimitere, cauze, între gratii…) · 2026-11-15: rows răstignește, firesc, ferească Domnul de, înviora, s-au săturat de, cultul + gen., patimi, cursă, răpire, nefăcându-ți parte, chip, slavei · 2026-12-01 (11-29 evening): rows via Domnului, robii Săi, nu în ultimul rând, cu precădere, scenetă, stăruință, vas de lucru, dud, propovăduia, râu, «Clar nu»; bench: 1 + 3? → 13 of 13 · 2026-12-28 `done`: Christmas and church rows, «har» checked in the caption, «magii» boosted in December

- **Evidence:** "slujbă de priveghi" (the wake / vigil service; the recogniser writes
  "privechi") → "the service of the elders" (2026-10-23 20:43 and 2026-10-24 11:39, both in
  Best). A one-line glossary entry would fix it every time.
- **Change:** glossary rows `priveghi`/`privechi` = `wake service` (or `vigil`), and collect
  more as they show up (e.g. "fii surori" from the recogniser → "sons and daughters", meant
  "frați și surori" = "brothers and sisters").
- **EN→RO too (11:46):** "God's kingdom" → "regatului lui Dumnezeu" (a political kingdom);
  church Romanian says "Împărăția lui Dumnezeu". "save souls" → "să salveze" (better "să
  mântuiască"). Glossary rows work in both directions.
- **More (11:53):** "necrologul" (the obituary; recognised "Negurolog") → "Nehemiah". Glossary
  row `necrolog` = `obituary`, plus the near-miss spelling.
- **"sora X" (12:17, 4th time today):** "sora Paraschiva" at the start of a chunk → "Sora
  Paraschiva". Glossary row `sora` = `Sister` (like `fratele` = `Brother`).
- **(12:19):** "sicriului" → "tomb" here, "coffin" at 12:16: glossary `sicriu` = `coffin`.
- **(12:28):** "sora Paraschiva" recognised "sură paraschiva" → "the **pale** Paraschiva" ("sură"
  = grey). A spelling rule `sură <Name>` → `sora <Name>` before translation.
- **(12:42, 1 Thess 4:16):** "cu glasul unui arhanghel" → "with the voice of **an angel**":
  glossary `arhanghel` = `archangel`.
- **EN→RO Bible words (12:51, Matthew 16:24):** "deny himself" → "să se **nege** pe sine"
  (Cornilescu: "să se lepede de sine"); "disciples" → "discipolilor" (church: "ucenicilor");
  "God is faithful" → "fidel" ("credincios"). Glossary rows for the EN→RO direction too.
- **Bible book names (12:54):** "In Hebrew thirteen seven" → "În **Ieremia** 13:7" (Jeremiah;
  should be "Evrei 13:7"): a wrong reference on screen. A fixed table of the 66 book names
  EN↔RO (Hebrews = Evrei, Thessalonians = Tesaloniceni, Romans = Romani…) applied to
  "<Book> <number>" patterns before translation. Same verse: "the outcome of their conduct" →
  "rezultatul **conducerii** lor" (leadership; should be "sfârșitul felului lor de viețuire").
- **(13:10, a song text read aloud):** "venirea mirelui Isus" (the coming of the bridegroom,
  Jesus) → "the **miracle** of Jesus"; "când mirele pe nori" → "when the **bride** on the
  clouds" (bridegroom → bride). Glossary `mire / mirele` = `bridegroom`.
- **Effort:** tiny (glossary.csv), no code.
- **Inflected forms miss the glossary (2026-10-25 09:45:19, Quality, after a funeral):** "cum
  se perindau **sicriile** în față" (how the coffins passed before us) → "how the **cicadas**
  were wandering in front"; glossary.csv has `sicriu` and `sicriul` but not the plural
  `sicriile`/`sicriele`, so Gemma got no hint. Same minute: "te **fiori**!" (shivers) → "the
  **flowers**!"; 09:44:52 "acum din **cântare**" (from the song) → "now from the heart".
  **Change:** match glossary rows on the stem/lemma (or list the common forms: -ul, -ului,
  -ele/-ile, -elor/-ilor) and add `fiori` = shivers, `cântare` = song/hymn. Small.
- **More glossary rows from 2026-10-25 (on ProPresenter):** "ce **minister**, ce biserică e în
  spatele dumneavoastră" (which ministry/organisation) → "which **ministers**" (11:04:30);
  "ani de zile" → "years **of days**" (11:09:38); "Te rog frumos" → "We humbly pray" (11:06:34,
  should be "please"); "pui" = puppies (not chicks) when dogs are the topic (11:08:12);
  "baza de misiune **Gosen**" = **Goshen** (Bible place; came out Gosen/Goshen/"broadcast base").
- **(2026-11-01 10:45:37, shown):** «lucrarea **împărtășirii**» (the Lord's Supper, today a
  communion Sunday) → "the work of **fellowship**". Row: împărtășire / Cina Domnului =
  Communion, the Lord's Supper (fellowship = părtășie).
  And «lucrarea **Cinei** Domnului» → "the work of **the Lord**" twice (10:55:07, 10:55:53):
  «Cinei» (genitive of Cina) dropped; 10:51:21 kept it ("The Lord's Supper") when it came
  without «lucrarea». Inflected-form row: Cinei Domnului = of the Lord's Supper.
  More rows from the same sermon (shown): «**fărădelege**», written by the recogniser as «fără
  de lege» → "who has not known **sin without the law**" (11:00:02; again 11:02:08 "separated
  from sin and **without the law**"; iniquity / lawlessness);
  «în urma **cercetării**» → "following **the research**" (10:59:44; self-examination, 1 Cor
  11:28, the sermon's own word, 10:58:13 got "examine ourselves" right); «Toți **cred** că
  admitem» (I think we all admit) → "**Everyone believes** that we admit".
  Same sermon: 10:47:40 «dorințele **sufletești** … înrădăcinate în inimă» (soulish, natural
  desires, set against «duhovnicești») → "our desires. **spiritual** ones": the opposite sense.
  Row: sufletesc (beside lăsăm / firesc / vs duhovnicesc) = natural, of the self / soulish,
  never "spiritual". And 10:47:07-10:47:16 «Părtășia nu este nimic altceva | decât comuniune»
  → "**Unity** is nothing else | than **fellowship**" (both church words shifted: a
  definition became circular).
- **More evidence (2026-11-01 morning, log `2026-11-01_090734`, captions page, P1): church
  words heard RIGHT and still translated wrong.** «rodul viței» (the fruit of the vine, every
  communion Sunday): 11:19:09 → "**The rod** of the vine", 11:19:15 → "the **cluster** of the
  vine", 11:14:57 «în rodul acesta» → "in this **lineage**" (and the misheard forms in idea 28).
  «cercetare» (self-examination, 1 Cor 11:28, the sermon's point): 10:57:36 → "the possibility
  of **searching**", 10:58:13 → "of **the search**" (10:59:44 "the research" above). 09:10:42
  Prov 29:25 «Frica de oameni este o **cursă**» → "the fear of people is a **race**" (snare).
  11:31:31 «ne raportăm la **îndurarea** ta» → "Your **endurance**" (mercy). 11:15:03 «puterea de
  **mijlocire**» → "the power of **mercy**" (intercession). 09:21:27 / 09:27:10 «rugăciunea de
  **cauze**» → "the prayer of **causes**" (prayer requests). «frați» for men only → "brothers
  **and sisters**" again: 09:23:54 (seven men, a father and his sons), 09:24:17, 09:25:50,
  11:06:55 «frați slujitori» → "brothers and sisters in ministry". **Rows:** rodul viței = the
  fruit of the vine; cercetare / a se cerceta = examination / to examine oneself; cursă = snare;
  îndurare = mercy; mijlocire = intercession; rugăciune de cauze / cauzele = prayer requests;
  prompt line: «frați» alone = brothers, "brothers and sisters" only for «frați și surori».
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P1): heard right, translated wrong,
  in Scripture and in the sermon's point.** 11:53:45 «îngrijorarea… **a stins** cea mai frumoasă
  speranță» (put out) → "**became** the most beautiful hope" (reversed); 11:54:12 Luke 24:25 «O,
  **nepricepuților**!» (O foolish ones) → "Oh, you **unrighteous**!" (Jesus' words); 11:59:36 Col 2:22
  «trec odată cu **întrebuințarea** lor» (perish with use) → "pass away with their **madness**";
  11:44:15 the sermon's third point «nu vă îngrijorați **trăind**» → "do not worry by **betraying**";
  09:28:05 / 09:28:17 «**rodire**» → "be born" / "a birth"; 09:08:04 «familiile **rânduite**» →
  "**persecuted**"; 09:23:26 «**închinarea**» → "humility"; 11:09:57 «**am convenit**» (we agreed) → "it is
  **convenient**"; 11:57:07 «**lasă de dorit**» → "let us leave them alone"; 11:48:16-18 «alegeri»
  (the elections) → "choices" ×2; 10:08:34 / 11:15:13 «fanfara» → "fanfare" ×2; 11:29:57 «fratele **Ilie**»
  → "brother **Elijah**" again (idea 6). **Rows:** a stins = put out / quenched; nepricepuților = foolish
  ones; întrebuințare = use; trăind = living; rodire = bearing fruit; rânduit = scheduled; închinare =
  worship; am convenit = we agreed; lasă de dorit = leaves much to be desired; alegeri (with politics) =
  elections; fanfara = the brass band.
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P3): words and idioms read literally.** 18:47:04 «între **gratii**» (behind bars) →
  "among **the graces**"; 18:44:19 / 18:44:29 / 18:45:21 «**ca și** părinți / tați» (as parents) → "**just as** parents"
  ×3; 18:42:12 «mi-am **pironit** ochii» → "I **squinted**"; 19:29:18, 20:01:52 «ne-a **rânduit**» (ordained, appointed)
  → "**scheduled**" ×3 (morning: "persecuted"); 19:55:16 «**robii** logicii» → "**victims** of logic"; 19:44:17
  «trimitere» (the Great Commission) → "**authority**"; 19:58:33 «are **clopotul** lui» → "**is** His bell"; 19:28:50
  «tot felul de» → "**the same kind of**"; 20:06:36 «până la **liman**» → "until **the shore**" (safe harbour); 20:01:45
  «citim **5 versete**» → "we read **verse 5**"; 19:30:13 «Biserica **are viitor**» → "the church **is the future**" ×2;
  18:49:35 «un vas de lucru» → "a vessel of work"; 18:56:54 «cauze» (prayer requests) → "causes". Rows: între gratii,
  ca și (rol) = as, a-și pironi ochii, rânduit = ordained/appointed, robi = slaves, trimitere = commission, a avea viitor,
  până la liman, cauze = prayer requests. Effort: tiny.
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** idioms între gratii, ca și (părinți…), a-și pironi ochii, a avea viitor, până la liman; glossary rânduit = ordained / appointed (scheduled only for people on a list), robi / robii, trimitere = commission, cauze / cauzele = prayer requests. **Bench:** evening still wrong 16 → 12 (ne-a rânduit ×2, Biserica are viitor, trimitere now right; tot felul de, robii logicii, are clopotul lui, citim 5 versete still wrong); luigi-mitoi chrF++ 62.65 → 62.62, BLEU 35.38 → 35.36 (noise); Gemma 0.64/1.03 → 0.64/1.04 s (evening 0.64/1.07 → 0.65/1.07), recogniser 0.23/0.26 s.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): church words and idioms read the opposite way, heard right, ~11 times.** 11:59:28 «aceiași oameni… să zică **răstignește**» (Crucify!) → "**repent**"; 12:05:19 «biserica **firească**» (the carnal church, Laodicea) → "the church, **the faithful**"; 12:04:37 «te voi păzi… **nefăcându-ți parte**» (sparing you from it) → "by **making you a part**"; 11:56:21 «**ferească** Domnul de predicatori care…» (God save us from) → "May the Lord **protect** the preacher"; 11:29:24 «ne mai **înviorăm**» (we're refreshed) → "we get **discouraged** again"; 11:40:38 «s-au **săturat** oamenii de vopsele» (people are fed up with) → "have **fed** people with paint"; 11:42:27 «Nu este extraordinar?» → "It is **not** extraordinary."; 12:06:59 «s-a dus vremea **cultelor** importanței» (the cult of importance) → "the time of **worship** has passed"; 10:59:54 «în **patimile** lor» (their vices) → "in their **sorrows** and in their joys"; 12:01:17 Prov 29:25 «o **cursă**» → "a **race**" again (row from 11-01 not yet in); 11:49:12 «o **răpire** sufletească» (rapture) → "a spiritual **kidnapping**". **Rows:** răstignește = crucify; firesc / firească (church) = carnal / worldly; a feri / ferească Domnul de = God forbid / God save us from; a se înviora = to be refreshed / revived; s-au săturat de = are fed up with; cultul (+ genitive) = the cult of; patimi = passions / vices; cursă = snare; răpire (church) = rapture; a nu face parte / nefăcându-ți parte = sparing you; prompt line: a «Nu este…?» question stays a question.
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P1): heard right, translated wrong, twice about Christ or Scripture.** 18:54:53 «vom merge la nunta **Mielului**» → "the wedding of **the Honey**" (the Lamb; Gemma read «miere»); 18:44:26 / 18:44:57 «**mă rog**, nu numai pentru ei» (John 17:20, I pray) and «concluzionez… **mă rog!**» → "**please**" ×2; 18:44:42 «ar trebui ca **Dal** nostru să fie da» (Da-ul nostru, Matt 5:37) → "should **our God** be yes?"; 18:51:42 «în casa celui **necăjit**» (the afflicted) → "the house of **the foolish man**"; 18:20:41 «toată **plinătatea** Duhului Sfânt» → "the full **fruit** of the Holy Spirit"; 18:38:33 «cale a omului, de la intelect, la **simțămintele**» → "the man's **scale**… to **the memories**" (path; feelings); 18:43:09 «și cu ce ne **alegem**?» (what do we get out of it?) → "with what do we **choose**?"; 18:46:50 «au câștigat **democrații**» → "**the democracies** won"; 18:34:34 «la **soare**» → "at **sunrise**"; 18:45:35 «la **pariuri cu cocoși**» (cockfight betting) → "at the betting shops with **chickens**"; 18:49:44 «m-au **găurit**» (drilled) → "they **chased** me". **Rows:** Mielul / Mielului = the Lamb; mă rog (+ ca / pentru / nu numai, in prayer or Scripture) = I pray; da-ul nostru să fie da = let our yes be yes; necăjit = afflicted / troubled; plinătatea = fullness; simțăminte = feelings; cale = way / path; cu ce ne alegem = what do we get; democrații (politics) = the Democrats; pariuri cu cocoși = cockfighting; a găuri = to drill; «Fie ca…» at a sentence start = "May…" (18:45:46 → "**Shame on** the unity of Christ", see idea 35).
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** glossary răstignește = crucify, firesc / firească / firești = carnal, worldly, patimi(le) = passions, vices, cursă = snare, răpire(a) = rapture, chip(ul) = image, likeness, slavei = of the glory; idioms ferească Domnul de = God save us from, a se înviora = to be refreshed, s-au săturat de = are fed up with, cultul + genitive = the cult of, nefăcându-ți parte = sparing you, domnule doctor, Cel Prea Înalt = the Most High; a «Nu este …?» question stays a question (prompt line + a note for a sentence that is only «Nu este + word»). **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 13 → 1: crucify, carnal, God forbid, refreshed, tired of, vices, snare, rapture, image ×2, glory ×2 now right; «vremea cultelor.» still "worship" (the replay's recogniser dropped «importanței», so the row didn't apply).
- **Seen again after done (2026-11-22 morning, log `2026-11-22_090956`, P2): heard right, translated wrong, ~15×.** 09:48:58 «Ei sunt **neamuri**… în vizită la familia lărgită» → "They are **Gentiles**" (relatives); 10:17:30 «bolnavi **trupești**» → "the sick, **the soldiers**"; 10:27:36 «am adus un **rod**» → "a **rod**" (fruit); 10:22:31 «**Case.**» → "Case." (houses); 10:27:47 «**cârjele**» → "**the reins**" (crutches); 10:24:08 «râdea de pocăiți» → "**made the believers laugh**" (mocked them); 09:24:10 / 09:24:18 «a meritat» → "was worth it", «am meritat» (heard «metat») → "I have put it in"; 09:25:54 «izbândă» → "strength"; 09:48:52 «Bun venit» → "**Good evening**, welcome" (morning); 11:18:24 «În al **patrulea rând**» → "In the fourth **row**"; 10:39:36 «fratele lui <name>» → "**his brother** <name>"; 11:03:08 «mulțumesc **domnului**» → "thank **the gentleman**", 11:03:15 «Domnul [a] lucrat» → "**the Lord Luke**"; 11:04:20 «pentru că Domnul, **cred**, vine curând» → "**the Lord believes** he is coming soon"; 09:20:13 «Putem **face**» → "We can **face**". **Rows:** neamuri (with familie / vizită) = relatives; trupesc / trupești = bodily, physical; rod = fruit; dobitoace = animals; cârje = crutches; a râde de = to mock; a merita = to deserve; izbândă = victory; bun venit = welcome; în al N-lea rând = firstly… fourthly; fratele lui / sora lui + full name = Brother / Sister + name; «mulțumesc / mulțumim domnului» with no name = the Lord; parenthetical «, cred,» = I believe; face = do / make.
- **More evidence (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): everyday and colloquial words read literally, one making Jesus the tempter.** 16:32:05 «a venit Domnul Isus la el să-l **cazeze**» (to be lodged / put up) → "the Lord Jesus came to him **to tempt him**"; 16:24:22 «ai toate șansele să devii un **du-te vino**» (a drifter, someone always coming and going) → "becoming a **go-getter**" (reversed); 16:27:07 «**uitați** să vă citesc» (look, let me read you) → "**forget** to read"; Romglish «**geabul**» (job) → "**the drawer**" (16:19:35, Quickest), "**the cash register**" (16:19:45), "**the sieve**" (16:31:06, Best); 16:28:25 «din potrivă» (dimpotrivă, on the contrary) → "**by chance**"; 16:20:35 «Vorba dulce mult aduce» (proverb, heard «Horba») → "**A sweet thorn** brings much sweetness"; 17:02:46 «cu ghilimelele de rigoare» → "with the sparks of anger" (invented). **Change:** glossary / idiom rows: a caza / să-l cazeze = to lodge / put up; du-te-vino = drifter, someone who just comes and goes; uitați(-vă) să vă citesc = look, let me read you; geab / geabul / job = job; dimpotrivă / din potrivă = on the contrary; vorba dulce mult aduce = a kind word goes a long way (also «horba» in the near-miss repair); cutare = so-and-so; cu ghilimelele de rigoare = so to speak. Effort: tiny.
- **More evidence (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): church words heard right and translated wrong, ~12.** 18:10:14 «este loc în **via** Domnului pentru fiecare» → "a place in the **life** of the Lord" (the vineyard); 18:10:26 / 18:10:36 «să binecuvinteze **robii Săi** … robii săi și **robele sale**» → "His **slaves** … His slaves and His slaves" (His servants, menservants and maidservants: the 11-09 row robi = slaves reads badly for God's servants); 18:33:32 «**Nu în ultimul rând**» → "**Not last but first**" (last but not least); 18:27:02 «am răspunde **cu precădere**» → "respond **with prejudice**" (primarily); 18:16:35 «această frumoasă **scenetă**» → "scene" (skit); 19:39:48-19:40:02 «la **stăruință** … s-a făcut stăruință vineri» → "**conference**" ×4 (a prayer vigil / tarrying meeting); «**vas de lucru** / vase de lucru» (a brother with a gift of prophecy) → "a vessel of work" (19:44:21, 19:44:29), "vessels **of honor**" (19:46:48, 19:46:52); 19:33:58 Luke 19:4 «a urcat sus în **dud**» → "into **the wood**" (sycamore tree); 19:52:18 «Domnul Isus **propovăduia** Evanghelia» (heard «provădui») → "the Lord Jesus, **the author of the Gospel**, John"; 19:40:50 «la 5 minute este **râu** aici» (a river five minutes away) → "in 5 minutes **it will be raining** here"; 18:26:21 «**Clar** nu trebuie să răspundă nimeni» → "No one needs to answer **clearly**" (Of course no one has to answer). **Rows:** via Domnului = the Lord's vineyard; robii / robele Săi (God's) = His servants / menservants and maidservants; nu în ultimul rând = last but not least; cu precădere = mainly; scenetă = skit; stăruință = prayer vigil; vas de lucru = a gifted brother (one God uses to speak); dud = sycamore (Luke 19), mulberry tree; propovăduia = was preaching; râu = river; «Clar» at a sentence start = of course. Effort: tiny.
- **Done 2026-12-01 (2026-11-29 evening):** 11 idiom rows (data/idioms.csv) and a note on robi / robii (God's = His servants). «râu» matches only as la/în râu, râul, este râu: «rău» (bad) folds to the same key. Bench (clips): 13 of 13 right (base 1 + 3?).
- **Seen again after done (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P1): rare church and literary words turned into wrong, sometimes offensive English (shown).** «martiraj» (the youth exhortation's key word, 09:36-09:37) → "**marriage**" ×2 (09:36:19) and "**adultery**" (09:36:29) before "martyrdom" (idea 36); the recited poem «Ghețimani» (10:15-10:22, shown from 10:18:27): «mielul blând și Lucifer» → "the gentle **honey** and Lucifer" (the Lamb), «toate cheagurile negre» → "all the **black sheep**" (clots), «Vai, ce clocot de urgie!» → "**Go**, what a boiling of **urgency**!" (woe… wrath); 11:17:15 «schimbarea la față» → "the **transformation of the face**" (the Transfiguration); 09:40:27 «cei risipitori» → "the **wasteful** ones" (the prodigals); 09:34:33 / 09:34:37 «deprins cu» → "**burdened** with" (used to); 11:17:34 «măgărița lui Balaam» → "the **hen**"; 11:16:06 «jăratic» → "food" (live coals); 11:23:42 «cultul dominant» → "the dominant **cult**" (the majority denomination); 11:01:28 «Toma, zis Geamăn» → "Thomas said: James" (called the Twin). And the 12-01 row «stăruință» = "a prayer vigil" now misfires: 09:20:26 «la stăruința și la strigătele ei» (her persistence) → "to **the prayer vigil** and her cries". **Change:** rows martiraj = martyrdom; miel(ul) (blând) = the (gentle) Lamb; schimbarea la față = the Transfiguration; risipitor / fiul risipitor = prodigal; cheag = clot; urgie = wrath; deprins cu = used to; măgărița (lui Balaam) = (Balaam's) donkey; jăratic = live coals; cultul dominant / culte = denomination(s); Toma zis Geamăn = Thomas called the Twin; narrow «stăruință»: "prayer vigil" only as an event («la stăruință» after a day or time, «seara de stăruință»), otherwise persistence / earnestness; a guard like idea 23's God check: "adultery", "cult", "marriage" etc. with no matching word in the piece → retry. Effort: small.
- **More evidence (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, paused, P2): church and family words translated with their other sense, ~8.** «neamurile» (relatives) → "the **Gentiles** are coming with me" (20:25:40), "their children, **their Gentiles**" (20:29:51); «ginerele fratelui Iulian» → "the **grandson** of brother Iulian" (20:29:13); «fii risipitori» (prodigals) → "**wasteful** people" (20:59:37, 20:59:41), «câți fii risipitori cunoști» → "knowing how **wasteful** some of you have been" (21:01:37); Isaiah 9:6 titles: «îl vor numi sfetnic» → "they will call Him **Wonderful**" (20:23:32), «a fost sfetnic pentru mine» → "He has been a **provider**" (20:24:18), «Dumnezeu tare» → "God **strong**", «părintele veșnicilor» → "the Father **of the eternal**" (20:24:47); «să ne sculăm în picioare» → "let us **bow our knees**" (20:29:31); «Nu cârteam» → "I wasn't **reading**" (20:27:27). **Change:** glossary rows neamuri / neamurile (outside a verse) = relatives; (fiul / fiii) risipitor(i) = prodigal (son / sons); ginere = son-in-law; Isaiah 9:6 Minunat, Sfetnic, Dumnezeu tare, Părintele veșniciilor = Wonderful, Counselor, Mighty God, Everlasting Father; a se scula în picioare = to stand up; a cârti = to grumble. **Effort:** tiny.
- **More evidence (2026-12-13 evening, log `2026-12-13_182923`, Quality, shown, P2): «pocăit» (a born-again believer) read as "repentant", «Iuda» the epistle as Judas, 4×.** 18:55:48 «dar asta nu-i **pocăit**, cum nu se supără?» → "But **isn't this repentance** if you don't get upset?" ("he isn't even a believer, how come he never gets angry?"); 18:58:19 «Atunci dau dovadă că [sunt] **pocăit**» → "Then I show that **he is repentant**"; 18:58:28 «Și mai sunt **pocăit** când un nepot…» → "And **I am also repented**"; 19:00:43 «**Iuda**, versetul 3 și 4» (the epistle, «credința dată odată pentru totdeauna») → "**Judas**, verses 3 and 4." **Change:** glossary rows «pocăit / pocăită / pocăiți» = believer / born-again Christian ("repented" only with «s-a pocăit de»); «Iuda» + versetul / capitolul / epistola = Jude. **Effort:** tiny.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) glossary / idiom rows: «pocăit / pocăită / pocăiți» = believer ("repented" only with «s-a pocăit de»), «Iuda» + versetul / capitolul / epistola = Jude. 1 + 2? → 3 of 4; E33 «dar asta nu-i pocăit, cum nu se supără?» still "isn't this repentance".
- **More evidence (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P3): glossary rows.** «harul» left untranslated: 10:43:22 «datorită harului lui Dumnezeu… acest har» → "because of **the har** of God… this **har** of God", and 11:32:55 «pune harul» → "puts **the peace**" (grace); 10:47:13 «îndurarea lui Dumnezeu» → "the blessed **endurance** of God" (mercy); 10:26:47 «arderi de tot» → "**any burning at all**" (burnt offerings); 10:21:27 «Până aici, Cuvântul Domnului» heard «în aici» → "**in here** the Word of the Lord" (as 12-01 19:39:32); 11:35:34 «săpați în palmele Lui» → "**dug** into His palms" (engraved). **Change:** rows har / harul / harului = grace; îndurare(a) = mercy; arderi de tot = burnt offerings; săpat în palme = engraved on the palms; `phrase_repair` «în aici Cuvântul» → «Până aici, Cuvântul». Effort: tiny.
- **More evidence (2026-12-22 to 2026-12-25, logs `2026-12-22_191908` and `2026-12-24_164540`, Quality, P2): Christmas words read wrongly.** «magi» (the wise men): 12-25 19:09:38 «m-am uitat la magi cu câtă bucurie s-au dus» → "I looked at the **magicians**"; 19:11:36 «ca și la magi» → "just like in the **miracles**"; 12-22 19:59:13 (song) «ca și magii» → "**as if by magic**"; 12-27 10:06:56 (paused) "**magic begins**". «păstori» (shepherds): 12-25 18:43:24 «de pe vremea păstorilor» → "from the time of the **pastors**"; 19:10:47 «ciobani, păstori» → "shepherds, **pastors**" (12-20 09:04:06 the same). «seară de ajun» (12-24 17:00:16) → "this night of **vigil**" (Christmas Eve); in the same line «vă spunem **bine, ați venit**» (bine ați venit) → "we **tell you clearly**, you have come". **Change:** rows magi / magii / magilor = the wise men; păstori(i) with Betleem, îngeri, iesle, steaua, turmă, ciobani, or in a nativity passage = shepherds (pastor only for a church's pastor); (seara de) ajun = (Christmas / New Year's) Eve; `phrase_repair` «spunem bine, ați venit» → «spunem bine ați venit». Effort: tiny. **More (2026-12-27 evening, log `2026-12-27_174828`):** 18:30:45, the message's own title «din **iesle** spre un nou an» → "from the **wilderness** toward a new year"; 18:14:32 «să rămânem… la **postul de veghere**» → "in the watchfulness of **fasting**"; 18:49:45 «Gândiți-vă puțin la **magi**. | **Magii** nu aveau o hartă» → "Think for a moment about **magic**. | **Magicians** didn't have a map" ; 19:31:23 «Gândiți-vă la **magi**, în toate statuetele» heard «maci» → "Think about the **sacrifices** in all the statues", next line «gândiți-vă la **păstori**» → "think about **pastors**", though 19:28:50 «mesajul la păstori, în câmpii» came out "shepherds" (magi wrong in every Christmas service so far; boost «magi / magii» in December). **Change:** rows iesle = manger; post de veghere / postul de veghere = watch post (post = fast only alone or with rugăciune).
- **Seen again (2026-12-27 evening, log `2026-12-27_174828`, Quality, P1): church words, 7 more lines, shown.** «har» left in Romanian again (12-20: "this har of God"): 19:39:15 «prin grație, prin har» → "through grace, **through har**", though `glossary.csv` has har = grace: the row does not reach the output. «cercetare» (God visiting / searching hearts; also 10-25, 11-01 and 12-06 in the logs): 19:52:33 «a slujit cu amprenta cercetării» → "the mark of **research**", 19:53:32 → "considering the **searching**". «formație» (the church band / music group): 19:35:59, 19:37:12, 19:39:03, 19:41:49 → "You are in a **formation**", "of the **formations**". **Change:** an output check: an English caption with «har / harul / harului» → grace; rows cercetare = God's searching (of the heart) / visitation, never research; formație = music group / band. Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) 15 glossary rows; "har / harul" left in the English is put right in the caption (the row was in the prompt and Gemma still left it); magi / magii / magilor boosted in December only: recogniser errors 397 → 397 of 10,177 words, «maci» (poppies) → «magi».

## 10. Empty-phrase fallback misses short Romanian words — `done` — stream B

- **Evidence (2026-10-24 11:39):** the Romanian recogniser returned nothing, the multilingual
  one heard "binecuvinteze." and it was still dropped: the fallback needs a Romanian-looking
  score > 0, and one word without diacritics or common words scores 0.
- **Change:** in RO→EN (locked, or auto with Romanian current) accept the multilingual text
  unless it scores as English (< 0).
- **Effort:** tiny.

## 11. Prayer language: idioms and the pronoun for God — `done` — stream D: `data/idioms.csv` injected when present; one rule for You/you · 2026-11-09: capital only when about God, speaker's person kept (prompt; evening cases not yet fixed) · 2026-11-15: domnule / domnul + name = sir, Mr.; You/He lower-cased with no God word near · 2026-11-29 morning `done`: «domnul» with a verb of speaking or in prayer / revelation = the Lord; «domnule» dropped from EN→RO when the English has no sir; bench: both marked lines right (were right in the base replay too) · 2026-12-01 (11-29 evening): «ce vrei să-ți fac?» is the Lord asking: "you" lower case (every such line right in the replay) · 2026-12-10 (12-06 evening) `done`: «mă rog / cuvântul, domnului» = the Lord · 2026-12-28 `done`: "gentleman" for the Lord, «să-l folosim» = it

- **Evidence (2026-10-24 11:41, prayer, Best):** "te rugăm frumos" (we humbly / earnestly pray)
  → "we ask beautifully"; "fiorul Duhului Tău" (the stirring/touch of Your Spirit) → "the
  shiver of Your Holy Spirit"; in the same prayer "before you … for you are the God" and then
  "Your Holy Spirit", "You let Your comfort": capitalisation switches mid-prayer.
- **(12:18, sermon):** "așa a găsit El cu cale" (so He saw fit) → "so he found a way out of
  this garden" (idiom read literally; and "he" for God, after "He calls them home").
- **(12:23, sermon image):** "liniuța dintre anul nașterii și anul morții" is the well-known
  "dash between the dates" on a tombstone; it came out as "a line" and later "for his journey
  to come to an end" (the image dropped). Idiom list: "liniuța" (on a grave) = "the dash".
- **Everyday Romanian too (12:26, a story):** "în aceeași scară" (the same entrance/stairwell
  of an apartment block) → "on that same **ladder**"; "pe artera cealaltă" (the other street)
  → "on the other **artery**". Idiom list: "scara (blocului)" = "entrance / stairwell".
- **Preacher's connectives (12:27):** "în al treilea rând" (thirdly / third) → "in the third
  place"; "dacă vrei / dacă vreți" (if you will) → "if you want". Small, but they make the
  English sound translated.
- **(12:31):** "tot ce atârnă de voi" (everything that depends on you / all you can) → "everything
  that concerns you"; "mă voi întâlni cu Tatăl tău" (her husband, the preacher's father) →
  "your **F**ather" (capitalised as if God; same as "His footsteps" for Dragoș at 12:30).
- **(12:51):** "n-a umblat după scaune" (he never sought positions / places of honour) → "I'm
  not looking for chairs" (idiom literal, and the person changed).
- **(12:53):** "a stat în spărtură" (stood in the gap, Ezekiel 22:30; recognised "a dat în
  sfărtură / spărtură") → "gave in sacrifice"; EN→RO "reward" → "recompensă" (church Romanian
  "răsplată", Matthew 10:41).
- **(13:29):** "tata Dragoș" / "Tate Dragoș" (Dad Dragoș, the children's father, said with
  affection) → "**Father** Dragoș" (reads like a priest's title; also "Father, Dragoș" at 19:20
  yesterday); "fratele lui Dragoș" (Dragoș's brother) → "his brother Dragoș".
- **(13:37, a pastor's memories):** "l-am căsătorit, l-am botezat" (I officiated his wedding,
  I baptised him) → "then **I married him**"; "o familie model" (a model family; recognised
  "modernă") → "a **modern** family"; "sosind în Portland" → "Pollan".
- **"domnule" vs "Doamne" (12:29 and 13:43):** "Mulțumesc, domnule, pentru biserica de aici"
  (thank you, sir / brother, addressing the host pastor) → "Thank you, **Lord**". "Doamne" is
  God, "domnule" is a man; the prompt/glossary should keep them apart.
- **Change:** a short list of Romanian church idioms in the prompt (or glossary): "te rugăm
  frumos" = "we humbly pray", "fiorul Duhului" = "the touch of the Spirit", "slăvit să fie" =
  "praise be"…; one rule for addressing God (always You/Your, or always you/your).
- **Effort:** small; collect idioms as they appear.
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P3): the wrong person.** Capital
  He for something that is not God: 11:37:12 worry «așa se joacă cu noi» → "that is how **He** plays
  with us"; 09:11:12 the preacher → "**He** says **He** is speaking". NLLB (EN→RO) makes the male
  preacher feminine again: 10:38:35 «fii **atentă**», 10:42:30 «nu te lăsa **copleșită**», 10:55:35
  "God was proud of him" → «**eram mândră** de el» (Friday 2026-11-06: «sinceră», «ascultătoare»,
  «frustrată», «uimită»). Prompt line: capital He/You only when the referent is God; NLLB: prefer
  the masculine (or a speaker setting) for first-person adjectives.
- **Seen again after done (2026-11-08 evening, log `2026-11-08_173244`, Best, P2): a person's "you" and "he" written as God, and the speaker's "I" lost.**
  19:14:34 «N-ai schimbat nimic» (you, a person) → "for **You** have changed nothing"; 19:41:18 «uită-te pe mâna ta» →
  "look at **Your** right hand"; 19:49:38 «dacă mai există printre noi [gesturile acestea]» → "if **He still exists**
  among us" (God's existence put in doubt on screen); 19:35:47 the pastor's self-mocking "I must be prudent" monologue →
  "so that **He** won't take anything by surprise", 19:36:04-08 «că mi-a dat Dumnezeu… consum» → "God has given **you**…
  **you** can spend"; 19:41:52 «copiii cărora le spui» → "children whom **He**"; 18:42:29 «lăsam microfonul, plecam la
  mama» → "**we** would leave… **the mother's** bench". **Change:** prompt rule: keep the speaker's person; capitalise
  He/You only when the referent is God in this sentence; a «mai există» after a demonstrative refers to the thing, not
  God. Bench on these pairs. Effort: small.
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** prompt rule: capital You/He only when the sentence speaks of or to God; keep the speaker's person (I stays I). **Bench:** evening unchanged at 16 still wrong (the four person-as-God lines still capitalised: the rule alone is not enough, a post-check is the next step); luigi-mitoi chrF++ 62.51 → 62.64, BLEU 35.15 → 35.36 (best of the series); Gemma 0.64/1.05 → 0.64/1.04 s, recogniser 0.23/0.26 s.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): «domnul / domnule» (sir, Mr.) as "Lord" and capital You/He for people, ~13 times, most in one story.** 11:00:32 «Domnule <initial>…» → "**the Lord**", 11:00:48 "but why, **Lord** B?", 11:04:21 "the **Lord** B", 11:05:00 «Sunați-l pe domnul din America» (call the gentleman in America) → "**Hear the Lord from America**", 11:01:58 «Domnule, te-ai ținut de cuvânt» (said to the preacher) → "**Lord, You** are a man of **Your** word"; a drunk man speaking to the preacher gets "You" at 10:58:38, 10:58:42, 10:59:26, 11:03:43; 09:16:30 the devil → "that is what **He** teaches us"; 09:26:28 hands → "we do not lift **Him** up"; 09:06:51 the brother praying → "accompany **Him**". **Change:** «domnule», «domnul + name/initial», «domnul din…», «domnule doctor» = sir / Mr. (idiom rows + prompt line); capital You/He only when the sentence names God (the 11-09 prompt rule isn't enough: a post-check that lower-cases You/He when the piece has no God word and the previous piece didn't either).
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P2): the morning's `pronouns_lowered` fix misses vocatives to things and «tu» to the hearer, 4×, all in one parable.** 18:48:27 «focul, tu ești cel mai tare?» → "fire, are **You** the strongest?"; 18:50:20 «moarte, Tu ești cea mai tare» → "death, **You** are the strongest"; 18:49:35 the wind «Și atunci a spus» → "And then **He** said"; 18:51:42 «când te-ai dus în casa celui necăjit» (to the listener) → "when **You** went into the house". Also EN→RO 20:05:35 "Search to us" (to God) → «**Căutați** la noi» (plural «voi» for God). **Change:** a vocative noun before «tu» (focule / foc, moarte, vântule, apă, munte, omule) means a thing or a person: lower-case; «tu» in a «când ai…?» question to the congregation stays lower-case.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** «domnule», «domnul + name/initial», «domnul din …» (not cer/ceruri), «domnule doctor» = sir / Mr. (prompt line + a note in the piece); post-check: You/Your/He/Him/His lower-cased (not at a sentence start, but after the recogniser's "because.") when neither this Romanian piece nor the previous one names God (Dumnezeu, Doamne, Domnul not before a name, Isus, Hristos, Tatăl, Duhul, a mid-sentence capital El / Lui…) and the English doesn't either (`live.pronoun_check`). **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 8 → 4: "Mr. B", "the gentleman from America", the drunk man's "you" throughout now right; the four left all have a God word in the piece or the one before ("serve Him" next to «Cuvântul lui Dumnezeu», "lift Him up before God", "grow up with Him" after «Tată», "where He was not alive" after «Hristos a înviat»), as the rule allows. Risk: a prayer that goes two pieces without naming God gets lower-case "you".
- **Seen again after done (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): the 11-15 «domnul = sir» rule now turns the Lord into "the gentleman".** 11:55:58 «asta nu o să vă spun, însă **Domnul** a spus că El este bun cu cei ce se poartă bine» (recogniser lower-case «domnul») → "but **the gentleman said** that He is good to those who behave well" (a revelation about God); 11:50:25 «Și, mă rog, **domnilor**» (probably «Domnului» or «dragilor») → "I ask you, **gentlemen**"; EN→RO 11:22:42 "Thank you." → «Mulțumesc, **domnule**» (invented). **Change:** «domnul» with no name/initial after it and a verb of speaking (a spus, a zis, a vorbit, a promis) or in a revelation/prayer context = the Lord; only a vocative «domnule», «domnul + name / initial / din <place>» = sir / Mr.; never add "domnule" in EN→RO. Effort: tiny.
- **Seen again after done (found 2026-12-27 evening by searching all service logs, Quality, P1): the Lord as "the gentleman" with «Domnului» capitalised by the recogniser, 4× in three weeks, twice within six minutes tonight.** 12-27 19:23:09 (on screen) «**Sfatul Domnului** este… să continuăm să ne rugăm» → "The advice of **the gentleman** continues"; 12-27 19:17:51 (`2026-12-27_174828`, on screen) «sfătuiți de Cuvântul lui Dumnezeu, să-i **mulțumim Domnului** împreună cu cererea aceasta» → "advised by the Word of God to thank **the gentleman** along with this request"; 12-20 10:26:01 «Cine este cel ce-a dat un sfat **Domnului**?» → "who gave advice to **the gentleman**?" (Isa 40:13 / Rom 11:34); 12-08 21:24:34 «să **mulțumim Domnului** pentru ocazia de a fi împreună la casa lui Dumnezeu» → "let us thank **the gentleman**". The source was right, so `lord_domnul` had nothing to repair. **Change:** an output check beside `lord_sir`: "the gentleman" / "gentlemen" with a bare capital «Domnul(ui)» in the Romanian (no «domnule», «domn», name, «din …» or «doctor») → "the Lord". Effort: tiny.
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P2): capital You for the person God speaks to.** 18:27:26 «Daniel Grigoraș, ce vrei să-ți fac?» (the Lord asking a man) → "what do **You** want me to do?"; 18:29:53 «Ce vrei să-ți fac, îi spune Domnul» → "What do **You** want me to do? the Lord says"; 19:29:06 Job «când s-a comparat» → "when **He** was compared". **Change:** «ce vrei să-ți fac?» (Luke 18:41, the evening's theme) is the Lord speaking: "you" lower-case; the post-check lower-cases You when the piece's God word is the speaker (îi spune Domnul), not the one addressed. Effort: tiny.
- **Done 2026-12-01 (2026-11-29 evening):** `guards.lord_asks`: with «vrei să-ți fac» in the Romanian, "do You want" / "for You" are lower case. Every such line in the replay reads "what do you want me to do" (the bench's regex is case-blind and still counts L01, L02). L03 (Job «s-a comparat» → "He") not covered.
- **Seen again after done (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1): «mă rog Domnului» / «cuvântul Domnului» as "sir", 3× (the morning had «Cântați, domnule» → "Sing, sir").** 19:27:02 «Luăm noi aminte la lucrul acesta mă rog, domnului,» → "Let us take note of this, **I pray, sir**,"; 19:42:35 «…care vine de la Dumnezeu și mă rog, Domnului,» → "and **I pray, sir**,"; 19:30:19 «Foarte frumos, cuvântul, domnule, îi spune» (likely «cuvântul Domnului») → "the word, **sir**, tells you". **Change:** «Domnului» (genitive / dative) is always the Lord, and «mă rog(,) Domnului» = "I pray to the Lord"; the «domnule = sir» rule only for «domnule» with no «mă rog» / «cuvântul» before it, never in a prayer or about Scripture. Effort: tiny.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) «domnule / domnului» right after mă rog, ne rugăm, cuvântul, cântați, lăudați… = «Domnului»; «domnului» alone = the Lord; "I pray, sir" → "I pray to the Lord". 0 → 3 of 3. «Mulțumesc, domnule», «Domnule, unde mergeți?», «mă rog, domnule Popescu» stay sir (tests).
- **Seen again after done (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, P1): «Domnul / Domnului» + a misheard word becomes "Mr. <word>", «domnule» to Jesus is "sir", 5×.** 11:37:13 «**Domnul Repta**, nu peste… interval mare de timp» (likely «Domnul repetă») → "**Mr. Repta**, not over a long period" (shown); 11:52:58 «Și asta ne spune și nouă, **domnule**. | Domnul.» → "And this tells us as well, **sir**." (shown); 11:43:01 the disciples to Jesus «dă-ne, **domnule**, drumul acasă» → "Give us, **sir**, the way home" (shown; the Gospel has them speak to the Lord); 09:25:27 «spune cuvântul **domnului Neac**» → "the word of **Mr. Neac**" (paused); log `2026-12-13_090814` 09:09:14 «Cuvântul **Domnului Florin** ce privește» (likely «Domnului, în ce privește») → "the Word of **Mr. Florin**" (paused). Also (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, P1, before the fix): 21:24:34 «să mulțumim **Domnului** pentru ocazia» → "let us thank **the gentleman**" (shown). **Change:** «Domnul / Domnului» + a capitalised word is "Mr. X" only when X is a known person (today's names, saved names, a first-name list); otherwise, and always after «cuvântul», it is the Lord and the word is dropped or repaired ("repta" → repetă); «domnule» addressed to Jesus inside a Gospel retelling (disciples, «zice Domnul» nearby) = "Lord". Tests on these lines. **Effort:** small.
- **Seen again after done (2026-12-13 evening, log `2026-12-13_182923`, Quality, shown, P1): the Lord as "the gentleman", «mă rog» as "I beg you".** 19:22:16 «Bunătatea lui Dumnezeu rămâne neschimbată, slăviți să fie numele **Domnului**,» → "blessed be the name of **the gentleman**," (a stock praise phrase); 19:22:02 «nu-i părtinitor de culoare sau, **mă rog**, de alte lucruri» → "toward color or, **I beg you**, other things" (a filler: "or whatever"). **Change:** «numele Domnului» and every «slăvit / binecuvântat / lăudat să fie … Domnului» are the Lord, never sir / gentleman (a post-check: "gentleman" / "sir" with «Domnului» in the source is retried); «sau, mă rog,» mid-sentence = "or rather / or whatever". **Effort:** tiny.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `guards.lord_is_sir`: "gentleman" / "sir" for a capital «Domnului» with no «domnule» in the piece is retried, and `lord_gentleman` puts the Lord if the retry keeps it (a real gentleman stays, tests); «sau, mă rog,» mid-sentence = "or rather". 0 → 2 of 2.
- **More evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, P2): capital Him for a thing.** 18:33:56 «[cerem ceva…] este riscul ca să-l folosim în lucruri de plăcere» (James 4:3: what we ask for) → "the risk that we would use **Him** for things of pleasure". «Dumnezeu / Domnul» in the piece before let it pass the post-check. **Change:** note for «să-l / să o folosim» after «cerem / a cere ceva»: the thing asked for, "it". Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) a lone "gentleman / sir" for «Domnul» with no man in the piece becomes the Lord; the note says when «-l» is a thing. The 12-13 branch has its own version of the first rule; in the merge the text fix runs first and only what it leaves is translated again.

## 12. Language detection: check the Romanian recogniser before switching — `done` — stream B: the Romanian transcript as a second vote, English heard only by Parakeet translated, length floor back home · 2026-11-10: Romanian said in English mode is captioned from the Romanian transcript, two in a row switch back · 2026-11-15: no EN→RO caption from a piece with 2+ non-English words (a lone fallback piece: any) · 2026-12-10 (12-06 evening) `done`: English inflections are English; gibberish given back is hidden · 2026-12-28 `done`: English inside a Romanian sermon shown as said; ums are not foreign words; a quiet English testimony switches

- **Evidence (2026-10-24 11:42:5x, all-Romanian service, auto):** during a prayer the
  multilingual model wrote Romanian speech as "Family PUV, the most as court and the first
  time." (10 words, 5 of them common English words: score -0.5). That met the one-phrase
  rule (≥10 words, ≤ -0.5) exactly, so the app switched to EN→RO for 3 phrases and showed
  "Familia PUV, cea mai mare și prima dată." / "în acest, ei se uită la noi, ultimul meu." /
  "echipa." in Romanian before switching back.
- **Change:** before leaving Romanian, also score the Romanian recogniser's own transcript of
  the same audio (it is computed anyway, `ev["ro"]`): switch only if *it* also looks
  non-Romanian. A real English speaker makes the Romanian model produce nonsense with few
  Romanian function words; garbled Romanian still does. Also tighten the one-phrase bar
  (-0.6, 12 words). Until then: lock RO→EN for all-Romanian services.
- **More evidence (11:46, English obituary):** the opposite failure. While the English
  reader spoke, a 2-word phrase "pasă de." (one diacritic, so a strong Romanian score) switched
  straight back to Romanian, and two English sentences were then dropped as empty ("He didn't
  care about the earthly things, the earthly possessions", "Everything he did was for that
  purpose.") because the Romanian recogniser heard nothing. Returning home needs a length
  floor too (≥4 words for a one-phrase switch), and an empty Romanian transcript with a clearly
  English multilingual one should count as an English vote (and be translated EN→RO), not be dropped.
- **Mixed speaker (12:44-12:45, Romanian and English sentence by sentence):** the switch rule
  kept up well (one phrase lost per switch). It can't handle a switch *inside* a sentence:
  "He loved the Lord. Is it true? Dragoș a iubit pe Domnul" (said in Romanian) came out as
  "Dragosh a you be pedomun" from the English recogniser.
- **Effort:** small; replay both service logs to tune.
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P2): Romanian inside English mode captioned as garbage.** 19:07:10 "in **FSN capitolopatru,
  versetus shaptashpe**" (Efeseni 4:17) → copied into the Romanian caption; 19:11:49-58 "and **Sudhid** comes… in
  **Sadiqam Tot Simpichware**"; 19:05:21 "That chair pent through **Voi Parinsi**" (Romanian «voi, părinții»); 19:14:18
  "**Prashisa** Lord" (Praise the Lord). Back to Romanian took ~1 min at 19:17 (hidden). **Change:** when Parakeet's
  piece has a low English score, run the Romanian recogniser on it too and take the better-scoring text (or drop it).
  Effort: medium.
- **Plan (2026-11-09, not built):** the gate already switches to the Romanian transcript when the English piece fails the gate (`gate_switched`), but these pieces passed it: Parakeet's romanised words (FSN, capitolopatru, Parinsi) are not in the English lexicon yet are few enough. (1) In `Pipeline._screen`, when lang = en and `ev["ro"]` exists, compute the English lexicon share of Parakeet's text and the Romanian share of the Romanian text; take the Romanian text (log `gate_switched`) when Romanian's share is ≥ 0.2 higher and its `lang_score` > 0.15, even if the English text was kept. (2) Count two such switches in a row as a vote for Romanian in `lang.update`, so the way back from English takes seconds, not a minute (19:17). (3) Tests from the evening lines (Efeseni 4:17, voi părinții, Praise the Lord); replay the log offline (it holds both transcripts) for the false-switch count on English pieces of the 10-24, 10-25 and 11-08 logs, then bench the English part of the 19:13:55 clips. Effort: medium (1 day).
- **Built 2026-11-10 (branch `live-voice`):** parts (1) and (2) of that plan, in `pipeline._gate` (`romanian_inside_english`, log fields `gate_switched` + `ro_inside_en`, count `ro_inside_en`) and `LangTracker.go_home`. In auto mode with Romanian as the home language, an English-mode phrase is captioned from the Romanian recogniser's transcript when that transcript has ≥ 3 words, reads as Romanian (`lang_score` > 0.15) and its real-word share beats the English text's by ≥ 0.2; two such phrases in a row switch the language back to Romanian. `live.ro_inside_en: false` turns it off; a locked language never second-guesses. **Offline replay** (`scripts/idea12_replay.py`, both transcripts are in each log record): on the pure-English Alex sermon 0 of 104 phrases switched, in two runs (0 false switches of 208); on the 2026-10-24 eulogy 4 of 70, all four Romanian said in English mode («Oamenii lui Dumnezeu e greu de înțeles», «Dragoș Puha a finanțat… evanghelizări», «Slavă lui Dumnezeu că mai simțim»). One of the four is half English ("It's okay to cry because you loved your dad"), and that half is lost with the switch: a phrase is one language. **Not done from part (3):** the 2026-11-08 evening log and the 19:13:55 clips are not on this Mac (`logs/services/2026-11-08_173244.jsonl`, `logs/recordings/2026-11-08_191355.wav`), so the Efeseni 4:17 / «voi, părinții» / "Prashisa Lord" lines were not replayed; run `scripts/idea12_replay.py <that log>` where they are. «That chair pent through Voi Parinsi» would not switch (the phrase is mostly real English). For Live Voice this is the fix for the first known limit of `docs/live_voice_plan.md` §12 (Romanian inside an English chunk voiced as English), and the two-in-a-row vote shortens the second (the voice talking on over the speaker's Romanian).
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): two Romanian pieces taken as English and captioned in Romanian.** 09:33:37 Gen 26:24 read in fast Romanian, heard by Parakeet as "She shall kut the children." → «**Ea va tăia copiii.**» (she will cut the children, during Scripture); 09:37:14 «Ghedeon a coborât la apă cu 300…» → "Get one coborila up cu tre de woman." → «Ia un coborila în sus cu femeia.». Both a lone piece between Romanian ones, both with non-English tokens («kut», «coborila», «cu», «tre»); the app switched back at once. **Change:** a lone switch piece is captioned from the Romanian transcript when that reads as Romanian (the 11-10 `romanian_inside_english` rule, applied to the *first* English piece too), and never EN→RO from a piece with ≥ 2 non-English tokens.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** both wrong switches came through the "English the Romanian model missed" fallback with an empty Romanian transcript, so the 11-10 rule had nothing to compare (it already runs on the first English piece otherwise): that lone piece must now be all English words («kut» was the only foreign word in "She shall kut the children."), and in English mode a piece with 2+ lower-case non-English words is not captioned (`low_confidence`, reason `not_english`). Tests cover both live lines; the replay didn't switch on either, on main or the branch, so the bench can't show it. **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90).
- **Seen again after done (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1): the 11-15 `not_english` rule dropped 7 clean English sentences of the sermon.** 18:25:24 "advertised our businesses, maybe through a business card, maybe through"; 18:26:28 "It finds a way to fill that need and then it pushes it to consumers."; 18:29:27 "We utilize our own methods, we utilize our own forms of excelling ourselves"; 18:32:30 "We see that the Lord grants certain gifts and abilities and talents to people through his spirit."; 18:33:00 "And he built the… tabernacle and all of its furnishings."; 18:33:26 "These are all people, these are all circumstances, these are all skills."; 18:44:05 "David spends so many of his Psalms and says, Lord, why? Why are they behaving like this?": all `low_confidence`, reason `not_english`, while the gate's features said `real_share` 0.92-1.0, `foreign` 0. Cause (checked with `pipeline.non_english`): the English lexicon has no inflected forms, so «finds, pushes, consumers», «grants, abilities», «circumstances, skills», «spends, behaving», «advertised, businesses» count as 2-3 non-English words, ≥ `en_foreign_max` (2) for pieces under ~20 words. **Change:** in `non_english`, fold English inflections (-s, -es, -ies, -ed, -ing) before the lexicon look-up, or count only words the gate's `real` test also rejects; keep the 11-15 lines («kut», «coborila … cu tre») dropped (tests for both). Effort: small.
- **Also seen (2026-12-06 evening, same log, P1): Romanian said by the English preacher shown as romanised gibberish on the Romanian screen, 5×.** 18:45:38 "Knikalakinovek" → «Knikalakinovek»; 18:45:44 "Kun nekalakinovek, we remember…" → «Doar nekalakinovek, ne amintim…»; 18:45:55 "Bache frate." → «Bache frate.»; 18:46:01 "Bachefrate Shinauntru Nostru We can't stand that person." → «Bachefrate Shinaentru Nostru Nu putem suporta acea persoană.»; 18:46:10 "Bachrate." → «Bachrate.». The Romanian recogniser had it («pace, frate!» at 18:46:10, «și înăuntrul nostru» at 18:46:01), but `romanian_inside_english` needs ≥ 3 Romanian words, and capitalised scraps (Bache, Shinauntru, Knikalakinovek) never count in `non_english`. **Change:** in a piece of ≤ 6 words, capitalised words that are neither English, saved names nor today's names count as foreign; take a 2-word Romanian transcript («pace, frate!») when the English one is all such words; an EN→RO output equal to its source (non-English words passed through) is not shown. Effort: small.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) `non_english` folds English inflections (-s, -ed, -ing, -ies, doubled consonant) unless the word is Romanian: the 7 dropped English lines 3 → 7 of 7 (3 were counted right before by words near them), "She shall kut the children" and "Get one coborila up…" still counted; the log replay hands 0 of 303 English phrases to the Romanian transcript. An EN→RO caption that only gives back gibberish is hidden ("Knikalakinovek.", "Bachefrate."); not when English follows in the same piece ("Knikalakinovapek, we remember…", "Bachefrate. This is where…").
- **Seen again after done (2026-12-27 morning, log `2026-12-27_092519`, installed app fa4e7e6, Quality, auto, P1): the start of a quiet English testimony dropped, 17 s with no caption.** 10:10:17 "Uh today I'm gonna be presenting the uh mission trip that I went on from November thirteenth until November twenty seventh.", 10:10:23 "It was uh two week present uh two week mission trip.", 10:10:27 "uh to Uganda and we", 10:10:30 "did a fundraiser for it um right before I left.": all `empty_stt`, Romanian transcript empty, the English recogniser clean and complete. Speech was at -44.0 / -42.6 dB on the first two: under `lang_min_db` -40 (idea 37), so they could not switch the captions; the 10:10:30 piece was at -36.4 dB and dropped too (reason not checked). Auto gain only climbed afterwards (+2 → +7 → +14 → +20 dB). **Change:** (a) let a quiet piece switch when the Romanian transcript is empty and the English one is ≥ 6 words, all in the English lexicon (the idea 37 garbage was not clean English; replay its clips to check); (b) measure the level against the running noise floor or after auto gain instead of a fixed -40 dBFS; (c) on a switch, caption the English pieces just dropped if they are < 15 s old. Effort: small (a), medium (b, c).
- **Seen again after done (2026-12-27 morning, same log, P2): fillers make clean English fail `not_english`.** 10:16:39 "the entire village was um the entire village was upkept" (real share 0.80) and 10:21:44 "We had uh two uh nurses um f uh doing full-time ministry." (0.83), both dropped as `low_confidence`, reason `not_english`: "um", the stray letter "f" and "upkept" are the 2 words not in the lexicon. **Change:** take um / uh / er / hmm and single letters out before counting (they need not be translated either), and with a piece of ≥ 8 words ask for a share, not a count of 2. Effort: small.
- **More evidence (2026-12-25 evening, log `2026-12-24_164540`, Quality, P1): an English sentence inside a Romanian sermon captioned as garbage while the English recogniser had it clean.** 19:06:31 the preacher asks, in English, "How Jesus Christ lives in our heart": `multi` = "How Jesus Christ lives in our heart.", `ro` = «Au Iisus Christ, Lives din Aur Har.» → shown "**For Jesus Christ, the Life of Gold har.**"; 19:06:33 → "explain today, Ian Pl?"; 19:06:43 → "Hello Jus, <name>". 12-27 11:37:36 ("one minute of favor", likely) «Favoare divină înseamnă in minori» → "Divine favor means **in minori**." | «E mai bine decât un an de muncă.». **Change:** the reverse of `romanian_inside_english`: when the multilingual text is ≥ 5 words, all in the English lexicon, and the Romanian text has ≥ 2 tokens in neither lexicon, show the English as it is on the English screen (no translation, no language switch). Effort: small.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) when the multilingual recogniser has a clean English sentence and the Romanian one scraps, the English is shown as said, without translation (`live.english_inside`). All logs: 33 pieces, nearly all real English that was captioned as garbage. A quiet but clean English piece of 6+ words may switch the language, not at 48 dB down or less (talk at the sound desk). 17 pieces that only had "uh / um" are no longer dropped.

## 13. English → Romanian: grammar, wrong-language words, idioms — `done` — stream E: translator per direction; Best uses NLLB for EN→RO (bench: 21/22 vs 20/22, 1.45 s vs 2.25 s) · 2026-11-29 morning `done`: EN→RO pass after NLLB (Christ('s) = (lui) Hristos, Cristos → Hristos, Hebrews = Evrei, used to → obișnuiam să), stage directions ("(so let's) go (to the) next slide (please)") not captioned, a near-homophone said again dropped; "Christ's" was turned into "Christmas" by the names step before NLLB (fixed); bench: EN→RO lines 1 / 8 → 8 / 8 right (2 of them probable) · 2026-12-01 (11-29 evening): EN→RO rows take for granted = a considera de la sine înțeles, unanswered prayers = rugăciuni fără răspuns, (health) fail us = ne lasă; bench: EN→RO lines 2 + 1? → 6 + 1? of 8 · 2026-12-10 (12-06 evening) `done`: the Holy Spirit, church words and calques (`en_ro.py`) · 2026-12-28: "Jesus." never «Doamne!», invented persons, "to not"; Gemma against NLLB benched, nothing switched

- **Evidence (2026-10-24 11:45, obituary read in English, Best):** "especially in these last
  few days" → "în special în acești ultimi câteva zile" (should be "în aceste ultime zile":
  gender/number agreement broken); "they missed the mountain for the molehill" → "au făcut o
  povară din nimic" (an idiom swapped for one with a different meaning; meant "they missed the
  big picture"); "recently." alone → "recentul." (a one-word fragment turned into a noun).
  Speech level -40 dB for this reader (the English speaker's mic is quieter).
- **Worse evidence (11:47, the life story):** "At age eleven" → "La vârsta de **onze** ani"
  (Spanish/Portuguese, should be "unsprezece"); "baptized" → "**botezit**" and "**batizat**"
  (should be "botezat"); "twelve siblings" → "douăspreze" (misspelt); "born … to Barnes
  Cicillia and Theodore" → "**către** Barnes Cicillia" (wrong preposition; "părinților" / "fiul
  lui"); "May nineteenth, nineteen sixty-three" → spelled out in words, then the next chunk
  repeats it as "19 mai 1963". The 4-bit Gemma's Romanian slips into other Romance languages.
- **More (11:48):** "reunited" → "s-a reunionit" (should be "s-a reunit"); "were born" →
  "născu" (cut short); "In nineteen ninety-six" → "În nouăsprezece de nouăzeci și șase"
  (1996 garbled; the recogniser spelled the year as words). Children's names half translated:
  Jonathan → Ionatan, Sarah → Sara, Joseph → Iosif, but Joshua, Abigail kept: a family's own
  names should stay as they are. Paraschiva Procopoi → "Potaskiva Prokopoy" (see idea 14).
- **More (11:49):** "thanked God" → "îi mulțumea **pe** Dumnezeu" (should be "lui Dumnezeu");
  "in the fear of the Lord" → "în **temearea** Domnului" (not a word: "frica / temerea");
  "his kingdom" → "regatului Lui" again (see idea 9).
- **More (11:50):** "zeal" → "**zelo**" (Italian/Spanish; Romanian "zel"); "your many prayers"
  → "rugăciuni ale **voastră**" (should be "voastre").
- **More (11:51):** "When Dragosh passed" → "a trecut" (literal; "a plecat la Domnul" /
  "a decedat"); "their fourteen children" → "**cele** paisprezece copii" (should be "cei");
  another `<image|>` token (idea 8). His wife's name came out Patasgeba / Pateskiva (idea 14).
- **More (12:45):** "can ring loud" → "poate **răsună**" (should be "poate răsuna"); "he loved the
  Lord" → "el **i-a** iubit pe Domnul" (should be "l-a iubit pe Domnul").
- **(12:46, Deut 6:5):** "with all your soul" → "cu **toată** sufletul tău" (should be "tot
  sufletul"); "God is faithful" → "Dumnezeu este **fidel**" (church Romanian: "credincios").
- **(12:47):** "my dad" → "**tata mea**", "**tata meu**" (should be "tatăl meu" / "tata"), four
  times in one minute; two more `<image|>` tokens ("Ș<image|>ști", "Adev<image|>Ce").
- **(13:31, the younger brother's thanks):** "Dragosh **l-iubea** pe Domnul" (should be "îl
  iubea"); "a bigger heart than anyone" → "decât **cineva**" (should be "decât oricine"); the
  speaker's self-correction "sorry" → "**din păcate**" (unfortunately); "share Jesus" → "să îi
  împărtășească pe Isus" (literal). His opening ("Hello, my name is Claudiu, I'm Dragoș' younger
  brother") was dropped at the language switch (idea 12).
- **(13:32):** "He never gave up on us" → "El nu s-a **lăsat niciodată în jos** pentru noi"
  (word for word; "nu a renunțat niciodată la noi"); "This was God's timing" → "**Aceasta** a fost
  timpul lui Dumnezeu" (agreement). Also a 3-word "cu ce, și." flipped the app back to Romanian
  mid-English (idea 12's length floor).
- **Also try:** NLLB for EN→RO only (its Romanian grammar is clean; its weakness was RO→EN
  fragments), or a Romanian-checked word list; write dates and numbers as digits.
- **Change:** EN→RO prompt: ask for natural, grammatical Romanian with correct agreement,
  idioms translated by meaning; merge one-word fragments with the next phrase (raise
  `hold_min_words` for EN→RO); consider a short Romanian grammar pass if it stays fast.
- **Effort:** small (prompt); medium if a second pass.
- **More evidence (2026-11-01 09:38-09:40, English sermon on Genesis 37, Best = NLLB EN→RO,
  log `2026-11-01_090734`):** good overall (verse 2 matched Cornilescu). Slips:
  - Bible names left in English form: "Rachel" → «Rachel» (Rahela), "Belpha and Zilpha"
    (recogniser for Bilhah, Zilpah) → kept as heard (Bilha, Zilpa). 09:40:25 / 09:40:36 "Jacob", "Joseph" → «Jacob»,
    «Joseph» in long pieces although 09:38:49 gave «Iosif»: NLLB is inconsistent, a glossary
    row would fix it either way. Same pieces: a cut "…to his | child, to Joseph" → «…pentru el»
    | «Copil, pentru Joseph» (segmentation, as idea 25).
  - **Wrong words NLLB makes up (shown, marked):** 09:43:49 "…with our children. **Amen.**" →
    «…cu copiii noștri. **Amintește-mi.**» (remind me; again 09:45:23, every time «Amen» ends a long piece; **fixed 2026-11-01** in `NLLBTranslator`: «Amintește-mi» → «Amin» when the English said Amen, since NLLB ignores the glossary's amin row): a glossary row Amen = Amin, and a
    check that a final «Amen» stays «Amin». 09:44:14 "it doesn't matter what it is, **anything
    at all**" → «…nu contează ce este, **nimic**» (nothing): the opposite; the negation guard
    (idea 5) only runs RO→EN. 09:43:45 the recogniser made "gives us as parents, as fathers,
    as mothers, wisdom" into "gives us **his** parents… **his mother's** wisdom" → «să ne dea
    părinților săi… înțelepciunea mamei sale» (nonsense, faithfully translated). A Bible-names row set
    EN→RO (Rachel=Rahela, Leah=Lea, Bilhah=Bilha, Zilpah=Zilpa…) in the glossary.
  - Capital «El» for a man: 09:39:25 "he made him a robe" → «**El** i-a făcut o haină» (Jacob).
    The You/He-for-God rule (idea 11) leaks into EN→RO; NLLB has no context for it.
  - Filler kept and subject lost at a piece start: 09:40:17 "um didn't want to listen" (they)
    → «**Um nu a vrut**» (singular); 09:40:21 "had a plot" → «**A complotat**» (singular). Strip
    um/uh before translating; the plural subject was in the previous piece.
- **More evidence (2026-10-31 sound check with an English sermon text, logs
  `2026-10-31_163237` / `_171344`, Best = NLLB EN→RO, P2):** the key word of the text lost:
  "it's easy to have **faith**" → «e ușor să ai **încredere**» (trust) 4× (16:49:51, 17:17:15,
  17:26:49, 17:30:04) while "faith" alone gave «credința»; "Look at **Peter**" → «Uită-te la
  **Peter**» 3× (16:50:33, 17:17:55, 17:32:28; «Petru» in the next pieces); "God is silent" →
  «Dumnezeu **tacă**» 3× (should be «tace»); "We begin with confidence in God" → «**Încredeți-vă**
  în Dumnezeu» (an order); "step out of the boat and walk" → «să **cobor**… să **merg**» (1st
  person). **Change:** apply EN→RO glossary rows after NLLB the way the 2026-11-01 Amen → Amin
  fix does (faith → credință, Peter → Petru, the Bible names above), plus a short fix-up list
  of NLLB verb slips («tacă» → «tace»).
- **More evidence (2026-11-06 19:56:35-19:57:06, English reading of Mark 6:38-42, log `2026-11-06_195618`,
  installed app 0.1.2):** the reading was mostly good, with Cornilescu at 19:56:54. Slips:
  «**Discipolii**» / «discipolii» for "disciples", right after the verse's «ucenicilor» (row:
  disciples = ucenicii); «**cele două pești**» for "the two fish" twice, though the verse has
  «cei doi pești» (gender agreement); "sit down" → «toți **vor sta**» (future, not a command).
  Verse splice, marked: 19:56:49 already gave «…a luat cele cinci pâini… a binecuvântat», then
  19:56:54 repeated «cele cinci pâini și cei doi pești… a rostit binecuvântarea» (see idea 3).
  **Meaning reversed (2026-11-06 20:16:28, prayer, shown, marked):** "You've been **through with
  us** | through trial and tribulation" (You've gone through it with us) → «**Ai terminat cu
  noi.**» (You are finished with us), the opposite in a prayer: the cut left "been through
  with" reading as the idiom. Idea 25 applies in English too: keep "through with us" open
  when the next piece continues «through…». Otherwise this prayer was good.
  20:18:17 "the **ushers** will come up with the offering basket" → «**ofițerii** vor veni…»
  (officers): a church-word row (the term this church uses for ushers; ask). 20:17:25 "Would
  you allow your word" → «Vrei să-**mi dai** cuvântul tău» (give me). And "Amen. Amen." came out
  right («Amin, amin») inside 20:17:54: only some positions fail.
  **Word cut and misheard, on screen (20:18:58-20:19:12, announcements, marked):** "our church
  **pick** | **picnic** again at [a local park]" → «**Am ales biserica.**» (we chose the church) |
  «Picnic din nou…»; "we plan on doing a **bomb fire** | **bonfire**" → «plănuim să **ardem o
  bombă**» (we plan to burn a bomb), corrected by the next piece. The English recogniser ends a
  piece on a half-word and repeats it whole: idea 25's cut-word drop, English side (idea 16).
  A word list could keep "bonfire". The place name and the date came through.
  Same announcements (marked): 20:19:27 "on the twenty-seventh of November, we will **not have
  youth**" (no youth service) → «nu vom **mai avea tineri**» (we'll no longer have young people):
  row, youth (the meeting) = întâlnirea de tineret; 20:19:45 "Christmas **candles** | **carols**"
  → «cântăm niște **lumânări**» (we sing candles); "keep you guys heads up" → «a vă ține **pe
  capete**» (on heads). «Proclaim», the youth's December event, is a name to keep in English:
  the same word came out as «am proclamat» / «o proclamare». Dates and places were right.
  Talk that followed: 20:21:30 "we **sat around** before **service**" → «am stat **în jurul valorii**
  de înainte de **serviciu**» (NLLB's stock "around the value of"; serviciu = a job, here slujbă);
  20:22:06 "being asked to pretend to being | be prayed over" → «era cerut sa **pretinda**» (a
  false start translated as meaning, no diacritics). Rows: service (church) = slujbă.
  Sermon on Gen 39: 20:25:27 "**Potiphar**" heard "**pot of earth**" → «Casa de numit-o **oală de
  pământ**» (the name became a clay pot; marked), though the verse just before had «Potifar».
  The English recogniser could get the Bible names in the running passage as keywords (the
  announced reference gives the chapter). Also 20:25:39 "considered modern day" → «Consideră
  **ziua modernă**»; 20:25:58 "discipling" → «**ucenici**» (noun, the verb lost).
  The sermon's own key term shifts: "Speed Bumps" (title, 20:23:28, kept in English) → 20:29:55
  «**bariere de viteză**» (not a Romanian phrase; limitatoare de viteză). A title announced
  once could hold for the whole sermon. Also 20:29:33 "instances" → «**Instanțe**» (courts; ori,
  situații), 20:29:44 "providing" for God → «**furnizezi**» (supplier's word; îngrijești), and
  more «um/uh» left in (20:30:13, 20:30:20): the filler strip would clear all of these.
  **NLLB drops whole sentences from multi-sentence pieces (shown, marked):** 20:32:06 "**I speed
  up.** Not the little ones… like the humps. **Okay. What happens to you guys in a van?**" → only
  «Nu cele mici… cum ar fi cocoșele.»: the point of the story and the question are gone.
  20:30:28 "…I fell into a hole. **Sometimes it's our own foolishness.**" → the last sentence
  gone, and it was the point. Change: split a piece at sentence ends before NLLB and translate
  20:41:30 "**Pride.** And at seventeen years old…" → «Și la 17 ani…»: the one-word answer to "a
  spirit of what?" gone, so the congregation never saw the word the point turned on.
  20:51:43 "**is obedience.** You're gonna learn this the hard way." → only «O să înveți asta pe
  calea grea.»: the sermon's key word again, a short sentence at the start of a piece.
  20:53:10 "…this is what's going on. **I'm using you. I'm showing my glory.**" → the last two gone.
  each (small; time on the machine bench), or a length check that retries with the split.
  Word choice, same sermon: 20:32:23 "speed bumps or **humps**" → «obstacole sau **cocote**»
  (an unfortunate word in a sermon; 20:32:06 had «cocoșele»), and "speed bumps" now «obstacole»,
  «obstacole de viteză», «bariere de viteză»: a row per sermon term would end this. 20:33:03
  "Abraham" → «Abraham» (Avraam, for the Bible-names rows; 20:34:12 "Paul" → «Paul», Pavel).
  **«în jurul valorii de»**: 20:33:39 "takes them **around and around and around** for how many
  years?" → «le duce în jurul valorii de și în jurul valorii de și în jurul valorii de…»
  (marked; 2nd time tonight, after 20:21:30): a post-edit can't fix meaning here, but it could
  flag a repeat. A whole line of it is a reason to try Gemma on EN→RO again on the bench. Also
  20:34:07 "another speed bump" → «încă o **greșeală**» (mistake), and 20:33:56 lost diacritics.
  20:36:12 "work on your **character**" → «lucrează la **personajul** tău» (a role in a play),
  though 20:36:18 has «caracterul»: row character = caracter. 20:36:04 "fifty feet. That's…" lost
  the distance (a dropped start, as above). Local place names held.
  Church English taken literally: God "**moving**" → «de ce nu **se mișcă** Domnul?» (20:23:23), «**mă
  voi muta**» (I'll relocate; 20:37:49); "**pouring into** Alex" → «se **revarsă** în Alex» (20:38:03,
  investing in someone). Rows or an idiom list for EN→RO: God moves / is moving = Dumnezeu
  lucrează; pour into someone = a investi în cineva.
  A man's "I" comes out feminine: 20:52:14 «să fiu **ascultătoare** … voi fi **discernătoare**», 20:23:05
  «sunt **sinceră**» (the speaker is a man). NLLB has no speaker; a per-speaker setting is overkill,
  but the masculine could be preferred by default.
  20:52:42 "Scripture **would not tell us**" (conditional) → «Scriptura **nu ne spune**» (flat denial of
  what Scripture says); 20:52:50 "pressed in" → «a apăsat în mai mult».
  More rows: 20:54:55 "the **burning bush**" → «tufișul aprins» (rugul aprins); 20:54:43 "**on fire** for
  God" → «de foc pentru Dumnezeu» (arzător); 20:54:36 "open up **word**" → «o să spun ceva» (the Word,
  «Cuvântul», with no article in church speech).
  **Two that say something false, on screen (marked):** 20:38:53 / 20:38:58 "Till the day we meet our
  Maker and we end up | **in heaven, we're going to have trials**" → «…și ne sfârșim.» | «**În rai
  vom avea încercări** și necazuri» (in heaven we'll have trials): a piece break moved the clause.
  "in heaven" ending a sentence and a new clause after it: don't start a piece on a preposition
  phrase that finishes the last one (idea 25, English). 20:38:43 "He's **had** plenty of these
  days" → «**A băut** destule zilele astea» (he drank plenty these days). Verse: 20:38:27 gave Psalm
  23:4 literally, and 20:38:31 then the Cornilescu in full, so the first line twice (idea 3).
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P2; clone run, probably with the afternoon's sentence split): EN→RO (NLLB) still loses
  meaning.** 19:08:00 the recogniser heard "**do not** be renewed" (Eph 4:23, *to be renewed*) → «**să nu fiți
  reînnoiți** în trupul vostru» (reversed Scripture, and «în trupul vostru» invented); 19:13:40 "do not be foolish" →
  «**Nu fiți proști!**» (crude, in a verse; «nechibzuiți»); 19:13:26 "arise from the dead" → «**învierea** din morți»;
  19:11:21 "[allow God to] take control of our lives" → «**să ne controlam** viețile» (we control); 19:09:02 "if we are
  called" → «**pentru că** noi suntem chemați»; 19:09:04 "we are to be changed" → «**Vom fi** schimbați»; 19:10:51
  "Didn't say" → «**N-am spus**»; 19:09:14 "fully not Jesus" → «nu este cu totul Isus»; 19:09:33 "by the book" → «de
  carte»; 19:05:55 "fall" (autumn) → «și să cadă»; 19:10:10 "the way I used to live" → «modul în care am folosit pentru
  a trăi»; 19:08:45 no diacritics («se intampla… traiesc in ea»). Supports benching Gemma for EN→RO again on Scripture
  and sermon English. Effort: medium (bench).
- **Plan (2026-11-09, not built):** re-run the EN→RO bench of stream E (`logs/bench/en_ro_2026-10-24.jsonl`) with the evening's English lines added (19:05-19:13 from the log, transcripts as source, since that part has no recording) and the Friday clips: Gemma vs NLLB, scored by bad/good regexes per line (negation kept, «nechibzuiți», diacritics, no invented words) plus time per line. Then three options: keep NLLB; switch Best to Gemma for EN→RO if it wins by ≥ 3 lines and stays under ~1.5 s p90; or keep NLLB and route only verse-like English (Scripture caught by the verse matcher, else imperatives with «do not») to Gemma. Also add a negation guard for EN→RO (idea 5 checks RO→EN only). Effort: medium (half a day bench, half a day change).
- **Not built 2026-11-10 (branch `live-voice`), and why:** this plan is a bench and a decision, not a change that can be built from it. Its first step needs the evening's English lines (19:05-19:13) from `logs/services/2026-11-08_173244.jsonl`, which is not on this Mac, and bad/good patterns per line written by someone who heard them; the choice between its three options depends on that bench's numbers. The branch does change the ground under it: with the AI engine on (Claude Haiku 5.5), English → Romanian goes to Haiku in both profiles, so the Gemma-or-NLLB question is only about Local. The EN→RO negation guard it also asks for is still open.
- **More evidence (2026-11-15 evening, log `2026-11-15_175815`, EN→RO, P1): church register lost in an English sermon, ~20 times.** "kingdom" → «regat / regatului» ×6 (19:23:18, 19:41:43, 19:44:12, 19:44:52, 19:54:25, 20:04:04) while 19:43:18 / 19:44:45 / 20:04:18 gave «împărăției»; "saved" → «salvați» (19:28:40, 19:28:47); "wilderness" (Israel's) → «**sălbăticie**» ×2 (19:34:50, 19:35:14); "dear Father" → «dragă **părinte**» (19:23:15); "I have **faith** more than I need" → «mai multă **încredere**» (19:36:15; the 10-31 "faith" slip again); "Holy Spirit" → «**Sfântă Sfântă**» (20:05:51), «Spiritul Sfânt» (19:54:48); "this service" → «acest **serviciu**» (20:01:10); "engage the Holy Spirit" → «îl **angajez**» / «să-l angajăm» (19:53:45, 19:54:43), "engaged with you" → «**logodiți**» (20:05:00); "I receive it" → «**Recepționez**» (20:02:30); "obedience is better than sacrifice" → «sacrificiul» (19:39:44, «jertfa»). **The sermon's key contrast lost:** 19:25:24 "good mentality. great mentality." → «Mentalitate bună. Mentalitate **bună**.»; 19:36:06 "Great is just enough. **Godly** is more." → «Mare este doar suficient. E mai mult de-atât.» ("Godly" dropped). A man's "I" feminine: 19:54:11 «total **dependentă**», 20:01:50 «când voi fi **mântuită**» (and the tense: "when I become saved" = când am fost mântuit). **Change:** EN→RO glossary applied after NLLB (kingdom (of God / heaven) = împărăție, saved = mântuit, wilderness = pustie, Father (to God) = Tată, faith = credință, Holy Spirit = Duhul Sfânt, service (church) = slujbă, engage (God) = a se apropia de / a implica, sacrifice = jertfă, godly = evlavios, great ≠ good: măreț); masculine first-person adjectives by default.
- **More evidence (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, EN→RO, P1): an English prayer: «and mock them», and God addressed in the plural.** 17:12:41 "we ask that you would bless them and **reproach**" (the English recogniser; likely *repay* or *protect*) → «să-i binecuvântezi și **să-i batjocorești**» (and mock them); in the same prayer God is «Te / Tu» in some pieces and plural-formal «vă» in others: 17:12:54 «**Vă rugăm să binecuvântați** toți oaspeții», 17:12:26 «**vă rugăm** din nou să-i **binecuvântați**», 17:13:26 «**Vă mulțumim** … darurile pe care ni le **dați**», 17:13:30 «… ziua pe care **ați făcut-o** … sub supravegherea și privirea **voastră**»; vocative "Lord God" → «**Domnul** Dumnezeu» (17:12:41, should be «Doamne Dumnezeule»). **Change:** NLLB post-edit in a prayer (the piece or the one before addresses God: Lord, God, Father, Jesus): 2nd-person plural to singular (vă rugăm → te rugăm, vă mulțumim → îți mulțumim, binecuvântați → binecuvântezi, dați → dai, ați făcut → ai făcut, voastră → Ta); "Lord God" vocative → «Doamne Dumnezeule»; a strong word in the Romanian with no counterpart in the English (batjocor-, blestem-, urăș-) → retranslate or drop the clause (like the swear filter, idea 30). Effort: small.
- **More evidence (2026-11-29 morning, log `2026-11-29_081948`, English sermon 10:48-11:18 by NLLB, P1):** 11:14:08 "Christ's blood proclaims mercy" → «Sângele **Crăciunului**»; «Cristos» ~10× (house style Hristos); "Hebrews" → «ebraică» (11:01:01), «scrisorile evreilor» (11:00:51); broken Romanian for "used to" / "still keep" (11:04:54 «încă păstra mea face aceleași lucruri am fost de a face», 11:08:12 «modul în care am folosit pentru a fi»); "they've called me crazy" → «nebună» for a man (11:03:25); 11:17:58 "and only twenty-eight years of age he left behind his wife" → «numai cei 28 de ani pe care i-a lăsat în urmă soția»; 11:18:12 invented «împreună cu toți cei din casa ei»; "next slide, please" captioned 4× (11:00:20, 11:08:26, 11:14:34); 11:12:10 "we hold them loosely" → «Îi ținem liberi»; 10:58:11 a stumble "depth death" → «profunzimea teologică **a morții**». **Change:** an EN→RO glossary pass after NLLB (Christ / Christ's = Hristos / lui Hristos, never Crăciun; Cristos → Hristos; Hebrews (book) = Evrei / Epistola către Evrei; "used to" → obișnuiam să); drop stage directions to the media team ("(go to the) next slide (please)"); drop an English word repeated with a near-homophone ("depth death"). Effort: small.
- **More evidence (2026-11-29 evening, log `2026-11-29_180221`, Quality, P2, EN→RO, an English sermon 18:55-19:15 mostly fine): calques on the Romanian screen.** 19:03:03 "unanswered prayers" → «rugăciuni **neînsărcinate**»; 18:56:32 / 19:06:23 / 19:12:22 "take for granted" → «să le luăm **de bună**», «o ia **de bun**», «să nu luăm **drept cert**»; 18:56:42 "when our health begins to fail us" → «sănătatea începe **să ne afecteze**»; 18:59:42 "there's no way that they're alive" → «nu există **nici un fel** că acestea sunt în viață»; 18:57:41 "I would not be here before you all" (heard "before you walk all") → «înainte **să mergeți** cu toții»; 18:58:32 "hydroplaned" → «m-am aruncat»; 19:07:08 «minunatului **milostivire** care ne-a fost **arătat**». **Change:** EN→RO rows after NLLB: take for granted = a considera de la sine înțeles; unanswered prayers = rugăciuni fără răspuns; (health) fail us = ne lasă; there's no way = e imposibil ca. Effort: tiny.
- **Done 2026-12-01 (2026-11-29 evening):** `en_ro_glossary`: "take for granted" → «a considera de la sine înțeles» (luăm / ia → considerăm / consideră, de bun / drept cert → de la sine înțeles), "unanswered prayers" → «rugăciuni fără răspuns», "fail us" → «să ne lase» / «ne lasă». "there's no way" not done. Bench (clips): 6 + 1? of 8 right (base 2 + 1?).
- **More evidence (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P2): EN→RO register and grammar.** 09:10:04 "Pray for them" (to the church) → «**Roagă-te** pentru ei» (rugați-vă); 09:10:11 "a God that is a living **host**" (heard for hope) → «o **armată** vie»; communion prayer 11:35-11:36 (paused): «Uneste-ne in unitatea Ta, Duh Sfant» (no diacritics), «corpul tău era rupt» (trupul Tău a fost frânt), «să-i iubim pe vecinii noștri» (pe aproapele), «Și **vă** cerem» to God, «acestui pâine», «Legă-ne». **Change:** EN→RO rows body (of Christ) = trup, broken (body / bread) = frânt, love our neighbo(u)r(s) = să-l iubim pe aproapele, "pray for" addressed to the church = rugați-vă; a caption with no Romanian diacritics where words need them → retry / restore; "living host" next to hope → hope. Effort: small.
- **Seen again after done (2026-12-06 evening, log `2026-12-06_175742`, Quality, English sermon 18:24-18:52 by NLLB, P1): the Holy Spirit and church words, ~20.** "the Spirit" / "this spirit" / "the spirit's strength" → «spiritul» ~12× (18:31:02 «În viața noastră, **spiritul** face același lucru», 18:29:14 «neglijăm acest **spirit**», 18:33:19 «de **spirit**», 18:37:48 «prin intermediul **spiritului** lui Dumnezeu», 18:38:32 «**Spiritul** lui Dumnezeu plutind», 18:38:57, 18:40:18, 18:51:44 «să-ți folosesc **spiritul**»); 18:39:01 "The Holy Spirit is the one that keeps you going" → «**Spiritul Sfânt** este cel care te ține în mișcare» (the row Holy Spirit = Duhul Sfânt exists, this form slipped through); the Spirit made feminine («Este **cea** care i-a dat putere» 18:28:49, «**Ea** l-a ajutat» 18:37:52, «Nu **o** folosim» 18:29:18); "the advocate", "this advocate, this counselor" → «**Avocatul**», «acest **avocat**, acest **consilier**» (18:28:49, 18:52:06); "your character" → «**personajul** tău» (18:34:14; also 11-08 evening 20:36:12); "worship him" → «Îl **venerăm**» (18:34:56); "denied Jesus" → «l-a **negat** pe Isus» (18:48:29); "set apart" → «să fie **separați**», «să-l facă **separat**» (18:33:36, 18:36:36); "ask the Lord" → «să-l **întrebăm** pe Domnul» (18:35:45); "bold speech" → «o **vorbărie** curajoasă» (18:36:10); "Pentecost" → «Rusaliei» (18:36:20). **Change:** EN→RO rows after NLLB: the Spirit / His Spirit / the Spirit of God / the spirit (when the piece or the one before names God, the Lord or the Holy Spirit) → Duhul (lui Dumnezeu); «Spiritul Sfânt» → «Duhul Sfânt» always; the Spirit masculine (El / Cel care); advocate / counselor / comforter / helper (of the Spirit) → Mijlocitorul / Sfătuitorul / Mângâietorul; character → caracter; worship (God) → a se închina; deny (Jesus) → a se lepăda de; set apart → pus deoparte; ask the Lord (to / for) → a-I cere Domnului; Pentecost → Cincizecime (house choice). Effort: small.
- **More evidence (2026-12-06 evening, same log, P2): calques and small slips, ~12.** "you and I" → «**noi doi**» 4× (18:34:21, 18:42:03, 18:42:13, 18:47:39); "shed our / his past" → «să ne **dăm viața** trecutului» (18:43:24), «își **pierde** trecutul» (18:47:28), «Dumnezeu **îi pierde** trecutul» (18:48:08); "everything that he went through" → «tot ceea ce a trecut **prin**.» (18:28:42); "I leave it up to you" (to God) → «**Te las pe tine**» (18:47:35); "that works for us" → «care **funcționează** pentru noi» (18:29:06); "car wash" → «**spălătorie**» (18:39:11); "and you say I'm sorry" → «și **îmi ceri** scuze» (18:46:38); a man's "You were very inspirational" → «**inspirativă**» (18:39:45); no diacritics «o singura trecere de pagina este 400 de ani de tacere» (18:41:43), «si este» (18:24:39). Bible names: idea 41. **Change:** rows you and I → noi (tu și eu when contrasted); shed (one's) past → a lăsa trecutul în urmă; went through → prin care a trecut; leave it up to you (to God) → las totul în mâna Ta; works for us (God, the Spirit) → lucrează pentru noi; car wash → spălătorie auto; restore diacritics on a caption with none (the morning's entry). Effort: small.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) `src/live/en_ro.py`, around NLLB: the Spirit = Duhul (God context in this or the two pieces before, or the Holy Spirit named in the last 5 minutes; "spirit of fear / wisdom", "evil spirit" stay), He not she, advocate / counselor / comforter, character, worship, deny, set apart, ask the Lord, Pentecost; you and I, shed the past, went through, leave it up to you, works for us, car wash, a word list of diacritics. 2 + 1? → 27 of 27; translation time, English sermon, median / p90: 0.51 / 0.83 → 0.53 / 0.85 s; recognition 0.25 / 0.29 s both.
- **Seen again after done (2026-12-13 evening, log `2026-12-13_181558`, Quality, an English devotional on Mt 6:25-34 by NLLB, P1): Scripture words and church terms in plain-language Romanian, a person changed, a sentence dropped, ~9.** Shown: 18:26:19 "seeking the kingdom of God" → «am căutat **regatul** lui Dumnezeu» (18:23:24 «Împărăția»); 18:26:22 / 18:28:32 "his righteousness" → «**dreptatea** … lui» (Mt 6:33: neprihănirea); 18:27:48 "his faithfulness to us" → «**fidelitatea** sa» (credincioșia); 18:23:53 "in our youth" (the church's young people) → «în **tinerețea** noastră» (tinerii noștri); 18:27:09 "and to follow on his path" → «și **să-i urmeze** calea» (să-i urmăm); 18:28:02 "to him the worries that we may have" → «**Să-i spunem** ce ne îngrijorează» (surrender lost); 18:26:53 "to be obedient to God today" → «…ascultători lui Dumnezeu.» ("today" dropped). Paused (the reading): 18:22:35 "…feeds them are you not of more value than they?" → «Totuși, Tatăl vostru ceresc le hrănește.» (the question dropped, idea 32); 18:22:44 "add one cubit to his stature" → «o **bucată** la **starea** lui»; 18:22:52 "neither toil nor spin" → «nici nu **spină**»; 18:22:59 / 18:23:04 Mt 6:30 doubled and garbled «…nu-i așa? El cu mult mai mult pe voi». **Change:** EN→RO glossary rows: kingdom of God = Împărăția lui Dumnezeu, (his) righteousness = neprihănirea (Lui), (God's) faithfulness = credincioșia, our youth (church) = tinerii noștri; Mt 6:25-34 matched by its words like the RO→EN verses (Cornilescu); the person of a "to + verb" after "let us" kept (să-i urmăm). **Effort:** small.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `translate.church_words_ro` after NLLB: kingdom of God / His kingdom (God named) = Împărăția (Ta / Sa), righteousness = neprihănirea, faithfulness = credincioșia, His / Lui with God named, "our youth" with church / families → «printre tinerii noștri», "and to follow…" after "let us" → «să-i urmăm» (first person plural); `split_sentences` splits a question run on after a statement ("…feeds them are you not of more value…?", idea 32); the reading itself in Cornilescu (idea 3). 0 → 9 of 9 (with idea 32's dropped question); "The king lost his kingdom" stays «regatul» (tests). "to him the worries" (surrender) and "today" dropped not done.
- **Seen again after done (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, English sermon by NLLB, P2): meaning slips and calques, ~13.** 19:26:14 "They **only** worked on the solution after the oxygen tank exploded" → «Au lucrat la soluție după ce a explodat rezervorul de oxigen.» ("only" dropped: the sermon's contrast with God, who knew before, is lost); 19:24:45 "to us a child will be born" → «**ne va naște** un copil» (Is 9:6: «un Copil ni s-a născut»); 19:25:36 "you thought God was opening" → «credeai că Dumnezeu **te deschide**»; 19:26:29 "He creates us to commune with us" → «să **comunicăm** cu noi» (să aibă părtășie cu noi); 19:32:11 "as we fall short" → «pe măsură ce **scăpăm**»; 19:31:21 "a leather skin" → «o **piele de piele**» (haine de piele); 19:46:20 "anything that tries to drown out that news" → «care încearcă să ne ascundă de **știri**»; 19:38:53 "She asked" → «Ea **m-a** întrebat»; 19:41:24 "And caused for everyone to be registered" → «Și **am făcut**»; 19:39:02 "The exact amount" → «**Cantitatea** exactă» (suma); 19:42:52 "The timing of it all" → «**Timingul** tuturor»; 19:44:20 Is 9:6 "Wonderful. Counselor" → «**E minunat. Consilier.**» (Minunat, Sfătuitor; also 18:18:55 «minunat, consilier»); 19:22:36 "God does not give up on us. God does not abandon us." → «Dumnezeu nu ne abandonează.» twice. **Change:** en_ro rows: fall short = a nu ajunge la (ținta) / a greși; commune with = a avea părtășie cu; to us a child is born = ni s-a născut un Copil; Wonderful, Counselor = Minunat, Sfătuitor; exact amount = suma exactă; timing = momentul; give up on (us) = a renunța la (noi); leather / skins = haine de piele; drown out = a acoperi; and the number / negation guard (idea 5) extended to "only / just" ↔ «doar / numai» (retry when the English has it and the Romanian does not). Effort: small.
- **Seen again after done (2026-12-25 evening, log `2026-12-24_164540`, and 2026-12-27 morning, log `2026-12-27_092519`, Quality, English sermons by NLLB, P1): meaning reversed or invented, 7×, and sentences dropped, 4×.** 17:53:18 "The ultimate purpose of the Christian life is **to not have God participate in our story**" (but for us to participate in His) → «este să **nu avem parte de Dumnezeu** în povestea noastră» (to have no share of God); 17:58:39 "he called his name." | "Jesus." → «i-a dat numele de **Iosif**.» | «**Doamne!**» (the child named Joseph); 12-27 10:38:12 "Jesus." → «**Doamne!**» again; 17:48:10 "…when things are going well in our lives" → «**în orice moment** al vieții» (the sermon's contrast lost); 17:59:44 "people were still pursuing him" → «încă îl **urmau**» (were following him; îl urmăreau); 12-27 10:43:42 "it is impossible if you have the Holy Spirit in you to not give" → «**nu puteți opri darul de la Dumnezeu**»; 17:43:22 "Mary, had plans." → «Mary, **am avut** planuri» (I had). Dropped (idea 32): 17:45:56 "now why did he do this?", 17:53:42 "convenience", 17:53:59 "I have a purpose for you", 17:57:40 "not to do those things again" (the guard flagged this one, `kept: first`). **Change:** a one-word "Jesus." / "Jesus Christ." is never «Doamne!» (with idea 42's vocative row); hold an English piece ending on "called his name" / "call him"; a name in the Romanian that the English piece does not have (Iosif) → retry (idea 39 for EN→RO); "to not + verb" → "not to + verb" before NLLB; and on a guard flag in EN→RO, translate again with Gemma instead of keeping NLLB's first answer. Bench these lines with Gemma against NLLB (the open 11-09 plan). Effort: small (rows, holds), medium (Gemma bench).
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) "Jesus." alone is «Isus.»; a piece ending in "called his name" waits for the name; a Bible person the English does not have is translated again; "to not + verb" → "not to + verb". Gemma for flagged lines is built, off (`live.guard_llm_en_ro`). Bench, the 405 English lines of 12-25 and 12-27 with today's code, Gemma beside NLLB: of 8 marked lines still in play Gemma has 6 right («când lucrurile merg bine», «îl urmăreau încă», «Maria avea planuri»), NLLB 4 wrong or cut short; "he called his name" is awkward in both and "to not have God participate" is right only in NLLB. In 60 lines drawn at random ~13 of Gemma's have broken grammar or invented words («voia Taie», «connaștea», «vom ne concentra», «fructele Spiritului»), ~6 of NLLB's a wrong meaning. Time a line, alone on the Mac, median / p90: NLLB 0.67 / 1.11 s, Gemma 0.77 / 1.31 s. NLLB stays; Gemma for flagged lines only is the user's decision.

## 14. Romanian names from the English recogniser: map back to Romanian spelling — `done` — stream D: English recogniser spellings mapped back to today's names

- **Evidence (11:47, English obituary):** the English recogniser spells Romanian names by
  sound and EN→RO keeps them: "Ragosh / Dragosh Puha" (Dragoș Puha), "Souchava / Suchava"
  (Suceava), "Vicovisus / Vigo Vogisus" (Vicovu de Sus), "Pua" (Puha).
- **(12:52, a mixed-language speaker):** Dragoș Puha → "Draguish Purha", "Dragosh Puha",
  "Dragoskuha" in three consecutive lines; Coban → "Kuban".
- **Change:** feed today's names (terms) to the English recogniser as keywords (already done
  for Whistle; check Parakeet, which is the current English recogniser), and add a fuzzy
  match from the English transcript to the terms list before translating (Dragosh → Dragoș).
  Add common places (Suceava, Vicovu de Sus, Botoșani…) to the spellings list.
- **Effort:** small.

## 15. Lists of names are dropped as "untranslated" — `done` — stream B

- **Evidence (11:47-11:48, the obituary's lists of siblings and children):** "Despra, Carmen,
  Dan, David, Silvia, Dir." and "Isaac, Emily, Michelle, Michael," were not shown
  (`mt_echo`): the output equals the input, which is right for names, so the echo filter
  threw them away. Those lists are what the family wants read out.
- **Again in Romanian (11:53):** "Despina, Carmen, Dan, David, Cecilia." and "Teodor,
  Daniela, Daniel, Claudiu." dropped the same way.
- **Change:** in `is_echo` handling, pass a phrase through when it is mostly capitalised
  words / names (or in the terms list) instead of dropping it.
- **Effort:** tiny.

## 16. Words repeated across chunk boundaries (English) — `done` — stream C

- **Evidence (11:47-11:49, English reader):** the end of one chunk comes back at the start of
  the next: "…May nineteenth, nineteen sixty-three." | "19, 1963, in Vicovisus…" | "Vigo
  Vogisus, Suchava…"; "In two thousand twelve" | "2012 they began…"; "…gave him praise" |
  "business." | "for the success of their business." The captions then say the same thing
  twice (once in words, once in digits).
- **Cause:** the English recogniser re-reads the previous seconds of audio as context
  (`context_s` 6 s) and the overlap is not always trimmed, especially for numbers written
  two ways.
- **Change:** before translating, drop a leading span that repeats the end of the previous
  chunk (compare normalised words, numbers as digits).
- **Effort:** small.
- **Miss (2026-11-01 09:41:55 / 09:42:00):** "…one of many **colours**." | "**colors**, surely a
  luxury" → «…una de multe culori.» | «**culori**, cu siguranta un lux»: the repeat check
  missed it because the recogniser spelled the word two ways (British/US). Normalise
  colour/color, favour/favor… before comparing. Same piece: «cu siguranta» lost its «ț»
  (NLLB writes some words without diacritics: a small fix-up list).

## 17. Don't caption garbled recognition: a confidence gate — `done` — stream B: `src/live/gate.py` (lexicon share, letter scraps, transcript disagreement) · 2026-11-09: Romanian scraps of 1-2 words dropped · 2026-12-01 (11-29 evening) per-clause drop `not done`: the rule (a clause with 2+ tokens in no word list) catches none of the 9 marked garbles (real words: «au renunțat a garanta») and would cut 15 of 882 clean pieces of 11-29 (announcements with English names)

- **Evidence (2026-10-24 11:59, the end of the obituary):** probably an English sentence (or
  a mixed one) recognised as Romanian gibberish, "Meid când ține tu blăstă pha familiei.",
  was translated as "**But when you carry the curse of the family.**" At a funeral. Also
  "revedere, empatia eternă" (recognised for "în patria eternă", the eternal homeland) →
  "eternal **empathy**"; "Bala" (a surname) → "Paul".
- **One-word scraps (all day):** "Adă." → "Add." (12:32), "Bala." → "Paul.", "F." → "Friends,",
  "A." → "A.", "îndată." → "immediately.": a single short word on its own is rarely worth a
  caption; hold it for the next phrase (the hold already exists for < 4 words but times out
  after 1.2 s) or drop it when nothing follows.
- **(12:46, mixed-language speaker):** Romanian said in English mode came out as "Neze was graved
  and celeste. Ashafus Dragosh." / "I show for Dragoș. Unnom Groudon Celeste." and was
  "translated" into equal nonsense; "mi-as fi tonic, T, GS, M." → "my son tonic, T, GS, M.".
  Strings of non-words and single letters are an easy signal.
- **Worst case today (12:49):** English ("He renounced. Certain deals came on his desk…") heard
  by the Romanian recogniser during a language switch became "I., domnule, bă, Ikva pe mii." /
  "Gay va polua. vis nou, băi, gay va polare, my.s Ts Millions." and was captioned "**He will
  pollute it. new vision, brothers, the gay will polarize, my.s Millions.**" Offensive
  nonsense in a eulogy. Signals that were all there: single letters, "my.s", mixed-language
  tokens, words not in a Romanian lexicon, and the multilingual transcript being clean English
  (it was dropped as empty at the same moment). This is the strongest case for this idea.
- **(12:54):** "a mănăstirii Dragoș, puha" (garbled) → "to the **monastery** of Dragoș" (an
  evangelical funeral); "Zichaichia Peromanesticamay" ("zic-o și pe românește", let me say it in
  Romanian too, heard by the English recogniser) shown as is.
- **(12:56, worse):** "Slavă lui Dumnezeu" said in Romanian while in English mode, heard as
  "slava ludum nezukum tum", was translated EN→RO as "**Slava jocurilor de hazard**" (glory to
  gambling); "nezurkamai sum tsoom" → "**Nu mă interesează**" (I don't care), invented. The
  translator should never be asked to translate non-words; a lexicon check (share of tokens
  that are real English/Romanian words) would have stopped both.
- **Change:** drop or hold a phrase when the recognition looks unreliable: low decoder score
  (the CTC beam has one), many non-words, or the Romanian and multilingual transcripts of the
  same audio disagree completely. A missing caption is better than a wrong one, especially
  with words like curse/death/hell appearing out of nowhere.
- **Effort:** medium (expose the decoder score from the engine; tune on these two services).
- **Miss, EN side (2026-11-01 11:31:47, shown, marked):** in the middle of a Romanian prayer one
  piece came out as English garbage «Parat to take up a poral toe. Second.» and was captioned
  in Romanian, "Pregătiți-vă să luați un deget poral." (prepare to take a poral finger). The
  next piece (11:31:48) was Romanian again. The gate let it through: most words are real
  English. Add: a lone English piece between Romanian ones, with a non-word («poral») or
  under ~8 words, is dropped (idea 12's language-switch rule already wants 3 phrases).
- **More evidence (2026-10-31 sound checks, logs `2026-10-31_154925` / `_171344`, P1):** English
  speech heard by the Romanian recogniser while the app was still in RO→EN, captioned as
  invented English: 17:26:10 «urs, simplu, bv.» → "your, simple, well."; 17:26:13 «Usate,
  blueving Usate, sate, simple, blueving, doar există.» → "Use, believe, use, believe, simple,
  believe, it just exists."; 15:49:31 «Veți că Hed Start le dați wy.» → "You will see that He
  **starts giving you**." All three have 2+ tokens that are in neither lexicon (bv, Usate,
  blueving, Hed, wy). The other way, 17:24:22 «Ce este credința?» was taken as English and
  shown untranslated. **Change:** the gate drops a piece with ≥2 non-lexicon tokens when it
  has under ~8 words, whatever the share.
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P2): 7 garbage captions shown.**
  English sermon, the Romanian aside heard as English-ish names: 10:29:26 «Hens, Fages, Brad, Aurelio
  Ghems, Twi Streets…» → «Găinile, Fages, Brad…»; 10:42:36 «Gaz, Grace Mercy, Many Times, World.»;
  10:52:07 «Nexthe, din World, Ine Bichon de So Gain.». Romanian blessing: 10:58:02 «m-a G, Manor» →
  "I am Manor"; 10:58:15 «Oh Singham. Mega Gy, Menor, Okingham, și Dumnezeu să binecuvinteze…» (the
  clean second half let the first through: gate per clause). Song tails: 10:19:18 «învintez acest
  copil» → "I am **winning** this child"; 10:27:07 «Media de post, pictură» → "Post media, painting.".
  Change: a clause with ≥ 2 capitalised tokens that are in neither lexicon nor today's names is
  dropped, even when the rest of the piece is clean.
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P3): fragments shown.** 19:53:07 «Appius în creiere» → "**Appius in the mind**"; 19:58:52
  «rom.» → "rom."; 20:06:04 «să-l.» → "**call out.**" (invented from two letters); 19:52:21-25 «n-amar 4 / nambăr»
  (English *number 4*) → "not 4. / number"; 19:58:55 «rostim cuvinte de tine, nu se alege, ci din nimic…» → a garbled
  sentence. **Change:** drop a piece of ≤ 2 tokens that is not a sentence on its own (no verb, ends in «-l.» or is a
  letter scrap), and gate per clause (morning note). Effort: small.
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** Romanian scraps dropped before translation (logged `scrap`): ≤ 2 words that are all function words, or a single word of ≤ 3 letters not on a short list (da, nu, amin…); questions, exclamations and numbers kept. **Bench:** evening still wrong 12 → 11 («să-l.» → "call out." gone; «Appius în creiere» has 3 words, still shown); 448 → 447 shown; luigi-mitoi unchanged (chrF++ 62.62, BLEU 35.36, 431 shown); Gemma 0.64/1.04 s, recogniser 0.23/0.26 s.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P2), with idea 20: echoes and scraps shown, ~12.** Scraps: 10:42:32 «col.» → "col.", 10:52:59 «Lorenbl.» → "Lorenbl.", 11:05:16 «La primul botez de la Ag.» → "of the Ag.", 12:10:38 «orașase.» (ora șase) → "**cities.**", 11:56:24 «9, Matter what» → "9, Whatever happens", 11:58:33 «Gua». Echoes (idea 20) below.
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P1): garbage and a ghost line shown, ~7.** During the English sermon the Romanian recogniser's text was captioned as Romanian→English: 19:31:08 «e flexibil, The Weston, The Cs Frov.» → "flexible, the Weston, the Cs Frov."; 19:31:20 «Ben.» → "Ben."; 19:57:54 «baută borș, A.» ("abortion") → "**drink borscht**, A."; 20:08:13 «School, Teacher, un profesor răuei S.» → "School, teacher, a professor of S." (idea 12: Romanian-mode pieces in the middle of English ones). EN side: 19:48:13 "A vidersin." → «Un vidersin.» (a non-word copied). RO side: 18:48:07 «**venuitoare**. m-am gândit că este oțelul» → "**the strongest**. I thought…" (a non-word replaced by a guess). **Ghost duplicate (idea 10's fallback):** 18:24:50 / 18:24:51 «va avea un mesaj biblic și apoi ne va chema și la o rugăciune în comun.» shown twice (the second piece had ~0.03 s of audio, an empty Romanian transcript and the multilingual fallback returned the previous piece's text). **Change:** a lone Romanian piece between English ones with ≥ 2 tokens in neither lexicon («Weston», «Frov», «borș» next to «baută») is dropped; a fallback text on < 0.3 s of audio or equal to the previous source is rejected; a non-word in the source is passed as unknown, never guessed.
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): garbled pieces shown as English sentences, ~8, most in the guest sermon (19:24-19:54).** 19:36:27 «S-a uitat Paula R 52» → "**Paula R. 52**, I say yes, one day"; 19:51:27 «să-l trădezi într-un hall renunț» → "to betray him in a **hall of renunciation**"; 19:34:53 «dar au renunțat a garanta» → "but they gave up **guaranteeing**"; 19:49:54 «s-a uitat unde Ți la fel» → "looked where **You** were just the same"; 19:48:59 «l-am luat cu Isus, 3 ani» → "**I took him with Jesus**"; 19:33:35 «ma fost la fratele lui, acolo într-un copac» → "**I went to his brother's**, there in a tree"; 18:15:56 «bun, venită împărtășire a Bisericii Philadelphia» (bun venit la părtășia…) → "**please share** the Philadelphia church"; 19:48:04 «deodată de vecine» → "suddenly, **and even your neighbors**". **Change:** the per-clause rule of the 11-08 entry (a clause with ≥ 2 tokens in neither lexicon nor today's names is dropped, the clean rest kept); an unknown capitalised token (Paula R, Realul, Francisurori) with no cue (fratele / sora) is not a name. Effort: small.
- **Not done 2026-12-01 (2026-11-29 evening):** the per-clause rule was built and measured before wiring it in: counting tokens in no word list, the 9 marked garbles have 0-1 each (they are real words) while 15 of 882 clean pieces of 11-29 would lose a clause («Collection Center», «Church Center App», «Sore Martafoiu»). Left out. The garbles of the replay: 4 of 9 still shown (Paula R, hall renunț, unde Ți, l-am luat cu Isus).
- **More evidence (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P1): a prayer garbled by the English recogniser went to the Romanian screen as nonsense.** 09:48:59-09:50:00, the youth leader's closing prayer (likely with music under it), 12 pieces taken as English and translated EN→RO: «If we don't serve **a dog** that is really cares to eat us off the sea off» → «Dacă nu servim **un câine** care chiar vrea să ne mănânce de pe mare» ("a God"); «we serve **a dad** who's able to heal»; «special occasions between you and **your uncle Rakala**» → «unchiul tău Rakala»; «**Ola Carla.** Not that it be just for the holidays…»; «it can run the can't number the story for it to still be main to increase the soldiers» → «Poate rula nu poate număra povestea…»; «So the glory to come on by the Sunday newity, she's over called.» All shown. Also Romanian scraps shown: 10:55:50-10:56:00 «de Ulbie Small Bell» / «food de Department in Brilay» / «un Bakl în holul betre» (English names in the announcement) → "by Ulbie Small Bell", "food Department in Brilay"; 11:03:24 «Eho de hală, de zf.Amen, Gable». **Change:** the gate for pieces taken as English: drop or hold a piece whose words are < ~70 % in an English lexicon or that has no verb, and a run of ≥ 3 such pieces (the prayer above) pauses EN→RO until a clean piece; bench on 09:48-09:50 of `2026-12-20_084813.wav`. Effort: medium.

## 18. Songs: don't caption garbled lyrics — `done` — stream C: Song key; automatic detection available but off (no measurable gain on the bench) · 2026-10-25: an «odd capitalised words» gate was tried and dropped (it passed the garbled song, "Baba" is a known name, and blocked a real list of names) · 2026-12-28 checked: the rehearsal of 12-22 is held

- **Evidence (2026-10-24 12:34, a duet):** sung Romanian is recognised badly and the
  translations are nonsense or misleading: "Ale, vorbește Dumnezeu!" → "But speak, God!";
  "înduială casei tale!" → "the foundation of your house!" (probably "Rânduiește-ți casa",
  Isaiah 38:1, set your house in order); "către ță cea din vale" → "to your valley". The level
  rose to -5 dB (singers and accompaniment), near clipping at +15 dB gain.
- **(12:35-12:36):** "îi naci în voane" → "was born in swaddling clothes", "îmbete" → "**drunk**",
  "g pecete." → "seal.": invented or misleading words; only some lines ("the king turned back
  weeping", "they prolonged his life") make sense.
- **(13:15, congregational song):** the recogniser even produced **Portuguese** ("Eu cuidarei
  isso, vou virar de mim" → "I will take care of that, I am going to turn away from it") and
  "spre rai străneie" → "to a **strange** heaven". Chorus lines were fine; verses garbled.
- **Change:** detect singing/music (sustained pitch, level, the voice detector's music cases)
  and show a ♪ or nothing while it lasts; or a one-key "song" toggle for the operator that
  holds captions. Lyrics, if wanted, belong on ProPresenter's own song slides.
- **Effort:** small for the toggle; medium for detection.
- **Garbage through the gate (2026-10-25 10:14:30-10:15:30, a song about sheaves/harvest,
  song detection off):** ~12 phrases like "snopul strâns la vederea lui, da, sav pe nasul
  Barta", "tăiește spinile Zodra nasul de la Baba, vai, tenes", "cumperi ta, Zgaal" all passed
  the confidence gate (real Romanian words mixed in) and became "Sav on Barta's nose", "cut off
  Zodra's spines from Baba's nose", "buy it, Zgaal, I still need you with me". Only hidden
  from ProPresenter by luck. **Change:** turn automatic song detection on for a bench run on
  this clip; add to the gate an "unknown capitalised words" count (Barta, Zodra, Baba, Zgaal,
  Balba, Shor: not in today's names, the lexicon or the Bible names) — 2+ in one phrase or
  over consecutive phrases = garbled.
- **(10:34:27, the gulag song sung partly in Russian):** "eu zic sa te gaspoddi, mă iubi mai
  ucite", "Upavanie mai pac" (Господи, Упование) went through as Romanian. A third language
  the recognisers don't know; the same unknown-word count would catch it.
- **More evidence (2026-11-01 morning, log `2026-11-01_090734`, P1): four songs captioned as
  speech, ~75 pieces, no Song key in the log.** ProPresenter was hidden, but with
  `display.show_hidden` on, the captions page showed them. 10:14:26-10:15:26 (Romanian), 10:16:45-
  10:21:25 (English, EN→RO), 10:28:00-10:32:04 (Romanian then English), 11:15:57-11:18:01
  (communion song «Crucea»). Samples: 10:28:17 «rămân în **pește**» → "remain in **the fish**";
  10:29:31 «doar la votare. pe ochi. baie» → "only to be **voted**. on the eyes. **bath**";
  10:17:44 the English lyric heard as «hh, de sforă» → «Îți mulțumesc, Isus, pentru **situația
  asta**. - **Mulțumesc, domnule.**»; 10:19:01 → «M-a spălat **când eram alb**»; 11:17:28
  «care, tată ne-a iubit» → "who, **Dad** has loved us"; 10:14:59 «vine o zi neceru» → "a day
  when He will **demand**". The English side even shows the Romanian recogniser's scraps
  ("G.", "Wiking.", "bifor, de Khme de S.") as the source. **Change:** turn automatic song
  detection on (bench it on these four clips), or make Song part of the operator's run sheet;
  the level is a hint too (worship team speech_db ≈ -12..-8 vs speakers ≈ -20).
- **More evidence (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): three songs captioned as speech, ~60 pieces, no Song key.** 16:08:35-16:12:09 (a duet to the bride), 16:39:23-16:42:22 («Te-am iubit cum nimeni în lume»), 16:43:18-16:47:44 (a song about Ruth): 16:46:02 «Sofa și Carolahela ci din trecut ce-au zidit casa Israel» → "So and **Carolahela** from the past who built the house of Israel"; 16:47:27 «din moare te vei fi vechi, s.» → "from the **linen** you will be clothed"; 16:44:21 → "from now on like me."; 16:40:52 → "do not leave **any lady** without help". Hidden only because captions were paused all service. **Change:** as above (auto song detection benched on these clips; Song on the run sheet). Effort: medium.
- **More evidence (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P2): a third carol line by line, «Osana» as "crown / cup / wedding".** 09:35:26-09:38:43, ~25 pieces: «Osana» heard «Cosana / cana / când dosana» → "**The crown of Jesus**, the crown, **when He healed**" (09:35:40), "**the cup of Jesus**" (09:38:24, 09:38:43), "**the wedding of Jesus**" (09:37:54), "when **the king of the neighbors**" (09:37:45), "Hosanna, **the queen of kings**" (09:36:29); also 09:51-09:58 «S-a născut în Betleem» ~40 pieces («noul rege» → "the new **neighbor** is born" 09:54:26, «încolo» → "sing **over there**" 09:57:26), and 11:00:58-11:02:58 (paused). With Live Voice on these were also spoken. **Change:** as in the 12-02 replay: `max_crest_db` 17, `live.song_detect` on; bench on 09:02-09:06, 09:16-09:19, 09:35-09:39, 09:51-09:58 of `2026-12-20_084813.wav`. Effort: small.
- **Built 2026-12-23 (branch `fix/song-detection`):** songs are detected by their sound (macOS's sound classifier, `src/live/sound.py`; rule in `song.py`), no longer by level and words. Replayed on the scores of 15 recorded services (10-24 to 12-22, 13,055 pieces): 1,309 pieces held, in the song stretches (09:02-09:06, 09:17-09:19, 09:35-09:39, 09:51-09:58 and 11:00-11:03 of 12-20 among them); the old rule held 0 of 404 sung pieces in the four services with full logs. Known limits: a sung first line that is unclear is captioned (the second one starts the hold); recitation with singing under it (12-20 evening, children) lost ~3 lines; choir rehearsals switch on and off between singing and talking, as they should.
- **More evidence (2026-12-22 evening, log `2026-12-22_191908`, a choir rehearsal, Quality, clone; P2): lyrics captioned as speech, ~100 pieces, two of them offensive or against the text.** 20:46:25 "all hail, Jesus" heard "oh hell Jesus oh hell" → «Nu un alt Isus **Oh dracului Isus Oh dracului**»; 21:11:08 «căci un Mântuitor **ni** s-a dat» heard «nu s-a dat» → "for the Savior **was not given**" (also 21:04:19; paused 12-25 18:07:27); "all hail" → «toată **grindina**» (hailstones) 4× and «toate **zăpadă**» (20:47:32-20:50:34); 19:58:24 «mă închin cu mit» → "I worship with **deceit**". **Change:** the 2026-12-23 sound detection is the fix (check this log's songs are held); besides it: en_ro row "all hail" = «slavă / toți să-L slăvim»; `phrase_repair` «Mântuitor nu s-a dat» → «ni s-a dat»; «dracului» on the EN→RO swear list. Effort: tiny (rows) on top of the built detector.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) the sound detector on the recording of 12-22: 138 of 147 sung pieces held, 2 spoken ones held by mistake. "all hail" = «slavă», «Mântuitor nu s-a dat» → «ni s-a dat», «dracului» on the swear list («drac», «dracul» stay off it).

## 19. Automatic gain: level each speaker to the ideal volume — `done` — stream F: on by default (bench: 26/52 vs 21/52 at a fixed +15 dB)

- **Evidence (2026-10-24 service, speech level per phrase):** -41 dB (first speaker, gain +22,
  before the operator lowered it to +15), ~-30 dB (English obituary reader), -12/-10 dB
  (video greeting), -5 dB (the duet, near clipping). One fixed gain cannot suit them all; the
  operator had to ride the knob.
- **Change (engine, capture side):** keep a running median of the level over the last ~20 s
  of frames the voice detector marks as speech; move the gain toward a target (−20 dBFS, the
  middle of the meter's good band) by at most ~1 dB/s; freeze during silence (no noise
  pumping); a fast limiter cuts the gain at once when peaks pass −1 dBFS; stay within
  −12..+30 dB. Report the gain in the `level` events so the knob follows it; an "Auto" switch
  beside the knob (manual knob = AGC off). Log it per phrase (gain_db already is).
- **Limits:** app gain does not improve signal-to-noise (the mixer send does); the gains are
  steadier speech detection, no clipping and a steady level for the recogniser. Singing counts
  as speech (pairs with idea 18).
- **Check:** replay today's service audio, if recorded, or a rehearsal with level changes;
  compare speech_db spread and empty/garbled phrases before and after.
- **Effort:** medium (engine controller + UI switch + tests).
- **Slow to come back after a long quiet (2026-10-25 09:39, Quality; the user noticed it too):**
  after the worship group and ~10 min of near-silence, the next speaker started at gain
  **-9.8 dB** (pulled down by the singing), speech **-54 dB** in. It climbed ~3.5 dB per
  phrase: -9.8, -6.5, -3.0, -1.0, +3.1, +6.9 → speech only reached -32 dB after ~25 s (target
  -20). The first 3-4 phrases went to the recogniser 30 dB too quiet. Cause, `AutoGain` in
  `src/live/engine.py`: after the pause the 20 s window is empty, so it waits 2 s of speech,
  then moves at `rate_db_s` 1 dB per second *of speech*, the same rate up as down.
  **Change:** (a) after a pause longer than the window (or when the error is > 10 dB), jump
  most of the way at once on the first 2 s median (the limiter already catches a peak on
  the very frame); (b) or a faster rate up while the error is large (e.g. 4 dB/s above 6 dB
  error, 1 dB/s near the target); (c) don't let singing pull the gain down for the next
  speaker: freeze or ignore frames while a song is detected/keyed. Small; bench on the
  09:39 clip (mark below) and a quiet-then-loud rehearsal.
- **Seen again after done (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P1): the gain a loud song left is still there for a quiet preacher's first lines.** 11:06:33, right after the brass band: «Lăudat să fie Isus, era să pierd timingul» at -41 dB with the gain at -5.4 dB, heard «**Vlad** să fie Isus, Era să pierd timingul» → "Let **Vlad** be Jesus, let **Era** lose the timing"; the gain needed ~30 s to settle (-5.4 at 11:06:33, +2.0 at 11:06:41, +7.7 at 11:06:54, +13.2 at 11:07:02) and the lines from 11:06:39 are right. Same start at 10:10:17 (idea 12: an English testimony at -44 dB). **Change:** when music ends or speech comes after ≥ 10 s without any, start from the loudness of the new piece itself (measure its first 1-2 s, normalise that piece before recognition) instead of the running gain. Separate: «era să» + verb = "I almost …" (idioms.csv). Effort: small-medium.

## 20. Cut phrases by words, not seconds, for slow speakers — `done` — stream C: `phrase_min_words` 6 in Best, no phrase ending on a preposition · 2026-10-25: a one-word echo of the previous phrase's last word is dropped (`echo_word`) · 2026-11-15: 2-3 word echoes of the previous piece's last 5 words dropped

- **Evidence (2026-10-24 12:43, an emotional speaker with long pauses):** "dragă comunitate
  din." | "Atlanta, frați și surori…" | "aduc condoleanțe din." | "partea familiei mele…" |
  "dragă familie Puha, iubit." | "iubiți, copilași…": 3-4 word pieces ending on a preposition,
  even with 3.5 s minimum phrases, because most of those seconds are pauses. Each piece is
  translated alone ("offer my condolences from.") and the line reads chopped.
- **Change:** besides min_commit_s, require a minimum number of *words* (e.g. 6) before a
  phrase goes to the translator, and never end a phrase on a preposition/conjunction
  (din, de, la, în, cu, pe, și, că, care…) unless max_commit_s is reached; the hold for short
  fragments (hold_min_words 4, hold_s 1.2) is too short for slow speech.
- **Effort:** small (pipeline hold logic + tests); watch the delay.
- **Still happens (2026-10-25 09:09:34, Quality, after the fix):** "…pentru cele trei familii."
  then "famili." alone → its own caption "families." A one-word echo of the previous phrase's
  last word (the speaker repeating, or the recogniser re-hearing the tail) passes as a phrase.
  Drop a ≤ 1-word phrase that repeats the end of the previous one, or merge it forward.
  Again 10:55:32 (on ProPresenter): "…experiențele mele trecute." then "trecut." alone →
  "past." on its own line. And 11:16:53: "…învățătoare de școală duminicală." then
  "dominicală." → "Sunday school." alone. Three times today, always the last word echoed.
- **Miss (2026-11-01 10:44:15 / 10:44:24):** "…sub titlu mai mult decât **suferință.**" |
  "**suferința.** Când noi…" → "…more than suffering" | "**suffering.** When we think…": the
  title word echoed into the next piece with a different ending (ă/a), so `echo_word` missed
  it. Compare the echo without the final vowel / article.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P2): multi-word echoes pass `echo_word`.** 09:38:26 «madularele ei.» → "her limbs." (after "…her body and her limbs."); 10:00:07 «îmbolnăvești de inimă.» → "you will suffer from heart disease." (after "…fall ill from your heart."); 12:04:05 «a eclesia.» → "the church."; 12:05:57 «cu toate.» → "with everything."; 12:03:52 «toate» → "all". **Change:** drop a piece of ≤ 3 words whose words (without endings/diacritics) are all in the last 5 words of the previous piece.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** a piece of 2-3 words, right after the previous one, whose words (first 5 letters, no diacritics) are all in that piece's last 5 words is dropped as `echo_word`. **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 1 → 0 ("you will suffer from heart disease" twice).
- **More evidence (2026-11-22 morning, log `2026-11-22_090956`, P2): phrases not cut, first word 20-25 s 12×** (slow list in the summary: 09:21:19, 09:25:27, 10:16:21, 10:20:32, 10:24:26, 10:31:42…; first word median 12.2 s, p90 18.5 s, while mt was 1.1 / 1.8 s). Long prayer lists and verse + commentary ran 40-90 words in one phrase (10:27:36 ~90 words). **Change:** a hard cap of ~25 words cutting at the last comma or vocative («Doamne,»).

## 21. Smoother caption flow: reveal words at speaking pace — `done` — word-paced reveal + smooth roll-up (2026-10-24); the display window also lays out its own lines

- **Measured (2026-10-24 service, 932 captions):** the screen changes in jumps: an update every
  4.4 s (median; 10% under 1.6 s, 10% over 7.4 s), each adding ~45 characters at once (about a
  full line; 14% add 2+ lines in one go). Overall rate ~88 words/min, so nothing is too fast
  on average; it is the *bursts* that feel jumpy.
- **Change 1, word-paced reveal (main idea):** when a translated phrase arrives, show the first
  few words at once (no extra delay) and reveal the rest over about the time the phrase took to
  say (`audio_s`), at ~2.5-3 words/s, in 2-3 word steps. If the next phrase arrives first, speed
  up and finish. ProPresenter gets ~1-2 updates/s instead of one jump every 4 s; the eye follows
  a steady stream, like a live stenographer. Lives in `output.py` + `captions.py` (the pacer
  timer is already there).
- **Change 2, smooth roll-up on the captions display window:** when a line leaves the top,
  slide the text up over ~250 ms (CSS transform) instead of a hard jump. Only for the
  display window/page; ProPresenter shows whatever text it gets.
- **Change 3, dwell by reading time:** keep each line up at least characters/17 s (reading speed)
  rather than a fixed 2.5 s, so long lines get more time and short ones don't hold things up.
- **Related:** idea 20 (no phrases ending on "din/de/și") removes the "half sentence, pause,
  rest" pattern that also reads as jumpy.
- **Check:** replay today's log through the caption buffer with and without reveal and count
  screen changes, max characters added per change, and the delay of the last word.
- **Effort:** small-medium (reveal timer + tests); display animation small.

## 22. Gemma's notes to the reader: cut them, keep the translation — `done` — stream A

- **Evidence (2026-10-24 13:34):** "and to die is gain. Dragur says run his race." (Philippians
  1:21, in a eulogy) → "și a muri este profit. Dragul spune să-și<image|><image|>*(Note: The
  source text "Dragur says run his race" appears to be a fragment or a specific name/reference.
  If "Dragur" is a name, the translation is: …)*". The over-long filter rightly refused it, so
  the whole line, including the verse, was lost. At 12:54 a one-letter phrase "T." came back as
  two full sentences from the *context* (the previous chunks re-translated); also dropped.
- **Change:** in `MLXLLMTranslator.translate`, cut anything from "(Note", "*(Note", "Note:",
  "Translation:" onwards, then the token cleanup (idea 8), then the filters; and don't send
  1-2 character fragments to the translator at all (idea 17).
- **Effort:** tiny.

## 23. Meaning slips in Quality: a dropped word, a misread time phrase, a wrong person — `idea` · 2026-10-25: idiom rows (de două zile, după-masa, ani de zile, te rog frumos = please); the coverage check (b) not done · 2026-11-15: narrow coverage check (God named in the English, not in the source) built; the full check (b) planned · 2026-11-29 morning: 19 idiom rows (mă doare familia, la ce mi-a folosit, degeaba, veghere, rugăciune cu ascultare, cărucior cu rotile, în amândouă rândurile, nu mai zic, ne uităm, sortiți, a fi dator să, bine ar fi să, bătaie cu pumnul în piept, semeni, cum aș da-o, a nu lovi în nimeni, a se rări, rămâne în picioare, slăbănogul); bench: idiom lines 0 + 2? → 12 of 13 right (I01 «m-a durut familia» now "I care deeply about my family", the line before still "hurt me") · 2026-12-01 (11-29 evening): a prompt line for who did what tried and left out: on luigi-mitoi it changed 89 of 370 identical pieces and cost chrF++ 0.3-0.5 (bench) · 2026-12-10 (12-06 evening): 6 idiom rows, 7 + 1? of 8 lines right · 2026-12-28: idiom rows of the Christmas services

- **Evidence (2026-10-25, Quality, sermon on the ten virgins; marked in the recording):**
  - 09:09:24 "Celelalte nechibzuite ce spune Biblia, plecați că nu vă cunosc." → "The others, as
    the Bible says, depart, for I do not know you." **nechibzuite** (the foolish ones) dropped:
    the key word of the parable is lost. Translator.
  - 09:09:49 "Domnul Isus a plecat de două zile." → "the Lord Jesus has departed for two days."
    Should be "left two days ago" (the speaker's two-millennia "days"). The Romanian "de + time"
    = "since/ago" is a known trap. Translator (prompt/idiom row).
  - 09:09:52 "…cum am înviat din morți a treia zi." → "as I rose from the dead". Almost
    certainly the recogniser hearing "a înviat" as "am înviat"; the translator faithfully made it
    first person. Recogniser, but a translator rule could catch it: Jesus/God as the subject of
    the sentence + a 1st-person verb with no quote → read as 3rd person.
  - 09:50:56 "să ne rugăm ca Dumnezeu din ei să scoată. | vase de lucrare, … oameni care să
    se folosească D[umnezeu de ei]" → "that God may **take them out**." | "… people who will
    **use God**.": the cut between "scoată" and its object turned "raise up from them vessels"
    into "take them out", and the cut-off end made God the object. Segmentation + translator;
    Gemma continuing the previous piece (idea 4) didn't fix the first half, already shown.
  - 10:33:39 "dacă într-o localitate **după** cimitir, **după** vorbă, poți să înțelegi cine au
    trăit acolo" (judging **by** the cemetery, by the speech…) → "**after** the cemetery. after
    the word": "după" = by/according to, not "after", when no time is involved. Idiom row.
    Also 10:56:08 "până după masa" (until the afternoon; "după-masa" = afternoon) → "until
    after the meal". Idiom row: după-masa / după-amiaza = afternoon.
  - 10:54:28 (on ProPresenter) "nu-i mai bine ca să. vină o dată pe an sau de două ori sau de
    trei ori pe an" → "wouldn't it be better if it came once a year **or does all these things,
    twice, yes three times, with a man,** per year": words with no source at all, in a long
    (12 s) phrase. 10:54:43 "nu-i mai bine casa în bani" (likely "cu bani") → "**turn the house
    into money**". Translator inventing; a length/word-coverage check (b) would flag the first.
  - 2026-10-25 evening 19:34:26 (paused, not shown; marked) «Suntem scutiți de ispite, Suntem
    scutiți de provocări. | nu sunt ele la tot pasul» — spoken as rhetorical questions ("Are we
    spared temptation? Aren't they at every step?"), recognised with full stops: translated as
    written it says "We are exempt from temptations", the opposite of the sermon. The recogniser
    doesn't mark questions; a rule could: a «Suntem/Sunt/Nu sunt … ?» clause followed by a
    contradicting clause (nu…, ba da) → keep the question mark. Hard in general; note only.
  - 2026-10-25 evening, shown: 18:12:05 «după masa aceasta **pentru cei mai mulți**, de prima
    dată pentru unii» (this afternoon for **most**, the first time for some) → "in the afternoon
    **for many more**". 18:16:21 «Sora Pina… vă zice **bun venit**» recognised «vă zice bun
    păstor» → "the good pastor says". 18:16:49 «va intona **un imn**» recognised «unim» → "will
    play **in unison**" (Gemma made sense of a recogniser slip).
- **Idiom (2026-11-01 09:30:03, shown):** «am fost la **firul ierbii**» (we went to the
  grassroots, to ordinary people) → "we were at **the blade of grass**". Idiom row: la firul
  ierbii = at the grassroots / among ordinary people.
- **Idiom (2026-11-01 11:11:19, shown):** «Și asta vorbesc, în primul rând, **în dreptul meu**»
  (I say this first of all about myself) → "first, **in my own right**". Row: în dreptul meu =
  as for me / about myself.
- **Idiom (2026-11-01 11:06:22, shown, marked):** «nu este niciunul dintre noi care să se
  poată **bate cu cărămida în piept**» (boast of being righteous, holier-than-thou) → "who can
  **put a brick in his chest**". Row: a se bate cu cărămida în piept = to boast of one's own
  righteousness / to beat one's chest. Next piece, Rom 3:23 «sunt lipsiți de slava lui
  Dumnezeu» → "are lacking the glory of God" (verse not matched: "fall short").
- **Slip of the tongue kept, the correction lost (2026-11-01 10:58:56 / 10:59:00, shown, marked):**
  «care să trateze în mod **juratic** | **ușuratic** lucrarea aceasta» (the preacher misspoke and
  corrected himself: treat it lightly) → "who treats in a **swearing manner** | this work":
  the non-word «juratic» was guessed as «jurat» (sworn), and the correction at the start of
  the next piece was dropped as a repeat. When a piece starts with a word that sounds like the
  previous piece's last word, prefer the second. Also 10:58:35 «**neputincioși** și bolnavi»
  (1 Cor 11:30, weak and sick) → "**unrighteous** and sick": the retold verse wasn't matched.
- **Idiom cut in two (2026-11-01 10:50:32 / 10:50:35, shown):** «fără a **călca.** | **în picioare**
  pe e-ul nostru» (to trample our ego) → "without stepping on. | **on our own feet** and on
  our own pretensions": the idiom split across pieces (idea 25), and «eu-l» heard «e-ul». Row:
  a călca în picioare = to trample; don't close a piece after «a călca» (needs its object).
- **(2026-11-01 10:22:04, shown):** «activități administrative, ca să nu le numim **firești**, că
  doar noi nu mai suntem firești» (not to call them *carnal / worldly*, since we're no longer
  carnal) → "so that we don't call them by their **proper names**, for we are no longer flesh":
  the pun on «firesc» (natural ↔ of the flesh) lost; the next piece used "flesh" right. A
  glossary note: firesc/firești in a church context = carnal, worldly (1 Cor 3). Same minute:
  «**PC Kit** Festival» (the church's event, name unchecked: PRC Kids?) is a name for Names &
  words.
- **More idioms (2026-11-01 morning, log `2026-11-01_090734`, P2):** 09:22:18 «ne-am **trezit**
  cu un timp destul de îndelungat» (we found ourselves with) → "we **woke up** with";
  10:54:42 «nu este un lucru **de apucat**» (not something to grab at / take lightly) → "not
  something to be **rushed**"; 10:22:37 «care **s-au cheltuit**» (who gave themselves) → "who
  **spent money**"; 10:54:31 «datorită **nevegherii** noastre» (our lack of watchfulness) → "our
  **wandering**". Rows: a se trezi cu = to find oneself with; s-au cheltuit (people) = gave
  themselves; neveghere = lack of watchfulness.
- **Change:** (a) idioms row for "a … de N zile/ani" → "N days/years ago" / "for N days" by
  tense (perfect + de = ago); (b) a coverage check like the number/negation guard (idea 5):
  Romanian content words (adjectives/nouns) with no counterpart in the English trigger one
  re-translation; (c) an "am"/"a" before a past participle, when the subject is God/Jesus,
  fixed before translation.
- **Effort:** (a) tiny; (b) medium (needs a RO→EN word map or Gemma self-check, watch latency);
  (c) small but risky (false fixes when the speaker really speaks in the 1st person). Bench on
  the marked clips.
- **More evidence (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): Gemma writes a sentence of its own over a garbled or cut piece, ~5 times, twice about God.** 09:35:22 «tot trupul i-a [cuprins] de cancer» (cancer had spread through her whole body) → "**God stopped the cancer** in her entire body" (the next pieces say God healed her later: the caption ran ahead and invented); 10:48:15 «[să-i dea] puteri **nemaipomenite** care vin de sus» (extraordinary strength from above) → "**let us remember those** who come from above"; 12:03:17 «**dor**, Dor. D.» (longing, the sermon's point) → "**crown, crown**" (2 Tim 4:8 was just named; Gemma took the verse's word); 11:48:12 «dacă nu-i f[all] e l[ove]» (English *fall in love*) → "if it is not **the will of God**"; 09:34:26 «Domnul s-a… [arătat]. Isa, i-a zis fii pe pace» (Judg 6:23) → "**Isaiah**, he said to **the sons of peace**". The coverage check (b) would flag the first two (content words with no source); the third needs the Scripture hint not to override the source word.
- **Done (narrow part) 2026-11-15 (branch `fix/2026-11-15-morning`):** God / Lord / Jesus / Christ in the English with no word for Him in the Romanian (and no domn-/laud-/slav-/binecuv- word) is retried without context with a note, like a negation. Flags 0.1 % of this morning's phrases (exactly "God stopped the cancer" and "the will of God") and 0-0.2 % of the 11-08 logs: < 0.01 s per phrase. **The full coverage check (b), planned, not built:** an English content word with no Bible-lexicon link or cognate in the source flags 20-41 % of phrases (3+ / 4+ such words), i.e. +0.15-0.3 s per phrase in retries, over the 0.1 s budget; it needs a better word lexicon than the Bible one first. The replay didn't reproduce either invented line on main, so the bench can't show the effect; tests cover it.
- **More evidence (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): the wrong person and lost events in Best, ~7.** 16:29:07 «**mor** cei doi băieți și rămâne Naomi singură» → "**the mother of** the two sons, and Naomi is left alone" (the sons' death lost); 16:29:15 «a rămas doar Rut cu Naomi» (heard «doar cut Naomi») → "only **one daughter of Naomi** remained"; 16:05:30 «Am întrebat un tânăr» → "**A young man asked me**"; 16:25:21 «și când îl mustri» → "and when **he rebukes you**"; 16:37:29 «nu sunt chiar așa de în vârstă» (I am not) → "**they** are not really that old"; 17:07:46 «am încheiat cu toții un legământ» (we all made) → "**I** have entered into a covenant **with all of them**"; 16:38:20 the proposal «Nu vrei să te căsătorești cu mine?» → "**You don't want** to marry me," (Won't you…?). **Change:** the coverage check (b); prompt line: «Nu vrei să…?» = "Won't you…?"; «cu toții» = all of us. Effort: medium.
- **More evidence (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): Romanian idioms translated word by word, ~20** (full list in the live notes of 2026-11-29). 09:14:00 «m-a durut familia și adunarea» → "my family and the congregation **have hurt me**"; 09:13:20 «la ce mi-au folosit banii» → "**how I used** my money"; 10:00:06 «**degeaba** ne rugăm aici» (we pray in vain) → "**so** we pray here"; 09:16:26 «putere de veghere» → "power of the **shepherds**"; 09:08:34 «pecetluiește rugăciunea cu **ascultare** și cu răspuns» → "seal our prayer with **obedience**"; 09:56:34 «cărucior cu rotile» → "a **chariot** with wheels"; 09:55:48 «în amândouă rândurile» → "in both **rows**"; 10:03:16 «nu mai zic» → "I no longer say"; 10:02:03 «ne uităm, căutăm» → "we **forget**"; 09:42:43 «n-am fost sortiți» → "not **chosen**" (destined); 09:16:09 «sunt dator să spun» → "I am **indebted**"; 09:12:04 «eu de acolo m-au scos» → "**I took you** out"; 09:13:11 «pot să am zeci de milioane» → "**I can say I have** tens of millions". **Change:** the idiom rows listed in the live notes (`data/idioms.csv`): mă doare (de) familia/biserica = is on my heart; la ce (mi-)a folosit = what good was; degeaba = in vain; veghere / a veghea = watchfulness / keep watch; rugăciune cu ascultare = a prayer that is heard; cărucior cu rotile = wheelchair; în amândouă rândurile = both times; nu mai zic (de) = not to mention; ne uităm (la / în jur) = we look; sortiți = destined; a fi dator să = have a duty to. Effort: small.
- **More evidence (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): who did what reversed, ~7, twice in a Bible story.** 19:51:08 «când s-a întâlnit cu Domnul Isus, i-a pus trei întrebări: Petre, mă iubești» (Jesus asked Peter) → "**he asked Him** three questions"; 18:27:22 «Ce-i răspund Domnului?» (heard «Ce-mi răspunde Domnului») → "What does **the Lord answer me**?"; 19:32:07 Joseph's brothers «l-au și vândut» → "**you sold him**"; 19:36:27 / 19:36:45 «m-a trimis Domnul să-mi plătești chiria» (so that you pay my rent) → "the Lord sent me **to pay my** monthly rent", «l-am adus să-i plătești chiria» → "**he brought you** to pay the rent"; 19:36:48 «s-a coborât soția» (my wife, the speaker's house) → "**his** wife"; 19:42:57 Acts 9 «Cine ești tu, Doamne» (Saul asks) dropped from the caption. **Change:** the coverage check (b) does not see these (all words have a counterpart); a prompt line: a story told in the first person keeps «soția» = my wife, and «i-a pus întrebări» keeps the subject of the previous clause; with idea 4's context. Effort: small (prompt), bench on these lines.
- **Tried 2026-12-01 (2026-11-29 evening), left out:** a system-prompt line (the person from the verb ending: l-au vândut = they sold him, să-mi plătești = for you to pay my rent; a quoted question shows who asks; «soția» in a first-person story = my wife). The clips: who-did-what lines 2 + 1? → 4 of 7; but on luigi-mitoi it changed 89 of 370 identical pieces and chrF++ 65.36 → 64.88 (without it 65.04, with main's prompt 65.37). Needs a test that is not the system prompt (a per-piece note when the Romanian has «l-au», «să-mi … -ești», «soția» in a first-person story).
- **More evidence (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P2): the wrong person.** 09:34:22 «**Au** vizitat câțiva frați în vârstă» → "**We** visited"; 09:37:51 «(David) era un om cu pasiune» → "**I** was a man of passion"; 11:03:58 «pe care dumnealor nu le-a gestionat» → "that **you** have not managed"; 09:39:19 «Dumnezeu să-i binecuvinteze» (the youth) → "May God bless **you**"; 11:30:05 (paused) «Aș vrea acum să rog … pe fratele Vasile Strâmbu, pe fratele …» (ask them to come forward) → "**for** brother Vasile Strâmbu…" (as on 12-01 20:08:08). Also idioms: 11:00:20 «după două luni de zile» → "after two months **of days**"; 11:01:52 «(venea) mai pe la adunare mai așa» → "but **more** at the congregation" (rarely); 11:11:38 «fiind, mă rog, așa mai curajos» → "being, **please**, a bit braver". **Change:** rows «a ruga pe X (să)» = ask X (to), «luni / zile de zile» = for months / days, «mai așa» = not so much, «mă rog» (filler) = well / let's say; dumnealor = they. Effort: small.
- **More evidence (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1): meaning reversed or invented by the translator, ~7.** 19:33:50 «să auzim acest cuvânt… și **să stăm nepăsători**» → "and **to remain attentive**" (reversed: indifferent; 19:37:43 «De ce stăm, dragii mei nepăsători?» → "Why are we standing, **my dear heedless ones**?"); 19:19:56 «Mi-amintesc când eram în România un tânăr, **m-am căsătorit**» → "I **officiated his wedding**" (I got married); 19:26:14 «spune și **prinșilor de război** izbăvirea» (Is 61:1) → "it also says to **the princes of war**" (captives; 19:26:29 «să fiu un **prinț** de război», heard for «prins» → "let me be a prince of war"); 19:25:52 «Nevestești o slobbozenie» (= «Ne vestește o slobozenie») → "**I feel a restlessness** this evening" (invented); 19:34:10 «răscumpărați din felul nostru **deșert** de viețuire» (1 Pet 1:18) → "our **desert** way of life" (vain); 19:23:30-19:23:50 «celor nenorociți» (Is 61:1) → "**the miserable**" 4× (the afflicted, the poor); 19:42:06 «Bine cuvântată să fie în numele Domnului» → "**Be well spoken of** in the name of the Lord". **Change:** glossary / idiom rows: nepăsător(i) = indifferent, careless (never attentive); prinși(i) / prinșilor de război = captives; deșert (fel de viețuire) = vain, empty; nenorociți (Is 61) = the afflicted; «bine cuvântat(ă)» joined to «binecuvântat(ă)» before translation; «m-am căsătorit» = I got married (the speaker's person kept, as in the morning's entry). Effort: small.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) idiom rows m-am / s-a căsătorit, nepăsător, prinșilor (de război), deșert de viețuire, nenorociți, slobozenie; the row «l-am căsătorit» no longer matches «m-am căsătorit» (its bare «am căsătorit» alternative was the cause). 1 → 7 + 1? of 8; «să stăm nepăsători» still came out "stand attentive" in context.
- **More evidence (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, shown, P1): an idiom row turns the Bible's "were filled" into "tired of it"; «nouă» (us) read as nine; a boy made a girl, 4×.** 11:58:22 «mănânc și eu pentru că toți au mâncat și **s-au săturat**» → "because everyone has eaten and **is tired of it**" (row 39 of `data/idioms.csv`, «s-au săturat de» = fed up, lists bare «s-au săturat» among its forms); 11:39:43 «ne-a spune **nouă** astăzi» → "Tell us **nine** today"; 09:33:01 (paused) «un **băiețaș** de șase anișori… să se atingă de ea» → "a six-year-old **little girl**… touch **her**"; 11:47:22 «el știa ce vroia să facă» (the Lord) → "He knew what **they** wanted to do". Before the fix (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, paused): 20:26:00-04 «soția s-a suit pe scaun… s-a dus cu totul pe spate» → "**his** wife… **he** went all the way on **his** back"; 21:12:28 «o cunoaște fratele Cornel» → "**who knows** brother Cornel". **Change:** row 39: only forms with «de» / «sătul de» (never bare «s-au săturat»), and a row «au mâncat și s-au săturat» = "ate and were filled"; «nouă» after a verb of saying / giving or «ne-» = "to us" (the number guard flags "nine" there); keep the noun's gender (băiețaș = boy). **Effort:** tiny.
- **More evidence (2026-12-13 evening, log `2026-12-13_182923`, Quality, shown, P1): Bible story and sermon meaning changed by the translator, ~7.** 19:31:51 «Și Dumnezeu spune că n-au fost plăcuți lui Dumnezeu, Cel mai bun lider, Moise.» → "And God says that **Moses, the best leader, was not pleasing to God**." (it was the people, despite Moses); 19:37:00 the rich man «care ar fi dorit ca … cei cinci frați ai lui **să nu ajungă** în chinul acela» → "who would have wanted his five brothers **to end up** in that suffering" (negation lost); 19:53:32 / 19:53:42 «și a fost **biruit** și diavolul zice… dar vine Hristos și zice: **nu, să-l pun înapoi**» → "and **he was victorious**" | "but Christ comes and says: **do not put him back**, because **He** is mine" (both reversed; Christ puts the fallen one back in the chariot); 19:42:21 «nu-i **greu** lui Dumnezeu să-ți dea și un dar» heard «răvă» → "**it is not God's will** for Him to give you a gift"; 19:42:31 «[nu e planul lui Dumnezeu] să-ți dea ceva și tu să cazi, ci să poți să stai în picioare» → "God's plan is for Him to give you something **and for you to fall**"; 19:07:47 «Ne rugăm puțin» → "**Please, a little**" (we pray little); 19:01:37 «l-am văzut **lucrând**» → "I have seen him **weeping**"; 19:39:47 «cu darul acela, poate să i se facă mai mult rău decât | bine» → "**more harm than**" (half dropped); 19:43:27 «au **curvit**» → "they **bowed down**" (1 Cor 10:8, sexual immorality). **Change:** the full coverage check (b): a negation, a subject or an object in the source missing or swapped in the English is retried; «nu, să…» (no + comma + subjunctive) is a correction, not a negative imperative; «a fost biruit» = was defeated; glossary «a curvi» = commit sexual immorality. **Effort:** medium.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `guards.coverage` (idea 23 (b), with idea 35's negations): a subject swapped onto «Moise» from «n-au fost plăcuți», the contrast of «ci» lost, «nu, să…» read as a command, «să nu ajungă» without its "not", under 45 % of the words on 7+ → one retry with a note, the first caption kept when the retry says the same; glossary / idioms: biruit = defeated, au curvit = committed sexual immorality, «Ne rugăm puțin» = we pray little, lucrând = working, «mai mult rău decât bine». 1 + 2? → 7 + 1? of 9; E13 "and for you to fall" still (the retry gave the same).
- **More evidence (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P1): content invented by the translator.** 11:23:03 «pentru ca noi, toți, atât cei care l-am experimentat pe Hristos, după nașterea lui în lumea aceasta, cât» → "**So then, all of us who have experienced Christ in the flesh will be like him in the resurrection.**" (an open clause turned into a sentence the speaker never said); 10:23:29 «doar sau nașterea Domnului nu este doar un fenomen întâmplător» → "**neither the Passover nor** the birth of the Lord…" (no Passover); 10:55:40 «și Bul Dumnezeu! să vă binecuvinteze» → "and **Bul God**!". Wrong person, three times: «**Voi** citi» / «**Vom** citi» (I / we will read) → "**You** will read" (09:20:40, 09:59:40, 10:46:28). **Change:** (b) the coverage check: an English caption with clearly more content words than the Romanian piece (or a clause with no source words) is retried with "translate only what is said; leave an open clause open"; idiom row «Voi citi / Vom citi» at a sentence start = "I will read / We will read". Effort: small.
- **More evidence (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P1): idioms not in `data/idioms.csv`.** 11:15:40 «a fost extraordinar, **păcat că** nu ne-am născut și noi atunci» → "it is **a sin** that we were not born back then" (too bad / what a pity); 11:06:33 «**Era să** pierd timingul» → "let Era lose the timing" (I almost missed …); 10:47:06 «vrăjmașul **urmărește** prăbușirea unui cort» → "is watching for the collapse of a tent" (is seeking to bring down a home). 11:15:35 «predicatorii … | **spun**, acesta este Hristosul istoric» → "**spun**, this is …": left untranslated, not caught because "spun" is an English word too. **Change:** rows «păcat că / ce păcat» = too bad (that), «era să» + verb = almost, «a urmări» + an evil end = to seek; untranslated check: a first word identical to the source and Romanian (spun, are, am, pace…) counts as left over. Effort: small.
- **More evidence (2026-12-24 / 2026-12-25 evenings, log `2026-12-24_164540`, Quality, installed app, P2): idioms not in `data/idioms.csv`, ~7.** «în dreptul meu / tău» (before me, to where I am) said of Christ who stopped by a sinner: 17:53:55 «s-a oprit | în dreptul meu și al tău» → "stopped | **in my right and yours**", 17:54:04 "when He came **into my right and into your right**", 17:54:10 "what are you seeking **in my right**"; 17:56:33 «hotărâtă în dreptul omului» → "decreed **in the law of man**"; 18:44:20 «Dumnezeu… va **sta de vorbă** cu fiecare» (will talk with each of us) → "will **sit in judgment** of each one of us"; 12-25 18:58:30 «era **cât pe ce**, ca să se termine» (it very nearly ended) → "it was **just enough** so that it would end"; 18:41:13 «nu trebuie **să zăbovesc**» (I need not dwell on it) → "**you** don't have to hesitate". **Change:** rows a se opri / a veni în dreptul cuiva = to stop beside / come to someone (next to the 11-01 row «în dreptul meu» = as for me); a sta de vorbă cu = to talk with; a fi cât pe ce să = to very nearly; a zăbovi (asupra) = to dwell on. Effort: tiny.
- **Seen again (2026-12-27 evening, log `2026-12-27_174828`, Quality, P1): idioms read word by word, 7 lines, shown.** «în dreptul» (+ a person / house / church = for, concerning; in 8 service logs since 10-23 as "right"): 18:48:18 «chiar și în dreptul Bisericii» → "even **in the right of** the Church", 19:35:14 «mă rog, în dreptul casei tale» → "I pray, **in the right of your house**", 19:18:51 (paused, the prayer list) «în dreptul fratelui…» → "**for the right of** brother" 3×. 18:35:25 «ne mulțumim să spunem: Mulțumesc frumos» (we settle for saying) → "we **thank ourselves** by saying"; 19:36:49 «Într-o bună zi» (one day) → "**On a good day**" (also 12-08, 12-20, 12-25); 19:30:45 «n-ați luat cuvântul niciodată» → "have never **taken the word**" (spoken); 19:33:47 «apropiere de trecere de ani» → "proximity to **the anniversary**" (the turn of the year); 18:38:12 «ne poate bloca optica» → "can block our **optics**" (our view). **Change:** rows în dreptul (cuiva / casei / bisericii) = for, concerning (with the 12-24 row «a veni în dreptul cuiva» = to come to someone), a se mulțumi să = to settle for, într-o bună zi = one day, a lua cuvântul = to speak, trecerea dintre ani = the turn of the year, optica = view. Effort: tiny.
- **More evidence (same log, P2): an aside put in God's mouth.** 19:48:11 «i-a spus: Simeon, vezi familia aceea, dezvolt puțin subiect textul» (the preacher: I am expanding on the text a little) → "said to him: Simeon, see that family, **develop the subject of the text a little**." Row «dezvolt puțin (subiectul / textul)» = I'm expanding on the text a little. Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) 18 idiom rows. Service replays, all ideas together (old → new code, 3 services, 3,770 pieces): 216 captions differ, ~135 better, ~10 worse, the rest the same meaning; second translations by the guard 64 → 32; translation time, same 14 minutes alone on the Mac, median / p90 0.66 / 0.95 s both. Six minutes of the 12-27 evening recording through the whole app, old → new, median / p90: recognition 0.34 / 0.61 → 0.32 / 0.71 s, first word on screen 11.4 / 15.2 → 11.1 / 15.2 s (live that evening: 10.9 / 15.3). Together with the 12-13 evening branch (merged code against each alone): recogniser 397 errors of 10,177; the 12-27 evening 16 of 841 captions differ, 50 minutes of the 12-13 evening 34 of 369, nearly all better; translation time unchanged (0.64 / 0.95 and 0.61 / 0.95 s).

## 24. Translation got slower with the richer prompt: cache the fixed part — `done` (2026-10-25): prompt-prefix KV cache, median 2.18 → 1.68 s on 14 phrases, identical output

- **Evidence (median, Quality, same Gemma model):** 2026-10-24 service (11:31, before the
  14:33 prompt commit): translation **1.46 s**, first word on screen **6.35 s**. 2026-10-25
  09:05 / 09:28 logs: plain translation (no guard, no verse) **2.5 s / 1.86 s**, first word
  **7.6 s / 7.2 s**. Per word of output 0.19 → 0.20 s, so it is not longer answers: it is the
  longer prompt (previous pairs, idiom rows, names, Scripture hint) processed again for every
  phrase. On top: the negation/number guard re-translates (5 phrases at 09:05, 2.4-5.8 s each),
  and phrases are a little longer (median 8 → 10 words, audio 3.65 → 3.7-4.2 s: word holds).
- **Change:** (a) keep the fixed instructions + glossary/idioms as a cached prefix (mlx-lm
  prompt cache: compute once per service, reuse the KV cache; only the context pairs and the
  phrase are new); (b) send only the idiom/glossary rows that match the phrase (already done
  for some? check); (c) context pairs 2 → 1 if (a) is not enough; (d) run the guard's retry
  only when the first answer differs in negation *and* the phrase is not a question tag.
- **Effort:** (a) small-medium, measure on the bench (mt_s and the error list); (b-d) small.
- **Measured after the change (bench, 4 clips at 1×, old vs new code, 46-47 phrases):** first
  word on screen median 7.57 → 7.66 s (no change within noise), 90th percentile 15.8 → 11.2 s;
  translation median 2.44 → 2.26 s, 90th percentile 7.1 → 4.7 s. The cache's gain is partly
  spent on the longer prompts (notes, more glossary rows) and the extra guard tries; recognition
  varied ±0.15 s between runs (not the new phrase boost: the same without it).

## 25. A Romanian word cut in two at a piece boundary is translated as two words — `partly done` (2026-11-15): the previous caption is redone when its last word was the start of this piece's first · 2026-11-15 evening `done` at the recogniser: Romanian words are committed by when they were heard, and a forced cut hears the audio past it (`live.timed_commit`); WER 6.42 / 4.41 / 4.79 → 5.25 / 3.70 / 3.70% on the three corrected sermons · 2026-11-16: a number at a join is no longer said twice (digits are matched by the words they are said with); the 2026-11-15 09:48 sermon 6.32 → 6.05% · 2026-11-29 morning: a day said twice after a month («decembrie 255» → 25, matched against every day the English recogniser heard), an English sentence ending on "December 1" waits for "4th"; bench: «decembrie 25» right; the "December 14th" line still wrong (the English recogniser heard "December." with no 1)

- **Evidence (2026-10-25 evening, Quality; marked in the recording):**
  - 18:11:09 "…vrea să ne păzim și noi de **auto**." | "**autoînșelare**. Ne putem înșela…" →
    "…protect ourselves from **the author**." | "self-deception.": the recogniser closed the
    piece in the middle of «autoînșelare», heard the first half as «autor», and the translator
    made a word of it. The next piece repeats the whole word, so the meaning is there once the
    cut-off half is dropped. Segmentation + recogniser.
  - 18:09:50 / 18:10:02 "din cartea **omului.** | Dumnezeu, Iacov" (din cartea omului lui
    Dumnezeu Iacov = from the book of **the man of God** James) → "from the book of **humans**"
    and again "the book of humans, God James": the cut fell inside «omului lui Dumnezeu», «lui»
    was lost, and neither half makes sense alone. Segmentation; a phrase row would also help
    (omul lui Dumnezeu = the man of God, the Romanian way to announce a Bible writer).
  - 19:32:36 again, same sermon: "…că poate să fie și **auto.**" | "**autoînșelare**. Și
    apostolul…": the same word cut at the same place, this time left as «auto» (paused, not
    shown). A cut word repeated in full at the start of the next piece is a reliable pattern.
  - More from the same service, shown: 18:16:30 "…împreună cu **Sf.**" | "soția lui" →
    "together with the **Holy**" | "wife" (a cut «S[ora]…/so[ția]» read as «Sfânt»);
    18:16:58 "fratele Mitică **Maf**" | "**Maftean**, și…" → "brother Mitică Maf" | "**tean**, and
    may he…" (the name split, the second half shown alone); 18:15:49 "**înați.**" → "ahead." (a
    re-heard tail of «înainte», a caption of its own: `echo_word` misses it because the
    fragment isn't the whole word).
  - 2026-11-01 11:10:05 / 11:10:10 «iar fratele **[first].** | **[surname]** se va ruga» → "and brother
    Mihai." | "will pray…": the surname at the start of the next piece was dropped, so the
    caption could mean the wrong person (a brother with the same first name was named a moment before). Don't close a
    piece after «fratele/sora + first name».
  - 2026-11-01 10:56:14 / 10:56:17 «nu s-ar întâmpla nimic. **ar mai muri.** | **un ticălos**, un
    om care merită osândă» (only one more wretch would die) → "nothing would happen. **if we
    were to die again.** | a wretch, a man who deserves…": the subject came in the next piece.
  - 2026-11-01 10:46:44 / 10:46:52 «…a fost **scopul.**» | «**ultim** pe care l-a avut» (scopul
    ultim, the ultimate purpose) → "…was the purpose." | "**the last one** that God had".
  - 2026-11-01 09:28:02 / 09:28:06 (shown): «el se bucură **neîncetat** de numele tău. Deci,
    dragii mei.» → "In your name they So, my dear ones." and the next piece heard the same words
    again as «**în cetare** de numele tău. Deci, dragii mei,» → "in the **silence** of Your name.
    So, my dear ones,": the piece was captioned twice, garbled both times. Marked.
  - 2026-11-01 09:09:42 "…ca să ne **bine.**" | "**binecuvinteze** pe noi…" (log
    `2026-11-01_090734`, paused): «binecuvinteze» cut in two again, the first half a real word
    («bine», well) that would translate as one; the next piece repeats it whole.
  - **2026-11-01 09:11:57 / 09:12:00 (captions page, P1): God made the subject of "doesn't
    know".** «…pentru că Dumnezeu. **nu știu cât** | evrei, israeliții de pe vremea aceea,
    cunoșteau» (I don't know how much the Hebrews of that time knew) → "because **God doesn't
    know how much**." | "Hebrews, the Israelites of that time, knew": the speaker's «nu știu
    cât» (I don't know how much) was cut from its subject, and the piece read God + "doesn't
    know". Also 09:09:01 «că nu sunt împlinit» (the preacher voicing God, ironically) → "that
    **they** are not fulfilled". Don't close a piece on «nu știu cât/ce/dacă» (it needs what
    follows); a «Dumnezeu» + 1st-person verb in one piece with no quote is a cut to check.
- **Change:** (a) when a piece ends on a word that the next piece's first word starts with
  (autor / autoînșelare), or on a non-word fragment, drop that last word before translating and
  let the next piece carry it (like idea 16's English repeat check and idea 20's `echo_word`, the
  other way round); (b) don't close a piece after a genitive noun that usually takes «lui +
  name» (omului, cartea, Cuvântul) when the next word comes within ~0.5 s; (c) glossary row
  «omul lui Dumnezeu» → "the man of God", «cartea omului lui Dumnezeu X» → "the book of X".
- **Effort:** (a) small (string check on the last/first word, both are in hand before the
  translation); (b) small, segmentation rule, watch delay; (c) tiny. Bench on the marked clips.
- **More evidence (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P2): words cut at a piece boundary, ~10.** 10:49:44 «înainte de a **parca.** | **parcurge** câteva versete» → "before we **park**"; 09:59:46 «poate să se **cuplu.** | **cutremure**» → "can be **joined**. | shake"; 11:06:16 «această **nepărere.** | **neprihănire**» → "this **helplessness**"; 11:39:31 «viabilă **autor.** | **autentică**» → "a viable reality, **author**"; 11:09:12 «ordinat și **păstrat.** | **păstor**» → "ordained and **kept**"; 11:43:44 «să se **multe.** | **multiplice**» → "to be **many**"; 10:58:59 «hanul de **poposire.** | **popostire**» → "inn" twice; 11:53:38 «Harusus. | harul» → "Harusus." | "**the spring**"; 11:56:03 «muncă din asta **orcoolică.** | **alcoolică**» (workaholic) → "enters into a work of this kind of..." | "**alcoholic**"; 12:01:26 «**Dul** nu poate» (Duhul) → "**The world** cannot". The (a) rule (a last word that the next piece's first word starts with, or not in the lexicon, is dropped and carried) covers 8 of the 10.
- **Done (a) 2026-11-15 (branch `fix/2026-11-15-morning`):** when the next piece follows within 0.7 s and its first word continues the previous caption's last word (4+ shared letters and a longer word for a known word, 3+ for an unknown one), the previous piece without that word and this one are translated again as one, in place of the previous caption (`live.cut_word_redo`). The first rule (2+ letters) fired on real word pairs on the sermons («bogat sau sărac.» | «sărat», «Dumnezeu mare.» | «măriți»), so it was tightened: 9 of the first run's 24 redos remain, 5 clear fixes, 4 harmless repeats. **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 3 → 1: "authentic", "multiply" now right; «cuplu.» | «cutremure» (a real word, 2 shared letters) still "joined"; «păstrat.» | «păstor» is no longer caught.
- **Where the live Romanian transcript's extra errors come from (2026-11-15 evening, branch `seam-timing`).** The three corrected sermons through the recogniser alone (`scripts/stt_replay.py`: the live engine without the translator, and the same recogniser offline on pause-cut segments of up to 20 s, church phrases boosted in both), each aligned to the corrected Romanian transcript; an error the live run has where the offline run is right is caused by the live cutting and stitching (`scripts/stt_attrib.py`). Starting code 405fef7:

  | | br-random-1 | nelu-suciu (first 8 min) | luigi-mitoi |
  |---|---:|---:|---:|
  | corrected words | 4,453 | 1,135 | 4,589 |
  | offline errors | 200 (4.49%) | 32 (2.82%) | 164 (3.57%) |
  | live errors, recogniser's own text | 275 (6.18%), S159 D45 I71 | 51 (4.49%), S28 D4 I19 | 197 (4.29%), S110 D46 I41 |
  | (e) scoring noise (phonetic key, figures) | 6 | 4 | 17 |
  | both have it (the recogniser's, or the reference's) | 153 | 25 | 123 |
  | **live only** | **116** | **22** | **57** |
  | (a) within 2 words of a forced cut (17–21% of the words) | 24, 18 of them extra words | 10 | 19 |
  | within 2 words of a pause boundary | 24 | 6 | 24, 14 of them missing words |
  | (b) inside a chunk | 68 | 6 | 14 |
  | offline only (the live context got it right) | 43 | 10 | 37 |
  | (c) the app's repairs, recogniser's text → repaired text | +4 (277 → 281) | −5 (60 → 55) | **+18** (198 → 216) |
  | (d) words in phrases not shown; phrases taken for English | 5; 0 | 1; 0 | 0; 0 |

  - (a) and the pause boundaries are the stitching by text: a stub and its word both kept («mâncat ‖ mântuit», «dispoziție ‖ dispoziția», «mun ‖ munte»), a word heard again after a pause kept as new («sărac | sărat», «culoar | culoare», «dor | doar»), and a phrase said twice lost because the text alignment took the second for the first («priviți-vă, priviți-vă rog», «dacă nu te pricepi la plumbing… dacă nu te pricepi la electrică»: 10 words gone).
  - (b) is mostly one word heard differently with a different stretch of audio around it; the offline run has as many the other way (43 on br-random-1), so only the excess (~25) is the live pipeline's.
  - (c) is the empty-phrase fallback (idea 10): when the Romanian recogniser gives nothing for a chunk because its words were already committed, Parakeet's text of the same audio is taken and the words are said twice (luigi-mitoi 24:59, 17 words; br-random-1 «nu o au», «scumpă să răți»). «Christmas» → «Hristos» and the name repairs are right where they fire.
  - (e) `bench.py ref` counts every phrase that starts up to 1 s after the corrected stretch ends, so nelu-suciu's score carries ~9 extra words from the first uncorrected phrase (4.85% in the app run; 4.49% for the recogniser's text cut at the stretch's end). The reference keeps some of the offline recogniser's own mistakes («fragi și surori», «eroia aceea», «intras pe poarta», «tere și s descalificați»), so a live run that hears these right is counted wrong: the offline number cannot be reached.
  - Half of all chunks end in a forced cut (235 of 471 on br-random-1). The voice detector calls the cut frame speech in 42% of them (≥ 0.9 in 25%); nelu-suciu 29%. 35% of the forced chunks are under 3 s (46 of 235 under 1 s): the pause tracker's 5.5 s speech clock and the 5.5 s buffer clock (`max_commit_s`) run apart, so a cut by one is followed by a cut by the other.
  - Auto mode took no phrase for English on any of the three (0 of 913 shown phrases).
- **Built (2026-11-15 evening, branch `seam-timing`, `live.timed_commit`, on by default):**
  - `NemoSTT.words()` gives each Romanian word's start and end from the CTC beam search's own frame path (80 ms frames; the same text as before on 200 random windows, no extra time). Word starts sit within ±0.1 s of the voice detector's onsets.
  - `ContextSTT` commits by time: the new words are those after the point in the audio where the committed text ended. Word times move between hearings (at the end of the audio the recogniser fires up to ~0.25 s early), so that point is then anchored on the last committed words, looked for within 3 words and 0.8 s of it.
  - At a forced cut the engine passes the audio it already holds past the cut (0.3–2.5 s) and how long the voice had been silent before it. A word that began before the cut (or before that silence) and ends inside the audio goes with this chunk, heard whole; one that ends within 0.16 s of the end of the audio waits (`live.commit_edge_s`).
  - A forced piece does not end on a word that leans on the next one (`segmenter.held_back`: «de», «că», «nu», «și»…, or the lone first word of a new sentence): it waits for the next chunk. The old code did not hear these at the edge; hearing them made 27% of forced pieces end "open" (7% before), which the pipeline holds, and the first word came later (within 8 s: 85.8 → 80.1%). With the rule 2% end open.
  - A clause the recogniser lost and finds with the next chunk's audio (3+ words in a row that the last chunk's audio did not give) is said late instead of never (once in 29 min on br-random-1: 6 words).
  - A forced chunk with no Romanian text while the recogniser has words in hand gives `clause.ro_wait`; the empty-phrase fallback does not take Parakeet's text for it.
  - Parakeet (English, language detection) has no word times here and is stitched by text as before. So is the Romanian recogniser if its times cannot be had (another NeMo version; three calls without times and it stops asking): this morning's seam redo (`live.cut_word_seam`) stays for that case only. With the times neither it nor this morning's spelling rule (`live.cut_word_redo`) fired once on the three sermons and the clips.
  - Reviewed by a second model with fresh eyes; its two real findings (a re-heard run taken for a lost clause, a stretched word said twice) are fixed, each with a test.
- **Bench (2026-11-15 evening; app replays x3, quality, gain 0, no names; 405fef7 without / with this morning's seam redo → 8625355; offline = the same recogniser on pause-cut segments, church phrases boosted, the older stored figure in brackets):**

  | Romanian transcript WER (all phrases) | offline | 405fef7, no redo | 405fef7, redo | **8625355** | extra words (redo → now) |
  |---|---:|---:|---:|---:|---:|
  | br-random-1 | 4.49% (4.22%) | 6.42% | 6.31% | **5.25%** | 82 → 39 |
  | nelu-suciu, first 8 min | 2.82% (2.56%) | 4.41% | 4.05% | **3.70%** | 14 → 8 |
  | luigi-mitoi | 3.57% | 4.79% | 4.71% | **3.70%** | 55 → 20 |

  - Share of the live-to-offline gap closed, from the no-redo run (the state BENCHMARK Phase 3e was measured in): br-random-1 60%, nelu-suciu 45% (42 words; half would be 41), luigi-mitoi 89%. From this morning's code with its redo: 58%, 28%, 89%.
  - luigi-mitoi English translation: chrF++ 62.5 → 63.1, BLEU 35.3 → 37.3.
  - Seam catalogue (`logs/bench/seams.json`, rebuilt from these runs: 18 cut words, 2 re-heard duplicates, 1 pair of real words; clips 12 min): right 4 of 21 without the redo, 15 with it, **19 with the times and 2 not reproduced** (the word is heard once).
  - Recogniser alone (`scripts/stt_replay.py`), 405fef7 → 8625355 (offline): br-random-1 6.18 → 5.25% (4.49%), nelu-suciu 4.49 → 3.70% (2.82%), luigi-mitoi 4.29 → 3.64% (3.57%). Live-only errors 116 → 81, 22 → 16, 57 → 34; offline-only 45, 10, 36. On luigi-mitoi, the one sermon whose reference was not made from the offline text, live now equals offline.
  - Latency, real time, first 12 min of luigi-mitoi (148 phrases, 145 the same in both runs), 405fef7 → 8625355: recogniser 0.39/0.44 → 0.42/0.45 s, Gemma 1.23/2.02 → 1.21/1.90 s (median/p90); first word median 6.71 → 6.72 s, p90 9.37 → 9.37 s; within 6 s 35.1 → 34.5% (52 → 51 phrases), within 8 s 85.8 → 84.5%. Each phrase comes 0.03 s later: the recogniser hears up to 2.5 s more audio per forced cut (+0.02 s).
  - `bench.py ref` now counts a phrase when its middle lies before the end of the corrected stretch (it took every phrase starting up to 1 s after it, whole: nelu-suciu carried ~9 extra words; 5.20% / 4.85% under the old rule are 4.41% / 4.05%).
- **What is left (br-random-1, recogniser alone: 234 errors against 200 offline).** No stitching: 1 stub and 1 repeat in 29 min. It is one word heard differently with a different stretch of audio around it («am/a păstrat», «dăm/luăm», «ar vrea/avea»), as often the other way (45 offline-only), plus the reference's own leftovers from the offline text («fragi și surori», «eroia», «intras», «fără copii, fără tineri» where the live «văd copii, văd tineri» is what is said).
- **Other sources checked (2026-11-15 evening):**
  - *Context text against context audio:* 28% of chunks run above 3 words/s, so the 18 words kept as context text cover less than the 6 s of audio. With the times it no longer matters for Romanian; Parakeet's stitching still uses it.
  - *Cut placement:* the forced cut lands on a frame the voice detector calls speech in 42% of cuts on br-random-1 (29% on nelu-suciu). With the audio past the cut heard it no longer cuts words. 0.8 s of audio after the cut instead of 0.3 s: same WER. One clock for forced cuts instead of two (35% of forced chunks are under 3 s because the pause tracker's speech clock and the buffer clock run apart): 235 → 178 forced cuts, WER 5.39 → 5.48%, the first word waits 4.61 → 4.96 s for the cut. Neither kept.
  - *A pause-ended chunk losing its last word:* not seen. What was seen is the reverse: the last word, right the first time, heard again as another word once the pause is cut out of the context («sărac | sărat», «culoar | culoare», «pleci | plece», «dor | doar») and kept as a new word by the text stitching; this morning's redo then dropped the right one. By time it is the old word.
  - *The c10a191 → 03e38eb regression (idea 27):* automatic gain is not it any more (br-random-1 with the gain fixed: 5.43% against 5.39%). The words added were the empty-phrase fallback's (Parakeet's text for a chunk the Romanian recogniser had already said: 17 words at luigi-mitoi 24:59) and the stitching itself; both are gone.
  - *Auto mode:* no phrase of the three sermons was taken for English.
  - *Names:* ten names entered as on a Sunday (`logs/bench/terms_corr_sermons.txt`): br-random-1 5.39 → 5.37%, nelu-suciu 3.70 → 3.61% (one or two words each).
  - *9 s of context instead of 6 s:* br-random-1 5.39 → 5.23% (7 words); the recogniser hears 3 s more per call. Not changed.
  - **Monthly check 2026-12 (bench 263d544 vs 44d58d1, 3× replay):** recognition per call 0.27-0.28 → 0.32 s (+14-17 %, at the edge of the ±15 % noise), with WER better on all three (luigi-mitoi 4.86 → 3.29 %, br-random-1 6.45 → 5.29 %, nelu-suciu 5.20 → 3.52 %). Most likely this 7 s window (the recogniser hears 1/6 more audio per call, +17 %); the installed app was also open, models loaded, during the bench.
  - **`context_s` 6 → 7 s (2026-12-01).** The recogniser alone (`stt_replay.py live`, the three corrected sermons and the 11-29 clips) at 6 / 7 / 8 / 9 / 12 s: errors on the sermons 462 / **433** / 454 / 440 / 488 (luigi-mitoi 3.62 → 3.40 %, br-random-1 5.75 → 5.50 %, nelu-suciu 3.52 → 2.82 % at 7 s); the 11-29 words misheard live (Mitică, olog, Zacheu, fraților și surorilor, capeți vederea…) right / wrong 35/21, **43/15**, 37/20, 40/15, 37/19; recognition per call 0.25 / 0.26 / 0.30 / 0.32 / 0.38 s median. 12 s drops words (br-random-1 deletions 59 → 79); the curve is not smooth (8 s worse than 7 and 9), so part of each step is where the window falls. The whole app in real time on the 11-29 evening clips at 7 s: first word 8.48 / 11.49 s (6 s: 8.50 / 11.53), recognition 0.29 / 0.32 s (0.27 / 0.30), translation unchanged, never behind; marked lines still wrong 13 of 67 (16 at 6 s, on this morning's earlier code). Noise reduction (spectral gating, two strengths) and a speech EQ (high-pass 100 Hz, +6 dB at 3 kHz, −4 dB at 250 Hz) were tried on the same clips first: no change beyond noise (the feed is 26-39 dB above its noise floor).
- **Next most valuable:** (1) the reference: a second pass over the br-random-1 and nelu-suciu corrections where live and offline disagree (~125 places, listed by `scripts/stt_attrib.py --list`), since the offline text's own mistakes are now a visible part of the remaining "gap"; (2) `context_s` 9 on all three with the real-time latency; (3) word times for Parakeet (parakeet-mlx gives them), so English gets the same commit and idea 16's overlap trim can go.
- **Joint census (2026-11-16, `scripts/seam_catalogue.py lost`):** short words (≤ 3 letters or a function word) of the corrected transcript missing within one word of a cut, with the cause from two new log fields (`reheard`: the committed tail as the next pass heard it; `joints`: the chunk joints inside a merged piece). The three app replays at 8625355: lost near a mid-speech cut 9 of 1193 (0.75 %), near a cut at a pause 12 of 636 (1.89 %), away from cuts 53 of 3470 (1.53 %): a mid-speech cut does not lose short words more often than elsewhere. nelu-suciu replayed with the fields: 2 of 194 near a mid-speech cut («văd [sunt] mulți», «munte [de] activitatea»), both `unheard` (not in the re-heard tail either), so a single-word `_missed` would not get them back.
- **Ceiling check (2026-11-16, `scripts/stt_ceiling.py`; offline segments, 10,177 reference words, the live recogniser 396 errors = 3.89%).** What the errors left could be fixed by, before building anything:
  - *The right text is often there.* Best candidate of the recogniser's own beam-8 list (picked with the reference in hand, so a ceiling): 277 errors (−30%); of a beam-32 list: 207 (−48%); best of beam 8 or Whisper large-v3 per segment: 215 (−46%); best of every list and recogniser: 128 (−68%). Beam 32's own first choice: 396, no gain. The other decoder (TDT greedy) alone 570, Whisper alone 616, Parakeet 1,944.
  - *Plain rules do not find it.* Word votes with the live recogniser as backbone: 376 at best (beam 8 + TDT + Whisper, −5%); the list's candidate nearest to Whisper and/or TDT: 379–398. Whisper has 43–68% of the live recogniser's wrong words right, and 2–3 times as many wrong that it has right. A chooser needs to know the language (a stronger language model, Gemma scoring the candidates) or the sound (the TDT decoder scoring the CTC list): not measured yet. The right candidate is close: usually #2 or #3, median 1.07 score units under the top.
  - *By kind (396):* short words 185 (47%: missing 68, extra 48, one for another 69: «că», «o», «la», «a», «în», «cu», «să», «și»), word endings 55 («copii/copiii», «matur/maturi»), sounds alike 47, a different word 58, names 26, other missing/extra 18, diacritics 5, numbers 2. About 20 are the reference's spelling («Iisus», «prooroci», «-s» for «sunt», «n-» for «nu»), not hearing.
  - *The live transcript's wrong words* (final code, `l7-*`): the offline recogniser has 24–53% of them right, Whisper on whole segments 40–64%.
  - *Parakeet answered hundreds of `<unk>`* on 9 of 418 and 6+ of 556 segments (short ones too). Nothing in `src/live` strips it; none in the app replays' logs so far.
- **Fine-tune prepared, not run (2026-11-16, `src/finetune/`).** Only 1.27 h of Romanian sermon speech may be trained on (br-random-1, nelu-suciu, br-recalo); the default set is 0.96 h (0.54 h corrected, 0.42 h labelled by the recogniser where Whisper agrees within 10%), luigi-mitoi held out by recording and by content. NeMo's TDT loss is CUDA-only: `tdt_loss.py` is the same maths in PyTorch and trains on the Apple GPU (7.3 s per step, about 40 min for 10 epochs, 10.5 GB). `eval_checkpoint.py` scores a checkpoint with the live decoding and reproduces luigi-mitoi 3.57% (164) and the Bible 4.86%. With br-random-1 and nelu-suciu in training, only luigi-mitoi and the Bible stay clean measures. More audio is the lever: under an hour is below what published self-training used.
- **Fine-tune run `st1`: no gain on the held-out sermon (2026-11-16, `models/finetuned/jackrabbit-st1`).**
  The prepared settings on the 0.96 h set (10 epochs, 290 steps, top 4 encoder layers, LR 5e-5), batch 2 × 16
  instead of 4 × 8: about 2 GB instead of a 10.5 GB peak, 7.5 s a step, 37 min. Live decoding (CTC + 4-gram,
  beam 8, church phrases), offline segments, errors base → st1: **luigi-mitoi (never trained on) 164 → 168
  (3.57 → 3.66%)**; Bible set 193 → 179 (4.86 → 4.51%: nothing forgotten); the two sermons it trained on,
  br-random-1 200 → 192 (4.49 → 4.31%) and nelu-suciu 32 → 24 (2.82 → 2.11%), which are no longer clean
  measures. Dev set (60 segments, greedy): CTC 11.0 → 9.1%, TDT 10.1 → 9.3%, nearly all in the first two epochs.
  So the model moved, but with the language model on top the gain on an unseen preacher is nil, and even the
  training sermons kept 90% of their errors. What this does not answer: whether training on a regular preacher
  helps that preacher's next sermon (no clean sermon of a trained speaker exists to test on), and what several
  hours of audio would do. Not adopted; the live recogniser is unchanged.
- **Chooser test, part 1: judging the candidates as sound does not help (2026-11-16, `scripts/stt_choose.py`).**
  Each candidate of the beam lists got the probability the model's other decoder (TDT) and its CTC head without
  the language model give its text, and a weighted sum with the list's own score picked; weights tuned on two
  sermons, tested on the third. Beam-8 list: 396 errors → 393–396 held out (384 with the weights fitted to the
  same data); the other decoder makes about as many segments worse as better (25–27 each). Beam-32 list: 393–403
  held out. With the other decoder's and Whisper's own texts added as candidates: 396–412. Both judges hear
  through the same encoder as the recogniser, so they share its mishearings. Gemma as a judge (the candidate as
  a continuation of the transcript, and asked to pick) and Whisper as a judge (its decoder made to score each
  candidate) are written and tried on 12–30 segments only: the full runs were stopped twice because they filled
  the Mac's memory (two MLX models at once: 39 GB of swap; then Gemma alone, 12.5 GB peak, while the Mac was in
  use). On 12 segments Gemma alone picked worse than the recogniser (8 and 9 errors against 5). Not a result yet.
- **A fourth sermon, and numbers said twice at a join (2026-11-16, branch `seam-timing`).** The call to prayer of 2026-11-15 09:48–10:02 (14 min, 1,900 words; `logs/bench/audio/corr_daniel-martafoiu.wav`, from a 42 kbit/s Opus copy of the recording; the Romanian transcript verified line by line against the audio, kept outside the repo and not yet a `bench.py` SERMONS entry, so scored by the same rule as `bench.py ref` with a one-off script). App replays x3, quality, gain 0, no names, f5fb816:

  | Romanian transcript WER (all phrases = shown) | by text (`timed_commit` off) | by time (f5fb816) | **by time + this fix** |
  |---|---:|---:|---:|
  | 2026-11-15 09:48 sermon | 6.58% (S73 D23 I29) | 6.32% (S68 D29 I23) | **6.05%** (S70 D28 I17) |

  - About 30 of the errors in every run are the two English quotations (Ryle, Matthew Henry), which the Romanian recogniser cannot write, and about 20 are the reference's spelling («4:7» said «4 cu 7» ×6, «cinci» written «5», «atâta» written «atât» ×5).
  - By time removed all 10 stubs and re-heard words that the text stitching left («poate să se cuplu. | cutremure», the 09:59:46 error of that Sunday; «rău | răutăcioasă», «vor face. | curge», «nu mus. | alte lucruri», «poate | poată», «să facă. | să-și facă», «este răspunsul. | El este răscumpărătorul», «în întunericul», «să bea apă», «cutremure în lumea»), and «despre. | descoperiri» comes out right the first time, with no redo.
  - What by time got wrong that by text did not: a word said twice at three joins, two of them numbers («Ioan 15 | 15 | 15 cu 14», on screen "15:15:14"; «24 din 24 | douăzeci și patru»; «peste câteva zile, Poți | pot să se întâmple»), and «și» lost from «versetul 11. | și 12».
  - **Cause.** The anchor finds the last committed words again by their keys, and a key was the word's letters: a number in digits had none. It was left out of the remembered words, the anchor matched the word before it («Ioan») and put the boundary there, and the number went out again. The recogniser also writes the same number «24» with one stretch of audio and «douăzeci și patru» with the next. And a number in digits is one piece, stamped as one 80 ms spike where it begins («11» at 5.04–5.12 s, the next word at 5.92 s), so the word after it lay further than `ANCHOR_S` from the boundary and was taken for committed text. «Poți | pot» is the last word of a forced chunk heard again as another word 0.25 s later than the clock says: neither the time nor the exact anchor catches it.
  - **Built (`context_stt.py`).** `_wkeys`: a number in digits has the keys of the words it is said with (`textnorm.expand_numbers`, feminine forms folded), in the anchor, the late-clause check and the remembered words; it still counts as one word, so alone it is trusted only next to where the time says. In the anchor's distance check a number lasts until the next word. `_reheard`: after a forced cut, when the last committed word is not found again, the first word past the boundary looks like it (`same_word`) and the word before that is the committed word before it, it is the old word; never for number words («patru» / «patruzeci»).
  - **Review.** A second model (Opus) read the change with fresh eyes. Its two real findings are fixed, each with a test: one number counted as a run of several words and could anchor three words off, dropping real words («să stai 24» heard again as «să stai 25 din 24 și…» lost «din 24»); and `_reheard` after a pause could drop a word really said again (it fired once so on nelu-suciu, 16:56 «arătat multe. | multă experiențe», where the second word starts 0.16 s into the new chunk).
  - **Bench, recogniser alone (`scripts/stt_replay.py`), 8625355 → the fix:** br-random-1 5.25 → 5.21%, nelu-suciu (first 8 min) 3.70 → 3.52%, luigi-mitoi 3.64 → 3.60%. Every change in the three transcripts is a number said twice, now once («Matei 7 | 7, cu 13», «cu versetul 5, | 5,», «nota 2. | 2,», «nota 10. | 10,», «capitolul 24 | 24, cu 24», «versetul 1, | 1»), or the one re-heard word («foarte ciudat | ciudate,»). On the 09:48 sermon: the three doubles gone, «și 12» back, nothing else changed. In the app replay with the fix «rugați-vă» came out «dați-vă» near the end, as it did in the by-text replay: a hearing that varies between app replays, not in the recogniser-alone runs.
  - **Not covered.** Numbers whose digits do not expand to what is said: «1» said «un» / «o», «1.000» against «o mie», ordinals («a 2-a»). They behave as before. A spelled-out number cut in two by a forced cut and written in digits the next time is not handled either; not seen.
  - The other differences on that sermon are the recogniser's hearing, not the stitching: «Cuvântul lui» without «lui» the first time it is heard, «capul din ca piatra» without the false start «ca».
- **Seen again after done (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): a date said twice at a join.** 11:27:13 «spre dimineața de 25 decembrie» → "towards the morning of **December 255**"; EN→RO 11:27:49 / 11:27:55 "December 1… 4th, December 11th" (fourteenth split across pieces) → «1 decembrie.» | «4 decembrie» (the practice dates wrong in an announcement). **Change:** apply the 11-16 number-at-a-join rule to a day number after a month name; in English hold a piece ending on "December 1" / a bare ordinal-less day when the next piece starts with "4th"/"-teenth". Effort: small.

## 26. Name repair turns a real word into today's name: «înșeală» → «Ionela» — `done` (2026-10-25): a lower-case word with no cue needs sound ratio ≥ 0.85 and is never a name after nu/ne/te/se/să…; bench on all 14 logs with the saved names: 12 → 6 repairs, the 6 false ones gone (Ionela ×4, Barbu, Dragoș), the 6 real kept · **reopened `next` 2026-11-01**: correct names repaired into saved ones (a man's first name → a woman's saved name) · 2026-12-28 `done`: a word both recognisers heard is not turned into a name

- **Evidence (2026-10-25 evening, Quality, on ProPresenter; marked):** 18:11:45 the recogniser
  heard it right, «care nu **înșeală** niciodată, Dumnezeu nu înșală, Duhul Sfânt nu **înșeală**»
  and «Evanghelia nu o să ne **înșeală** niciodată», and `names.repair_ro` rewrote both to the
  name «Ionela» (log `names_fixed: [["înșeală", "Ionela"]]`): on screen "which **Ionela** never,
  God does not deceive, the Holy Spirit, not **Ionela**" and "the Gospel will never **Ionela**
  us." A third time at 19:32:08 (paused) → "if someone like Ionela Rus". In a sermon about
  self-deception, the key verb became a woman's name. Also «tros» → «Dragoș» (19:44:00, «trosnet»
  context). Name repair, not recogniser or translator.
- **Cause:** a lower-case word not in `data/lexicon/ro.txt` is matched fuzzily against today's
  names. The lexicon has «insala» but not «inseala» (the common spoken form of «înșală»), so the
  verb counted as unknown, and «înșeală»/«Ionela» are close enough for `_ro_match`.
- **Change:** (a) add the verb's forms to the lexicon (înșeală, înșală, înșeală-te, înșelat, …)
  and rebuild it with the Romanian verb forms seen in the logs' translator output; (b) in
  `repair_ro`, an uncued **lower-case** word never becomes a name unless it is an exact
  case-fold of it (keep 'paraschiva' → 'Paraschiva'; drop fuzzy lower-case hits like
  înșeală → Ionela); (c) never replace right after a verb clitic or negation («nu», «ne», «te»,
  «o să», «se»): a name doesn't go there. Bench: the four logs used for idea 2 (35 fixes, 0
  false before) plus this one; (b) may lose a few real fixes like 'familia pha' (cued, so still
  allowed).
- **Effort:** small: (b)+(c) are a few lines in `src/live/names.py` with tests; (a) a lexicon
  rebuild.
- **Back with saved names (2026-11-01 11:19:28-11:19:43, log `2026-11-01_090734`, shown,
  marked):** the recogniser heard the names RIGHT and the repair changed them to other people
  from `names_usage.json` (no names typed today): «fratele **[man's first name]** [surname]» → «**[woman's saved name]**»
  → "**sister** [woman's saved name] [surname]" (wrong person, wrong sex); a surname →
  another saved name; two more first names → saved nicknames.
  The capitalised first name after «fratele» counts as a cue, so the 0.85 sound ratio of the
  2026-10-25 fix doesn't apply. Change: never repair a word that is itself a common Romanian
  first name (a first-names list), never change «fratele X» into a
  female name, and only repair the *whole* «first last» pair against a saved full name.
- **Seen again after done (2026-11-01 morning, log `2026-11-01_090734`, P1): 9 wrong repairs
  in one service (from `names_fixed`), a place name among them.** 09:23:13 «în Oltenia, la
  **Târgu** Jiu» → «Tarcau» → "at **Tarcau** Jiu" (a town turned into a saved surname); 11:29:43
  «prin fratele **[man's first name]** [surname]» → the woman's saved name → "through **sister [saved name]** [surname]" (the
  second time today, after 11:19:28); 11:19:19 / 11:19:43 a first name → its nickname twice; 11:19:38
  a surname and a first name → saved names; 09:12:58 a family name respelled ×2 and 09:13:07
  another respelled (spellings unchecked, but the recogniser's were as likely right). Only
  one surname respelling (3×) was a real fix. Add to the change above: never repair a
  word in the Romanian lexicon or a place-name prefix (Târgu, Satu, Baia, Câmpulung…), and
  bench repairs on today's log: today 1 right kind vs 8 wrong.
- **Seen again after done (2026-11-08 morning, log `2026-11-08_090143`, P1): 14 repairs, 6 wrong,
  with today's names entered** (from `names_fixed`; the live notes blamed the recogniser for two of
  them, but the recogniser was right). 11:04:13 «Tată, **Fiule** și Duhul Sfânt» → «Tată, **<name>** și
  Duhul Sfânt» → "Father, **<name>** and the Holy Spirit" (the Trinity); 09:27:05 «literatură
  **creștină**» → «Cristina» → "**Cristina's** literature" (a lexicon word); 11:07:41 an engagement
  announcement, «fratele **<man's name>** … cu sora **<woman's name>**» → each repaired into a saved name of the
  other sex → "**brother <woman's name>** … **Sister <man's name>**"; 09:28:29 «fratele **Ioan**» → a woman's
  saved name; 10:27:31 «May» → «Mihai» (inside garbage). Right ones: a surname respelled ×3, a first
  name's capital ×2, a first name to the family's spelling ×3. **Change (all three are in the 11-01 entry,
  still not done):** never repair a word that is in the Romanian lexicon (fiule, creștină); never
  repair a common first name (Ioan, Michael, Nadia) into a different one; never cross sex (fratele →
  female name, sora → male name, or a man's name → a woman's).
- **Seen again (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): right names repaired into saved ones.** «Sorin Gafencu» (the guest, right in the transcript) → `names_fixed` Gafencu → **Galeancu** (saved: Mike Galeancu) ×2: 16:07:20 "brother Sorin **Galeancu** will present the Word", 16:34:26 "Sister Dana **Galeancu**"; 16:12:46 «fratele Mic» (Nick, the multilingual recogniser heard «Nic») → **Mike**. Names not in the list, each wrong: the groom Isaac heard «Ezec» → "**Ezekiel**" (17:01:12), «Aic» (17:06:57); the bride «Elbet / Elizabet / Elizabeth» mixed; «Halmy / Halmi / Hum» (the bride's family); «Naxville» (Nashville); 17:06:23 «Rog mirii să îngenuncheze» heard «miri» → "I ask **Miri** to kneel". **Change:** don't repair a capitalised word that differs from the saved name in a consonant (Gafencu / Galeancu: f/l, c/n) unless it is in today's list; don't repair a short word after «fratele» to a saved name the multilingual transcript disagrees with; for a wedding the operator adds the couple, their families and the guest speakers (Isaac, Elizabeth, Halmi, Sorin and Dana Gafencu, Nick) before the service. Effort: small.
- **Seen again after done (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P2): words repaired into names.** 11:15:11 «Cele mai multe **furturi**, spargeri» heard → «spargeri, **<saved surname>**,» → "Most break-ins, **<saved surname>**, happen at night" (a saved surname); 10:43:54 «un **lux** penticostal» (?) → "a Pentecostal **Lucas**"; 10:02:28 «**rog** pe fratele …» heard «**în loc** pe fratele» → "**in place of** brother [name]" (a person said to be replaced). **Change:** a saved surname repaired in only after fratele / sora or next to a first name; never inside a list of common nouns («spargeri, furturi, jafuri»). Effort: small.
- **Seen again after done (2026-12-27 evening, log `2026-12-27_174828`, Quality, P2): a common adjective repaired into a saved surname; the idea 28 entry of this evening blames the recogniser, but it was right.** 19:32:58 `ro` «era Palatul **Regal**» and `multi` «palatul regal» → `names_fixed` Regal → <saved surname> → "the Palace of **<saved surname>**". The 11-08 rule (never repair a lexicon word) did not stop it: check whether «regal» is missing from `data/lexicon/ro.txt` or a capital letter bypasses the look-up. Also 19:18:59 (paused, the prayer list) a surname → a saved nickname, though `multi` had the surname's ending: probably a different person. **Change:** the lexicon look-up ignores case; no repair when `ro` and `multi` agree on the word; a surname is never replaced by a nickname. Test on this line. Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) a word both recognisers wrote the same is only respelled, never changed into another name (names of the passage being read still are), and a surname never becomes a first name. Of 186 logged repairs, 74 were such words, nearly all wrong; ~35 wrong repairs gone in the logs replayed, 1 right one lost.

## 27. Bench on the corrected sermons: the translation work since Sat 10-24 14:00 made Quality worse — fixes 1-3 `done` (2026-10-26), gap to Sat 14:00 remains

- **Setup (2026-10-26):** br-random-1 (29 min, all corrected) + nelu-suciu (first 8 min corrected),
  5,588 words of corrected Romanian transcript, replayed through each checkpoint (`scripts/bench.py run --code`,
  gain 0, x3, no `--terms`). English translation judged blind (a model judge, A/B shuffled, ~20 s windows,
  against the corrected Romanian transcript; the decisive cases checked by hand). Two runs of the same code
  differ in 15 windows (the noise floor). Runs: `logs/bench/runs/cmp-*`.
- **Overall:** c10a191 (Sat 14:00) vs now: English translation 31 wins to 14 (47 ties; major 8–2) for the old
  code; Romanian transcript WER 5.85 % → 6.05 %.
- **By step.** For each step: in how many ~20 s windows the English translation got better or
  worse *because of that step* (blind judge; the rest no clear difference), and serious errors
  (wrong/reversed meaning, invented or vulgar words, dropped verses) the step fixed or introduced.
  Steps with fewer than ~20 differing windows are within the noise floor (15).
  | step | windows changed | better | worse | no clear diff. | serious fixed | serious introduced | verdict |
  |---|---|---|---|---|---|---|---|
  | guards + gate (76d320f, f886409) | 11 | – | – | – | – | – | no measurable effect |
  | **prompt (2c51583)** | 92 | 13 | **18** | 61 | 0 | **5** | **hurt** |
  | phrase holds (bd79bb2) | 35 | 3 | 2 | 30 | 1 | 0 | no effect (the first "hurt" was a windowing artifact, see below) |
  | **verse captions (17854ae)** | 24 | 4 | **9** | 11 | 0 | **3** | **hurt** |
  | names (de15ea2; no names given) | 17 | 1 | 3 | 13 | 0 | 0 | no measurable effect |
  | auto gain on (42e113d) | 71 | 18 | 14 | 39 | 3 | 3 | mixed; Romanian transcript +12 errors |
  | review fixes (1d7dd5a) | 16 | 3 | 8 | 5 | 1 | 1 | no measurable effect |
  | **Sunday fixes (6fc52e4)** | 73 | 10 | **14** | 49 | 1 | **2** | **hurt** (negation fallback) |
  | *all, Sat 14:00 → now* | 92 | 14 | **31** | 47 | 2 | **8** | **worse overall** |
- **Causes seen:**
  - Prompt: the previous translations pull Gemma along: «pierzi premiul ceresc» → "you **receive**
    the heavenly reward"; «Policar» → "**Paul**" (named just before); the older prompt fixed the
    recogniser's «mărește-necredință» to "increase our faith", the new one writes "increase our
    **unbelief**". The glossary row «Vicovu de Sus» (added with the prompt) is pulled in by the
    plain word «sus»: "it leads into **Vicovu de Sus**".
  - Phrase holds: content dropped or chopped at the holds: «fii credincios până la moarte»
    (Rev 2:10) and «dincolo de moartea asta Hristos ne așteaptă» missing.
  - Verse captions: the spliced published text breaks the sentence: "says, I I have fought the
    good I am exhausted", "you were with me my body and bring it into submission", 2 Tim 4:7 split
    "the good | fight." across captions (near matches at score 0.7–0.8 replace the speaker's words).
  - Negation fallback (3 uses, 2 bad): «frică sfântă, nu cumva să greșim» ("lest") → NLLB "**Holy
    shit**, let's not… lose this sport"; recognition slip «Vă nu salută» → "It does not greet you".
- **Change (in order of how much harm each fix removes for its effort):**
  (a) **Negation check:** treat "lest" / «nu cumva» as a negation, and stop the NLLB fallback from
  replacing Gemma's English translation over a negation mismatch alone (show Gemma's first
  answer). Removes "Holy shit" and "It does not greet you". Tiny; small risk: a genuinely dropped
  "not" stays dropped, as it did before Sunday.
  (b) **Prompt:** keep the previous *Romanian transcript* pieces as context but take out Gemma's
  previous *English translations*, and match multi-word glossary names only as a whole («sus» no
  longer pulls in «Vicovu de Sus»). Aims at "receive the reward", "Paul" for Polycarp,
  "unbelief". Small to change; must be benched, since previous translations also helped cut
  sentences read on.
  (c) **Verse captions:** use the published verse only when the whole piece is the verse and the
  match is strong (score ≥ 0.9); otherwise translate normally. Removes the broken splices
  ("I I have fought the good I am exhausted"). Small.
  (d) **Phrase holds:** find why a held piece sometimes never reaches the screen ("be faithful
  until death" missing) and make sure it always gets flushed. Needs investigation first.
  Re-bench each on these two sermons (blind A/B as above).
- **Windowing artifact (found 2026-10-26):** the first judging cut fixed 20 s windows and put each
  caption in the window of its midpoint; phrase holds make longer captions, so a caption landed in
  the next window and the one it started in looked "dropped". Re-judged with windows cut only
  where both runs have a caption boundary (`blind3.py` in that session): phrase holds 2 – 3 with 30
  ties, Sat 14:00 vs now still 31 – 17 (major 10 – 4). Fix (d) needed no code change.
- **Fixes done (2026-10-26):** (a) `guards.py`: "lest" is a negation; NLLB is asked only for numbers
  or a "not" the translation invented, never for a source "not" it lacks. (b) `translate.py`: the
  previous pieces go into the prompt as Romanian transcript only, not Gemma's English translations;
  `names.mentioned`: a name with a small word («Vicovu de Sus») only as a whole. (c) `verses.py`:
  the published verse only when the whole piece is the verse and the match is ≥ 0.85 (`shown`),
  held pieces translated. Plus `guards.split_ne`: «mărește-necredință» → «mărește-ne credință»
  (added after the bench run, not in it).
- **Result (blind, fair windows):** fixed vs now: **29 better, 19 worse, 52 same; serious errors
  7 fixed, 0 added** ("Holy shit", "It does not greet you", "Vicovu de Sus", "receive the reward"
  gone). Fixed vs Sat 14:00: 14 better, 30 worse, 56 same; serious 0 fixed, 4 added (garbled names
  Sandurcal/Destina, 1 Cor 9:27 garbled, "unbelief" — now repaired by `split_ne`). The rest of the
  gap is small wording slips; candidates: auto gain (Romanian transcript +12 errors; the garbled
  names come with it) and the remaining prompt additions (idioms, notes, Scripture hint).
- **Variants (2026-10-26, fair windows; "fixed" = fixes a-c + `split_ne`):**
  | comparison | better | worse | same | serious fixed | serious added | Romanian transcript WER |
  |---|---|---|---|---|---|---|
  | fixed + auto gain off, vs fixed | 18 | 12 | 39 | 6 | 1 | 6.19 % → 5.94 % |
  | fixed without idioms/notes/Scripture hint, vs fixed | 7 | 12 | 26 | 0 | 2 | 6.19 % → 6.14 % |
  | fixed + auto gain off, vs Sat 14:00 | 11 | 21 | 69 | 2 | 2 | 5.85 % → 5.94 % |
  | (noise: fixed vs fixed rerun) | 8 | 9 | 27 | 1 | 1 | |
  Keep the prompt additions. Auto gain hurts on these recordings (clean, speech ≈ -28 dBFS at 0 dB):
  the garbled names, "Holy Mary", "the Bed of God" come with it. With auto gain off the serious
  errors are level with Sat 14:00; Saturday still reads slightly better in small wording (21 vs 11
  windows). Auto gain was chosen on the live feed of 10-24 (26 vs 21 of 52 known errors): before
  changing its default, bench it on a live recording (e.g. tonight's clips) too.

- **Auto gain stays on (decision 2026-10-26):** the services so far took the audio from every mic,
  crowd and room mics included, so the recogniser heard room reverb. From the next service the
  app gets its own feed: the speaking mics only, no effects, summed to one channel. Auto gain is
  judged again on a recording of that feed before its default changes.

## 28. Romanian recogniser mishears common sermon words — `partly done` (2026-11-09): evening words boosted + English loanwords kept; imanența / falimentul still misheard · 2026-11-15: «Christmas» → «Hristos» in Romanian; mărit să fie numele Lui, chipul lui Hristos, slava/slavei Domnului, pocăit/ă/i boosted · 2026-11-29 morning `partly done`: boosted și-a înnoit bunătatea, își înnoiește, nimicească, lovesc în nimeni, stăm în picioare, hrană tare, pocăință/pocăința, slăbănogul, în veac, Marți seara, colecta, chioșc, bun venit, Georgia, Atlanta + a context repair (`phrase_repair.py`: «înoit», «neimicească», «ocăința», «închisoare» after a verb of standing, «în viață» about God's mercy, «Mar sera», «hranatare / rana ta» by «lapte»); bench: misheard-word lines 3 + 1? → 12 of 16 right; recogniser WER on the corrected sermons 3.57 / 4.54 / 2.82 → 3.55 / 4.54 / 2.82 %, no right word changed in the logs or references (one reference slip «Fragi» → «Frați»); «certuri», «cec», «sanctuarul» tried and left out (no fix, WER a little worse), «prin cer», «sectorul», «corturi» still misheard · 2026-12-01 (11-29 evening): boosted inima/inimii dumitale, olog(ul), îți capeți vederea, împătrit, Satu Mare; repairs «Mari seara», «un ora» + number, «Francisurori», «inimidale», «o log», «scapeți vederea», «s-a cumpărat … cu Dumnezeu»; recogniser-only WER unchanged (luigi 3.55, br-random-1 4.54, nelu 2.82 %); bench: stt lines 1 + 3? → 4 + 2? of 7 · 2026-12-10 (12-06 evening): 6 repairs, Satu Mare out of the boost, an announced chapter's rare words in it · 2026-12-28: ~20 repairs and 13 boosts from the Christmas services

- **Evidence (2026-11-01 morning, Quality, log `2026-11-01_090734`; captions paused, so
  recognition only; marked in the recording):**
  - 09:09:31 «Și parcă nu e suficient **sângeri**, că doar au picat o treime d[in îngeri]»
    (meant «suficienți **îngeri**», enough angels: a third of the angels fell). The word
    boundary slid («suficienți îngeri» → «suficient sângeri») and the result means "bleed".
    09:08:53 the same word came out as «suficienți **înger**» (singular). Recogniser.
  - 09:09:34 «eu nu-l **sujesc** pe Dumnezeu» (slujesc, I serve): a non-word, a dropped «l».
  - **09:29:24, shown on the captions page: meaning reversed.** «și dragii mei, **nedejdea**, că
    rugăciunile noastre» (nădejdea, the hope) → "and my dear ones, **hopelessness**, that our
    prayers." A one-letter non-word, and Gemma read «ne-» as a negation. Marked. Worst kind:
    the opposite of what was said, in a sentence about hope.
    The near-miss repair only looks at today's names, so it doesn't fix this.
  - 09:34:46 (shown) «cu respect să vă **preocupați** locurile» (vă ocupați locurile, please
    take your seats; 09:16:50 heard it right) → "respect that you **care about the places**".
    A stock announcement worth a `CHURCH_PHRASES` row: «să vă ocupați locurile».
  - 10:00:27 (shown) «[Lăudat] **cântat** să fie numele lui Dumnezeu. **Pubiților**, și în
    această dimineață» → "let the name of God be sung. **To the people**, and on this morning."
    «Iubiților» (beloved, the usual address) lost its «I»; marked. Again 10:03:01 «cu lumea.
    **Pubiților!**» → "**To the public!**"; 10:43:47 the sermon opens with it → "to the public,
this morning": 4× today, systematic for this speaker. `CHURCH_PHRASES` row:
    «iubiților» / «preaiubiților».
  - 10:50:52 (shown) «să stăm **că mireți**» (smeriți, humble, most likely) → "to remain
    **watchful**": a non-word split in two, Gemma guessed. smerit/smeriți for the list.
  - 11:04:14 (shown, marked) «[umblarea noastră] **nepăsători**. Însă **înțelepți ne-ar
    socoti** Dumnezeu» (careless; but God would count us wise) → "**sinners**. However, it is
    wise for me to be, and this is also God's thought": «ne-ar socoti» heard «să-mi fi și
    aceasta nesocotește», then Gemma swapped «nepăsători» (careless) for "sinners".
  - 11:13:18 (shown, marked) «să mănânci Paștele cu **ucenicii** tăi» (Luke 22:15) heard
    «**șenicii**» → "to eat the Passover with **your children**"; 11:13:24 «te rog
    **cercetează** fiecare inimă» heard «**ce setează**» → "that every heart may be **set
    apart**". Both church words: ucenic/ucenicii, cercetează for the list.
  - 11:14:19 / 11:14:24 (shown, marked) «lasă peste noi, o, Doamne, **duh de pocăință**» (a spirit
    of repentance) heard «du de **păcăliți** / **păcăliță**» → "the fruit of **the sinners**" |
    "sinners.": pocăință (repentance) for the list, a core word in this church.
  - 11:18:56 / 11:19:04 (shown) «va duce **rodul viței**» heard as one word «**Rodoviței**» →
    "the wine" (a guess), then «**Rulviței**» → "will bring **the Rulviței**" (left as is).
    «rodul viței» (fruit of the vine) for `CHURCH_PHRASES`; it comes every communion Sunday.
  - 10:23:21-10:23:29 (shown, marked): English words inside Romanian announcements, «va avea
    loc un **fundraiser, bake sale**, prăjituri, dulciuri… **bake sale**-ul va avea loc în sala de
    gimnastică» → "**Fraser Bell**, cookies, sweets…", "**Basel** will take place in the
    gymnasium". The Romanian recogniser spells English loanwords by ear. Common ones in this
    church (fundraiser, bake sale, youth, worship…) could go in `CHURCH_PHRASES` / Names & words
    so the decoder can write them, and a glossary row keeps them in English.
    More, 10:25:46-10:26:28 (marked): «Samaritan's Purse, Operation Christmas Child,
    shoebox-urile» → «**Samar and Spars**», «Sammartin Spurs, Aroon Christos Child, acel Shub
    axes» (dropped from the English entirely), «**șubbax** / Subbax» → "this **shubbax**";
    «sunt în B3, în **hallway**» → «în Bet 3, în **Hollywoy**» → "in **Hollywood**". And the
    loan figure (idea 5): «…[suma] de euro» | «**dolari.**» — the currency came in the next
    piece, so the screen said euros, then "dollars.".
- **More evidence (2026-11-01 morning, same log, P1): what the English said for these.**
  09:09:31 «nu e suficient **sângeri**, că doar au picat o treime din cer» (enough angels: a third
  fell from heaven) was captioned "it is as if **His blood is not enough**, that only a third of
  **the blood** has fallen from heaven": invented doctrine, the worst line of the service. Also
  09:25:59 «eu am dus **alăturile** Bisericii pretutindeni» (likely «salutările», I carried the
  church's greetings everywhere) → "I have traveled **the sidelines** of the Church"; 09:22:26
  «**einerarul**» (itinerariul) → "**the honor** I have received"; 09:28:13 «și **selește**» (se
  veselește, rejoices) → "and **holy**"; 10:24:49 «rugăciunea cu **măslinul**» → "the prayer with
  **the olive**" (unclear; check the clip). For the boost list: salutările, itinerariul,
  se veselește.
- **Change:** (a) add the sermon vocabulary that comes out wrong (îngeri/îngerii, nădejde, slujesc/
  slujim/slujire, …) to `engine.CHURCH_PHRASES`, the same boost the stock church phrases get;
  (b) widen the near-miss repair to a short list of church words for non-word tokens only
  (sujesc → slujesc), never for real words (idea 26's lesson).
- **Effort:** (a) tiny, bench on the marked clip and the corrected sermons for WER; (b) small.
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P2): 9 church words misheard,
  each a wrong English line** (plus two heard right and still wrong: 11:51:28 Matt 12:34 «din **prisosul**
  inimii» → "the **prison** of the heart", and 11:48:38 «iubiților» → "**lovers**" inside the Jer 6:19
  splice; rows for idea 9). 11:50:10 «cerul **slavei**» → "the heaven of **slaves**";
  11:57:56 «**Preaiubiților**» → «Preaibiților» → "**For the prophets**"; 11:55:18 «naufragiaseră» → «n-au fragiaseră» →
  "were **not afraid**"; 11:35:46 «**Domnul** spunea» → «omul» → "**the man** said"; 11:15:03 «corul» →
  «corpul» → "the **body** of the church"; 09:24:03 «Iehova» → «Șehova» → "**the Word of** God";
  09:28:05 «**mlădiță**» → «cam lădiță» → "but **a limited one**"; 09:11:05 «viță» → «vită» → "a **cow**"
  (and 09:11:07 "a fruitful cow" carried on); 11:42:48 «procrastinarea» → «prora» → "the **rudder**".
  For `CHURCH_PHRASES`: preaiubiților, iubiților, cerul slavei, prisosul inimii, corul bisericii,
  Iehova, mlădiță, viță roditoare, să vă ocupați locurile (09:07:28 «să ocupăm lucrurile» again).
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P2): church and sermon words misheard, each a wrong English line.** 18:56:25
  «**împărăția** lui Dumnezeu» → «împărțirea» → "signs for **the division of God**"; 19:54:52 «**imanența** lui» →
  «Eminența» → "**His Eminence**" (19:53:25 heard it right: "His immanence"); 19:57:20 «**falimentul**» → «filamentul» →
  "**the thread**"; 19:57:12 «robiți și **învinși**» → «înviți» → "shaped and taught"; 18:12:23 «câteva **ore**» → «ori» →
  "a few **times**"; 18:56:57 «să aducem cauzele» → «**Sam și** cauze» → "**Sam and causes**"; 19:33:29-19:55:47 the
  sermon's word «**sintagmă**» heard «simptomă / simă / sma / st / substanta» ~15 times → "symptom", "veil", "shadow",
  "hypocrisy", "substance", "reality" (see new idea 36). For `CHURCH_PHRASES`: împărăția lui Dumnezeu, imanența,
  falimentul, robiți și învinși, sintagmă.
- **More evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, P1): English words inside Romanian, one reversed on screen.** 18:47:59-18:48:05 «avortul este
  considerat **Hellker** / **Helker**, este considerat Choice» (English *healthcare*) → "abortion is considered
  **legal**", then "**illegal**, it is considered a choice": the caption contradicts itself on abortion. Also 18:17:02
  «când îi aduceți la **Sandis**» (Sunday school) → "to Sandis"; 19:42:02 «să fii cu minte pe **bas**» (bus) → "in **the
  game**". **Change:** add healthcare, Sunday school, bus, outside to the English-loanword list (decoder boost +
  glossary keeps them in English, morning's done item); an unknown capitalised word next to «considerat» should go to
  the translator as unknown, not guessed. Effort: tiny.
- **Partly done 2026-11-09 (branch `fix/2026-11-08-evening`):** `CHURCH_PHRASES` + glossary: împărăția lui Dumnezeu, imanența, falimentul, robiți și învinși, sintagmă; healthcare, Sunday school, bus, outside kept in English. **Bench:** evening still wrong 21 → 20 («bas» → bus now uncertain instead of "the game"); imanența → "His Eminence" and falimentul → "the thread" still misheard (the boost isn't enough against a closer word; needs acoustic adaptation or a repair rule); WER luigi-mitoi 4.79 → 4.82 %, br-random-1 6.42 → 6.47 %, nelu-suciu 5.37 → 5.37 % (+1-2 words, noise); chrF++ 62.55 → 62.56; Gemma 0.64/1.05 s, recogniser 0.23/0.26 s.
- **More evidence (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): the recogniser's misses this Sunday, each a wrong line (details in the live notes below).** A speaker's catchphrase «**mărit să fie numele Lui în veci**» heard «mărească, ei sunt numele în veci» / «Măria că ei sunt…» ×6 (09:33:08 "great, they are the names forever", 09:35:54 "**Mary**, for that is the name forever", 09:37:52 "Increase, for they are the old names"); the sermon's key word «**chip**» (Col 1:15, image) → "what **a face**", "what **chip**", "this **chip** of Christ", "**the face** of Christ" (11:33:00, 11:33:39, 11:34:18, 12:01:30); «**slavei**» → "**the slave** of the Lord Jesus Christ" ×2 (09:59:09, 10:00:51); «**Hristos**» → «Christmas» ×2 shown (09:10:19 "Christmas.", 11:29:00 "**Christmas is risen!**": the side effect of keeping English loanwords, 11-09); «**pocăit/pocăită**» → «păcălit» ×2 (10:55:45 "an old man who had been **deceived**", 11:02:22 "his wife was being **cheated on**"); 09:10:11 «aude» → "**dare**". English inside Romanian (guest pastor): 11:47:50 / 11:48:12 *fall in love* → "F. in **the lava**", "**the will of God**"; 11:49:31 *cheating* → "**citing**"; 09:51:11 *small sparks will kindle fire* → "Smalls Park, Will Kindle, fire." (shown as is); 09:52:17 *fail and destruction* → "Fal and Destruction". **Change:** «Christmas» is never kept in Romanian mode (→ «Hristos» unless «Crăciun» is near); `CHURCH_PHRASES`: mărit să fie numele Lui, chipul lui Hristos, slavei / slava Domnului, pocăit / pocăită / pocăiți (boost only; never rewrite «păcălit», idea 2's lesson); glossary chip (church) = image / likeness; English idioms a bilingual preacher uses (fall in love, cheating, fail) for the loanword list.
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P1): «Christmas» for Christ in both directions, after the morning fix.** RO→EN 18:50:44 «Christmas este tare» → "**Christmas** is powerful", 18:50:55 «Christmas a biruit moartea» → "**Christmas** is a victory over death" (the recogniser wrote «Cristos», the multilingual one «Hristos»; a later step made it «Christmas», so the fix that checks only the recogniser text never fired, see the live notes); EN→RO 19:45:47 "Christ's enemies" → «Dușmanii **Crăciunului**» (NLLB; 19:45:42 "Christ enemies" → «dușmanii lui Cristos» right). **Change:** run the Christmas → Hristos rule on the final source (after name repair, loanword keep and glossary), and «Cristos» → «Hristos» first; EN→RO post-edit: «Crăciun» only when the English said Christmas, "Christ's" → «lui Hristos».
- **More evidence (2026-11-15 evening, P1): church words and places misheard, each a wrong line, ~12.** «**untdelemn** (de rezervă)» (oil, the ten virgins) heard «un de lemn» / «un demn» ×5 (18:54:25 "a spare piece of **wood** in our lamp", 18:54:28 "this spare wood", 18:54:37 "beg for **a wood**", 18:54:40 "gather **a dignity**"; also in the morning); 18:40:36 «**neprihăniți**» heard «ne prihăniți» → "**you rebuke us**" (justified, righteous: a doctrine word); 18:49:10 «**norule**» → «nule» → "**null**"; 18:52:39 «din **Erevan**» → «din Ivan» → "from **Ivan**"; 18:34:19 «<state>» heard «<name>» again → "America, **who** is named <name>. | **She** is still a republican" (idea 2); 18:43:49 «să vă fraudeze **conturile**» (likely) → «acordurile» → "defraud your **agreements**"; 18:43:54 the English *bill* → «build» → "pay for a **build**"; 18:44:49 «dacă este în **puterea** noastră» (likely) → «în pag noastră» → "in our **page**"; 18:47:13 «care nu este **ales**, schimbat și votat» (likely) → «scris» → "someone who is not **written**"; 18:49:59 «freeri. free» (likely *freeways*). **Change:** `CHURCH_PHRASES`: untdelemn, untdelemn de rezervă, candela, neprihăniți / neprihănire; a non-word repair «un de lemn / un demn» near «candela» → «untdelemn»; Erevan and the guests' home state in the standing names list (idea 2).
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** «Christmas» in a Romanian piece is «Hristos» unless «Crăciun» is in it or the piece before ("Operation Christmas Child" kept); `CHURCH_PHRASES` + mărit să fie numele Lui, chipul lui Hristos, slava / slavei Domnului, pocăit / pocăită / pocăiți (boost only). **WER phrase by phrase** (the recogniser alone on the three corrected sermons, each phrase group added to the stock list): luigi-mitoi 5.25 %, br-random-1 6.87 %, nelu-suciu 6.78 % for the stock list and for every group and all of them (not one word changed; the replay's full-pipeline WER 4.82 / 6.49 / 5.37 % → 4.82 / 6.38 / 5.20 %). On this morning's audio the boost turns «păcăită / păcăliți» into «pocăită / pocăiți»; «mărit să fie numele Lui» needs weight 2 (one of three then right), which writes names into garbled audio, so it stays at 1; «slavei» and «chip» were heard right (their errors were translation, idea 9). **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). Still wrong 3 → 2: "Christ is risen!" now right; the catchphrase still "old names".
- **Seen again after done (2026-11-22 morning, log `2026-11-22_090956`, P1): «pocăit / penticostal» misheard 6×, two of them insults on screen; church words and loanwords ~14×.** 10:22:49 «suntem **penticostali**, suntem **pocăiți**» heard «pecostali, păcăliți» → "**we are hypocrites, we are sinners**"; 10:27:40 and 10:34:31 «trebuie să mă **pocăiesc**» heard «păcălesc» → "I have to **deceive myself**"; 11:19:16 / 11:19:57 «penticostalii» → "**through Nicostale**", "in **Nicostal**"; 10:27:36 «fratele nostru, pocăi[t]» → "**Pocăi**". «untdelemn» heard «un de lemn / un demn» 3× (10:29:15 "a little bottle **of wood**", 10:29:29 "anointing **with a gentleman**", 10:30:09 "**a wooden stick**"; 11-15 evening too); «Thanksgiving» 4× (11:05:31 "with **Florica**", 11:05:32 "never been to **Georgia**", 11:05:44 "**testing the waters**", 11:13:37 "**as a habit**"); shoebox / Samaritan's Purse / Operation Christmas Child (10:39:01-17 "**The Sun and Per, Aon Christ Sal**", "**Purse 3**"; same as 11-08 and 11-01); 11:27:49 «ICU» → "**in Asia**"; 11:24:53 «acordeonul» → "with chords", «ne închinăm» heard «ne chinăm» → "**labor for** the Lord"; 10:35:24 «Olar» → "the great **O.**", «Ieremia» dropped; 11:09:44 «merită slava» heard «merge de slaba» → "He comes from **a place of humility**"; 10:31:56 «casă» → "**a large tax**"; 10:11:28 «un pic» → "**a pen**". **Change:** a narrow repair after «suntem / să mă / m-am» for pocăiți / pocăiesc / penticostali (never the reverse, the 11-15 wordplay rule stands); boost untdelemn, Thanksgiving(-ul), ICU, acordeon(ul), Olar(ului), Ieremia, merită slava, să ne închinăm, un pic; a standing "today's words" list for the shoebox drive (idea 2); prompt: a broken word gets [?] or is dropped, never replaced by an insult.
- **More evidence (2026-11-22 evening, log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown, P1): words split or misheard so the meaning flips, ~12.** 16:52:14 «ca să fie **ilegală**, ca să fie binecuvântată de Dumnezeu» (the multilingual recogniser: «ideală»; legală) → "so that it may be **illegal**" (a marriage); 16:15:37 «ca niște **mie** în mijlocul lupilor» (miei, Matt 10:16) → "like **me** in the midst of wolves"; «să te **însori**» split «în sori / în soare» ×2 → 16:05:30 "don't you have plans for **the evening**", 16:05:39 "only death will still **put you in the sun**"; 17:05:43 the vow question «Te mai **întreb** până când vrei…» heard «întrebi» → "**You may ask yourself** until you want to remain"; «**cutare**» (so-and-so) split «cu tare» ×4 → "harshly" (16:25:58), "a car **in cash**" (16:23:00), "a tragedy" (16:17:31); 16:30:05 «biruitorul» heard «piruiorul» → "**the groom**" (16:30:13 "the Savior"); 17:06:23 «mirii» → «miri» → "Miri". **Change:** `CHURCH_PHRASES`: însori / însoară / însurat, cutare, ca niște miei în mijlocul lupilor, mirii, biruitorul, te mai întreb; a repair for «în sori / în soare» after «să te / te mai / să mă» → «însori / însoară» and «cu tare» before a noun or after «familia / mașina» → «cutare»; when the two recognisers disagree on a word and one reading is the other's negation-prefixed form (ilegală / legală / ideală, ne- / in-), hold for the guard (idea 5) instead of translating the negative. Effort: small.
- **More evidence (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): misheard words that flip the meaning, ~30, worst in the exhortation on church unity** (details in the live notes of 2026-11-29). 10:03:48 «Dumnezeu și-a **înnoit** bunătatea» heard «înoit» → "God has **exhausted** His goodness"; 10:03:53 «N-a spus că vrea să **nimicească** biserica» heard «neimicească» → "He said that he wants to **defile** the church"; 10:02:52 «nu lovesc în nimeni» heard «mă lovesc» → "I don't **love** anyone"; 09:21:42 «stăm **în picioare**» → «închisoare» → "as we are **in prison**"; 10:32:37-56 «hrană tare» ×5 → "your **wound**", "**chewing**"; 11:50:59 «**pocăința**» heard «ocăința» → "**obedience**"; 11:50:11 «slăbănogului» (the paralytic, Mt 9) → "the **weakness**", «sănogul» dropped; «în veac» heard «în viață» 3× (09:35:59, 09:36:59, 09:59:43); «Marți seara» → «Mar sera / Marsera» 2× → "But sir", "in the evening"; «certuri» → «corturi» → "in tents"; «colecta» → «corecta» 2× → "do it **correctly**"; «prin cec» → «prin cer» → "through **heaven**"; «sanctuarul» → «sectorul» 3× → "church **sector**"; «chioșc» → "crack", "Chios"; 10:30:42 «Bun venit» → «Bun, veniți» → "Good, come". **Change:** `CHURCH_PHRASES` boost: și-a înnoit bunătatea, își înnoiește, nimicească, lovesc în nimeni, stăm în picioare, hrană tare, pocăința, slăbănogul, în veac, Marți seara, certuri, colecta, cec, sanctuarul, chioșc, bun venit; a repair rule for the two boosts that have not been enough before (a near word that is in the boost list and fits the bigram). Effort: small.
- **Seen again after done (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): «Marți seara» lost again the same day, and near-misses that flip the meaning, ~9.** 19:16:08 «**Marți** seara… ne întâlnim aici pentru rugăciune, la ora 7:30» heard «Mari seara» → "**Tonight**, with the help of the Lord, we will meet here for prayer at 7:30" (the day of the prayer meeting wrong on screen; morning: «Mar sera», «Marsera»); 19:29:13 «când el **s-a comparat** direct cu Dumnezeu» heard «s-a cumpărat» → "when he **was bought directly by God**" (Job 42); 19:31:37 «în interiorul **inimii dumitale**» heard «inimidale» → "inside **the immediate**"; 19:45:05 «Domnul, **fraților și surorilor**» heard «Domnul Francisurori» → "**Mr. Francisurori**"; 19:30:01 «acest **olog**» (the lame man at the Beautiful gate) heard «o log» → "this is what it says there"; 19:25:35 «îți **capeți** vederea» heard «scapeți» → "you change your **vision**"; 19:39:48 «la ora 11» heard «un ora | 11» → "the conference ended **at one o'clock** | 11" (a wrong time on screen); 19:34:28 «dau **împătrit**» heard «dau în p.» → cut; 18:29:10 «Cere ce vrei» heard «Cerem». **Change:** `CHURCH_PHRASES`: Marți seara (proposed this morning, still open), s-a comparat cu, inima dumitale, fraților și surorilor, olog / ologul, îți capeți vederea, împătrit; repair «Mari seara» → «Marți seara» (Mari is not a day); «un ora» + number → «la ora». Effort: small.
- **Done 2026-12-01 (2026-11-29 evening):** `engine.CHURCH_PHRASES` + inima / inimii dumitale, olog, ologul, îți capeți vederea, împătrit, Satu Mare (Marți seara and fraților și surorilor were already in from the morning); «s-a comparat cu» tried and left out (it pulled «s-ar fi» to «s-a fi» and «s-au» to «s-a» in br-random-1, WER 4.54 → 4.58 %). `phrase_repair`: «Mari seara» (capitalised, or before rugăciune / ora / ne întâlnim) → Marți seara; «un ora» + number → «la ora»; «Fra…surori» → fraților și surorilor; «inimidale» → inimii dumitale; «acesta o log» → olog; «(îți) scapeți vederea» → capeți; «s-a cumpărat (direct) cu Dumnezeu / Domnul / el…» → s-a comparat. Recogniser-only WER unchanged: luigi-mitoi 3.55 %, br-random-1 4.54 %, nelu-suciu 2.82 %. Bench (clips): 4 + 2? of 7 right (base 1 + 3?); «olog» still lost (R04).
- **More evidence (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P1): misheard words become Bible names, books or the opposite.** 09:41:09 «Preaiubiților» heard «reviților» → "**Leviticus**"; 11:14:34 «inspiră lenea» heard «Lia» → "He inspires **Leah**" (11:12:53 «lenea» right); 09:34:53 «Isai, tatăl lui» (Jesse) → "**Isaiah**, his father"; 11:21:32 / 11:21:43 «pescari(i)» (the sermon's key word: fishers of men) heard «peșteri(i)» → "the **caves**", "Good **preachers**"; 11:17:34 «din 24 Numeri» → "from 24 **names**"; 09:24:54 / 11:28:45 «Mărire să fie Domnului» heard «Mărie / Mări să fie Domnul» → "May the Lord be with everyone", "May it be the Lord"; 11:00:59 / 11:21:43 «mapamond» heard «mamapondu / mamaul» → "our mother"; 11:22:43-49 «cu duh de îndoială / slăbiciune / frică» heard «cu duc de» → "a **sense** of weakness / fear". **Change:** boost Mărire (să fie Domnului), pescar / pescari (de oameni), Numeri, Isai, mapamond, duh de frică; `phrase_repair`: «reviților» → «preaiubiților», «Mări(e) să fie Domnu(l)» → «Mărire să fie Domnului», «cu duc de» → «cu duh de»; translator guard (like idea 39): a Bible book or name in the English that the Romanian piece does not have → retry. Effort: small.
- **Seen again (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P2): boosted phrases forced in.** 09:54:31 «Fiul **Său**» written «Fiul **Satu**» again → "the Son" ("His" lost; 12-01 19:39:00, 21:20:56); «și-a înnoit» (boosted 11-29 with «bunătatea») inserted where it makes no sense: 11:16:25 «lecția părtășie **și-a înnoit**» → "the lesson of fellowship has renewed", 11:32:17 (paused) «harul pe care tu mi-l arăți **și-a înnoit** bunătatea ta». **Change:** «Satu» only before «Mare» (boost and repair); boost / repair «și-a înnoit» only as the whole «și-a înnoit bunătatea»; grep the logs for other boosted phrases that appear without their context. Effort: tiny.
- **More evidence (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1): the sermon's key phrase and Scripture words misheard.** 19:41:10 «bucuria **mântuirii**» (said ~25 times right) heard «bucuria **mândrii**» → "and **the joy of pride**" in the closing summary; 19:25:52 «Ne vestește» heard «**Nevestești**» → an invented "I feel a restlessness"; 19:26:29 «prins de război» heard «**prinț**»; 19:17:30 «ținutul de lângă mare» heard «**Țul**» → "**the peninsula** by the sea"; 19:19:58 «ne cerea lumea mai dragă» (garbled) → "when the world asked for something dearer"; 19:03:04 «Fiul **Său**» heard «Fiul **Satu**» again (the morning's word); 19:45:48 (paused) «păsurile noastre» heard «**păsările** noastre» → "our **birds**". **Change:** an announced passage's words (Is 61: prinșilor de război, nenorociților, slobozenia; Is 9: ținutul) join the boost like its names (idea 2); the sermon's outline phrases («bucuria mântuirii / eliberării / curățirii», said at 19:21:06-19:21:22) learned for the service; «Satu» after «Fiul» → «Său». Effort: small.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) repairs «Fiul Satu» → Său, «bucuria mândrii» → mântuirii, «bine cuvânta…» → binecuvânta…, «Nevestești», «prinț de război», «Țul de lângă mare»; "Satu Mare" out of the boost (it pulled «Său» to «Satu»; kept in the glossary); up to 6 rare words of an announced chapter boosted. 2 → 3 of 3. Pooled recogniser WER on the corrected sermons 4.10 → 4.10 %.
- **Seen again after done (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, P1): Scripture and church words, places and English loanwords misheard, ~10.** 11:45:26 «cele **5** pâinișoare» (John 6:9) heard «15» → "the **15** loaves" (shown); 11:37:13 «repetă» heard «Repta» (→ "Mr. Repta", idea 11; 11:57:47 again); 09:48:31 «South Carolina» heard «Sud-Colina» → "in **Sud-Colina**" (shown); 11:27:31-49 the missionary's places «Mombasa» → «Basa Kenya», «Mbasa», «Aa» (shown); 09:27:17 James 5:14 «ungându-l cu **untdelemn**» heard «după ce-l vor ajunge cu un lemn» → "anointing him with **a piece of wood**" (paused; «untdelemn» as wood also on 11-15); 09:38:28 the boosted «**și-a înnoit bunătatea**» put into an announcement («fratele Daniel Corduneanu ne va conduce…») → "brother Daniel Corduneanu **renewed the prayer of kindness**" (paused: the boost inserted the phrase). Before the fix (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, paused): 20:09:26 «spune **ologului** să se ridice» heard «omologului» → "He says to **the dead**, 'Rise'" (olog again, 11-29 evening); 20:21:58 «ne punea pe noi **pocăiții**» heard «păcăliți» → "they put us **sinners**" (meaning reversed); 20:25:31 / 20:25:40 «Thanksgiving» heard «Ts Ging» / «test ghi» → "before **Mr. Ts Ging**", "we have **a test**"; 20:23:08 «bârnă» heard «Briana» → "I was looking at **Briana**"; 21:05:33 «fratele Traian **Strâmbu**» → "brother Traian, **the drummer**" (the surname read as a word; the morning kept «Vasile Strâmbu»). **Change:** boost «untdelemn», «ologul / ologului», «pocăiții», «Thanksgiving», «South Carolina» (and Carolina in both recognisers); repairs «ajunge cu un lemn» → «unge cu untdelemn», «omologului» before «să se ridice» → «ologului», «păcăliți» after «pocăit» context, «mie milă» → «mi-e milă» (idea 45), a number before «pâini / pâinișoare» checked against the other recogniser; lower the weight of «și-a înnoit bunătatea» (or boost it only with «Domnul» / «în fiecare dimineață» near); a guest's places (Mombasa, Uganda towns) belong in today's names. Recogniser WER on the corrected sermons before / after. **Effort:** small.
- **Seen again after done (2026-12-13 evening, log `2026-12-13_182923`, Quality, P1): Scripture and story words misheard, each a wrong line, ~12.** Shown: 18:54:36 Mt 2:2 «au venit să **I se închine**» heard «să-i închis» → "came **to shut it in**"; 19:35:22 Luke 16 «ajunge acest bogat **în chin**, în foc» heard «închin» → "**bows** in the fire"; 19:34:29 «să **pribegească** în pustie 40 de ani» heard «privescă» → "they had to **look upon** the wilderness"; 18:48:47 «**în versetul 2**… pentru Moise» heard «Universetul 2» → "with **the Universe 2**"; 18:52:45 «**Numeri** capitolul 24» heard «nu merg» → "**do not go** to chapter 24"; 18:50:32 «avem **cântarul**» (the scales) → "we have **the song**"; 18:54:48 «a venit la **ai săi**» heard «la I.» → "came to **I.**"; 19:21:11 «botezați în **nor** și în mare» heard «în N» → "in the sea, in the sea"; 19:38:09 «să vindece **un olog**» heard «un loc» → "heal **a place**" (olog again); 19:33:43 «**conjunctură**» heard «cojocură» → "**a game**"; 19:46:57 «plin de **îndurare**» heard «durere» → "full of **sorrow**"; 19:37:41 John 21:25 «n-ar încăpea în cărți» garbled. Paused (announcements): 19:08:46 "Fellowship Dinner" → «Fallohip Danner»; 19:09:35 "PRC Brass Band" → "**PM**, Preas Band" and 19:10:00 «bras» → "**choir**"; 19:10:14 / 19:10:30 "Christmas Play" → «s-a descus Play» → "there will be **a discussion**". **Change:** boost «să I se închine», «în chin», «pribegească», «în versetul», «Numeri», «în nor și în mare», «conjunctură», «îndurare»; repair «Universetul» → «în versetul», «nu merg capitolul» → «Numeri capitolul»; the church's own event names (Fellowship Dinner, PRC Brass Band, Christmas Play) in the English loanwords list. Recogniser WER on the corrected sermons before / after. **Effort:** small.
- **Done 2026-12-14 (2026-12-13 evening):** (branch `fix/2026-12-13-evening`, before → after on the recording 18:20-19:56, Quality, errors in `logs/bench/errors_2026-12-13-evening.json`) `engine.CHURCH_PHRASES` + să I se închine, în chin, pribegească, în versetul, în nor și în mare, conjunctură, îndurare, biserica primară (lower case: a capital one made every «biserica» «Biserica»), Fellowship Dinner, PRC Brass Band, Christmas Play; «Numeri» tried and left out (it put an «în» into nelu-suciu, 2.82 → 2.91 %). `phrase_repair`: «Universetul» → în versetul, «nu merg capitolul» → Numeri capitolul, «închin în foc» → în chin, «privescă» → pribegească, «cojocură» → conjunctură, «în N, în mare» → în nor și în mare, «răvă» → greu. 1 + 1? → 5 + 2? of 8; E32 «îndurare» still heard «durere». Recogniser-only WER on the corrected sermons unchanged: luigi-mitoi 3.40 %, br-random-1 5.50 %, nelu-suciu 2.82 %.
- **Seen again after done (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P1): misheard words that change Scripture or doctrine.** 10:38:28 «Nu legea este **de vină**» (the law is not to blame) heard «divină» → "The Law is **not divine**"; 10:35:10 «a luat un chip de **rob**» heard «chip de **rău**» → "He had to take **the likeness of evil**"; 10:35:25 «**Învățați** de la mine, căci Eu sunt **blând** și smerit» (Mt 11:29) heard «înțați… blind» → "**Laugh at me, for I am blind** and humble"; 10:26:01 «sfat Domnului» → "advice to **the gentleman**" (the translator, not the recogniser); «Fiul **Său**» now heard «Fiul **Samu**» 8 times (10:21:07 «Duhul Fiului Samu», 10:24:00, 10:24:22, 10:26:19, 10:28:13, 10:29:14, 10:29:31, 10:37:37): the 12-10 repair covers only «Satu»; «Christmas Eve / Christmas Concert» in the announcements heard «Hristos IV / Hristos Concert» → "which is **Christ IV**", "that **Christ Concert**" (10:57:05-10:57:12; as on 11-15). **Change:** `phrase_repair` «Fiul / Fiului + Sa?mu / Satu / Sau» → Său; «chip de rău» → «chip de rob»; «înțați de la mine» → «învățați de la mine», «blind și smerit» → «blând și smerit»; boost «de vină» after «nu (este)»; «Hristos IV / Hristos Concert / Hristos Play» → Christmas Eve / Concert / Play; Gemma rule: «Domnului» is never "the gentleman". Effort: small.
- **More evidence (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, P2): English words and names in Romanian announcements.** 19:54:14 (shown) «vă dorim… **un merit Hristos**, și apoi **Happy Halds**» (a Merry Christmas and then Happy Holidays) → "**merit of Christ**, and then Happy Holidays"; 19:54:25 (shown) «El este și va rămânea **sărbătoritul** nostru» → "our **celebration**" (the One we celebrate). Paused: 18:09:13 «glasul copiilor se unește cu **al îngerilor**» heard «algerilor» → "the **adults**"; 19:52:11 «…să-l însoțim pe fratele **[first]**» heard «fratele **Duhul**» → "brother **Duhul**" ([first] [surname] was named 18 s before, 19:51:53); 18:55:54 / 18:55:59 «familia [surname], [first] și. / [first], fata lor [first]» → the second first name dropped; 19:48:01 «în **gym lobby**» heard «Jim Laby» → "in Jim Laby, in the gym"; 19:48:28 «**ajunul** nașterii Domnului» → "the **Advent** of the birth" (Christmas Eve). **Change:** boost / repair «Merry Christmas» and «Happy Holidays» in Romanian speech (as «Christmas» → Hristos was handled 11-15: here the English phrase should be kept, "Merry Christmas"); a `phrase_repair` «merit Hristos» → «Merry Christmas»; a name said by the leader in the last minute repaired in after «fratele» («Duhul» is never a person); glossary rows sărbătoritul = the One we celebrate, ajunul Crăciunului / ajunul nașterii Domnului = Christmas Eve, gym lobby kept. Effort: small.
- **Seen again (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P1): common words one letter off, and the translator invents a meaning.** 11:22:03 «slava pe care au experimentat-o **buricii** și părinții noștri» (bunicii, grandparents) → "the glory that **the donkeys** and our parents experienced"; 11:17:28 «**Ftele** tău, va învia!» (Fratele; John 11:23) → "Your **son** will rise!"; 11:10:21 «bșug / berșug», 11:08:54 «beșugul» (belșug, the sermon's key word); 11:08:13 «în **Sam**» (Psalmi); 09:47:55 «să-i **votez** cu Duhul Sfânt» (botezi); 09:08:59 «**stânga** mea» (stânca, Ps 18:2); 09:10:46 «locașul **Suceava** Sf…» (Său cel Sfânt); 10:52:50 «intona **unim**» (un imn); 11:25:16 «Există un **duc** de amânare?» (duh) → "Is there a **duke** of procrastination?". 11:46:58 «te mai apucă duhul de **hârtie**» (cârtire) → "a spirit of **paper**"; 11:49:08 «Noi toți suntem **reci**, așa trăiau rege» (regi, said right 8 s before) → "We are all **cold**"; 11:47:35 «i-au spus de **Iris**» (Elisei, named right 8 s earlier), 11:46:41 «**Iași**, zice, zilele mele… puține, rele» (Iacov, Gen 47:9). Worst: 11:28:14 «ești la **viol**, aștepți să ajungi repede» (ești la avion; the English recogniser heard «la avion») → "you are at a crossroads" by luck, not "rape": «viol» in a sermon should take the other recogniser's word, and EN output be checked by the word filter. **Change:** boost «un duh de», cârtire, bunicii, belșug(ul), îmbelșugat, să-i botezi, stânca mea, un imn, Psalmi; context repairs for those that are never right («buricii și părinții», «ftele», «votez cu Duhul Sfânt», «locașul Suceava»). Effort: small.
- **More evidence (2026-12-24 / 2026-12-25 evenings, log `2026-12-24_164540`, Quality, installed app, P1): misheard words, each a wrong line, ~8.** «**mânie**» heard «mie» 3× in the point about God's wrath (17:57:01-17:57:23, "1000 futures of God"; idea 5 has the guard's part; the same word on 10-25 evening); 17:48:59 «dincolo de **iesle**» heard «Ile» → "Christ looked beyond **Elijah**"; 17:48:11 «să pună pe **screenuri**» heard «scrinuri» → "put a verse… **on the caskets**"; 12-25 18:58:43 «**Atalia** a devenit împărăteasă» heard «Natalia» → "when **Natalia** became empress"; 18:56:20 «îl trimite pe **Isaia**» heard «Isaac» → "the Lord sends **Isaac**… to Ahaz" (Isaiah 7 announced); 19:05:33 «să ne izbăvească de la **înec**» (likely) heard «nec» → "from **oppression**… from **ignorance**". And 12-27 09:48:23 (paused, a prayer) «căci **Tu** ești tatăl nostru» heard «căci nu ești» → "for You are **not our father**". **Change:** boost «mânia lui Dumnezeu», «o mânie (viitoare / veșnică / prezentă)», «iesle / dincolo de iesle», Atalia; `phrase_repair`: «căci nu ești tatăl / Dumnezeul nostru» → «căci Tu ești», «pe scrinuri» → «pe ecrane»; an announced book's prophet (Isaia 7) preferred over a near name (Isaac). Effort: small.
- **More evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, P2): misheard words, two talks.** 18:41:11 «dar **mă agăț, mă prind de credincioșia Ta**» heard «măgăți, mă prinde de credincioși și-a ta» → "it warns me, it catches me by the faithful ones of Yours"; 18:46:56 «[cel] rău ne dă târcoale, **împotriviți-vă lui** în credință» heard «împotriviți-vălui» → "Even if **He** gives us a hard time, resist the **tide**" (the devil became God; next line "He no longer visits us"); 18:45:28 «îndrăzniți, **Eu am biruit** lumea» heard «îndrăzniți au biruit» → "**the overcomers** have overcome the world" (John 16:33 not matched); 18:38:27 «**Le înnoiește** în fiecare dimineață» heard «Lennoiește» → dropped; 18:50:29 «**temerile**» heard «temele» → "my foundations"; 18:34:43 «în **Eden**» heard «Ed.»; 19:32:42 «Palatul **regal**» heard «Recalo» → "the Palace of **<saved surname>**" (name made up). 19:38:46 «în localitatea **Lawrenceville**» (likely) heard «Lorenzil» → "the town of **Lorenzil**": the town is on the English places list (`keywords_en.txt`), which is not boosted for the Romanian recogniser. Translator, source right: 18:51:01 «biserica trebuie **să se roage**» → "must **be careful**"; 18:50:39 «ne **supărăm**» → "we are **surprised**"; 19:35:08 «ca **Zaheu**» → "like **Zechariah**" (Zacchaeus 40 s earlier); 19:40:15 «uită-te la **Haldei**, un popor iute… începe omul acesta să se **dumirească**» (Hab 1:6) → "look at **Egypt**, a swift people… begins to **tremble**". **Change:** `phrase_repair` «împotriviți-vălui» → «împotriviți-vă lui», «îndrăzniți(,) au biruit» → «îndrăzniți, Eu am biruit»; Zaheu = Zacchaeus and Haldei / haldeeni = Chaldeans in the fixed names; a se dumiri = to begin to understand; a check that «se roag-» in the source gives pray in the English. Effort: small.
- **More evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, P2): «binecuvântat / slăvit să fie **în** numele Lui», a phrase said every service.** Shown: 18:51:36 → "blessed be **in His name**", 18:53:13 → "Blessed be in His name.", 19:42:31 «slăviți să fie în numele Domnului» → "**let them be glorified** in the name of the Lord", 19:24:28 «vom lăuda în numele Domnului» → "we will praise **in** the name". `multi` had «numele» without «în» in 3 of the 4. The logs have «… să fie în numele» in 13 services since 10-25 (12-20 morning 6×, 12-24 / 25 5×); only some come out right. **Change:** `phrase_repair`: «(binecuvântat|slăvit|lăudat)(ă|i|e)? să fie în numele» → «… să fie numele», and «vom / să lăudăm în numele Domnului» → «numele Domnului» when `multi` has no «în»; "blessed be the name of the Lord". Also heard wrong: 18:44:44 «venind **în** lumea noastră» → «din» → "coming **from** our world"; 19:42:12 «entuziasmul **erupe**» → «e rupe» → "enthusiasm **is broken**". Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) Boosts, recogniser alone on the corrected sermons: 397 → 398 errors of 10,177 words (luigi 3.55, br-random-1 4.54 → 4.56, nelu 2.82 %), 12 misheard lines of the recordings right («mie veșnică» → mânie, «dincolo de Ile» → iesle, «buricii» → bunicii, «duc de amânare» → duh). Repairs on all logs: 52 lines changed, all read, all right. Boost «Atalia» left out (Natalia is a common name): a repair next to a queen instead.

## 29. The empty-phrase fallback let Portuguese through: «churrasco» in the communion prayer — `next`

- **Evidence (2026-11-01 11:14:30, log `2026-11-01_090734`, Best, shown on the captions page,
  marked):** during the prayer over the cup the Romanian recogniser returned nothing (`ro: ''`);
  the multilingual one (Parakeet) heard «**Tudo é sereia, Domne. Casa podemos fim para
  churrasco.**» (Portuguese), the source became «Casa podemos fim para churrasco.» and the
  caption was "**We can finish at the barbecue.**", in the middle of a communion prayer. Idea
  10's rule (accept the multilingual text in RO→EN unless it scores as English) let a third
  language through, and the confidence gate didn't stop it (the words are real, just not
  Romanian).
- **Change:** the fallback takes the multilingual text only when its words are mostly in the
  Romanian lexicon (the gate's `lexicon()["ro"]` share, the same test idea 17 uses for
  garbage), not merely "not English"; otherwise drop the piece (`empty_stt`). One short
  Romanian word (idea 10's «binecuvinteze.») still passes. Bench: idea 10's clip and this one.
- **Effort:** small (one condition in the fallback, two clips).

## 30. Quickest (NLLB) produces a sexual phrase the swear filter doesn't catch — `idea` — P1

- **Evidence (2026-10-30 rehearsal replay, log `2026-10-30_172815`, Quickest):** 17:28:42 «și pe
  tine o să te **pui**.» (a cut piece: "it will [rub off] on you too") → "and **you're gonna get
  laid**." The Best run of the same audio (log `2026-10-30_172253`, 17:23:22) said "it will
  also overwhelm you." Same family as idea 27's NLLB "Holy shit": NLLB on a cut Romanian
  fragment reaches for a colloquial English idiom. The swear list (commit 8cde0ea) is words,
  and "laid" is not one. Same run, harmless but silly: «vierul» → "The owl", «adevărata viză»
  → "the real visa", «rămâneți!» → "Stay, stay, stay, whoa, whoa!".
- **Change:** add multi-word phrases to the swear list (get laid, get some, screw…) and match
  them on the English caption; on a hit in Quickest, drop the line rather than mask a word.
- **Effort:** tiny (list + a test).
- **More evidence (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, English sermon by NLLB, shown, P1): an anatomical word on the Romanian screen.** 10:46:44 the English recogniser heard "and you set **testicle** to demonic attacks" (said: *susceptible*) → «Și tu ai pus **testiculul** la atacurile demonic». Also (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, Quickest 20:43-20:49, paused): 20:49:09 «Dumnezeu să aibă milă de ei» → "May **Allah** have mercy on them". **Change:** body / sexual words (testicle, testicul…) in the filter for both directions and both profiles: a caption with one is retranslated or the word dropped; "set testicle" → "susceptible" in the English near-miss repair; NLLB RO→EN output: Allah → God (Dumnezeu is never Allah in this church). Tests on both lines. **Effort:** tiny.

## 32. NLLB drops whole sentences from multi-sentence English pieces — `done` (2026-12-10)

- **Evidence:** idea 13, 2026-11-06, at least six times in one sermon, and they are often the
  words the point turns on: "**Pride.**" (20:41:30), "…**is obedience.**" (20:51:43), "**I speed up.**"
  (20:32:06), "**I'm using you. I'm showing my glory.**" (20:53:10), "**Sometimes it's our own
  foolishness.**" (20:30:28). `mt_truncated` was 0 for the whole service, and a check over the log
  for translations under half the source's length found none of them: most of the words survive,
  so neither flag sees it.
- **Change:** split a piece at sentence ends before NLLB and translate each sentence, joining the
  results. A length check alone will not catch this. Also strip um/uh first (idea 13).
- **Effort:** small. Time it on the machine bench (each sentence is its own NLLB call); replay
  the marked clips from `2026-11-06_195121`.
- **More evidence (2026-11-08 morning, log `2026-11-08_090143`, P1): 12 times in one English
  sermon, twice where it matters most.** 10:38:30 / 10:38:35 "I'm not talking about | **continuous
  abuse**. You need to seek help" → «nu vorbim despre asta.» | «Trebuie să cauți ajutor» (the abuse caveat
  gone: the sermon then reads as "forgive abuse"); 10:50:12 "**instead of** being open to the message" →
  «inima lor **era deschisă**» (reversed); 10:38:16 "that we may **continue to forgive**" → «să **ne ierte**»
  (that He forgive us); 09:48:02 "and distract them" → «**să-i distragem**» (we distract them, in a
  prayer); 10:49:06 "retribution on my | brothers" → «răzbunare **pe mine**»; 10:41:02 "I make | peace" →
  peace gone; 10:39:59 "I forgive him before | you ask" → «L-am iertat înainte»; 09:47:40 "Let us enter
  into this prayer and pray" → half dropped; single sentences dropped: 10:33:53 "wiped off.", 10:37:08
  "That's enough.", 10:53:52 "you got something coming", 10:37:21 "unforgiving servant?". Two causes: a
  sentence NLLB skips inside a piece, and a clause cut at a piece end that NLLB translates as complete.
  **Change:** split at sentence ends before NLLB, and carry the words after a piece's last sentence end
  into the next piece instead of translating a fragment.
- **More evidence (2026-11-15 evening, log `2026-11-15_175815`, EN→RO, P1): meaning reversed or invented at English piece cuts, ~7, three about sin, salvation or God.** 19:48:03 / 19:48:13 "in your life you're gonna have **power to sin** | **no more**." → «În viața ta vei avea **puterea de a păcătui**.» | «Nu mai e.» (the "no more" cut off: the caption promises power to sin); 19:55:39 / 19:55:43 "If you remain in your natural mind, your | **carnal mind, not renewing your mind**." → «**Nu reînnoiți-vă mintea.**» (an order not to renew your mind; "carnal mind" dropped); 20:06:29 / 20:06:36 "this church is gonna | **enter not** in the death. destiny but in the fullness" → «**Nu intra în moarte.**»; 19:46:02 "Your **god**, it's your appetites" (Phil 3:19) → «**Dumnezeule**, e din cauza apetitului»; 19:46:11 "You worship to your stomach" → «**Îți închină stomacul**» (your stomach worships you); 19:48:29 "a **Savior** from there" heard "a savor" → «un **miros** de acolo» (Phil 3:20; recogniser + no verse match); 20:09:27 "wherever their destination is they may reach there with God's protection" → «**Ei sunt cu ochii lui Dumnezeu.**» (invented); 19:25:38 "accept that good is good enough" heard "goods good" → «bunurile bune». **Change:** hold an English piece that ends on "power to [verb]" / "your" / "gonna" / "we" and join it with the next (the carry of idea 32 is still open); an EN→RO negation guard (idea 13's plan) would have caught «Nu reînnoiți-vă» and «Nu intra» (no "not"/"don't" governing the verb in the source); English verses matched to Cornilescu (Phil 3:18-20 was read at 19:21 and quoted all sermon).
- **More evidence (2026-12-06 evening, log `2026-12-06_175742`, Quality, EN→RO, P1): meaning lost at English piece cuts and a clause dropped, ~5.** 18:31:07 / 18:31:08 "He doesn't transform | the outside. He doesn't push the physical." → «**Nu se transformă.**» | «**În afară.** El nu împinge fizic.» (reads "He does not change. Outside."); 18:31:27 / 18:31:37 "We see that he had a | inward transformation" → «Vedem că el a avut **un**» | «transformare în interior»; 18:26:51 / 18:26:54 "Eve is presented with a false | ad of what life can be like" → «Eva este **prezentat** cu un fals» | «despre cum poate fi viața» (the "ad", the sermon's theme, lost); 18:34:14 "That's where | you and I need to show…" → «Acolo e unde» | «Noi doi trebuie…»; 18:52:34 "and may he go before us. and be the best form of advertising." → «Și să fie cea mai bună formă de publicitate.» ("may he go before us" dropped). **Change:** in English mode, never end a piece on an article (a / the / his), an auxiliary or a transitive verb with no object (hold like idea 35's Romanian holds); before NLLB split a piece at sentence ends and translate each (this idea's own change). Effort: small.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) most "lang" cuts came from a blank piece (a breath); it no longer closes an open English sentence. Also held on a trailing article / auxiliary, and NLLB's input split after a fake stop before "and / but / so". English captions under 5 words 12.4 → 10.2 %. "He doesn't transform" | "the outside" is still cut: a real 3 s pause.
- **Seen again after done (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, English sermon EN→RO, P2): English pieces cut mid-clause, ~7.** 19:22:05 / 19:22:10 "We tend to twist it due to uh maybe our limitations or maybe due | to sin in this world we make a mess of things" → «…sau poate datorită» | «**Să păcătuim** în această lume facem o mizerie de lucruri.» (reads "Let us sin in this world"); 19:21:29 / 19:21:39 "the piano pieces was a beautiful | picture and description…" → «Piesele de pian au fost frumoase.» | «imaginea și descrierea…»; 19:33:11 / 19:33:18 "the Lord says, I want to. | multiply your f family" → «vreau.» | «**Multiplicați-vă** familia f.» (imperative: "multiply yourselves"); 19:35:12 / 19:35:15 "I want to anoint you as. | king"; 19:22:12 / 19:22:19 "And God can | continues to work…"; 19:33:32 / 19:33:35 "Genesis chapter 12, verses 1. | 2, and 3"; 19:44:48 "This is the kind of Jesus that I want to be able to do. | invite you tonight…" (merged / cut wrongly). **Change:** hold an English piece that ends on "due", "as", "to", "want to", a modal ("can", "will"), "a" / "the" / "was a" or a verse list ("verses 1."); NLLB never sees the recogniser's stop at such an end. Effort: small.

## 33. `livectl monitor` shows only the Romanian while Hide is on — `idea`

- **Evidence (2026-11-01):** with `display.show_hidden` on, the translation is made and shown on the
  captions page, but the digest prints `paused: <source>` with no English, so monitoring missed
  the translations until the log was read by hand. Those before 09:27 were read only in review.
- **Change:** print the same RO / EN pair for `paused` phrases that have a translation, marked
  as hidden from ProPresenter. Effort: tiny.
- **Seen again (2026-12-01 evening, log `2026-12-01_192440`, installed app, Quality, all paused):**
  the digest again showed only 60 characters of Romanian per line and no English; the pairs were
  read live from the service log with a side script instead. Same change.

## Review of the 2026-11-01 and 2026-11-06 services

- **Sunday 2026-11-01** (`2026-11-01_090734`, 965 phrases, Best, Hide on throughout): recogniser 0.25 s,
  translation median 0.73 s RO→EN and 0.66 s EN→RO, first word on screen about 6 s (p90 under 10 s).
  Speech mostly RO (793 phrases) with 169 EN. Name repair fired 11 times, most of them wrong (idea
  26), with no names entered that day. Worst captions: "We can finish at the barbecue" in a
  communion prayer (idea 29); «sister» for a brother (idea 26); "hopelessness" for hope (idea 28).
- **Friday 2026-11-06** (`2026-11-06_195231` to `_205911`, 524 phrases, almost all EN→RO, installed
  app 0.1.2, the Amen fix not in it): translation median 0.60 s, first word 5.8 s (p90 9.6 s), no
  backlog. Input good (speech about -20 dB). Fluent overall. The problems are NLLB's (idea 32,
  «în jurul valorii de», word choice), and they support trying Gemma on EN→RO again on the bench.
- **More from reading the rest of Sunday (not seen live):**
  - 09:09:31 the marked «sângeri» line in full: "And it is as if **His blood** is not enough, that only
    **a third of the blood** has fallen from heaven" (idea 28: about the angels who fell).
  - 09:23:13 the town «Târgu Jiu» was repaired into **a surname from the saved names**, the place
    gone (idea 26: a place after «la» / «în» is not a person).
  - 09:10:42 Proverbs 29:25 «frica de oameni este **o cursă**» (a snare) → "is **a race**"; 11:31:31
    «**îndurarea** ta» (Your mercy) → "Your **endurance**"; 09:07:59 «**uităm** fața» (we forget) → "we
    **look at** the face" (the next piece had "forget the name" right). Rows: cursă, îndurare.
  - 11:33:49 «să nu lipsească din niciun **cort**» → "any tent": faithful, «cort» meant literally here.
- **More from Friday (not seen live):** 20:20:42 "We are ninety-two thousand away" (from a fundraising
  goal) → «Suntem la 92.000 de **kilometri**»; 20:20:25 "caroling practices" heard "**Carolyn**"; 20:50:52 a
  man's "I" again «frustrată». Amounts need a currency or goal in context: flag for the guard.
- **Do first, by what it costs on screen:** idea 29 (a third language), idea 26 (real names
  changed), idea 32 (the point of the sentence dropped), then the verse repeats in idea 3.
- **Redaction note:** this repository is public. Service evidence here uses placeholders for people,
  prayer requests, money and local places; the real text stays in the local logs and clips.

## Live notes, Sunday 2026-11-08 (installed app 0.1.3, Best, log `2026-11-08_090143`)

Monitoring joined at 09:51; 09:06-09:51 was read from the log afterwards (no recording before 09:51:38).

- **«vită» for «viță» spreads through the context (idea 28 + idea 4), shown:** 09:11:05 Psalm 128
  retold, «nevasta lui este ca o **vită**» (cow; meant «viță», vine) → "whose wife is like **a cow**";
  09:11:07 the next piece heard «viță roditoare» right, yet came out "**a fruitful cow**": Gemma
  carried its own previous wrong word forward. Same Psalm read three minutes earlier was right
  (verse match). Change: «viță roditoare» / «ca o viță» as a glossary + decoder-boost row, and
  when the previous pair's translation is a recogniser slip the current piece corrects, let the
  current source win (prompt line: "the source wins over your earlier translation").
- **Word meanings (idea 9 rows):** 09:08:04 «familiile care sunt **rânduite**, care sunt la rând»
  (scheduled, next on the list) → "who are being **persecuted**"; 09:28:05 «suntem chemați la
  **rodire**» (bearing fruit) → "to **be born**", 09:28:17 «aceasta este o rodire» → "this is **a birth**";
  09:23:26 «**închinarea** înseamnă să cauți ajutor» → "**humility** means" (worship; the speaker may
  have said «a cere», but «închinarea» is not humility). Rows: rânduit, rodire = bearing fruit.
- **Recogniser (idea 28):** 09:07:28 «să **ocupăm lucrurile**» (locurile, take our seats) → "take care of
  things" (the stock phrase again); 09:24:03 «**Șehova** Dumnezeu» (Iehova) → "**the Word of** God";
  09:27:05 «literatură **Cristina**» (creștină, Christian literature) → "**Cristina's** literature"
  (a person invented); 09:27:31 «de la **polar, Roma**» (plural) → "Rome"; 09:26:42-48 Luke 17:20-21
  («împărăția lui Dumnezeu nu vine în așa fel ca să izbească privirile») garbled → "will not strike
  it ... they are in joy": a verse by its words that the matcher missed.
- **EN → RO (idea 13 / 32):** 09:48:02 "[the enemy wants to attack] and distract them" → «și **să-i
  distragem** atenția» (we distract them: the subject flipped to us, in a prayer); 09:47:40 "Let us
  enter into this prayer and pray for our youth" → only «Să ne rugăm pentru tineretul nostru» (half
  dropped, idea 32); 09:42:29 "walk in the ways" → «să mergem **pe jos**» (on foot); 09:43:17 "And I
  and I booked" → «Și eu și cu mine» (a stutter translated); 09:42:46 "The blue the blueprint" →
  «**Albastrul**, planul»; 09:43:52 "nodding my head" → «Ținând din cap», "But I didn't" → «Dar n-am
  făcut-o» (literal); 09:43:43 "having Google translate" → «de a avea Google traduce».
  **No diacritics:** 09:43:13 «si am spus», 09:44:00 «si am inteles doar o fractiune»: NLLB sometimes
  writes plain ASCII; postedit should restore «și» and common words (idea 13's fix-up list).
  Stutters ("I I", "the blue the blueprint", "for for me") should be removed before NLLB.

### Rest of Sunday 2026-11-08 (seen live from 09:51, marked in `2026-11-08_095138.wav`)

Placeholders: `<child>`, `<parent>`, `<name>` for people; `<park>`, `<country>` for places; amounts left out.

- **Bible verse shown twice (idea 3), the most frequent visible fault today, 7+ times:** 10:30:46 Eph 4:32
  («…cum v-a iertat așa cum Dumnezeu ne-a iertat»), 10:34:25 Luke 7:47, 10:43:03 Eph 4:30 («pecetluiți…»
  twice), 10:45:19 John 8:11 (with a stray `”)` on screen), 11:42:56 Prov 27:18 ("…shall eat its fruit. **He** And
  there is…"), 11:48:29-43 Jer 6:19 + Prov 14:22 spliced ("And the Lord knows this" twice), 11:52:48 Luke 24:17,
  11:53:52 Luke 24:21, 11:58:37 Phil 4:6 ("Do not be anxious about anything, In nothing be anxious"). In EN→RO
  the Cornilescu verse is appended to NLLB's own translation of the same words; in RO→EN the WEB verse is
  spliced into the speaker's paraphrase mid-sentence. **Change:** when a verse is captioned, drop the
  piece's own translation of the matched span (EN→RO: the whole piece when the verse covers ≥ 70 % of it), and
  never splice into the middle of a sentence. **Priority: first.**
- **Name repair turned a real word into a name (idea 26), shown:** 11:04:07 «Tată, **Fiule** și Duhul Sfânt»
  (recogniser right) → repaired to «Tată, **<name>** și Duhul Sfânt» → "Father, **<name>** and the Holy Spirit". The
  name had been spoken in the welcome an hour earlier (the repair learns names from the service itself).
  «Fiul/Fiule» must never be repaired; better, idea 26's rule: a word that is in the Romanian lexicon is never
  replaced by a name.
- **EN → RO loses the words a sentence turns on at piece boundaries (idea 32, plus no context for NLLB):**
  10:38:25 "I'm not talking about | continuous abuse. You need to seek help" → «…nu vorbim despre asta. Trebuie
  să cauți ajutor» (**the abuse caveat gone**); 10:39:54 "I forgive him before | you ask" → «L-am iertat înainte»;
  10:40:53 "I make | peace" → peace gone; 10:49:01 "retribution on my | brothers" → «răzbunare pe mine»;
  10:55:29 "God was | proud of him" → «eram mândră de el»; 10:36:41 "this great | uh death [debt]" → «A fost
  grozav. Moartea…». Single dropped sentences: 10:33:47 "wiped off.", 10:36:58 "That's enough.", 10:53:42 "you got
  something coming", 10:37:25 "keep track?". **Change:** give NLLB the previous piece's unfinished tail (carry
  the words after the last sentence end into the next piece instead of translating a fragment), and split
  pieces at sentence ends (idea 32). Both directions: 11:54:19 «[nu] ca să-i dezamăgească, ci ca să-i
  trezească» → "so that they might be disappointed" (the «nu» stayed in the previous piece).
- **Meaning reversed or wrong on screen (RO→EN, Gemma):** 11:53:36 «îngrijorarea… **a stins** cea mai frumoasă
  speranță» → "**became** the most beautiful hope" (the sermon's point); 10:50:05 "instead of being open" → «inima
  lor era deschisă»; 11:47:59 «va birui… gândul lui Hristos» → "will conquer the mind of Christ"; 11:37:06 worry
  "plays with us" → "that is how **He** plays with us" (idea 11: capitalise only when the referent is God);
  11:40:30 «**Avea** nu slujire, ci multă slujire» → "Avea did not have a ministry" (a verb read as a name:
  idea 6, a capitalised word that is a common Romanian verb is not a name); 10:59:23 a rhetorical question
  shown as a statement ("the most important thing is for your child to become the president of America").
- **Recogniser (idea 28):** 11:35:40 «[D]omnul spunea» → «omul» → "When **the man** said"; 11:50:00 «cerul
  **slavei**» → "the heaven of **slaves**"; 11:51:16 «din **prisosul** inimii» (Matt 12:34) → "the **prison** of the
  heart"; 11:57:52 «**Preaiubiților**» → «Preaibiților» → "**For the prophets**" (and 11:48:34 «iubiților» merged
  into Jer 6:19 as "lovers"); 11:55:13 «naufragiaseră» → «n-au fragiaseră» → "were **not afraid**"; 11:42:38
  «procra[stinarea]» → «prora» → "the rudder"; 11:14:58 «corul» → «corpul» → "the body of the church"; 10:03:06
  «jertfa buzelor» → «abuzurilor». Stock words for the decoder boost (`engine.CHURCH_PHRASES`): preaiubiților,
  iubiților, slavei, prisosul inimii, corul, să vă ocupați locurile.
- **Numbers and dates (idea 5):** 11:06:26 «13-27 noiembrie» → "November **1327**"; 11:07:51 «noiembrie 21… 21» →
  "November **2021**"; 10:28:11 "between a hundred and hundred and fifty" → «între 100 și 100 și 50»; 11:51:31 «o
  sută și o mie de prieteni» → "100,000 friends"; 10:28:50 "fifty years on the path" → «am 50 de ani». A day-month
  range and a repeated day need their own rule before digits are glued.
- **Garbage shown (idea 17):** 10:19:07 song tail «[binec]uvintez acest copil» → "I am **winning** this child";
  10:26:56 "Post media, painting." (music); 10:29:18, 10:42:31, 10:52:04 a Romanian aside or false start in the
  English sermon («Găinile, Fages, Brad, Aurelio Ghems…», «Gaz, Grace Mercy…», «Următorul, Din World…»);
  10:58:00 "Oh, Singham. Mega Gy, Menor, Okingham," (the child's names, passed because the rest of the piece is
  clean Romanian: gate per clause, not per piece). One was caught (10:49:19 `mt_echo`).
- **Language switch (idea 12):** 10:27:07 the English sermon was heard by the Romanian recogniser for ~45 s
  (hidden at the time); 10:01:41 a Romanian reading was taken as English for a minute (hidden).
- **English words inside Romanian announcements:** "Samaritan's Purse … Operation Christmas Child shoeboxes"
  → "Ser Spars. Stens Spst, Aon Christmas Child, The Shubaks Ghes"; "hallway" → "Hollywood"; "loan" → "Lon";
  "first baby" → "Forst Baby"; "fundraiser" heard three ways. Add them to the saved names / glossary.
- **Glossary rows (idea 9):** fanfara = the brass band (twice "fanfare"); rodire = bearing fruit; rânduit =
  scheduled; viță roditoare = fruitful vine; alegeri = elections (here; came out "choices" twice); drept răspuns =
  in reply; lasă de dorit = leaves much to be desired; a stins = put out. EN→RO: ministry = slujire (not
  «minister»); vessel = vas (not «navă»); testimonies = mărturii; hanging on the cross = atârnat pe cruce; trial
  (hardship) = încercare (not «proces»); fortune = avere (not «noroc»); Job = Iov, Peter = Petru, Joseph = Iosif
  (NLLB left them in English several times).
- **NLLB small faults:** missing diacritics («si», «ierti», «vorbesti», «lipsiti»); «iertă» for «iartă»; um/uh kept;
  stutters translated; idioms literal ("see eye to eye", "on the hook", "take a toll" → «ne omoară pe toți»).
- **Child blessing names:** the family's names came out garbled several ways (entering them under Names &
  words before the service would have fixed most). Also «sora <name>» ran together into one word.
- **Tooling:** `livectl summary` now prints a `pp_health` event every 5 s (0.1.3): filter it out like idea 33.

### Review of Sunday 2026-11-08

- **Log `2026-11-08_090143`** (installed app 0.1.3, Best throughout, 09:01-12:02): 1480 phrases, 1094 captioned (630 RO,
  464 EN), 340 held by Hide. Translation median 0.9 s (p90 1.5), recogniser 0.3 s, first word on screen 6.2 s
  (p90 9.5; RO 6.5, EN 5.8). Input median −21 dB, auto gain −4..+15. A few "behind" alerts (9-11 s) were single
  slow phrases with no queue. Nothing crashed. The operator used Hide heavily (songs, readings, the blessing).
- **What to fix first, by how much it costs on screen:** (1) idea 3, verses doubled or spliced, 7+ times;
  (2) idea 26, never repair a lexicon word into a name ("Father, <name> and the Holy Spirit"); (3) EN→RO
  piece boundaries (carry the unfinished tail; idea 32), the abuse caveat lost; (4) dates and ranges (idea 5);
  (5) per-clause garbage gate (idea 17).
- **Done the same afternoon (not yet benched or seen in a service):** idea 26: a dictionary word or its case
  form («Fiule», «creștină») and the cue words are never repaired into a name, a heard first name only
  respelled (no Ioan → Ioana), a first name after «fratele» / «sora» keeps its sex (surnames in -a still
  repaired); idea 3: the speaker's words next to a captioned verse are dropped when 40 % of them are in the
  verse (no "anxious about anything, In nothing be anxious"); idea 5: days glued next to a month
  («noiembrie 1327» → «noiembrie 13-27», «noiembrie 2021» → «noiembrie 21» when the other recogniser heard 21);
  idea 32: NLLB translates an English piece sentence by sentence (one batch), without um/uh and stutters;
  idea 34: NLLB's subtitle dashes and invented replies stripped, a man's adjectives kept masculine, «si» → «și»;
  idea 9 / 28: the glossary rows and decoder-boost phrases above, the English announcement words as names.
  **Still open:** carrying a piece's unfinished tail into the next (idea 32), the per-clause garbage gate
  (idea 17), "a hundred and fifty" before NLLB, the source-wins prompt line (vită/viță).

## 34. NLLB invents subtitle dialogue on short English pieces: "why?" → «- De ce nu?» — `done` (2026-12-28)

- **Evidence (logs `2026-11-06_201604`, `2026-11-06_205911`, `2026-11-08_090143`, EN→RO, Best = NLLB, shown):**
  NLLB answers a short piece the way a film subtitle would, with a leading dash and words nobody said.
  2026-11-06 20:43:29 "why?" → «**- De ce nu?**» (why **not**?: reversed, in the sermon); 20:59:48 "…I saw
  some new faces here. <name>." → «…<name>. **Ce faci?**» (how are you?); 20:59:51 "Nice to meet you and raise
  your hand. All right." → «…**Bine, să mergem.**» (let's go); 20:59:40 "I don't know. Um" → «**- Nu știu. - Nu
  știu.**»; 21:00:06 «**- Poftim.**»; 20:55:05 «**- Tu ești?**». 2026-11-08 10:37:16 "that?" → «**- Asta? - Da.**»
  (an invented "Yes"); 10:34:41 «**- Puțin?**»; 10:35:20 «**- E imposibil.**». The dash and the extra
  sentence are the tell: the source has one short clause, the output has two speakers.
- **Change:** in `NLLBTranslator` post-edit: strip a leading "- " and a "- … - …" two-speaker shape;
  when the output has more sentences than the source, or a sentence with no counterpart (Da, Ce faci,
  să mergem), retranslate the piece with the previous piece's tail (idea 32) or drop the extra sentence;
  don't send a 1-2 word English piece ("why?", "that?") to NLLB alone: hold it for the next piece (the
  EN→RO `hold_min_words`). Test: the pairs above as cases.
- **Effort:** small (post-edit + hold + tests); bench EN→RO on the Friday clips.
- **More evidence (2026-12-22 evening, log `2026-12-22_191908`, a choir rehearsal, EN→RO, P2): NLLB still adds "let's go", "it's all right" and "no, no" to one-word replies, ~25× in one evening.** "Okay." → «**Bine, să mergem.**» 13× (20:16:27, 20:44:05, 20:59:43 …; 12-24 16:47:31 again); "Yeah." → «Da, **e în regulă**.» 7×; "No." → «Nu, **nu**.»; "Yeah?" → «Da, **nu**.» (20:44:02); "Oh." → «Oh, **nu**.» (20:47:44); "Christ alone." → «**Sfântul** Hristos.» (20:58:20); 20:44:01 "I feel like you guys are cutting short" → «Am impresia că **nu sunteți în stare** să faceți asta» (that you are not capable of it). In a sermon: 12-25 17:54:50 "Maria. I want to choose you" → «Maria, **nu**. Vreau să te aleg». The guard flagged 6 of these and kept the first answer. **Change:** a fixed table for one-word replies before NLLB (Okay = Bine, Yeah / Yes = Da, No = Nu, Oh = Oh, All right = Bine, Amen = Amin), also when they open a longer piece; «să mergem» / «e în regulă» / a second «nu» dropped when the English has no such words. Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) one-word replies have fixed answers and dialogue NLLB adds (a dash, a second sentence) is dropped. The replays: «Doamne!», «Nu, nu.», «Bine, să mergem.», «Da, e în regulă.» for "Jesus.", "No.", "Okay.", "Yeah." are gone, and "now why did he do this?" is translated again.

## Live notes, Sunday evening 2026-11-08 (`logs/services/2026-11-08_173244.jsonl`, clone run, no recording)

Captions mostly on Hide during readings and songs; notes from the captioned stretches.

- **Reversed meanings (top problem tonight):**
  - 18:44:05 «ne place, nu-i așa?» → "it's hard, isn't it?" (previous line's "too difficult" leaked in).
  - 18:47:54-59 «avortul este considerat Hellker / Helker» (English *healthcare*) → "legal", then "illegal":
    the caption contradicts itself. English word inside Romanian (see «Sandis» = Sunday School, «outside»).
  - 18:54:57-55:01 «prețul. / n-are valoare» split at the boundary → "the price. / have value" (negation lost).
  - 18:55:01 «n-a putut nici măcar să-l jelească» → "couldn't even help her" (mourn).
- **Idioms / glossary rows:** «între gratii» → "among the graces" (behind bars); «ca și părinți / ca și tați»
  → "just as parents" ×3 (= *as* parents: role, not comparison); «mi-am pironit ochii» → "squinted" (fixed my
  eyes); «și gata» → "to prepare" (and that's it); «Nu-i așa» → "It is so" (isn't it?); «am rămas așa» → "I was
  left like that" (it stuck with me); «să nu le mai luăm și pe celelalte» (not to mention the rest); «un vas de
  lucru» → "a vessel of work"; «cauze» → "causes" (prayer requests); «fanfara va intona un imn» heard as «ffara…
  im» → "ffara will sing" (brass band will play); «Iată ce spune Isaia» → "Behold, what Isaiah says" (keep
  "Behold" for the verse only); «omule, nu te duce» → "man does not take you".
- **Person / subject:** «lăsam microfonul, plecam la mama» → "we would leave… the mother's bench" (I, my mom);
  «ca să-l / cunoști pe Hristos» split → "that I may know Christ"; «Vorbisem poporului» → "We spoke"; «Îl iubesc»
  (the enemy) → "I love Him" (capital He again).
- **Context echo:** 18:56:11 output repeated the previous caption "a living sign before You and before" and
  dropped «poporului tău, poate chiar în biserica noastră, în comunitatea noastră».
- **Verse matcher (idea 3):** Ezekiel 24:18 "and in the evening my wife died" shown twice; stutter «picioare nuț»
  got the verse fragment "feet yet."; Isaiah 8:18 missed on the first line (stutter «copiii. mei» → "the children
  we") and caught one line late as "me are for signs…"; «capitolul 24. / cu 3» left "with 3" alone.
- **Recogniser:** «împărăția» heard «împărțirea» → "division of God"; «câteva ore» → «câteva ori» ("a few
  times"); book names «Solonici» (Tesaloniceni), «Sam Ashoti» (Psalmul …); «să aducem cauzele» → «Sam și cauze».
- **Boundaries:** «Dumnezeu! / să ne binecuvinteze» → "God!" + "may He bless us"; «pe ei, bunul Dumnezeu /
  să-i binecuvinteze» → "those, good God,"; «după care sora. / Grace» → "Sister / Sister Grace".
- **Stiff English:** "to be we a sign", «tot mai mult» → "the more we seek", «tot mai puțini» → "still fewer".
- **Timing:** first word 4.8-6.4 s, one 14.5 s on a single long phrase; mt 0.5-1.1 s; speech -19..-26 dB;
  "captions behind ~10 s (queue 0)" alerts only while on Hide.

### Rest of Sunday evening 2026-11-08 (19:00-20:09; recording from 19:13:55, `logs/recordings/2026-11-08_191355.wav`, 31 marks)

- **English sermon, EN→RO (NLLB):** "fall" → «și să cadă» (toamna); "You guys sounded fantastic" → «Voi sună
  fantastic»; "practices" → «practicile» (repetițiile); "the way I used to live" → «modul în care am folosit
  pentru a trăi»; "your old manner" → «vechile maniere»; "by the book" → «de carte»; "it's fully not Jesus" →
  «nu este cu totul Isus»; "Didn't say" → «N-am spus»; "social influencer" → «influența mea socială»; "if we are
  called" → «pentru că»; "we are to be changed" → «Vom fi»; "do not be foolish" → «Nu fiți proști!»; "arise from
  the dead" → «învierea din morți»; "on your own matter" → «din cauza ta»; missing diacritics again. Recogniser:
  "fragrant offering" → "vagrant" → «ofrandă vagabond»; "Praise the Lord" → "Prashisa Lord". Boundary: "God… /
  take control of our lives" → «să ne controlam viețile» (we control).
- **Code-switching speaker (idea 12):** Romanian inside English mode passed through as garbage: «FSN
  capitolopatru, versetus shaptashpe» (Efeseni 4:17), «Sudhid… Sadiqam Tot Simpichware»; back to Romanian took
  ~1 min at 19:17 (hidden). Romanian reference inside English → run the RO recogniser on low-score EN chunks.
- **Cornilescu matcher on English reading:** Eph 4:17 shown twice (NLLB + Cornilescu); 4:22-23 recogniser
  "do not be renewed" → «să nu fiți reînnoiți în trupul vostru» (reversed + invented); Eph 5:2 "pentru noi"
  doubled; Eph 5:14-17 not matched.
- **Pastor's sermon (Best, RO→EN), the key phrase lost every time:** «puțin credincioșilor / puțin credinciosule»
  (Mt 8:26, Mt 6:30) → "the unfaithful", "slightly faithful", "few faithful ones", "less faithful", "little by
  little faithful", "you few who are faithful", "few of the faithful", "do not be a little faithful anymore"
  (11 times, never right). «sintagmă» heard «simptomă / simă / sma / st» → "symptom", "veil", "shadow",
  "substance", "hypocrisy" (~15 times).
- **Reversed meanings (sermon):** «nu de puține ori vedem» → "we don't see many people"; «nu mai recunoaștem»
  split → "we again recognize"; «o viață trăită… ne face să uităm» → "let us forget"; «căci trăim» → "because
  we are dying"; Job 2:10 «nu se cade… să le primim» → "it is not easy"; «ne potrivim chipului veacului» →
  "conform to His likeness"; «uitați ce zice» → "forget what it says" (and «uităm» → "we see / we look" ×3);
  «dacă mai există printre noi» (gestures) → "if He still exists among us"; «Biserica are viitor» → "is the
  future" ×2.
- **Person / reference:** the pastor's self-mocking monologue (I) → "He won't take", "God has given you", "you
  can spend"; «te trezește / îl trezești» → "you wake up"; «Păi știe Domnul» → "I know, the Lord"; «Dumnezeu să
  fie cum vrea el» (the children) → "let God be"; «copiii cărora le spui» → "children whom He"; "Your right
  hand", "You have changed nothing" (capital for a person); «dacă vreți să cădem de acord cu voi» → "agree with
  us"; Abel's testimony → "Cain, who gave a testimony".
- **Glossary rows:** «rânduit» → "scheduled" ×3 (ordained/appointed; morning gave "persecuted"); «imanența» heard
  «Eminența» → "His Eminence"; «robii» → "victims" (slaves); «robiți și învinși» → "shaped and taught";
  «falimentul» → "the thread"; «stare» → "truth"; «să ne revenim» → "see each other again"; «omul lui Dumnezeu»
  → "man, God"; «trimitere» (commission) → "authority"; «tot felul de» → "the same kind of"; «își punea amprenta»
  → "told its imprint"; «oameni, neoameni» → "among the people of the world"; «citim 5 versete» → "verse 5";
  «spunea de fratele X» → "about brother X" (by); «are clopotul lui» → "is His bell"; «până la liman» →
  "until the shore"; English «pe bas» (bus) → "in the game".
- **Verse matcher (idea 3), evening total 65 verse lines:** doubled Ps 121:3 ("to be moved. He who keeps you"
  ×2), Ps 46:10 (paraphrase + verse, "as the psalmist says" ×2), Heb 11:2-6 ("elders obtained approval" ×2,
  "still speaks" ×2, 11:6 in full ×2), Jn 20:27 ("said to Thomas" ×2), Heb 11:1 mixed with Gemma ("un unwavering
  trust…"); Mt 6:30 cut at "you" so the tail «puțin credincioșilor» went to Gemma ("few of the faithful"); Mk
  16:15 with stray "to them,"; Ps 30:7, Job 2:10, Mt 8:26, Prov 24:10 not matched; «24 cu 10» → "24 with 10"
  (reference «X cu Y» = X:Y not converted). Clean: Is 41:10-14, Ps 121:7-8, Ps 46:10-11, Mt 16:18 (WEB
  "assembly" → say "church").
- **Garbage shown (idea 17):** "Appius in the mind", "rom.", "feet yet.", lone «să-l.» → "call out.", «n-amar 4
  nambăr» → "not 4. number".
- **ProPresenter:** unreachable from 19:15:01 (port 1025 closed, host up), back 19:15:37, gone again 19:15:42;
  the app kept captioning and retrying. `pp_health` floods the log every 5 s (tooling note above).

### Review of Sunday evening 2026-11-08

- **Numbers:** 1054 phrases 17:35-20:09; 774 captioned (653 RO / 121 EN), 242 held by Hide; Best only; audio
  4.1/6.7 s, stt 0.2/0.3 s, mt 0.7/1.1 s, first word 5.7/9.5 s (one 14.5 s), latency 1.5/3.2 s; speech -21 dB,
  peak max -1 dB; auto gain -4..+10 dB; "captions behind ~10 s (queue 0)" alerts only while hidden; no crash.
- **Priorities (evening adds weight to the morning list):**
  1. **Reversed meanings at phrase boundaries** (idea 32 + Best boundaries): negations split from their verb
     («nu mai / recunoaștem», «prețul. / n-are valoare») and idioms read literally («nu de puține ori», «nu se
     cade», «uitați ce zice»). Hold a clause that ends on «nu / nu mai / n-» for the next piece; add a prompt rule
     with these idioms; bench the marked clips.
  2. **Repeated sermon phrases learned live:** «puțin credincioșilor» (11×) and «sintagmă» (15×) wrong all
     evening. Fixed glossary rows for the first; for the second, a live "repeated unknown word" detector that
     suggests a term to the operator (or learns it like idea 26's names).
  3. **Verse matcher doubling and tails** (idea 3): one verse = one caption; don't send the verse's last words
     to the translator after a match; map «X cu Y» to X:Y.
  4. **Person and capitals:** first-person monologue → "you/He"; capital He/You for people. Prompt rule:
     keep the speaker's person; capitalise He/You only for God.
  5. **Code-switching:** Romanian inside English mode (references, "let's stand") → run both recognisers on
     low-score chunks, or drop low-score English.
- **Clips:** recording from 19:13:55 only; 17:35-19:13 (Romanian exhortation with most reversed meanings)
  exists only in the log.

## 35. Meaning reversed at Romanian piece boundaries and in negative idioms (Best, Gemma) — `done` (2026-11-09): hold on «nu», idioms, negation per sentence; bench: 5 of its 7 marked evening errors right, was 2 · 2026-11-15: open pieces held (bare transitive verb, «nu este + noun», one-word last sentence); tag-question negation · 2026-11-29 morning `done`: sentence-initial «N-a / N-am» flagged and retranslated, «nu poți să spui» / «n-am spus-o» held, a rhetorical «nu vreți…?» stays a question; bench: negation lines 2 + 1? → 3 + 2? of 5, none still wrong · 2026-12-28 `done`: a clitic or «nu» at the end waits for its verb, two negations kept

- **Evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, shown; the 17:35-19:13 part has no recording, 19:13:55 on is in
  `logs/recordings/2026-11-08_191355.wav`):**
  - 18:55:02 / 18:55:11 «…ca semn pentru cei din jurul tău. **prețul.**» | «**n-are valoare.** Soția a murit» → "the
    price." | "**have value**." (the price has no value: negation lost at the cut).
  - 19:50:59 / 19:51:04 «…în ceața aceea că **nu.**» | «**mai recunoaștem**» → "where we do not" | "**we again
    recognize**" (we no longer recognise).
  - 19:55:29 «și **nu de puțini** o vedem oameni când le merge bine» (not rarely = often) → "**we don't see many**
    people"; 19:49:14 Job 2:10 «**nu se cade**… să le primim și pe acestea» (shall we not receive) → "**it is not easy**";
    19:53:12 «căci **trăim**» → "because **we are dying**"; 19:57:26 «și **uitați** ce zice» (look what it says) →
    "and **forget** what it says", 19:51:15 / 19:51:22 «uităm» (we forget) → "we **look at**" (uitați/uităm swapped both
    ways); 18:44:10 «ne place, nu-i așa?» → "**it's hard**, isn't it?" (the previous line's "too difficult" leaked in);
    18:55:11 «n-a putut nici măcar să-l **jelească**» → "couldn't even **help** her" (mourn); 19:53:01 «ne face să uităm» →
    "**let us** forget".
  - Same family in the morning: 11:54:19 «[nu] ca să-i dezamăgească, ci ca să-i trezească» → "so that they might be
    disappointed" (the «nu» in the previous piece).
- **Change:** (a) segmentation: never end a Romanian piece on «nu», «nu mai», «n-», «nici» or on a bare noun followed
  by a negated verb; hold it for the next piece (like the preposition rule in idea 20); (b) prompt rule for Gemma with
  the traps: «nu de puține ori» = often, «nu se cade» = it is not fitting / shall we not, «uitați-vă / uitați ce zice»
  = look, «uităm» = we forget; (c) the negation guard (idea 5) also compares across the previous pair when the source
  starts with «n-» / «nu». Bench on the corrected sermons and the 19:13+ clip.
- **Effort:** small (a, b), medium (c).
- **Done 2026-11-09 (branch `fix/2026-11-08-evening`):** (a) a Romanian piece ending on «nu / nici / n-» or «nu mai» is held for the next piece; (b) idioms nu de puține ori, nu se cade, uitați-vă / uitați ce zice, uităm, trăim, nu mai; (c) the negation guard compares sentence by sentence when source and translation have the same number of sentences (with (a), «nu» no longer sits across two pieces, so the cross-pair check wasn't needed). **Bench:** evening still wrong 23 → 21 (Job 2:10 «nu se cade», «uităm», «uitați ce zice» now right; «ne face să uităm» → "let us forget" still wrong, «trăim» uncertain); luigi-mitoi chrF++ 62.54 → 62.55, BLEU 35.12 → 35.12, WER 4.79; Gemma 0.64/1.04 → 0.64/1.03 s (evening 0.63/1.04 → 0.64/1.06), recogniser 0.23/0.26 → 0.23/0.25 s.
- **Seen again after done (2026-11-15 morning, logs `2026-11-15_081707` / `_094327` / `_102255`, P1): meaning reversed when the negation or the object arrives in the next piece, ~9 times.** 09:56:47 / 09:56:50 «singurul mijlocitor. **Maria.** | **nu Maria**, nu toți sfinții» → "He is the mediator, the only mediator. **Mary.**" (Mary on screen as the mediator, the «nu» in the next piece); 09:57:40 / 09:57:52 «lumea îl urăște pe Hristos pentru că **iubește.** | **păcatul**» → "because it **loves Him**." (the object «păcatul» next); 11:44:45 / 11:44:56 «Nimicul în împărăție **nu este forma.** | **eșecului**» → "Nothing in the kingdom **is** the form."; 09:16:30 / 09:16:33 «așa ne învață. | stăpânitorul lumii acesteia» → "that is what **He** teaches us" (the devil as God); 09:16:39 «**nu face** bine, nu face [ce] e drept» (the tempter: don't do good) → "**it is not good, it is not right**"; 09:06:19 / 09:06:23 «lăudat. | să fie Domnul» → "may the Lord be His"; 09:09:49 / 09:09:53 «să. | fim aici» → "**finish** here"; 09:27:24 «[Eram] poate plecați în veșnicie nepregătiți» (we might have gone into eternity unprepared) → "**He can take you away** forever". And a lost «n-»: 09:37:00 «[Ghedeon] **n-a** învins cu 22.000 de persoane, nu?» (he did *not* win with 22,000) → "**I defeated them** with 22,000 people, didn't I?" (the tag "didn't I" satisfied the guard). **Change:** 35(a) holds only a *trailing* «nu»; also hold a piece that ends on a bare transitive verb (iubește, urăște, învață, spune) or «nu este + noun» when the next piece starts within ~0.7 s, or give Gemma the next piece's first 3-4 words as look-ahead before committing; the guard counts «n-» in the source against a tag question in the English as no negation.
- **Seen again after done (2026-11-15 evening, log `2026-11-15_175815`, P1): negations reversed, one by the recogniser, the rest by Gemma, ~5.** 18:42:57 «**Nici** aici el ne va binecuvânta» (likely «Și aici», and here too He will bless us; a reward passage) → "**nor will He bless us** here"; 18:43:01 «spuneau ce **nici** am lăsat casă, masă, frați, surori» (Peter: we have left home…) → "we **didn't leave** home"; 18:40:51 / 18:40:54 «ne-a iertat așa de mult ca să fie de temuți. | temut **să nu mai păcătuim** împotriva lui» (afraid to sin against Him again, *lest*) → "**afraid that we would no longer sin** against Him"; 18:49:04 «le-a spus, **nu, vine norul**, mă acoperă» (no, the cloud comes) → "the cloud **does not come**"; 18:45:46 «**Fie ca** unitatea lui Hristos…» (May the unity of Christ…) → "**Shame on** the unity of Christ" (Gemma read the English *fie*). **Open-piece merge misses (live notes):** 18:37:42 / 18:37:44 «de ce nu vrei să-ți ții și tu? | sabatul» → "why don't you want to **hold on** too?" | "the Sabbath…"; 18:53:40 / 18:53:42 «și nu ne este. | teamă» → "**it is not among us.** | afraid"; 18:38:28 / 18:38:33 «cea mai lungă. | cale» → "this is the longest. | **the man's scale**"; 18:24:14 / 18:24:18 «pe fratele Iosif și fratele. | <name> Dumnezeu să vă binecuvinteze» → "brother Iosif and brother. | and may God bless you" (**the second guest's name dropped**); 18:52:51 / 18:52:52 «și Dumnezeu. | face o lucrare» → "and God. | **faces** a work"; EN→RO 20:05:45 / 20:05:51 "looking for a habit. | habitation" → «căutați un **obicei**». **Change:** a fear verb (a se teme, temut, frică) + «să nu (mai)» = lest / not to (prompt row, and the guard treats it as no flip); «Fie ca» at a sentence start = "May"; a «nici» opening a clause after a positive blessing or a list of things left is checked against the multilingual transcript; hold (and merge, without the full stop) a piece ending on «?», «nu ne este.», a superlative «cea mai…», «fratele.» / «sora.» or a bare subject «Dumnezeu.» when the next starts within ~0.7 s.
- **Done 2026-11-15 (branch `fix/2026-11-15-morning`):** a Romanian piece that ends on a bare transitive verb (iubește, urăște, învață, spune…), on «nu este + noun» or on a one-word last sentence («… mijlocitor. Maria.») waits for the next piece when it starts within 1.0 s (0.99 s seen), merging up to hold_max_s + 6 s (`live.hold_open_end`); the guard (idea 5) counts «n-» answered only by an English tag question as a lost negation (a sharper note, then NLLB) and flags a negative statement turned into a question («N-ai vrea…» → "Wouldn't you like"). **Bench** (11-15 clips, 61 marked errors, still wrong on main → branch: 40 → 10; luigi-mitoi chrF++ 62.62 → 62.44, BLEU 35.36 → 35.15, WER 4.82 → 4.82 %; Gemma 0.68/1.23 → 0.69/1.21 s, recogniser 0.29/0.49 → 0.29/0.44 s median/p90). This idea's marked errors still wrong 4 → 2: "didn't I?" now "I did not defeat 22,000 people, right?", «Nu este extraordinar» "Isn't it wonderful?", «N-ai vrea» "You would not want"; «iubește. | păcatul» and «nu este forma. | eșecului» are now merged but Gemma keeps the recogniser's full stop at the join ("loves Him. sin."): next step, drop that stop when merging. Cost: 1.5 % of pieces held, ~5 s more for those (median), 0.08 s averaged over all pieces (from the live log).
- **Seen again after done (2026-11-22 morning, log `2026-11-22_090956`, P1): meaning reversed 6× (most from a recogniser «nu» or a cut).** 09:48:21 «Domnul se va folosi de ei» heard «nu se va folosi» → "**he will not use them** to preach the Gospel" (welcoming the guest pastors); 11:22:11 «cântau cântări, nu de jale, de laudă» heard «nu deja» → "singing songs, **not of praise**"; 10:28:26 «dar [cine] poate să-L facă pe Dumnezeu neputincios? El poate să ne elibereze» → "**but it is possible that God is powerless**" (new, not in the live notes); 11:09:44 «cât o să te poată desprinde Duhul Sfânt de cele pământești» → "detach you **from the Holy Spirit**"; 10:21:38 «nu s-a îmbrăcat oricum» → "he **didn't dress up**"; 09:25:00 «care are probleme. | **cu inima**, este în ICU» → "**with all our hearts**, he is in the ICU". **Change:** a «nu» opening a clause right after a blessing, or «nu deja» before «de + noun», is checked against the multilingual transcript; a statement that God is powerless / not good / not faithful with no such words in the source is held; hold a piece ending on «are probleme» when the next starts with «cu»; idiom «nu… oricum» = not just any way.
- **Seen again after done (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1): negations lost in a sensitive talk, ~5.** 10:03:53 «**N-a** spus că vrea să nimicească biserica asta» → "He said that he wants to defile the church" (the guard missed «N-a spus că»); 09:57:29 «**N-am** fost în gândul meu înainte să mă ridic» → "I **was** in my thoughts"; 10:07:23-36 «Și nu poți să spui nimic. | nu poți să spui. Totul depinde de noi» merged → "you cannot say everything depends on us"; 10:06:28 a rhetorical «nu vreți ca cei ce au plecat să vină înapoi?» → statement "you do not want those who have left to come back"; 09:54:27 «dar noi ca biserică» heard «nu-i ca biserică» → "but it **is not** as the church" (invented). **Change:** the guard (idea 5) must flag «N-a / N-am» at a sentence start with no negation in the English (both missed here); hold a piece ending on «nu poți să spui» / «n-am spus-o»; a rhetorical «nu vreți…» with a question tone stays a question. Effort: small.
- **Seen again after done (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P1): Scripture and doctrine said backwards.** 11:23:11 1 Cor 10:16 «pâinea pe care o frângem **nu este ea** împărtășirea cu trupul lui Hristos[?]» → "the bread that he breaks **is not** / the sharing with the body of Christ" (a rhetorical question shown as a denial; the cup half was matched, the bread half not; also 10:58:29, paused, «nu este lă el» → "is **not** from Him"); 11:07:48 Acts 1:7 «[nu e] treaba voastră să știți vremurile» → "the Lord says **it is your business** to know the times"; 11:10:30 1 Sam 15:22 → "**I desire more sacrifices**, says the first king of Israel" (to obey is better than sacrifice); 11:22:49 «[nu] cu duh de frică ne-a botezat Domnul, [ci] cu Duhul Sfânt» → "with a sense of fear, the Lord baptized us, with the Holy Spirit"; 11:33:41 (paused) «că tu [nu] știi starea fiecăruia» → "because You **do not know** the state of each one". An older guest preacher who speaks fast and swallows words; with no recording it cannot be told which «nu» the recogniser dropped or added. **Change:** «nu este (el / ea) …?» inside a matched or announced verse stays a question ("isn't it…?"); match well-known verses on paraphrase (≥ 4 content words) so the published wording replaces the slip; the God / doctrine check of idea 23 extended: a sentence saying God does not know, wants sacrifice over obedience, or baptizes with fear → retry with a note. Record the next service so the clips settle the recogniser part. Effort: medium.
- **Seen again after done (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, P1, shown): «Nimic» cut from its «nu» → a double negative.** 21:23:12 / 21:23:19 «…să-și facă simțită prezența între noi, **Nimic** | nu este scăpat de sub control» → "…nothing | **is not out of control**" (says the opposite). Also (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, shown): 11:52:48 «Credeți că ucenicii nu au fost și ei flămânzi? **Ba da.**» → "**But then.**" (the answer "Oh yes, they were" lost). **Change:** hold a piece ending on «nimic / nimeni / niciodată» (open negative word) for the next piece; post-check an English "nothing / no one … not" double negative and retranslate; idiom row «Ba da» = "Oh yes (they were)". Tests on both lines. **Effort:** small.
- **Seen again after done (2026-12-27 morning, log `2026-12-27_092519`, Quality, installed 0.1.6, P1): meaning reversed, two new shapes.** (1) 11:10:26 «**Ne e frică** de ce **nu** înțelegem.» → "We are **not** afraid of what we do not understand." (we fear what we don't understand): the piece before was «Nu ne e frică.», and the check passes because the source has a «nu» too, in the other clause. **Change:** count negations per clause, not per piece («de ce / ce / care / că» open a new one). (2) 11:08:45 «da, dar n-ai vrea să treci la viață din belșug.» (a question: wouldn't you like to …?), heard with a full stop → "but you wouldn't want to move into a life of abundance." **Change:** «n-ai vrea să / nu vrei să / nu ți-ar plăcea să» at the start of a clause is an invitation: note to Gemma "a question: wouldn't you like to". Effort: small each.
- **Seen again after done (2026-12-24 evening, log `2026-12-24_164540`, Quality, installed app, P1): «să nu ne» | «temem» cut at the clitic: Scripture's "do not fear" reversed.** 17:54:58 / 17:55:02 «Dumnezeu ne-a trimis un mântuitor, **să nu ne**» | «**temem** de acest Mântuitor» → "God has sent us a Savior, so that we" | "**fear this Savior**,". The hold covers a trailing «nu», not «nu» + a clitic (ne, te, vă, se, îl, îi, mă, le), and the next piece has no «nu» for the guard to miss. Also 18:46:31 «sau nu a venit în lumea noastră **haotic**» → "into our **chaotic** world". **Change:** a piece ending on «(să) nu + clitic» or on a bare «să ne / să te / să vă» is held and merged, like «nu» (the 2026-12-01 note on «să ne. | îmbrăcească» asked the same); `segmenter.held_back` leaves both words for the next piece. Effort: tiny.
- **More evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, P1): the comma after an answering «Nu» lost → a doctrine reversed.** 18:44:23 «nu avem un mijlocitor între noi și Dumnezeu, Domnul Isus Hristos» (from the context surely «Nu, avem un mijlocitor»; audio not replayed yet) → "**we do not have an intercessor** between us and God, the Lord Jesus Christ". The guard could not help: source and translation agree. Also 18:40:30 «Dacă **nu între timp vine El**» (unless He comes first) → "If in the meantime He **does not come**". **Change:** a hint to the translator for «nu avem un mijlocitor / Mântuitor / Mare Preot» followed by the name of Christ (it names Him, so we have Him: "No, we have"); row «dacă nu între timp + verb» = unless … first. Effort: tiny.
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) a piece ending in a clitic («să te», «nu ne») waits for its verb: 78 of 22,936 pieces, all of those read had lost it. «Nu avem un mijlocitor…» at 18:44:23 has no pause after «nu» in the recording, so "No, we have" is not something to hear. «N-ai vrea să…» stays a statement unless «dar / oare / tu» makes it an invitation.

## 36. A sermon's key phrase is wrong every time it is said: «puțin credincioșilor», «sintagmă» — (a, b) `done` (2026-11-09), (c) `idea`

- **Evidence (2026-11-08 evening, log `2026-11-08_173244`, Best, shown, the pastor's sermon on Matt 8:26):** «puțin credincioșilor / puțin credinciosule» (you of
  little faith) came out 11 times and never right: 19:33:29 "the **unfaithful**", 19:33:36 "**slightly** faithful",
  19:35:12 "**few** faithful ones", 19:37:46 "**less** faithful", 19:50:59 "**little by little** faithful", 19:56:49
  "**few of the faithful**", 19:57:34 "**you few who are faithful**", 20:00:19 "do not be **a little faithful** anymore".
  Matt 6:30 was matched but cut at "you", so the tail went to Gemma. The second key word «sintagmă» (phrase, saying) was
  heard «simptomă / simă / sma / st» ~15 times → "symptom", "veil", "shadow", "hypocrisy", "substance" (idea 28).
- **Change:** (a) glossary row «puțin credincios / puțin credinciosule / puțin credincioșilor» = "of little faith / you
  of little faith"; when a verse match ends mid-phrase, extend it to the verse's last words; (b) «sintagmă» to
  `CHURCH_PHRASES`; (c) later: count unknown or repaired words during a service and, when one repeats ≥ 3 times, show it
  to the operator as a suggested Names & words entry.
- **Effort:** (a, b) tiny; (c) medium.
- **Done (a, b) 2026-11-09 (branch `fix/2026-11-08-evening`):** glossary rows puțin credincios / credinciosule / credincioșilor / credincioși / credinciosului = of little faith; a verse match that stops 1-3 words before the verse's end is completed (idea 3); sintagmă in `CHURCH_PHRASES` (idea 28). (c) open. **Bench:** evening still wrong 20 → 17 (three «puțin credincioșilor» lines now "you of little faith"; 19:50:59 uncertain); luigi-mitoi unchanged (chrF++ 62.56, BLEU 35.11); Gemma 0.64/1.05 → 0.64/1.04 s, recogniser 0.23/0.26 s.
- **More evidence (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P1): the sermon's key word «înfiere» (adoption, Gal 4:5) came out eight ways, twice as "hell".** 10:42:19 «Și această înfiere, care triumfă» → "And this **hell**, which triumphs"; 10:44:29 «iată această înfiere…» → "behold this **hell** that the Lord Jesus Christ…"; 10:41:26 «ca să căpătăm înfierea» → "receive **assurance**"; 10:41:33 / 10:41:49 → "obtain this **redemption**" (recogniser «înfrea Și în fierea aceasta»); 10:44:50 «În fierea aceasta» → "In this **fear**"; 10:47:54 → "everything that this **resurrection** gave"; 10:45:34 «ne-a înfiat» → "has **entrusted** us". Right only where the published verse was spliced (10:20:52, 10:42:42, 10:51:27) or in «înfiați» (10:43:01, 10:48:24). Same morning: «scăldătoare» (see the live notes). **Change:** glossary rows înfiere / înfierea / înfierii / a înfia / înfiat / înfiați / înfieze = adoption / adopt(ed); recogniser: «înfierea» boosted and a `phrase_repair` «în fierea / înfrea» → «înfierea» after «căpătăm / această / duh de»; and (c) here would have caught it (one word repeated ≥ 3 times, translated differently each time). Effort: tiny (rows, repair) / medium (c).

## Live notes, Sunday 2026-11-15 (installed app 0.1.3, Best, log `2026-11-15_081707`)

The service started at 09:04. The first recording (`2026-11-15_074054.wav`) stopped at 08:33 while the band rehearsed, so
09:04-09:22 was read from the log afterwards and has **no audio**; recording again from 09:22:21 (`2026-11-15_092221.wav`).
Placeholders: `<name>` for people.

- **«Christmas» from the Romanian recogniser (idea 28, side effect of keeping English loanwords):** 09:10:19 «ne cheamă pe
  fiecare. **Christmas.** Fiul lui Dumnezeu» → "calls each one of us. **Christmas.**" (meant «Hristos»); the rehearsal
  songs had «doar **Christmas**» / «doar Cristos» too (08:18:42). Change: never keep "Christmas" as a loanword in Romanian
  mode (or map it to «Hristos» unless «Crăciun» context); a Christmas sermon in December would also want this checked.
- **Bible verse doubled / spliced (idea 3), three times in 10 minutes:** 09:12:39 «Păziți ce este drept. și faceți ce este
  bine.» → "**the Word of God speaks.** The Lord says: “Maintain justice and do what is right, for my" (the previous
  caption's "the Word of God speaks" repeated, verse cut on "for my"); 09:14:23 → "is near **and my righteousness** will
  soon be revealed" (previous caption already ended "and my righteousness"); 09:15:53 «care rămâne statornic în el. Și
  Dumnezeu să ne ajute…» → "who holds it fast; **who keeps** And may God help…" (verse tail spliced onto the preacher's
  own words: Isa 56:2 quoted only up to «statornic în el»).
- **God's capital on the devil (idea 11), meaning reversed:** 09:16:30 «să fim egoiști, așa ne învață / stăpânitorul lumii
  acesteia» → "to be selfish, that is what **He** teaches us" — the subject («the ruler of this world») came in the next
  piece, so Gemma assumed God. 09:06:51 «să **îl** însoțim» (the brother praying) → "to accompany **Him**". Change: no
  capital He when the subject isn't named yet; hold a piece ending on «ne învață / ne spune» without a subject (idea 35a).
- **Imperatives / person changed:** 09:12:23 «faceți!» → "**Come!**" (echo of the previous "Come, come…"); 09:16:39
  «nu face bine, nu face e drept» (the whisper: don't do good) → "**it is not good, it is not right**"; 09:16:16
  «dă-ne, Doamne» → "give **me**, Lord"; 09:17:07 «fă așa, așa, așa» dropped; 09:05:27 «N-am făcut nimic» (we) → "**I** have
  done nothing".
- **Boundary cuts (idea 25 / 35):** 09:06:23 «lăudat. / să fie Domnul Lui» → "**may the Lord be His**"; 09:09:53 «să. / fim
  în dimineața aceasta aici» → "**finish** here this morning".
- **Word meanings / recogniser:** 09:10:11 «aude și ascultă» → "**dare** and listen"; 09:11:27 «într-o **amorțeală**»
  (numbness) → "in a state of **death**"; 09:10:51 «C e mare ne-a făcut Hristos» (Ce chemare mare, misheard) → "It is great
  that Christ has made us"; 09:12:50 «fiecare în dreptul lui» (each one personally) → "each in **his own right**" (literal,
  twice); 09:21 «celui **prea înalt**» (the Most High) → "the One who is **too high**" (idea 9 row: Cel Prea Înalt = the
  Most High).
- **Rehearsal (08:17-08:31, paused):** 1-2 word song pieces took 9-10 s each («pe. veci.» 9.2 s → "neighbor», «Hristos,
  speră.» 10.0 s) while longer lines took ~1.7 s, raising "captions behind" alerts every few minutes. Not seen (Hide),
  but the cause is worth finding (a hold that waits for more words and times out?).

### Rest of Sunday 2026-11-15 (09:22-12:10, marked in `2026-11-15_092221.wav`)

Three speakers before the sermon, a guest preacher's 30-minute word (10:39-11:09) and a guest pastor's sermon (11:28-12:07,
Col 1:13-15). Placeholders: `<name>`, `<surname>`, `<state>` for people and places.

- **Meaning reversed (idea 35), the worst kind, ~20 times:** 09:56:39 «El este… singurul mijlocitor. Maria. / nu Maria, nu
  toți sfinții» → "He is the only mediator. **Mary.**" (the «nu» came after the word, in the next piece); 09:57:31 «lumea îl
  urăște pe Hristos pentru că iubește. / păcatul» → "because it **loves Him**." (object in the next piece); 11:44:40
  «Nimicul în împărăție nu este forma. / eșecului» → "Nothing in the kingdom **is** the form."; 12:05:13 «N-ai vrea să faci
  parte din Laodiceea» → "**Wouldn't you like** to be part of the odiceea"; 11:56:21 «ferească Domnul de predicatori care…»
  (God save us from) → "May the Lord **protect** the preacher…"; 11:42:22 «Nu este extraordinar?» → "It is **not**
  extraordinary."; 11:29:23 «ne mai înviorăm» → "we get **discouraged** again"; 11:40:31 «s-au săturat oamenii de vopsele»
  (fed up with) → "have **fed** people with paint"; 10:01:20 «prietenii… vă zic contrariul» → "**I** tell you the opposite";
  09:36:52 «n-a învins cu 22.000» → "I defeated them with 22,000"; 09:35:13 «tot trupul i-a [cuprins] de cancer» → "**God
  stopped** the cancer"; 09:31:55 (song) «și-a întins mâna» → "He did **not** stretch out His hand"; 11:59:28
  «Răstignește-l!» → "**repent**"; 12:06:49 «s-a dus vremea cultelor importanței» → "the time of **worship** has passed".
  New shape: the negation or the object arrives **after** the word in the next piece («X. / nu X», «iubește. / păcatul»,
  «nu este forma. / eșecului»), so 35a's hold on a trailing «nu» doesn't catch it. Change: hold a piece that ends on a bare
  transitive verb or a predicate noun and starts the next with «nu»/an object (or let Gemma see the next piece's first
  3-4 words before committing, the lookahead idea); a rhetorical «Nu este…?» stays a question.
- **«domnul / domnule» (sir, Mr.) → "Lord", capital You/He for people (idea 11), 15+ times in one story:** 11:00:26
  "the Lord", 11:00:41 / 11:04:14 "Lord B", 11:04:56 «Sunați-l pe domnul din America» → "Hear **the Lord** from America",
  11:01:52 «Domnule, te-ai ținut de cuvânt» → "Lord, You are a man of Your word", 10:58:27-11:03:37 a drunk man talking
  to the preacher gets "You" throughout; 09:16:30 the devil gets "He teaches us"; 09:26:23, 11:07:17, 11:38:24, 11:29:15
  "Him/He" for hands, a neighbour, a model, an area of life. Change: «domnule» / «domnul + name» / «domnul din…» is
  "sir / Mr." (rule + idiom row); capital only when the referent is God (11, still open from the 11-08 evening).
- **Bible verses doubled / spliced / not matched (idea 3), 12+:** doubled 09:54:08 (John 7:37), 09:55:43 John 10:9 ("I am
  the door, I am the door"), 10:41:47 Eph 1:3, 11:51:50 Jer 31:3, 11:54:55 John 1:18, 11:59:49 Rev 2:4; spliced 09:32:19
  Isa 56:1 ("…for my"), 09:54:38 John 6:35 ("to them, “I am…"); not matched 09:34:12 Judg 6:23 ("Isaiah… sons of peace"),
  11:36:13 John 12:21, 11:49:30 «Efeseni 5» → "FS 5", 11:51:04 Rom 2:4 → "Romans 4:2, 4", 12:03:27 2 Tim 4:8. «N cu M»
  still literal when the numbers sit in another piece than the book or the recogniser puts a full stop inside: 09:33:23
  «Geneza. / 26 cu 24» → "26 with 24", 10:41:25 «Coloseni 1 cu. 13 și 14» → "1 with. 13 and 14", 11:54:55 «cu 18» →
  "with 18". The doubling seems to come from Gemma already having translated the verse from the source when the matcher
  then also shows it: a matched verse should replace, not follow, Gemma's caption of the same words.
- **Wrong language switch (idea 12), 2 shown:** 09:33:34 Gen 26:24 reading «…» heard as English "She shall kut the
  children." → «**Ea va tăia copiii.**» on screen; 09:37:10 «Ghedeon a coborât…» → "Get one coborila up cu tre de woman."
  → «Ia un coborila în sus cu femeia.». Both a single piece with a Bible name in fast Romanian; both switched back at once.
  Change: a lone switch piece that the Romanian recogniser reads as fluent Romanian (≥ 60 % lexicon) stays Romanian; never
  caption EN→RO from a piece whose English has ≥ 2 non-English words («kut», «coborila», «cu», «tre»).
- **Recurring words heard wrong every time (idea 36 / 28):** «mărit să fie numele (Lui) în veci», a speaker's catchphrase,
  ×6 never right ("great, they are the names forever", "**Mary**, for that is the name forever", "Increase, for they are
  the old names"); «chip» (image, likeness, Col 1:15 — the sermon's key word) ×6: "this **chip** of Christ", "what chip",
  "a face", "that face"; «slavă / slavei» (glory) → "**slave**" ×2 (09:58:59, 10:00:45 "the light of the slave of the Lord
  Jesus"); «Christmas» for «Hristos» ×3 (09:10:19, 11:28:49 "**Christmas is risen!**"); «pocăită / pocăiți» (born-again)
  heard «păcălită» → "his wife was being **cheated on**" (11:02:16); «răpire» (rapture) → "kidnapping"; «cursă» (snare,
  Prov 29:25) → "race"; «întoarce» (bring back) → "turn over" ×2; «rânduit» → "as He has ordained" (09:27:42, still).
  Rows: chip = image/likeness; slavă = glory; răpire = rapture; Christmas → Hristos in RO mode; pocăit boost; mărit să fie.
- **Names (idea 6 / 26):** people's names translated into Bible names: «fratele Ilie» → "brother **Elijah**", «Iosif
  <surname>» → "**Joseph** <surname>" ×2, a child «Moise, Ilie» → "Moses, Elijah", «Iulian» → "Julian" once (kept
  elsewhere); invented names: «pe tata» → "Doru", «a transformat apa» → "Pamphil", «Cheon» for Gideon; a guest family heard
  two ways. A first name after «fratele / sora / pe» is a person: keep it as said.
- **Words cut at piece boundaries (idea 25), 12+:** parca/parcurge → "before we **park**", cuplu/cutremure → "can be
  joined", nepărere/neprihănire → "**helplessness**", autor/autentică → "author", păstrat/păstor → "kept", multe/multiplice →
  "to be many", minut/minunat, poposire/popostire ("inn" twice), Harusus/harul ("the spring"), «Du-/hul» → "the world",
  orcoolică/alcoolică (workaholic) → "alcoholic". Change (25): when a piece ends on a word that isn't in the lexicon or is
  a prefix of the next piece's first word, merge them before translating.
- **English inside Romanian (12 / 28):** the guest pastor mixed English often: "fall in love" → "F. in **the lava**" and
  "if it is not **the will of God**" (invented), "Fail and Destruction" → "Fal", "the Father's attention" → "they seek the
  **truth**", "No matter what" → "9, Whatever happens", "reels" → "real friends", "cheating" → "citing", "shoe boxes" →
  "Sub Axis". Gemma recovered "Divine providence", "Heavenly Connections", "Samaritan's Purse Operation Christmas Child".
- **Echoes shown twice (idea 20):** 2-3 word echoes pass `echo_word` (1 word): "her limbs." ×2, "heart disease" ×2,
  "thieves," ×2, "all", "the church.", "cities." (ora șase). Extend `echo_word` to the last 1-3 words.
- **Recurring scraps shown (idea 17):** "Lorenbl.", "col.", "the sorcerer.", "Oh, lion", "Harusus.", "D.", "9,", "cities.".
- **Timing:** first word median 5-7 s (up to 13.9 s in a song), translation 0.8-1.2 s; "captions behind ~9-10 s" alerts
  came from 1-2 word song pieces during the rehearsal (8-10 s each), not from load.

### Sunday evening 2026-11-15

- **Carried over from the morning fixes (branch `fix/2026-11-15-morning`, idea 35):** a held open piece and the
  next one are now merged («pentru că iubește. | păcatul», «nu este forma. | eșecului»), but Gemma still reads the
  recogniser's full stop at the join as a sentence end ("because it loves Him. sin."). Change: drop that full stop
  when the two pieces are merged, then replay the 11-15 morning clips (M02, M03) together with tonight's fixes.
- **Live notes, evening (installed app with the morning fixes from 17:10, Best, log `2026-11-15_175815`, marked in
  `2026-11-15_180041.wav`).** A guest pastor preached in Romanian (18:34-18:57), then a guest preacher in English with
  Romanian asides (19:22-20:07), then a short English prayer. Placeholders: `<name>`, `<church>`, `<city>`, `<state>`.
- **Where the morning fixes misfired:**
  - **christmas:** 18:50:39 «Cristos este tare» / 18:50:44 «Cristos a biruit moartea» shown as "**Christmas** is powerful",
    "**Christmas** is a victory over death". Log: `ro` = «Cristos» (recogniser right), `multi` = «Hristos», but `source` =
    «Christmas este tare» and `christmas` = None: a step **after** the recogniser (name repair / loanword keep / glossary)
    turns «Cristos» into "Christmas". The fix only checks the recogniser text; it must run on the final source too (and
    «Cristos» → «Hristos» before anything else).
  - **verse_dropped:** verses still doubled 4×: 18:34:49 1 Cor 13:13 ("and now, but these three remain: But now faith…"),
    18:36:06 John 17:16, 18:39:52 Eph 2:9, 18:44:23 John 17:20, plus 18:46:34 John 13:35 garbled into the preacher's words.
  - **pronouns_lowered:** a capital You/He still given to things and people addressed: 18:48:20 "fire, are **You** the
    strongest?", 18:50:12 "death, **You** are…", 18:49:28 the wind "And then **He** said", 18:51:36 a question to the listener
    "when **You** went…". Vocatives to things (focule, moarte, vântule) and «tu» to the hearer stay lower-case.
  - **open-piece merge (idea 35):** not held when the piece ends with «?» or a verb + clitic: 18:37:34 «de ce nu vrei să-ți
    ții și tu? / sabatul» → "hold on too?" + "the Sabbath…"; 18:53:29 «și nu ne este. / teamă» → "it is not among us. /
    afraid"; 18:38:22 «cea mai lungă. / cale» → "the longest. / the man's scale".
  - **names:** «fratele Iosif» kept at 18:24:06 and 19:08:16, but "brother **Joseph**" at 18:46:29 and 18:52:22 (inconsistent).
  - **not_english / switching (idea 12):** an English Bible reading (Phil 3:18-20, 19:21-19:22) stayed in Romanian mode
    (paused, garbage); the app switched only when the English prayer began. Wrong round-trips still shown: 19:57:51
    "abortion" heard «baută borș» → "**drink borscht**, A."; 20:07:55 «School, Teacher, un profesor răuei S.» → "School,
    teacher, a professor of S.". While Hide is on, English pieces seem to go through the Romanian recogniser even with mode
    = en (19:46-19:53, all garbage in the log) — worth checking.
  - Working: «nu-i așa că» → "isn't it true that" (tag), dates «noiembrie 21» → "November 21", «Gheorghiță» → "Georgia".
- **New: ghost duplicate from the empty-phrase fallback (idea 10):** 18:24:48 piece 148 had `audio_s` 0.032, `ro` "" and
  `fallback` "multi": the multilingual recogniser returned the **previous piece's whole text**, so a line was shown twice.
  Reject a fallback text on < 0.3 s of audio or one equal to the previous source.
- **RO→EN meaning reversed (35), evening:** 18:42:51 «(încă de) aici el ne va binecuvânta» heard «Nici aici» → "**nor** will
  He bless us here"; 18:42:55 «noi am lăsat casă…» heard «ce nici am lăsat» → "we **didn't** leave home" (recogniser
  invents «nici»); 18:40:45 «(ne) temem să nu mai păcătuim» → "afraid that we would **no longer** sin" (after a fear verb
  «să nu» = lest); 18:48:57 «nu, vine norul» → "the cloud **does not** come"; 18:45:40 «Fie ca unitatea lui Hristos…» → "**Shame
  on** the unity of Christ" (shown).
- **RO words (9 / 28):** «untdelemn» (oil) heard «un de lemn / un demn» ×5 → "a spare piece of **wood**", "gather a
  **dignity**" (also the morning); «nunta Mielului» → "the wedding of the **Honey**"; «neprihăniți» heard «ne prihăniți» →
  "**you rebuke us**"; «credincioși» → "**credits**"; «Erevan» → "Ivan"; «democrații» → "the democracies"; «cu ce ne
  alegem?» → "with what do we choose?"; «mă rog» (I pray) → "please" ×2; «Da-ul nostru să fie da» → "should our **God** be
  yes?"; <state> heard «<name>» again ("America, **who** is named <name>… **She** is still a republican").
- **EN→RO (NLLB, ideas 13 / 32 / 34), the evening's biggest stretch:** worst shown lines: 19:58:20 Eph 4:17 cut after "live"
  → «**17 ani. Nu trebuie să mai trăiești.**» ("17 years old. You must not live anymore."); 20:06:27 «**Nu intra în
  moarte.**» ("Do not enter into death."); 19:45:41 "Christ's enemies" → «Dușmanii **Crăciunului**»; 19:55:38 "not renewing
  your mind" → «**Nu reînnoiți-vă mintea**»; 19:55:21 "considers them / foolishness" → «le ia în **considerare**»; 19:48:20
  "a Savior" heard "a savor" → «un **miros** de acolo»; 19:45:58 "Your god is your appetite" → «**Dumnezeule**, e din cauza
  apetitului»; 20:09:21 NLLB invented «Ei sunt cu ochii lui Dumnezeu». Church register: "kingdom" → «regat» (×6; also
  «împărăție» ×3 — inconsistent), "worship" → «venerăm», "dear Father" → «dragă părinte», "wilderness" → «sălbăticie»,
  "saved" → «salvați», "engage (the Holy Spirit)" → «angajăm» / «logodiți», "I receive it" → «Recepționez»,
  "sacrifice" → «sacrificiul», "Paul" → «Paul». The sermon's key contrast "good / great / godly" lost: «Mentalitate bună.
  Mentalitate bună.», "Godly" dropped. Gender/person: «dependentă», «voi fi mântuită» for a male speaker; «Spune-i da»,
  «Nu spun nimic», «să fii cu tine». No diacritics once («pentru ca devenim o noua creatie»). English wordplay explained by
  the speaker (re-pent / penthouse) → «ne închiriem un pantaloni». Changes: an EN→RO church glossary (kingdom = împărăție,
  worship = închinare, Father (God) = Tatăl, wilderness = pustie, saved = mântuit, sacrifice = jertfă, Paul = Pavel,
  engage = a implica / a te apropia de), hold EN pieces ending on "live / is not / will be / we", a speaker-gender
  setting for EN→RO, English verses matched to Cornilescu (the EN→RO side of idea 3), and English words being explained
  passed through untranslated.

## Live notes, Sunday 2026-11-22 (clone 3ea20e2, quality, log `2026-11-22_090956`, recording `2026-11-22_085956.wav`)

- **Slow phrases during the Phil 4 reading:** 09:19:13 and 09:19:38, first word 21 s / 20 s with mt 3-4 s (captions still paused); marked. Likely a long reading held as one phrase: check the phrase cut on readings (idea 20).
- **Recognition → wrong meaning:** 09:19:41 «este un **director** răspuns la stres» (likely «un răspuns direct la stres», a direct response to stress) → "he is **a director** who responds to stress"; marked.
- **False friend «face» (a face = to do), again (see 35, 18:52:51 "faces a work"):** 09:20:06 «Putem face noi lucrul acesta» → "We can **face** this thing" (We can do this); marked. **Change:** prompt / guard line: Romanian «face» is "do / make", never English "face", unless it is the noun «fața».
- **Cause of the 20 s first words: phrases not cut.** While captioning, 09:20:17 (a run of prayer quotes, ~45 words) and 09:20:59 (Luke 17:13 + commentary, ~40 words) went out as single phrases, first word median 11.3 s for that minute; mt only 0.8-1.5 s. Speech had commas and «Doamne,» repeats but no stop the cutter used. **Change:** a hard word cap per phrase (e.g. ~25 words) cutting at the last comma / vocative («Doamne,»), so a long prayer list or a verse + commentary is shown in parts (idea 20).
- **Verse splice (idea 3) again:** 09:20:45 «Isus mergea spre Ierusalim» (Luke 17:11) → "Jesus was going to **As he was on his way to Jerusalem**…": the Gemma start kept, then the WEB verse appended mid-sentence; marked. Good: the verse captions fixed «zece **reproș**» → "ten men who were lepers". Small loss: «Isuse, Învățătorule» (heard «Iuse!») → "Teacher" (Jesus dropped; it was the WEB text).
- **Verse words dropped:** 09:21:22 Luke 17:16 → "He fell on his face at **Jesus’ giving** him thanks" (WEB "at Jesus’ **feet**, giving him thanks": one word lost in the splice). 09:22:03 «oare numai unul a trebuit să vină, numai unul [?vit]» (did only one have to come?) → "**Wasn't it** only one who had to come, only one **who was worthy**": question turned and a word invented for the misheard «vit».
- **Recogniser garble on the prayer requests:** 09:22:19 «cauzele care o să fie pus[e] pe **scen** [ecran?]» → "put on **the stage**"; «îți mulțumim că **știu, e ținut** în viață» (likely «că i-ai ținut în viață», that You kept them alive) → "because **I know, it is kept in life**"; 09:22:30 «ca tu să **jeșarul** tău» → "be their shepherd" (a good guess); 09:22:39 «**Recunoașterea** este mulțumire» (likely «Recunoștința», gratitude; it is the theme of the week) → "**Acknowledgment** is thanksgiving". Marked. **Change:** boost «recunoștință / recunoștința», «pe ecran», «i-ai ținut în viață» in `CHURCH_PHRASES` (idea 28).
- **Word invented:** 09:23:01 «aș vrea să vin înaintea noastră și înaintea lui Dumnezeu» → "before **our parents** and before God"; marked.
- **«a merita» = deserve, lost twice in a row:** 09:24:00 «nu putem spune că **a meritat** lucrul acela» (we can't say he deserved it) → "that the thing **was worth it**"; 09:24:05 «o **am meritat**» (I deserved it; heard «o am metat») → "**I have put it in**". Marked. **Change:** glossary row a merita (a person + object) = to deserve; boost «am meritat / a meritat» in the recogniser.
- **A first name translated (idea 6):** 09:24:34 a young couple's names for prayer, «pentru <first name: the Romanian form of Matthew> și <name>» → "for **Matthew** and <name>" (the Bible form of a living person's name; no fratele/sora before it). Marked. **Change:** a Bible first name in a «pentru X și Y» pair, or next to another first name, is kept as written.
- **Piece boundary turned the prayer request around (idea 35), P1:** 09:24:34 / 09:24:50 «un nou-născut… care are probleme. | **cu inima**, este în ICU» (a newborn with heart problems, in the ICU) → "who is having problems. | **with all our hearts**, he is in the ICU". The cause of the request lost on screen. Marked. **Change:** hold a piece ending on «are probleme» / «suferă» when the next starts with «cu» / «de» within ~0.7 s; «probleme cu inima» = heart problems (glossary).
- **Small ones, end of the opening prayer talk:** 09:25:06 «și știm că și toate cauzele. | care…» → "we know that He also **[hears]** all the prayer requests" (Gemma's bracketed guess shown; strip «[…]» insertions, idea 22); «a mulțumit lui Dumnezeu» (he thanked God) → "a thankful person in God"; 09:25:41 «îi va da **izbândă**» (victory) → "give them **strength**" (glossary izbândă = victory).
- **Hebrews 13:12-16 reading, verse captions (idea 3):** 09:42:22 / 09:42:23 «de aceea și Isus, | ca să sfințească…» → "therefore also Jesus," then the WEB verse "**Therefore Jesus also**, that he might sanctify…" (the opening said twice: a verse matched in the next piece should replace the previous caption, 11-15 fix, missed here because the first piece was only 4 words); 09:42:36 Heb 13:14 → "For we don’t have here an enduring city, **is that which is to come**" (WEB "…city, **but we seek that** which is to come": the middle words lost, like 09:21:22 «feet»). Marked both. **Change:** when a WEB verse is spliced, check the caption against the full WEB text and fill a gap of 1-4 words.
- **Negation flip on the welcome, P1 (idea 35 / 5):** 09:48:04 welcoming the two guest pastors: «Dumnezeu să vă binecuvinteze în dimineața aceasta, **nu se va folosi** de ei de a vesti Evanghelia» (surely «Domnul se va folosi», the Lord will use them; heard «nu se») → "may God bless you this morning, **he will not use them** to preach the Gospel". Marked. **Change:** in a blessing / welcome context (binecuvinteze, să deschidă o ușă) a «nu» opening a clause right after a blessing is checked against the multilingual transcript (as for 11-15 «Nici aici»); boost «Domnul se va folosi de» in `CHURCH_PHRASES`.
- **Welcome of visitors, four slips in a minute:** 09:48:41 «Bun venit» → "**Good evening**, welcome" (a morning service; «bun» + a broken «venit» read as a greeting — prompt line: the service time); 09:48:46 «Ei sunt **neamuri** și sunt în vizită la familia lărgită» (relatives, visiting the extended family) → "They are **Gentiles**" (glossary: neamuri next to familie / vizită / rude = relatives; Gentiles only in Scripture context); 09:49:00 / 09:49:06 «B, venit 3» / «Dumnezeu să vă binecutiu prin mesaj la 2» (recogniser scraps) → "Welcome **3**", "May God bless you **through the message at 2**" shown (a lone digit after a broken word: the gate should drop or hold it, idea 17); 09:49:17 «fanfara va intona **un imn**» (heard «unim») → "will play **in unison**" (boost «un imn», «va intona»). All marked.
- **First sermon (guest pastor, from ~10:05:30), time phrase (idea 23):** 10:06:01 «el mi-a dat undeva la **jumătate de oră**» (he gave me about half an hour) → "he gave me somewhere **at half past**"; marked. Idiom row: (undeva la) jumătate de oră = (about) half an hour. First word median 16 s on the opening minute (long phrases again).
- **Church word wrong (idea 9), in a quoted verse:** 10:07:31 Heb 13:11 «trupul **dobitoacelor**, a căror sânge…» → "the bodies of the **blasphemers**" (WEB "the bodies of those **animals**"; the verse wasn't matched because the speaker inserted «în versetul 11»). Marked. **Change:** glossary row dobitoc / dobitoace = animal(s), beast(s); verse matching tolerant of an inserted «în versetul N».
- **Regional word guessed:** 10:09:38 an old sister's saying «Dumnezeu n-o umple raiul cu **strujeni**» (corn stalks: God won't fill heaven with corn stalks, so He must save us) → "God did not fill heaven with **storms**"; marked. Glossary: strujeni = corn stalks (a rare word: better left in Romanian than guessed). Rest of 10:09-10:10 good (Heruvim, serafim, the elders).
- **Recogniser:** 10:11:08 «parcă începe **un pic** să se schimbe» heard «un pix» → "it seems like **a pen** is starting to move"; marked (boost «un pic»; «un pix» + verb of change is never a pen). 10:10:32 «nu se putea altfel decât să trăim în sfințenie» (it couldn't be otherwise than…) → "because we **can** live in holiness" (the necessity lost).
- **Question turned into a statement:** 10:13:59 «Oameni din lume, **care vin: domnule, am eu o șansă a mântuirii?**» (people come and ask: sir, do I have a chance?) → "people of the world, **to whom I come**, sir, **I have** a chance of salvation". The recogniser gives no «?» on a rising question; a «domnule, am eu…» after «vin / întreabă» is a quoted question (prompt line). Also 10:13:40 «din orice seminție» → "from whatever **seed** we are" (seminție = tribe; glossary row exists for Scripture, missed outside a verse).
- **Plane story, the woman becomes "he" / question garbled:** 10:15:20 «s-a îndreptat spre mine [the American lady from 10:14:50]: Eu nu înțeleg ce spuneți, dar **cred eu că** voi vorbiți din Biblie?» → "**he** turned toward me … but **what do I think** you are speaking from the Bible there?" (Gemma's previous-pairs context had «o doamnă americancă» two pieces back; speaker gender should carry). 10:15:11 the speaker's own garbled reported speech came out garbled ("we Romanians speak, you speak from you") — little to do. Good: «de peste colar» → "from across the aisle".
- **Word invented:** 10:17:13 «s-au rugat pentru bolnavi, **trupești**» (the physically sick) → "they prayed for the sick, **the soldiers**" (trupești ≈ trupe = troops?); marked. Glossary: trupesc / trupești / trupească = bodily, physical (the next piece had «vindecare trupească» → "physical healing" right).
- **Church idiom dropped:** 10:18:16 «oamenii care aleargă în **via Domnului**» (work in the Lord's vineyard) → "people who run **in the Lord**" (glossary: via Domnului = the Lord's vineyard; a alerga în via Domnului = to labour in the Lord's vineyard).
- **Number wrong on screen (idea 5):** 10:18:59 «au ieșit cel puțin **câteva sute** de persoane» (a few hundred; the next line says "over 300") heard «câteva 3 de persoane» → "at least **a few 3 people** came out"; marked. **Change:** the number guard flags «câteva + digit» / «a few + digit» (never valid) and retries with «sute»; boost «câteva sute». Also 10:19:30 «descătușate de anumite [patimi?]» → "bound by certain **stories**" (unsure what was said; check the clip).
- **Recogniser:** 10:19:45 «au făcut **dezlegări**» (deliverances; said right at 10:19:40) heard «deliberări» → "have made **deliberations**" (boost «dezlegări / dezlegare»; glossary dezlegare (church) = deliverance).
- **Court story (10:20:37-10:21:40), several slips in one anecdote:** «o amendă destul de gravă, **pentru** carnetul de condus» heard «Petru» → "**Peter's** driver's license" (a name invented from «pentru»: the name repair / gate should not take «Petru» before a noun with no fratele / Bible context); 10:21:18 «nu s-a îmbrăcat **oricum**» (he didn't dress just any old way) → "he **didn't dress up**, anyway" (meaning reversed: idiom row «nu… oricum» = not just any way, with care); «l-a chemat **pe nume**» heard «Pinum» → "called him **Pinum**" (boost «pe nume»); 10:21:31 / 10:21:35 «Și le-a spus: nimeni, eu nu i-am spus…, nici mama» / «Și a zis judecătorul: iubite, mi-ai făcut ziua» → "No one told **you**… neither did **your** mother" / "**Judge, my dear**, you have made my day" (who speaks reversed: «a zis judecătorul» after the verb is the subject, not a vocative). All marked.
- **P1, again (idea 28, 11-15 «pocăit → păcălit»): the congregation called hypocrites and sinners on screen.** 10:22:31 «ne lăudăm, suntem **penticostali**, suntem **pocăiți**» (we boast that we are Pentecostals, we are repentant believers) heard «pecostali, păcăliți» → "we boast, **we are hypocrites, we are sinners**". Gemma invented both words from the broken recognition. Marked. **Change:** the boost from 11-15 isn't enough: after «suntem» a word within 2 edits of «pocăiți / penticostali» is taken as that (a narrow repair, these two words only, never in reverse); and Gemma's prompt: a broken word gets [?] or is dropped, never replaced by an insult.
- **One-word answer left in English:** 10:22:16 «Știți ce le-a făcut Dumnezeu? **Case.**» (Ex 1:21: He gave them houses / families) → "**Case.**" (the Romanian word passed through as if English). Marked. A one-word Romanian piece that is also an English word (case, mare, care) should go through Gemma with the previous pair as context.
- **Negation added:** 10:23:12 «**Atât de tari suntem** pe pământul ăsta [ironic]: când vine moartea, așa ne ducem» → "We are **not** so strong on this earth" (the irony made explicit; the guard counts negations only one way: also flag a «not» with none in the source). 10:22:59 «sau omul **lui** Dumnezeu» → "or man, God".
- **Conversion story (10:23:39-10:24:31):** «lucra **pe timpul** lui Ceaușescu» (in Ceaușescu's time) heard «tipul» → "he worked for **the type of** Ceaușescu" (boost «pe timpul lui»); 10:24:00 «râdea de pocăiți» (he mocked the believers) → "**made the believers laugh**" (a râde de = to laugh at / mock: glossary row); 10:24:04 «auziți, voi n-aveți biserică?» (say, don't you have a church?) → "Have you heard, you, that you don't have a church" (a question again, as 10:13:59). Marked the first two.
- **P1: a two-minute stall mid-sermon, ~10:25-10:27:45.** The server stopped answering (`livectl monitor` died on a socket timeout), then came back with a 70 s backlog: captions 100-136 s behind, phrases from 10:25 shown at 10:27:32-41 (first word 136 / 131 / 105 / 90 s), caught up by 10:27:51. Memory fine (66% free), no error in the app's terminal, mt normal (1.4-4.3 s) once it resumed: something blocked the whole process (event loop / GIL?) for ~2 min. Marked 10:25:20. **To check after the service:** the log around 10:25 (what ran last: verse lookup, name repair, a long Gemma call, the recorder?), and whether a stuck piece should be dropped after ~15 s instead of queued, so captions skip ahead instead of running 2 min late.
- **Around the stall:** 10:25:25 one ~90-word phrase (30 s of speech) shown as one caption: «acum am adus și eu **un rod**» (a fruit, a convert) → "I have also brought **a rod**" (false friend; glossary rod = fruit), «fratele nostru, **pocăi[t]**» → "Our brother, **Pocăi**," (made a name). 10:27:31 «cu **cârjele** afară, lăsate într-o parte» (crutches left aside: a healing) → "with **the reins** outside" (glossary cârje = crutches). **No captions for ~10:26:20-10:27:30**: what was said in the stall seems lost, not just late (check the log for dropped pieces). Marked.
- **«untdelemn» (anointing oil) misheard twice, garbage on screen:** 10:29:03 «tu ai sticluța cu **untdelemn** cu tine?» heard «un de lemn» → "you have a little bottle **of wood** with you"; 10:29:12 «să-mi fac ungerea cu **untdelemn**» heard «un demn» → "I want to do my anointing **with a gentleman**, let's see what he chooses, sir… he sells it"; 10:29:59 «i-am făcut ungerea cu un de lemn» → "I anointed her **with a wooden stick**" (3rd time). Marked. **Change:** boost «untdelemn», «ungere cu untdelemn», «sticluța cu untdelemn» in `CHURCH_PHRASES` (glossary untdelemn = oil; ungere = anointing); also 10:28:44 «m-a chemat fratele <name>» → "they called **me brother** <name>".
- **Big-house illustration (10:31:34-10:32:27), punchline lost:** 10:31:46 «dacă nu-ți place să faci **curat**» (cleaning, continuing the upstairs joke) heard «curaj» → "If you don't like to **be courageous**"; 10:31:55 «te bucuri de o **casă** mare» heard «taxă» → "you rejoice in **a large tax**"; 10:32:18 «[the guest:] nu-i **a ta** casa asta. [host:] Nu, frate? **e** pe numele meu» (this house isn't yours — what do you mean, it's in my name) → "this is not **the** house, No, brother, **it is not** in my name" — the negation flipped, so the punchline «Tu ești a ei» (you belong to it) made no sense. Marked all three. **Change:** «a ta» ≠ «ata» (recogniser join); an echoed «nu» in a reply («Nu, frate, e pe numele meu») is not a negation of the next clause (guard note).
- **Who saw whom:** 10:33:25 «a murit mama mea, și pe doi din ei **nu i-a văzut** în casa lui Dumnezeu» (she died without seeing two of her children in church) → "two of them, **did they not see her** in the house of God?" (subject/object of «i-a văzut» swapped, made a question). 10:33:30 «De ce? că amândoi aveau botezul» (Why? Because both had been baptised) → "Why is it that both of them had baptism" (the «că» = because lost).
- **«pocăiesc → păcălesc» twice more (with 10:22:31: the sermon's key word, 3 times today):** 10:25:54 and 10:34:12 «eu trebuie să mă **pocăiesc**» heard «păcălesc» → "I have to **deceive myself**" (at 10:25:54 the speaker's own correction followed, at 10:34:12 not: "my parents were converted, I must be converted" came right after). 10:34:26 «**Uitându-mă** la el» heard «Vându-mă» → "**Sell me** to him". 10:33:52 «se poate întâmpla în timpul vieții tale să nu fie mântuit [copilul tău]» → "that **you** are not saved". Marked the first two.
- **First sermon ended ~10:34:57 (10:05:30-10:35, ~30 min).** Then the host: 10:35:15 / 10:35:19 «să rămânem în mâna marelui **Olar**» (the great Potter, Jer 18) cut mid-word → "in the hand of the great **O.**"; 10:35:33 «m-a învățat Dumnezeu [prin] **Ieremia**» heard «pieremia» → "I have also learned how God looks at us" (Jeremiah dropped, the line padded from context). Marked. Boost «Olar / Olarului», «Ieremia».
- **Announcements: a wrong day on screen, P1 (facts people act on):** 10:38:19 «**Marți** seara, împreună cu noi, va fi și fratele <name>» heard «Mari seara» → "**this evening**, together with us…" (Tuesday evening; the line before said "Tuesday evening at 7:30" right). Marked. **Change:** boost the weekday names; the number/fact guard also checks weekdays and times: a day in the source that disappears from the English (or «seara» alone turned into "this evening" after a weekday a few pieces back) retries. Also 10:37:42 «în **sanctuarul** Bisericii» heard «sectorul» → "in the Church **sector**" (heard right at 10:37:27; boost).
- **English programme names in a Romanian announcement, garbage on screen:** 10:38:52-10:39:01 the shoebox drive («shoebox-urile», *Samaritan's Purse*, *Operation Christmas Child*) heard «Subaces», «The Sun and Per, Aon Hristos Sal», «baxs / baxă», «holul din Purse 3» → "those **Subaces**", "**The Sun and Per, Aon Christ Sal.**", "in the hallway of **Purse 3**" (box was right once). Marked. **Change:** a church "today's words" list next to today's names (Shoebox, Samaritan's Purse, Operation Christmas Child) boosted like the names; the gate drops a piece that is mostly capitalised non-words. 
- **«fratele lui X» = brother X (colloquial), not "his brother":** 10:39:25 «cu **fratele lui** <first last>» → "with **his brother** <name>" (and 10:18:45 «fratele lui <name> a făcut o chemare» → "brother <name>" right). Marked. Prompt / glossary row: «fratele lui / sora lui» + a full name = Brother / Sister + name.
- **EN→RO youth update (~10:44:48, English speaker, level -31 dB):** "youth ministry" → «**ministerul tineretului**» (the government's Ministry of Youth; church: «lucrarea cu tinerii / tineretul»): add to the EN→RO church glossary (13 / 11-15 notes).
- **EN→RO: an event name read as a verb:** 10:45:35 "The upcoming weeks we have um **Proclaim** on December fifth" → «Următoarele săptămâni **le vom proclama** pe 5 decembrie» (the youth outreach event *Proclaim*); 10:45:48 "…an elderly home. **Helen**, and we spread gifts" (likely a misheard word, passed through as a name). Marked. **Change:** "today's words" (idea above) also for English events; a capitalised noun after "we have (um)" is a name, kept as is.
- **EN→RO programme line:** 10:48:06 "followed by **Surah** <surname> with a song" (Romanian «sora» heard by Parakeet) → «urmat de **Surah** <surname>» (idea 14: map «Surah / Sora» before a saved surname back to «sora»); 10:48:18 the guest pastor's surname heard with v for b (saved name not applied in EN→RO); 10:48:24 "Thank you." → «Mulțumesc, **domnule**.» (a "sir" invented: idea 34's NLLB subtitle habit).
- **Second sermon (guest pastor) expected next, after choir, a solo and the band.**
- **Second sermon (guest pastor) from ~11:02:45. P1: God called "the gentleman".** 11:02:53 «doar să mulțumesc **Domnului**» (recogniser wrote «domnului», lower case) → "I just want to thank **the gentleman**"; 11:02:56 «mă bucur că **Domnul [a] lucrat** / a avut un timp binecuvântat» → "the Lord **Luke** had a blessed time"; «prezența Domnului… în timpul [seri]i de [părtășie?]» → "during the fellowship **of the neighborhood**". 11:03:18 garbled names shown as is: "for this work, **Măslin, Suceavaciune**". Marked. **Change:** «mulțumesc / mulțumim + domnului» at a sentence start (no name after it) = "the Lord" (the 11-15 «domnule / domnul + name» rule is the other side: "sir / Mr." only with a name or a direct address); «Domnul Luca» with no fratele and before «a avut / a lucrat» is «Domnul a lucrat».
- **Parenthetical «cred» made the Lord the subject:** 11:04:12 «pentru că **Domnul, cred, vine** curând» (because the Lord, I believe, is coming soon) → "because **the Lord believes** he is coming soon"; marked. Prompt line: «cred» between commas (or with no subject before a verb in 3rd person) = "I believe". Also 11:04:02 «**decepția** vremii din urmă» (likely, a book title) → "the **reception** of the last days"; 11:04:26 «prin <city> / North Carolina» → "through **the hallway** in North Carolina".
- **«Thanksgiving» said in English inside Romanian, never recognised (3 times in 30 s):** 11:05:12 «să fiu la **Florida**, să văd… **Thanksgiving**, sunt invitat» heard «Florica… A Ging» → "to be **with Florica**… I am invited there as well" (Thanksgiving dropped, a place made a woman's name); 11:05:21 «niciodată n-am fost **de Thanksgiving**» heard «te ghini» → "I have **never been to Georgia**" (invented, and we *are* in Georgia); 11:05:30 «prima oară când petrec **Thanksgiving-ul** cu comunitatea americană» heard «pletesc test gamingul» → "the first time I am **testing the waters** with the American community". Marked. **Change:** add «Thanksgiving» (and «Thanksgiving-ul») to the English loanword list / Romanian boost this week (idea 28's loanwords; today's words), and US place names (Florida, Georgia, Carolina) to the boost.
- **«a se uita / uite» (look) read as «a uita» (forget), 3 times in a minute; an idiom taken literally:** 11:08:06 «de multe ori **ne uităm** ce înseamnă semnătura lui Dumnezeu» (we look at) → "many times **we forget**"; 11:08:32 «frate, **uite**, cum făcea și referire…» (look) → "brother, **to forget** how they used to"; 11:08:42 «atenția și-o îndrepta spre ce a făcut **el**» (the man) → "toward what **He** has done" (capital: idea 11). 11:07:53 «când se văd **cu sacii în căruță**» (once they've made it: idiom) → "when they see themselves with their **bags in the cart**"; «[eu] a[m] locuit și o vreme în America» (the speaker) → "they are blessed to live… in America" (the speaker's own aside merged into "them"). **Change:** idiom rows «a se vedea cu sacii în căruță» = to have it made; «ne uităm la / uite» = look (only «uităm» without «la / ce» = forget, the 11-09 row is too wide).
- **Agent turned into object:** 11:09:31 «Nu știu la răpire cât o să te poată desprinde **Duhul Sfânt** de cele pământești» (how far the Holy Spirit will be able to detach you from earthly things) → "how much He can detach you **from the Holy Spirit** from the earthly things"; marked. (The recogniser wrote «de Duhul Sfânt»? check the clip: if «de» was inserted, a recogniser fix; if not, Gemma.)
- **11:09:43 «nu uita că El **merită slava**, cinstea și onoarea» heard «merge de slaba» → "He **comes from a place of humility**, honor, and dignity"** (glory → humility; boost «merită slava / cinstea»). **11:10:14 God's words quoted, persons swapped:** «Și Domnul mi-a spus: pentru că nu vreau să pun[ă] în pericol relația [lor] cu Mine» → "because **I** do not want to put **my** relationship **with Him** in danger" (after «Domnul mi-a spus:», «Mine / Eu» = God: prompt line, like 11-15 quoted speech). Both marked.
- **11:11:42 «niciodată n-am zis să mi se facă **o donație**» (I never asked for a donation) heard «odănie» → "I have never said that I should be **inconvenienced**"** (boost «o donație / donații»); 11:11:33 «a început să se plângă» (he started) → "**I** started to complain". Marked.
- **11:11:51 «eu depind de Dumnezeu și nu depind de [oameni / frați?]» (heard «nu depinde de Dumnezeu») → "I depend on God and **you do not depend on God**"** (a "you" invented to make the contradiction parse; better a [?]). **11:12:15 English inside Romanian: «cum zic americanii, *my card, my house, my, my, my*»** heard «mai card, mai house, mai, mai» → "**more** card, **more** house, more, more" (the point, "mine, mine", lost; «mai» + an English noun = *my*); «am reușit să avem **cu mâinile** noastre» heard «cu mile» → "to have **our miles**". Both marked.
- **11:12:59 «**Lauda** la adresa lui Dumnezeu» (praise directed to God) heard «Luda» → "**Look at the address of God**"**; 11:12:53 «pe deal [?] lui Dumnezeu» → "for **God's deal**". **11:13:24 «Thanksgiving» a 4th time:** «nu face numai **de Thanksgiving**, ci în fiecare zi» heard «de te ghivin» → "do not just do it **as a habit** every day". Both marked.
- **Job 1:20 retold:** 11:13:59 «când își **sfâșie** [mantaua]» heard «eu vă sfanta» → "when **I sanctify you**" (marked); 11:13:42 «își **rade** capul [?heard «pune»] și cade la pământ» → "**falls on his face**, and falls to the ground" (Job shaved his head; a verse retold, not quoted, so no WEB match).
- **Prophecy section (11:14:55-11:15:43), check the clip:** 11:15:24 «Nu știu cât va dura vremea asta, dar **nu** mi-a spus că asta va fi înainte de răpire» → "but **he didn't tell me** that this will be before the rapture" (the flow suggests «dar mi-a spus», He told me; marked to hear whether «nu» was said); also "**he**" lower-case for God after «Domnul mi-a descoperit» twice (idea 11). 11:14:55 «am auzit **aseară**» → "**tonight**"; 11:15:32 «**slăvit** să fie numele Lui» heard «să fie să fie» → "may His name be." (cut). Psalm 34:1 captioned from WEB: good.
- **Habakkuk 3 section:** 11:15:59 «vreau să mă **încadrez** în timp» (keep to time) heard «mă cazez» → "I want to **marry** in time" (boost «să mă încadrez în timp»: preachers say it every Sunday); 11:16:02 / 11:16:15 «chiar dacă încă nu vedea. | **hambarele pline**» (Hab 3:17, the barns full) → "even though he did not yet see. | **full of joy**" (the object of «vedea» in the next piece, idea 35's hold: a piece ending on «nu vedea / nu vezi» is open); «era în pericol hrana» → "he was in danger **of food**". Marked both.
- **The guest's catchphrase «slăvit să fie numele Lui» cut / garbled each time:** 11:15:32 "may His name be.", 11:17:42 «[s]lăvit să fie numele lui» heard «lvi să fie în numele lui» → "**let it be in His name**" (boost «slăvit să fie numele Lui / Domnul» like 11-15's «mărit să fie numele Lui»).
- **11:18:05 «În al **patrulea rând**» → "In the fourth **row**"** (the same speaker's «În al doilea / treilea rând» came out "Secondly / thirdly" right: idiom row «în al N-lea rând» = firstly / secondly / … / fourthly); «în **Faptele Apostolilor** 16» → "in **the acts of the apostle** 16:22-34" (book name not matched: «faptele apostolul» as heard; `bible_books.csv` should take the misheard singular). Marked.
- **«penticostal(i)» misheard again, now as a name:** 11:19:05 «și noi, **penticostalii**, credem că…» heard «prin Nicostale» → "and we, **through Nicostale**, believe"; 11:19:47 «dragi frați **penticostali**» heard «pe Nicostal» → "dear brothers and sisters, **in Nicostal**" (with 10:22:31's «pecostali»: 3 times today, two preachers). Marked. **Change:** boost «penticostal / penticostali / penticostalii» strongly (it is this church's own name for itself); the name gate should not pass an unknown capitalised word that is 1-2 edits from a church word.
- **A Bible reference lost (idea 3, «N cu M»):** 11:19:59 «Spune **1 Ioan 2 cu 27**» (heard «Spune 1, 2, cu 27», the book name «Ioan» missing) → "**Read 1, 2, and 27**" (no verse; «N, N cu M» after «spune» with no book = ask the multilingual transcript for the book). 11:20:36 «Pavel și **Sila** erau cu picioarele în **butuci**» heard «Sira» → "Paul and **Sira** were **in the mud**" (stocks was right at 11:18:31: glossary butuci (prison) = stocks; Sila = Silas in the names list). Marked both.
- **Point of the passage reversed:** 11:22:05 «Pavel și Sila cântau cântări, **nu de jale, de laudă**» (not songs of lament but of praise; the 11:18:37 «cântări de jale» was his set-up) heard «nu deja, de laudă» → "Paul and Silas were singing songs, **not of praise**"; marked. **Change:** a «nu X, Y» contrast heard as «nu deja, Y»: the guard should flag an English "not" placed before the word that had none in Romanian («de laudă»).
- **Worship-style point garbled:** 11:24:34 «indiferent că cântăm cu **acordeonul** sau cu tobele, să lăudăm și să ne **închinăm** Domnului» heard «acordul… ne chinăm» → "whether we sing **with chords** or with drums, let us praise and **labor for** the Lord"; 11:24:42 «nu e de la Domnul că e **worship**, nu e de la Domnul că e **acordeon**, astea sunt doar preferințele tale» heard «eorship… o acordă» → "it is not from the Lord that it is worship, it is not from the Lord **that He grants these**" (the second «să ne închinăm» in the same piece came right: "to worship the Lord in spirit and truth"). Marked. **Change:** boost «acordeon / acordeonul», «worship» (loanword), «să ne închinăm»; «ne chinăm» right before «Domnului» is always «ne închinăm». Also 11:23:53 «lauda… pe care au adus-o Pavel și Sila în temniță» → "the praise and worship **that led** Paul and Silas into the prison".
- **A reference made impossible:** 11:25:10 / 11:25:21 «în Psalmul **116, 12-19**» heard «116219» → "in **Psalm 116:219**"; «[versetele 12-]13 din textul citit» heard «ce vrei 13» → "**What do you want** 13 of the text read". Marked. **Change:** «Psalmul NNN» followed by 3+ digits with no «cu» = chapter + verse range (116 / 12-19); never show a verse number above the chapter's length (bible_books.csv has chapter lengths?). Also 11:25:00 «cu **acordeonul**» → "with **the guitar**" (an instrument invented; see the 11:24:34 note); 11:24:52 «Biblia spune: **cine e** cu inima bună? să-l laude pe Domnul» (Jas 5:13) → "what is it with a good heart to praise the Lord?".
- **Second sermon ended ~11:26:30 (11:02:45-11:26:30, ~24 min).** 11:26:00 «**Așa** ne-a chemat Domnul» heard «Lasă» → "**Let us**, the Lord has called us." Host's closing from 11:26:38.
- **The newborn's prayer request wrong again at the closing:** 11:27:31 «[copilașul] care este **în ICU** în momentele acestea» heard «în Asi» → "who is **in Asia** at this moment" (at 09:24:50 «ICU» was heard right). Marked. Boost «ICU» (English hospital words said in Romanian: ICU, ER, NICU) in the loanword list.
- **«nouă» (to us) turned into the digit 9 (idea 5's number step?), P1-ish:** 11:31:08 «lucrarea aceasta rămâne **nouă**, Bisericii» (this work remains for us, the Church) → "this work remains **9** of the Church". Check whether `guards.py` digit conversion or Gemma did it; «nouă» after a verb / before a dative noun is the pronoun, not nine (only «nouă» before a noun or «ani / oameni / zile» is 9). Same piece: «**Tată**, Te-am proslăvit și Te voi mai proslăvi» (Jn 17 / 12:28) → "**The Father has glorified you**" (vocative lost). Marked.
- **A time contradicted on screen:** 11:32:03 the wedding "at 3 o'clock", then 11:32:15 «la ora **13.00**» (likely «ora 3.00» heard with «la» run into it, or «trei» → 13) → "at **1:00 PM**". Marked. The number guard could check a time against one stated in the previous 2-3 pieces.
- **Service ended ~11:32:40** (closing «Amin!»; next service Tuesday 7:30 PM, right on screen).

## 37. A video played through the mix is captioned as garbage — `partly done` — P1 — (2026-11-29 morning, with ideas 12 / 17): no switch to English below -40 dB, a quiet many-voices piece kept Romanian, a Spanish / Portuguese / Italian piece dropped; bench: the 4 marked garbage lines were already dropped in the base replay, language switches 10 → 8; the run-of-disagreement gate (playback) not built

- **Evidence (log `2026-11-22_160427`, a wedding, Best, all paused: nothing shown):** 16:48:42 the host announced a recorded message from a pastor in Romania; from 16:51:41 to 16:56:27
  ~20 pieces of the video's sound came through the recognisers garbled and passed the confidence gate: 16:54:01 «unde o
  serată de S ieșise ca secunde hertare» → "where a evening of S had come out as seconds of mockery"; 16:55:02 «…pierderea
  era Alan, mama lui Ulise» → "the loss of the area, the mother of his son"; 16:55:36 → "Isabel and honor"; 16:56:03 → "15 of
  the masses"; 16:52:14 "illegal" (idea 28). `ro` and `multi` disagree on most words in every piece (e.g. 16:52:14 «ilegală» /
  «ideală»), and many words are unknown capitalised ones (Illificăm, Bisune, Ulise).
- **Change:** in the gate (`src/live/gate.py`, idea 17): drop a piece when the two transcripts share under ~50 % of their
  words and the piece before was also dropped or doubtful (a run of disagreement = playback or music); a "Video" item on the
  operator's run sheet that uses the Song key's hold. Bench on this stretch (16:51-16:57) and a sermon clip for false drops.
- **Effort:** small.
- **Seen again (2026-11-29 morning, log `2026-11-29_081948`, Quality, P1, with ideas 12 and 17): many voices and other languages shown as garbage.** 09:05:52 the congregation praying together «Rugashuni, Russia Benefantaro» → "Pray, Russia Benefantaro"; 09:07:49 the murmur (-46 dB) taken as English «shelly binary» → language switched to English (captions 12.5 s behind at the switch back); 11:18:56 Spanish «Durante el sistema» → «În timpul sistemului»; 11:27:15 "December spread diminish of December 25" → «Spread-ul decembrie scade…»; 11:22:42 «Thank you. Symbata» → «Mulțumesc, domnule. Simbata.». **Change:** the run-of-disagreement gate above, plus: no switch to English below ~-40 dB; a piece the language detector calls neither Romanian nor English (Spanish) is dropped; a "prayer together" stretch (low level, many voices) handled like a song. Effort: small.

## Live notes, Sunday 2026-11-29 (installed app, Quality, log `2026-11-29_081948`, recording `2026-11-29_090000.wav`)

Monitoring from 09:00; captions were paused until ~09:04:15 (the first song not captioned). Placeholders: `<name>` for people.

- **«ascultare» in prayer = being heard, not obedience (P1, meaning changed):** 09:08:16 «pecetluiește rugăciunea noastră cu
  **ascultare** și cu răspuns» → "seal our prayer with **obedience** and with a response" (meant: hear and answer it).
  Change: glossary / idiom row «rugăciune cu ascultare (și răspuns)», «ascultă rugăciunea» = hear, answer; «ascultare» =
  obedience only of people towards God. Small.
- **«Bine ar fi…» split by a comma (recogniser punctuation → meaning lost):** 09:04:37 «Bine, ar fi toată viața noastră să
  fie o viață de mulțumire» → "**Well,** it would be our whole life to be a life of thanksgiving" (meant: it would be good if
  our whole life were…). Change: before translation drop a comma after a sentence-initial «Bine» when «ar fi / ar trebui»
  follows; idiom row «bine ar fi să» = it would be good if. Tiny. Marked.
- **Congregational prayer (many voices at once) shown as garbage (idea 17/37):** 09:05:47 «Rugashuni, Russia Benefantaro» →
  "Pray, Russia Benefantaro"; then 09:07:44 the quiet murmur (-46 dB) was taken as English «shelly binary» → switched ro→en
  (idea 12) until the leader's prayer at 09:07:54 (captions 12.5 s behind at the switch back). Change: a "prayer together"
  stretch (low level, many voices, unknown words) gated like a song; no switch to English below ~-40 dB. Marked both.
- **Small:** 09:04:31 «Am cântat așa de frumos» (we) → "**I** sang"; 09:05:03 «rugăciune în comun» → "prayer **in common**"
  (= pray together; 09:05:15 gave "corporate prayer"); 09:08:12 «**înorarea** Ta» (heard for «în onoarea Ta»?) → "Your glory".
- **Romanian idioms translated word by word (idea 23 / 11, P1, 09:11-09:21 exhortation; all marked):** «m-a durut familia și
  adunarea» (they have been on my heart) → "my family and the congregation **have hurt me**" (09:13:52, 09:14:00);
  «la ce mi-au folosit banii» (what good was the money) → "**how I used** my money" (09:13:19), «pentru ce îmi folosește» →
  "what I'm using it for" (09:13:32); «cum aș da, tot nu-i bun» (whichever way) → "how I would give" (09:11:08); «nu mai fac
  vreo doi prieteni» → "won't make about two friends" (09:11:03); «putere de veghere» → "power of the **shepherds**"
  (09:16:21); «sunt dator să spun / sunteți datori să ascultați» → "**indebted**" (09:15:51); «un țel» → "a moment"
  (09:14:45); «semenilor» → "fellow **believers**" (09:08:54); «Păi, tu ai făcut?» → "what have you done?" (09:16:40).
  Change: idiom rows (`data/idioms.csv`): «mă doare (de) X» with family/church/children = X is on my heart / I care
  deeply; «la ce (mi-)a folosit / pentru ce folosește» = what good is / what use; «oricum / cum aș da-o» = whichever way;
  «a fi dator să» = have a duty to; «veghere / a veghea» = watchfulness / keep watch; «semeni» = fellow people. Small.
- **Hypothetical made fact / person reversed (idea 23):** 09:12:55 «Pot să am zeci de milioane de dolari, dacă sunt sec
  dinăuntru» → "**I can say I have** tens of millions of dollars" (a claim about the speaker; meant: I could have…);
  09:11:58 «dar eu de acolo m-au scos» (they brought me out) → "but **I took you** out of there". Marked.
- **Recogniser near-misses that change the meaning (idea 28):** 09:21:38 «așa cum stăm **în picioare**» → «închisoare» →
  "as we are **in prison**" (stock phrase: boost «stăm în picioare», «ne ridicăm în picioare»); 09:21:20 Ps 102:1
  «ascultă-mi rugăciunea» → «ascultăm» → "**we hear** the prayer"; 09:18:47 «v-am stricat ziua» → «stcat» → "stopped you";
  09:18:10 «unde scrie» → «și scrie» → "it also writes"; 09:09:53 «de bună vreme» → «de bat de vreme» → "started **the
  worship service**" (invented); 09:19:57 «nu vă țin în picioare» → «nu văd» → "I don't see you on your feet"; 09:12:16
  «prin Moise» → «pentru» → "for Moses"; 09:22:08 «rugăciunea. Amin» → «rugăciunea Ami» → "**Ami's** prayer" (a cut Amin read
  as a name: never translate «Ami» before a stop as a possessive name; repair → Amin).
- **Verse (idea 3):** 09:21:29 Ps 102:1-2 matched, but the caption began with "Let my cry come to you." which the previous
  caption had just shown (the «no verse twice» rule missed a verse part already said by the recogniser path), and the
  verse tail "Answer me quickly" was added though the speaker ended «când strig: Amin». Marked.
- **Names list split (idea 15 / 20):** 09:15:29-09:15:47 three couples «familia <Surname> <Husband> și <Wife>, …» cut across
  pieces → "…and <Surname>. the <Surname> <Husband> family, and <Wife> and <Surname>, <Husband>. <Wife>." Change: hold a
  piece that ends inside a run of today's names until the run ends. Marked.
- **Wrong verse reference / verse not matched (idea 3):** 09:40:16 «cum spune Psalmul în versetul 47» (Ps 106, announced at
  09:35:37) → "Psalm **4:7**"; then 09:41:44 Ps 106:47b «strânge-ne din mijlocul neamurilor» → "let us **draw near** from the
  midst of the Gentiles" (published: "gather us from among the nations"). Change: «versetul N» with no chapter keeps the
  psalm/chapter announced last; never split a two-digit verse number into chapter:verse. 09:35:51 Ps 106:1 caption began
  mid-verse "thanks to the Lord, for he is good,". Marked.
- **Negation lost or invented (idea 5 / 35):** 09:57:17 «**N-am** fost în gândul meu înainte să mă ridic aici» → "I **was** in
  my thoughts before I stood up here" (the guard missed «n-am»); 09:54:14 «dar **noi** ca biserică» heard «nu-i ca biserică»
  → "but it **is not** as the church"; 09:42:26 «Noi n-am fost sortiți» shown alone (object «eșecurilor» in the next piece) →
  "We have not been chosen" (and «sortiți» = destined). Marked.
- **Testimony words (glossary / idioms):** 09:56:25 «cărucior cu rotile» → "a **chariot** with wheels" (= wheelchair);
  09:55:38 «în amândouă rânduri(le)» → "in both **rows**" (= both times); «duhul (mi s-a localizat / urca)» about a dying
  man's breath → "the Spirit"; 09:54:58 «la Canalul Morții» (poarta morții?) → "the Valley of the Shadow of Death" (a Bible
  phrase not said); 09:43:14 «bătaie cu pumnul în piept» → "a fist in the chest" (= beating one's chest); 09:43:53 «nu doar
  sonoră» → "sonora" (untranslated). Rows: cărucior cu rotile = wheelchair, în amândouă rândurile / de amândouă dățile =
  both times, bătaie cu pumnul în piept = beating one's chest. Marked.
- **Stock phrases added 2026-11-29 (at the user's request, live):** «rugăciune în comun» = prayer together, «rugăciune de
  cauză» / «prima cauză» = prayer for (special) requests / the first request: rows in `data/idioms.csv` and entries in
  `engine.CHURCH_PHRASES`. Not in the installed app yet.
- **First word 13-20 s for a speaker who barely pauses (09:35-09:44, 09:53-09:58):** mt stays 1.1-1.6 s, so the wait is the
  phrase cut: pieces of 10-14 s («…și vrem să-i aducem lui Dumnezeu mulțumire și închinarea noastră să fie primită»). Alerts
  "captions behind 10-12 s" every minute; one piece first word 20 s (09:58:01). Change: a hard cap on piece length in Quality
  (~8 s / ~20 words) cutting at the best comma or conjunction («și», «dar», «căci», «că»), with the Gemma context (idea 4)
  carrying the sentence on. Bench on this stretch for first-word time vs meaning.
- **10:00-10:11 exhortation on church unity: meaning reversed on screen in a sensitive talk (P1, all marked).**
  10:03:37 «Dumnezeu și-a **înnoit** bunătatea» heard «înoit» → "God has **exhausted** His goodness"; 10:03:43 «**N-a** spus că
  vrea să **nimicească** biserica asta» (heard «neimicească») → "He said that he wants to **defile** the church" (negation
  dropped too); 10:02:46 «nu lovesc în nimeni» heard «mă lovesc» → "I don't **love** anyone" (10:04:27 right: "I am not
  attacking anyone"); 10:06:13 «cine va fi aici nu contează, dacă Isus e păstorul» → "it doesn't matter if Jesus is the
  pastor" (comma moved: subject lost); 10:07:24 «nu poți să spui [nimic]. Totul depinde de noi» merged → "you cannot say
  everything depends on us"; 10:06:22 a rhetorical «nu vreți ca cei ce au plecat să vină înapoi?» → statement "you do not
  want those who have left to come back"; 10:10:06 «și n-am spus-o / bătând în dreptul nimănui» split → "and I haven't said
  it."; 10:09:40 «Duhul Sfânt de cinstit» → "the Holy Spirit **honors**"; 10:01:57 «ne uităm, căutăm» → "we **forget**" (the
  «uităm» idiom row matched but «ne uităm» = look was not applied); 10:01:44 «ne-am rărit» → "I have become distant";
  10:03:47 «Marți seara» heard «Mar sera» → "But sir"; 10:03:03 «nu mai zic» (not to mention) → "I no longer say";
  10:01:20 «certuri» heard «corturi» → "fought in tents".
  **Changes:** (a) recogniser boost «și-a înnoit bunătatea», «își înnoiește», «nimicească», «lovesc în nimeni», «Marți
  seara», «ne-am rărit»; (b) Gemma prompt: a sentence that says God is exhausted / wants to destroy His church contradicts
  the speech around it — flag for the retry (idea 5 guard: a negation in the source «n-a» missing in the English is already
  a check, it missed «N-a spus că»); (c) idiom rows «nu mai zic (de)» = not to mention, «ne uităm (la / în jur / căutăm)»
  = we look, «a nu lovi în nimeni» = not to attack anyone, «a se rări» = to thin out; (d) a piece ending on «nu poți să
  spui» / «n-am spus-o» is held (idea 35 open piece).
- **Verse cut short (idea 3):** 10:05:08 Ez 22:28 «Zic așa vorbește Domnul, și Domnul nu vorbește» → "saying, ‘The Lord God
  says,’ when the Lord has" (the verse's "not spoken" cut: reads as the opposite); 10:04:50 Ez 22:26 «și ce este necurat»
  dropped. Change: never end a verse caption before the verse's negation; when the speaker's words end at the verse end,
  show to the verse end.
- **Recogniser near-misses, 10:23-11:28 (idea 28, marked):** 10:32:17 «hrană tare» (solid food, 1 Cor 3:2) heard «rana ta» /
  «hranatare» ×5 → "your **wound**", "that **offends me**", "**chewing**" (boost «hrană tare», «lapte și hrană tare»);
  10:33:15 «rămâne în picioare» → "remains **in the feet**" (idiom row: stays standing), 10:33:51 → "remains on the
  throne"; 10:30:35 «Bun venit» → «Bun, veniți» → "Good, come"; 11:26:00 / 11:25:00 «colecta» heard «corectă» → "many
  churches… no longer do it **correctly**"; 11:25:50 «prin cec» heard «prin cer» → "through **heaven**"; 11:24:46 «chioșc»
  (the new giving kiosk) → "crack", "Chios"; 11:22:36 «sanctuarul» heard «sectorul» → "church **sector**" (×3); 11:21:41 /
  10:03:47 «Marți seara» heard «Marsera» → "in the evening" / "But sir" (the day lost); 11:23:56 «AG… în Macon, Georgia» →
  "**God**, who is the center in Make in **Gheorghiță**" (Georgia into a first name: idea 26?); 11:19:59 «Operation Christmas
  Child» / «shoebox» → "Aration Christ Charles Shubaks Ghes", "203 **subs**", "Hristos Chal", «bax» → "bags" (the phrases are
  in `CHURCH_PHRASES` since 11-08 but the «Christmas → Hristos» rule of 11-15 now breaks the program name: never map
  «Christmas» when «Operation» / «Child» is next to it); 11:27:01 «decembrie 25» → "December **255**" (idea 25 number at a
  join); «cu Colinda» untranslated (= caroling).
- **Verse matching on the Romanian side (idea 3):** 10:25:26 Mt 9:13 «ci pe cei păcătoși» heard «și pe» → "I came not to call
  the righteous, **and the sinners**" (reading announced at 10:23:12: Mt 9:1-13 should have been the verse source); 10:24:04
  Mt 9:3 «omul acesta hulește!» → empty translation (`empty_mt`; a filter on "blasphemes"?).
- **English sermon (10:48-11:18, EN→RO, P1 items marked):** 11:14:04 "Christ's blood proclaims mercy" → «Sângele
  **Crăciunului**» (NLLB: Christ → Christmas); 11:15:07 "He's at the center" heard "We're" → «Suntem în centrul tuturor
  lucrurilor»; 10:57:32 "do not remain spiritually **im**mature" heard "mature" → «nu rămâne matur spiritual»; 11:04:41 /
  11:08:01 broken Romanian «încă păstra mea face aceleași lucruri am fost de a face», «modul în care am folosit pentru a fi»
  ("used to"); 11:14:56 second half dropped (idea 32); 11:17:36-11:18:05 «…că el a fost. / Să servesc.», a stumble "and i and
  and s dedicating" → «și **eu și cu ea** ne-am dedicat», invented «împreună cu toți cei din casa ei»; verses: 11:05:08 Ps
  73:3 Cornilescu spliced onto a partial («Pentru că am fost Căci mă uitam cu jind…»), 11:07:10 Ps 73:25 shown twice + «Dar
  tu.», 11:05:44 "Psalm 73" heard "33", 11:09:08 Heb 8:6 / 11:11:05 Heb 10:34 / "It is finished" («S-a isprăvit») free
  instead of Cornilescu though announced; names: "Hebrews" → «ebraică» / «scrisorile evreilor» (= Epistola către Evrei),
  "Stefan Chalmare, Mihai Vitazul" (= Ștefan cel Mare, Mihai Viteazul), the English recogniser forcing today's names
  («Wih <name>, Justin Fon» for "with John… Gospel"), "Hebrews" heard «hibris»; register: «Cristos» (→ Hristos) ~10×,
  «un mare marele preot» ×2, «pune-te în pantofii», «piatră de temelie» for "capstone", «să te urmăresc» for "follow you",
  «Vă mulțumim… le dați» to Jesus (idea 11), «nebună» for a man (idea 13), «nu-mi explică», "next slide, please" captioned
  ×2; 11:27:39 "December 14th" split → «1 decembrie… 4 decembrie», "practice" → «practică / exercițiu» (= repetiție).
  English pieces taken as Romanian («înainte să de for sex vs.», 10:49:51) and Spanish «Durante el sistema» (11:18:51) shown.
  **Changes:** EN→RO glossary after NLLB (Christ = Hristos never Crăciun, Hebrews (book) = Evrei, practice (choir) =
  repetiție, follow (Jesus) = a urma, capstone = piatra din capul unghiului); EN verse matching to Cornilescu when the
  reference was announced (the same path as RO→EN); drop a stage instruction to the media team ("next slide (please)");
  Romanian historic names table (Ștefan cel Mare, Mihai Viteazul); today's names not boosted in the English recogniser when
  the piece has no Romanian cue (idea 14 side effect).

## 38. First word on screen 9-20 s when the speaker barely pauses: cap the piece length in Quality — `done` — P1 — (2026-11-30): a cap on sentence length in Quality, 8 s / 20 words, cut at the best comma, pause or conjunction and never after a held word; bench on the 11-29 clips: first word median / p90 8.6 / 16.6 → 9.0 / 13.1 s, > 15 s 103 → 9, max 23.1 → 15.8 s (09:35-09:44: 12.6 / 18.1 → 10.4 / 13.6 s); translation 0.79 / 1.41 → 0.69 / 1.02 s; luigi-mitoi chrF++ 64.76 → 65.31 and BLEU 40.32 → 40.10 against the same code with no cap · 2026-12-01 (11-29 evening): already in Quality (live 0.1.4 had no cap: 10.7 / 17.8 s); the evening clips replayed: first word 8.5 / 11.5 s, none over 15 s

- **Evidence (log `2026-11-29_081948`, Quality, 2026-11-29 morning):** first word on screen median **8.9 s**, p90 **17.6 s** (earlier services 5-7 s); 13 phrases at 20-22 s (09:58:01, 10:09:43, 10:23:32, 10:25:55, 10:33:36, 11:14:56, 11:18:42, 11:19:12, 11:20:09, 11:24:17, 11:51:58, 11:52:39). Translation stays 1.0 s (p90 1.8) and recognition 0.3 s, so the wait is the phrase cut: audio per piece median 4.8 s, p90 11.0 s; pieces of 10-14 s from speakers who barely pause (09:35-09:44, 09:53-09:58, the 11:19-11:28 announcements: «…și vrem să-i aducem lui Dumnezeu mulțumire și închinarea noastră să fie primită»). "Captions behind 10-12 s" alerts every minute in those stretches. Recurring: 11-15 "captions behind ~9-10 s".
- **Change:** a hard cap on piece length in Quality (~8 s / ~20 words) cutting at the best comma or conjunction («și», «dar», «căci», «că», «pentru că»), never on a word idea 35 holds; Gemma's context (idea 4) carries the sentence on. Bench on the 09:35-09:44 stretch of `2026-11-29_090000.wav` for first-word time against meaning slips at the cut, and on the corrected sermons.
- **Effort:** medium.
- **Seen again (2026-11-29 evening, log `2026-11-29_180221`, Quality, P1): first word median 10.7 s, p90 17.8 s, 11 phrases at 20-21 s** (18:10:04, 18:31:34, 18:34:41, 19:27:42, 19:27:59, 19:29:13, 19:39:48, 19:40:17, 19:52:15, 19:53:09, 19:53:35). Recognition 0.28 s and translation 1.17 s (p90 2.24), so again the piece length: audio median 6.2 s, p90 10.8 s; pieces of 30-50 words from the guest preacher (19:27:42, 19:40:17). Worse than this morning (8.9 / 17.6 s). Same change.
- **2026-12-01:** nothing new: the morning's cap (8 s / 20 words) was not in the installed 0.1.4. The evening clips replayed with it: first word median / p90 8.5 / 11.5 s (guest sermon 19:24-19:54: 8.6 / 11.4 s), none over 15 s; translation 0.76 / 1.12 s, recognition 0.27 / 0.29 s; unchanged by this round.
- **Seen again after done (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording, P2): first word on screen median 11.3 s, p90 14.5 s** (the 12-01 replay with the cap: 8.5 / 11.5 s; 11-29 morning 8.9 / 17.6 s). The cap works (audio per piece median 5.1 s, p90 8.1 s, none slow), recognition 0.31 s and translation 1.09 s (p90 1.52), yet latency from speech end to caption is median 6.0 s, p90 7.9 s: ~4.5 s are spent outside recognition and translation (holds of idea 35 waiting for the next piece? the queue? the voice?). **Change:** log each stage's wait per piece (hold, gate, queue, reveal) and find where the 4.5 s go; bench on a clip with the guest sermon (10:58-11:29). Effort: small.
- **Seen again after done (2026-12-20 morning, log `2026-12-20_084818`, Quality, installed 0.1.6, P2): first word on screen median 11.0 s, p90 14.6 s** over 1,123 shown pieces (12-06: 11.3 / 14.5 s), latency from speech end median 5.5 s, p90 7.8 s, while recognition is 0.28 s and translation 0.91 s (p90 1.29); audio per piece median 5.2 s, p90 8.4 s, none slow. So ~4 s per piece is still spent outside recognition and translation, as on 12-06. Live Voice was on (875 voice items, 0 listeners for most of the service). **Change:** the 12-06 step first (log each stage's wait per piece: hold, gate, queue, voice, reveal), then replay `2026-12-20_084813.wav` with Live Voice on and off. Effort: small.
- **Seen again after done (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, P3): first word on screen median 9.3 s, p90 13.2 s** over 290 shown pieces (morning 11.0 / 14.6 s), latency from speech end median 4.3 s, p90 6.8 s, while recognition is 0.28 s and translation 0.55 s (p90 0.93; NLLB on the English sermon); audio per piece median 4.6 s, p90 7.7 s, none slow. So ~3.5 s per piece is still spent outside recognition and translation. Live Voice: 241 items (236 sentences, 5 summaries, 17 summary requests), spoken **median 7.4 s, p90 12.1 s, max 22.1 s after the speech ended**. Same change as the morning (log each stage's wait; replay with Live Voice on / off).
- **Seen again after done (2026-12-24 / 25 evenings and 2026-12-27 morning, installed app, Quality, P3): first word on screen median 10.8 s, p90 14.3 s** (881 shown pieces, 12-24 / 25) **and 8.8 / 13.7 s** (588 pieces, 12-27); latency from speech end 5.3 / 8.0 and 3.6 / 7.3 s; recognition 0.3 s, translation 0.9 s (p90 1.3-1.4) on both, 1 slow piece. Same open step: log each stage's wait.
- **Seen again after done (2026-12-27 evening, log `2026-12-27_174828`, Quality, P3): first word on screen median 10.8 s, p90 14.5 s** over 615 shown pieces; latency from speech end 5.5 / 7.6 s; recognition 0.3 s, translation 1.0 s (p90 1.4), no slow piece. Same open step: log each stage's wait.

## 39. The translator writes a saved name the speaker did not say — `done` — P2 — (2026-12-01): the system prompt's example name was a saved person («fratele Ilie Puha»): now «Ilie Rădulescu»; the guard flags a saved / today's name word the Romanian piece and the one before don't have, retries with a note, else takes the name out ("The brother was saying here."); bench: the marked line right

- **Evidence (2026-11-29 evening, log `2026-11-29_180221`, Quality):** 19:25:43 «Spunea fratele aici.» (the brother was saying here; the brother who had just preached in English) → "**Brother Ilie Puha** was saying here." The name is in no part of the Romanian piece or the one before; Ilie Puha is a saved name (idea 6's «fratele Ilie Puha» rule) and Gemma filled «fratele» with it. A wrong person credited on screen.
- **Done 2026-12-01:** the system prompt's example «(fratele Ilie Puha = brother Ilie Puha)» named a saved person: now «Ilie Rădulescu» (only the name: a reworded example, "«fratele» alone = the brother", cost luigi-mitoi chrF++ 0.5; this one: chrF++ 65.36 → 65.62, BLEU 40.25 → 40.49). `guards.check` (names=…): a word of a saved or today's name in the English (not an English word, not a Bible name's English) that neither the piece nor the one before has → retry, then retry with a note ("«fratele» alone is the brother"), else the name words go ("Brother Ilie Puha was saying here." → "The brother was saying here."). The Names line already came only with a name in the piece. Bench (clips): the marked line right.
- **Change:** after translation, a saved / today's name in the English that has no match in the Romanian piece (or the previous one) is removed ("The brother was saying here") or the piece is retried without the Names line, like the God-word check of idea 23; the Names line is only sent when the piece has a name-like token. Bench: this line plus the 11-15 clips (no name lost where one was said).
- **Effort:** small.

## Live notes, Tuesday evening 2026-12-01 (installed app 48556f8, Quality, auto, captions paused all evening; log `2026-12-01_192440`, recording `2026-12-01_192426.wav`)

- 19:31:26 (song, idea 12 / 18): a sung line taken as English, «Zechte speech or strădire can be in correct to the.» → EN→RO «Zechte discurs sau strădire poate fi în corect la.» A lone English piece between Romanian song lines, with Romanian tokens («strădire») — the 11-15 rule (no EN→RO from a piece with 2+ non-English words) did not stop it. Marked.
- 19:31:09 (idea 23 / 9): song title «păzește-ți piciorul, străine, când vii în cortul întâlnirii» → "keep your foot from **straying** when you come into the tabernacle" (străine = vocative "stranger"); the repeat 19:31:21 «păzește-ți piciorul străine când vii» → "**foreign**, when you come". Glossary row «străine» as a vocative → "stranger". Marked.
- 19:32:40 (song, recogniser): «osana» heard «o sana» → "a song of praise and glory"; «gata de zbor, gătită de mire» heard «gătită pe mine» → "prepared by me". Song lyrics, so low priority (captions would be on the song key). Marked.

- 19:37-19:39 (idea 3, verses): 1 Cor 1:4-10 read and captioned from WEB — mostly right, three slips. 19:38:45 (1:7) "not in any way, **so that you come behind in no gift**, waiting for…" after the previous caption already ended "so that you come behind in no gift," (the verse tail given twice across two pieces); 19:39:13 (1:10) «Vă îndemn, fraților!» → "**I urge you, now I beg you**, brothers…" (the speaker's rendering kept beside the published words); 19:39:27 «…și o simțire a mine» → "…in the same judgment. **mind.**" (a trailing misheard word not dropped). Marked all three.
- 19:39:00 (idea 2 / 28, regression): «cu Fiul **Său**» written «Fiul **Satu**» — the 11-29 evening «Satu Mare» boost / near-miss repair turned «Său» into «Satu». The English was still right here ("his Son"), but «Satu» alone should never be repaired in without «Mare». Marked.
- 19:39:32 «Până aici, Cuvântul lui Dumnezeu.» → "**Until now**, the Word of God." (should be "Thus far the Word of God" / "This is the Word of God"); 19:37:42 «să ne adăpăm sufletul» → "**quench** our souls" (water our souls). Glossary rows, small.
- 19:47:12 (idea 35 / 20, segmentation): a piece cut mid-clause, «…să mai ne mustre acolo unde trebuie, chiar dacă **multora.**» / «**nu place** lucrul acesta.» → "…even if it is to many." / "do not like this thing." (even if many don't like it); also 19:46:38 «și să rămânem într-o.» / «atitudine de închinare…» → "and to remain in one." / "an attitude…". A piece ending on a dative pronoun («multora», «mie», «lor») or on «într-o / într-un / o / un» should be held. Marked.
- 19:43:59 (idea 37): the congregation praying aloud together «Halina și brotarea! Aleluia! Vine cuvânt! S Viei Cristul!» → "**Halina and the brothers!** Hallelujah! The word comes!" (an invented name on screen). Marked.
- 19:47:59-19:49:10 (idea 23 + idea 11): the preacher's repeated rhetorical question «**Când am mulțumit**, poate, ultima dată pentru frații noștri?» (when did we last give thanks…?) is cut in two and read as a statement: "for His brothers, **when I thanked, perhaps.**" / "the last time for our brothers."; again 19:48:37 / 19:49:10 "When we were thankful for the church…", "to discontent **when we have been thankful** for our brothers". Also «Pavel, mulțumesc lui Dumnezeu pentru frații lui» → "for **His** brothers" (Paul's, not God's: idea 11). **Change:** «Când am + past participle …» opening a sentence with no main clause after it = a question "When did we last …?"; hold «poate» at a piece end. Marked.
- 19:57:14 (idea 36 / 9, key word of a talk): «să ne binecuvinteze cu **destoinicie**» → "bless us with **boldness**"; the next piece «Ce înseamnă un om **destoinic**…» → "a **worthy** man" (fit, capable, qualified — the speaker defines it as «chemat de Dumnezeu, capabil»). The talk's theme word, likely said again and again: glossary rows destoinic / destoinicie / destoinici = capable, fit (2 Cor 3:5-6 «destoinicia noastră vine de la Dumnezeu» = "our sufficiency is from God"). Marked.
- 19:51-19:56 the song (no song key): every scrap «această sărbătoare», «se duce închina», «stau copii» / «copiate» captioned as one- or two-word lines ("this holiday", "copied") — would have flashed on screen if captions were on (idea 18).
- 19:58:26-20:00:50 «destoinicie» again, three more renderings: "with dignity, with **worthiness**", "the apostle lives out his **dignity**" (19:58:35), and later pieces; the theme word never comes out the same way twice (same rows as above). Also 19:58:52 filler «sau, **știu eu ce** să facă» → "or, **I don't know what to do**" (= "or whatever"): idiom row «știu eu ce / știu eu» = "or whatever".
- 20:00:57 «destoinicia chemării … destoinicie în slujire» → "the **diligence** of the calling — diligence in ministry" (a fifth rendering). Possibly also a recogniser confusion: 19:56:58 «autorul uman este un om cu **demnitate**» and 20:00:05 «Chemarea lui Dumnezeu se face cu **demnitate**» may be «destoinic(ie)» heard as «demnitate» — check on the recording (talk 19:56-20:01); if so, boost «destoinic / destoinicie / destoinicia» (idea 28).
- 20:08:08 (idea 25 / 35, a cut inside a name): «După cântare, **rugăm pe fratele David.**» / «**Braescu** să ne motiveze în următoarea rugăciune…» → "After the song, **we pray for brother David.**" / "Braescu to motivate us…" (we ask brother David Braescu to lead us). Cut between first name and surname, and «a ruga pe X să …» (to ask X to) read as "pray for". **Change:** never cut after «fratele / sora + one capitalised word» when the next word is capitalised; hold «rugăm pe fratele X» to the «să» clause (it is a request, not a prayer). Marked.
- 20:09-20:12 second song: same as the first, scraps captioned word by word; worst: «amenin.» (a sung «amin») → "**threaten.**", «lac lo» → "the lake", «cu data semănat» → "with the date signed". A one-word song scrap that is not in the lexicon as a whole sentence should be dropped (idea 17's scrap rule extended to song stretches).
- 20:14:59 (idea 3 + 28, verse not matched, wrong book): Romans 9:24-26 read after «Romani 9 … versetul 24»; 9:25 «După cum zice în **Osea**» heard «în **Oia**» → "As it says in **Isaiah**" (Hosea; the translator guessed a book), and the verse was split «…și prea iubită» / «pe ceea ce nu era prea iubită» → "and My beloved." / "**whom I have not loved.**" (WEB: "her 'beloved,' who was not beloved"). Neither piece was replaced by the published verse although the chapter was announced and 9:24 was matched. **Change:** «Osea / Oseea» boosted with the Bible books; an announced chapter's next verses (9:25-26 after 9:24) tried first for the following pieces. Marked.
- 20:17:24 the same prophet again: «prin prorocul **Osea**» heard «prorocul **OSI**» → "through the prophet **OSI**" (boost «Osea» as above). 20:17:30 / 20:17:40 a cut before the adjective: «nu venim la un Dumnezeu.» / «oarecare, …» → "we are not coming to **a God.**" / "any, …" (we do not come to just any god): hold a piece ending «la un Dumnezeu» after «nu» (idea 35). Marked.
- 20:24:06 (idea 28, recogniser): «și în toate numele Domnului să fie **slăvit**, Amin» heard «**slăbit**» (weakened) → "and in all the names of the Lord let it be **strengthened**" (should be "and in all things may the Lord's name be glorified"). «slăbit» after «numele (Domnului) să fie» is always «slăvit»: a `phrase_repair` rule, and boost «să fie slăvit». Marked.
- 20:23:07-20:23:47 (idea 6 / 9, names kept too literally): «Biserica Philadelphia» → "**Biserica Philadelphia**" three times (left in Romanian), "the Philadelphia Church" once. The name-keeping rule keeps «Biserica» with the name. **Change:** glossary row «Biserica Philadelphia» = "Philadelphia Church" (and «Biserica <Name>» generally = "<Name> Church"). Marked.
- 20:27:27 (idea 28, recogniser): «…să veniți la **adunare**» heard «la **Dunare**» → "to come to **the Danube**". `phrase_repair`: «la Dunare» after «a veni / a merge» in church talk = «la adunare». Marked. Same speaker: «Eu vreau să **recitesc** versetul 10» → "I want to **recite** verse 10" (reread); «duminică avem **Paștile**» (here the Lord's Supper, in December) → "the **Paschal feast**" — 20:44:23 the leader confirms it: «o să ne rugăm pentru duminică, stăm la **masa Domnului**», so «Paștile» here = the Lord's Supper / communion; a row only when «masa Domnului» or «Cina» is near (Easter otherwise).
- 20:28:33 (idea 3, same slip as 19:39:13): the speaker's «Vă îndemn, fraților,» (its own piece) → "I urge you, brothers," then the published 1:10 "**Now I beg you, brothers**, through the name of our Lord…" — the address twice on screen. When the published verse starts with the address and the previous piece was only that address, drop the previous piece or start the verse after the address. Marked.
- 20:28:47 (idea 35, negation at a cut): «Într-o unitate, într-o părtășie, într-o colaborare frățească, **nu se poate**» / «ca Dumnezeu să iasă binecuvântarea, dacă nu-i unitate…» → "In unity, in fellowship, in a brotherly cooperation, **it is not possible.**" / "so that God may bring out the blessing, if there is no unity…" (it is not possible for God's blessing to come if there is no unity). Read alone, the first caption says the opposite. **Change:** hold a piece ending «nu se poate» when the next starts with «ca / să». Marked.
- 20:31:16 (idea 3 / 23): «…și bucurie în suflet, **că nu-i mult** / și cel ce vine va veni» (Heb 10:37, "yet a very little while, and he who comes will come") → "because **it is not much.**" / "and he who is coming will come." — idiom row «nu-i mult (până)» = "it won't be long"; the verse wasn't recognised (a loose quote).
- 20:44:33 / 20:44:40 (idea 35 / 20, a cut after a clitic): «…la masa Domnului și **să ne.**» / «**îmbrăcească Dumnezeu**, să ne atingem de el» → "…and let us." / "**clothe God**, let us touch Him" (may God clothe us). A piece must never end on a bare clitic «să ne / să te / ne / vă / îl»: hold it (the same family as «într-o.» at 19:46:38 and «multora.» at 19:47:12). Marked.
- 20:46-20:49 fourth song («Doamne, bunătatea Ta»): the worst song captions of the evening — «harul tău, în tot mai mult să.» → "**your war**, in all more to."; «(nimeni) pe pământ, cum ești tu?» (no one is like You) → "on earth, **how are you?**"; «Tot mai mult is a skül» → "more and more is a skill". 26 song pieces in 3 minutes, most of them 2-5 words. Strong case for turning automatic song detection on, or at least dropping song pieces of ≤ 4 words (idea 18). Marked.
- 20:51:51 (idea 9, glossary): «și ne împărtășim **și azima**» / «și rodul viței…» → "and we partake of **the cup**" (azimă = unleavened bread, "the bread"). Row «azimă / azima» = the bread (unleavened bread). Also 20:51:33 «Am venit și ne-am împărtășit» heard «A venit și a ne împărtășit» → "**He** came and shared with us" (recogniser; the translator followed it). Marked.
- 20:53:09-20:54:12 (idea 3): 1 Cor 1:17, 21, 23-24 read and captioned from WEB, mostly right. Slips: «și în Cartea I» / «Corinthni, capitolul 1…» cut inside the book name → "and in **the First Book**" (never cut after «Cartea I / II» or a bare ordinal before a book); 1:17 «…nu să botez, **spunea el**,» → "For Christ sent me not to baptize, **he,**" (the speaker's aside half kept inside the verse); 1:21 split so the first caption reads "that in the wisdom of God, the world through its wisdom didn't know God, it was God's" / "good pleasure…" (a published verse cut at the piece boundary mid-phrase). Marked.
- 20:56:00 (idea 28, recogniser): «și astfel **roada** Duhului» heard «**roata** Duhului» → "thus **the wheel of the Spirit**" (the fruit of the Spirit, Gal 5:22; the same speaker said «să rodim roada Duhului» correctly a minute before). `phrase_repair`: «roata Duhului» → «roada Duhului»; boost «roada Duhului». Also 20:55:51 «cu **căință**» → "with **humility**" (repentance / contrition): glossary row. Marked.
- 21:00:23-21:00:49 (idea 23, colloquial idioms): «că din aia, că din aia, **așa și pe dincolo**» → "…and **also for the beyond**" (= "this and that, and so on"); «(ne) **uităm în stânga**, ne uităm în dreapta» (the recogniser dropped «ne») → "we **forget** to the left, we look to the right" (we look left and right); «parcă de multe ori nu ne rugăm și nu parcă» → "…and it's not just as if we don't" (garbled). Rows: «așa și pe dincolo» = and so on; «uităm în stânga / dreapta» = look; low effort.
- 21:02-21:04 fifth song («Mi-am făcut un adăpost în Domnul»): «Domnul Dumnezeu **atotputernic**» heard «a tot putem» → "the Lord God **has done everything**" / "has made it all possible for us"; worst: «(e) Dumnezeu atotputernic» heard «**nu** Dumnezeu a tot puternic» → "**not** God is all-powerful" — a song scrap turned into a denial of God's power. Boost «atotputernic» (a church word, it should never split into «a tot putem»); a negation guard (idea 5) on song pieces: «nu» + God word with no verb → drop. Marked.
- 21:07:49 (idea 3 / 2, a Bible name lost): «Apostolul Petru i-a zis: **Enee**, Isus Hristos te vindecă» (Acts 9:34) heard «**Ene.**» (cut there) → "Apostle Peter said to him, "**You.**"" / "the Lord Jesus, He heals you…". Aeneas dropped, and the verse not matched although the wording is close to Cornilescu. «Enee / Eneas» should be in the Bible-names list (idea 6) and a vocative Bible name must not end a piece. Marked.
- 21:15:40 (idea 26 / 39, name repair invents a surname): «**Citea** fratele Marian aici despre…» (brother Marian was reading here about…) heard «Ctea» → repaired into a saved surname «**Costea**» → "**Brother Marian Costea is here** about this." The verb is gone and a person is named who wasn't. Near-miss repair should not turn a sentence-initial verb-like token (Ctea → Citea) into a surname; a saved name repaired in only when the token is capitalised mid-sentence or after fratele/sora. Marked.
- 21:16:36 (idea 3, a wrong verse spliced): «Vreau să cred și cred lucrul acesta că atât Pavel, atât Apolo, atât Chifa Petru…» (the speaker's own sentence, I believe that Paul, Apollos and Cephas Peter all…) → the published 1 Cor **3:22** "whether Paul or Apollos or Cephas **or whatever else**." — matched only on the three names; the speaker's "I want to believe" is lost and "or whatever else" invented. **Change:** a verse match needs more than a list of names (≥ 4 content words besides names), or the verse's own verb. Marked.
- 21:18:29 (idea 9, glossary): «…mădulare în trupul lui Hristos, **suntem sudați**, suntem prinși mădular cu mădular» → "we are **judged**, we are caught, member by member" (welded / joined together); the next pieces say «ne-au sudat» again. Row «sudat / sudați / a suda» = joined (welded) together. Also 21:16:46 «Pavel e **tare**, Petru e tare!» → "Paul is **strong**" (the Corinthians' boast: "Paul is the best / great"): idiom row «X e tare» = X is great. Marked.
- 21:20:24 (idea 23, idiom): «oamenii promit **marea și sarea**, este o vorbă» → "people promise great things **and salt**, it is a saying" (promise the moon / the earth). Row «a promite marea și sarea» = promise the moon. Marked. 21:20:56 «cu Fiul **Său**» written «Fiul **Satu**» a second time (see 19:39:00): the regression is systematic.
- 2026-12-02 (idea 18, song detection replayed on log `2026-12-01_192440`, six songs, 169 song pieces / 592 speech pieces): with the default settings `SongDetector` would have held **0 / 169** song pieces. Cause: the "steady" test (crest ≤ 8 dB) never passes on this mix — song pieces have crest median 15.3 dB (p10-p90 13.6-16.6), speech 18.5 (16.1-22.2). The other two signs separate well: input level songs ≈ -20 dB vs speech ≈ -41 dB (+20 dB), words/s songs 1.1 (0.7-1.6) vs speech 2.5 (1.7-3.5). Replay with `max_crest_db` 15 / 16 / **17** / 18: 53 / 95 / **140** / 141 of 169 song pieces held, speech wrongly held 2 / 4 / 4 / 4 — the 4 are the first spoken piece right after each song (one piece late to switch off). **Change:** `max_crest_db` 17 (or drop the crest test and rely on loud + slow), turn `live.song_detect` on, end song mode on the first quiet piece (input ≥ 10 dB below the song level) so the first spoken line is kept; bench on the earlier song clips (10-24, 10-25, 11-01, 11-22) before shipping. Effort: small.

## 40. Romanian left on the English screen: a whole sentence passed through, «Biserica Philadelphia» — `done` (2026-12-10) — P1

- **Evidence (2026-12-06 morning, log `2026-12-06_083713`, Quality, installed 0.1.5, no recording):** 11:02:36 (shown) «sus la nord, Galileea, Samaria la mijloc și Iudeea la sud» → "**Sus la nord, Galileea, Samaria la mijloc și Iudea la sud.**" (Gemma returned the Romanian); 10:56:12 (paused) «Vom deschide Sfinele Scripturi.» taken as English and shown as is; «Biserica Philadelphia» kept in Romanian at 10:14:35, 10:15:38 and 10:23:59 (paused), "the Philadelphia Church" at 09:40:08 (as on 12-01 20:23:07-20:23:47, three times).
- **Change:** after translation, an English caption whose words are mostly Romanian (lexicon words, not names) is retried with a note, else NLLB; a piece taken as English whose output equals its input is retranslated RO→EN (idea 12); glossary row «Biserica Philadelphia» = "Philadelphia Church" (and «Biserica <Name>» = "<Name> Church"). Bench: these lines and the 12-01 ones; no real name lost.
- **Effort:** small.
- **More evidence (2026-12-06 evening, log `2026-12-06_175742`, Quality, P1):** 19:41:55 «pentru că noi trăim în lumină, slăviți să fie Domnul Amin.» → "because we live in the light, praise be to **Domnul Amin**." (the sermon's last line, Romanian left on the English screen). Same change.
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) God words left in Romanian (Domnul, Amin…) are put in English; a caption still mostly Romanian is translated again by NLLB; row Biserica Philadelphia = Philadelphia Church (right in two corrected sermons). 0 → 1 of 1.
- **Seen again after done (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, shown, P1): one Romanian word in an English caption still passes.** 09:48:50 «în brațul lui Dumnezeu **Atotputernic**» → "into the arm of God **Atotputernic**"; 11:32:30 «două misiuni, **Iehova Ire**» → "two missions, **Iehova Ire**" (Jehovah Jireh). Before the fix (2026-12-08 evening, log `2026-12-08_190052`, installed 0.1.5 (before the 12-10 fixes), Quality, paused): 19:54:41 "we will praise **Domnul Vara** again", 20:38:57 / 21:29:48 "**Biserica Philadelphia**", 20:58:12 "waste, **Orice**, …". **Change:** glossary rows Atotputernic(ul) = the Almighty, Iehova Ire / Iehova Jireh = Jehovah Jireh; the after-translation check also catches a single Romanian lexicon word (not a name) left in an English caption. **Effort:** tiny.

## 41. English → Romanian: Bible names left in their English spelling — `done` (2026-12-10) — P1

- **Evidence (2026-12-06 evening, log `2026-12-06_175742`, Quality, English sermon by NLLB):** "Paul" → «Paul» (18:36:36 «Paul, la fel», 18:48:08 «Îl vedem pe Paul») though 18:38:53 gave «apostolul Pavel»; "Elizabeth. Zacharias." → «Elizabeth.» «Zacharias.» (18:35:18; Elisabeta, Zaharia); "Ruth" → «Ruth» (18:47:17; Rut); "Stefan" (Stephen) → «Stefan» (18:36:20; Ștefan); "Joseph" left in «primul lucru pe care îl face în **Joseph**» (18:30:15) and «**Josef!**» (18:30:21), elsewhere «Iosif»; "Shadrach, Masak and Ebenego" → «Șadrac, **Mașak** și **Ebenego**» (18:38:28; Meșac, Abed-Nego); "Bazalel… Bazal" → «Bezalel», «Bazal» (18:32:42-18:32:46; Bețaleel). Earlier: 11-08 evening (idea 13) "Abraham" → «Abraham», "Paul" → «Paul».
- **Done 2026-12-10 (2026-12-06 evening):** (branch `fix/2026-12-06-evening`, before → after on the recording, Quality) `data/bible_persons.csv` (~85 names) puts the Romanian spelling in NLLB's input, so NLLB declines it («scrisoarea lui Pavel»); rare names by sound (Masak, Ebenego, Bazalel). Today's and saved names, name + surname, brother / sister + name and lists with an unknown name are kept. 0 + 1? → 7 of 8; the 8th ("Stefan", kept by a saved «Ștefan …») fixed after the run, by test only.
- **Change:** an EN→RO pass after NLLB with a Bible-persons table English → Cornilescu (Paul = Pavel, Peter = Petru, Stephen / Stefan = Ștefan, Elizabeth = Elisabeta, Zacharias / Zechariah = Zaharia, Ruth = Rut, Joseph / Josef = Iosif, Shadrach / Meshach / Abednego = Șadrac / Meșac / Abed-Nego, Bezalel = Bețaleel, Abraham = Avraam…), built from the WEB / Cornilescu verse pairs the app already has, with the English recogniser's near-misses (Masak, Ebenego, Bazalel, Josef) matched by sound like `names.repair_ro`; inflected with the Romanian context («lui Pavel»). Tests on these lines; a church member's name (today's names) is never changed.
- **Effort:** small.
- **Seen again after done (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, English sermon by NLLB, shown, P1): Job, James and Abraham, 5×.** 10:26:11 "Job. We find this in the book of Job" → «**O slujbă.** Aflăm acest lucru în cartea Iov» (Job as "a job"); 10:26:07 "we can call him brother Job" → «să-l numim **fratele lui Iov**» (Job's brother); 10:26:24 "jobs," (Job's) → «**locuri de muncă**»; 10:32:34 "Brother James says here" → «spune **fratele James** aici»; 10:38:06 "Abraham and says" → «Și **Abraham** a spus» (10:38:02 and 10:38:25 «Avraam» right). `data/bible_persons.csv` has no Job and no James. **Change:** rows Job = Iov (a capitalised "Job" mid-sentence, after brother / book of, or with a chapter number), James = Iacov (the apostle / epistle); "brother Job" = «fratele Iov»; find why "Abraham" at a piece start passed. Tests on these lines. **Effort:** tiny.

## Live notes, Sunday morning 2026-12-20 (installed app 0.1.6 fa4e7e6, Quality, auto, ProPresenter off, Live Voice on; log `2026-12-20_084818` in ~/Library/Logs/Live RO2EN, recording `2026-12-20_084813.wav`)

- **Pace (idea 38):** first word median 10-14 s through the whole first hour (prayer, John 5 reading, exhortation), with "captions behind 9-11 s" alerts every few minutes at queue 0-1; translation itself 0.7-1.2 s. The 8 s / 20-word cap in Quality is not holding the first word under ~10 s with a long-sentence speaker. Live Voice was on (0 listeners): check on the recording whether it slows the recogniser (replay with and without voice).
- **Recogniser, «să cântăm» (idea 28):** 09:02:04 «să **căutăm**» → "Let us **seek**…", 09:02:21 «Haideți să **cădăm** împreună» → "Let us **fall down** together" (both "let us sing", in a carol introduction). Boost «haideți să cântăm», or a `phrase_repair` «să cădăm / să căutăm» + «împreună / colindele / cu toții» → «să cântăm». Marked.
- **Key word of the talk (idea 36): «scăldătoare» (the pool of Bethesda, John 5).** Often heard «scăltătoare»; rendered "bathhouses" (09:22:36), "a **slaughterhouse**" (09:23:35), "the **altar**" (09:25:21, 09:26:12), "the fountain" (09:26:06), "the **press on the scale**" (09:26:37 «e presa la scăltătoare»), "fight for me in the struggle" (09:27:03). **Change:** glossary row scăldătoare / scăltătoare = pool; boost «scăldătoare» (and «Betesda») when John 5 is announced (the announced chapter's rare words, idea 28 2026-12-10). Marked.
- **Glossary rows (idea 9 / 23):** «în voia lui Dumnezeu» → "pleasing to God" / "to the pleasure of God" three times (09:09:15, 09:09:21, 09:11:52) right after 1 Jn 5:14 "according to his will" (= "in God's will"); «păstorii» → "the **pastors**" in a nativity carol (09:04:06; shepherds); «tămăduit» → "**submissive**" (09:28:25; healed); «să ne nevoim» → "to need" (09:10:49; strive); «rezidească» → "**reside**" (09:25:13; rebuild); «Tot Ioan spune» → "**Yet** John says" (09:08:34; John also). Marked.
- **Verses (idea 3), John 5:1-9 and Mt 18:19:** published text mostly right, five slips: 09:10:17 Mt 18:19 "Again, assuredly I tell you, **Again, assuredly I tell you**, that if two of you will agree" / next piece "**agree** on earth…"; 09:21:05 Jn 5:2 "called in Hebrew, which has five porches" (**Bethesda dropped**, heard «de testa»); 09:21:25 Jn 5:3 "waiting for the moving of the water" twice across two pieces; 09:21:42-49 Jn 5:5 "A certain man was there who had been sick" / "**who was 38 years old**" (the number's meaning changed: 38 years ill); 09:22:18 Jn 5:8 "Jesus said to him," / "your mat, and walk" ("**Arise, take up**" dropped). Also 09:08:00/08 1 Jn 3:21 "Beloved!" then "Beloved, if our hearts…" (speaker's word kept beside the published one). Marked.
- **Recogniser, Bible names:** 09:24:05 «pe Neemia» heard «pe **Hemia**» → "a man named **Hemia**" though 09:23:52 «Nemia» gave "Nehemiah" 13 s earlier: once a Bible name is recognised in the talk, near-misses of it should be repaired to it (as today's names are). Marked.
- **Invented content from garbled recognition (idea 17 / 23):** 09:09:49 «…îngăciunile pe care le facem» → "binds the **sins** that we commit"; 09:10:57 «…să ne înnoim în engleză tpii de sin Page» → "renew our **hearts**"; 09:20:25 «pentru poalele lor» → "for their **souls**" (prob. «bolile»); 09:23:22 «mărit să-i fie numele» heard «**Măria** că îi sunt numele» → "**Mary**, whose name is forever" (boost already lists «mărit să fie numele Lui»: the «-i» form missed); 09:27:55 → "the Lord touched **David**" (no David); 09:28:20 «să nu pleci de aici» heard «pești» → "let us not **gossip**". The gate let all of them through: real-looking Romanian with one bad word. Marked.
- **Segmentation (idea 25 / 35):** 09:07:04 «…față de noi, **Te**» / «**rog**, Isus iubit, binecuvintează…» → "You" / "**love, Jesus loves**, bless this day" — hold a piece ending on «Te» / «Vă» before «rog». Marked.
- **Family list (idea 15 / 6):** 09:11:25 «familiile [Surname] [First] și [First]» (one couple: surname + both first names) → "the families of X, Y, and Z" (three families). Surname-first couples in a family list: keep "X, Y and Z" together as one family. Marked (names only in the marks, logs/).
- **Many voices (idea 37):** 09:13:05-09:13:22 the congregation praying aloud together, -35 dB → "I'm sorry for what I'm about to give. I pray that we give a **sacrifice**." Marked.
- **Songs (idea 18), music detection off, no Song key:** two carols captioned line by line, ~40 lines: «Mesia» → "**Messi** was born" (09:03:56), «Fiul cel din veci» → "the son of the **neighbor**" (09:04:49), «Iată, s-a născut Isus» → "Here is a **short** Jesus" (09:18:28), «Isus Mântuitorul» → "Jesus was born **saved**" (09:17:43), «El ne scapă din nevoi» → "he **escapes** from needs" (09:17:13, 09:18:37), «Betleem» → "Believe" (09:02:45). With Live Voice on, these are also spoken. Worth benching `live.song_detect` again on these two carols (09:02:30-09:06:15, 09:16:40-09:19:20). Marked.

## 42. English sermons: Bible books and Jesus' name mis-rendered in Romanian ("I say" = Isaiah, «Cel de-al doilea Samuel», «Isuse Hristoase») — `idea` — P2

- **Evidence (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, English sermon EN→RO by NLLB):** 19:32:17 "**Isaiah** chapter sixty-four, verse six says" heard "**I say** chapter sixty-four" → «**Eu spun** capitolul 64, versetul 6 spune» (the book lost; the verse itself was then matched); 19:35:28 "Second Samuel chapter seven verse twelve through thirteen" → «**Cel de-al doilea Samuel** capitolul șapte versetele 12-13» (2 Samuel); 19:29:13 "Jesus Christ." (the answer to "Who is scripture talking about here?") → «**Isuse Hristoase.**» (a vocative: "O Jesus Christ!"; = «Isus Hristos.»); 19:40:32 Micah 5:2 "Bethlehem **Epreth**" (Ephrathah) dropped («Și tu, Betleeme»). Earlier: the morning's «Efeni» → Efeseni (idea 3, 2026-12-20 morning) on the Romanian side; children's program 18:25:40 "Carinius" (Quirinius) → «Carinius» (paused).
- **Change:** in the English recogniser output, "I say / I said" + "chapter N" → "Isaiah chapter N" (the same Bible-book repair the Romanian side has); EN→RO rows "First / Second / Third + book" = «1 / 2 / 3 + book» (Cornilescu: 2 Samuel, 1 Corinteni…); a bare "Jesus Christ." / "Jesus." as a whole piece is never put in the vocative (a row after NLLB: «Isuse Hristoase» → «Isus Hristos» unless the English addresses Him: "Lord Jesus, …"); the Bible-persons table (idea 41) gets Ephrathah = Efrata, Quirinius = Quirinius. Bench: these lines.
- **Effort:** small.

## 43. English false starts and self-corrections reach the Romanian caption («virgina bruth», «familia f», «rută regat») — `idea` — P3

- **Evidence (2026-12-20 evening, log `2026-12-20_174818`, Quality, installed 0.1.6, English sermon EN→RO by NLLB):** 19:39:43 "the virgin **bruth, uh** virgin birth" → «cu **virgina bruth**, nașterea virgină»; 19:33:18 "multiply your **f** family" → «Multiplicați-vă familia **f**.»; 19:26:51 "or pick a different **realm route**" → «alege o **rută regat** diferit»; 19:26:42 "the **compounds** on which I place for you" (commands) → «standarde și **compusi**»; 19:42:35 "no connection with God **ceased sub** sees something heavenly" → «**a incetat sub** vede ceva ceresc» (diacritics also lost: «relatie», «legatura»); 19:31:53 "the Lord comes to Adam and **even** says" (Eve) → «Domnul vine la Adam și **chiar** spune» (Eve lost); 19:36:32 "the Hebrew **tri tril uh** children" (dropped as low confidence: the whole line lost, not just the stumble).
- **Change:** before NLLB, drop an English stumble: a word fragment followed by "uh / um" and its corrected form ("bruth, uh virgin birth" → "virgin birth"), a lone letter before a word that starts with it ("f family"), and the first of two near-homophone words in a row ("realm route", "ceased sub sees" → "sees"); a low-confidence English piece with one stumble is cleaned, not dropped; the diacritics word list (idea 13) also covers relație / legătură / încetat. Bench: these lines; no real word dropped on the 12-06 evening English sermon.
- **Effort:** small.

## 44. The second recogniser had the right words and the caption used the wrong ones — `done` (2026-12-28): (a) the word swap; (b) the note left out after counting

- **Evidence (2026-12-27 evening, log `2026-12-27_174828`, Quality, recording `2026-12-27_174828.wav`; `ro` = the Romanian recogniser, used for the caption; `multi` = the multilingual one, already computed for every piece):** 8 wrong lines, all but the last shown wrong on screen, where `multi` had the word:
  - 19:41:08 `ro` «de oameni de ăștia **are nevoie de Dumnezeu**», `multi` «De oameni dești **are nevoie Dumnezeu**» (God needs people like these) → "people like these **need God**": reversed.
  - 19:55:20 `ro` «Dumnezeu să te binecuvinteze, **<name> să ne** binecuvinteze pe noi toți», `multi` «…**fratele** <name>, **și să ne** bine cuvinteze pe noi toți» → "May God bless you, **may <name> bless us all**": the preacher put in God's place.
  - 19:36:49 `ro` «perii **taului**», `multi` «perii, **capului**» (the hairs of your head) → "**your days**, as Ecclesiastes says, will have another color".
  - 19:30:53 `ro` «în **Varea** sărbătorii», `multi` «în **văltoarea** sărbătorii» (the whirl of the holiday) → "in **the Great Feast**".
  - 18:34:47 `ro` «în **Ed.**», `multi` «în **edeni**» → "what happened in **Ed**"; 18:50:34 `ro` «**temele** mele», `multi` «**temerele** mele» (my fears) → "my **foundations**".
  - 18:39:47 `ro` «o, o **izoal**», `multi` "**all is well, all is well**" (said in English) → "Oh, it's **an island**".
  - 18:42:11 `ro` «Emmanuel <surname>**măcit**», `multi` «Emmanuel, care **tălmăcit** înseamnă» (idea 2; the caption came out right).
  Earlier, noted one by one: «mie» / «mânie» (idea 5, 12-24), «viol» / «avion» (idea 28, 12-27 morning), «doi» / «12 fii» (idea 5, 10-25).
- **Not a straight swap:** `multi` is much the weaker recogniser overall (idea 25's ceiling check: 1,944 errors against 396 on 10,177 words; plain word votes gain 5 % at best). It helps only where `ro` is doubtful.
- **Change:** (a) a word-level swap in the source only when the `ro` token is in no Romanian lexicon and is not a name (taului, Varea, Ed., izoal) and the `multi` token in the same place is a lexicon word, after folding diacritics; (b) for the rest, when the two differ on a function word or a vocative next to «Dumnezeu / Domnul / Duhul» («are nevoie de Dumnezeu», «<name>, și să ne binecuvinteze»), give Gemma the second transcript as a note ("another recogniser heard: …; use it only if it makes better sense") for that piece alone. Count first on all logs how often each would fire, and read those lines: (b) must stay under ~3 % of pieces. Bench: recogniser WER and chrF++ on the corrected sermons, these 8 lines from the recording, and translation time.
- **Effort:** medium ((a) small).
- **Done 2026-12-28 (Christmas services and 2026-12-27 evening):** (branch `fix/2026-12-christmas-lessons`, merged 2026-12-28) counted on all logs, 17,362 pieces. (a) built (`second.py`, `live.second_word`): a word that macOS's own Romanian spelling checker does not know gives way to the other recogniser's word when that is one and sounds like it: 51 pieces (0.3 %), most right (taului → capului, minimile → inimile, buite → rânduite), the rest one garble for another; ~40 ms on those pieces only. (b) left out: 131 pieces (0.75 %) differ on a little word next to God's name, one was better for it and several worse («Dumnezeu ne vorbește» | «nu vorbește»); «are nevoie [de] Dumnezeu» and «<name>, [și] să ne binecuvinteze» are two repairs instead.

## 45. «mi-e milă de norodul acesta» (Mark 8:2) captioned as "Have mercy on this people" — `idea` — P1

- **Evidence (2026-12-13 morning, log `2026-12-13_091815`, clone on main 263d544 (with the 12-10 fixes), Quality, sermon on Mark 8, the second feeding, «experiența milei», 7×, 5 shown):** the recogniser writes «mi-e milă» (I have compassion) as «**mie milă**» and Gemma turns Jesus' words into a plea or a command: 11:37:36 «le zice, mie milă de norodul acesta» → "says to them, **have mercy on this people**"; 11:37:52 «mărturisește: mie milă din norodul acesta, milă, nu milă mie milă» → "testifies: **have mercy** on this people, mercy, not mercy, **have mercy on me**"; 11:42:31 «uite, ăștia mi-e milă de ei» → "look, **have mercy on them**"; 11:39:06 / 11:40:45 "I **have mercy** on them" (stiff: "I have compassion on them"); 11:50:31 / 11:51:41 fine. The morning's reading 10:01:51 (paused) «Mie milă de norodul acesta» → "**Have mercy** on this people" (Mark 8:2 not matched by its words). «milă» runs through the whole sermon ("the experience of compassion").
- **Change:** a repair «mie milă» → «mi-e milă» (`phrase_repair.py`); idiom row «mi-e milă de» = "I have compassion on / I feel for" (never "have mercy on"), «a-i fi milă» = to have compassion; Mark 8:2 ("I have compassion on the multitude") matched from «mi-e / mie milă de norodul acesta»; a capital "Have mercy" at a caption start with no «Doamne / ai milă / îndură-te» in the Romanian is retried. Bench on the 12-13 clip and the corrected sermons.
- **Effort:** small.

## 46. A two-minute stall: the audio watchdog fired only at the end, and the late captions were all shown — `idea` — P3

- **Evidence (2026-11-22 morning, log `2026-11-22_090956`):** no phrase was captioned between ~10:25:30 and 10:27:32; the server stopped answering `livectl monitor` (live notes, 10:25-10:27:45). The log has one `error` event at **10:27:30** «audio input: RuntimeError: no audio callbacks for 2 s (reopening)», with `backlog` 70.1 s, then `audio input reopened` and backlog 0.0 at 10:27:31. The four phrases after it were shown with first word **136 / 131 / 105 / 90 s** (10:27:32-10:27:41), mt only 1.4-4.3 s. A watchdog meant to fire after 2 s fired after ~2 min, so the watchdog itself was blocked: the whole process stalled (GIL / a blocking call), not only the audio device. Speech said during the stall seems lost.
- **Change:** (1) find what blocked: log a heartbeat from a separate thread (or process) with the stack of the main thread when it misses 3 s (`faulthandler.dump_traceback_later` is enough); (2) when the backlog is over ~15 s, drop the stale phrases (log them as `stale`) and caption from the newest, so the screen skips ahead instead of running 2 min late; (3) bench: a replay with an injected 60 s block must catch up within 5 s.
- **Effort:** small for (2) and the heartbeat; the cause may be medium.

## 47. The CAPTIONS BEHIND warning fires on every third caption in whole-sentence mode, and is useless in Quickest — `done` (2026-12-28; asked by the user, 2026-11-22)

- **Evidence (2026-11-22, logs `2026-11-22_090956` (clone, morning) and `~/Library/Logs/Live RO2EN/services/2026-11-22_160427` (app 0.1.4, wedding)):** with `live.translate_sentences: true` (on by default since 2026-11-18) the median first word is 11.6-11.8 s, against 5.9-6.5 s on 11-08 and 11-15, because a translated piece is now ~6.8 s of speech (was ~4.2 s). Processing is unchanged (STT 0.26 s, Gemma 1.0-1.2 s, no queue). `lag_warn_s: 6.0` was set before sentence mode, so the warning (`pipeline.py` sets `behind_s` when `latency_s > lag_warn_s`; `lifecycle.py` turns it into `captions_behind`) fired on 38% of the morning's captions (213 / 556) and 33% of the afternoon's (32 / 95): it flickers on and off all service and says nothing the operator can act on. Its action, "Switch to Quickest", is no help when already in Quickest.
- **Change (the user's spec):**
  1. **Whole-sentence mode:** while `translate_sentences` is on, the warning threshold is **12 s** (a separate `lag_warn_sentences_s: 12.0`, or `lag_warn_s` raised to 12 when the sentence buffer is active); `pace` "slow" / "behind" in `_pipeline_state` follow the same threshold (behind = 1.5 × it).
  2. **Quickest (`fast` profile):** no CAPTIONS BEHIND warning at all (`captions_behind` not raised, `pace` stays "ok" for latency; `recognition_behind`, `translator_stuck` and the backlog alert stay, since those are real faults).
  3. `livectl monitor`'s `ALERT captions behind` uses the same rule, so monitoring isn't flooded either.
- **Check:** replay the morning log's timings: the warning should fire only on the 58 captions over 9 s → about the few over 12 s, and on the 10:25-10:27 stall (100-136 s, idea 46), which must still alert.
- **Effort:** small (`pipeline.py` / `lifecycle.py` thresholds, `defaults.yaml`, `livectl.py`, a test each).
- **Done 2026-12-28:** `pipeline._lag_warn()` is the one limit behind the pace, the problem, the alert and `livectl monitor`: `live.lag_warn_sentences_s: 12.0` with whole sentences, `lag_warn_s: 6.0` piece by piece, none in Quickest (recognition behind, translator stuck and the backlog count stay). Catching up still starts from `lag_warn_s`, so captions are not slower. On the logged delays of the 8 services 2026-12-13 to 2026-12-27 (8,045 captions, all Quality): 2,600 late captions before, 9 now. The 2026-11-22 log itself is not on this Mac; a clause that waits 20 s still raises the warning (test).
