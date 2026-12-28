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


# --- verses (idea 3) --------------------------------------------------------------------------------------
@pytest.mark.parametrize("prev, caption, kept", [
    ('which says thus: "Christ is', "Jesus Christ is the same yesterday,", "which says thus:"),
    ("says that all these things happened", "Now all this has happened that it might be fulfilled", "says that"),
    ("through the prophet, saying, Behold!", "“Behold, the virgin shall be with child,", "through the prophet, saying,"),
    ("Isus spune, iată, eu sunt cu tine", "Și iată că Eu sunt cu voi în toate zilele,", "Isus spune,"),
    ("he did not live a life", "This man was righteous", "he did not live a life"),
    ("And the Lord loved us, dear brothers", "But God commends his own love", "And the Lord loved us, dear brothers"),
])
def test_the_verse_is_not_said_twice(prev, caption, kept):
    import translate
    assert translate.said_again(prev, caption) == kept


def test_the_verses_last_words_are_not_said_again_after_it():
    import translate
    assert translate.said_already("of the heart.", "that the thoughts of many hearts may be revealed.”")
    assert not translate.said_already("blessed be the Lord.", "which is in Christ Jesus our Lord.")


@pytest.fixture(scope="module")
def matcher():
    import verses
    m = verses.Matcher(background=False)
    if m.bible is None:
        pytest.skip("no verses file")
    return m


_LUKE = ("Acum slobozește în pace pe robul Tău, Stăpâne, după cuvântul Tău.",
         "Căci au văzut ochii mei mântuirea Ta, pe care ai pregătit-o să fie înaintea tuturor popoarelor,")


def test_a_passage_read_earlier_is_found_again_in_the_sermon(matcher):
    matcher.reset()
    for t in _LUKE + ("Bună seara, dragii mei, ce frumos este să cântăm împreună în seara aceasta.",) * 35:
        matcher.match(t)
    assert matcher.match("sloboa în pace pe robul tău, stăpâni.").ref == "Luke 2:29"
    matcher.reset()
    loose = "Then Herod, when he had secretly called the wise men, determined from them what time the star appeared."
    ez = matcher.bible.index
    for passages, ref in (([], None), ([[ez[(40, 2, 1)], ez[(40, 2, 6)]]], "Matthew 2:7")):   # the chapter being read
        matcher.reset()
        matcher.lang, matcher.passages = "en", passages
        assert getattr(matcher.match(loose, "en", "ro"), "ref", None) == ref
    matcher.reset()
    matcher.lang = "ro"
    matcher.passages = [[matcher.bible.index[(62, 4, 7)], matcher.bible.index[(62, 4, 16)]]]
    assert matcher.match("dragostea lui Dumnezeu,") is None                      # three words of 1 John 4


def test_the_verse_number_read_out_is_not_a_word_of_the_verse(matcher):
    import types
    import scripture
    john = next(b for b in scripture.BOOKS if b.en == "John")
    ref = types.SimpleNamespace(book=john, chapter=11, verse=21, verse_end=None)
    matcher.reset()
    m = matcher.match("23-2 Isus i-a zis: Ftele tău, va învia!", ref=ref)
    assert m.ref == "John 11:23" and "Your brother will rise again" in m.caption
    assert matcher._verse_number("40 de ani au umblat", ref) == "40 de ani au umblat"


# --- the Lord, church words, idioms (ideas 9, 11, 23) ---------------------------------------------------
@pytest.mark.parametrize("src, en, want", [
    ("Sfatul Domnului este să ne rugăm", "The advice of the gentleman is to pray", "The advice of the Lord is to pray"),
    ("să-i mulțumim Domnului.", "let us thank the gentleman.", "let us thank the Lord."),
    ("domnul din Ohio și Domnul", "the gentleman from Ohio and the gentleman", None),
    ("Domnule, vă rog", "The gentleman, please", None),
])
def test_a_bare_domnul_is_the_lord(src, en, want):
    assert guards.bare_lord(en, src) == (want or en)


def test_romanian_church_words_left_in_the_english():
    left = guards.romanian_words_left
    assert left("through grace, through har.", "prin grație, prin har.") == "through grace, through grace."
    assert left("this har of God", "acest har al lui Dumnezeu") == "this grace of God"
    assert left("spun, this is the Christ", "spun, acesta este Hristosul") == "they say, this is the Christ"
    assert left("Har Zion", "Muntele Sion") == "Har Zion"


