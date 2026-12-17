"""The reading layer for the onboarding page's state-tree trust statement (issue #255).

``tests/test_onboarding_trust.py`` holds the claims; this module holds the reader,
so the falsifying half can hand the same claim code a page built in memory. No
assertion about the page's own claims lives here beyond the shape of the span the
claims read.

The statement is one paragraph at the foot of the page's ``## The page an agent
reads first`` section. It is read as a paragraph and not as the section because
the section already carried hook prose before this issue: a locator over the whole
section would pass on a page whose trust note had been deleted and whose "``noni
brief`` injects the screen" sentence survived beside the gap.

The line cap is measured on the paragraph's LOGICAL lines -- its text re-wrapped at
:data:`STATEMENT_WIDTH` -- because "at most six lines" is a statement about prose
for a reader, and a page that re-wraps its source could otherwise hold at six
source lines while carrying twice the words.
"""

from __future__ import annotations

import re

from docs_commands import read
from docs_promises import ONBOARDING, section_body
from quickstart_page import flowed_text

# The heading the statement sits under. One constant, because the reader here and
# the claims and cuts both locate the statement by it: a rename on the page fails
# once rather than leaving one reader checking a heading that is gone.
HEADING = "The page an agent reads first"

# The statement's length cap, in logical lines, and the width they are counted at.
# The cap's precedent is the friction section's ``SECTION_LIMIT``
# (``tests/test_onboarding_friction.py``) and the security page's own cap: a note
# read once, on the way to wiring a hook, has to stay short enough to be read. The
# width is a ratchet rather than a style rule: six lines cannot carry the claim at
# the page's ~80-column habit, so the cap forces the width, and the failure names
# the number it was measured against.
STATEMENT_LIMIT = 6
STATEMENT_WIDTH = 100

# The clause that identifies the statement's own paragraph. Held as data rather
# than a literal at each use: the reader, the size check and both cuts all ask the
# same question, "is this the trust statement", and a marker spelled twice can
# disagree with itself.
STATEMENT_MARKER = "state tree is trusted operator content"

# What the statement must carry, each part as the words that state it. The labels
# are the four things the pin was asked to hold -- the writers, the context the
# brief fills, the review advice, and the limit -- with a fifth for what the brief
# copies out of the tree, since that list is what makes the other four mean
# anything.
CLAIMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("trusted content", ("the state tree is trusted operator content",)),
    ("context the brief fills", (
        "puts selected text from it into an agent's context",
        "the intent's purpose",
        "the order reasons",
    )),
    ("what the brief copies", (
        "the newest live decisions' question, answer and why",
    )),
    ("the writers", (
        "whoever can write the state tree can steer the sessions",
        "keep the writers to the project's owners",
        "separate private state repository",
    )),
    ("the review advice", (
        "review changes to the state tree",
        "as you would an instruction file",
    )),
    ("the limit", (
        "control characters are removed",
        "the length bounded",
        "as it was written",
        "noni cannot tell an agent the text is safe",
    )),
)

# What the statement must NOT claim: a mitigation the code does not implement. A
# signature claim is the one this issue exists to remove; the others are the shapes
# a well-meant rewrite takes -- a "protection", a label that would supposedly
# defuse injection, an enforcement the writers do not do.
FORBIDDEN: tuple[str, ...] = (
    "protects against",
    "guards against",
    "prevents prompt injection",
    "mitigates injection",
    "checks signatures",
    "verifies signatures",
    "is enforced",
    "are enforced",
)


def page_text() -> str:
    """The whole page, as one string, with the missing file named as the failure.

    The page's own claims live in ``tests/test_onboarding.py``, which reads it
    through :func:`docs_commands.read`; the same reader is used here so the two
    halves of the page's enforcement cannot read two different things.
    """
    return read(ONBOARDING)


