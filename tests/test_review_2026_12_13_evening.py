"""Lessons of the Sunday 2026-12-13 evening service (docs/translation_ideas.md: the bullets dated
"2026-12-13 evening"; logs 2026-12-13_180719, _181558, _182923). The lines are the ones seen live."""
import pathlib
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "live"))
from live import translate as T                          # noqa: E402
from live import verses as V                             # noqa: E402
import guards as G                                       # noqa: E402
import scripture as SC                                   # noqa: E402


# --- idea 3: verses ---------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def bible():
    return V.Bible()


def _match(bible, src, tgt, pieces, book=None, chapter=None, verse=None, reading=False):
    m = V.Matcher(background=False)
    m.bible = bible
    rd, out = SC.Reading(), []
    ref = None
    if book:
        ref = types.SimpleNamespace(book=next(b for b in SC.BOOKS if b.en == book), chapter=chapter,
                                    verse=verse, verse_end=None)
    for p in pieces:
        if reading:
            p = G.to_digits(p, src) if src == "en" else p
            rd.update(p)
            r = m.match(p, src, tgt, rd.ref, rd.announced)
        else:
            r = m.match(p, src, tgt, ref, False)
        out.append(r.caption if r else None)
    return out


def test_1_cor_10_5_is_not_cut_before_god_was_not_well_pleased(bible):
    # 18:49:23: the piece ends on «lui», «Dumnezeu» in the next piece
    got = _match(bible, "ro", "en", ["Totuși, cei mai mulți dintre ei nu au fost plăcuți lui"], "1 Corinthians", 10)
    assert got[0] == "However with most of them, God was not well pleased,"
    # 19:24:19: the whole clause in one piece
    got = _match(bible, "ro", "en", ["totuși cei mai mulți dintre ei n-au fost plăcuți lui Dumnezeu."], "1 Corinthians", 10)
    assert got[0].startswith("However with most of them, God was not well pleased")


def test_a_verse_caption_still_ends_at_its_sentence(bible):
    # the run-on stays inside the sentence (Isaiah 9:6, 2026-12-06 evening)
    got = _match(bible, "ro", "en", ["care spun: căci un copil ni s-a născut, un fiu ni s-a dat",
                                     "și domnia va fi pe umerii lui."], "Isaiah", 9, 6)
    assert got[1].rstrip(".").endswith("on his shoulders")


def test_numbers_24_17_says_i_see_him_twice_in_the_web(bible):
    # not a doubling: the WEB has "I see him, but not now. I see him, but not near."
    assert bible.text["en"][bible.index[(4, 24, 17)]].startswith("I see him, but not now. I see him, but not near.")
    got = _match(bible, "ro", "en", ["Îl văd, dar nu acum.", "Îl privesc, dar nu de aproape."], "Numbers", 24, 17)
    assert got[1] == "I see him, but not near."


def test_the_words_of_a_verse_already_said_are_not_captioned_again(bible):
    # Luke 17:18 (2026-11-22): the second piece says what the caption just showed
    m = V.Matcher(background=False)
    m.bible = bible
    ref = types.SimpleNamespace(book=next(b for b in SC.BOOKS if b.en == "Luke"), chapter=17, verse=None, verse_end=None)
    a = m.match("Nu s-a găsit decât străinul acesta", "ro", "en", ref, False)
    b = m.match("să se întoarcă și să dea slavă lui Dumnezeu?", "ro", "en", ref, False)
    assert a and "foreigner" in a.caption
    assert b is None or not b.caption or "glory" not in b.caption


def test_isaiah_41_13_keeps_dont_be_afraid(bible):
    got = _match(bible, "ro", "en", ["nu te teme de nimic, Eu îți vin în ajutor."], "Isaiah", 41, 13)
    assert got[0] is None or "afraid" in got[0]


def test_english_to_romanian_splices_only_what_was_read(bible):
    # 18:25:19: "For your heavenly father knows…" (Mt 6:32b) put in Cornilescu's 32a too
    got = _match(bible, "en", "ro", [
        "Uh with that in mind, I wanted to read uh from Matthew chapter six, verses twenty-five to thirty-four.",
        "But Jesus reminds us in verse thirty two he says",
        "For your heavenly father knows that you need all these things."], reading=True)
    assert got[2] == "Tatăl vostru cel ceresc știe că aveți trebuință de ele."


