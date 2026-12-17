"""The decide skill's documents against the writer they describe.

Extracted from the decide writer suite: SKILL.md and the reference the writer is
held to.

The ``why`` rows of the two documents are pinned here against the number the product
states, and not against a number copied into this file: a page stating a bound the
owner no longer states tells an operator to write a value the writer refuses, and a
test holding its own copy of the figure cannot see that happen.
"""

import re

from _harness import (
    DECIDE,
    REPO,
)
from docs_commands import read
from harness_paths import in_scratch
from ledger_schema_fixtures import WHY_FIELD, WHY_MAX, product_why_max
from quickstart_page import flowed_text

# The two steering-ledger documents that carry the rationale's field row.
SKILL = REPO / "skills" / "steering-ledger" / "SKILL.md"
REFERENCES = REPO / "skills" / "steering-ledger" / "references" / "decisions.md"
# The third page that carried the signing sentence, and the page whose
# anti-fabrication section used to promise signed confirmation "deferred to a
# follow-up". Both are read by the posture test below, so a sentence claiming a
# signing posture cannot come back on any of the three.
MODES = REPO / "skills" / "steering-ledger" / "references" / "modes.md"
PRODUCT = REPO / "docs" / "PRODUCT.md"

# The false posture, as the three pages wrote it. Lower-cased and compared on
# whitespace-collapsed text (the suite's locator idiom), because the sentence
# wrapped at different columns on each page and a locator that depended on the
# column would pass on a rewrap of the very sentence it exists to catch.
SIGNED_POSTURE = "default posture is signed commits"

# What the pages say in its place. Each is the fact the writers' code backs, and
# each is located word by word (``_states`` below), so a rewrap of the page is a
# passing edit and a dropped fact is not: the first is the true posture, the
# second is the limit of what noni does.
UNSIGNED_BY_DESIGN = "the writers create their commits unsigned by design"
NO_SIGNATURE_CHECK = "noni neither produces nor checks signatures"
# The one clause each follow-up page now carries, and the two phrasings it
# replaced. Located word by word like the facts above.
NO_SIGNATURE_CHECK_CLAUSE = "noni does not check commit signatures"
DEFERRED_CONFIRMATION = "signed, forge-verifiable confirmation is deferred"
SIGNED_CONFIRMATION_PROMISE = "signed operator confirmation"


def _flowed(path) -> str:
    """One page, with its markdown wrapping collapsed to single spaces."""
    return flowed_text(read(path))


def _states(flowed: str, phrase: str) -> bool:
    """Whether one phrase reads as stated, word by word across any wrapping.

    Case-insensitive: what a page owes is the words a reader reads, and where the
    sentence began is the page's business. The same shape as
    ``tests/test_onboarding_friction.py``'s reader, for the same reason.
    """
    return re.compile(r"\s+".join(re.escape(word) for word in phrase.split()),
                      re.IGNORECASE).search(flowed) is not None


def _field_rows(text: str, field: str) -> list[str]:
    """The table rows documenting ``field``, as the pages print them.

    Matched on the backticked name in the row's first cell rather than on any line
    mentioning the field, so prose about a rationale elsewhere on the page cannot
    stand in for the row a reader looks up.
    """
    return [line for line in text.splitlines()
            if line.lstrip().startswith(f"| `{field}` |")]


def test_skill_md_documents_the_writer_within_the_line_cap():
    """SKILL.md documents decide.py (Usage, supersede, the declined/open null
    form, the exit table) and stays inside the 400-line cap."""
    text = (REPO / "skills" / "steering-ledger" / "SKILL.md").read_text(encoding="utf-8")
    assert "scripts/decide.py" in text, "SKILL.md does not document the writer"
    assert "--supersedes" in text and "--no-commit" in text
    assert "declin" in text.lower(), "SKILL.md must say a declined steer is an open record"
    assert text.count("\n") <= 400, f"SKILL.md is {text.count(chr(10))} lines; the cap is 400"
    for code in (0, 2, 3, 4, 5):
        assert f"| `{code}` |" in text, f"SKILL.md's exit table omits decide.py code {code}"


def test_skill_layout_includes_the_writer_and_its_executable_bit():
    """The skill's layout assertion knows about scripts/decide.py, and the
    writer is executable like census.sh and the other skill scripts."""
    assert (REPO / "skills" / "steering-ledger" / "scripts" / "decide.py").is_file()
    assert (DECIDE).stat().st_mode & 0o111, "decide.py is not executable"
    layout = (REPO / "tests" / "test_skill_scrub.py").read_text(encoding="utf-8")
    assert "scripts/decide.py" in layout, "test_skill_scrub.py does not assert decide.py's presence"


