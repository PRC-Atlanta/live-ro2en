"""Lessons of the Sunday 2026-12-06 evening service (docs/translation_ideas.md: the bullets dated
"2026-12-06 evening"). The lines are the ones seen live."""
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
from live import en_ro as E                              # noqa: E402
from live import pipeline as P                           # noqa: E402
from live import sentences as SN                         # noqa: E402
from live import translate as T                          # noqa: E402
from live.app import Live                                # noqa: E402


class PP:
    last_error = None

    def show(self, text):
        return True

    def clear(self):
        return True


def _live(tmp_path, mode="en-ro", **lc):
    cfg = yaml.safe_load(open(ROOT / "config.yaml"))
    cfg["live"].update(caption_pages=False, caption_flow=False)
    live = Live(cfg, types.SimpleNamespace(file=None))
    live.log_path = tmp_path / "log.jsonl"
    live.calls = []
    live.tr = types.SimpleNamespace(translate=lambda t, *a, **k: live.calls.append(t) or f"X: {t}")
    live.pp = PP()
    live.lang.set_mode(mode)
    live.lc.update(translate_sentences=True, **lc)
    return live


def _p(i, t0, t1, multi="", ro=""):
    return {"id": i, "ro": ro, "multi": multi, "en": "", "t_start": t0, "t_end": t1, "t_emit": t1 + 0.1,
            "stt_s": 0.1, "audio_s": t1 - t0}


def _log(live):
    return [r for r in map(json.loads, open(live.log_path)) if r.get("outcome")]


# --- idea 12: clean English dropped as "not English" --------------------------------------------------
@pytest.mark.parametrize("line", [
    "advertised our businesses, maybe through a business card, maybe through",
    "It finds a way to fill that need and then it pushes it to consumers.",
    "We utilize our own methods, we utilize our own forms of excelling ourselves",
    "We see that the Lord grants certain gifts and abilities and talents to people through his spirit.",
    "And he built the tabder the tabernacle and it's all of its furnishings.",
    "These are all people, these are all circumstances, these are all skills.",
    "David spends so many of his Psalms and says, Lord, why? Why are they behaving like this?"])
def test_clean_english_is_captioned(line):
    assert P.non_english(line) < P.en_foreign_max(line)


@pytest.mark.parametrize("line,n", [("She shall kut the children.", 1), ("Get one coborila up cu tre de woman.", 3)])
def test_romanian_heard_as_english_still_counts(line, n):
    assert P.non_english(line) >= n


def test_english_inflections():
    lex = P.gate.lexicon()
    for w in ("finds", "pushes", "abilities", "excelling", "behaving", "advertised"):
        assert P.english_word(w, lex), w
    for w in ("kut", "coborila", "tre", "cu", "pentru"):
        assert not P.english_word(w, lex), w


# --- idea 32: English cut in mid-sentence -----------------------------------------------------------------
def test_a_blank_piece_does_not_cut_the_open_english_sentence(tmp_path):
    live, t = _live(tmp_path), time.time() - 20
    live._on_clause(_p(1, t, t + 1, "He doesn't transform"))
    live._on_clause(_p(2, t + 1, t + 1.4))
    assert live._work.empty() and live._sent_evs()
    live._on_clause(_p(3, t + 1.5, t + 4, "the outside. He doesn't push the physical."))
    live._flush()
    live._drain()
    assert "He doesn't transform the outside." in " ".join(live.calls)
    assert [r["outcome"] for r in _log(live)].count("empty_stt") == 1


def test_a_long_blank_closes_the_sentence(tmp_path):
    live, t = _live(tmp_path), time.time() - 20
    live._on_clause(_p(1, t, t + 3, "for us to have outside of this church as well."))
    live._on_clause(_p(2, t + 3.2, t + 6.8))
    live._drain()
    assert live.calls == ["for us to have outside of this church as well."]


def test_the_silence_after_a_blank_piece_still_closes_the_sentence(tmp_path):
    live, t = _live(tmp_path), time.time() - 20
    live._on_clause(_p(1, t, t + 3, "This is the Spirit of God."))
    live._on_clause(_p(2, t + 3, t + 3.6))
    live._on_quiet({"t": t + 4.7, "since": t + 3.6})
    live._drain()
    assert live.calls == ["This is the Spirit of God."]


def test_romanian_with_no_english_transcript_still_goes_on_its_own(tmp_path):
    live, t = _live(tmp_path), time.time() - 20
    live._on_clause(_p(1, t, t + 3, "And we shake hands and we smile"))
    live._on_clause(_p(2, t + 3.1, t + 5, ro="și înăuntrul nostru nu suportăm persoana"))
    live._drain()
    assert live.calls[0] == "And we shake hands and we smile"


@pytest.mark.parametrize("head,held", [
    ("We see that he had a", True), ("every single one of us has", True), ("Eve is presented with a false", True),
    ("He doesn't transform", True), ("He carries his", True), ("that the Lord", False),
    ("the outside.", False), ("he put that past behind him", False)])
def test_an_english_sentence_is_not_capped_after_a_word_the_next_completes(head, held):
    assert SN.held_word_en(head.split()) is held


def test_romanian_are_and_am_are_not_english_words():
    assert not SN.held_word("ce bine că el are".split())


def test_and_after_a_full_stop_is_a_sentence_of_its_own():
    assert T.split_sentences("and may he go before us. and be the best form of advertising.") == [
        "and may he go before us.", "and be the best form of advertising."]
    assert T.split_sentences("Mr. and Mrs. Smith came to us.") == ["Mr. and Mrs. Smith came to us."]