@pytest.mark.parametrize("prev,caption,want", [
    ("God, Jesus says: seek", "But seek first God’s Kingdom and his righteousness;", "God, Jesus says:"),
    ("Seek first the kingdom of God and His righteousness and all", "and all these things will be given to you",
     "Seek first the kingdom of God and His righteousness"),
    # the speaker's own sentence, and a word the verse has later only, stay
    ("He says, seek the Lord.", "Seek first God’s Kingdom", "He says, seek the Lord."),
    ("and this is what we all", "Seek first God’s Kingdom and all", "and this is what we all"),
    ("Jesus said", "I am the way", "Jesus said")])
def test_the_speakers_partial_words_before_a_verse_go(prev, caption, want):
    assert T.splice_overlap(prev, caption) == want


@pytest.mark.parametrize("prev,caption,want", [
    ("and the Jews had the same privilege", "No temptation has taken you except what is common to man.",
     "and the Jews had the same privilege: no temptation has taken you except what is common to man."),
    ("and he says", "God is love.", "and he says: God is love."),
    ("Jesus said,", "I am the way", "Jesus said, I am the way"),
    ("and so", "and all these things", "and so and all these things")])
def test_a_verse_that_starts_a_sentence_is_spliced_with_a_colon(prev, caption, want):
    assert T.join_verse(prev, caption) == want


@pytest.mark.parametrize("text,want", [
    ("1 Corinthen, capitolul 10, despre idolatrie.", "1 Corinthians 10"),
    ("întâi Corint capitolul 10", "1 Corinthians 10"),
    ("2 Corinthini 5:17", "2 Corinthians 5:17"),
    ("1 Corinteni 13", "1 Corinthians 13")])
def test_corinthians_as_the_recogniser_spells_it(text, want):
    assert SC.find(text).name("en") == want


def test_corinth_the_city_is_no_book():
    assert SC.find("o transmite fraților din Corint și ajunge și la noi") is None


def test_john_1_12s_first_words_go_to_the_translator_not_nowhere(bible):
    # 18:54:52: «Dar tuturor acelora» counted as verse 12 but captioned as nothing: "But as many as" lost
    m = V.Matcher(background=False)
    m.bible, rd, got = bible, SC.Reading(), []
    for p in ["Ioan, capitolul 1 spune că a venit la I.", "și ai săi nu l-au primit.\"", "Dar tuturor acelora",
              "care l-au primit, le-au dat dreptul să se facă copii ai lui Dumnezeu."]:
        rd.update(p)
        got.append(m.match(p, "ro", "en", rd.ref, rd.announced))
    assert got[2] is None or "12" not in got[2].ref


# --- idea 23 (with idea 35's negations): the coverage check ------------------------------------------------
@pytest.mark.parametrize("src,out,issue", [
    # 19:31:51: the people were not pleasing, despite Moses
    ("Și Dumnezeu spune că n-au fost plăcuți lui Dumnezeu, Cel mai bun lider, Moise.",
     "And God says that Moses, the best leader, was not pleasing to God.", "plural"),
    # 19:37:00: the rich man's brothers, «să nu ajungă»
    ("care ar fi dorit ca cei cinci frați ai lui să nu ajungă în chinul acela",
     "who would have wanted his five brothers to end up in that suffering", "negation"),
    # 19:53:42: «nu, să-l pun înapoi» is a correction
    ("dar vine Hristos și zice: nu, să-l pun înapoi, că e al meu",
     "but Christ comes and says: do not put him back, because He is mine", "correction"),
    # 19:42:31: «…și tu să cazi, ci să poți să stai în picioare»
    ("nu e planul lui Dumnezeu să-ți dea ceva și tu să cazi, ci să poți să stai în picioare",
     "God's plan is for Him to give you something and for you to fall", "ci"),
    # 19:39:47: half the sentence dropped
    ("cu darul acela, poate să i se facă mai mult rău decât bine, dacă nu e pregătit pentru el",
     "more harm than", "coverage"),
])
def test_a_missing_or_swapped_negation_subject_or_clause_is_retried(src, out, issue):
    assert issue in G.mismatches(src, out, "ro", "en")


