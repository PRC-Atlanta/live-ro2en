"""Lessons of the Sunday 2026-11-29 morning service (docs/translation_ideas.md: the bullets dated
"2026-11-29 morning" under ideas 2, 3, 5/35, 11, 13, 23, 25, 28 and 37, the live notes of that day
and idea 38). The Romanian lines are the ones seen live; people's names are placeholders."""
import json
import pathlib
import sys
import time
import types

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "live"))
import guards as G                                       # noqa: E402
import phrase_repair as R                                # noqa: E402
import scripture as S                                    # noqa: E402
import sentences as SE                                   # noqa: E402
import verses as V                                       # noqa: E402
from live import engine, gate                            # noqa: E402
from live import translate as T                          # noqa: E402
from live.app import Live                                # noqa: E402
from live.pipeline import christmas_to_hristos, open_end, other_language   # noqa: E402

LEX = gate.lexicon()


class PP:
    last_error = None

    def __init__(self):
        self.shown = []

    def show(self, text):
        self.shown.append(text)
        return True

    def clear(self):
        return True


def _live(tmp_path, translate=lambda t, src, tgt, *a, **k: f"[{tgt}] {t}", sentences=False):
    live = Live(yaml.safe_load(open(ROOT / "config.yaml")), types.SimpleNamespace(file=None))
    live.lc["translate_sentences"] = sentences
    live.log_path = tmp_path / "log.jsonl"
    live.seen = []
    live.tr = types.SimpleNamespace(translate=lambda t, src, tgt, *a, **k: live.seen.append((src, tgt, t)) or translate(t, src, tgt))
    live.pp = PP()
    return live


def _clause(i, t0, t1, ro="", multi="", level=None):
    ev = {"id": i, "ro": ro, "multi": multi, "en": "", "t_start": t0, "t_end": t1, "t_emit": t1 + 0.1,
          "stt_s": 0.1, "audio_s": t1 - t0}
    if level is not None:
        ev["level"] = {"speech_db": level}
    return ev


def _log(live):
    return [json.loads(line) for line in open(live.log_path)] if live.log_path.exists() else []


# --- 1. idea 28: misheard words that flip the meaning ------------------------------------------
def test_new_phrases_are_boosted():
    for p in ("și-a înnoit bunătatea", "își înnoiește", "nimicească", "lovesc în nimeni", "stăm în picioare",
              "hrană tare", "pocăință", "pocăința", "slăbănogul", "în veac", "Marți seara", "colecta",
              "chioșc", "bun venit"):
        assert p in engine.CHURCH_PHRASES
    for p in ("certuri", "cec", "sanctuarul"):          # tried, left out: no fix, WER a little worse
        assert p not in engine.CHURCH_PHRASES


@pytest.mark.parametrize("heard, fixed", [
    ("Adevărul trebuie spus, Dumnezeu și-a înoit bunătatea.", "Dumnezeu și-a înnoit bunătatea."),
    ("N-a spus că vrea să neimicească biserica asta.", "să nimicească biserica"),
    ("așa cum stăm închisoare înaintea Ta", "stăm în picioare"),
    ("al treilea factor este ocăința", "este pocăința"),
    ("căci îndurarea Lui ține în viață.", "ține în veac."),
    ("căci în viață ține îndurarea Lui.", "în veac ține"),
    ("cine face voia lui Dumnezeu rămâne în viață.", "rămâne în veac."),
    ("Mar sera, Cuvântul Domnului a fost aici", "Marți seara,"),
    ("Bun, veniți la noi.", "Bun venit la noi."),
    ("le-am dat lapte, nu hranatare", "nu hrană tare"),
    ("Bine, ar fi toată viața noastră", "Bine ar fi toată"),
])
def test_near_misses_are_repaired_by_their_context(heard, fixed):
    text, fixes = R.repair(heard, LEX)
    assert fixed in text and fixes


@pytest.mark.parametrize("right", [
    "Dumnezeu ne ține în viață.", "a rămas în viață după accident", "l-au băgat în închisoare",
    "căința lui a fost adevărată", "nu mai fac colecta corectă", "mergem prin cer", "Bun, veniți aici repede",
    "stăm în picioare", "bun venit tuturor", "în sectorul doi", "au locuit în corturi", "Bine, am înțeles.",
    # found by running the rule over every service log and the corrected sermons
    "Domnul își înnoiește bunătatea față de noi.", "frații și surori, eu am experimentat.",
    "slăviți să fie Domnul, vă invit", "Haideți să ne ridicăm în picioare.", "veți putea sta în picioare",
    "Hrana tare e pentru oameni mari", "Casa voastră va rămâne în picioare.", "frați, surori",
])
def test_right_words_are_never_changed(right):
    assert R.repair(right, LEX) == (right, [])


