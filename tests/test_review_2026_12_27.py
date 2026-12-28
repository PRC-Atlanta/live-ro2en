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
