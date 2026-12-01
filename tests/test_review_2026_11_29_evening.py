"""Lessons of the Sunday 2026-11-29 evening service (docs/translation_ideas.md: the bullets dated
"2026-11-29 evening" under ideas 2, 3, 6, 9, 11, 13, 23, 28 and 39). The Romanian lines are the ones
seen live; people's names are placeholders where they are not needed."""
import pathlib
import sys
import time
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "live"))
import guards as G                                       # noqa: E402
import heard_names as H                                  # noqa: E402
import phrase_repair as R                                # noqa: E402
import scripture as S                                    # noqa: E402
import verses as V                                       # noqa: E402
from live import engine                                  # noqa: E402
from live import translate as T                          # noqa: E402
from live import pipeline                                # noqa: E402

GLOSS = T.Glossary(str(ROOT / "glossary.csv"))


@pytest.fixture(scope="module")
def bible():
    return V.Matcher(background=False).bible


def read(m, pieces, ref_text=None):
    rd = S.Reading()
    if ref_text:
        rd.update(ref_text)
    out = []
    for p in pieces:
        rd.update(p)
        out.append(m.match(p, "ro", "en", rd.ref, rd.announced))
    return out


# --- idea 39: a saved name the speaker did not say -----------------------------------------------------
SAVED = ["Ilie Puha", "Vlad Puha", "Gabi Peter", "Mitică Maftean"]
COMMON = {"peter", "brother", "was", "saying", "here"}


def test_a_saved_name_not_in_the_romanian_is_found():
    assert G.invented_names("Spunea fratele aici.", "Brother Ilie Puha was saying here.", SAVED,
                            common=COMMON) == ["Ilie", "Puha"]


def test_a_name_said_here_or_in_the_piece_before_is_not():
    assert G.invented_names("Spunea fratele Ilie aici.", "Brother Ilie was saying here.", SAVED, common=COMMON) == []
    assert G.invented_names("Spunea aici.", "Brother Puha was saying here.", SAVED,
                            prev="Fratele Puha a predicat.", common=COMMON) == []


def test_an_english_word_or_bible_name_in_a_saved_name_is_never_counted():
    # «Petru» → "Peter" while Gabi Peter is saved
    assert G.invented_names("Petru s-a lepădat.", "Peter denied Him.", SAVED, common=COMMON) == []


def test_the_name_goes_and_the_brother_stays():
    assert G.drop_names("Brother Ilie Puha was saying here.", ["Ilie", "Puha"]) == "The brother was saying here."
    assert G.drop_names("He thanked Ilie Puha for it.", ["Ilie", "Puha"]) == "He thanked for it."


class Gemma:
    """Answers in turn; takes a note like the local Gemma."""
    takes_note = True

    def __init__(self, answers):
        self.answers, self.calls, self.context = list(answers), [], []

    def translate(self, text, src, tgt, gloss=None, use_context=False, note=""):
        self.calls.append(note)
        return self.answers.pop(0) if self.answers else ""


def test_the_guard_retries_with_a_note_and_keeps_the_answer_without_the_name():
    tr = Gemma(["Brother Ilie Puha was saying here.", "The brother was saying here."])
    out, rec = G.check(tr, "Spunea fratele aici.", "Brother Ilie Puha was saying here.", "ro", "en",
                       names=SAVED, common=COMMON)
    assert out == "The brother was saying here."
    assert rec["guard"]["issues"]["names"] == ["Ilie", "Puha"] and rec["guard"]["kept"] == "note"
    assert "names no one" in tr.calls[-1]


def test_when_every_retry_names_him_the_name_is_taken_out():
    tr = Gemma(["Brother Ilie Puha was saying here."] * 3)
    out, rec = G.check(tr, "Spunea fratele aici.", "Brother Ilie Puha was saying here.", "ro", "en",
                       names=SAVED, common=COMMON)
    assert out == "The brother was saying here." and rec["guard"]["kept"] == "names_dropped"


def test_no_names_no_check():
    tr = Gemma([])
    assert G.check(tr, "Spunea fratele aici.", "Brother Ilie Puha was saying here.", "ro", "en") == \
        ("Brother Ilie Puha was saying here.", {})


def test_the_prompts_example_is_no_saved_name():
    # the example was «fratele Ilie Puha» (a saved name Gemma filled «fratele» with); only the name changed
    # (a reworded example cost luigi-mitoi chrF++ 0.5 on the bench; this one gained 0.26)
    s = T.SYSTEM[("ro", "en")]
    assert "Puha" not in s and "(fratele Ilie Rădulescu = brother Ilie Rădulescu)" in s
    assert G.invented_names("Spunea fratele aici.", "Brother Ilie Puha was saying here.", ["Ilie Puha"]) == ["Ilie", "Puha"]