def test_notes_for_christmas_and_prayer():
    n = lambda t, p="": " ".join(guards.notes(t, "ro", p))   # noqa: E731
    assert "shepherds" in n("de pe vremea păstorilor", "la Betleem, în iesle") and "shepherds" not in n("păstorii bisericii")
    assert "Immanuel" in n("Emanuel, Dumnezeu este cu noi") and "Immanuel" not in n("Fratele Emanuel a venit.")
    assert "use it" in n("cerem un lucru ca să-l folosim bine")


def test_to_pray_must_be_in_the_english():
    assert guards.mismatches("biserica trebuie să se roage", "the church must be careful", "ro", "en") == {"pray": True}
    assert not guards.mismatches("biserica trebuie să se roage", "the church must pray", "ro", "en")


@pytest.mark.parametrize("ro, en", [
    ("Era omul de la postul de veghere", "watch post"), ("nu te mulțumi să fii singur", "settle for"),
    ("într-o bună zi va veni", "one day"), ("Dacă nu între timp vine El", "unless"), ("în seara de ajun", "Christmas Eve"),
    ("a fost cât pe ce să cad", "very nearly"), ("păcat că n-ai venit", "too bad"), ("Era să pierd timpul", "almost"),
    ("rugăciune în dreptul acestei case", "for, concerning"), ("magii au venit", "wise men"), ("dincolo de iesle", "manger"),
    ("ca Zaheu în dud", "Zacchaeus"), ("cercetarea Domnului", "searching"), ("formația de tineri", "music group"),
])
def test_glossary_and_idiom_rows(ro, en):
    import translate
    g = translate.Glossary()
    assert any(en in r["en"] for r in g.relevant(ro) + g.idioms(ro))


# --- names and misheard phrases (ideas 2, 26, 28) -------------------------------------------------------------
_NAMES = ["Emanuel Zet", "Ion Regalu", "Nelu Codrescu", "Anca Codrescu"]


def test_what_both_recognisers_heard_is_not_a_name():
    import names
    fix = lambda t, alt="": names.repair_ro(t, _NAMES, {"palat", "palatul", "era"}, {"ana", "anca", "ion", "nelu"}, alt)[0]   # noqa: E731
    assert fix("familia Codresku", "familia Codresku") == "familia Codrescu"            # only respelled
    assert "Codrescu" not in fix("familia Codreanu", "familia Codreanu")
    assert fix("sora Anka", "sora Anka") == "sora Anca"


def test_regal_is_a_word():
    import gate
    assert "regal" in gate.lexicon()["ro"]


def test_a_bible_first_name_is_not_boosted_with_its_surname():
    import names
    assert names.boosted(_NAMES, []) == _NAMES[1:]
    assert names.boosted(_NAMES, ["Emanuel Zet"]) == _NAMES


def test_emanuel_is_christ_and_the_prophet_of_the_book():
    import names
    fix = lambda t, alt="", book="", prev="": names.bible_names(t, alt, prev, book, _NAMES)[0]   # noqa: E731
    assert fix("Îl primim pe Hristos, Emanuel Zet, este cu noi", "Dumnezeu este cu noi") == \
        "Îl primim pe Hristos, Emanuel, Dumnezeu este cu noi"
    assert fix("Fratele Emanuel Zet cântă", "Fratele Emanuel Zet cântă") == "Fratele Emanuel Zet cântă"
    assert fix("îl trimite pe Isaac la Ahaz", "", "Isaia") == "îl trimite pe Isaia la Ahaz"
    assert fix("Avraam și Isaac", "", "Isaia") == "Avraam și Isaac" and fix("pe Isaac", "Isaac", "Isaia") == "pe Isaac"