def test_the_pipeline_repairs_and_logs_it(tmp_path):
    live = _live(tmp_path)
    t = time.time() - 20
    live._handle(_clause(1, t, t + 3, ro="Dumnezeu și-a înoit bunătatea față de noi."))
    rec = _log(live)[-1]
    assert "înnoit" in live.seen[-1][2] and rec["phrases_fixed"]
    live.lc["phrase_repair"] = False
    live._handle(_clause(2, t + 4, t + 7, ro="Dumnezeu și-a înoit bunătatea față de noi."))
    assert "înoit" in live.seen[-1][2]


# --- 2. idea 35 / 5: negations ---------------------------------------------------------------
@pytest.mark.parametrize("src, out", [
    ("N-am fost în gândul meu înainte să mă ridic aici.", "I was in my thoughts before I stood up here."),
    ("N-a spus că vrea să nimicească biserica asta.", "He said that he wants to destroy this church."),
])
def test_a_lost_initial_n_is_flagged_and_may_go_to_nllb(src, out):
    issues = G.mismatches(src, out, "ro", "en")
    assert issues["negation"]["initial"]
    assert G._fallback_may_fix(issues)
    assert "starts with a negation" in G._note(issues, src, "ro")


def test_the_guard_takes_nllb_when_gemma_keeps_losing_the_initial_n():
    class Gemma:
        takes_note = True
        context = []

        def translate(self, *a, **k):
            return "I was in my thoughts before I stood up here."

    class NLLB:
        def translate(self, *a, **k):
            return "I wasn't in my thoughts before I got up here."
    out, rec = G.check(Gemma(), "N-am fost în gândul meu înainte să mă ridic aici.",
                       "I was in my thoughts before I stood up here.", "ro", "en", fallback=NLLB())
    assert out.startswith("I wasn't") and rec["guard"]["kept"] == "fallback"


def test_a_stray_nu_mid_sentence_is_not_initial():
    issues = G.mismatches("Vă nu salută frații de acolo.", "The brothers greet you from there.", "ro", "en")
    assert not issues["negation"].get("initial") and not G._fallback_may_fix(issues)


@pytest.mark.parametrize("text", ["Și nu poți să spui.", "vă iubesc pe toți și n-am spus-o.", "nu pot să zic."])
def test_a_negated_verb_of_saying_waits_for_what_is_said(text):
    assert open_end(text)


def test_a_rhetorical_nu_vreti_stays_a_question():
    src = "nu vreți, cei ce au plecat să vină înapoi."
    assert any("rhetorical question" in n for n in G.notes(src, "ro"))
    assert not G.question_for_statement(src, "Don't you want those who left to come back?")
    assert not any("rhetorical" in n for n in G.notes("Nu vreți să mai veniți.", "ro"))


def test_the_sentence_buffer_holds_an_open_end_through_a_quiet(tmp_path):
    live = _live(tmp_path, sentences=True)
    live.lang.set_mode("ro-en")
    t = time.time() - 20
    live._on_clause(_clause(1, t, t + 3, ro="vă iubesc pe toți și n-am spus-o."))
    live._on_quiet({"t": t + 4.2, "since": t + 3})          # 1.2 s of silence: would close a sentence
    assert live._sent_evs()
    live._on_clause(_clause(2, t + 4.5, t + 7, ro="bătând în dreptul nimănui."))
    live._on_quiet({"t": t + 10, "since": t + 7})
    live._drain()
    assert live.seen and "n-am spus-o bătând" in live.seen[-1][2]


# --- 3. idea 11: «domnul» -----------------------------------------------------------------------
@pytest.mark.parametrize("src, want", [
    ("asta nu o să vă spun însă domnul a spus că el este bun", "însă Domnul a spus"),
    ("și domnul mi-a spus în rugăciune", "și Domnul mi-a spus"),
    ("Doamne, domnul nostru", "Doamne, Domnul nostru"),
])
def test_domnul_with_a_verb_of_speaking_or_prayer_is_the_lord(src, want):
    assert want in G.lord_domnul(src)


@pytest.mark.parametrize("src", ["domnul Popescu a spus", "i-am zis domnului doctor", "domnul din Chicago a zis",
                                 "a venit domnul de la gaze", "domnule, vă rog"])
def test_a_man_stays_a_man(src):
    assert G.lord_domnul(src) == src


