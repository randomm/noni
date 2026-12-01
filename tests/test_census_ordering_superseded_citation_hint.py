"""The ``ordering-malformed`` hint names the one-command repair for a superseded citation.

An order entry whose cited record the chain moved past earns an ``ordering-malformed
FAIL`` (exit 15) saying the record is superseded by its successor. The repair exists and
is one command -- ``order.py move ISSUE --decision LIVE_ID`` re-points the entry and
keeps its rank -- but the class hint named no repair at all, only "repair it to the
documented shape". So an operator met a row that said what was wrong and nothing about
what to type, and remove-and-add was the workaround in reach: ``add`` of an issue
already listed is refused, so that repair costs two commits and puts the entry last
instead of where it stood.

The hint is per class, so the same string prints on every row of it (unparseable bytes,
a wrong schema, a duplicate issue, a non-UTC stamp, a superseded citation). The added
clause is therefore conditional: it says what to do *when the cited record was
superseded*, and does not read as the repair for the other causes.

Everything here is read from the product and never retyped: the hint itself is
``census_report.CLASS_FIX["ordering-malformed"]``, the command is checked against the
spelling the order writer's own usage line prints, and the row it sits under is the
census's. A typed copy of the hint would keep passing through the rewording this module
exists to notice.
"""

from __future__ import annotations

import json

from _harness import _commit_file
from order_fixtures import (
    BASELINE_ID,
    NOW,
    ORDER_REL,
    SUPERSEDING_ID,
    _commit_record,
    _entry,
    _record_json,
    _seed,
)
from ordering_fixtures import _human, _repo, _run, rows_without_unasked_closed

# The two tokens the clause must name. The spelling they must match is the order
# writer's own usage line, read there in one test below rather than typed twice here.
_MOVER = "order.py move"
_DECISION_FLAG = "--decision"

# The row's own words. The hint sits under this sentence and must not restate it: the
# row says what is wrong, the fix says what to do.
_ROW_SUPERSEDED = "is superseded by"

# The words the hint carried before this clause, and the condition the new clause is
# required to carry (PM ruling 2). Read as requirements, not as a transcription of the
# hint: a reword that dropped the shape repair while adding the move repair would pass
# a clause-only assertion.
_OLD_WORDS = ("repair noni/direction/order.json", "the noni.order/1 shape",
              "skills/direction/scripts/order.py",
              "which refuses the shapes this class reports")


def _superseded_tree(tmp_path, name: str):
    """A committed tree whose one order entry cites the record the chain moved past.

    The supersede is planted as the two committed bytes-changes a real supersede is
    (the successor supersedes the target, and the target's own status becomes
    superseded), built from the writer suite's own record builders so the record bytes
    are the product's shape and not a fixture paraphrase of them.
    """
    repo = _repo(tmp_path / name)
    _commit_record(repo, SUPERSEDING_ID, "decided", BASELINE_ID)
    _commit_file(repo, f"noni/decisions/{BASELINE_ID}.json",
                 _record_json(BASELINE_ID, "superseded", None))
    _seed(repo, _entry(3, BASELINE_ID))
    return repo


def _malformed_rows(out: str) -> list[dict]:
    findings = [json.loads(line) for line in out.splitlines() if line.strip()]
    findings = [r for r in findings if r.get("kind") == "finding"
                and r["check"] == "ordering-malformed"]
    return rows_without_unasked_closed(findings)


def _malformed_fix_lines(out: str) -> list[str]:
    """The ``fix:`` lines printed under an ``ordering-malformed`` row only.

    The same run owes an ``ordering-closed`` row of its own (no ``--issue-state`` was
    given), so the count of fix lines in a report is not the count of this class's
    rows. Each fix line is read together with the row printed above it, so a hint that
    reached the wrong row cannot satisfy the caller.
    """
    lines = out.splitlines()
    picked = []
    for index, line in enumerate(lines):
        if " fix: " not in line:
            continue
        above = next((lines[i] for i in range(index - 1, -1, -1)
                      if lines[i].startswith("ordering-")), "")
        if above.startswith("ordering-malformed"):
            picked.append(line)
    return picked