@pytest.mark.parametrize("heard, alt, right", [
    ("binecuvântați să fie în numele Lui", "", "binecuvântat să fie numele Lui"),
    ("vom lăuda în numele Domnului", "vom lăuda numele Domnului", "vom lăuda numele Domnului"),
    ("vom lăuda în numele Domnului", "vom lăuda în numele Domnului", "vom lăuda în numele Domnului"),
    ("împotriviți-vălui în credință", "", "împotriviți-vă lui în credință"),
    ("dar îndrăzniți au biruit lumea", "", "dar îndrăzniți, Eu am biruit lumea"),
    ("Lennoiește în fiecare dimineață", "", "Le înnoiește în fiecare dimineață"),
    ("entuziasmul e rupe", "", "entuziasmul erupe"),
    ("dar măgăți, mă prinde de credincioși și-a ta", "", "dar mă agăț, mă prind de credincioșia Ta"),
    ("căci nu ești tatăl nostru", "", "căci Tu ești tatăl nostru"),
    ("un verset pe scrinuri", "", "un verset pe ecrane"),
    ("vă spunem bine, ați venit", "", "vă spunem bine ați venit"),
    ("buricii și părinții noștri", "", "bunicii și părinții noștri"),
    ("să-i votez cu Duhul Sfânt", "", "să-i botez cu Duhul Sfânt"),
    ("eu votez cu el", "", "eu votez cu el"),
    ("din locașul Suceava Sfânt", "", "din locașul Său cel Sfânt"),
    ("un Mântuitor nu s-a dat", "", "un Mântuitor ni s-a dat"), ("căci un mântuitor nu s-a dat", "", "căci un mântuitor ni s-a dat"),
])
def test_phrases_misheard_at_christmas(heard, alt, right):
    import phrase_repair
    assert phrase_repair.repair(heard, alt=alt)[0] == right


# --- English among the Romanian (idea 12) ---------------------------------------------------------------------
@pytest.mark.parametrize("ro, multi, inside", [
    ("Au Iisus Christ, Lives din Aur Har.", "How Jesus Christ lives in our heart.", True),
    ("un merit Hristos, și apoi Happy Halds.", "Merry Christmas and Happy Holidays.", True),
    ("Domnul Isus trăiește în inima noastră.", "How Jesus Christ lives in our heart.", False),   # good Romanian
    ("Au Iisus Christ, Lives din Aur Har.", "How kut coborila lives in our heart.", False),    # no clean English
    ("", "How Jesus Christ lives in our heart.", False),
])
def test_an_english_sentence_in_a_romanian_sermon(ro, multi, inside):
    from live.pipeline import english_inside_romanian
    assert english_inside_romanian(ro, multi) is inside


def test_ums_are_not_foreign_words():
    from live.pipeline import clean_english, non_english
    assert non_english("We had uh two uh nurses um f uh doing full-time ministry.") == 0
    assert non_english("She shall kut the children cu tre") == 3
    assert clean_english("Uh today I'm gonna be presenting the uh mission trip", 6)
    assert not clean_english("uh um today f I", 3) and not clean_english("Rugashuni Russia Benefantaro shelly binary one", 4)


def test_the_english_is_shown_as_said(tmp_path):
    import json, sys, pathlib                                            # noqa: E401
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from test_live_failures import _clause, _live
    live = _live(tmp_path)
    live._handle(_clause(1, ro="Au Iisus Christ, Lives din Aur Har.", multi="How, um, Jesus Christ lives in our heart."))
    d = [json.loads(x) for x in open(live.log_path)][-1]
    assert d["translation"].rstrip(".") == "How, Jesus Christ lives in our heart" and d["lang"] == "ro"
    assert d["english_inside"].startswith("Au Iisus")


def test_all_hail_is_not_hailstones():                                       # idea 18, the rehearsal of 12-22
    import en_ro
    assert en_ro.after("Let me do voices on all hail.", "Lasă-mă să fac vocile pe toată grindina.") == \
        "Lasă-mă să fac vocile pe slavă."
    assert en_ro.after("There was hail.", "A fost grindină.") == "A fost grindină."


# --- the second recogniser's word (idea 44) ---------------------------------------------------------------------
_WORDS = {"capului", "inimile", "rânduite", "bunicii", "situația", "curând", "oricei"}


def _spelled(words):
    return {w: w.lower() in _WORDS for w in words}