# --- 4. idea 13: English → Romanian ---------------------------------------------------------------
@pytest.mark.parametrize("src, out, want", [
    ("Christ's blood proclaims mercy.", "Sângele Crăciunului proclamă milă.", "Sângele lui Hristos proclamă"),
    ("Christ is Lord.", "Cristos este Domnul.", "Hristos este Domnul."),
    ("In Hebrews, it says", "În ebraică, spune", "În Evrei, spune"),
    ("the letters to the Hebrews", "scrisorile evreilor", "Epistola către Evrei"),
    ("And to properly understand Hebrews.", "Și să înțeleagă bine ebreii.", "Și să înțeleagă bine Evrei."),
    ("This was a letter for the Hebrews.", "Aceasta a fost o scrisoare către evrei.", "Aceasta a fost o scrisoare către evrei."),
    ("I used to think so", "Eram obișnuit să gândesc așa", "Obișnuiam să gândesc așa"),
    ("Thank you.", "Mulțumesc, domnule.", "Mulțumesc."),
])
def test_the_glossary_pass_after_nllb(src, out, want):
    assert want in T.en_ro_glossary(src, out)


def test_christs_is_not_mapped_to_a_name_before_nllb():
    # the bench: "Christ's" was changed to "Christmas" (the glossary's Operation Christmas Child) before
    # NLLB, which wrote «Sângele Crăciunului»; the Hristos rule never saw "Christ"
    import gate
    import names
    g = T.Glossary()
    assert names.map_back("Christ's blood proclaims mercy.", g.names, gate.lexicon()["en"]) == \
        "Christ's blood proclaims mercy."
    assert names.map_back("Operation Crismas Child", g.names, gate.lexicon()["en"]) == "Operation Christmas Child"


def test_christmas_stays_crăciun_and_sir_stays_domnule():
    assert "Crăciun" in T.en_ro_glossary("Merry Christmas, Christ is born", "Crăciun fericit, Hristos s-a născut")
    assert "domnule" in T.en_ro_glossary("Thank you, sir.", "Mulțumesc, domnule.")


@pytest.mark.parametrize("text, want", [
    ("Next slide, please.", ""), ("And can we go to the next slide please? So Jesus is Lord.", "So Jesus is Lord."),
    # the bench: «Du-te!», «Să mergem.», «Așa că hai să mergem.» were left of these
    ("Go next slide, please.", ""), ("Let's go next slide please.", ""), ("So let's go next slide.", ""),
    ("Let's go.", "Let's go."), ("We go to the store.", "We go to the store."),
    ("the theological depth death of it", "the theological depth of it"), ("we live life", "we live life"),
    ("I used to think that way.", "I was accustomed to think that way."),
    ("the way we used to be", "the way we were before"),
])
def test_english_prepared_for_nllb(text, want):
    assert T.prep_en(text) == want


def test_a_stage_direction_alone_is_not_captioned(tmp_path):
    live = _live(tmp_path)
    live.lang.current = "en"
    live.lang.mode = "en-ro"
    t = time.time() - 20
    live._handle(_clause(1, t, t + 2, ro="", multi="Next slide, please."))
    assert not live.seen and _log(live)[-1]["outcome"] == "stage_direction"


# --- 5. idea 23: idioms ---------------------------------------------------------------------------
@pytest.mark.parametrize("src, row", [
    ("m-a durut familia și adunarea", "mă doare (de) familia / biserica"),
    ("la ce mi-au folosit banii", "la ce (mi-)a folosit"), ("degeaba ne rugăm aici", "degeaba"),
    ("putere de veghere", "veghere / a veghea"), ("pecetluiește rugăciunea cu ascultare și cu răspuns", "rugăciune cu ascultare"),
    ("un cărucior cu rotile", "cărucior cu rotile"), ("în amândouă rândurile", "în amândouă rândurile"),
    ("nu mai zic de copii", "nu mai zic (de)"), ("ne uităm, căutăm", "ne uităm (la / în jur)"),
    ("n-am fost sortiți eșecului", "sortiți"), ("sunt dator să spun", "a fi dator să"),
    ("Bine ar fi toată viața", "bine ar fi să"), ("o bătaie cu pumnul în piept", "bătaie cu pumnul în piept"),
    # the two rows added live on 2026-11-29 stay
    ("ne rugăm în comun", "rugăciune în comun"), ("suntem la rugăciune de cauză", "rugăciune de cauză"),
    # the bench: «slăbănogul» was heard right (boosted) and still came out "the weakness"
    ("și contextul slăbănogului de la neputință", "slăbănogul"), ("precum slăbănogul", "slăbănogul"),
])
def test_idiom_rows(src, row):
    assert row in [r["ro"] for r in T.Glossary().idioms(src)]