def _write_order(repo, body: str) -> None:
    """Commit ``body`` verbatim at the artifact path, not through the canonical writer.

    The census reads the file at the artifact path, so an artifact that is not the
    artifact is planted with the harness's own committed write: the ordering suite's
    seed path would canonicalise the bytes, and the unparseable case has no canonical
    form to be written in. One commit only -- ``_commit_file`` commits what it staged,
    and a second pinned-date commit with nothing left to stage would fail.
    """
    _commit_file(repo, ORDER_REL, body)
    assert NOW == "2026-10-27T12:00:00Z", (
        "the fixture's run date moved; the census's --now is taken from it")


def test_the_superseded_citation_row_exists_before_any_hint_is_read(tmp_path):
    """The precondition, asserted: the run really reports the superseded citation.

    A hint assertion over a tree that produced no such row would pass on whatever row
    the tree happened to hold. So the row is pinned first, by class, code, severity,
    subject and the successor it names.
    """
    from noni import census_report

    repo = _superseded_tree(tmp_path, "row")
    code, rows, out, err = _run(repo)
    assert code == 15, (code, out, err)
    malformed = _malformed_rows(out)
    assert [r["check"] for r in malformed] == ["ordering-malformed"], rows
    row = malformed[0]
    assert row["code"] == census_report.CLASS_CODE["ordering-malformed"] == 15, row
    assert row["severity"] == "fail", row
    assert row["subject"] == "#3", row
    assert _ROW_SUPERSEDED in row["message"], row
    assert SUPERSEDING_ID in row["message"], row
    # The hint is read from the row the operator reads, not only from the table.
    assert row["fix"] == census_report.CLASS_FIX["ordering-malformed"], row


def test_json_fix_of_a_superseded_citation_names_the_mover(tmp_path):
    """``--json``: the row's ``fix`` names ``order.py move`` and ``--decision``.

    The machine branch is what CI steps and adapters print for the operator, so the
    repair has to be reachable from there, not only from a terminal.
    """
    from noni import census_report

    repo = _superseded_tree(tmp_path, "json")
    code, _rows, out, err = _run(repo)
    assert code == 15, (code, out, err)
    row = _malformed_rows(out)[0]
    for token in (_MOVER, _DECISION_FLAG):
        assert token in row["fix"], f"the hint must name {token!r}: {row}"
    assert row["fix"] == census_report.CLASS_FIX["ordering-malformed"], row


def test_human_fix_line_of_a_superseded_citation_names_the_mover(tmp_path):
    """The human branch prints the same remedy for the same row, not a second home.

    Both renderers read the class table through one function, so the two modes cannot
    disagree; the comparison against the printed line is the half that catches a hint
    applied to one branch only.
    """
    from noni import census_report

    repo = _superseded_tree(tmp_path, "human")
    code, human, err = _human(repo)
    assert code == 15, (code, human, err)
    lines = _malformed_fix_lines(human)
    assert len(lines) == 1, f"one malformed row, so one fix line for it: {human}"
    assert lines[0].strip() == f"fix: {census_report.CLASS_FIX['ordering-malformed']}", (
        f"{lines[0]!r}\n{human}")
    for token in (_MOVER, _DECISION_FLAG):
        assert token in lines[0], f"the printed hint must name {token!r}: {lines[0]!r}"

    _code, _rows, out, _err = _run(repo)
    assert _malformed_rows(out)[0]["fix"] in lines[0], (
        f"the two modes gave the same row different remedies: {lines[0]!r} vs "
        f"{_malformed_rows(out)[0]}")


def test_the_clause_is_conditional_and_the_old_words_stay():
    """One conditional sentence added; every word the hint already carried stays.

    The hint is per class, so the same string prints on an unparseable artifact, a
    wrong schema, a duplicate issue or a non-UTC stamp. It must therefore say *when*
    the cited record was superseded rather than tell every reader to move an entry
    (PM ruling 2), and it must stay a short clause rather than grow into a manual.
    """
    from noni import census_report

    hint = census_report.CLASS_FIX["ordering-malformed"]
    for words in _OLD_WORDS:
        assert words in hint, f"the existing hint lost {words!r}: {hint}"
    assert "when" in hint, f"the clause must be conditional: {hint}"
    assert "superseded" in hint, hint
    longest_other = max(len(fix) for name, fix in census_report.CLASS_FIX.items()
                        if name != "ordering-malformed")
    assert len(hint) - longest_other <= 200, (
        f"the clause is {len(hint) - longest_other} chars past the longest other "
        f"class hint: {hint}")
    assert "—" not in hint, f"no em dash in product prose: {hint}"