@pytest.mark.parametrize("ro, multi, want", [
    ("perii taului, cum spune Eclesiastul", "perii, capului, cum spune Eclesiastul", "perii capului, cum spune Eclesiastul"),
    ("să păstrăm minimile deschise", "să păstrăm inimile deschise", "să păstrăm inimile deschise"),
    ("vom fi în situația aceasta", "vom fi în stația aceasta", "vom fi în situația aceasta"),          # a word already
    ("a venit cu Varuna la noi", "a venit cu inimile la noi", "a venit cu Varuna la noi"),              # a name
    ("să păstrăm minimile deschise", "we keep the inimile open today", "să păstrăm minimile deschise"),  # not Romanian
])
def test_a_non_word_gives_way_to_the_other_recogniser(ro, multi, want):
    import gate
    import second
    assert second.swap(ro, multi, gate.lexicon(), spelled=_spelled)[0] == want


def test_without_the_spelling_checker_nothing_changes():
    import gate
    import second
    ro = "să păstrăm minimile deschise"
    assert second.swap(ro, "să păstrăm inimile deschise", gate.lexicon(), spelled=lambda w: None) == (ro, [])


def test_the_spelling_checker_itself():
    import spelling
    got = spelling.romanian(["cablul", "buite"])
    if got is None:
        pytest.skip("no Romanian spelling checker on this machine")
    assert got == {"cablul": True, "buite": False}


@pytest.mark.parametrize("ro, multi, want", [
    ("de oameni de ăștia are nevoie de Dumnezeu", "De oameni dești are nevoie Dumnezeu.", "de oameni de ăștia are nevoie Dumnezeu"),
    ("omul are nevoie de Dumnezeu", "omul are nevoie Dumnezeu", "omul are nevoie de Dumnezeu"),
    ("Dumnezeu să te binecuvinteze, Mihail să ne binecuvinteze pe noi toți", "",
     "Dumnezeu să te binecuvinteze, Mihail, și să ne binecuvinteze pe noi toți"),
])
def test_who_needs_whom(ro, multi, want):
    import phrase_repair
    assert phrase_repair.repair(ro, set(), "", multi)[0] == want


# --- boosts (ideas 9 and 28) --------------------------------------------------------------------------------------
def test_the_wise_men_are_boosted_in_december_only():
    import engine
    assert "magii" in engine.church_phrases(12) and "magii" not in engine.church_phrases(6)
    assert {"iesle", "bunicii", "o mânie veșnică"} <= set(engine.church_phrases(6))


def test_queen_athaliah():
    import phrase_repair
    fix = lambda s: phrase_repair.repair(s, set())[0]                    # noqa: E731
    assert fix("Când Natalia a devenit împărăteasă, i-a omorât") == "Când Atalia a devenit împărăteasă, i-a omorât"
    assert fix("Natalia a cântat frumos") == "Natalia a cântat frumos"


@pytest.mark.parametrize("ro, want", [
    ("lăudat și binecuvântați, să fie în numele Domnului.", "lăudat și binecuvântat să fie numele Domnului."),
    ("lăudat și binecuvântat să fie numele Domnului", "lăudat și binecuvântat să fie numele Domnului"),
    ("Vlad să fie Isus", "Slăvit să fie Isus"),
    ("Vlad să fie cuminte", "Vlad să fie cuminte"),
])
def test_blessings_misheard(ro, want):
    import phrase_repair
    assert phrase_repair.repair(ro, set())[0] == want


def test_nica_is_a_word():
    import gate
    import second
    ro = "Trezește-te nică, tu nu-ți dai seama"
    assert second.swap(ro, "Trezește-te nenică, tu nu-ți dai seama", gate.lexicon(), spelled=lambda w: {x: x == "nenică" for x in w})[0] == ro


# --- with the 12-13 evening fixes ---------------------------------------------------------------------------------
def test_no_colon_after_and_then():
    import translate
    assert translate.join_verse("And then", "He came in the Spirit") == "And then he came in the Spirit"
    assert translate.join_verse("and he says", "God is love.") == "and he says: God is love."


def test_madian_evening_is_tuesday():
    import phrase_repair
    assert phrase_repair.repair("Apoi, Madian seara, avem rugăciune", set())[0] == "Apoi, Marți seara, avem rugăciune"
    assert "Madian" in phrase_repair.repair("a fugit în Madian, seara", set())[0]
