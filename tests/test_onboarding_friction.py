"""What the onboarding page owes a reader who hits friction with noni (issue #253).

The claim: nothing in this repository used to tell a user how to report that noni
did not do what they meant. ``SECURITY.md`` asks for the command, the flags and
expected-versus-actual, for security reports only, and no page carried the
equivalent for ordinary friction. The last pilot round showed what that costs:
reports could not say which noni or which install ran, they mixed what the agent
observed with what it assumed, and one relayed result was wrong and was caught only
when the team re-ran it and kept the raw output.

So the page owes one short section, and this module pins the parts of it that carry
that weight:

- **The identifying fields are all named.** The command line, the version and the
  install, the exit code, the output verbatim, what was expected, and observed kept
  apart from assumed. The two identifying commands are read out of the product
  rather than typed here (``_version_flag``, the same source
  ``tests/test_quickstart_promises.py`` reads), so a rename on the product side
  reddens this page instead of letting it document a flag that does not exist.
- **The privacy rules are named too.** No attachments, and names, hosts, paths,
  record ids and slugs become placeholders; a result relayed without its raw output
  is unverified.
- **The section stays short, stays prose, and names nothing noni does not have.**
  At most :data:`SECTION_LIMIT` content lines, no fenced block, and the only
  recipient is the maintainer: no tracker, forge or channel.
- **The reader is proven.** Every assertion above collapses whitespace through
  ``tests/quickstart_page.py``, so a rewrap is a passing edit; the falsifying half
  (``test_the_reader_...``) plants the section broken at every word, then drops one
  fact at a time and requires the claim to die. Without that half the reader could
  pass on a page that lost the exit code or the attachment ban.

The section lives on this page rather than ``SECURITY.md`` because this is the page
an agent reads first, and the security page's heading list is pinned to four
sections by ``tests/test_security_reads_and_runs.py``.
"""

from __future__ import annotations

import re

import pytest
from docs_promises import ONBOARDING, section_body
from quickstart_page import flowed_text

# The heading the section publishes under. One constant, because the reader below
# and the falsifying half both locate the section by it: a rename on the page fails
# here rather than leaving one of the two checking a heading that is gone.
HEADING = "Reporting friction with noni"

# The section's own length cap, in content lines under the heading. The precedent is
# the security page's ``SECTION_LIMIT`` (tests/test_security_reads_and_runs.py): a
# reporting-advice section is read once, on the way to a report, and a long one does
# not get read. The page's own 200-line cap is far above this, so the page never
# notices; this cap is what keeps the section a section.
SECTION_LIMIT = 20

# The identifying fields, each as the words that state it, matched word by word so a
# rewrap of the page is a passing edit. Paired with the falsifying half below: each
# phrase is the one fact its field contributes, so dropping it has to fail.
FIELDS: tuple[tuple[str, str], ...] = (
    ("command line", "the exact command line"),
    ("exit code", "exit code"),
    ("output verbatim", "output verbatim"),
    ("expected result", "what you expected"),
    ("observed", "observed"),
    ("assumed", "assumed"),
    ("unverified relay", "unverified"),
)

# The privacy rules, same shape. Each is the wording the pilot round's three failure
# modes map onto: an attachment that leaks repository state, a report whose proper
# nouns are the project's own, and a relayed result nobody re-ran.
RULES: tuple[tuple[str, str], ...] = (
    ("attachment ban", "none of it as an attachment"),
    ("no transcripts", "no transcripts"),
    ("no logs", "logs"),
    ("no repository files", "repository files"),
    ("no git config", "`git config` output"),
    ("no record contents", "record contents"),
    ("placeholder rule", "placeholders"),
)

# What the section must NOT name: a recipient beyond the maintainer, or a channel a
# reader would look for and not find. Located on the page's own words, so a section
# that grew "open an issue" or named a forge fails here.
FORBIDDEN: tuple[str, ...] = (
    "issue tracker",
    "github issue",
    "gitlab",
    "slack",
    "discord",
    "e-mail",
    "email",
)


