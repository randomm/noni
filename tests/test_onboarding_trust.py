"""What the onboarding page owes a reader about the trust in the state tree (issue #255).

The claim the page used to leave unstated: ``noni brief`` copies the operator's own
text out of the state tree into an agent's context, and no page said that whoever
can write that tree therefore steers every session that reads the screen. The brief
sanitises what it prints (control characters out, whitespace collapsed, the field
bounded) and does nothing else to it: no wording on the page can make hostile text
safe, and the published controls for repository-resident instruction files are
out-of-band ones, not prose inside the file. So the page owes an honest limit, not
a mitigation.

The reading layer is ``tests/onboarding_trust_support.py`` -- the section, the
statement's own paragraph, the logical-line count and both cuts -- so the falsifying
half below can hand this module's claims a page built in memory. Each claim is
located word by word, so a rewrap of the page is a passing edit:

- **The state tree is named as trusted operator content**, and the brief as the
  thing that puts its text into the agent's context.
- **What the brief copies is named**: the intent's purpose, the order reasons, and
  the question, answer and why of the newest live decisions.
- **The limit is named, not glossed**: control characters removed and length
  bounded, otherwise as written, and noni cannot tell an agent the text is safe.
- **The advice is named**: keep the writers to the project's owners (a separate
  private state repository being the example), and review changes to the tree the
  way an instruction file is reviewed.
- **It claims no protection it does not provide.** Not that the brief guards
  against hostile writers, not that wording or labels mitigate injection, not that
  signatures are checked, not that anything is enforced.

The statement is prose under the page's existing ``## The page an agent reads
first`` heading, beside the description of what ``noni brief`` injects: the page's
size cap (``tests/test_onboarding.py``, ``ONBOARDING_LINE_LIMIT``) and its refusal
of any fence with an info string stay in force, so this adds no heading, no fence
and no command. ``origin/main``'s copy of the page carries no statement, and every
phrase below was confirmed absent from it; ``test_the_reader_fails_on_a_page_
without_the_statement`` reproduces that state in memory, which is the form of the
same check a run can perform.
"""

from __future__ import annotations

import pytest
from onboarding_trust_support import (
    CLAIMS,
    FORBIDDEN,
    HEADING,
    STATEMENT_LIMIT,
    STATEMENT_MARKER,
    STATEMENT_WIDTH,
    logical_lines,
    page_text,
    statement_flowed,
    statement_lines,
    states,
    without_section,
    without_statement,
)

# --- the statement, part by part ------------------------------------------------

def test_the_page_carries_the_statement_under_the_agent_reads_first_heading(
    page: str | None = None,
) -> None:
    """The statement sits under the heading that introduces the screen it warns about.

    The reader refuses a page with no such heading, and the statement is located as
    the section's last paragraph rather than over the section as a whole, so a page
    that dropped the paragraph cannot pass on the hook prose beside it. ``page`` is
    how the falsifying half below re-runs this claim against a page built in memory.
    """
    assert states(statement_flowed(page if page is not None else page_text()),
                  STATEMENT_MARKER), (
        f"the '{HEADING}' section no longer carries the state-tree trust "
        "statement beside the description of the injected screen")


def test_the_statement_names_every_part_of_the_trust_claim(
    page: str | None = None,
) -> None:
    """Each part of the claim is stated in the statement, not merely hinted at.

    Matched inside the statement rather than over the page, so a mention of "the
    order" under another heading is not this claim, and so the hook prose cannot
    stand in for the trust sentence it sits beside.
    """
    flowed = statement_flowed(page if page is not None else page_text())
    for label, phrases in CLAIMS:
        for phrase in phrases:
            assert states(flowed, phrase), (
                f"the trust statement no longer states {phrase!r}, which is what "
                f"{label} contributes to it")


def test_the_statement_claims_no_protection_the_brief_does_not_provide() -> None:
    """The statement says what the code does and nothing it cannot back.

    The brief removes control characters, collapses whitespace and bounds the
    length; it does not neutralise hostile prose, check a signature, or enforce
    anything. A sentence promising otherwise would be the same family of false
    posture this issue removes from the attribution pages, and a team would read it
    as a control already in place and never put one there.
    """
    flowed = statement_flowed(page_text()).lower()
    named = [phrase for phrase in FORBIDDEN if phrase in flowed]
    assert not named, (
        f"the trust statement claims a protection noni does not provide: {named}")