def test_the_hint_spells_the_command_the_writer_prints():
    """The command the hint names is spelled the way ``order.py`` spells it.

    A reader who copies the command out of the census row runs something the tool
    accepts, so the comparison is against the writer's own usage line -- read from the
    module, not transcribed here.
    """
    from noni import census_report, order

    hint = census_report.CLASS_FIX["ordering-malformed"]
    usage = [line.strip() for line in (order.__doc__ or "").splitlines()
             if line.strip().startswith("order.py --repo REPO move")]
    assert usage, "the writer's usage line for move is gone from order.py"
    for fragment in ("move ISSUE", "--decision "):
        assert fragment in usage[0], f"{fragment!r} is not how order.py spells it: {usage[0]}"
        assert fragment in hint, f"the hint does not carry {fragment!r}: {hint}"
    assert _MOVER in hint, hint


def test_the_hint_is_not_a_home_for_a_host_path_across_the_run(tmp_path):
    """No machine-local path reaches either branch of a superseded-citation run.

    The census never prints a path the operator did not type, and a hint that named a
    config file or a fixture directory is the shape most likely to leak one.
    """
    repo = _superseded_tree(tmp_path, "paths")
    _code, human, _err = _human(repo)
    _code2, _rows, out, _err2 = _run(repo)
    for text in (human, out):
        assert str(repo) not in text, f"a host path reached the report: {text!r}"
        assert "home/" not in text, f"a home path reached the report: {text!r}"


def test_the_clause_quotes_no_note_and_no_row_sentence():
    """The clause borrows nothing from the note or the row it sits under.

    A hint that spoke the row's own sentence (or the not-evaluated note) would give a
    watched sentence a second, unwatched home. The census already prints no path the
    operator did not type, so the clause must add none either. The note half is
    already refused for every class by
    ``test_no_fix_hint_repeats_the_not_evaluated_note`` in
    ``tests/test_census_ordering_json_note.py``; this holds the new clause to the same
    rule for the row's wording, the note's paraphrase and the temp root no hint may
    name.
    """
    import tempfile

    from noni import census_report
    from noni.census_render import ORDERING_CLOSED_NOT_EVALUATED

    hint = census_report.CLASS_FIX["ordering-malformed"]
    assert _ROW_SUPERSEDED not in hint, f"the hint restates the row: {hint}"
    assert "order no longer stands" not in hint, f"the hint restates the row: {hint}"
    assert ORDERING_CLOSED_NOT_EVALUATED not in hint, hint
    assert "was not evaluated" not in hint, hint
    assert tempfile.gettempdir() not in hint, hint


def test_the_clause_reaches_only_the_class_it_belong_to():
    """Every other class keeps its hint, and the table still has one owner.

    The change is one tuple element of one class. A rewrite that restructured the
    table, moved the hint to a per-row constant or reworded a neighbour would still
    satisfy the assertions above, so the neighbours are compared against the table
    itself rather than against copies.
    """
    from noni import census_report

    assert census_report.CHECKS["ordering-malformed"][0] == 15
    assert census_report.CHECKS["ordering-malformed"][1] == "fail"
    assert (census_report.CHECKS["ordering-malformed"][2]
            is census_report.CLASS_FIX["ordering-malformed"])
    assert len(census_report.CHECKS["ordering-malformed"]) == 3
    for name, entry in census_report.CHECKS.items():
        assert len(entry) == 3 and entry[2], f"{name}: the class row's shape moved"
    # The neighbours the new clause could most easily have leaked into.
    assert _MOVER not in census_report.CLASS_FIX["ordering-stale"], (
        "the stale class's hint gained the mover: it is not its repair")
    assert _MOVER not in census_report.CLASS_FIX["ordering-closed"], (
        "the closed class's hint gained the mover: a closed issue is removed, not moved")


