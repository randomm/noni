"""The brief suite: the answer's floor in a single-question decision row.

Split from ``test_brief_decisions.py`` for the 500-line source cap. The rows here are the
ones a long question or a long reason used to take the answer off the screen: the question
text yields first, the reason yields only as far as the answer's floor needs, and the answer
is clipped last and only when it still cannot fit.

The planters and page readers are the suite's shared ones. The builder cases go through
``brief_page_rows`` because the ledger's own field bounds keep a writer from committing the
fields that reach the row's bound.
"""


from __future__ import annotations

from pathlib import Path

import brief_page_rows
from brief_fixtures import (
    NOW,
    RECORD_ID,
    ledger_dir,
    plant_brief_tree,
    record_document,
    run_brief,
    write_record,
)
from brief_support import dropped_of, rows

from noni import brief as brief_module
from noni import brief_page

# --- the answer's floor in a single-question row ---------------------------


def _plant_single(root: Path, record_id: str, question: str,
                  answer: str | None, why: str) -> str:
    """Plant one plain single-question record and hand back its printed row."""
    ledger_dir(root).joinpath(f"{RECORD_ID}.json").unlink()
    write_record(root, record_document(record_id, f"{record_id[:10]}T00:00:00Z",
                                       question=question, answer=answer, why=why))
    return rows(run_brief(root, "--now", NOW)[1],
                brief_module.RECENT_DECISIONS_HEADER)[0]


def _clip(text: str, room: int) -> str:
    """The row's clip of ``text`` into ``room`` characters, as the page states the rule.

    Written out here rather than called from the product: a test that asked the product its own
    clipper would only prove the clipper is pure. The word clip keeps the text whole up to the
    last space that leaves room for the mark; with no such space the character clip answers.
    The head of a row is cut by the page's plain character clip, its id put back whole.
    """
    room = max(room, 3)
    if len(text) <= room:
        return text
    boundary = text.rfind(" ", 0, room - 4)
    if boundary < 3:
        return text[:room - 3] + brief_module.ELLIPSIS
    return text[:boundary] + brief_module.ELLIPSIS


def _answer_clip(text: str, room: int) -> str:
    """The page's character clip of an over-long answer down to its room.

    The row cuts the answer to the room its half has beside the clipped reason: the mark
    costs three of the room, and the rest of the answer prints whole.
    """
    if len(text) <= room:
        return text
    return text[:room - 3] + brief_module.ELLIPSIS


def _floor_row(record_id: str, answer: str, reason: str) -> str:
    """The row the page builds for an answer over its floor, composed the rule states.

    The reason takes the room the floor leaves it; the head the room that clip leaves it,
    its answer cut to the floor at the least -- the mark's own three characters come out
    of the room beside the floor, never off it. The finished line goes through the page's
    own rendering, so whitespace is collapsed and the bound applied.
    """
    clipped_reason = _clip(reason, _reason_room(record_id, brief_page.ANSWER_FLOOR))
    answer_room = (brief_page.TEXT_LIMIT - len(brief_page.REASON_SEPARATOR)
                   - len(record_id) - len(brief_page.RECORD_SEPARATOR)
                   - len(clipped_reason) - 3)
    head = (record_id + brief_page.RECORD_SEPARATOR
            + _answer_clip(answer, max(answer_room,
                                       brief_page.ANSWER_FLOOR + 3)))
    return _page(head + brief_page.REASON_SEPARATOR + clipped_reason)


def _reason_room(record_id: str, floor: int) -> int:
    """The room the row leaves the reason when the answer is over its floor.

    Counted against the floor itself and the row's tail mark, so a reason that fits prints
    whole and a reason that does not is clipped to what the row can carry beside the floor.
    """
    return (brief_page.TEXT_LIMIT - len(brief_page.REASON_SEPARATOR) - 3 - floor
            - len(record_id) - len(brief_page.RECORD_SEPARATOR))


def _page(text: str) -> str:
    """The page's own rendering of a finished row: whitespace collapsed, bounded, marked."""
    collapsed = " ".join(text.split())
    return collapsed if len(collapsed) <= brief_page.TEXT_LIMIT \
        else collapsed[:brief_page.TEXT_LIMIT - 3] + brief_module.ELLIPSIS


def test_brief_a_single_question_row_that_fits_prints_every_field(tmp_path: Path) -> None:
    """A single-question row inside the bound prints exactly as it did before this rule."""
    root = plant_brief_tree(tmp_path)
    row = _plant_single(root, "2026-01-20-fits", "Ship the beta this week?",
                        "Wait a week", "the train is staffed")
    assert row == ("2026-01-20-fits: Ship the beta this week?: Wait a week"
                   " \u2014 the train is staffed")