def test_the_statement_is_short_carries_no_fence_and_no_em_dash(
    page: str | None = None,
) -> None:
    """A trust note is read once, so it stays at its cap and stays prose.

    The no-fence half re-holds this page's own rule (``tests/test_onboarding.py``)
    at the statement's scope; the em dash is the project's prose rule, checked where
    the new prose lives, since no page-wide gate covers it.
    """
    statement = statement_lines(page if page is not None else page_text())
    assert statement, f"the '{HEADING}' section carries no trust statement"
    widest = max(len(line) for line in statement)
    assert widest <= STATEMENT_WIDTH, (
        f"the trust statement runs to {widest} characters on a line; the cap is "
        f"{STATEMENT_WIDTH}")
    joined = "\n".join(statement)
    assert "```" not in joined, (
        "the trust statement opens a fenced block; this page prints no command")
    assert "\u2014" not in joined, "the trust statement carries an em dash"


def test_the_statement_is_a_single_paragraph_within_its_line_cap(
    page: str | None = None,
) -> None:
    """The cap is measured on the statement's own text, one paragraph of it.

    Counting logical lines at :data:`STATEMENT_WIDTH` is what makes the cap mean
    something on a re-wrapping page: the source breaks are the author's, and a note
    could otherwise hold at six of them while carrying twice the prose.
    """
    page = page if page is not None else page_text()
    statement = statement_lines(page)
    assert statement, "the page carries no trust statement to measure"
    logical = logical_lines(page)
    assert len(logical) <= STATEMENT_LIMIT, (
        f"the trust statement is {len(logical)} lines at {STATEMENT_WIDTH} "
        f"characters; the cap is {STATEMENT_LIMIT}")
    assert len(logical) > 1, (
        "the statement reads as one unbroken line, so its reader is not reaching "
        "the sentences the cap is meant to measure")


# --- the reader is proven, so a passing page means what it says ------------------

def test_the_reader_survives_a_rewrap_and_dies_on_a_dropped_fact() -> None:
    """Every phrase reads across wraps, and each dies when its fact is gone.

    Without the second half the reader could be satisfied by a page that kept the
    writers' clause and lost the limit, which is the half a rewrite quietly drops
    because it is the uncomfortable one.
    """
    planted = "\n".join(phrase for _, phrases in CLAIMS for phrase in phrases)
    for label, phrases in CLAIMS:
        for phrase in phrases:
            assert states(planted, phrase), (
                f"the reader cannot see {label} broken onto its own lines: "
                f"{phrase!r}")
            kept = [line for line in planted.split("\n") if line != phrase]
            assert not states("\n".join(kept), phrase), (
                f"{label} still reads as stated with {phrase!r} removed, so the "
                "reader is matching something other than the fact")


# --- the statement must fail on a page that does not carry it --------------------

def test_the_reader_fails_on_a_page_without_the_statement() -> None:
    """The pinning is real: today's page, minus this statement, fails every claim.

    Built two ways, because the two ways a page loses the guidance differ. Cutting
    the whole section out (the shape ``tests/test_onboarding_friction.py`` uses)
    fails the heading-scoped claims. Cutting only the statement's paragraph and
    leaving the hook prose above it is the shape a rewrite takes -- the section
    still names ``noni brief`` and the screen it injects -- and every claim has to
    die there too. Both are run in memory rather than against a second file, so the
    page under test is the one that ships.
    """
    page = page_text()
    for page_without, claims in (
        (without_section(page), (
            test_the_page_carries_the_statement_under_the_agent_reads_first_heading,
            test_the_statement_names_every_part_of_the_trust_claim,
            test_the_statement_is_short_carries_no_fence_and_no_em_dash,
        )),
        (without_statement(page), (
            test_the_page_carries_the_statement_under_the_agent_reads_first_heading,
            test_the_statement_names_every_part_of_the_trust_claim,
            test_the_statement_is_short_carries_no_fence_and_no_em_dash,
            test_the_statement_is_a_single_paragraph_within_its_line_cap,
        )),
    ):
        for claim in claims:
            with pytest.raises(AssertionError):
                claim(page_without)
