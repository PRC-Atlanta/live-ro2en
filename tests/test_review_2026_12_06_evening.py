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