def friction_section() -> str:
    """The section's body, with markdown wrapping collapsed to single spaces."""
    return flowed_text(section_body(_page(), HEADING))


def section_content_lines() -> list[str]:
    """The section's content lines, heading and trailing blank excluded."""
    body = section_body(_page(), HEADING)
    lines = body.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    return lines[1:]


def states(flowed: str, phrase: str) -> bool:
    """Whether one phrase reads as stated, word by word across any wrapping.

    Case-insensitive: what the section owes is the words a reader reads, and the
    capital emphasis in OBSERVED/ASSUMED is the page's styling, not part of the
    claim.
    """
    return re.compile(r"\s+".join(re.escape(word) for word in phrase.split()),
                      re.IGNORECASE).search(flowed) is not None


def _page() -> str:
    assert ONBOARDING.is_file(), "docs/ONBOARDING.md is missing"
    return ONBOARDING.read_text(encoding="utf-8")


def _version_flag() -> str:
    """The version flag the console command actually defines, read from its source.

    Found in ``src/noni/cli.py`` rather than typed: the page is held to the spelling
    the command defines, so a rename on the product side reddens the page instead of
    leaving it documenting a flag the command does not accept.
    """
    from _harness import REPO

    source = (REPO / "src" / "noni" / "cli.py").read_text(encoding="utf-8")
    flag = re.search(r'add_argument\(\s*"(--[\w-]+)",\s*action="version"', source)
    assert flag, "the console command no longer declares a --version argument"
    return flag.group(1)


# --- the fields a verifiable report owes ------------------------------------------

def test_the_page_carries_the_friction_section_under_its_own_heading() -> None:
    """The section exists, as one ``##`` section, and is not a stray paragraph.

    ``section_body`` refuses a page with no such heading, and the fence census of
    this page (``tests/test_onboarding.py``) already refuses any fence with an info
    string, so the section's prose-only shape is held there and re-held below.
    """
    body = section_body(_page(), HEADING)
    assert body.strip(), f"the '{HEADING}' section carries no content"


def test_the_section_names_every_field_a_report_owes() -> None:
    """Each identifying field is stated, not merely hinted at.

    Matched inside the section rather than over the page, so a mention of "the exit
    code" under another heading is not this claim.
    """
    flowed = friction_section()
    for label, phrase in FIELDS:
        assert states(flowed, phrase), (
            f"the friction section no longer states {phrase!r}, which is the field "
            f"{label} a report cannot be verified without")


def test_the_section_names_both_commands_that_identify_the_install() -> None:
    """A report has to say which noni and which install, in the commands that say so.

    The version flag is read from the console source (``_version_flag``) rather than
    typed, and the PATH probe is the form the quickstart's install section already
    uses. Both have to sit inside this section: a reader writing a friction report
    should not have to leave it to learn what to run.
    """
    flowed = friction_section()
    version_command = f"noni {_version_flag()}"
    assert version_command in flowed, (
        f"the friction section does not name `{version_command}`, so a report cannot "
        "say which noni ran")
    assert "command -v noni" in flowed, (
        "the friction section does not name `command -v noni`, so a report cannot "
        "say which install ran")
    # A source checkout is the third install a report can come from, and the page
    # identifies it with a plain git command and says so, so the reader does not go
    # looking for a noni command that does not exist.
    assert states(flowed, "git log"), (
        "the section does not give a source runner a way to name the checkout's commit")
    assert states(flowed, "not from a noni command"), (
        "the section cites a git command for the checkout's commit without saying it "
        "is plain git and not something noni prints")


def test_the_section_names_every_privacy_rule() -> None:
    """The rules that keep a report from carrying the project's own state are on it.

    The pilot round's leaks were attachments and proper nouns, and the standing
    evidence behind both is that a feedback path must never attach repository state,
    transcripts or git config.
    """
    flowed = friction_section()
    for label, phrase in RULES:
        assert states(flowed, phrase), (
            f"the friction section no longer states {phrase!r}, which is the rule "
            f"against {label}")