# --- idea 3: verse splices ----------------------------------------------------------------------------
def test_a_short_piece_still_inside_the_verse_gets_the_published_words(bible):
    m = V.Matcher(background=False)
    a, b = read(m, ["Duceți-vă și spuneți lui Ioan, ce ați văzut și ce ați?", "auzit?"])
    assert a.ref == "Luke 7:22" and a.caption.endswith("you have seen")
    assert b is not None and b.inside and b.caption == "and heard."          # not the translator's "heard?"


def test_the_rest_of_a_verse_in_another_order_is_shown_as_nothing(bible):
    m = V.Matcher(background=False)
    a, b = read(m, ["vă strângeți la noi, spre locul de unde", "o veți auzi."])
    assert a.ref == "Nehemiah 4:20"
    assert b is not None and b.inside and b.caption == ""                    # not "you will hear."


def test_the_next_verse_words_that_say_the_piece_are_its_caption(bible):
    # 1 John 4:4 (luigi-mitoi bench): «și i-ați biruit» was shown as nothing, "and you have overcome" lost
    m = V.Matcher(background=False)
    a, b = read(m, ["Voi, copilașilor, sunteți din Dumnezeu", "și i-ați biruit,"])
    assert b is not None and "overcome" in b.caption


def test_the_speakers_own_sentence_after_a_verse_is_translated(bible):
    m = V.Matcher(background=False)
    out = read(m, ["Duceți-vă și spuneți lui Ioan, ce ați văzut și ce ați?", "auzit?", "Ce ați văzut?"])
    assert out[2] is None


def test_a_caption_that_starts_mid_sentence_carries_its_first_published_words(bible):
    m = V.Matcher(background=False)
    (a,) = read(m, ["Tu ești acela care are să vină sau să așteptăm pe altul?"])
    assert a.caption.startswith("you he who comes") and a.lead == "“Are"


def test_a_caption_at_a_quote_has_no_lead(bible):
    m = V.Matcher(background=False)
    (a,) = read(m, ["Duceți-vă și spuneți lui Ioan, ce ați văzut și ce ați?"])
    assert a.caption.startswith("“Go") and a.lead == ""


def test_a_wrong_chapter_still_finds_the_verse_in_the_announced_book(bible):
    m = V.Matcher(background=False)
    out = read(m, ["Dar acum ochiul meu te-a văzut.", "de aceea mi-e scârbă de mine și mă pocăiesc în țărână și cenușă."],
               ref_text="Iov capitolul 4.")
    assert out[1] is not None and out[1].ref == "Job 42:6" and "abhor" in out[1].caption


def test_the_speakers_rendering_of_the_verses_first_words_goes():
    assert T.verse_leftover("and He sent them to ask His disciples, You", "you he who comes, or should we look for another?”",
                            "“Are") == ("and He sent them to ask His disciples,", "“Are you he who comes, or should we look for another?”")
    head, cap = T.verse_leftover("And this last verse, let it remain in your heart, always, blessed is the one who I will not be a no",
                                 "occasion for stumbling in me.”", "Blessed is he who finds no")
    assert head.endswith("always,") and cap == "blessed is he who finds no occasion for stumbling in me.”"
    head, cap = T.verse_leftover("Let it remain in your heart, blessed is the one whom I will not be",
                                 "is he who finds no occasion for stumbling in me.”", "Blessed")
    assert head == "Let it remain in your heart," and cap.startswith("blessed is he who finds")
    assert T.verse_leftover("He says when you turn to God", "when once you have turned again, establish your brothers.”",
                            "You,") == ("He says,", "You, when once you have turned again, establish your brothers.”")


def test_words_of_the_speakers_own_stay():
    assert T.verse_leftover("And so I say to you all, this is important.", "for God so loved the world", "For") is None
    assert T.verse_leftover("I want to read.", "“Go and tell John", "") is None          # the caption starts a sentence
    # Ez 3:18 read, Ez 33:8 matched (luigi-mitoi bench): the speaker's "If I say to the wicked," stays
    assert T.verse_leftover("the Lord says: If I say to the wicked,", "you will surely die,’ and you don’t speak",
                            "‘O wicked man,") is None


def test_a_lead_in_goes_when_the_verse_has_its_own_speech_tag():
    assert T.speech_tag("Jesus said to him, “Receive your sight.")
    assert T.lead_in("And the Lord Jesus says to him:")
    assert not T.lead_in("I want to tell you this.")
    assert not T.speech_tag("Blessed is he who finds no occasion for stumbling in me.”")


