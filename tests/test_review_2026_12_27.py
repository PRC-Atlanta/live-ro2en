"""The Christmas services, 2026-12-22 to 2026-12-27 (docs/translation_ideas.md, the bullets of those dates)."""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "src" / "live")]

import gate                                           # noqa: E402
import guards                                         # noqa: E402

KNOWN = gate.lexicon()["ro"]


class Tr:
    """A translator that answers from a list, one answer a call."""
    takes_note = True

    def __init__(self, *answers):
        self.answers, self.asked, self.context, self.last_truncated = list(answers), [], [], False

    def translate(self, text, src, tgt, gloss=None, use_context=True, note=""):
        self.asked.append((text, note))
        return self.answers.pop(0) if self.answers else ""


# --- idea 5: the guard replaced a right answer ------------------------------------------------------
@pytest.mark.parametrize("src, alt, out", [
    # the number is not in the other transcript
    ("Dar asta mânia aceasta, sub soare temporară, există o mie veșnică, în care cei",
     "Dar asta mâna aceasta sub soarie de mului. este temporară. Există o mâncie veșnică care cei.",
     "But this wrath, under the sun, is temporary; there is an eternal wrath, in which those"),
    # «nouă» = to us
    ("și nouă ceea ce Dumnezeu le-a dat lor, slăviți să fie numele Domnului.", "",
     "and to us what God has given them, praise be the name of the Lord."),
    ("obligația să ne explice nouă pământenii ce face", "", "the obligation to explain to us earthly people what He does"),
    ("să trăim o viață nouă împreună cu Hristos.", "", "to live a new life together with Christ."),
    # a verse number the English leaves out
    ("23-2 Isus i-a zis: Fratele tău, va învia!", "", 'Jesus said to her, "Your brother will rise again!'),
    ("În al treilea rând, spune versetul 17, Sfințește.", "", "Thirdly, verse 17 says, Sanctify."),
    # a number word with nothing counted
    ("dar să călăuzească Duhul Domnului să intre în confruntare, doi n-are.", "",
     "but for the Spirit of the Lord to lead them into conflict, there are none."),
    # said otherwise
    ("o responsabilitate spirituală de trei ori, în pasajul acesta.", "", "a threefold spiritual responsibility in this passage."),
    ("Câteva zeci de frați și surori au slujit.", "", "Several dozen brothers and sisters served."),
    ("Un om atât de bogat și în America, și în România", "", "a man so wealthy both in America and in Romania"),
    ("să fim cu ochii în patru.", "", "to keep our eyes open."),
    ("la ora nouă și seara la ora trei jumătate", "", "at 9:00 and in the evening at 3:30"),
    # a "not" that is no negation, and a «nu» the other recogniser did not hear
    ("oricât ai fi de jos", "", "no matter how low you are"),
    ("Erau un sat îmi scapă numele,", "", "There was a village, I can't remember the name,"),
    ("cel cu inima mulțumitoare are un ospăț necurmat.", "", "he who is thankful in heart has a feast that never ends."),
    ("numele lui nu înseamnă altceva decât Mântuitor.", "", "His name means nothing other than Savior."),
    ("fără nicio șansă, fără nicio speranță.", "", "without any chance, without any hope."),
    ("nu se va folosi de ei de a vesti Evanghelia mântuirii", "Domnul se va folosi de ei de a vesti Evangelia mântuirii",
     "He will use you to preach the Gospel of salvation"),
])
def test_a_right_first_answer_is_not_retried(src, alt, out):
    tr = Tr("worse")
    assert guards.check(tr, src, out, "ro", "en", alt=alt) == (out, {})
    assert not tr.asked