# --- 6. idea 3: verses ----------------------------------------------------------------------------
def test_versetul_n_keeps_the_chapter_announced_last():
    r = S.Reading()
    r.update("din Psalmul 106 și acesta este primul verset")
    for _ in range(8):
        r.update("bla bla bla")
    ref = r.update("cum spune Psalm, Psalmul în versetul 4,7.")
    assert (ref.chapter, ref.verse) == (106, 47)
    assert S.Reading().update("cum spune Psalmul în versetul 47") is None      # no chapter known: none


def test_versetul_d_comma_d_is_one_verse():
    assert S.verse_digits("Psalmul în versetul 4,7.") == "Psalmul în versetul 47."
    assert S.verse_digits("versetele 4, 7") == "versetele 4, 7"


def test_an_announced_span_stays_in_force_while_it_is_read():
    r = S.Reading()
    r.update("Evanghelia lui Matei, capitolul 9, versetele 1 până la 13")
    for _ in range(20):
        ref = r.update("Isus a trecut marea și a venit în cetatea sa.")
    assert ref is not None and ref.chapter == 9


def test_a_book_name_cut_short_is_still_the_book():
    assert S.find("1 Tesalonic, în capitolul 5, versetul 18, spune:").name("en") == "1 Thessalonians 5:18"


def test_a_verse_caption_does_not_repeat_the_caption_before():
    assert T.drop_repeat("to say praise the Lord, for He is good.",
                         "for he is good, for his loving kindness endures forever.") == \
        "for his loving kindness endures forever."
    assert T.drop_repeat("I said it", "I said it") == "I said it"


@pytest.fixture(scope="module")
def matcher():
    return V.Matcher(background=False)


def _read(m, pieces):
    m.reset()
    reading, out = S.Reading(), []
    for p in pieces:
        out.append(m.match(p, "ro", "en", reading.update(p), reading.announced))
    return out


def test_a_verse_caption_never_ends_before_its_negation(matcher):
    out = _read(matcher, ["Ezechiel 22, versetul 28.", "Prorocii lor au tencuit cu ipsos.",
                          "Zic așa vorbește Domnul, și Domnul nu vorbește."])
    if out[-1] is None or not out[-1].caption:
        pytest.skip("not matched on this Bible text")
    assert not out[-1].caption.rstrip(" ,").endswith(" has")


# --- 7. idea 38: the sentence cap -----------------------------------------------------------------
def _ev(i, t0, t1, ro):
    return {"id": i, "ro": ro, "t_start": t0, "t_end": t1}


def test_quality_caps_a_sentence_at_8_s_or_20_words():
    q = yaml.safe_load(open(ROOT / "config.yaml"))["profiles"]["quality"]
    assert q["sentence_cap_s"] == 8.0 and q["sentence_cap_words"] == 20


def test_a_long_sentence_is_cut_before_a_conjunction_with_no_comma():
    c = SE.SentenceCutter(cap_s=8, cap_words=20)
    out = c.add(_ev(1, 0, 11, "și vrem să-i aducem lui Dumnezeu mulțumire și închinarea noastră să fie primită "
                              "înaintea Lui în dimineața aceasta frumoasă"))
    assert out and out[0][1] == "cap"
    head = " ".join(e["ro"] for e in out[0][0])
    assert head.endswith("mulțumire") and c.evs[0]["ro"].startswith("și închinarea")


def test_the_cap_never_cuts_after_a_held_word():
    c = SE.SentenceCutter(cap_s=4, cap_words=8)
    out = c.add(_ev(1, 0, 6, "eu cred că nu și vreau să văd pe toți aici azi"))
    head = " ".join(e["ro"] for e in out[0][0]) if out else ""
    assert not head.rstrip(",").endswith(" nu")


def test_the_word_cap_alone_cuts():
    c = SE.SentenceCutter(cap_s=60, cap_words=10)
    assert c.add(_ev(1, 0, 4, "unu doi trei patru cinci, și șase șapte opt nouă zece unsprezece doisprezece"))


# --- 8. idea 2: places, Operation Christmas Child, runs of names ---------------------------------
def _places():
    lines = (ROOT / "keywords_en.txt").read_text(encoding="utf-8").split("# --- Places", 1)[1].splitlines()[1:]
    out = []
    for line in lines:
        if line.startswith("# ---"):
            break
        if line.strip() and not line.startswith("#"):
            out.append(line.strip())
    return out


def test_a_standing_places_list_is_in_names_and_words():
    places = _places()
    assert {"Georgia", "Macon", "Tennessee", "Nashville", "Pennsylvania"} <= set(places)
    assert "Maine" not in places                            # «mâine» (tomorrow) would be pulled to it


