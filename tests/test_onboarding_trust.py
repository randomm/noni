"""The trust statement on docs/ONBOARDING.md, the page an agent reads first (#255).

`noni brief` copies the operator's text out of the state tree into an agent's
context, so whoever can write that tree steers every session that reads the
screen. The brief only strips control characters, collapses whitespace runs and
bounds length, so the page owes an honest limit, not a mitigation. Shape per
tests/test_onboarding_friction.py: reader, claims and cuts inline, _against
swaps the page reader for the falsifying half. Pins: the statement sits under
"The page an agent reads first" as its last paragraph; <= 6 logical lines; the
writers, the context the brief fills, the review advice and the limit are all
named; no protection claimed; no em dash; both in-memory cuts make it fail.
"""
import re

import pytest
from docs_promises import ONBOARDING, section_body

HEADING = "The page an agent reads first"  # the section the statement sits under
STATEMENT_LIMIT = 6  # logical lines, re-wrapped at STATEMENT_WIDTH (a ratchet)
STATEMENT_WIDTH = 100
_MARKER = "state tree is trusted operator content"  # finds the statement's paragraph
_FLOW = re.compile(r"\s+", re.IGNORECASE)  # whitespace-collapse locator, as friction's
# Each part of the claim as the words that state it.
CLAIMS = (
    ("trusted content", ("the state tree is trusted operator content",)),
    ("context the brief fills", ("puts selected text from it into an agent's context",
                                 "the intent's purpose", "the order reasons")),
    ("what the brief copies",
     ("the newest live decisions' question, answer and why",)),
    ("the writers", ("whoever can write the state tree can steer the sessions",
                     "keep the writers to the project's owners",
                     "separate private state repository")),
    ("the review advice", ("review changes to the state tree",
                           "as you would an instruction file")),
    ("the limit", ("control characters are removed", "whitespace runs are collapsed",
                   "the length bounded", "the words arrive as written",
                   "noni cannot tell an agent the text is safe")),
)
# A protection the code does not implement must never be claimed.
FORBIDDEN = ("protects against", "guards against", "prevents prompt injection",
             "mitigates injection", "checks signatures", "verifies signatures",
             "is enforced", "are enforced")
CLOSING = "noni cannot tell an agent the text is safe"  # the statement's last words

def _page() -> str:
    assert ONBOARDING.is_file(), "docs/ONBOARDING.md is missing"
    return ONBOARDING.read_text(encoding="utf-8")

def _states(flowed: str, phrase: str) -> bool:
    """Word-by-word across any wrapping, so a rewrap is a passing edit."""
    return re.search(r"\s+".join(re.escape(w) for w in phrase.split()),
                     flowed, re.IGNORECASE) is not None

def _flowed(lines: list[str]) -> str:
    return _FLOW.sub(" ", "\n".join(lines)).strip()

def _last_paragraph(text: str) -> list[str]:
    """The section's last prose paragraph, blank-line boundary from the hook prose."""
    lines = section_body(text, HEADING).splitlines()[1:]
    while lines and not lines[-1].strip():
        lines.pop()
    start = len(lines)
    while start and lines[start - 1].strip():
        start -= 1
    return lines[start:]

def _statement(text: str) -> str:
    """The paragraph, flowed; it must carry the marker, so a deleted statement
    fails rather than measuring the hook prose beside it.
    """
    statement = _flowed(_last_paragraph(text))
    assert statement and _states(statement, _MARKER), (
        f"the '{HEADING}' section ends in no prose paragraph carrying the trust "
        "statement")
    return statement

def _logical(text: str) -> list[str]:
    """The statement greedy-wrapped at STATEMENT_WIDTH, so a rewrap buys no room."""
    lines: list[str] = []
    current = ""
    for word in _statement(text).split():
        candidate = word if not current else f"{current} {word}"
        if len(candidate) > STATEMENT_WIDTH:
            lines.append(current)
            current = word
        else:
            current = candidate
    return lines + ([current] if current else [])

def test_the_page_carries_the_statement_under_the_agent_reads_first_heading() -> None:
    # Located as the section's last paragraph, so the hook prose cannot stand in.
    assert _states(_statement(_page()), _MARKER), (
        f"the '{HEADING}' section no longer carries the state-tree trust statement")

def test_the_statement_names_every_part_of_the_trust_claim() -> None:
    flowed = _statement(_page())
    for label, phrases in CLAIMS:
        for phrase in phrases:
            assert _states(flowed, phrase), (
                f"the trust statement no longer states {phrase!r}, what {label} gives")