@pytest.mark.parametrize("src,out", [
    ("Și Dumnezeu spune că n-au fost plăcuți lui Dumnezeu, Cel mai bun lider, Moise.",
     "And God says that they were not pleasing to God, despite the best leader, Moses."),
    ("care ar fi dorit ca cei cinci frați ai lui să nu ajungă în chinul acela",
     "who would have wanted his five brothers not to end up in that torment"),
    ("dar vine Hristos și zice: nu, să-l pun înapoi, că e al meu",
     "but Christ comes and says: no, let me put him back, because he is mine"),
    ("nu e planul lui Dumnezeu să-ți dea ceva și tu să cazi, ci să poți să stai în picioare",
     "it is not God's plan to give you something and for you to fall, but for you to be able to stand"),
    ("botezați în nor și în mare", "baptized in the cloud and in the sea"),
])
def test_a_good_translation_is_not_flagged(src, out):
    iss = G.mismatches(src, out, "ro", "en")
    assert not {"plural", "negation", "correction", "ci", "coverage"} & set(iss), iss


@pytest.fixture(scope="module")
def glossary():
    return T.Glossary()


def _glossed(glossary, src):
    rows = glossary.relevant(src, "ro") + glossary.idioms(src, "ro")
    return " | ".join(f"{r.get('ro')}={r.get('en')}" for r in rows)


@pytest.mark.parametrize("src,want", [
    ("și a fost biruit și diavolul zice", "defeated"),                       # 19:53:32, not "victorious"
    ("au curvit și au murit într-o zi", "sexual immorality"),                # 19:43:27, not "bowed down"
    ("Ne rugăm puțin.", "pray"),                                             # 19:07:47, not "Please, a little"
    ("l-am văzut lucrând", "working"),                                       # 19:01:37, not "weeping"
    ("poate să i se facă mai mult rău decât bine", "more harm than good"),
    ("nu-i părtinitor de culoare sau, mă rog, de alte lucruri", "or rather"),   # idea 11, not "I beg you"
    ("dar asta nu-i pocăit, cum nu se supără?", "believer"),                 # idea 9, not "repentant"
    ("Iuda, versetul 3 și 4", "Jude"),                                       # idea 9, the epistle
])
def test_glossary_and_idiom_rows(glossary, src, want):
    assert want in _glossed(glossary, src)


def test_repented_stays_with_s_a_pocait_de(glossary):
    assert "repented" in _glossed(glossary, "s-a pocăit de păcatele lui")


# --- idea 11: the Lord, never the gentleman ---------------------------------------------------------------
def test_the_lord_as_gentleman_or_sir_is_caught():
    src = "Bunătatea lui Dumnezeu rămâne neschimbată, slăviți să fie numele Domnului,"
    out = "God's goodness remains unchanged, blessed be the name of the gentleman,"
    assert G.lord_is_sir(src, out)
    assert "lord" not in G.mismatches(src, out, "ro", "en")      # put right in the text: no second translation
    assert "lord" in G.mismatches("Îl întrebăm pe Domnul.", "We ask, sir.", "ro", "en")
    assert G.lord_gentleman(out, src) == "God's goodness remains unchanged, blessed be the name of the Lord,"


def test_a_real_gentleman_stays():
    src = "domnul din rândul doi a spus că vine."
    out = "the gentleman in the second row said he is coming."
    assert not G.lord_is_sir(src, out)
    assert G.lord_gentleman(out, src) == out


# --- idea 2: story names, names the Romanian lacks --------------------------------------------------------
def test_a_storys_anchor_names_bring_its_other_names():
    import heard_names as H
    w = H.StoryWatch()
    assert w.said("fiii lui Aaron au venit la cort", now=0) == []
    got = w.said("și au adus foc străin pe altar", now=60)
    assert [s["book"] for s in got] and any("Nadab" in " ".join(s.get("names", [])) or s["chapter"] == 10 for s in got)
    assert w.said("fiii lui Aaron, foc", now=120) == []                  # each story once
    late = H.StoryWatch()
    late.said("Aaron", now=0)
    assert late.said("foc", now=H.STORY_WINDOW_S + 1) == []              # too far apart