def test_places_are_not_boosted_in_the_romanian_recogniser():
    # bench 2026-11-29: «Colinda» → «Carolina», "vopsesc Wisconsin.", "Tennessee. States."
    import names
    gloss = types.SimpleNamespace(session=[], user=[], names=[], extra_names=["Iulian Costea"])
    assert "Wisconsin" not in names.ro_names(gloss)
    assert "Carolina" not in " ".join(engine.CHURCH_PHRASES)
    assert {"Georgia", "Atlanta"} <= set(engine.CHURCH_PHRASES)


def test_georgia_is_not_repaired_into_a_first_name():
    import names
    text, fixes = names.repair_ro("care are ca centru în Macon, Georgia, el ne va vizita",
                                  ["Gheorghiță", "Georgia", "Macon"], LEX, LEX)
    assert "Georgia" in text and not fixes


@pytest.mark.parametrize("ro, multi, want", [
    ("în ce privește Aration Christmas Charles Shubaks Ghes", "Operation Christmas Child Suit. Shoebox Gifts",
     "Operation Christmas Child"),
    ("pentru Christmas Chal la Collection Center.", "pentru Christmas Child la Collection Center.",
     "Operation Christmas Child"),
])
def test_operation_christmas_child_is_kept(ro, multi, want):
    assert want in christmas_to_hristos(ro, multi)


def test_christmas_alone_is_still_hristos():
    assert christmas_to_hristos("Christmas a înviat!", "Hristos a înviat!") == "Hristos a înviat!"


def test_a_run_of_names_is_not_cut_at_its_full_stops():
    c = SE.SentenceCutter(names=frozenset({"popescu", "ion", "maria"}))
    out = c.add(_ev(1, 0, 3, "familia Popescu Ion. Maria și familia"))
    assert not out
    assert SE.ends_in_names("familia Popescu Ion și Maria.", frozenset({"popescu", "ion", "maria"}))
    assert not SE.ends_in_names("am vorbit cu Maria.", frozenset({"maria"}))


# --- 9. idea 37: many voices, other languages ---------------------------------------------------
def test_spanish_is_another_language():
    assert other_language("Durante el sistema.")
    assert not other_language("El este bun pentru noi.") and not other_language("He is good to us.")


def test_a_quiet_murmur_never_switches_to_english(tmp_path):
    live = _live(tmp_path)
    live._level_over = lambda a, b: {"speech_db": -46.5}
    t = time.time() - 20
    live._handle(_clause(1, t, t + 2, ro="", multi="shelly binary."))
    assert live.lang.current == "ro" and not any(tgt == "ro" for _, tgt, _ in live.seen)


def test_the_congregation_praying_together_is_not_captioned(tmp_path):
    live = _live(tmp_path)
    live._level_over = lambda a, b: {"speech_db": -39.4}
    t = time.time() - 20
    live._handle(_clause(1, t, t + 2, ro="", multi="Rugashuni, Russia Benefantaro."))
    assert not live.seen


def test_a_loud_english_speaker_still_switches(tmp_path):
    live = _live(tmp_path)
    live._level_over = lambda a, b: {"speech_db": -20.0}
    t = time.time() - 20
    live._handle(_clause(1, t, t + 3, ro="", multi="Praise the Lord for this wonderful day."))
    assert live.seen[-1][:2] == ("en", "ro")


# --- 10. idea 25: a date said twice at a join -----------------------------------------------------
def test_a_day_heard_twice_after_a_month():
    assert G.month_days("spre dimineața decembrie 255.", "spre dimineața decembrie 25.")[0] == \
        "spre dimineața decembrie 25."
    assert G.month_days("decembrie 255", "decembrie 28")[0] == "decembrie 255"
    # the bench: the English recogniser heard «24 decembrie» first, then «decembrie 25»
    assert G.month_days("în seara de 24 decembrie, spre dimineața decembrie 255.",
                        "în seara de 24 decembrie. spre dimineața decembrie 25.")[0] == \
        "în seara de 24 decembrie, spre dimineața decembrie 25."


def test_an_english_day_split_at_a_piece_end_is_joined():
    c = SE.SentenceCutter(key="multi")
    out = c.add({"id": 1, "multi": "and the practice dates are December 1.", "t_start": 0, "t_end": 3})
    out += c.add({"id": 2, "multi": "4th, December 11th, and December 20th.", "t_start": 3.2, "t_end": 6})
    assert not out
    assert "December 14th," in SE.sentence_text(" ".join(e["multi"] for e in c.evs))
    assert SE.date_open("the practice dates are December 1.")