def test_no_doc_still_states_the_answer_absent_form():
    """Every doc that stated the answer-absent form now states the null form.

    The stale wording is a claim about the record ("`answer` absent", "the
    answer absent"), not any sentence containing the words: a ValueError that
    says a verdict "must carry no answer" is about the verdict, not the ledger
    shape. The negative control below pins that the probe is not vacuous — if
    the pattern ever stops matching the wording it exists to catch, this test
    fails too.
    """
    checked = [
        REPO / "skills" / "steering-ledger" / "SKILL.md",
        REPO / "skills" / "steering-ledger" / "references" / "decisions.md",
        REPO / "skills" / "steering-ledger" / "references" / "modes.md",
        REPO / "integrations" / "README.md",
        REPO / "integrations" / "github-issues" / "README.md",
        REPO / "integrations" / "adapter_protocol.py",
    ]
    stale = re.compile(
        r"`answer` (?:is )?absent|\banswer absent\b|the answer absent|"
        r"with (?:no|absent) answer",
        re.IGNORECASE,
    )
    for path in checked:
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            assert not stale.search(line), f"{path.relative_to(REPO)}:{lineno}: {line.strip()}"
        if path.suffix == ".md":
            assert "null" in text, f"{path.relative_to(REPO)} never states the null form"
    # The probe bites the wording it was written for.
    for wording in (
        "every question's `answer` absent",
        "persisted with answer absent and status open",
        "persisted as status: open with the answer absent",
        "persisted as status: open with no answer",
    ):
        assert stale.search(wording), f"the probe no longer catches {wording!r}"


def test_the_skill_pages_state_the_rationale_bound_the_product_states():
    """Every doc claim about the ``why`` bound reads the number from the product.

    Each page must state ``str(WHY_MAX)`` next to the field's own row, and none of
    them may hold a *different* three-figure bound: the check is that the number on
    the page is the number ``_why`` owns, so widening the bound reddens the
    pages that pin their claim to it instead of leaving them to be discovered.
    """
    bound = str(WHY_MAX)
    for path in (SKILL, REFERENCES):
        text = path.read_text(encoding="utf-8")
        rows = _field_rows(text, WHY_FIELD)
        assert rows, f"{path.relative_to(REPO)} prints no `{WHY_FIELD}` field row"
        joined = "\n".join(rows)
        assert bound in joined, (
            f"{path.relative_to(REPO)}: the `{WHY_FIELD}` row must state the bound "
            f"{bound} the product states: {joined}")
        # No page carries a second bound for the same field: a stale number beside the
        # live one is the shape of this assertion, and it reads as a typo until a run
        # refuses a reason the doc told somebody to write.
        stale = [found for found in re.findall(r"\b\d{3}\b", joined)
                 if found != bound]
        assert not stale, (
            f"{path.relative_to(REPO)}: the `{WHY_FIELD}` row states {stale} beside "
            f"the product's bound {bound}")
    # The bound is the product's, read here rather than compared to a literal: this
    # assertion is what reddens when the owner moves and a page keeps the old number.
    from noni._why import WHY_MAX as owner

    assert owner == WHY_MAX == int(bound)


def test_no_page_outside_the_docs_that_pin_the_bound_states_it(tmp_path):
    """A rationale bound belongs on the pages that name its owner and nowhere else.

    The two steering-ledger pages and the direction skill state the number because
    their field rows and their ``add --why`` paragraph claim it; every other page that
    mentioned it would be a fourth copy no test reads back. The tree is walked rather
    than a list of pages, so a doc added later is caught by the rule and not by
    whoever remembered to add it here. The walk uses the shared scratch rule
    (``harness_paths.in_scratch``): a dev tree keeps venvs and whole worktrees under
    ``tmp/`` and ``.worktrees/``, and reading those is both slow and beside the point
    (issue #205).
    """
    owner = str(product_why_max())
    allowed = {SKILL.relative_to(REPO).as_posix(),
               REFERENCES.relative_to(REPO).as_posix(),
               (REPO / "skills" / "direction" / "SKILL.md").relative_to(REPO).as_posix()}
    offenders = []
    for path in sorted(REPO.rglob("*.md")):
        rel = path.relative_to(REPO).as_posix()
        if rel in allowed or in_scratch(REPO, path):
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if f"{owner}-character" in line or f"of at most {owner} characters" in line:
                offenders.append(f"{rel}:{lineno}")
    assert not offenders, (
        f"the rationale bound {owner} is stated by pages that pin nothing to it: "
        f"{offenders}")