# --- idea 41: Bible people in Romanian spelling -----------------------------------------------------------
@pytest.mark.parametrize("en,want", [
    ("Paul, just the same.", "Pavel, just the same."),
    ("just like John the Baptist, Elizabeth.", "just like John the Baptist, Elisabeta."),
    ("Zacharias.", "Zaharia."),
    ("He does it with Ruth that she loses her husband.", "He does it with Rut that she loses her husband."),
    ("during the Pentecost. Stefan as well.", "during the Pentecost. Ștefan as well."),
    ("that the first thing that he does in Joseph", "that the first thing that he does in Iosif"),
    ("Shadrach, Masak and Ebenego refused to bow down.", "Șadrac, Meșac and Abed-Nego refused to bow down."),
    ("says that he filled Bazalel", "says that he filled Bețaleel")])
def test_bible_people_in_romanian(en, want):
    assert E.bible_names(en) == want


def test_a_rare_name_cut_short_after_it_was_said():
    assert E.bible_names("Bazal with a spirit", prev="he filled Bazalel") == "Bețaleel with a spirit"


@pytest.mark.parametrize("en,names", [
    ("Brother Paul is here tonight.", ()), ("My wife Elizabeth is here.", ()), ("Our guest Paul Costea will sing.", ()),
    ("Joseph and Ruth lead the choir.", ("Joseph Pop", "Ruth Pop")), ("Josef", ("Josef Bangean",)),
    ("We pray for Abigail, Joshua, Annabelle, and Joseph.", ())])
def test_people_of_the_church_keep_their_names(en, names):
    assert E.bible_names(en, names) == en


# --- idea 13: the Holy Spirit and church words, English to Romanian ----------------------------------------
@pytest.mark.parametrize("src,nllb,want,prev", [
    ("In our lives, the spirit does the same thing.", "În viața noastră, spiritul face același lucru.",
     "În viața noastră, Duhul face același lucru.", "The Holy Spirit."),
    ("The Holy Spirit is the one that keeps you going.", "Spiritul Sfânt este cel care te ține în mișcare.",
     "Duhul Sfânt este Cel care te ține în mișcare.", ""),
    ("And through the Spirit of God, it helped him remain steadfast.",
     "Și prin intermediul spiritului lui Dumnezeu, el a rămas ferm.",
     "Și prin intermediul Duhului lui Dumnezeu, el a rămas ferm.", ""),
    ("It's the one that gave him strength.", "Este cea care i-a dat putere.", "Este Cel care i-a dat putere.",
     "the advocate that we have carried him. The Spirit of God"),
    ("with a spirit of wisdom", "cu un spirit de înțelepciune", "cu un spirit de înțelepciune", "The Holy Spirit."),
    ("The spirit of fear is not from God.", "Spiritul fricii nu este de la Dumnezeu.",
     "Spiritul fricii nu este de la Dumnezeu.", "The Holy Spirit."),
    ("He had an evil spirit.", "Avea un spirit rău.", "Avea un spirit rău.", "The Holy Spirit."),
    ("to utilize this advocate, this counselor", "să folosească acest avocat, acest consilier",
     "să folosească acest Mijlocitor, acest Sfătuitor", "The Holy Spirit."),
    ("He called an advocate.", "A chemat un avocat.", "A chemat un avocat.", ""),
    ("that's where your character has to show the most", "acolo trebuie să se arate personajul tău",
     "acolo trebuie să se arate caracterul tău", ""),
    ("Joseph is the very first character in scripture", "Iosif este primul personaj din Scriptură",
     "Iosif este primul personaj din Scriptură", ""),
    ("We worship him here", "Îl venerăm aici", "Ne închinăm Lui aici", ""),
    ("when he denied Jesus.", "când l-a negat pe Isus.", "când s-a lepădat de Isus.", ""),
    ("raise up these people to be set apart.", "ridică acești oameni să fie separați.",
     "ridică acești oameni să fie puși deoparte.", ""),
    ("we should ask the Lord outside of these doors", "ar trebui să-l întrebăm pe Domnul în afara acestor uși",
     "ar trebui să-I cerem Domnului în afara acestor uși", ""),
    ("Let us ask the Lord why.", "Să-l întrebăm pe Domnul de ce.", "Să-l întrebăm pe Domnul de ce.", ""),
    ("during the Pentecost.", "în timpul Rusaliei.", "în timpul Cincizecimii.", ""),
    # small calques
    ("Would you and I give up?", "Am renunța noi doi?", "Am renunța noi?", ""),
    ("The two of us went.", "Noi doi am mers.", "Noi doi am mers.", ""),
    ("I leave it up to you.", "Te las pe tine.", "Las totul în mâna Ta.", "and he says, Lord, you take it"),
    ("that works for us", "care funcționează pentru noi", "care lucrează pentru noi", "the Spirit of God"),
    ("That plan works for us.", "Planul funcționează pentru noi.", "Planul funcționează pentru noi.", ""),
    ("I was at the car wash", "Eram la spălătorie", "Eram la spălătoria auto", ""),
    ("this one flip of the page is silence", "aceasta o singura trecere este si tacere",
     "aceasta o singură trecere este și tăcere", "")])
def test_english_to_romanian_wording(src, nllb, want, prev):
    assert E.after(src, nllb, prev) == want


def test_shed_the_past_is_left_behind():
    assert E.before("the Spirit of God helps us shed life our past.") == "the Spirit of God helps us leave our past behind."
