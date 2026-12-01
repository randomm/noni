"""The collision refusal's advice for the states of the path that is already there.

A name a committed record holds asks for another slug; a name this writer's own
``--no-commit`` draft squats on asks to be committed or deleted, and nothing else earns
that second sentence. The draft is the state ``test_decide_state_root.py`` never reaches
-- it plants committed records only -- so its half of the refusal is here, and the
committed half and the probe's other refusals sit in that suite (issue #249).

Neither sentence is ever typed here: each case compares a whole line against the
constant ``noni._decide_flags`` printed.
"""

import os
import stat

from decide_collision_fixtures import (
    assert_left_the_draft,
    assert_probe_asks_git_one_read_only_question,
    fix_lines,
    headline_of,
    headlines,
    in_process_run,
    plant_committed,
    plant_draft,
    plant_fifo_at_the_record_path,
    plant_untracked_regular,
)
from decide_fixtures import ANSWERED, NEW_ID, _decide, _porcelain, _record_path

from noni import _decide_flags


def test_an_uncommitted_draft_under_the_id_refuses_with_the_draft_hint(tmp_path):
    """A run refused by a leftover --no-commit draft is told to commit it or delete it.

    The pilot's state: ``decide --slug scheduler --no-commit`` wrote the record and
    stopped (exit 0, with its own line saying to commit the path), and the next run of
    the same id refused at exit 4 with the advice for a name another record held --
    "choose a slug nobody has taken" -- which cannot fix this: the file in the way is
    this writer's own draft, not somebody else's slug. The draft is the product's own
    write, and it stays untracked through the refusal.
    """
    repo, record_rel = plant_draft(tmp_path)
    proc = _decide(repo, *ANSWERED)
    assert proc.returncode == 4, proc.stderr
    assert "already exists" in proc.stderr, proc.stderr
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_DRAFT_HINT], proc.stderr
    # Nothing written, staged or removed: the draft is where the draft-first run left it
    # and still reads as the open record that run wrote.
    assert_left_the_draft(repo, record_rel)


def test_the_draft_collision_refusal_prints_exactly_two_lines(tmp_path):
    """The draft branch adds no line of its own: one headline, one fix, both unchanged.

    The headline is the committed case's headline, byte for byte, and the fix line is
    the draft constant alone -- a refusal that printed the slug advice beside it, or
    said the same thing twice, would still have contained the sentence an ``in`` check
    accepts.
    """
    repo, _record_rel = plant_draft(tmp_path)
    proc = _decide(repo, *ANSWERED)
    assert proc.returncode == 4, proc.stderr
    assert headlines(proc.stderr) == [headline_of(str(_record_path(repo, NEW_ID)))], \
        proc.stderr
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_DRAFT_HINT], proc.stderr


def test_the_draft_sentence_needs_both_probes_to_answer_the_way_they_said(tmp_path):
    """The draft sentence is printed only where git and the filesystem both said so.

    The sentence is bought with two answers -- ``ls-files`` saying "not tracked" and
    ``lstat`` saying "regular file" -- and this denies each one on its own, for real.

    The git arm hangs ``ls-files`` on the draft the writer would otherwise have read: the
    filesystem says regular, git says nothing, and a probe that read a dead probe as "not
    tracked" would send the operator to commit or delete a file git may still hold.

    The filesystem arm plants a named pipe on the record's path. A pipe is untracked
    exactly as a draft is -- one ``ls-files`` answers 1 for both -- and it is the state
    the pre-fix probe confused for a draft: it took no ``lstat``, so the operator of a
    stray pipe was told to commit it. The kind question answers honestly here ("is not a
    regular file"), and it is that answer which keeps the slug advice.

    The git arm runs in-process because a launched child cannot see a patch of this
    process; the filesystem arm is a plain launched run. Each asserts the tree it refused.
    """
    # The git arm: the honest pair earns the sentence, and a probe that answered nothing
    # does not. Both runs are in-process because a launched child cannot see a patch of
    # this process.
    repo, rel = plant_untracked_regular(tmp_path, subdir="probe-honest")
    proc = in_process_run(repo, *ANSWERED)
    assert proc.returncode == 4, proc.stderr
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_DRAFT_HINT], proc.stderr
    assert _porcelain(repo, rel) == f"?? {rel}", f"{_porcelain(repo, rel)}"

    repo, rel = plant_untracked_regular(tmp_path, subdir="ls-files-hung")
    proc = in_process_run(repo, *ANSWERED, failures={"ls-files": (124, "timed out")})
    assert proc.returncode == 4, proc.stderr
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_HINT], proc.stderr
    assert _porcelain(repo, rel) == f"?? {rel}", f"{_porcelain(repo, rel)}"

    # The filesystem arm: untracked, and no regular file. A plain launched run -- the
    # pipe is a real file, not a patch. The staged deletion is the fixture's own (the
    # index has to be told the path is untracked before a pipe can sit on it), so this
    # asserts the refusal staged nothing of its own beside it.
    repo, rel = plant_committed(tmp_path, subdir="not-a-regular-file")
    pipe = plant_fifo_at_the_record_path(repo, rel)
    proc = _decide(repo, *ANSWERED)
    assert proc.returncode == 4, proc.stderr
    assert fix_lines(proc.stderr) == [_decide_flags._TAKEN_HINT], proc.stderr
    assert stat.S_ISFIFO(os.lstat(pipe).st_mode), "the refused pipe must still be a pipe"
    assert _porcelain(repo, "noni/decisions") == f"D  {rel}", f"{_porcelain(repo)}"


def test_the_collision_probe_asks_git_one_read_only_question():
    """The tracked half of the probe touches nothing: read off the probe's own source.

    A refusal that repaired the tree would be the ticket's out-of-scope, and no single
    run's exit code shows a write that never happened on the branch under test. See
    :func:`assert_probe_asks_git_one_read_only_question` for the check.
    """
    assert_probe_asks_git_one_read_only_question()