def test_the_skill_documents_the_why_flag_and_its_exit_two_refusal():
    """``--why`` is documented where the writer's contract is read: the Usage block,
    the exit-2 clause that names it, and the paragraph that states the rule.

    The exit table is what an operator consults when a run answers 2, so a flag the
    table omits leaves them with a code and no cause. The clause is matched on the
    flag inside the row for code 2 and not on the word anywhere in the file.
    """
    text = SKILL.read_text(encoding="utf-8")
    assert f"[--{WHY_FIELD} REASON]" in text, "SKILL.md's Usage omits --why"
    exit_two = [line for line in text.splitlines() if line.lstrip().startswith("| `2` |")]
    assert len(exit_two) == 1, exit_two
    assert f"--{WHY_FIELD}" in exit_two[0], (
        f"SKILL.md's exit-2 row does not name --{WHY_FIELD}: {exit_two[0]}")
    for phrase in ("non-empty single line", "code points"):
        assert phrase in "\n".join(_field_rows(text, WHY_FIELD)), (
            f"SKILL.md's `{WHY_FIELD}` row must state the rule ({phrase})")


def test_the_reference_documents_the_rationale_and_the_target_refusal():
    """The field reference says what the field is, what refuses it and at which code,
    including the exit-4 posture a ``--supersedes`` target carrying a bad ``why``
    takes -- the refusal no page but this one states.

    Asserted as phrases and not as a paragraph, so the wording may be improved
    without reddening the pin, while a dropped rule cannot go unnoticed.
    """
    text = REFERENCES.read_text(encoding="utf-8")
    row = "\n".join(_field_rows(text, WHY_FIELD))
    for phrase in ("single-line", "code points", "exit 2", "exit 10", "exit 4",
                   f"`{WHY_FIELD}", "`_why.WHY_MAX`"):
        assert phrase in row, (
            f"references/decisions.md: the `{WHY_FIELD}` row omits {phrase!r}: {row}")


def test_the_decline_rule_matches_the_writers_open_chain_root():
    """references/modes.md's decline rule says what the writer does: a declined
    steer that is recorded at all is an open chain-root record, and a supersede
    needs every answer."""
    text = (
        REPO / "skills" / "steering-ledger" / "references" / "modes.md"
    ).read_text(encoding="utf-8")
    assert "chain-root record" in text, "modes.md must name the open chain-root form"
    assert "null" in text, "modes.md must state the null answer form"


# The phantom the two attribution pages used to promise: a per-record `by` column
# printed by a report. Nothing prints one -- the census renders finding rows and
# `noni brief` prints three blocks -- so the claim is not merely unhelpful, it is
# untrue. The pattern needs the field name and the word "column" in one phrase: the
# true uses elsewhere (`references/supersede.md`'s `live` column, the direction page's
# "column 0") are about other things, and a page that said "the census has no `by`
# column" the way `references/census.md` does is stating the fact, not the phantom.
PHANTOM_BY_COLUMN = re.compile(r"\bby`? column", re.IGNORECASE)


def test_the_attribution_pages_promise_no_printed_by_column():
    """Neither steering-ledger page claims a `by` column that no tool prints.

    These two pages are the operator's answer to "who committed, and who decided", and
    for a while both answered it by pointing at a report column that stopped existing
    when the per-record report was deleted. Nothing caught the claim: the wording read
    as authority, so a rewrite that restored it read as a restoration and not as a
    falsehood. Pinned as a negative on both pages, and positively on the sentences that
    replace the claim, so a page cannot drop the truth while keeping the fiction out.
    """
    for path in (SKILL, REFERENCES):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO).as_posix()
        for lineno, line in enumerate(text.splitlines(), 1):
            assert not PHANTOM_BY_COLUMN.search(line), (
                f"{rel}:{lineno} promises a printed by column: {line.strip()}")

    for path in (SKILL, REFERENCES):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO).as_posix()
        for phrase in ("who committed", "git log -1 --format=%an"):
            assert phrase in text, (
                f"{rel} no longer states the attribution that replaced the claim: "
                f"{phrase!r}")
        # The flag sentence is where the page says `by` is nobody's to set, so the
        # wording is allowed to be the equivalent one a rewrite chooses -- what is
        # pinned is that the page rules a flag out beside the field name.
        assert re.search(r"(never|not) (set by|from) a flag", text), (
            f"{rel} no longer says a flag cannot set `by`")
        assert "noni brief" in text, (
            f"{rel} must say which read-only command prints no attribution either")