@pytest.mark.parametrize("src, alt, wrong, right", [
    ("Ne-ai mai dat o zi.", "Ne-ai mai dat o zi.", "You have not given us a day.", "You have given us another day."),
    ("cei paisprezece copii", "cei paisprezece copii", "the fifteen children", "the 14 children"),
    ("La ora nouă avem slujbă", "La ora nouă avem slujbă", "At ten we have a service", "At 9 we have a service"),
    # the «nu» is the end of the piece before, in the other transcript only
    ("Noi ne pregătim parcă mai mult pentru ceva greu.", "nu le imaginăm. Noi ne pregătim parcă mai mult pentru ceva greu.",
     "We are not preparing more for something hard.", "We are preparing more for something hard."),
    # a comparison, not «nu … decât» = only
    ("nu sunt mai bun decât ei", "nu sunt mai bun decât ei", "I am better than them", "I am not better than them"),
])
def test_a_real_error_is_still_retried(src, alt, wrong, right):
    out, info = guards.check(Tr(right), src, wrong, "ro", "en", alt=alt)
    assert out == right and info["guard"]["kept"] == "retry"


def test_a_retry_that_is_not_a_sentence_never_replaces():
    first = "but for the Spirit to lead them, there are no people."
    out, info = guards.check(Tr("but let the Spirit lead, 2 there is no."), "să călăuzească Duhul, doi oameni n-are.",
                             first, "ro", "en")
    assert out == first and info["guard"]["kept"] == "first" and info["guard"]["worse"] == ["retry"]
    assert guards.worse("a life 9 with Christ, 2", "a new life with Christ", "o viață nouă")
    assert not guards.worse("starting with verse 3", "starting", "de la versetul trei")


def test_the_other_recognisers_word_for_a_number():
    text, fixed = guards.number_or_word("Există o mie prezentă aici,", "Există o mânie prezentă aici", KNOWN)
    assert text == "Există o mânie prezentă aici," and fixed == [("mie", "mânie")]
    for ro, alt in (("o mie de oameni", "o mie de oameni"), ("o mie de oameni", "o mare de oameni"), ("trei frați", "")):
        assert guards.number_or_word(ro, alt, KNOWN) == (ro, [])


def test_nothing_then_a_new_sentence():
    assert guards.split_nothing("nimic au confiscat tot.", "nimic. Au confiscat tot.") == "nimic. Au confiscat tot."
    assert guards.split_nothing("nimic au confiscat tot.", "nimic au confiscat tot.") == "nimic au confiscat tot."


def test_a_not_in_the_wrong_clause():
    """Both say "not" once somewhere: «Ne e frică» (we are afraid) had become "We are not afraid"."""
    src = "Ne e frică de ce nu înțelegem."
    right = "We are afraid of what we do not understand."
    out, info = guards.check(Tr(right), src, "We are not afraid of what we do not understand.", "ro", "en")
    assert out == right and info["guard"]["issues"]["negation"]["clause"]
    assert guards.mismatches("Nu ne e frică de ce nu înțelegem.", "We are not afraid of what we do not understand.", "ro", "en") == {}


# --- idea 35: a negation or «să» cut off from its verb ------------------------------------------------
@pytest.mark.parametrize("text, held", [
    ("Dumnezeu ne-a trimis un mântuitor, să nu ne", True), ("ca să ne.", True), ("vrem să vă", True), ("și nu te", True),
    ("ca să-l", True), ("L-am văzut și ne", False), ("ne-a zis să mergem", False), ("a spus că nu vine", False),
])
def test_a_clitic_after_sa_or_nu_waits_for_its_verb(text, held):
    import pipeline
    import sentences
    from segmenter import clitic_end
    assert clitic_end(text) is held
    assert pipeline.open_end(text) is held and pipeline.dangling(text) is held
    assert sentences.held_word(text.split()) is held


def test_the_cut_leaves_the_whole_negation_for_the_next_piece():
    from segmenter import held_back
    assert held_back("un mântuitor, să nu ne".split()) == 3
    assert held_back("vrem ca să ne".split()) == 2
    assert held_back("un mântuitor, să nu ne.".split()) == 0        # the recogniser closed a sentence there