def test_a_clean_order_still_prints_no_fix_line(tmp_path):
    """The control: a healthy citation still censes clean, with no row and no fix line.

    The new clause must not turn the class's hint into a standing advertisement for
    ``move``: a tree whose entry cites the live record owes no malformed row at all,
    while the same tree with a superseded citation owes exactly one.
    """
    repo = _repo(tmp_path / "clean")
    _seed(repo, _entry(3, BASELINE_ID))
    code, rows, out, err = _run(repo)
    assert code == 0, (code, out, err)
    assert _malformed_rows(out) == [], rows
    _code, human, _err = _human(repo)
    assert _malformed_fix_lines(human) == [], human

    superseded = _superseded_tree(tmp_path, "clean-then-superseded")
    _code2, rows2, out2, err2 = _run(superseded)
    assert len(_malformed_rows(out2)) == 1, (rows2, out2, err2)


def test_the_clause_reaches_both_render_branches_of_one_run(tmp_path):
    """One class table, two printers: the clause is in the bytes of both modes.

    ``--json`` is the branch CI steps parse and the human branch is the one an
    operator reads in a terminal. The hint has one owner, so a clause that reached
    only one of the two would be the same defect the two renderers had before the
    shared ``_row_fix`` reader, and this run catches it in one tree.
    """
    from noni import census_report

    repo = _superseded_tree(tmp_path, "both-branches")
    _code, _rows, out, _err = _run(repo)
    human_code, human, _err = _human(repo)
    printed = _malformed_fix_lines(human)
    machine = _malformed_rows(out)
    assert human_code == 15, human
    assert len(printed) == len(machine) == 1, (printed, machine)
    hint = census_report.CLASS_FIX["ordering-malformed"]
    assert _MOVER in hint and _DECISION_FLAG in hint, hint
    assert printed[0].strip() == f"fix: {hint}", printed[0]
    assert json.loads([line for line in out.splitlines()
                       if '"ordering-malformed"' in line][0])["fix"] == hint


def test_the_other_malformed_causes_still_print_the_one_class_hint(tmp_path):
    """A row of another cause prints the same hint, unchanged, and stays its own row.

    The clause is conditional in wording only, never selected per row: there is no
    second constant and no renderer branch (PM ruling 4). So an unparseable artifact
    and a duplicate issue each still get the class hint byte for byte.
    """
    from noni import census_report

    hint = census_report.CLASS_FIX["ordering-malformed"]
    duplicate = {"schema": "noni.order/1", "entries": [
        _entry(3, BASELINE_ID), _entry(3, BASELINE_ID)]}
    for name, body in (("unparseable", "{not json"),
                       ("duplicate-issue", json.dumps(duplicate))):
        repo = _repo(tmp_path / name)
        _write_order(repo, body)
        code, rows, out, err = _run(repo)
        assert code == 15, f"{name}: exit {code} rows={rows} err={err}"
        malformed = _malformed_rows(out)
        assert malformed, f"{name}: {rows}"
        for row in malformed:
            assert row["fix"] == hint, f"{name}: {row}"


def test_a_faulted_ledger_read_still_prints_the_one_class_hint(tmp_path):
    """The hint is chosen by the class, never matched off the row's own words.

    A malformed row whose cause is not a superseded citation at all -- here, a ledger
    the census could not list -- still prints the same class hint, which is the shape a
    per-row hint selection would have broken.
    """
    from noni import census_report

    repo = _repo(tmp_path / "faulted")
    _seed(repo, _entry(3, BASELINE_ID))
    ledger = repo / "noni" / "decisions"
    ledger.chmod(0o000)
    try:
        code, rows, out, err = _run(repo)
        if code == 0:
            # The reading user (root) can read a 000-mode directory, so the condition
            # cannot be produced here and the row below does not exist to assert on.
            return
    finally:
        ledger.chmod(0o755)
    assert code == 15, (code, out, err)
    malformed = _malformed_rows(out)
    assert malformed, rows
    for row in malformed:
        assert row["fix"] == census_report.CLASS_FIX["ordering-malformed"], row