def test_a_capitalised_unknown_word_is_repaired_to_a_cued_story_name():
    import names as N
    assert N.repair_ro("Și Aan s-a luat, a furat", ["Acan"], cap_cued={"Acan"})[0] == "Și Acan s-a luat, a furat"


@pytest.mark.parametrize("src,out,want", [
    ("Și Aan s-a luat, a furat", "And Ahithophel took it, he stole", ["Ahithophel"]),
    ("Petera, am zice", "Peter, I say", ["Peter"]),
    ("Și Acan s-a luat, a furat", "And Achan took it, he stole", []),
    ("apostolul Petru a zis", "the apostle Peter said", []),
    ("Hristos a murit pentru noi", "Christ died for us", []),
    ("evreii din Asia", "the Jews from Asia", []),
])
def test_the_translator_never_writes_a_bible_name_the_romanian_lacks(bible, src, out, want):
    assert G.invented_bible_names(src, out, bible.name_partners(), V.key) == want


# --- idea 28 and 2: recogniser repairs ---------------------------------------------------------------------
@pytest.mark.parametrize("heard,want", [
    ("cu Universetul 2, pentru Moise", "în versetul 2, pentru Moise"),
    ("nu merg capitolul 24", "Numeri capitolul 24"),
    ("ajunge acest bogat închin, în foc", "ajunge acest bogat în chin, în foc"),
    ("au trebuit să privescă în pustie 40 de ani", "au trebuit să pribegească în pustie 40 de ani"),
    ("în conjunctura asta, cojocură", "în conjunctura asta, conjunctură"),
    ("au fost botezați în N, în mare", "au fost botezați în nor și în mare"),
    ("despre Biserica Briana", "despre Biserica primară"),
    ("Petru ca să-și proslăvească numele", "pentru ca să-și proslăvească numele"),
])
def test_misheard_scripture_words_are_repaired(heard, want):
    import phrase_repair as R
    assert R.repair(heard)[0] == want


@pytest.mark.parametrize("heard", [
    "nu merg la piață azi",
    "mă închin în fața Lui",
    "Universul e mare",
    "apostolul Petru ca să vadă",
    "Simon Petru ca un ucenic",
])
def test_correct_lines_are_not_repaired(heard):
    import phrase_repair as R
    assert R.repair(heard)[0] == heard


def test_corrected_lines_boosted():
    import engine as E
    for p in ("să I se închine", "în chin", "pribegească", "în versetul", "în nor și în mare",
              "conjunctură", "îndurare", "biserica primară", "Christmas Play"):
        assert p in E.CHURCH_PHRASES
    # «Numeri» put an «în» into nelu-suciu (WER 2.82 → 2.91 %): left to phrase_repair; a capital
    # «Biserica primară» made every «biserica» «Biserica»
    assert "Numeri" not in E.CHURCH_PHRASES and "Biserica primară" not in E.CHURCH_PHRASES


# --- idea 6: «Ilie» as a person --------------------------------------------------------------------------
def test_ilie_next_to_another_first_name_stays_ilie(glossary):
    src = "să nu mai fie Ilie, să nu mai fie Mihai"
    assert "Ilie" in T.persons(src, glossary)
    out = T.keep_persons(src, "so that it is no longer Elijah, so that it is no longer Mihai", glossary)
    assert out == "so that it is no longer Ilie, so that it is no longer Mihai"


def test_the_prophet_stays_elijah(glossary):
    assert "Ilie" not in T.persons("Ilie s-a rugat pe muntele Carmel, ca Moise pe Sinai", glossary)