# --- idea 28: near-misses -------------------------------------------------------------------------------
@pytest.mark.parametrize("heard,fixed", [
    ("Mari seara, cu ajutorul Domnului, ne întâlnim aici pentru rugăciune, la ora 7:30",
     "Marți seara, cu ajutorul Domnului, ne întâlnim aici pentru rugăciune, la ora 7:30"),
    ("stăruința s-a terminat un ora 11", "stăruința s-a terminat la ora 11"),
    ("la întâlnirea personală cu Domnul Francisurori, ascultați", "la întâlnirea personală cu Domnul fraților și surorilor, ascultați"),
    ("în interiorul inimidale, Vreau", "în interiorul inimii dumitale, Vreau"),
    ("Pentru că acesta o log acolo zicea", "Pentru că acesta olog acolo zicea"),
    ("îți scapeți vederea la întâlnirea", "îți capeți vederea la întâlnirea"),
    ("când el s-a cumpărat direct cu Dumnezeu, a zis", "când el s-a comparat direct cu Dumnezeu, a zis"),
    ("Copiii de la Sandiscul vor lăuda", "Copiii de la Sunday school vor lăuda"),
])
def test_evening_near_misses_are_repaired(heard, fixed):
    assert R.repair(heard)[0] == fixed


@pytest.mark.parametrize("text", ["avem probleme mari seara aceasta", "s-a cumpărat cu bani mulți",
                                  "vreau să spun un cuvânt", "un oraș mare"])
def test_real_words_stay(text):
    assert R.repair(text)[0] == text


def test_the_evening_phrases_are_boosted():
    assert "s-a comparat cu" not in engine.CHURCH_PHRASES                     # it pulled «s-ar» to «s-a»
    for p in ("inimii dumitale", "olog", "ologul", "îți capeți vederea", "împătrit",
              "Satu Mare", "Marți seara", "fraților și surorilor"):
        assert p in engine.CHURCH_PHRASES


# --- idea 9: church words -------------------------------------------------------------------------------
@pytest.mark.parametrize("ro,row", [
    ("este loc în via Domnului pentru fiecare", "via Domnului"),
    ("să binecuvinteze robii săi care vor sluji", "robii Săi"),
    ("robii săi și robele sale care vor sluji prin cântare", "robii Săi"),
    ("Nu în ultimul rând, aș vrea să ne mai rugăm", "nu în ultimul rând"),
    ("am răspunde cu precădere către situația respectivă", "cu precădere"),
    ("Ne bucurăm de această frumoasă scenetă", "scenetă"),
    ("s-a făcut stăruință vineri", "stăruință"),
    ("soția a lăsat un mesaj la un vas de lucru", "vas de lucru"),
    ("a urcat sus în dud", "dud"),
    ("Domnul Isus provădui Evanghelia", "propovăduia"),
    ("eu vreau să mă duc la apă la râu să mă botez", "râu"),
    ("Clar nu trebuie să răspundă nimeni", "clar nu"),
])
def test_the_rows_reach_the_prompt(ro, row):
    assert row in [r["ro"] for r in GLOSS.idioms(ro)]


def test_rau_bad_is_not_the_river():
    assert "râu" not in [r["ro"] for r in GLOSS.idioms("nu e rău deloc")]


def test_gods_servants_are_noted_on_the_slaves_row():
    rows = {r["ro"]: r for r in GLOSS.rows}
    assert "His servants" in rows["robi"]["note"] and "His servants" in rows["robii"]["note"]


# --- idea 2: names the service teaches -------------------------------------------------------------------
def test_an_announced_chapter_gives_its_names(bible):
    assert {"Zacheu", "Ierihon"} <= set(H.passage_names(bible, 42, 19))
    assert H.passage_names(bible, 32, 3) == ["Ninive", "Iona"]
    assert not {"Lui", "Templu", "Cuvântul"} & set(H.passage_names(bible, 42, 19) + H.passage_names(bible, 32, 3))


def test_a_name_with_a_cue_and_a_surname_is_learned():
    lex = {"vine", "costea"} - {"costea"}
    assert H.welcome_names("ne bucurăm să avem și pe fratele prezbite, Mitică Maftean, Vă rog", lex) == ["Mitică Maftean"]
    assert H.welcome_names("fratele diacon, Mihai Costea ne va da un îndemn", lex) == ["Mihai Costea"]
    assert H.welcome_names("fratele Ilie Vine mâine", lex) == []              # «vine» is a word
    assert H.welcome_names("spunea fratele aici", lex) == []