def test_the_section_names_no_recipient_the_product_does_not_have() -> None:
    """The only recipient is the maintainer, and no channel is promised.

    The section may not send a reader to a tracker, a forge or a mailbox: noni has
    none, and issue 14 keeps persisted reports and filing from census output out of
    scope. This is the "says nothing noni's code does not do" half of the claim.
    """
    flowed = friction_section().lower()
    assert "maintainer" in flowed, (
        "the section no longer names the maintainer as the recipient")
    named = [word for word in FORBIDDEN if word in flowed]
    assert not named, (
        f"the friction section names a recipient noni does not have: {named}")


def test_the_section_stays_short_and_carries_no_fence() -> None:
    """A reporting section is read once, so it stays at its cap and stays prose.

    The cap is the security page's precedent (``SECTION_LIMIT`` in
    ``tests/test_security_reads_and_runs.py``). The no-fence half restates this
    page's own rule from ``tests/test_onboarding.py`` at the section's own scope:
    the two commands above are inline code, and a fence with an info string here
    would be a command no golden list covers. The em dash half is the project's
    prose rule, checked where the new prose lives.
    """
    lines = section_content_lines()
    assert lines, f"the '{HEADING}' section is empty"
    assert len(lines) <= SECTION_LIMIT, (
        f"the '{HEADING}' section is {len(lines)} lines; the cap is {SECTION_LIMIT}")
    assert "```" not in "\n".join(lines), (
        f"the '{HEADING}' section opens a fenced block; the two identifying "
        "commands belong in inline code on this page")
    assert "\u2014" not in "\n".join(lines), (
        f"the '{HEADING}' section carries an em dash")


# --- the reader is proven, so a passing page means what it says --------------------

def test_the_reader_survives_a_rewrap_and_dies_on_a_dropped_fact() -> None:
    """Every phrase above reads across wraps, and each dies when its fact is gone.

    The page wraps at ~80 columns and gets rewrapped. A reader that matched a
    literal sentence would make a reflow red, and the cheapest way out of that is a
    shorter sentence that drops a fact, so each field and rule is planted broken onto
    its own line and has to read as stated, then dropped and has to read as not
    stated. Without the second half the reader could be satisfied by a page that kept
    the command line and lost the exit code.
    """
    planted = "\n".join(phrase for _, phrase in FIELDS + RULES)
    for label, phrase in FIELDS + RULES:
        assert states(planted, phrase), (
            f"the reader cannot see {label} broken onto its own lines: {phrase!r}")
        kept = [line for line in planted.split("\n") if line != phrase]
        assert not states("\n".join(kept), phrase), (
            f"{label} still reads as stated with {phrase!r} removed, so the reader "
            "is matching something other than the fact")


# --- the section must fail on a page that does not carry it ------------------------

def test_the_reader_fails_on_a_page_without_the_section() -> None:
    """The pinning is real: today's page, minus this section, fails every claim.

    Built by cutting the section out of the page in memory, so a page that lost the
    guidance entirely cannot leave this module green. Each of the section-scoped
    assertions above is expected to raise, not to pass on the surrounding prose.
    """
    page = _page()
    start = page.find(f"## {HEADING}")
    assert start >= 0, "the page has no friction section to cut"
    following = re.search(r"\n## ", page[start + 1:])
    cut = page if following is None else page[:start] + page[start + 1 + following.start():]
    assert HEADING not in cut, "the cut left the section standing"

    for claim in (
        test_the_page_carries_the_friction_section_under_its_own_heading,
        test_the_section_names_every_field_a_report_owes,
        test_the_section_names_both_commands_that_identify_the_install,
        test_the_section_names_every_privacy_rule,
        test_the_section_stays_short_and_carries_no_fence,
        test_the_section_names_no_recipient_the_product_does_not_have,
    ):
        with pytest.raises(AssertionError):
            _against(claim, cut)


def _against(claim, page: str) -> None:
    """Run one section-scoped claim against a page handed over in memory.

    Each claim reads the page through :func:`_page`, so swapping that one reader is
    the whole of the substitution: the claim code under test stays the code that
    runs against the real page.
    """
    original = _page
    globals()["_page"] = lambda: page
    try:
        claim()
    finally:
        globals()["_page"] = original