def test_brief_a_long_answer_keeps_its_floor_and_the_reason_yields(tmp_path: Path) -> None:
    """A 200-character answer over the bound keeps 100 of its characters; the reason pays.

    The row used to read ``id: Ship it?: <124 chars of the answer>... -- <reason's first 36>...``:
    the question rode at full length, the answer showed what the head's clip left, and the
    whole-row bound then cut the reason's tail. Under the floor the question is dropped, the
    answer keeps :data:`ANSWER_FLOOR` characters with the mark at its tail, and the clipped
    reason -- not the answer -- holds the row's end.
    """
    root = plant_brief_tree(tmp_path)
    answer = " ".join("answer%02d" % index for index in range(26))[:200]
    reason = "the operator's reason " + "x" * 118
    row = _plant_single(root, "2026-01-20-floor", "Ship it?", answer, reason)
    # The answer is cut on its own to its floor, the id printed whole beside it, and the
    # reason -- whole when the floor leaves it room, clipped otherwise -- holds the row's end.
    # The reason's room is counted against the floor itself, so a row that needed the reason
    # trimmed leaves its mark at the end and a row that did not print it whole.
    assert row == _floor_row("2026-01-20-floor", answer, reason)
    assert row.count("answer24") == 0
    assert brief_page.RECORD_SEPARATOR + "Ship it?" not in row
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_long_question_yields_first_and_cost_no_mark(tmp_path: Path) -> None:
    """When the question's text is what stands between the row and the reason, it goes.

    The row used to read ``id: <170 chars of question>: Y... -- <reason whole>``: the answer was
    clipped to its first character. Now the question is dropped -- which costs no mark of its
    own -- and the row prints the answer whole in the layout a single-option row uses, with the
    reason kept whole.
    """
    root = plant_brief_tree(tmp_path)
    question = "Q" * 150
    reason = "the operator's reason " + "tail word " * 30
    row = _plant_single(root, "2026-01-20-answer", question, "Yes", reason)
    assert brief_page.RECORD_SEPARATOR + "Yes" + brief_page.REASON_SEPARATOR in row
    assert "Q" * 150 not in row
    reason_text = row[row.index(brief_page.REASON_SEPARATOR)
                      + len(brief_page.REASON_SEPARATOR):]
    assert reason_text.startswith("the operator's reason")
    assert reason_text.endswith(brief_module.ELLIPSIS)
    assert row.count(brief_module.ELLIPSIS) == 1
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_dropped_question_prints_the_open_word_not_an_empty_answer(
        tmp_path: Path) -> None:
    """A null answer whose question yielded for room still prints the tool's word.

    The row reads ``id: (open) -- <reason whole>``: the answer's position is never empty beside
    the reason, and a bare ``id: `` is the shape the page refuses to print.
    """
    root = plant_brief_tree(tmp_path)
    reason = "the operator's reason " + "x" * 100
    row = _plant_single(root, "2026-01-20-open", "Q" * 150, None, reason)
    assert row.startswith("2026-01-20-open: ")
    assert brief_page.RECORD_SEPARATOR + brief_page.OPEN_ANSWER \
        + brief_page.REASON_SEPARATOR in row
    reason_text = row[row.index(brief_page.REASON_SEPARATOR)
                      + len(brief_page.REASON_SEPARATOR):]
    assert reason_text.startswith("the operator's reason")
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_question_of_nothing_still_costs_the_record_its_row(tmp_path: Path) -> None:
    """The room rule never hands :func:`_question_segment` an emptied text.

    A question of spaces is still a question nobody asked, and it costs the whole record its row
    exactly as before: the row drops a *printable* question for room, it does not blank one.
    """
    root = plant_brief_tree(tmp_path)
    ledger_dir(root).joinpath(f"{RECORD_ID}.json").unlink()
    write_record(root, record_document("2026-01-20-blank", "2026-01-20T00:00:00Z",
                                       question=" " * 360, answer="yes",
                                       why="the operator's reason " + "x" * 100))
    out = run_brief(root, "--now", NOW)[1]
    assert rows(out, brief_module.RECENT_DECISIONS_HEADER) == []
    assert dropped_of(out) == 1