# --- idea 13: English → Romanian ---------------------------------------------------------------------------
@pytest.mark.parametrize("src,nllb,want,prev", [
    ("But rather the question is, have we been seeking the kingdom of God this year?",
     "Dar mai degrabă întrebarea este, am căutat regatul lui Dumnezeu în acest an?",
     "Dar mai degrabă întrebarea este, am căutat Împărăția lui Dumnezeu în acest an?", ""),
    ("What did we do this year to show that we were seeking after his righteousness and his kingdom?",
     "Ce am făcut în acest an pentru a arăta că căutăm dreptatea și împărăția lui?",
     "Ce am făcut în acest an pentru a arăta că căutăm neprihănirea și Împărăția Lui?", ""),
    ("Let us be thankful for his faithfulness to us this year.",
     "Să fim recunoscători pentru fidelitatea sa față de noi în acest an.",
     "Să fim recunoscători pentru credincioșia Sa față de noi în acest an.", "that God has been faithful to us"),
    ("in our families, in this church, in our youth, in all aspects of our lives.",
     "în familiile noastre, în biserica asta, în tinerețea noastră, în toate aspectele vieții noastre.",
     "în familiile noastre, în biserica asta, printre tinerii noștri, în toate aspectele vieții noastre.", ""),
    ("and to follow on his path.", "și să-i urmeze calea.", "și să-i urmăm calea.",
     "We don't need to wait for a new year to begin to be obedient to Him to surrender to him,"),
    # unchanged
    ("The king lost his kingdom.", "Regele și-a pierdut regatul.", "Regele și-a pierdut regatul.", ""),
    ("In our youth we made many mistakes.", "În tinerețea noastră am făcut multe greșeli.",
     "În tinerețea noastră am făcut multe greșeli.", ""),
    ("Justice was done.", "S-a făcut dreptate.", "S-a făcut dreptate.", ""),
    ("and to follow on his path.", "și să-i urmeze calea.", "și să-i urmeze calea.", "They told the boy to obey."),
])
def test_scripture_words_in_romanian(src, nllb, want, prev):
    assert T.church_words_ro(src, nllb, prev) == want


def test_a_question_run_on_after_a_statement_is_its_own_sentence():
    # 18:22:35: NLLB dropped "are you not of more value than they?"
    assert T.split_sentences("Yet your heavenly Father feeds them are you not of more wealth, more value than they?") == \
        ["Yet your heavenly Father feeds them.", "Are you not of more wealth, more value than they?"]
    for q in ("So why do you worry about clothing?", "Is not life more than food and the body more than clothing?"):
        assert T.split_sentences(q) == [q]


def test_an_english_reading_in_another_version_gets_cornilescu(bible):
    # 18:22:07-18:23:27: Matthew 6:25-34 read in the NKJV; 3 verses matched live
    got = _match(bible, "en", "ro", [
        "I wanted to read from Matthew chapter six, verses twenty-five to thirty-four.",
        "Look at the birds of the air, for they neither sow nor reap, nor gather into barns.",
        "Consider the lilies of the field, how they grow.",
        "Yet I say to you that even Solomon in all of his glory was not arrayed like one of these.",
    ], reading=True)
    assert got[1].startswith("Uitați-vă la păsările cerului")
    assert got[2].startswith("Uitați-vă cu băgare de seamă cum cresc crinii")
    assert "Solomon, în toată slava lui" in got[3]


def test_a_loose_english_match_outside_the_reading_is_still_translated(bible):
    # the same NKJV words with no reading announced: translated, not the published text
    got = _match(bible, "en", "ro", ["Look at the birds of the air, for they neither sow nor reap, nor gather into barns."])
    assert got[0] is None


def test_a_verse_that_says_a_word_twice_does_not_run_on_to_its_second_clause(bible):
    # James 4:8, 2026-12-13 morning: "near" ran «Apropiați-vă de Dumnezeu» on to «și El Se va apropia de voi»,
    # which the speaker said next, translated again
    got = _match(bible, "en", "ro", ["Draw", "near to God,"], "James", 4, 8)
    assert got[1] is not None and "Se va apropia" not in got[1]


def test_the_reading_takes_its_lead_only_when_these_words_said_it(bible):
    # 2 Timothy 2:22, "along along with those who call on the Lord": not the verse's first half again
    got = _match(bible, "en", "ro", ["I'm reading second Timothy chapter two, verse twenty-two.",
                                     "Flee youthful lusts, pursue righteousness, faith, love, and peace,",
                                     "along along with those who call on the Lord from a pure heart."], reading=True)
    assert got[2] is None or not got[2].startswith("Fugi")