def test_the_statement_claims_no_protection_the_brief_does_not_provide() -> None:
    flowed = _statement(_page()).lower()
    named = [phrase for phrase in FORBIDDEN if phrase in flowed]
    assert not named, (
        f"the trust statement claims a protection noni does not provide: {named}")

def test_the_statement_ends_on_the_no_safety_verdict() -> None:
    # Nothing may be appended after it, so no reassurance can hide under the cap.
    flowed = _statement(_page())
    assert flowed.endswith("."), (
        f"the trust statement no longer ends on {CLOSING!r}: it trails "
        f"{flowed[len(flowed) - len(CLOSING):]!r}")
    final = [s for s in flowed.split(".") if s.strip()][-1].strip()
    assert _states(final, CLOSING) and len(final) == len(CLOSING), (
        f"the trust statement no longer ends on {CLOSING!r}: {flowed[-60:]!r}")

def test_the_statement_is_short_carries_no_fence_and_no_em_dash() -> None:
    statement = _statement(_page())  # fails first if the statement is gone
    widest = max(len(line) for line in _last_paragraph(_page()))
    assert widest <= STATEMENT_WIDTH, (
        f"the trust statement runs to {widest} characters on a line")
    assert "```" not in statement, "the trust statement opens a fenced block"
    assert "\u2014" not in statement, "the trust statement carries an em dash"

def test_the_statement_is_a_single_paragraph_within_its_line_cap() -> None:
    logical = _logical(_page())
    assert 1 < len(logical) <= STATEMENT_LIMIT, (
        f"the trust statement is {len(logical)} logical line(s) at "
        f"{STATEMENT_WIDTH}; the cap is {STATEMENT_LIMIT}, and one unbroken line "
        "reaches no reader")

def test_the_reader_survives_a_rewrap_and_dies_on_a_dropped_fact() -> None:
    planted = " | ".join(p for _, phrases in CLAIMS for p in phrases)
    for label, phrases in CLAIMS:
        for phrase in phrases:
            assert _states(planted, phrase), (
                f"the reader cannot see {label} broken onto its own lines: {phrase!r}")
            kept = " | ".join(p for p in planted.split(" | ") if p != phrase)
            assert not _states(kept, phrase), (
                f"{label} still reads as stated with {phrase!r} removed")

def test_the_reader_fails_on_a_page_without_the_statement() -> None:
    page = _page()
    all_claims = (
        test_the_page_carries_the_statement_under_the_agent_reads_first_heading,
        test_the_statement_names_every_part_of_the_trust_claim,
        test_the_statement_is_short_carries_no_fence_and_no_em_dash,
        test_the_statement_is_a_single_paragraph_within_its_line_cap,
        test_the_statement_claims_no_protection_the_brief_does_not_provide,
        test_the_statement_ends_on_the_no_safety_verdict)
    for cut, claims in ((_without_section(page), all_claims[:3]),
                        (_without_statement(page), all_claims)):
        for claim in claims:
            with pytest.raises(AssertionError):
                _against(claim, cut)

def test_no_pinned_phrase_is_listed_twice() -> None:
    pinned = [phrase for _, phrases in CLAIMS for phrase in phrases] + list(FORBIDDEN)
    assert len(pinned) == len(set(pinned)), (
        "a pinned phrase is listed twice, so a removal check can pass vacuously")

def _against(claim, page: str) -> None:
    original = _page
    globals()["_page"] = lambda: page
    try:
        claim()
    finally:
        globals()["_page"] = original

def _without_section(text: str) -> str:
    start = text.find(f"## {HEADING}")
    assert start >= 0, "the page has no agent-reads-first section to cut"
    following = re.search(r"\n## ", text[start + 1:])
    return text if following is None else (
        text[:start] + text[start + 1 + following.start():])

def _without_statement(text: str) -> str:
    """The harder cut: only the statement's paragraph goes, the hook prose stays."""
    lines = text.splitlines(keepends=True)
    heading = next(i for i, line in enumerate(lines)
                   if line.startswith(f"## {HEADING}"))
    following = next((i for i in range(heading + 1, len(lines))
                      if lines[i].startswith("## ")), len(lines))
    ends = next(i for i in range(following - 1, heading, -1) if lines[i].strip())
    opens = ends
    while opens > heading + 1 and lines[opens - 1].strip():
        opens -= 1
    cut = "".join(lines[:opens] + lines[following:])
    assert _states(_flowed(lines[opens:ends + 1]), _MARKER), (
        "the paragraph at the foot of the section is not the trust statement")
    flowed_cut = _flowed(cut.splitlines())
    assert _states(flowed_cut, "noni brief"), "the cut took the hook prose with it"
    assert not _states(flowed_cut, _MARKER), "the cut left the statement standing"
    return cut