def test_brief_a_long_reason_yields_only_as_far_as_the_floor_needs() -> None:
    """The reason pays only the room the answer's floor lacks, and pays it at a word.

    Driven at the builder: a short question, a 150-character answer and the 280-character reason
    cannot share the row. The question is dropped, the answer is cut to its floor, and the
    reason keeps the rest of the row: it ends on a word with the page's mark, and the row stays
    bounded. Under the old rule the reason printed whole and the answer lost 50 of its characters
    to the head's clip.
    """
    answer = "a" * 150
    reason = "word " * 56
    row = brief_page_rows.decision_row(record_id="r1", question="x" * 10,
                                       answer=answer, why=reason)
    assert row is not None
    assert row == _floor_row("r1", answer, reason)
    assert row.count(brief_module.ELLIPSIS) == 2
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_short_answer_under_pressure_starves_the_reason_to_nothing() -> None:
    """A 3-character answer reserves 3 characters, not a floor of 100.

    The floor is ``min(len(answer), ANSWER_FLOOR)``, so ``r2`` with its 150-character question,
    ``Yes`` and a 280-character reason prints ``id: Yes`` plus the reason clipped to the room the
    answer's 3 characters leave -- not a reason starved toward a mark. A floor read as a fixed
    100 would claim 97 characters the answer does not hold and leave the reason a stub.
    """
    row = brief_page_rows.decision_row(record_id="r2", question="Q" * 150,
                                       answer="Yes", why="w " * 140)
    assert row is not None
    head = "r2" + brief_page.RECORD_SEPARATOR + "Yes"
    room = (brief_page.TEXT_LIMIT - len(brief_page.REASON_SEPARATOR) - len(head)
            - len("Yes"))
    assert row == _page(head + brief_page.REASON_SEPARATOR + _clip("w " * 140, room))
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_an_answer_of_one_long_token_prints_bounded_and_marked() -> None:
    """An answer with no space to cut at still prints its floor, bounded and marked.

    The head holds one unbroken token after the id, so its clip falls back to the character
    clip: the row carries 100 of the answer, the mark, and the reason's clipped tail at its end,
    and never passes the bound. The old row printed none of the answer at all.
    """
    answer = "T" * 150
    row = brief_page_rows.decision_row(record_id="r3", question="Q" * 150,
                                       answer=answer, why="w " * 140)
    assert row is not None
    assert row == _floor_row("r3", answer, "w " * 140)
    assert row.count(brief_module.ELLIPSIS) == 2
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_multi_question_row_still_loses_its_head_and_keeps_the_reason() -> None:
    """The floor rule is one question's privilege: a two-question row obeys the old rule.

    Both questions print, the head (both ``text: answer`` segments) is what the bound clips at a
    word with the mark, and the reason stays whole at the row's end -- the byte-for-byte
    behaviour this file has always pinned for a row of more than one question.
    """
    reason = "the operator's reason " + "x" * 100
    row = brief_page._decision_row({
        "id": "m", "status": "decided",
        "questions": [
            {"id": "q1", "text": "Ship the beta?", "options": ["yes", "no"],
             "answer": "yes" + " tail of the first answer" * 12},
            {"id": "q2", "text": "Name it?", "options": ["a", "b"], "answer": None}],
        "why": reason})
    assert row is not None
    assert row.startswith("m: Ship the beta?: yes")
    assert brief_module.ELLIPSIS in row
    assert row.endswith(brief_page.REASON_SEPARATOR + reason)
    assert "Name it?" not in row
    assert len(row) <= brief_page.TEXT_LIMIT


def _visible_answer(row: str, record_id: str, answer: str) -> int:
    """How many characters of ``answer`` the row shows, counted from the row itself.

    The row's head runs from the id's separator to the reason's; what sits there is the
    page's own rendering of the answer, clipped or whole. It is matched back against the
    answer from its front -- the page cuts from the tail -- so the count is the answer's
    prefix the row holds, with the row's clip mark discounted and no clipper retyped.
    """
    start = row.index(brief_page.RECORD_SEPARATOR) + len(brief_page.RECORD_SEPARATOR)
    shown = row[start:row.index(brief_page.REASON_SEPARATOR)]
    limit = len(answer) if len(answer) < len(shown) else len(shown)
    while limit and answer[:limit] != shown[:limit]:
        limit -= 1
    if shown[limit:limit + 3] == brief_module.ELLIPSIS:
        return limit
    return limit


