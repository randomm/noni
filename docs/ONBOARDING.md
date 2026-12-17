# Agent onboarding

Two pages tell a newcomer how to run noni: the README's try-it block records one
decision and reads the census in five minutes, and [docs/QUICKSTART.md](QUICKSTART.md)
covers installing it and the two state-root routes. This page is the third: it tells
a team how to make noni's skills available to the agents working in their repository,
and what one of those agents does at the start of a session, while it works, and at
the end.

Nothing here is a command. Each step names the skill that owns it and links its
`SKILL.md`; the flags, the exit codes and the worked examples live there and in the
quickstart, and this page deliberately restates none of them, so there is one place
to correct when a writer changes.

## Making the skills available to your agents

noni ships three core skills, one directory each, and each one's entry point is
its `SKILL.md`. All three are named below, each by the path a loader reads.

| skill | its page | what it owns |
|---|---|---|
| steering-ledger | [`skills/steering-ledger/SKILL.md`](../skills/steering-ledger/SKILL.md) | the dated decision records under `noni/decisions/` |
| direction | [`skills/direction/SKILL.md`](../skills/direction/SKILL.md) | the standing intent and the ordered list under `noni/direction/` |
| census | [`skills/census/SKILL.md`](../skills/census/SKILL.md) | the read-only arbiter that reads all of the above |

The mechanism is the plain one: put those three directories where your agent runtime
loads skills from, by copying or linking them from the noni clone into your own
skills directory, and have your agents read the `SKILL.md` in each. The Agent Skills
frontmatter is what a loader reads, and nothing noni does depends on the copy being
the clone's own location: the writers resolve every path from `--repo`, never from
where the skill sits.

That is the whole instruction. **No runtime-specific installer ships here:** nothing
in this repository detects a runtime, writes a runtime's config file or installs a
skill for you, and no page here names the runtimes a team might use. Where your
loader expects a layout other than `skills/<name>/SKILL.md`, the copy is yours to
shape; the three `SKILL.md` paths above are the product surface it has to preserve.

The one thing under [`integrations/`](../integrations/) that a harness can load is not
an exception to that: it installs nothing, carries no skill, and is the only place in
this repository allowed to name a harness.

## The page an agent reads first

There is no start-here skill. The page a fresh agent reads first is the screen
`noni brief` prints: the standing rules, the purpose, the head of the order and the
five newest recorded decisions, in one read-only run. A harness hook can inject that
screen into the main agent at session start and after a compaction; noni keeps any
such hook under `integrations/`, outside the core. Nothing here detects a harness or
installs a hook: what the hooks do is hand the agent the screen the command prints,
and the command needs no harness to run on its own.

The state tree is trusted operator content, and `noni brief` puts selected text
from it into an agent's context: the intent's purpose, the order reasons, the newest
live decisions' question, answer and why. Control characters are removed, whitespace
runs are collapsed, the length bounded, otherwise the words arrive as written.
Whoever can write the state tree can steer the sessions. Keep the writers to the
project's owners (a separate private state repository, say) and review changes to
the state tree as you would an instruction file. noni cannot tell an agent the text
is safe.

## The per-session protocol

One agent session in an attached project follows three steps. Each row names the
skill that owns the step, and the link is where the how lives. Every team takes
all three. The screen the hook injects is what the agent reads before any of them:
it is the read that tells the agent what the three steps are for.

| when | step | owning skill |
|---|---|---|
| at start | read the standing intent first, when the project has written one | [`skills/direction/SKILL.md`](../skills/direction/SKILL.md) |
| at start | read the current order, so you work on what the operator put first | [`skills/direction/SKILL.md`](../skills/direction/SKILL.md) |
| during work | record a decision through the steering-ledger writer when the operator steers you | [`skills/steering-ledger/SKILL.md`](../skills/steering-ledger/SKILL.md) |

One of those steps needs a word about what it is for, because an agent that skips
it is the failure mode the census exists to catch:

- **Record the steer, do not infer it.** When the operator answers a question or
  corrects your direction, that answer is a ledger record run through the writer, not
  a note in your own session. An unrecorded steer dies with the session and the next
  one reopens the same question.

The protocol is not enforced by the writers, which only refuse what they refuse. Run
the census at the end of a session, or in CI, to have it read what the session left
behind: [`skills/census/SKILL.md`](../skills/census/SKILL.md) owns its exit codes and
what each row means, and the quickstart owns the one line that runs it.

## Reporting friction with noni

When noni does not do what you meant, tell the maintainer, and send what makes the
report verifiable. The output verbatim is what decides it: a result relayed through
another agent without its raw output is unverified, and a report that leads with the
observed failure and the exact command line holds up far better than one that leads
with a diagnosis.

- The exact command line as typed.
- Which noni ran: `noni --version` and `command -v noni`, and when it ran from a
  source checkout, that checkout's commit, from plain git (`git log -1 --format=%h`
  in the checkout), not from a noni command.
- The exit code.
- What you expected, and OBSERVED kept apart from ASSUMED: what the tool printed
  in one paragraph, what you think is happening in another.

Send none of it as an attachment. No transcripts, logs, repository files, `git config`
output or record contents: those carry a project's own vocabulary and sometimes a host
name. Project names, people, hosts and absolute paths become placeholders, and record
ids and slugs too, unless a generic word already says it.

## Where the detail lives

- Flags, verbs and exit codes for one writer: the `SKILL.md` links above.
- The screen an agent reads first, and the hooks that inject it: `noni brief` and
  `integrations/`.
- Runnable commands for install, both state routes, the CI step and the two optional
  inputs: [docs/QUICKSTART.md](QUICKSTART.md).
- Record shapes, the state-root rule and the census's classes:
  `docs/PRODUCT.md`, which is the binding reference.
- Where noni's direction is committed, and what a team already running its own work
  driver does about claims: the quickstart's own coexistence section.