def test_what_was_learned_expires_after_the_service(monkeypatch):
    h = H.Heard()
    assert h.add_welcome(["Mitică Maftean"]) and h.add_passage(["Zacheu"], (42, 19))
    assert not h.add_passage(["Zacheu"], (42, 19))                            # once per chapter
    assert h.boost() == ["Zacheu", "Mitică Maftean"]
    later = time.time() + H.SERVICE_S + 10
    monkeypatch.setattr(H.time, "time", lambda: later)
    assert h.boost() == []


def test_the_welcome_name_is_kept_as_written_and_not_used_to_repair():
    g = T.Glossary(str(ROOT / "glossary.csv"))
    g.heard_names = ["Mitică Maftean"]
    assert "Mitică Maftean" in g.keep_names("frate, Mitică, după 20 de ani")
    p = types.SimpleNamespace(gloss=g, lc={}, _heard_names=H.Heard())
    p._heard_names.add_welcome(["Mitică Maftean"])
    info = {}
    pipeline.PipelineMixin._repair_names(p, "fratele Mitică vine", "ro", info)
    assert "names_fixed" not in info or all(f[1] != "Mitică Maftean" for f in info["names_fixed"])


def test_the_passage_names_join_the_repair():
    g = T.Glossary(str(ROOT / "glossary.csv"))
    p = types.SimpleNamespace(gloss=g, lc={}, _heard_names=H.Heard())
    p._heard_names.add_passage(["Zacheu"], (42, 19))
    info = {}
    out = pipeline.PipelineMixin._repair_names(p, "la întâlnirea personală a lui Zaheu cu Domnul", "ro", info)
    assert "Zacheu" in out


def test_satu_mare_is_kept_as_written():
    assert "Satu Mare" in GLOSS.keep_names("de la Satu Mare")
    assert "Satu Mare" in (ROOT / "keywords_en.txt").read_text()


# --- idea 6: Ilie, Iosif --------------------------------------------------------------------------------
def test_the_second_brother_of_a_list_keeps_his_name():
    assert T.keep_persons("nu te compara cu fratele Iulian, cu fratele Ilie, nu",
                          "do not compare yourself with brother Iulian, with Elijah, no", GLOSS) \
        == "do not compare yourself with brother Iulian, with Ilie, no"


def test_a_title_between_brother_and_the_name():
    assert T.keep_persons("fratele pastor Iosif și fratele prezbiter, Nicu Bodnariu",
                          "brother pastor Joseph and brother elder, Nicu Bodnariu", GLOSS) \
        == "brother pastor Iosif and brother elder, Nicu Bodnariu"


def test_the_prophet_in_the_same_piece_stays_elijah():
    assert T.keep_persons("fratele Ilie a citit despre Ilie proorocul",
                          "brother Ilie read about Elijah the prophet", GLOSS) == "brother Ilie read about Elijah the prophet"


# --- idea 11: the Lord asks, a person is asked -----------------------------------------------------------
def test_you_is_lower_case_in_the_lords_question():
    assert G.lord_asks("Daniel, what do You want me to do?", "Daniel, ce vrei să-ți fac?") == \
        "Daniel, what do you want me to do?"
    assert G.lord_asks("What do You want me to do for You? the Lord says.", "Ce vrei să-ți fac, îi spune Domnul") == \
        "What do you want me to do for you? the Lord says."
    assert G.lord_asks("What do You want, Lord?", "Ce vrei, Doamne?") == "What do You want, Lord?"


# --- idea 13: EN→RO after NLLB ---------------------------------------------------------------------------
@pytest.mark.parametrize("en,ro,want", [
    ("blessings from God that we should never take for granted.",
     "binecuvântări pe care nu trebuie să le luăm niciodată de bună.",
     "binecuvântări pe care nu trebuie să le considerăm niciodată de la sine înțeles."),
    ("he is now taking it for granted?", "acum o ia de bun?", "acum o consideră de la sine înțeles?"),
    ("may we never take for granted the fact", "să nu luăm niciodată drept cert faptul", "să nu considerăm niciodată de la sine înțeles faptul"),
    ("of unanswered prayers.", "de rugăciuni neînsărcinate.", "de rugăciuni fără răspuns."),
    ("when our health begins to fail us?", "când sănătatea începe să ne afecteze?", "când sănătatea începe să ne lase?"),
])
def test_en_ro_rows(en, ro, want):
    assert T.en_ro_glossary(en, ro) == want


def test_en_ro_rows_need_the_english():
    assert T.en_ro_glossary("We took the bread.", "Am luat pâinea de bună.") == "Am luat pâinea de bună."
