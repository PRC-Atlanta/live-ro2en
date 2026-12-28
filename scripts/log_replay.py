#!/usr/bin/env python3
"""Replay the pieces of a service log through the real pipeline and translators, without audio: what
was heard (`ro`, `multi`, the piece joints, the level) is taken from the log, everything after it (names,
repairs, language, gate, verses, translation, guard) runs again. ~1 s a piece, so a change to the
translation side can be compared with the code before it on a whole service in a few minutes.

  .venv-mt/bin/python scripts/log_replay.py LOG.jsonl [LOG.jsonl ...] -o OUT_DIR
        [--code DIR]            another checkout's code (default: this one)
        [--from/--to HH:MM:SS]  a stretch
        [--near FILE]           only the pieces near these times (one HH:MM:SS a line) and the 3 before each
        [--home DIR]            names & words: DIR/keywords_en.txt, DIR/glossary... (LIVE_USER_DIR)
        [--set live.key=value]
  scripts/log_replay.py diff OUT_A/LOG.jsonl OUT_B/LOG.jsonl

Not covered: the recogniser and its boosts (bench.py run, stt_replay.py) and where pieces are cut. The
pieces of one sentence are rebuilt from the log's `joints`."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import statistics
import sys
import time
import types


def records(path: pathlib.Path) -> list[dict]:
    out = []
    for line in open(path, encoding="utf-8"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("outcome") and d.get("t_start") and (d.get("ro") or d.get("multi")):
            out.append(d)
    return sorted(out, key=lambda d: d["t_start"])


def event(d: dict) -> dict:
    ro = d.get("ro") or ""
    ev = {"id": d["id"], "ro": ro, "multi": d.get("multi") or "", "en": "", "t_start": d["t_start"],
          "t_speech": d.get("t_speech") or d["t_start"], "t_end": d["t_end"],
          "t_emit": d["t_end"] + (d.get("stt_s") or 0), "stt_s": d.get("stt_s") or 0.0,
          "audio_s": d.get("audio_s") or 0.0, "level": d.get("level")}
    if d.get("sentence"):
        key = "multi" if d.get("lang") == "en" and d.get("multi") else "ro"
        ws, pieces, last = (ev[key]).split(), [], 0
        if key == "ro":
            for j in d.get("joints") or []:
                if 0 < j["at"] < len(ws) and j["at"] > last:
                    pieces.append(" ".join(ws[last:j["at"]]))
                    last = j["at"]
        pieces.append(" ".join(ws[last:]))
        ev.update(sentence=d["sentence"], sent_key=key, sent_pieces=pieces, sent_wait_s=0.0)
    return ev


def clock(d: dict) -> str:
    return time.strftime("%H:%M:%S", time.localtime(d["t_start"]))


def pick(recs: list[dict], a) -> list[dict]:
    if a.t_from:
        recs = [r for r in recs if clock(r) >= a.t_from]
    if a.t_to:
        recs = [r for r in recs if clock(r) <= a.t_to]
    if a.near:
        want = [x.split()[0] for x in open(a.near) if x.strip()]
        sec = lambda s: sum(int(x) * m for x, m in zip(s.split(":"), (3600, 60, 1)))   # noqa: E731
        keep = set()
        for i, r in enumerate(recs):
            # the caption's `time` is what a note quotes: some seconds after the speech
            if any(sec(clock(r)) - 6 <= sec(w) <= sec(clock(r)) + 25 for w in want):
                keep.update(range(max(0, i - 3), i + 1))
        recs = [r for i, r in enumerate(recs) if i in keep]
    return recs


def run(a) -> None:
    code = pathlib.Path(a.code).resolve() if a.code else pathlib.Path(__file__).resolve().parents[1]
    if a.home:
        os.environ["LIVE_USER_DIR"] = str(pathlib.Path(a.home).resolve())
    outdir = pathlib.Path(a.out).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    logs = [pathlib.Path(p).resolve() for p in a.logs]
    os.chdir(code)
    sys.path[:0] = [str(code / "src"), str(code / "src" / "live")]
    import yaml
    from live.app import Live
    import translate
    cfg = yaml.safe_load((code / "config.yaml").read_text())
    cfg["propresenter"]["enabled"] = False
    cfg["live"].update(profile="quality", song_detect=False)
    for kv in a.set or []:
        k, _, v = kv.partition("=")
        node = cfg
        *path, last = k.split(".")
        for p in path:
            node = node[p]
        node[last] = json.loads(v)
    trs: dict = {}
    for log in logs:
        live = Live(cfg, types.SimpleNamespace(file=None, settings=str(outdir / "none.yaml"), settings_base=None))
        live._apply_lists()
        live.pp = types.SimpleNamespace(show=lambda t: True, clear=lambda: True, last_error=None)
        live.tr = translate.assemble(live.lc, trs, lambda spec, d: translate.make_translator(spec))
        live.tr.context_clauses = int(live.lc.get("context_clauses", 2))
        live.tr.reset_context()
        m = getattr(live.tr, "trs", {}).get(("ro", "en"), live.tr)
        while getattr(m.verses, "bible", None) is None:
            time.sleep(0.2)
        live.log_path = outdir / log.name
        live.log_path.unlink(missing_ok=True)
        level: dict = {}
        live._level_over = lambda x, y: level.get("now")
        recs = pick(records(log), a)
        t0 = time.time()
        for i, r in enumerate(recs):
            level["now"] = r.get("level")
            live._handle(event(r))
            if i % 100 == 99:
                print(f"{log.name}: {i + 1}/{len(recs)} {time.time() - t0:.0f} s", flush=True)
        print(f"{log.name}: done, {len(recs)} pieces in {time.time() - t0:.0f} s", flush=True)


def diff(pa: str, pb: str) -> None:
    A, B = ({(r["id"], round(r["t_start"], 2)): r for r in records(pathlib.Path(p))} for p in (pa, pb))
    n = 0
    for k in sorted(A.keys() | B.keys(), key=lambda k: k[1]):
        x, y = A.get(k), B.get(k)
        tx, ty = ((r or {}).get("translation") if (r or {}).get("outcome") == "ok" else f"[{(r or {}).get('outcome')}]" for r in (x, y))
        if tx != ty:
            n += 1
            r = y or x
            print(f"{clock(r)} {r.get('source') or r.get('ro') or r.get('multi')}\n    A: {tx}\n    B: {ty}")
            if r.get("guard"):
                print("    B guard:", json.dumps(r["guard"], ensure_ascii=False)[:300])
    q = lambda R, p: statistics.quantiles([r["mt_s"] for r in R.values() if r.get("mt_s")], n=10)[p]   # noqa: E731
    print(f"{n} of {len(A)} differ; translation time median / p90: A {q(A, 4):.2f} / {q(A, 8):.2f} s, "
          f"B {q(B, 4):.2f} / {q(B, 8):.2f} s; guard retries A {sum('guard' in r for r in A.values())}, "
          f"B {sum('guard' in r for r in B.values())}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["diff"]:
        diff(*sys.argv[2:4])
        sys.exit()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("logs", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--code")
    ap.add_argument("--from", dest="t_from")
    ap.add_argument("--to", dest="t_to")
    ap.add_argument("--near")
    ap.add_argument("--home")
    ap.add_argument("--set", action="append")
    run(ap.parse_args())