def test_brief_a_fitting_row_with_an_under_floor_answer_prints_the_reason_whole() -> None:
    """A single-question row that fits is the row the old page printed: nothing is clipped.

    The reason's room was counted against the whole head, which already carries the answer, so
    the answer paid twice and a 176-character reason that shared the row with room to spare was
    clipped to 72. The row here is 296 characters with every field whole, so no mark belongs
    on it. Composed from the separators, never from the clipper.
    """
    answer = ("answer word " * 80)[:99]
    reason = ("the reason " * 40)[:176]
    row = brief_page_rows.decision_row(record_id="rec-1", question="Q" * 10,
                                       answer=answer, why=reason)
    assert row is not None
    # The page's own collapse renders the reason's one trailing space away.
    assert row == ("rec-1" + brief_page.RECORD_SEPARATOR + "Q" * 10
                   + ": " + answer + brief_page.REASON_SEPARATOR + reason.rstrip())
    assert brief_module.ELLIPSIS not in row
    assert len(row) == 296
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_fitting_row_with_an_over_floor_answer_keeps_its_question() -> None:
    """A row that fits prints question, answer and reason whole even over the floor.

    A 150-character answer sent the row down the over-floor branch, which rebuilds the head
    from the id and the answer alone: the question was dropped from a row that never needed
    the room. The row is 222 characters, so the page prints it as it did before the rule.
    """
    answer = "a" * 150
    reason = "r" * 50
    row = brief_page_rows.decision_row(record_id="rec-1", question="Q" * 10,
                                       answer=answer, why=reason)
    assert row is not None
    assert ("Q" * 10 + ": " + answer) in row
    assert row == ("rec-1" + brief_page.RECORD_SEPARATOR + "Q" * 10
                   + ": " + answer + brief_page.REASON_SEPARATOR + reason)
    assert len(row) <= brief_page.TEXT_LIMIT


def test_brief_a_row_at_the_bound_prints_whole_and_one_over_it_yields() -> None:
    """The fitting rule decides at the bound itself, and only just past it.

    Composed from the separators: the head is the id, the question and the answer joined as the
    row prints them. At exactly :data:`TEXT_LIMIT` every field prints whole with no mark; one
    character over, the question is what yields and the whole reason keeps the row's tail.
    """
    filler = "f" * 76
    head = ("rec-2" + brief_page.RECORD_SEPARATOR + "Q" * 10
            + ": " + "a" * 101 + filler)
    for reason, whole in (("r" * 101, True), ("r" * 102, False)):
        row = brief_page_rows.decision_row(record_id="rec-2", question="Q" * 10,
                                           answer="a" * 101 + filler,
                                           why=reason)
        assert row is not None
        assert len(row) <= brief_page.TEXT_LIMIT
        if whole:
            assert len(head + brief_page.REASON_SEPARATOR + reason) \
                == brief_page.TEXT_LIMIT
            assert row == head + brief_page.REASON_SEPARATOR + reason
            assert brief_module.ELLIPSIS not in row
        else:
            assert ("Q" * 10) not in row
            assert row.endswith(brief_page.REASON_SEPARATOR + reason)


def test_brief_an_over_floor_answer_shows_its_floor_whenever_the_reason_yields() -> None:
    """The mark's own three characters never come off the answer's floor.

    Where the answer is over :data:`ANSWER_FLOOR` and the reason had to be trimmed for the
    row to hold the floor, the answer shows at least the floor before its clip mark. The
    clip costs three of the room it is cut into, so an answer clipped to ``floor + 3``
    showed 97 -- every corner here (a 101-character answer beside a 200-character reason,
    and a 150-character answer beside a 280-character one, wordy and one-token) showed
    97 of the promised 100. A row that fits its answer whole is not the shape: there
    the answer prints whole with no mark, and the count equals its length.
    """
    for answer_length, reason_length in ((101, 150), (101, 200), (101, 280),
                                         (103, 150), (103, 280), (104, 200),
                                         (150, 150), (150, 200), (150, 280),
                                         (240, 150), (240, 200), (240, 280)):
        for wordy in (True, False):
            answer = (("answer " * (answer_length // 7 + 2))[:answer_length]
                      if wordy else "T" * answer_length)
            reason = (("reason " * (reason_length // 7 + 2))[:reason_length]
                      if wordy else "w" * reason_length)
            row = brief_page_rows.decision_row(record_id="r9", question="Q" * 150,
                                               answer=answer, why=reason)
            assert row is not None
            assert len(row) <= brief_page.TEXT_LIMIT
            head = row[row.index(brief_page.RECORD_SEPARATOR)
                       + len(brief_page.RECORD_SEPARATOR):
                       row.index(brief_page.REASON_SEPARATOR)]
            if head.endswith(brief_module.ELLIPSIS) or len(head) < len(answer):
                assert _visible_answer(row, "r9", answer) >= brief_page.ANSWER_FLOOR, (
                    f"answer {answer_length}, reason {reason_length}, "
                    f"wordy {wordy}: {row}")