def test_an_invitation_heard_with_a_full_stop():
    ask = lambda s: any("invites" in n for n in guards.notes(s, "ro"))     # noqa: E731
    assert ask("da, dar n-ai vrea să treci la viață din belșug.") and ask("N-ai vrea tu să vii?")
    assert not ask("N-ai vrea să faci parte din Laodiceea, care e tot biserică.")
    assert not ask("dacă nu vreți să venim în casă, stăm afară") and not ask("de ce nu vrei să vii?")


def test_we_have_a_mediator():
    src = "nu avem un mijlocitor între noi și Dumnezeu, Domnul Isus Hristos, binecuvântat să fie numele Lui."
    assert any("we have" in n for n in guards.notes(src, "ro"))
    assert not guards.mismatches(src, "we have a mediator between us and God, the Lord Jesus Christ", "ro", "en")
    for other in ("nu avem un mijlocitor pentru pacea aceasta.", "nu avem un alt mijlocitor decât Isus Hristos",
                  "nu avem un Mare Preot care să n-aibă milă de noi, ci pe Isus"):
        assert not any("we have" in n for n in guards.notes(other, "ro"))


# --- English → Romanian (ideas 13, 34) ----------------------------------------------------------------
@pytest.mark.parametrize("en, ro", [
    ("Okay.", "Bine."), ("Yeah.", "Da."), ("No.", "Nu."), ("Oh.", "Oh."), ("Amen.", "Amin."), ("No? Okay.", "Nu? Bine."),
    ("All right, yeah.", "Bine, da."), ("Jesus.", "Isus."), ("Jesus Christ.", "Isus Hristos."),
    ("Jesus is Lord.", None), ("Thank you.", None), ("12.", None),
])
def test_one_word_replies_have_a_fixed_table(en, ro):
    import en_ro
    assert en_ro.reply(en) == ro


@pytest.mark.parametrize("en, nllb, ro", [
    ("Okay, Toby.", "Bine, să mergem, Toby.", "Bine, Toby."), ("Yeah, almost.", "Da, e în regulă, aproape.", "Da, aproape."),
    ("Okay, let's go.", "Bine, să mergem.", "Bine, să mergem."), ("Yes, it's okay.", "Da, e în regulă.", "Da, e în regulă."),
    ("Maria.", "Maria, nu.", "Maria."), ("No, no.", "Nu, nu.", "Nu, nu."), ("No, it's not enough.", "Nu, nu e de ajuns.", "Nu, nu e de ajuns."),
])
def test_what_nllb_adds_to_a_reply_goes(en, nllb, ro):
    import en_ro
    assert en_ro.drop_added(en, nllb) == ro


def test_to_not_is_said_as_not_to():
    import en_ro
    assert en_ro.before("The purpose is to not have God take part.") == "The purpose is not to have God take part."
    assert en_ro.before("He came to not only save.") == "He came to not only save."


def test_the_name_after_called_his_name_waits():
    import sentences
    assert sentences.open_end_en("And he called his name.") and sentences.open_end_en("you shall call him.")
    assert sentences.held_word("and he called his name".split(), "multi")
    assert not sentences.open_end_en("They called on his mercy.") and not sentences.open_end_en("I called him.")


def test_a_bible_person_the_english_did_not_name():
    import en_ro
    assert en_ro.added_people("he called his name.", "i-a dat numele de Iosif.") == ["Iosif"]
    assert en_ro.added_people("he called his name.", "i-a dat numele de Iosif.", "Joseph woke up") == []
    assert en_ro.added_people("He saved us.", "Isus ne-a mântuit.") == []


def test_a_flagged_english_line_is_translated_again_by_the_llm():
    nllb = Tr()
    del nllb.context
    nllb.takes_note = False
    llm = Tr("El nu a venit.")
    llm.context = ["kept"]
    out, info = guards.check(nllb, "He did not come.", "El a venit.", "en", "ro", fallback=llm)
    assert out == "El nu a venit." and info["guard"]["kept"] == "fallback" and llm.context == ["kept"]
    assert guards.check(nllb, "He did not come.", "El a venit.", "en", "ro")[0] == "El a venit."
