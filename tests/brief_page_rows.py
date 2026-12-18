"""The brief suite's row builders: the two lines of foreign text the page composes itself.

A helper module (never named ``test_*``, so pytest never collects it as a suite of its own),
beside ``brief_fixtures.py``. The page builds two of its lines out of more than one field of an
artifact: an order row joins a position, an issue, a decision id and the entry's ``why``, and a
decision row joins an id, a statement or a ``text: answer`` segment per question, and the
record's ``why``. The bound each row is asked to respect is :data:`noni.brief_page.TEXT_LIMIT`
and the composition rule is that row's own, so the longest row the builders can be handed is
driven at the builder rather than through a launched run: the artifacts bound both rationale
fields below that number, so no run of the tool reaches the shape that would clip.

The tests that assert what a screen prints go through :func:`tests.brief_fixtures.run_brief` and
read the printed page. This module is for the one question a launched run cannot ask: what the
builder does with a row whose parts are already at their bounds.
"""

from __future__ import annotations

from noni import brief_page

_UNSET = object()


def order_row(position: int, *, issue: int | None, decision: str | None,
              why: str | None = None) -> str | None:
    """One ``top 10`` row, built through the page's own row builder.

    The three parts an entry contributes are named as arguments rather than as an entry
    document: the caller is asking about the composition, and a caller that had to build a
    well-formed artifact to reach the builder would be testing the artifact's schema as well.
    """
    return brief_page.order_row(position, issue=issue, decision=decision,
                                why=why)


def decision_row(*, record_id: str, statement: str | None = None,
                 why: str | None = None, question: str | None = None,
                 answer: object = _UNSET) -> str | None:
    """One ``recent decisions`` row, built directly.

    With ``statement`` (or neither of the text fields) the record is the single-option shape the
    block prints as ``{id}: {statement}`` plus the reason, the statement being the question's
    answer. With ``question`` or ``answer`` it is a plain single-question record: two options,
    no marker, and the two fields sized apart, which is the shape whose row the page keeps the
    answer of. Driven at the builder because the ledger's own field bounds keep a writer from
    committing fields long enough to reach the row's bound.
    """
    if question is not None or answer is not _UNSET:
        text = answer if isinstance(answer, str) else ""
        questions = [{"id": "q1", "text": question or "",
                      "options": ["yes", "no"],
                      "answer": text if answer is not _UNSET else None}]
    else:
        text = statement if statement is not None else ""
        questions = [{"id": "q1", "text": text, "options": [text], "answer": text}]
    record = {"id": record_id, "status": "decided", "questions": questions,
              **({"why": why} if why is not None else {})}
    if question is None and answer is _UNSET:
        record["single_option"] = True
    return brief_page._decision_row(record)