def states(flowed: str, phrase: str) -> bool:
    """Whether one phrase reads as stated, word by word across any wrapping.

    Case-insensitive: what the statement owes is the words a reader reads, and the
    capital at the head of a sentence is the page's styling, not part of the claim.
    The same shape as ``tests/test_onboarding_friction.py``'s reader, for the same
    reason: the page wraps at its own column, and a rewrap is a passing edit.
    """
    return re.compile(r"\s+".join(re.escape(word) for word in phrase.split()),
                      re.IGNORECASE).search(flowed) is not None


def section_content_lines(text: str) -> list[str]:
    """The section's content lines, heading and trailing blank excluded."""
    lines = section_body(text, HEADING).splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    return lines[1:]


def statement_lines(text: str) -> list[str]:
    """The statement's own paragraph: the last prose paragraph of the section.

    A paragraph is a run of non-blank lines, so the blank line above the statement
    is the boundary that separates it from the hook prose it sits beside. Returning
    nothing when that paragraph does not carry the marker is what makes a deleted
    statement a failure rather than a measurement of the prose next to it.
    """
    lines = section_content_lines(text)
    start = len(lines)
    while start and lines[start - 1].strip():
        start -= 1
    paragraph = lines[start:]
    if not paragraph or not states(flowed_text("\n".join(paragraph)),
                                   STATEMENT_MARKER):
        return []
    return paragraph


def statement_flowed(text: str) -> str:
    """The statement's paragraph with its markdown wrapping collapsed to single spaces."""
    statement = statement_lines(text)
    assert statement, (
        f"the '{HEADING}' section ends in no prose paragraph carrying the trust "
        "statement")
    return flowed_text("\n".join(statement))


def logical_lines(text: str) -> list[str]:
    """The statement's text re-wrapped at :data:`STATEMENT_WIDTH`, as logical lines.

    Greedy word wrap, the way the page's own paragraphs are set: the cap counts the
    prose, so a source re-wrap buys no headroom and a dropped sentence cannot pass
    unnoticed.
    """
    lines: list[str] = []
    current = ""
    for word in " ".join(statement_lines(text)).split():
        candidate = word if not current else f"{current} {word}"
        if len(candidate) > STATEMENT_WIDTH:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def without_section(text: str) -> str:
    """The page with the whole agent-reads-first section removed.

    The shape a page takes when the guidance is gone entirely.
    """
    start = text.find(f"## {HEADING}")
    assert start >= 0, "the page has no agent-reads-first section to cut"
    following = re.search(r"\n## ", text[start + 1:])
    return text if following is None else (text[:start]
                                           + text[start + 1 + following.start():])


def without_statement(text: str) -> str:
    """The page with only the trust statement's own paragraph removed.

    The cut is taken from the blank line above the paragraph, so it survives the
    page re-wrapping its prose, and the hook paragraph above it survives: the
    section still names ``noni brief`` and the screen it injects. That is the shape
    a rewrite takes, and the harder of the two cuts.
    """
    start = text.find(f"## {HEADING}")
    assert start >= 0, "the page has no agent-reads-first section to cut"
    lines = text.splitlines(keepends=True)
    heading = next(index for index, line in enumerate(lines)
                   if line.startswith(f"## {HEADING}"))
    following = next((index for index in range(heading + 1, len(lines))
                      if lines[index].startswith("## ")), len(lines))
    ends = next(index for index in range(following - 1, heading, -1)
                if lines[index].strip())
    opens = ends
    while opens > heading + 1 and lines[opens - 1].strip():
        opens -= 1
    assert states(flowed_text("".join(lines[opens:ends + 1])), STATEMENT_MARKER), (
        "the paragraph at the foot of the section is not the trust statement")
    cut = "".join(lines[:opens] + lines[following:])
    assert states(flowed_text(cut), "noni brief"), (
        "the cut took the hook prose with it, so this page tests the wrong shape")
    assert not states(flowed_text(cut), STATEMENT_MARKER), (
        "the cut left the statement standing, so the reader would pass on a page "
        "that lost it")
    return cut
