"""Shared assertions for the collision refusal's two fix lines (issue #249).

A name a committed record holds asks for another slug; a name this writer's own
``--no-commit`` draft squats on asks to be committed or deleted. Both sentences
belong to the product (``noni._decide_flags``), so no test types either one: this
module imports them and every assertion compares a whole line.

The pieces live in one small module because three suites ask for them -- the
collision suite, the probe-honesty cases, and the hardening round's non-regular
paths -- and a copy in each would be three contracts for two sentences. That is
the shape ``orderstate_hint_support`` already gives the ordering writers.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from _harness import _git, _mkfifo_available, _product_source
from decide_fixtures import (
    ANSWERED,
    NEW_DATE,
    NEW_ID,
    _baseline_repo,
    _commit_tree,
    _git_e2,
    _porcelain,
    _read,
    _record_json,
)
from decide_hardening_fixtures import _decide_in_process, _unanswered_run
from harness_paths import SRC

from noni import _decide_flags, labels

# Neither line is ever typed out by a test: each case compares against the constant
# the writer printed. The headline is read by ``.format`` the way the writer reads
# it, so a changed placeholder or sentence fails here rather than matching nothing.
COLLISION_HEADLINE = _decide_flags._TAKEN_HEADLINE
DECIDE_LABEL = f"{labels.DECIDE}: "
FIX_PREFIX = f"{DECIDE_LABEL}fix: "


def fix_lines(stderr: str) -> list[str]:
    """Every ``decide.py: fix: ...`` line of a refusal, prefix stripped.

    Whole-line, not substring: an ``in`` check on a fragment passes for a refusal
    that printed a sentence twice or printed the other branch's advice beside it.
    """
    return [line[len(FIX_PREFIX):] for line in stderr.splitlines()
            if line.startswith(FIX_PREFIX)]


def headlines(stderr: str) -> list[str]:
    """Every refusal headline of a ``decide`` run (a labelled line that is no fix line)."""
    return [line for line in stderr.splitlines()
            if line.startswith(DECIDE_LABEL) and not line.startswith(FIX_PREFIX)]


def headline_of(record_path: str) -> str:
    """The collision headline the writer prints for ``record_path``, from the product."""
    return f"{DECIDE_LABEL}{COLLISION_HEADLINE.format(path=record_path)}"


def plant_draft(tmp_path, subdir: str = "repo") -> tuple[Path, str]:
    """A baseline repo holding the standard id as an untracked ``--no-commit`` draft.

    The draft is planted by the product itself, through its own draft-first route and
    its own renderer, so the bytes refused are the bytes the writer writes and the
    porcelain line is the one the operator sees: ``?? noni/decisions/<id>.json``.
    """
    repo = _baseline_repo(tmp_path, subdir=subdir)
    record_rel = f"noni/decisions/{NEW_ID}.json"
    draft = _unanswered_run(repo, "--no-commit")
    assert draft.returncode == 0, draft.stderr
    assert _porcelain(repo, record_rel) == f"?? {record_rel}", _porcelain(repo)
    return repo, record_rel


def plant_committed(tmp_path, subdir: str = "repo") -> tuple[Path, str]:
    """A baseline repo holding the standard id as a committed record."""
    repo = _baseline_repo(tmp_path, subdir=subdir)
    rel = f"noni/decisions/{NEW_ID}.json"
    _commit_tree(repo, rel, _record_json(NEW_ID, "decided", "yes", None),
                 f"steering: {NEW_ID}", f"{NEW_DATE}T00:00:00Z")
    return repo, rel


def in_process_run(repo, *args: str, monkeypatch=None, failures=None):
    """One collision run driven inside this process, so a patch made here is visible.

    A launched child cannot see a patch of this process, which is the only way either
    of the probe's two questions can be answered falsely; the flag set is ``_decide``'s
    own, ``failures`` is this run's per-verb git answer, and the exit code, stdout and
    stderr are what a launched run reported.
    """
    return _decide_in_process(repo, *args, monkeypatch=monkeypatch, failures=failures)


def plant_fifo_at_the_record_path(repo: Path, rel: str) -> Path:
    """Put a named pipe on ``repo``/``rel``, the one path the collision is asked about.

    A pipe is the filesystem answering the regular-file half honestly with "is not a
    regular file", and it is untracked exactly as a draft is -- git has no index mode for
    one -- so the pipe and the draft differ on that half alone. That is the pair the
    pre-fix probe confused: it asked one ``ls-files``, which answers 1 for both, and
    printed the draft sentence ("commit it, or delete the file") for a path whose
    ``lstat`` it never took. The pipe goes on the record's own path, not beside it, so
    the refusal is about the state under test rather than a neighbour. The caller gets
    the path back to assert the refusal left a pipe where it found one.
    """
    if not _mkfifo_available():  # pragma: no cover - non-POSIX host only
        pytest.skip("os.mkfifo is POSIX-only, so this host cannot plant a named pipe")
    target = repo / rel
    # Untracked, and untracked the way a draft is: git has no index mode for a pipe, but
    # an ``unlink`` alone leaves the path in the index, where ``ls-files --error-unmatch``
    # still answers 0 and the probe would be refused the draft sentence for the wrong
    # reason. So the index is told first, and only then does the pipe take the path.
    _git(repo, "rm", "--cached", "-q", "--", rel)
    target.unlink(missing_ok=True)
    os.mkfifo(target)
    probe = _git_e2(repo, "ls-files", "--error-unmatch", "--", rel)
    assert probe.returncode == 1, (
        f"git still tracks {rel}, so this is not the untracked state the probe is asked "
        f"about (rc {probe.returncode}: {probe.stderr.strip()})")
    return target


def plant_untracked_regular(tmp_path, subdir: str = "untracked-regular") -> tuple[Path, str]:
    """A baseline repo whose ledger holds a regular record file no git tracks.

    The draft is the product's own ``--no-commit`` write, so ``lstat`` honestly answers
    "regular file" and ``ls-files --error-unmatch`` honestly answers 1 (not tracked):
    the two honest answers the draft sentence is bought with. The baseline record stays
    committed beside it, so the ledger still censuses and the refusal answers for a real
    tree.
    """
    return plant_draft(tmp_path, subdir=subdir)


def collision_probe_run(repo, broken: tuple[int, str],
                        monkeypatch) -> list[tuple[str, ...]]:
    """One in-process collision run whose ``ls-files`` answers ``broken``; the calls it made.

    The spy answers only the repo of the run in flight, so the harness's own fixture
    calls stay real, and the recorded call list is what lets the caller prove the
    collision probe was actually asked rather than skipped.
    """
    asked: list[tuple[str, ...]] = []

    def _record_call(_verb: str, args: tuple[str, ...]) -> None:
        asked.append(args)

    proc = _decide_in_process(repo, *ANSWERED, monkeypatch=monkeypatch,
                              failures={"ls-files": broken}, call_observer=_record_call)
    assert proc.returncode == 4, f"{broken}: {proc.stderr}"
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_HINT], f"{broken}: {proc.stderr}"
    assert _porcelain(repo, f"noni/decisions/{NEW_ID}.json") == ""
    return asked


def assert_probe_asks_git_one_read_only_question() -> None:
    """The tracked half of the probe asks git one read-only thing and touches nothing.

    A refusal that repaired the tree -- staged, committed or deleted the leftover --
    would turn the refusal into this ticket's own out-of-scope, so the rule is read off
    the probe's source rather than inferred from one run's exit code: a second git verb
    or a write there fails here instead of quietly becoming the writer's business.
    """
    source = _product_source(SRC / "noni" / "gitwrite.py").read_text(encoding="utf-8")
    body = source.split("def untracked_draft", 1)[1].split("\ndef ", 1)[0]
    assert '"ls-files", "--error-unmatch"' in body, body
    for verb in ('"add"', '"commit"', '"rm"', '"reset"', '"mv"', '"write-tree"'):
        assert verb not in body, f"the collision probe runs a git {verb[1:-1]}: {body}"
    assert "unlink" not in body and "mkdir" not in body, body


def assert_left_the_draft(repo, record_rel: str) -> None:
    """The refusal wrote, staged, committed and deleted nothing of the draft.

    A refusal that repaired the tree would be the ticket's own out-of-scope, so every
    draft case ends with this: the draft sits where the draft-first run left it, still
    untracked, still the open record that run wrote, and it is the only path beside the
    baseline in the ledger.
    """
    assert _porcelain(repo, record_rel) == f"?? {record_rel}", _porcelain(repo)
    assert _porcelain(repo, "noni/decisions") == f"?? {record_rel}", _porcelain(repo)
    assert _read(repo, NEW_ID)["status"] == "open"