def test_the_skill_pages_say_which_field_answers_who_committed_and_who_decided():
    """One callout beside the field table tells the reader which name is which.

    A reader asking who committed and a reader asking who decided look at the same table
    and find two plausible strings in it; the callout is what stops them guessing. So it
    is pinned as one line carrying both questions, both fields, the flag that writes one
    of them, and the statement that neither is printed today. The two field rows are
    pinned to the same split so the table and its callout cannot drift into two voices.
    """
    text = SKILL.read_text(encoding="utf-8")
    callouts = [index for index, line in enumerate(text.splitlines())
                if line.lstrip().startswith("**Reading the two names:**")]
    assert len(callouts) == 1, (
        f"SKILL.md must carry exactly one attribution callout beside the field table: "
        f"{callouts}")
    callout_start, callout_end = callouts[0], callouts[0] + 1
    lines = text.splitlines()
    while callout_end < len(lines) and lines[callout_end].strip():
        callout_end += 1
    callout = " ".join(
        line.strip() for line in text.splitlines()[callout_start:callout_end])
    for phrase in ("`by`", "`decided_by`", "`--decided-by`", "who committed",
                   "who decided", "from git", "noni brief", "census"):
        assert phrase in callout, f"the attribution callout omits {phrase!r}: {callout}"

    by_rows = _field_rows(text, "by")
    assert by_rows and "who committed" in by_rows[0], by_rows
    decided_rows = _field_rows(text, "decided_by")
    assert decided_rows and "who decided" in decided_rows[0], decided_rows


# --- the signing posture: what the writers actually do (issue #255) ----------

def test_no_page_claims_a_signed_commit_posture_the_writers_do_not_keep():
    """No page states "default posture is signed commits", and the three that did
    now state the true posture.

    The writers pass ``-c commit.gpgsign=false`` on every commit they make, so
    noni's own records are unsigned even in a project whose operator configured
    signing, and noni reads git's signature status nowhere. For three pages to
    say the default posture was signed commits was to describe an operator-side
    expectation as if it were the tool's behaviour, which is the kind of claim an
    operator trusts and never checks. Pinned as a negative over the three pages
    and positively on the two facts that replace the sentence, so a page cannot
    drop the truth while keeping the fiction out.
    """
    for path in (PRODUCT, SKILL, REFERENCES):
        rel = path.relative_to(REPO).as_posix()
        flowed = _flowed(path)
        assert not _states(flowed, SIGNED_POSTURE), (
            f"{rel} again claims {SIGNED_POSTURE!r}, a posture the writers' own "
            "commit command contradicts")
        for fact in (UNSIGNED_BY_DESIGN, NO_SIGNATURE_CHECK):
            assert _states(flowed, fact), (
                f"{rel} no longer states {fact!r}, the correction that replaced "
                "the signing sentence")


def test_the_follow_up_pages_say_signatures_are_not_checked():
    """The two pages that deferred signed confirmation to a follow-up now say the
    truth in one clause each.

    "Deferred to a follow-up" promised a signing feature noni does not have
    planned, which is the same false posture as the sentence above in a subtler
    shape: a reader could wait for a check that is never coming. Pinned both ways,
    so neither phrasing can come back.
    """
    for path in (SKILL, MODES):
        rel = path.relative_to(REPO).as_posix()
        flowed = _flowed(path)
        assert _states(flowed, NO_SIGNATURE_CHECK_CLAUSE), (
            f"{rel} no longer says noni does not check commit signatures")
        assert not _states(flowed, DEFERRED_CONFIRMATION), (
            f"{rel} again defers signed confirmation to a follow-up that is not "
            "planned")
        assert not _states(flowed, SIGNED_CONFIRMATION_PROMISE), (
            f"{rel} again promises signed operator confirmation")


def test_the_unsigned_by_design_fact_is_read_from_the_writers_and_not_retyped():
    """The pages' claim about unsigned commits is checked against the argv the
    writers build, so a page and a test cannot agree with each other while both
    drift away from the code.

    Both writers build one hardened command line and every commit they make goes
    through it, so the flag in those two lists is the fact the pages state. Read
    the way ``tests/test_order_writer_git_layer.py`` reads it for the order half:
    the joined argv, never a copy of the sentence.
    """
    from noni import gitwrite, order_gitwrite

    joined_records = " ".join(gitwrite.run_git(REPO, "status", "--porcelain").args)
    order_argv = order_gitwrite._git_command(REPO, "commit", "-m", "x")
    joined_order = " ".join(order_argv)
    for name, joined in (("gitwrite.run_git", joined_records),
                         ("order_gitwrite._git_command", joined_order)):
        assert "-c commit.gpgsign=false" in joined, (
            f"{name} no longer builds its commit command with "
            f"commit.gpgsign=false, so 'unsigned by design' is false on the "
            f"pages: {joined}")

