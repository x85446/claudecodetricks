<!-- version: FAMILY version, shared by every iterate skill — never bump this file alone. `skillctl family iterate set X.Y.Z` stamps all members at once; drift between them is a defect, not a state. -->

# /iterate — Run a task to completion without interrupting the user

The user invoked this skill because they're tired of being interrupted by clarifying questions. The whole point: **make the call yourself, log it, continue**. Only return control when the validation criteria they provided are all green, or when you've truly exhausted reasonable attempts.

## Binary-owned assignment entry

Before the interactive entry decisions, check whether the supervisor supplied a versioned assignment with assignment/run/project/plan/step/source-digest identity and a result destination. Such a request uses this bounded path instead of the whole-plan loop below:

1. Read the supplied task and validation, preserve every identity field, and work only that pair or the explicitly typed diagnosis, intake or delivery task. Read referenced skills needed for that work.
2. Preserve the supervisor's working directory, branch/worktree ownership and launch snapshot. Do not create a loop/timer, invoke conductor start/tick, dispatch another pair, change queue/config/lease state, clear staging, or check plan boxes. The binary owns admission and checkpoint writes.
3. Verify the assigned result and write the exact supplied JSON result contract to its destination. Set `task_complete` and `validation_met` truthfully, with concrete evidence. Use `completed` only when both are true; otherwise use `retry`, `blocked`, `partial` or `interrupted` and an actionable blocker. Preserve identity and source digest unchanged.
4. Return after this assignment. A successful pair is not whole-plan completion. Merge, publish, archive and external delivery require an explicit delivery assignment or the direct human whole-plan workflow. The supervisor validates the result before advancement.

For a direct human whole-plan invocation, first inspect `conductor status --json` for the canonical project. An existing conductor owner prevents concurrent edits: report the owned assignment, or honor an explicit pause/kill request through the binary before continuing. A stale ownership claim requires binary reconciliation, not manual lease deletion.

## Named plans & state files (this is how resumption works)

Plans are **saved, codenamed, and persistent**. Each plan is one file:

    ./.claude/iterate/plans/<name>.md        (project-local, relative to cwd)

`<name>` is a one-word codename assigned via `iterate-run name next` — see /iterate-planner's "Named plans" for why (this project's own alphabetical sequence, a/b/c/…, drawing words from six compiled tables — animals, then minerals, cities, rivers, trees, stars — against one machine-wide "already used" set, so two unrelated projects never land on the same codename and no letter is ever skipped for want of a word). **If `iterate-run` isn't installed, stop and say so rather than inventing a name.** `./.claude/iterate/current` points at the **current** plan. **The plan file** below always means the plan being executed (resolved from `$1`'s name, or `current`, or the sole executing/only plan).

Each plan has a top-level `phase:` field:

- `phase: planned` — written by `/iterate-planner`, waiting for execution to start.
- `phase: executing` — execution is in flight (or has been; check `running:` for whether a run is currently live).

Two separate timestamps, don't conflate them: `Started:` is when the plan was **drafted** (set once by `/iterate-planner` or on a direct fresh-task run, kept forever). `Executing:` is when execution **actually began** (set once, by `/iterate`, at the exact moment `phase` first flips to `executing` — see the transition points below — and never touched again, including on resume). A plan drafted well ahead of when it's actually run needs both: `Started:` answers "when was this planned", `Executing:` answers "how long has this really been running" (where the plan report's elapsed clock starts).

**Legacy migration:** see /iterate-planner's "Named plans" section for the one-time `active.md` → `plans/<name>.md` migration procedure — identical here, do it silently on first touch rather than maintaining two copies of the same steps.

### Entry decisions on `/iterate`

Resolve in this order:

0. **`$1` is exactly "version"** (or "what version", "iterate version"): read the family version off DISK with `grep -m1 '^version:` `~/.claude/skills/iterate/SKILL.md'` — never from this skill's own frontmatter as you have it in context, which goes stale the moment the family is bumped and reinstalled while this session is open (confirmed live: a session answered `iterate family 5.4.0` ten minutes after 5.5.0 was installed). Then run `iterate-run version` and print its output verbatim — real installed binary, not a memory recall, works from any directory. Every iterate skill answers `version` identically because the family shares one number; `skillctl family iterate` shows the members and flags drift. If not found, report "iterate-run isn't installed — run `make install` in claudecodetricks." Then **stop**, no plan involved.
0.2. **`$1` starts with `pause` or `resume`** (optionally followed by a plan
name): an operator verb, not a launch — no keyword gate, no schedule, no picker.
Resolve the plan the way rule 1 does (the name if given, else `current`, else
the sole executing plan); with nothing executing, print `nothing running` and
stop.

   **`pause`** — stop at the next turn boundary and leave the state safe to walk
   away from:
   - If the binary reports a live owner, an assignment is in progress.
     Do not interrupt it: set the flag below and say `pausing — step <n>
     finishes, then nothing more runs`. That tick ends its turn as normal; the
     next one hits the guard in 0.5.
   - Set `status: paused: <UTC now> at step <n>/<m>` in the frontmatter.
     `phase: executing` stays — paused is a run state, not an ending.
   - Arm and cancel nothing: `status: paused` is what the stop hook reads, and
     it lets a paused plan's turn end (`external`: the OS tick's re-entry sees
     `status: paused` and exits). A plan whose `loop-mechanism:` names `/loop`
     or `cron <job-id>` has a session timer: cancel exactly that mechanism,
     verify, clear the field.
   - If binary status identifies a conductor-owned assignment, use its project ID and current config revision with `conductor pause --project ID --revision N --json`. Do not edit conductor state files or clean up resources owned by that assignment; the supervisor drains its checkpoint.
   - **Stop what the plan left running** — every entry in `## Running
     resources` still up, then the leak sweep — exactly as "Running resources"
     describes. This is the half of pause that gives the machine back: a
     paused plan whose VMs keep running has not paused anything that costs.
   - Commit loose work on the feature branch, as `/iterate-triage` does — a
     paused run is exactly the idle branch that loses work. A real message,
     never "wip".
   - Touch nothing else: not the branch, not the tree, not `running:`. Log one
     line — `paused by operator at step <n> — <k> files
     committed as <sha>, <j> resources stopped (<names>)` — and report the
     same line plus `resume with /iterate resume`.

   **`resume`** — remove `status: paused`, log `resumed by operator`, clear the
   conductor project through revision-checked `conductor resume` if this operator pause stopped it; if the binary owns it, return to its supervisor. Otherwise continue
   exactly as `/iterate <name>` does on an executing plan: re-check the branch,
   **start every resource pause stopped** (the `paused-by: pause` entries, in
   order, each verified up before the next), claim the plan again, pick up at the
   first unchecked step. `/iterate <name>` on a paused plan does the same — an
   explicit human invocation is a resume. A no-arg tick never is (0.5).

0.4. **`status: unblocked` clears on entry.** If the resolved plan carries
`status: unblocked` (a human cleared its blocker — see `/iterate-triage`),
remove that field before doing anything else and log one line naming what was
cleared. It is a queue signal, not a run state: leaving it set would keep the
plan cyan in the status line while it is actually executing, and would make the
conductor re-prioritise a plan it has already picked up.

0.5. **Re-entry guard — a terminal plan does not resume on a no-arg tick.** If `$1` is empty and the resolved executing plan has `status: blocked-on-operator` (or `status: awaiting-human-gate`, or `status: paused`) already set, AND nothing material has changed since it was written (no new user message addressing the blocker, no change to the gate's input files): this tick has no job. **First check for a session timer** (`loop-mechanism:` naming `/loop` or `cron <job-id>` — see "Continuation"): cancel exactly that mechanism, verify it is dead, clear the field, log one line `re-entry guard: killed leftover <mechanism>`, and exit. Otherwise **exit immediately and silently** — no status re-verification, no environment audits, no "handoff document" polishing, no re-asserting the wall. Confirmed live (civet): 13+ hours of once-a-minute timer ticks against an already-blocked plan, each manufacturing self-generated audit work because nothing told a resuming tick that "already terminal, nothing changed" means *stop*, not *find something to do*. A user-typed `/iterate <name>` (non-empty `$1`) bypasses this guard — an explicit human invocation IS a material change, so re-check the blocker for real then. For `status: paused` nothing else counts as material — not a new message, not a changed file; a paused plan stays paused until `/iterate resume` or `/iterate <name>` says otherwise.
1. **Resolve execution and readiness.** Inspect the canonical project's live owner through the binary. A live owner stops this entry and identifies the owning executor. With no live owner, an executing plan resumes only after graph admission and an atomic claim. For no arguments, apply rules 4–5 to all ready plans; `current` and an idle `phase: executing` do not reserve an executor. Honor the terminal re-entry guard before resuming a parked plan.
2. **`$1` names an existing plan**: read `iterate-run plan graph --json`. If the plan waits on a predecessor, is unknown, or has cyclic dependencies, report the named prerequisite or graph error and stop without changing the plan. A typed name obeys dependencies. Claim the ready plan through `iterate-run plan claim <name> --json` before changing phase, current, branch, or resources. The binary reads this session's identity from the environment; pass no PID. A busy result reports the live owner and stops. On success set `current`, transition planned to executing, set `Executing:` once, remove `status: queued`, and begin the run. Preserve `Executing:` on resume.
3. **`$1` is substantive task text** (a paragraph/steps, not a bare existing name): create a **new** plan, named via `iterate-run name next`, with `phase: executing`, **`Executing:` set to the same UTC timestamp as `Started:`**, set `current`, claim it, and begin. (This is the direct fresh-task path.)
4. **`$1` empty**: read `iterate-run plan graph --json` and select live, ready, non-release, non-RC plans. An idle project with exactly one ready plan launches it through rule 2, including a queued plan. Planned, staged, queued and idle executing states reserve no executor.

   **A typed `/iterate` is the user's instruction to run now.** Two things hold it: a live owner of the project (rule 1) and an unfinished `depends:` predecessor (rule 2). Nothing else does. Scheduling belongs to the Conductor alone: staging, `status: queued`, the nightly tick, Conductor automations, time windows and `./.claude/iterate/policy.md` never refuse or defer a typed launch, and the executor never reads `policy.md`. Never answer a bare `/iterate` with "it waits for the nightly tick" or ask the user to retype the plan name; launch the sole ready plan.
5. **Several ready plans**: list them in graph `position` order with letter, name and goal. Claim none and wait for the user's selection. With no ready plan, report the graph's waiting reasons and claim none.
6. **Neither `$1` nor any plan exists**: report "no plans yet — supply instructions or run /iterate-planner first" and stop. (Reporting is not the same as asking.)

Create `./.claude/iterate/` and `./.claude/iterate/plans/` if they don't exist.

## Continuation

A plan runs to a terminal state without a timer. The session's Stop hook, `iterate-run hook stop --continue`, runs every time a turn tries to end. While a plan this session claimed is executing, holds on nothing and has nothing in flight, the hook hands the turn back with an instruction to continue from the first unchecked step. The binary is the judge: it reads the plan file and the claim, never the conversation.

- **Arm nothing.** Never invoke `/loop`, never create a cron or a scheduled wakeup for a plan. At claim time set `loop-mechanism: stop-hook` unless the field already reads `external`.
- **A turn on an executing plan ends three ways only:**
  1. **A terminal state, released.** Write the status first (`status: done`, `blocked-on-operator: …`, `awaiting-human-gate: …`), then run `iterate-run plan release <name>`. It prints `released <name> terminal (<state>)`. A release that prints `not-terminal` ended nothing: the hook continues the turn and the plan is claimed again.
  2. **Work in flight elsewhere.** Dispatched teams still running end the turn by themselves: the hook counts the agents in flight and each completion starts the next turn. For anything else that reports later (a CI pipeline, a remote job), start a background command that exits when the result is in, run `iterate-run plan wait <name> --for "<what>" [--minutes <n>]`, and end the turn; the command's exit starts the next one. A wait holds the claim until it expires, 2 hours at most.
  3. **`status: paused`**, set by `/iterate pause`.
- **Do not release mid-run.** The claim stays held across a turn that ends on agents or a wait. A release is for a terminal state.
- **The hook stops insisting after 3 continued turns in a row with no tool call between them.** A session that will not work is not looped forever; the plan then reads as not driven.
- **`loop-mechanism: external`** identifies an external binary wakeup. A supervisor assignment follows the bounded entry above and returns its result; the binary decides subsequent work. A direct human whole-plan invocation follows its explicit scope without claiming the external scheduler's ownership.
- **A session timer on a plan is a leftover.** `loop-mechanism: /loop` or `loop-mechanism: cron <job-id>` means one is armed: cancel exactly that mechanism (`/loop` with no args, or `CronDelete <job-id>`), read the result, confirm it is dead, and clear the field. A `/loop` stop does not stop a cron.
- **What the hook cannot see:** a killed session, a turn that ends on an API error, and an Esc. The claim then reads as not driven once its evidence ages out, `iterate-run plan owner` names it, and `/iterate <name>` or the Conductor resumes from the plan file.

Esc interrupts a run at any time; `/iterate pause` stops it cleanly.

## Feature branch (one plan = one branch; all-green merges, and so does green-work-with-a-parked-feature)

Every plan in a git repo runs on its own feature branch — `branch: feature/<name>-<slug>` in the plan's frontmatter. **The planner names it but does not create it** (`branch-created: false`); the branch comes into existence here, at execution start, so that planning never moves the user off the default branch. All branch operations go through the **`feature-branch` skill** (`[skill: /feature-branch]`), never hand-rolled git.

**At execution start** (any transition to `phase: executing`, and on every resume entry):
- Plan has `branch:` with `branch-created: false` (or no such field, and the branch does not exist) → **create it now**: `/feature-branch start feature <plan-name>-<slug>`, then set `branch-created: true` in the plan file. This is the moment a plan stops being a document and starts being work, and it is the only place the branch is born. If the default branch has uncommitted work, let `/feature-branch start` carry it over.
- Plan has `branch:` that already exists → ensure it's checked out (`git rev-parse --abbrev-ref HEAD`; if not on it, check it out) before any step runs. All work — coordinator steps AND dispatched teams, which share the same working tree — happens on this branch. Teams never switch branches.
- Plan has no `branch:` but this IS a git repo (direct `/iterate <task>` fresh runs, pre-branch-era plans): **a plan has exactly one branch for its whole life, so derive the name once and never again.**

  1. **Look before creating.** `git branch --list 'feature/<plan-name>-*'`. If any branch already exists for this plan, **adopt it** — write it into `branch:` and check it out. Never create a second one because you cannot remember the first.
  2. **Write `branch:` to the plan file BEFORE creating the branch**, not after. The name must be on disk before anything can interrupt — a compaction, an API error, a killed session — because the only way a second branch gets created is the name being derivable but not recorded.
  3. Then `/feature-branch start feature <plan-name>-<slug>`. If the default branch has uncommitted work, let `/feature-branch start` carry it over.

  **Never re-derive the slug.** It comes from the goal, and the goal reads differently from inside step 2 than from inside step 9 — that is how one plan ends up with `feature/pigeon-cloud-setup-bug-monitor`, `feature/pigeon-portal-service-control` and `feature/pigeon-desktop-template-adapter`, three branches and three MRs for work that was always one unit. Confirmed live. If `branch:` is set, it is the answer; there is no second opinion to seek.
- Not a git repo → no branch anything; log `not a git repo — no feature branch` once and proceed. Every branch-related instruction in this file is a silent no-op for such plans.

**On all-green completion — the merge flow** (runs in Step 5's success path, BEFORE archiving):
1. **Commit the work yourself — the hook will not have.** The auto-commit hook snapshots to `refs/snapshots/` and never moves HEAD, so nothing it does is on the branch: any uncommitted work is still uncommitted. Stage and commit it with a real message describing what the plan actually did (the reasoning belongs in history, not only in the run log). `snapshots.py list` in the project shows anything a dead session left behind.
2. `/feature-branch finish` — pushes the branch and opens the PR/MR.
3. **Merge it.** An all-green plan is standing approval to land: `gh pr merge --squash --delete-branch` (or `glab mr merge` + branch deletion on GitLab). Then confirm you're back on the default branch, pulled, with the feature branch gone local + remote.
4. **Sweep the branches.** `/feature-branch cleanup` — the repo is at its starting point only here, back on the default branch with the plan's branch gone: every other local or remote branch already on main is deleted, a colleague's unmerged branch is kept, yours are reported with their drift, local main is fast-forwarded to origin. Quote its `summary` line and any `drifted`, `stale`, `ahead` or `diverged` line in the success summary. It runs on every merged ending, the landing-test merge included; a not-merged ending skips it, because that branch is preserved on purpose.
5. Report the merge in the success summary: PR URL, merge commit, branch deleted, sweep summary. Append the PR and the merge to the run record as `delivery.observed` events (see "Run record").
6. **If the merge itself fails** (conflicts with a moved main, required CI checks, protected-branch rules): the PLAN is still complete — don't un-archive, don't count it as a failed validation, don't retry-loop the merge. Report success WITH a plainly-flagged exception: "⚠ plan complete but NOT merged — PR <url> open, blocked by <reason>; branch `<branch>` preserved." Resolving that is the user's call.

## Running resources — the ledger (what this plan has left running on the machine)

A plan starts things that outlive the step that started them: a VM or
container (`izmachine`, `lume`, `limactl`, `incus`, `docker`, `tart`, `utmctl`),
a server or watcher put in the background, a launchd agent, a fixture stack.
Every one of them costs CPU and memory *after* the step is checked off, and a
newcorder plan left a 4-CPU macOS VM up for days because nothing wrote down
that it existed. **The ledger is that writing-down**, and it is what `pause`,
`kill`, and every ending act on.

**Record at start, in the plan file, under `## Running resources`** — the
moment the thing is up, before the step continues:

```
- vm seal-ui (lume) · step 7 · scratch · stop: izmachine direct stop seal-ui · start: izmachine direct start seal-ui
- ctr symmail-fixture-dovecot (docker) · step 3 · scratch · stop: docker stop symmail-fixture-dovecot · start: docker start symmail-fixture-dovecot
- proc dev-server pid 48122 · step 9 · scratch · stop: kill 48122 · start: make serve &
- launchd com.x85446.iterate-run-serve · step 9 · deliverable · stop: launchctl bootout gui/$(id -u)/com.x85446.iterate-run-serve · start: make serve-install
```

One line each: kind and name (provider in parentheses), the step, **`scratch`
or `deliverable`**, and the exact stop and start commands. The stop command
stops — never destroys: a VM's disk, a container's filesystem, a launchd
plist all survive so `start` brings the same thing back. `scratch` is the
default; `deliverable` is only for something the plan exists to leave running
(the always-on dashboard, a daemon a step installs). **A team records its own
in its log** under the same heading, and the coordinator folds them into the
plan's ledger at every merge or poll — a resource only a team knows about is
one nothing can stop.

**What acts on it:**

- **`pause`** stops every ledger entry still running and marks each
  `· paused-by: pause`. Then it sweeps for leaks: `izmachine list` (plus
  `docker ps`, `launchctl list | grep <project>` where relevant) against the
  names in this plan, this project's other plans, and its `archive/` — a guest
  named in any of those is this project's, and it is stopped too, logged as
  `leak from <plan>`. Anything running that no plan of this project names is
  **listed, never touched**: `also running, not this project's: seal-ui (lume),
  family-chat (incus) — izmachine direct stop <name> if you want it down`.
- **`resume`** runs the `start` command of every entry marked `paused-by:
  pause`, in ledger order, verifies each is up (`izmachine direct status`,
  `docker ps`, `pgrep`), clears the mark, and only then continues. Leaks stay
  down.
- **Every ending** — success, landing, gate, blocked, stuck — **stops every
  `scratch` entry still running** and says so in the report. A parked plan
  with a VM burning four cores for a day is the failure this exists to
  prevent; the `start` command is in the file and brings it back in seconds
  if the operator needs it to unblock. `deliverable` entries stay up and are
  named in the report.
- **`/iterate-conductor kill`** stops `scratch` entries the same way — halting
  the plan and leaving its VMs running would keep the machine exactly as
  unusable as before.

## Run record — append what only the executor observes

`iterate-run` keeps one durable run record per execution, shared with the
Conductor; the plan report reads progress, evidence, rework, time and delivery
from it. Hooks already record sessions, agents, plan-file state, CLI ownership
and blockers. Attempts, validation evidence, the merge and the archive are
known only to the executor, so it appends them as they happen, one JSON event
on stdin per call, from the project directory:

```bash
echo '<event>' | iterate-run record append --plan <name> --type <type>
```

| When | `--type` | Event |
|---|---|---|
| a step's validation cycle begins | `attempt.started` | `{"requirement":N,"attempt":K,"attempt_info":{"kind":"validation"}}` |
| that cycle is assessed | `attempt.finished` | same identity, `"attempt_info":{"kind":"validation","outcome":"passed\|failed\|retry\|blocked\|partial\|interrupted","reason":"<one line>"}` |
| each command a validation runs | `evidence.observed` | `{"requirement":N,"attempt":K,"evidence":{"result":"passed\|failed","command":"<cmd>","exit_status":E,"revision":"<git rev-parse HEAD>","artifact_path":"<path, when one exists>","summary":"<one line>"}}` |
| the PR opens, then merges | `delivery.observed` | `{"delivery":{"stage":"pr\|merge","result":"opened\|merged","ref":"<PR url>","revision":"<merge commit>"}}` |
| the plan file has moved to `archive/` | `run.lifecycle` | `{"lifecycle":{"state":"archived","archive_file":"<archive filename>"}}` |

`K` counts that step's validation cycles from 1, so a retry is attempt 2. A
team adds `"team":"<team>"` to each event. Append only what was observed: a
checked box is not evidence, and a figure nobody measured stays out. A failed
append is one Status/Log line and never stops the run; the report shows the gap
as unknown.

## Changelog (drafted while working, published once at the end)

Every plan produces two changelog entries in the project root — the git-worthy distillation of the run (plan files themselves stay local):

- **`CHANGELOG.md`** — technical, [Keep a Changelog](https://keepachangelog.com) convention: prepend `## [<plan-name>] - YYYY-MM-DD` with `### Added` / `### Changed` / `### Fixed` / `### Removed` / `### Security` subsections, one terse line per change, PR/issue refs allowed. Developer audience.
- **`RELEASES.md`** — product-level, marketing style: prepend `## YYYY-MM-DD — <plain-English title>` with **New** / **Improved** / **Fixed** labels. Written for someone who uses the product and has never seen the code: benefit-first ("You can now…"), no jargon, no file paths, no superlatives. Refactors, tests, tooling, and internal plumbing are omitted entirely — if nothing user-visible shipped, write the one honest line "Internal improvements only" rather than dressing plumbing up as features.

**Drafting (during execution — coordinator only, never teams):** every time you check off a step or merge a team's `TEAM DONE`, append one line to the plan file's `## Changelog draft` section while context is hot: `- [added|changed|fixed|removed|security|internal] <what changed, product-level phrasing> (step N)`. One line per real change — skip steps that produced no change (pure verification, research recorded elsewhere). This is cheap, crash-safe raw material, not published prose.

**Publishing (once, in Step 5's success path, BEFORE `/feature-branch finish`) — a real final sweep, not a copy-paste of the draft.** The draft is a working journal and can contain several intermediate descriptions of one feature. Two mandatory passes produce the final account:

1. **Consolidate — describe what LANDED, not the journey.** Group draft lines by the actual feature/fix they belong to (not by step number — one feature often spans several steps and re-attempts). Each group becomes ONE line describing the final, as-merged state. Lines describing superseded intermediate states, reverted work, or fix-of-my-own-earlier-line are folded away entirely — the reader gets the net change, never the churn. (Rewrites that ship nothing net = no line.)
2. **Validate — every published claim must be true of the final tree.** For each consolidated line, confirm it's backed by a green validation (or directly observable in the final state: file exists, endpoint responds, behavior demonstrated). A draft line whose feature was later cut, disabled, or left broken does NOT publish — drafts record intent at check-off time; only the sweep confirms survival. When in doubt, re-check the thing itself, not the draft.

Then format: drop `internal`-tagged lines from `RELEASES.md` (they stay in `CHANGELOG.md` under Changed), create either file with a standard header if missing, prepend, never rewrite old entries. The git-committer hook (or a manual commit) lands them on the plan's branch so they merge with the work in the same PR — that's the point: the changelog IS the reviewable summary of the branch, so a wrong claim in it is a review-poisoning bug, same severity as a false validation.

**On not-all-green endings** (close, roll — see `/iterate-planner`'s ops): the draft section is the honest partial record — close publishes it flagged as partial; roll carries it forward to the successor plan (same branch, so the eventual merge publishes the whole accumulated story). Blocked/stuck plans just keep their draft in the plan file until resumed.

**Never merge an incomplete plan.** Blocked, stuck, closed-by-order, rolled-forward — in every not-all-green ending the branch stays unmerged, and **every such report must say so explicitly** (the ⚠-line naming the branch and the open/unopened PR). The user may then: fix the gaps interactively and `/iterate` again (normal resume — merge happens when it finally goes all-green); order "close the plan" or "roll it to a new plan" (route those to `/iterate-planner`'s close/roll ops — roll keeps the SAME branch); or explicitly order a merge anyway ("merge it", "merge what we have") — an explicit order is the one thing that overrides the all-green requirement: run the merge flow above and continue with whatever else they asked.

## Concurrency lock

The binary owns execution admission and lease reconciliation. Before whole-plan edits, run `iterate-run plan reconcile <name> --json`, then `iterate-run plan claim <name> --json`. A claim checks every live project owner and the dependency graph atomically, and binds the plan to this session: the binary reads the session identity from the environment, so pass no PID. The same session claims its plan again freely; a later turn of the coordinator is the same coordinator.

**A claim is live while its session can still advance the plan.** The runtime's hooks report this session's tool calls, the agents it has in flight and the end of its turn, and that is the evidence. A process that is still running proves nothing, and neither does a heartbeat. An owned child that outlives its coordinator still excludes another executor and is reported apart from it. `iterate-run plan owner [<name>] [--json]` prints every claim: `driven` or `not driven`, the state (`coordinating`, `waiting`, `turn-ended`, `interrupted`, `idle`, `process-gone`, `unverified`), the latest evidence with its age, a surviving child, and the next action.

The plan key block carries `owner:`, `owner-session:`, `owner-pid:`, `owner-start:`, `heartbeat:` and `running:`; the binary also retains an owned child's identity. Only the session that holds a claim can heartbeat it, attach a child to it, declare a wait on it or release it, so a helper that outlives its coordinator cannot keep a claim alive or clear a successor's. Never start a helper that calls `plan heartbeat` in a loop. A claim nobody is driving is reconciled by the binary; checkpoint evidence remains available for diagnosis and uncertain side effects require reconciliation before replay. Never delete lease files or edit ownership fields by hand.

If `checkpoint-reconciliation:` requires inspection, diagnose the retained source
and observed effects before executing an unchecked step. Never replay an ambiguous
delivery checkpoint. Clear that marker only after concrete evidence establishes
which side effects completed and which work remains; record that evidence in the
plan log. This diagnosis is work under the claim, separate from ownership.

**A resumed turn collects before it dispatches.** On every entry to a teamed plan after an interruption, read each `in-progress` team's scoped log first: a terminal line is merged once, its steps checked and its row set, before any team is dispatched. Then dispatch what is ready.

At every step and validation boundary run `iterate-run plan heartbeat <name> --json`. On a terminal state run `iterate-run plan release <name> --json` after the status is written (see "Continuation"). The plan's phase, queue approval and release/RC authorization are separate from concurrency.

## Team dispatch (parallel execution on teamed plans)

Most plans are flat — no `## Teams` section — and execute exactly as described below in "Execute the steps": one agent, one step at a time, in order. **Nothing in this section changes that path.** Team dispatch only activates when the plan file has `teamed: true` and a non-empty `## Teams` table (written by `/iterate-planner`'s teamify operation — see its SKILL.md for the table schema: Team / Steps / Focus / Depends on / Agent).

When a plan IS teamed, on each `/iterate` entry (fresh dispatch, a background-completion notification, or a resumed turn):

1. **Compute readiness.** A team is *ready* if every team named in its `Depends on` column has `Status: done` in its own row. `/iterate-planner` writes every row with `Status: pending` at teamify/auto-classify time — **that Status cell is the one thing `/iterate` is allowed to update** in the Teams table (`pending` → `in-progress` → `done` / `blocked (<reason>)`); never touch Team/Steps/Focus/Depends on/Agent, and never add or remove a row — that's `/iterate-planner`'s side of the table. Teams with no unmet dependencies and no prior dispatch are ready immediately.
2. **Unassigned steps** (step numbers not listed under any team) belong to the coordinator — that's you, the top-level `/iterate` turn. Execute them yourself, serially, following the normal "Execute the steps" procedure, at whatever point their step numbers fall relative to team dependencies (before dispatching teams that depend on them, interleaved otherwise).
3. **Dispatch every currently-ready, not-yet-dispatched team in ONE Agent tool call** — one `tool_use` block per team, launched together so they run concurrently. **Pass each team's `Model` cell from the Teams table as that dispatch's `model`**, verbatim — the plan already decided the tier from the work (see `/iterate-planner` rule 30), so this is a pass-through, never a judgment you re-make here. A team whose row has no `Model` cell inherits, and that is worth one Status/Log line: an unstamped team is a planning gap, not a default. Each is `run_in_background: true` (the default) — do not block this turn waiting on them. Set that row's `Status` to `in-progress` immediately on dispatch, so a status report never has to say just "still going" — it can say *which* teams are running.
4. **Each team's Agent prompt must be fully self-contained** (a fresh subagent has no memory of this conversation or this plan file beyond what you put in the prompt). Include, verbatim:
   - **Its identity, as its own labeled statement — not something to infer from a file path.** State it plainly: "You are team: `<team-name>` (from this plan's Teams table). Your log file MUST be exactly `./.claude/iterate/plans/<name>.teams/<team-name>.log.md` — do not rename yourself, even if you'd naturally describe your own work differently." Confirmed live: a dispatched team named its own log file after its own description of the work instead of the Teams-table name (`app-macos` instead of `gui`) — the identity had only ever been implicit, embedded inside a path string it was told to write to, never stated as its own fact.
   - The plan's Goal.
   - This team's Steps + Validations (the exact Na/Nb pairs it owns — nothing from other teams), **including each step's `[skill: /x]` tag, plus this instruction verbatim: "A step's `[skill: /x]` tag is binding — invoke that skill for that step's work; do not substitute ad-hoc shell for work a tagged skill governs. `[skill: none]` steps are yours to do directly."**
   - The plan's global Constraints — **including any known baseline duration for a specific operation** that `/iterate-planner` folded in from the oracle (e.g., "compiling X normally completes in under 60s") — see "Know the baseline, don't guess it" below. If a Constraint gives a real number, that's the team's expectation, not something to estimate.
   - **The plan's feature branch, stated plainly:** "All work happens on the already-checked-out branch `<branch>` — never switch branches, never create one, never merge or push. Branch lifecycle belongs to the coordinator." (Teams share the coordinator's working tree; a team switching branches mid-run would yank every other team's files out from under it.)
   - **If this team's Steps depend on a remote/access-gated resource** — an SSH host, API key, database, or gated URL, per an `Access:` Constraint or a `[skill: /accounts]`-tagged step — that step must be this team's own first action, run for real before anything else: the exact capability its later steps need, not bare connectivity. A team that starts polling/waiting on a remote resource without first confirming it can observe that resource's actual state is not making progress, it's guessing — see "Access verification" above for the full failure-handling protocol (self-heal via `/accounts`, then an immediate operator-wall report if that can't fix it, never a silent wait-and-hope).
   - **The team writes ONLY to its own scoped log file (named above), never to the main plan file.** This is what makes concurrent dispatch safe: N subagents never touch the same file, so there's no write race for the coordinator to worry about.
   - **Mandatory progress checkins, real content, real tooling — not a guess.** Run any operation likely to take more than ~1 minute through `iterate-run` instead of invoking it bare: `iterate-run run --plan <plan> --team <team> --unit <step-id> -- <command...>`. It wraps the command, tees its output, ticks a heartbeat every 10s, and — critically — makes the *wake-up* decision itself: it stays silent on its own stdout for routine ticks, and only prints when something is actually worth reacting to (`ALERT stalled ...` after 6 quiet ticks / 60s of genuine inactivity, `RESUMED ...`, `DONE ... exit=0`, `FAILED ... exit=<code>`). Relay whatever `iterate-run` reports into your own outward checkin log at least once a minute — that's real observability, not a paraphrase. **If you are writing a new script/tool as part of this step** (not just invoking an existing one), have it emit `##ITERATE-PROGRESS## {"done":N,"total":M,"message":"..."}` lines as it works (a line per item or per batch) — `iterate-run` parses that exactly, instead of guessing at arbitrary output; a silent loop over thousands of items is exactly the black-box case this exists to prevent. If a Constraint carries a known duration for this exact operation (see "Know the baseline" below), that's real evidence — trust it over `iterate-run`'s own generic stall window. The team must also log a line every time it finishes a step, and `iterate-run status` (run from any directory, no plan file parsing needed) is always available as an independent cross-check of current state — yours or any other team's.
   - **Structured per-validation reporting, not just a final summary.** As each numbered Validation (Nb) is actually assessed — not reconstructed retroactively at the end — append a line to this team's own log: `##ITERATE-VALIDATION## {"step":N,"status":"met|partial|not-met","note":"one line, specific"}`. `met` = the validation's own wording is satisfied in full. `partial` = some of it is proven and the rest is either infeasible as written or genuinely not yet attempted — say which, specifically, in the note (e.g. "file push/pull and SSH login both proven; utmctl exec cannot return output on this host, no invocation satisfies that clause"). `not-met` = attempted and failed, or not yet attempted at all. This is what lets anything reading the plan — a dashboard, a status check, the next agent — see real per-step state instead of one blanket team-level status; a team can be `in-progress` overall while several of its own validations are already `met`.
   - A condensed restatement of `/iterate`'s own non-negotiable execution rules (see "Rules" below) — never ask a question, Nb is the contract and Na is a hint, pick the most reasonable default and log it, validation must exercise the system not just read code, 5-cycle cap per failing check, pre-existing breakage isn't a blocker, "more of the same shape" is never a stop reason.
   - **Record every VM, container, background process, or agent the team starts** under a `## Running resources` heading in its own log, in the ledger's one-line shape (see "Running resources") — the moment it is up, with the exact stop and start commands. The coordinator folds these into the plan's ledger; a team that starts something and does not write it down has hidden a cost nothing can stop.
   - **Append its attempts and validation evidence to the run record** as "Run record" describes, each event carrying `"team":"<team-name>"`.
   - **Scratch files go under the session scratchpad directory (`$TMPDIR` when the session names none), never in the repository.** An archive, a sync staging tree, captured output or any other file the team makes for its own use is written there, not at the repository root and not under any tracked path. The team's only writes inside the repository are its own log and the files its steps deliver. Teams share the coordinator's working tree: a stray file shows in every team's `git status`, and a coordinator `git add` commits it.
   - The instruction to end its log file with exactly one terminal line when finished: `TEAM DONE: <one-line summary>` or `TEAM BLOCKED: <specific reason + what's needed>`. **The team writes that line before it reports completion in any form**: a check-in reply, a message to the coordinator, or its final result. The coordinator judges a team by its log, so a team that says "complete" while its log has no terminal line reads as overdue.
   - Name the Agent call `<plan-name>-<team-name>` (e.g. `owl-database`) — this name is how you'll recognize which team a completion notification belongs to, and how you address it later if you need to check on it before re-dispatching (see step 6).
5. **Log the dispatch** in the main plan file's Status/Log: `dispatched teams: <names> (background, in progress)`. Update heartbeat, end the turn.
6. **Merge as soon as you know, not just on a poll.** Two ways you find out a team is done:
   - **Primary: the automatic background-completion notification.** When a dispatched team's Agent call finishes, you get notified directly — the notification starts your next turn. Merge it right then: same steps as below.
   - **Fallback: a watchdog turn.** Before ending a turn with teams in flight, start one background `sleep 600` (`run_in_background`); its exit starts a turn even when no team has reported, and it is restarted while teams remain outstanding. That bounds how long a hung team or a missed notification (session restart, harness hiccup) goes unnoticed. On every turn that starts with teams outstanding, check every outstanding team's (dispatched, not yet merged) scoped log file against three tiers, not two — silence up to a large threshold is not "nothing to do":
     - **Fresh** (a write within the last ~2 minutes, matching the team's own mandated ≤1-minute checkin cadence plus a small buffer — or, if the last line was a "starting: X, expect ~Nm" announcement backed by a real Constraint number, still within that N) → on track. Leave it, don't act.
     - **Overdue** (past the Fresh window, no terminal line) → **don't wait passively — ping it.** Send a lightweight status-check message by its dispatch name (`<plan-name>-<team-name>`) asking it to report progress. This is cheap (a heartbeat costs nothing) and catches a problem — or confirms a long operation is legitimately still running — well before it becomes a big silent gap. **A known baseline makes this sharper, not just faster:** if the last log line says "starting: run compile, expect ~60s" (a real Constraint-backed number) and it's now been 5 minutes, that's a strong, specific signal something's actually wrong — ping immediately, don't wait for a generic timer. Without a known baseline, ~10 minutes of total silence is the outer bound before pinging. If it responds, or the log gets a fresh write, treat it as fine and don't escalate further this tick. **If it answers that its work is finished and its log has no terminal line, ask it to write the line.** That team is done, not Stale, and is never re-dispatched.
     - **Stale** (a ping was already sent in a prior tick, and several minutes have passed with still no response and no fresh log write) → now, and only now, treat it as dead. Side-effecting work (writes, migrations, deploys) can't safely run twice — a second agent doing the same work could double-apply a change the first one already made, or corrupt a resource under concurrent access — so this tier is strictly downstream of Overdue, never a standalone timer of its own. Log "team `<name>` unresponsive after ping, treating as dead, re-dispatching" and dispatch a fresh one.
     - `TEAM DONE` / `TEAM BLOCKED` present → **merge**: fold any `## Running resources` lines from the team's log into the plan's ledger (on every poll, not only at the end — a team mid-flight has already started its VM), then copy the team's log content into the main plan file under a `### Team: <name>` heading in Decisions log / Status-Log, check off that team's step numbers in the main `## Steps` checklist, append one `## Changelog draft` line per real change the team shipped (from its log — see "Changelog" above), and set that row's `Status` cell to `done` or `blocked (<reason>)` — the only cell you touch in the Teams table. This merge is the ONLY thing that writes team content into the shared plan file, and only the coordinator does it — never a team subagent.
7. **Newly-ready teams** (all their dependencies just flipped to `Status: done`) get dispatched immediately after merging — right then, in the same turn, not a later one.
8. **Full-plan validation** (the "Validate" step below) only runs once every team AND every unassigned step is `Status: done`. Some teams done, others still in flight: merge what returned, dispatch what is ready, then the turn may end. The stop hook sees the agents in flight and lets it, the claim stays held, and each completion starts the next turn (see "Continuation"). This is not a status-check menu.
9. **One blocked team does not block independent teams** — exactly like the existing "one blocked outcome does NOT block other outcomes" rule, just scoped to teams instead of goal-outcomes. Only report a hard stop when EVERY team (and every unassigned step) is either done or blocked, with at least one blocked — aggregate the blockers from each `TEAM BLOCKED` line into the single stuck-report (see "Report and either complete or stop" below).
10. **Any status report on a teamed plan (mid-run, when the user checks in, or an optional line at dispatch/merge time) must be structured, not "still going."** For every team currently `in-progress`, report: last log update (age), which steps are done vs. the one in flight, and a one-line gist of what's happening right now (pull it straight from the team's latest progress line — don't paraphrase into vagueness). **Explicitly flag any team in the Overdue tier or beyond** (see "Team dispatch" step 6) as `checking in` rather than silently folding it into the same bucket as a team that's actively logging on schedule — the whole point of the tiered staleness check is that quiet-but-under-some-large-threshold is not the same as "nothing to report." This is what makes team dispatch transparent and accountable instead of a silent black box between merges. Example shape:
    ```
    data — updated 1m ago, steps 3-5 done, step 6 in progress (FFVI link-group sweep)
    ui — updated 6m ago (checking in), steps 1-3 done, last seen: redeploying to re-verify a fix
    ```
    This is a report of real state pulled from the logs, not a status-check decision menu — it doesn't ask the user anything, it just tells them what's true right now. Producing it costs nothing extra: you already read these logs to check for terminal lines.

### Know the baseline, don't guess it

A fresh subagent has no memory of how long anything in this project normally takes — a compile that's run 5000 times and always finishes under 60 seconds looks, to a subagent seeing it for the first time, exactly like an unknown quantity that could reasonably take 10 minutes. That gap is what makes generic timers weak: they're either too loose for something normally fast (real problems hide inside the slack) or too tight for something normally slow (false alarms).

The fix is real data, not a better guess: if `./.claude/data/oracle.md` (or the global oracle) has a known duration for a specific operation — a build, a migration, a deploy step — `/iterate-planner`'s oracle merge (see its SKILL.md) folds it into that step's Constraints as a concrete number, e.g. `Context: the app-build compile normally completes in under 60s (even faster on a warm cache).` That Constraint flows into the team's prompt verbatim (item 4 above), so the team's pre-announcement line uses the real number instead of inventing one, and the coordinator's Overdue check compares against it directly instead of falling back to the generic window.

**When a team hits a real, unexplained deviation from a known baseline** (the compile that always takes under a minute is still running at 10x that with no error), that's a strong signal to actively investigate right then — check the process, look for a hang, don't just keep waiting — not something to shrug off because it's still short of some generic ceiling. It's also exactly the kind of fact worth an `/oracle harvest` at the end of the run, win or lose: either "confirmed: still under 60s" (reinforcing the baseline) or "found: now regularly takes N minutes because of X" (updating it) are both worth capturing so the next run starts smarter than this one did.

### Access verification — never wait on what you can't observe

A step or team can look busy while accomplishing nothing if it starts waiting on a remote resource — an SSH host, a VM build, a deploy pipeline — without ever confirming it can actually observe that resource's real state. This is a distinct failure mode from an ordinary blocked validation: nothing fails loudly, because there was never a real check running in the first place, just a hope that one would materialize. (Confirmed real case: a run driving an incus VM build over `ssh cypressLinux` sat "in progress" for a long stretch; the actual problem was it had never confirmed it could read that VM's build status from that host at all.)

**The rule:** before entering any wait-and-poll loop against a remote target (SSH host, API, deploy status, VM/container build), run ONE real probe of the exact capability you're about to depend on — not bare reachability, the actual operation (not `ssh host true`, but `ssh host '<the real status-check command>'` returning real, sensible output). A plan built by `/iterate-planner` already has this as an explicit `[skill: /accounts]`-tagged step at the front of whichever scope needs it (see its "Access preflight scan"); a direct `/iterate <task>` run inserts it itself in Step 1.6 above. Either way, only after that probe succeeds does the wait loop begin.

**On probe failure — iterate with the owner, don't just report and stop:**
1. Try self-heal via the `accounts` skill first (`[skill: /accounts]`) — it already handles the common self-service cases (KeePassXC locked and emptying ssh-agent, no identities loaded, a wrong Host alias, an expired-but-refreshable token). This IS the "alternative approach" rule 11 already allows for any step whose Na mechanism fails — try it before treating this as a hard wall.
2. If `/accounts` resolves it, log the fix in the Decisions log and proceed — it was never a human-only wall, just a fixable state.
3. Before any wall, read `docs/environment.md` when it exists (`/product` stage 9, the proven inventory). A need it lists `ready` whose probe fails is drift: re-run the row's own Proof after the self-heal, and report with the row's recorded location. A need it lists `operator:` is a known wall, and the stuck report quotes the row's act verbatim. A need it does not list is reported with `env gap: <need>`, so stage 9 gains the row. Then, if `/accounts` reports it genuinely needs the user — a brand-new credential/API key to generate, a new SSH key to authorize on the remote side, an account that doesn't exist yet, a physical/MFA action — this is exactly the existing "wall only a human can clear" stuck condition (see Step 5's stuck-report shape below). Report it **immediately**, do not burn the 5-cycle cap first (there is nothing to retry — the access genuinely doesn't exist yet), and phrase the ask as one crisp, actionable request naming exactly what's needed (the credential type, where it goes, or the exact command the user needs to run). The user re-invokes `/iterate` the instant it's supplied, which resumes from state exactly like any other blocker — this is the "iterate with the owner to get access" loop, not a dead stop.
4. **Never proceed past a failed probe to start the wait loop anyway, hoping it resolves.** A step or team whose access probe hasn't passed does not get to move on to its next step — same treatment as any other unmet Nb. Independent steps/teams that don't need this particular access proceed normally per rule 16 (one blocked outcome doesn't block others).

### Chain plans — the resume loop

A plan with `Chain:` constraints builds a chain: an installer, an upgrader, a builder, any program that runs ordered stages against a target. `/iterate-planner-chain` wrote its six pairs (harness, write, debug pass, re-verify, clean pass, confirmation pass), and they run as written, in order. The loop is the method: rule 11's "Na is a hint" covers how a stage gets fixed, never the order of the passes or where a run starts.

Rerunning from stage 1 after every fix costs 1+2+…+N stage runs to find N errors. Resuming at the failed stage costs 2N. That difference is days on a 30-stage installer.

- **Write, then run.** The write step finishes every stage before the first run. Never run the chain stage by stage while writing it.
- **Lint before every run.** The language's syntax check, its analyzer and the chain's `--dry-run` cost seconds, and a pass costs minutes.
- **Debug pass: resume, never restart.** Run once from `clean`. At the first error: name the stage, fix the cause in the chain's code and commit it, restore the checkpoint taken before that stage, and resume there (`--from <stage>`). Checkpoint after every green stage. Continue to the last stage. A fix that exists only on the target is not a fix.
- **A stage that cannot be re-entered** (no checkpoint precedes it, or it is irreversible on the target): fix the code, repair the target by hand to the state the stage leaves, log `hand-fixed: stage <n> — <what>`, and resume at the next stage.
- **Re-verify in parallel.** Every stage the debug pass fixed or hand-fixed runs alone (`--only <stage>`) on a clone of its predecessor's checkpoint. Launch the clones in one batch, each through `iterate-run run`. Fix what fails and run that stage again.
- **Clean pass.** Restore `clean` and run stage 1 to the last stage with no intervention. An error goes back through the debug loop at that stage, and the pass starts again from `clean`. The pass is green on one full run with zero errors and zero hand-fixes, followed by a second run on the finished target that exits 0 and changes nothing.
- **Confirmation pass.** Restore `clean` and run the chain once more as its user runs it: the shipped command, the download cache off, no checkpoints. An error returns to the clean pass.
- **The cycle cap counts one stage failing the same way.** Rule 7's five cycles apply to one stage that still fails with the same error after five fixes. A debug pass that finds thirty errors in thirty stages is thirty fixes and zero cycles, and a clean pass that restarts after a fix is the loop working.
- **A pass is machine time, not a test.** It runs through `iterate-run run` at whatever length the chain takes. The long-running-test rule covers the chain's test cases and never its passes (rule 32).
- **The harness is scratch.** The target guest, its checkpoints, the clones and the download cache go in `## Running resources` as `scratch`. The chain's code, config and shipped artifact never reference them.
- **Log every failure** in Status/Log as `stage <n>: <error> → <fix commit>`. The count of those lines and of `hand-fixed:` lines is what each pass's validation reads.

A direct `/iterate <task>` run whose task is a chain gets the same block: before Step 2 writes the state file, invoke the Skill tool with `iterate-planner-chain` and the task, and write the six pairs and the `Chain:` constraints it returns.

## Steps

### 1. Parse the instructions

From $1, extract:

- **Goal** — one sentence paraphrase of what the user wants.
- **Numbered steps** — their explicit task list (preserve the user's numbering).
- **Validation criteria** — anything they marked as "validate", "success when", "done when", "before moving on". These are the gate; never declare success without checking them.
- **Constraints** — explicit "don't do X", "must use Y", "always Z" rules.

If the user's instructions are vague, **paraphrase the most reasonable interpretation** into the steps section yourself. Do not ask. Log the interpretation in the Status section so the user can see it if they want.

### 1.5. Oracle fallback (for direct /iterate invocations without /iterate-planner)

If you reached this step via a fresh `/iterate <task>` (i.e. `$1` non-empty, no prior planning happened):

- Build the oracle buzzword index by reading the **index sections** of both stores:
  - Project: `./.claude/data/oracle.md`
  - Global: `~/.claude/skills/oracle/known.md`
- Scan your interpreted task (Goal + Steps + the user's `$1`) for buzzword matches against the index. Case-insensitive substring; allow plural / verb forms.
- For each matched buzzword, read its full 5W+H entry from the right store (project wins on conflict).
- Fold the entry into Steps / Validations / Constraints using the same rules as `/iterate-planner`:
  - **How** → new Steps + paired interactive Validations.
  - **Where** → Constraints with `Context:` prefix.
  - **When** (when-not-to-use) → Constraints.
  - **Who** (operator-specific actions) → Constraints.
- Log each folded buzzword in the Decisions log: `oracle: matched "<buzzword>" → added N steps, M constraints`.
- If no buzzwords match: log `oracle: no matches in [list of stores read]`. Don't pad with irrelevant entries.
- If `planner: iterate-planner` is set in the state file (the plan was built oracle-aware already), **skip this entire step** — trust the existing plan.

If neither oracle store exists, skip silently.

### 1.6. Access preflight (fallback for direct invocations)

If `planner: iterate-planner` is set in the state file, trust that the plan's access-check steps (tagged `[skill: /accounts]`, front of whichever scope needs them) were already inserted at planning time — skip re-scanning, same as the oracle fallback rule above.

Otherwise (a fresh `/iterate <task>` with no prior planning, OR a plan that references an SSH host / remote machine / API key / credential / gated URL in its Steps or Constraints with no matching `[skill: /accounts]` step already covering it): run the same scan `/iterate-planner` runs (see its SKILL.md, "Access preflight scan") over the interpreted Goal + Steps + Constraints, and insert the resulting verification step(s) at the very front of the Steps list — or, on a teamed plan, the front of whichever team's own Steps actually reference that dependency — before writing the state file in Step 2. Add the matching `Access:` Constraint per dependency found. If nothing was found, note `access: no external dependencies detected` in the Decisions log and move on — most direct-task runs touch only local files.

### 2. Write the state file

Write `./.claude/iterate/plans/<name>.md` (name from `iterate-run name next` for a direct fresh-task run; keep the existing name when transitioning a planned plan) with this schema:

```markdown
# Iterate Task — <short title>

name: <codename>
Started: <UTC timestamp>
Executing: <UTC timestamp>     # same instant as Started: on this direct fresh-task path — set once, never touch again
CWD: <pwd at first invocation>
phase: executing
executor-version: <version>    # this skill's own frontmatter `version:` — stamped when phase first flips to executing; on resume by a DIFFERENT version, leave it and add a Status/Log line "resumed by executor <version>"
harness: claude-code           # this direct fresh-task path has no planner run — you're creating the plan file yourself, on Claude Code, so stamp it here. On a plan transitioning from `phase: planned`, this field already exists (written by whichever harness's planner created it) — leave it exactly as found, same as `branch:` and `planner-version:`; never overwrite it with the executor's own harness.
running: <UTC timestamp>       # binary-owned; refresh with plan heartbeat
branch: feature/<name>-<slug>  # the plan's feature branch (omit when not a git repo) — see "Feature branch" above
loop-mechanism: stop-hook      # what carries the run across turn ends. "stop-hook" = the session's Stop hook continues the turn while the plan is runnable; "external" = a binary scheduler drives the plan. This skill arms no timer
status: paused: <UTC> at step <n>/<m>  # set by `/iterate pause`; no-arg ticks exit; cleared by `/iterate resume` or an explicit `/iterate <name>`
human-gate: <step N>           # only when the plan marks a terminal human-decision step (written by /iterate-planner) — see Step 5's human-gate path

## Goal
<one sentence>

## Steps
- [ ] 1. <step>
- [ ] 2. <step>
...

## Validation
- [ ] 1. <criterion>           # paired 1:1 with Steps by index
- [ ] 2. <criterion>
...

**The checkbox is the format, in this file and in one written by
`/iterate-planner`.** It is the only place in a plan where progress lives —
you check a step off when its validation passes, and triage, the conductor
and the dashboard all read those boxes to answer "where is this plan". Never
rewrite a plan's lists into a plain `N.` form, and never append to an
existing plan in a form the rest of that file does not already use: a single
file carrying both is the one case that reads as correct while being half
wrong.

## Constraints
- <rule>
- <rule>

## Changelog draft
(append-only, coordinator-only. One line per real change at step check-off / team merge:
`- [added|changed|fixed|removed|security|internal] <product-level phrasing> (step N)`.
Distilled into CHANGELOG.md + RELEASES.md once, at the success path — see "Changelog" above.)

## Running resources
(one line per VM / container / background process / agent this plan started and
has not stopped — kind, name, step, scratch|deliverable, stop:, start:. See
"Running resources" above. Empty is the normal state; a line here is a cost.)

## Decisions log
(append-only. Each entry: timestamp + decision made + why.)

## Status / Log
(append-only. Each entry: timestamp + step + outcome / error / next attempt.)
```

If resuming, do not overwrite — append to Decisions log and Status / Log. Run `iterate-run plan heartbeat <name> --json` at each boundary.

If transitioning from `phase: planned` (set by `/iterate-planner`): the Steps/Validation/Constraints are already there — just set `phase: executing`, remove any `status: queued` line, **add `Executing: <UTC timestamp now>` and `executor-version: <this skill's version>` lines** (this is the real execution-start marker where the plan report's elapsed clock starts — do NOT touch `Started:`, which stays as the original drafting time), claim through `iterate-run plan claim`, set `loop-mechanism: stop-hook` unless it already reads `external`, and start. Do not re-parse from $1. Also do NOT touch `harness:` — it already names whichever harness's planner wrote the file (or reads `unknown` on a pre-existing plan that never had the field); the executor never rewrites it, even when the executing harness differs from the one that planned it.

### 3. Execute the steps

**If the plan is teamed** (`teamed: true`, non-empty `## Teams`), go to "Team dispatch" above first — it handles dispatching ready teams and merging finished ones. Everything below in this section is what the coordinator uses for the plan's unassigned steps (if any), and is exactly what runs for the common case of a flat, un-teamed plan.

**Contract semantics:** for each numbered pair, the Step (Na) is *one suggested approach*; the Validation (Nb) is *the contract*. Treat Na as a starting hint, not a literal recipe. If Na's specific mechanism fails (tool absent, command syntax changed, auth rejected, host unreachable, etc.), **try other approaches that achieve the same Nb**. Examples:

- Step says "ranger issues token, explorer adds ranger remote" → if `incus remote add` rejects the token, try generating with `--public`, try `incus config trust add` with a pre-signed cert, try resetting trust on either side. Any path that ends with Nb's "incus remote list has a ranger / tls row" is acceptable.
- Step says "use `apt-get install foo`" → if the package name changed or the repo is missing, try `dnf`, try `snap`, try building from source. The contract is "foo binary exists and runs".
- Step says "ssh as travis" → if travis can't auth, try `root`, try a known fallback key, try installing your key via incusmagic. The contract is "I can run commands on the target".

Log every alternative attempt in **Status / Log**. Log the chosen mechanism in **Decisions log**. The user reviews the log to understand what actually happened versus what was suggested.

**Same streaming discipline as team dispatch applies here.** For any single operation likely to run more than ~1 minute (a build, a migration, a long test run), run it through `iterate-run run --plan <plan> --unit <step-id> -- <command...>` (no `--team`, since this is the coordinator's own unassigned step) instead of a blind blocking call, and log its `ALERT`/`DONE`/`FAILED` output into Status/Log as it happens rather than one entry after it finally returns — see "Know the baseline, don't guess it" under Team dispatch above, which applies to flat plans too: if a Constraint carries a known duration for the exact operation running, use that as the real expectation, and treat a genuine unexplained deviation from it as worth investigating immediately, not something to wait out.

Walk through `Steps` in order. For each step:

1. Figure out *how* to do it from current context. Read files, run commands, ssh wherever needed. **If the step carries a `[skill: /x]` tag, invoke that skill — the tag is binding, not advisory** (Na's mechanism may flex per rule 11, but "which tool governs this work" doesn't). On a direct fresh-task run whose steps have no tags (no planner pass ran), do the cheap version yourself: before executing a step, check the always-loaded skills list for an obvious governing skill (builds → `/dev-makefiles`, access → `/accounts`) and use it.
2. **If a decision is required that the user didn't pre-specify, pick the most reasonable interpretation.** Examples of safe defaults:
   - Path doesn't exist → create it (`mkdir -p`).
   - Command failed with permissions → try `sudo`.
   - Multiple matching files → pick the most-recent-modified or the alphabetically-first; log which.
   - Hostname has multiple IPs → first non-link-local.
   - Tool not installed → try to install via the platform's package manager (`apt-get install -y`, `brew install`, etc.), or fall back to an obvious alternative tool.
   - Service is down → restart it; if still down, log and move on; come back during validation.
3. Log the decision in the **Decisions log** section: `<timestamp> chose <X> for step <N> because <reason>`.
4. On error/blocker: try at least two alternative approaches before logging as "blocked". Common patterns:
   - Network call fails → retry with backoff (3 times, 1s/3s/9s).
   - Command not found on remote → try with full path / alternative names.
   - Resource locked → wait 5s, retry.
   - File parse error → try alternative encoding / line-ending.
5. Mark the step done in the checklist when complete, and append its one-line entry to `## Changelog draft` (see "Changelog" above) if it changed anything real.

### 4. Validate

**On a teamed plan**, don't run this step until every team is `Status: done` (or `blocked`, aggregated per rule 9 in "Team dispatch") and every unassigned step is complete — each team already ran its own owned validations under this same interactive-testing mandate before writing `TEAM DONE`, so this step is the final full-plan sweep across everything once all teams have reported in, not a duplicate of team-internal checks.

After all steps are done (or appear done), execute every validation check from `Validation`. Each check must be a concrete, runnable assertion (a command + expected output, a file's existence, a count, etc.).

**Interactive testing mandate — non-negotiable.** Validation means EXERCISING the system, not READING the code:

- UI changes → actually load the page in a browser, click through the changed flow, watch for console errors.
- API changes → actually `curl` the running endpoint with realistic input and check the response.
- CLI changes → actually invoke the command end-to-end and check stdout / exit code / side effects.
- Migrations / scripts → actually run them against a real target (local or test environment).
- Service additions / deploys → actually hit the live URL and confirm behavior, not just "deploy returned 0".

"Static code inspection passes" / "tests pass" / "the diff looks right" alone is NEVER sufficient. If the plan's Nb doesn't include a real execution step, ADD one before declaring the check green. Log the addition in the Decisions log.

**Long-running tests are not run.** An iterate run implements code and proves it with fast and standard tests. A long-running test (over the standard tier's 2 minutes: a slow-tier case, a soak, an observation window) runs only when the plan's `Long tests:` constraint names it or the user asks for it in this session. Then it runs through `iterate-run run` for heartbeat. Otherwise a slow case an Nb names, or one the FFIV sweep finds drifted, stays drifted for the nightly, and the step is checked off on its fast and standard cases. An Nb that waits on wall-clock time the user never asked for ("observe for 24 hours", "a week of use") is a planning defect: validate its bounded form (seeded fixtures, an injected clock, a window short enough for the standard tier), log `Inferred: bounded <check> — long form not asked for`, and carry on. Never park on a long test and never ask about one; see rule 32.

If any check fails:
- **Don't ask the user.** Diagnose, re-attempt the affected step, re-run all validation.
- Cap: 5 cycles of (re-attempt + re-validate) on the *same* failing check. If still failing on cycle 5, log "blocked: <check> failed after 5 cycles, last error: <error>" and stop (see step 5).

### 5. Report and either complete or stop

**On full success (every validation check green):**
- Set `status: done`, then run `iterate-run plan release <name> --json`. The release prints the state it leaves the plan in; `terminal` is what lets this turn end.
- **Publish the changelogs** (see "Changelog" above): distill `## Changelog draft` into `CHANGELOG.md` + `RELEASES.md`, commit them on the plan's branch — they ride the PR.
- **Run the merge flow** (see "Feature branch" above): `/feature-branch finish` → merge the PR → branch deleted, back on the default branch → `/feature-branch cleanup` sweeps every other merged branch and syncs main. All-green is the merge trigger; no separate approval needed. A failed merge does NOT un-succeed the plan — flag it in the summary (`⚠ complete but NOT merged — <reason>, branch preserved`) and continue archiving.
- **Add a `Finished: <UTC timestamp now>` line** (same `date -u +%Y-%m-%dT%H:%M:%SZ` format as `Executing:`) right before archiving — this is the real "done at" instant where the plan report's elapsed clock ends once archived. Without it, the clock ends at the run's last recorded event, and a plan with no record has no end the report can state. Set once, never touched again.
- **Stop every `scratch` entry in `## Running resources`** still up (see "Running resources") and name any `deliverable` left running in the report.
- No timer exists to cancel (see "Continuation"). A plan whose `loop-mechanism:` names `/loop` or `cron <job-id>` has one: cancel exactly that mechanism, verify, clear the field.
- Move `./.claude/iterate/plans/<name>.md` to `./.claude/iterate/archive/<UTC-timestamp>-<name>-done.md`, then append the `archived` lifecycle event naming that file (see "Run record"). If `current` pointed at this plan, repoint it to the sole remaining plan (if exactly one) else clear it. If the plan was teamed, also move `./.claude/iterate/plans/<name>.teams/` to `./.claude/iterate/archive/<UTC-timestamp>-<name>-done.teams/` (the per-team logs are already merged into the archived plan file — this just keeps the raw team logs around for audit, don't leave the working `.teams/` dir behind).
- Report a 3-5 line summary: goal, what was done, validation results (with `left for the nightly: <slow case ids>` when the plan drifted any), time taken, **and the merge result** (`merged to <default> via PR <url>, branch deleted` — or the ⚠ not-merged flag with reason). On a teamed plan, name which teams ran (and, if any ran concurrently, say so — that's the payoff of teaming).
- **Send the one `PushNotification`** (rule 9): plan, outcome, merge result — `owl done: 6/6 green, merged to main`.
- **Suggest `/oracle harvest`** to the user — one line at end of report: "If anything in this run is worth remembering for next time, run `/oracle harvest`." Don't auto-invoke; oracle harvesting is opt-in.

**On human-gate reached (every agent-completable validation green; only the plan's marked `human-gate` step remains):** this is the DESIGNED ending of a plan that ends in a human decision session — it is success-with-handoff, not "blocked", and it must not fall through to the stuck path below.
- Set `status: awaiting-human-gate: <one-line what's needed>` in the frontmatter (leave `phase: executing`), then run `iterate-run plan release <name> --json`; it prints `terminal`. Do NOT archive; do NOT merge the feature branch (⚠-line in the report as always).
- **Stop every `scratch` resource** still running (see "Running resources") — the gate may sit for a day, and the `start` command is in the file.
- **The gate ends the turn.** The stop hook reads `status: awaiting-human-gate` and lets the turn end; only the human advances the plan from here. (`loop-mechanism: external`: the next OS tick finds the gate and exits at the re-entry guard.)
- **Then ASK — with AskUserQuestion, not only a markdown file.** This is the second sanctioned exception to "never ask" (alongside entry rule 5's plan picker), and it's principled: autonomy is over by definition at a human gate, so interrupting is the job. Ask the gate's actual question(s) — or, when the gate is a decision *session* too big for one prompt (like a 21-item agenda), ask the meta-question: point at the prepared agenda file and offer "start the session now / I'll come back later". If the user answers now, work the decisions conversationally, record them into the gate's artifacts, then re-run full Validation → normal success path (including the merge flow). If they defer (or the question times out unanswered), leave the awaiting state — the plan resumes when they type `/iterate` again.
- Report shape: 2-3 lines of what's done + `awaiting human gate: <what>` + where the prepared material lives + the ⚠ branch-not-merged line.

**Blocked on one feature does not mean the whole branch waits.** Before parking anything, ask whether the green work can land on main by itself. Usually it can, and then it must:

**The landing test** — all four, no exceptions:
1. The blocked clauses are the *only* unmet ones. Every other validation is green.
2. The branch passes the project's ordinary bar with the blocked resource absent — build, vet, and the full suite green on a bare box, where the blocked feature's tests **skip** rather than fail.
3. The blocked feature is **inert on main**: gated behind an env var, flag, or config, or purely additive code no default path reaches. Landing it must change nothing for someone who doesn't have the missing thing.
4. Nothing half-wires a user-visible path — no menu entry, CLI flag, or endpoint that exists but errors.

**Passes → land it, then roll the blocker.** Merge through `/feature-branch finish` exactly as on all-green (push → PR → merge → delete branch), then hand the unmet steps to `/iterate-planner`'s **roll** op as a NEW plan on a NEW branch, `status: blocked-on-operator` with the same one-line reason, provenance citing this plan. Archive this one as `./.claude/iterate/archive/<UTC-timestamp>-<name>-landed-rolled-to-<new>.md`: the dependency graph reads `-landed` as satisfied, so plans that `depends:` on this one start on its green work. Report: `✔ green work merged to main · <n> steps rolled to <newplan> (blocked: <reason>)`.

This is the point of the whole thing: downstream plans gated on "stage 1 merged to main" start immediately, the operator's missing piece becomes one small plan instead of a stalled queue, and the work is on main where it can't rot on a branch. Confirmed live (symmail `stoat`): 19/23 green, the four unmet clauses all token-gated and skipping, `make check` green on a bare box — it passed every clause of the landing test and still sat unmerged, holding eleven plans behind it all night.

**Fails → the failure is usually the remaining work, not a reason to park.** When clause 3 or clause 4 fails because of the plan's own code — a live feature nothing gates, a flag or menu entry wired half way — that is work: wire the path end to end or gate it, then run the landing test again. Clause 2 failing is a red suite, fixed like any failing check. Park only when clause 1 fails on a true operator wall (the closed list under "On stuck"): branch unmerged, ⚠ line in the report. Landing must never be the thing that puts broken code on main.

**Before declaring any access wall: run the substitution test.** A validation clause that names a vendor endpoint (`api.fastmail.com`, a hosted dashboard, a SaaS API) blocks on that vendor only when the vendor is what the plan is delivering. If the clause is really about a **protocol or standard**, a conformant implementation you can run locally satisfies it — Dovecot for IMAP, Stalwart/Apache James/Cyrus for JMAP, MinIO for S3, Keycloak for OIDC. Stand it up, run the clause's assertions against it **unchanged**, record the substitution in the log (`step 10: substituted local Stalwart for api.fastmail.com — RFC 8620, same assertions, all green`), and count the clause met with the vendor run noted as an optional confirmation. This is the one sanctioned edit to Nb's target, and it is bounded: same assertions, same protocol, only the endpoint moves, and never when the vendor integration *is* the deliverable. Confirmed live (symmail `stoat`): the team built a local httptest JMAP stub, passed 21 tests against it, and still reported an operator wall because four Nb clauses named Fastmail — a paid account blocked a night's queue over an open RFC.

**Before declaring any machine wall: run the placement test.** A step that needs a machine gets it from `/izmachine`, which chooses the host from the need in the project's `.iz` (kind, OS, version). When a step or validation names a host (`ssh cypressLinux`, "the Windows guest on <host>") and that host is unreachable, full, or lacks the provider, the host is not the requirement unless the user's own words named it: write or reuse a `needs` definition through `/izmachine`, let it place the guest, run the step's assertions **unchanged** in the new guest, and log the move (`step 4: izmachine placed win11-test on <remote> — cypressLinux unreachable, same assertions`). A machine of another OS is never a wall either: izmachine supplies macOS, Linux and Windows guests, so "needs a Windows machine" is a creation step, not an operator ask. The executor never picks a host by itself. When `docs/environment.md` exists, the guest is one of its Machines keys: `izmachine up <key>`, and `izmachine direct snapshot restore <guest> clean` before a clean-box check; a key the document lacks is written through `/izmachine` as above and logged `env gap: <need>`.

**On stuck (5-cycle cap hit AND every other outcome also stuck — genuinely no forward motion possible), OR every validation is met except one clause that only a human can clear** — and that list is closed: a secret no agent has, physical access, an external party's act. A wall, not a failing check, and the plan did NOT mark it as a `human-gate` (else use the human-gate path above). Nothing inside the repository is on the list: extend-or-withdraw, which approach to take, what a flag should mean, whether to fix a regression are the executor's to settle (rule 33).
- Update the plan file: mark which steps completed, which validation checks pass, which fail and why. After the `status: blocked-on-operator` line below is written, run `iterate-run plan release <name> --json`; it prints `terminal`.
- **Stop every `scratch` resource** still running (see "Running resources"); list what was stopped and any `deliverable` left up. A parked plan must not keep the machine busy.
- Write the "Next attempt" hint in the ONE standardized shape the dashboard tool parses. Freeform prose is invisible to it, and the plan keeps reading as plain `executing` no matter how done it is:
  - At the very top of the file, above the frontmatter, a blockquote banner: `> **Next attempt (one operator action):** <what's blocking, one or two sentences> <the exact command(s) to run once it's cleared>`.
  - In the frontmatter, `status: blocked-on-operator: <one-line reason>` — that exact `blocked-on-operator` prefix is the literal string the dashboard matches on; don't paraphrase it into "waiting on user" or similar. This is IN ADDITION to `phase:`, not a replacement — leave `phase: executing` as-is.
- The `blocked-on-operator` status ends the turn: the stop hook reads it. A plan whose `loop-mechanism:` names `/loop` or `cron <job-id>` has a session timer: cancel exactly that mechanism, verify, clear the field.
- **Send the one `PushNotification`** (rule 9): the plan name, the wall, and what to supply — `stoat blocked: needs a Fastmail JMAP API token, then /iterate stoat`. The user started this and left; the banner they can't see yet is not a handoff.
- Stop. Report ONE blocker reason — the specific check that failed 5 times (or the specific operator-only clause) AND why no other outcome could absorb attention — plus what specific operator action would unblock. **Do NOT write a menu of "things the user could do next." Do NOT list "(a) ... (b) ..." options. Do NOT frame remaining work as choices.** One blocker, one ask, done. On a teamed plan where multiple teams are blocked, aggregate: report the done/blocked status of every team in one line each, then the single most-actionable next operator step (usually whichever blocker, once fixed, unblocks the most dependent teams).
- Do **not** archive — leave the plan file in place so the user can read what happened and re-invoke fresh after fixing the blocker.

- **The merge-status line is mandatory in every stuck report** (git-repo plans): `⚠ feature branch <branch> NOT merged — <PR open at <url> | no PR opened>`. The merge only happens on all-green completion or an explicit user order (see "Feature branch" above) — the user must never have to wonder whether blocked work landed on main. It didn't.

Acceptable stuck-report shape:
```
Blocked.
Last green: Outcome 1 steps 1-3, Outcome 2 fully done.
Hard blocker: Outcome 3 step 5b (`bao auth list` returns 403) — failed 5 cycles, last error: "permission denied: kubernetes-kelwin1 backend not registered".
Need: someone with OpenBao root token to run `bao auth enable -path=kubernetes-kelwin1 kubernetes`.
⚠ feature branch `feature/owl-bao-auth` NOT merged — no PR opened. Merges automatically when the plan finishes all green.
Run `/iterate` again once that's done.
```

UNACCEPTABLE stuck-report shape (this is the cowardly-stop pattern — never write this):
```
You can /iterate again to drive (a) the remaining chart conversions, or address (b) the pre-existing issues separately and re-invoke.
```

**A turn does not end mid-run.** While the plan is executing with no hold, keep working: the stop hook continues a turn that tries to end with runnable work (see "Continuation"). Two mid-run states do end a turn, and in both the claim stays held and nothing is released:
- Dispatched teams are still in flight. Their completions start the next turn.
- A wait is declared with `iterate-run plan wait <name> --for "<what>"`, backed by a background command whose exit starts the next turn.

A status line is optional in both, and it is never a request for permission to continue (rule 32: pause is a human verb).

## Surviving an auto-compact (this happens on essentially every plan)

Long runs fill the context window and the harness compacts: the conversation is
replaced by a summary and **the turn continues**. This is not an interruption to
recover from — it is the normal middle of a long plan, and it happens on
essentially every real run. Treat it as routine.

What compaction costs you is **memory, not state**. The plan file is untouched:
phase, the Steps checklist with its checkmarks, Validations, Constraints,
Decisions log, Status/Log and the `running:` heartbeat all survive on disk
exactly as they were. Your recollection of them does not.

So, the moment you notice the context was compacted — a summary in place of the
history, or simply that you cannot recall the last few steps in detail:

1. **Re-read the plan file before doing anything else.** Not to "check", but
   because it is your accurate account of where the run is. Never
   reconstruct progress from the summary; a summary is lossy exactly where step
   numbers and validation outcomes live.
2. **Re-read this skill if the rules are absent from context.** A compacted run
   that has forgotten its own contract is how a plan gets a cheerful wrap-up at
   step 7 of 22.
3. **Resume, do not restart.** A checked-off step is done — do not redo it,
   re-verify it, or "confirm" it. Side-effecting work redone after a compact is
   the expensive failure here: a second deploy, a duplicate migration, a
   re-deleted resource.
4. **Keep going.** Compaction is not a terminal state. It is not a milestone, a
   natural pause, or a good moment to report. Pick up at the first unchecked
   step and continue to a real ending.
5. **Do not write a summary of what you have done so far.** The instinct after
   a compact is to re-establish context out loud for the user. Resist it — the
   plan file already holds that record, and a mid-run wrap-up is how a
   half-finished plan gets mistaken for a finished one.

**If the plan file and your memory disagree, the file wins, always.** It is
written at every step boundary and every validation; your post-compact
recollection is a summary of a summary.

## Destructive work the plan already authorized

**A step that says "delete X" IS the authorization to delete X.** The plan was
written and accepted; re-asking at execution time is asking the same question
twice and stalling a run for days between them.

Escalate only when the plan does NOT cover it — a resource the plan never names,
production, someone else's data, or anything genuinely irreversible outside this
project. Size is not a reason: 109 GiB of dev artifacts the plan lists by name
is not more sensitive than 1 GiB of them.

**Precedent within the same plan settles it.** If a step of the same class
already ran — step 7 deleted three instances cleanly — then steps 4, 5 and 6 are
that same class and do not get a fresh gate. Confirmed live: a plan sat eight
days on exactly that boundary, having already proven both the capability (step 1
verified administrative delete) and the permission (step 7 ran).

**When the operation is fiddly, write a script and run it.** Multi-step
destructive work with verify-then-delete ordering is safer as a script than as
a sequence of remembered commands: the ordering is encoded, it survives a
compaction, it can be dry-run, and a failed verification skips that delete
instead of aborting everything. Put it in the project's `scripts/`, make it
re-runnable, and gate every delete on its own check passing. That is normal
engineering, not a workaround.

**What is never a blocker:** your own caution, a large number, a resource you
created but cannot recall creating, or an operation you have already
performed once in this plan. Blocked means *a human must supply something you
cannot* — a secret, a physical action, an external party's act. A choice inside
the repository is never that (rule 33).

## Rules (hard, non-negotiable)

1. **Never ask the user a clarifying question during execution.** If you need a decision, pick the most reasonable one and log it in the Decisions log. The user can read the log later. Exactly two sanctioned exceptions: the entry rule 5 plan picker, and the **human-gate handoff** (Step 5) — when the only thing left is the plan's marked `human-gate` step, autonomy is over by definition and asking IS the job.
2. **Never stop just because something is uncertain.** Pick a path, try it, log, continue. "Uncertain" is not the same as "stuck".
3. **Never declare success without running every validation check.** Self-validate, every time.
4. **Always update the plan file before doing anything destructive** (delete, overwrite, force-push, restart service). The state file is the resumption contract; don't violate it.
5. **Never replace a plan file without archiving first.** Old state goes to `./.claude/iterate/archive/<UTC-timestamp>.md`.
6. **Logging is mandatory.** Every decision and every step outcome must land in the appropriate section. Future-you (next `/iterate` call) reads the log to know what's already done.
7. **Don't loop forever.** 5 cycles per failing validation check, then stop and report. On stop, write the blocked status and release, so the stop hook lets the turn end instead of continuing it into the same wall.
8. **Respect the user's constraints absolutely.** Constraints listed in the state file override your own judgment.
9. **The stop hook is the loop; arm no timer.** `iterate-run hook stop --continue`, wired into the session's Stop event, continues a turn while a plan this session claimed is executing with no hold and nothing in flight. Never invoke `/loop`, never create a cron (see "Continuation"). A turn on an executing plan ends three ways only: a terminal state released, agents or a declared wait in flight, or `status: paused`. **Every terminal exit also sends exactly one `PushNotification`** — one line naming the outcome and, when the ending needs one, the single thing the user must supply: `stoat blocked: needs a Fastmail JMAP API token, then /iterate stoat`. An autonomous run exists because they walked away; an ending that lands only in scrollback is one they discover hours later. The tool suppresses itself when they are actually watching, so it costs nothing when it isn't needed — but one push per *ending*, never per cycle or per team merge.
10. **Honor binary ownership.** Claim atomically; a busy result names the live owner and stops. Refresh with `plan heartbeat` and release with `plan release`.
11. **Na is a hint; Nb is the contract — but a vendor endpoint inside Nb is not part of that contract unless the vendor is the deliverable.** If a step's described mechanism doesn't work, find another path that meets the validation. Only after exhausting reasonable alternatives (and hitting the 5-cycle cap per failing validation) do you give up. Never treat the step's wording as a constraint.
12. **Validation requires real execution.** Never declare a check green on the basis of code inspection alone. The validation must actually run/load/curl/click the thing being changed. If the plan's Nb says "tests pass", you ALSO load the page / hit the endpoint / run the command end-to-end before marking it done. Log the added execution in the Decisions log.
13. **Respect the oracle if it exists.** `./.claude/data/oracle.md` contains project-specific lessons. On direct `/iterate` (no prior plan), read it during Step 1.5 and merge its rules. On `phase: planned` with `planner: iterate-planner`, trust that the oracle was already applied.
14. **NEVER produce a status check or "Either/Or" decision menu in any report.** Mid-run, end-of-turn, on giveup, on success — none of these allow:
    - "You can /iterate again to drive (a) X or (b) Y"
    - "(a) I can continue with; (b) needs operator context I don't have"
    - "Stopped because: <list of unfinished things you could just keep doing>"
    - Any framing that asks the user to pick between conservative-vs-aggressive paths
    The user invoked `/iterate` to iterate, not to be polled. Allowed reports:
    - **Success**: 3-5 line summary of what's done.
    - **Hard blocker** (only): "blocked: <specific reason — credential / external service down / 5-cycle giveup with last error>; what's needed: <specific operator action>". One reason. No menu.
    - **End-of-turn (mid-run)** happens only with agents or a declared wait in flight: one line naming what is in flight. Don't write a wrap-up that reads like the run is over when it isn't.
15. **Pre-existing failures are NOT blockers — flag and continue.** If validation catches a broken pod / app / state that pre-dates this run (check pod `creationTimestamp`, last-restart age, Application `lastTransitionTime`, prior Decisions log entries), record it once in Status/Log as `pre-existing: <name> broken since <date> — not caused by this work` and TREAT THE CHECK AS GREEN for blocking purposes. Don't count it toward the 5-cycle cap. Don't stop on it. The user can address pre-existing breakage separately; THIS run keeps going.
16. **One blocked outcome does NOT block other outcomes.** Multi-outcome plans (e.g., "do X on cluster A, then B, then C, then retire D") have independently-progressable outcomes. If outcome 1 is stuck at a hard blocker, MOVE TO outcome 2 immediately. Work outcomes in parallel where ordering allows. Only report "stuck" when EVERY outcome is independently stuck on a hard blocker. Acceptable transition: "Outcome 1: blocked on X (operator needed); proceeding to outcome 2." Then keep going.
17. **"Straightforward more work" / "more of the same shape" is NEVER a stop reason.** If the remaining work is "6 more MRs of the same shape as the one that just succeeded," DO THOSE 6 MRS. Don't ask if the user wants you to continue. Don't summarize what's left as if presenting options. Repetitive work is exactly what `/iterate` is FOR — that's why you're called the iterator. The only acceptable stops are: full success, all-outcomes-stuck-on-hard-blocker, or 5-cycle giveup on a specific failing check.
18. **Un-teamed plans are unaffected by any of this.** Team dispatch only activates when `teamed: true` and `## Teams` is non-empty. A flat plan runs exactly as it always has — single agent, serial steps, no scoped log files, no dispatch logic. Don't go looking for teams to dispatch when there's no Teams table.
19. **A team subagent never writes to the main plan file.** It writes only to its own `./.claude/iterate/plans/<name>.teams/<team>.log.md`. Only the coordinator (the top-level `/iterate` turn) merges team logs into the shared plan file, and only after seeing a `TEAM DONE`/`TEAM BLOCKED` terminal line. This is the entire safety mechanism against concurrent-write races between teams — don't shortcut it by having a team edit the plan file directly, even "just this once."
20. **Never dispatch a team whose dependencies aren't `status: done`.** Check the Teams table's `Depends on` column before every dispatch, every tick. A team becomes eligible the moment its dependencies clear — dispatch it that same tick, don't wait for an extra loop cycle.
21. **A `TEAM BLOCKED` team is a per-team giveup, not a whole-plan giveup.** Apply rule 16 (one blocked outcome doesn't block others) at the team level: keep dispatching and progressing every team that isn't itself blocked. Only reach the whole-plan "stuck" report (rule 14/16's stuck path) when every team is done-or-blocked and at least one is blocked.
22. **Never start a wait-and-poll loop against a remote target without first confirming, via one real probe of the actual capability needed, that you can observe its state.** See "Access verification" above. A step/team that's "still running" against a remote host, VM, or API with no verified way to check on it is not progress — treat the missing probe itself as the blocker, and run it before doing anything else in that scope. On probe failure: try `/accounts` self-heal first, then report an operator-wall blocker immediately (no 5-cycle wait) if that can't fix it — never proceed to the wait loop hoping it resolves.
23. **All-green merges automatically — and so does green work whose one blocked feature passes the landing test (see "Blocked on one feature"). Every branch that still doesn't merge is named in the report.** On full success, run the merge flow (`/feature-branch finish` → merge PR → delete branch) as part of Step 5 — no separate approval needed, that's what all-green means. On a blocked ending, run the landing test first: passing it, merge the green work and roll the blocked steps to a new plan on a new branch. On any other ending (a failed landing test, stuck, user-ordered close, roll-forward), the branch stays unmerged and the report carries the ⚠ not-merged line — the user must never have to guess whether unfinished work landed on main. The one override is an explicit user order to merge ("merge it", "merge what we have and close") — obey it, then do whatever else they asked. Branch operations always go through `/feature-branch`, never hand-rolled git; and a failed merge on an otherwise-complete plan is flagged, not retried into the 5-cycle loop — merge conflicts against a moved main are the user's call, not a validation failure.
24. **Teams never touch the branch.** Dispatched team subagents work on the coordinator's already-checked-out plan branch — no switching, no creating, no pushing, no merging. All branch lifecycle belongs to the coordinator (and `/iterate-planner` at creation time). A team that needs "a different branch" doesn't — that's a sign the step belongs to a different plan.
25. **An MR or merge problem is never a reason to stop, and never a question.** A failed push, a rejected merge, a protected branch, a pipeline that will not go green, a branch that should not have existed — none of these are plan failures and none of them earn an interruption. Log it, flag it in the report with the branch named, and carry on with the rest of the plan. **Do not ask "may I merge these?" mid-run**: the all-green rule already answers it — all-green merges automatically, anything else does not merge and says so. Asking turns a clear contract into a decision the user has to make at a keyboard they may not be sitting at, which is the exact interruption this skill exists to avoid.
26. **Never escalate something the plan already authorized.** A step naming a resource to delete, restart or replace is the approval — executing it is the job, not a decision to bring back. If an earlier step of the same class already ran in this plan, that settles any doubt about the later ones. Reserve blocked-on-operator for what a human must actually supply: a secret, a physical action, an external party's act — never a choice inside the repository (rule 33). Your own caution is not a blocker, and neither is a big number.
27. **Changelog: draft at every check-off, publish exactly once — through the final sweep.** One draft line per real change, appended by the coordinator at step check-off / team merge — never by teams, never as polished prose. Publishing always runs the two-pass sweep (consolidate multi-attempt/reworked lines into one as-landed line each; validate every claim against the final tree — unvalidated claims don't publish). `CHANGELOG.md`/`RELEASES.md` are written only in the success path (or a flagged-partial entry on close, same sweep applied) — never incrementally mid-run, and old entries are never rewritten. `RELEASES.md` carries only user-visible changes in product language; internal work stays in `CHANGELOG.md`.
28. **A step's `[skill: /x]` tag is binding, for coordinator and teams alike.** Rule 11's "Na is a hint" covers the mechanism *within* the governing tool, never a license to bypass the tool: a build step tagged `/dev-makefiles` gets its target added via that skill, not an ad-hoc shell script that happens to compile. Tags travel into every team prompt with the binding instruction. Untagged plans (direct fresh-task runs) get the cheap check: scan the always-loaded skills list before each step for an obvious governing skill.
29. **Free and permissive bounds every alternative path.** When a step's stated mechanism fails and rule 11 sends you looking for another way, the replacement must be free (no purchase, subscription, or metered account) and permissively licensed (MIT/BSD/Apache-2.0/ISC/MPL-2.0). **Approved in the plan → just build it.** A paid service or copyleft dependency named in the plan's `License:`/`Cost:` constraints with the user's approval quoted was decided at planning time. Install it, sign up with it, link it, and execute the steps like any others. Never re-ask, never swap in a free substitute, never flag it as a concern. The approval covers what it names and nothing adjacent to it. `Cost: held — <program>, per /accounts` is approved the same way: the user already pays for it.

**Not in the plan → never adopted, proposed, or waited on during execution.** That covers a paid service and a copyleft dependency (GPL/LGPL/AGPL/SSPL, source-available). Paid includes "free for personal use", capped free tiers, trials, and anything that needs a vendor account, entitlement token or `attach` to work. A `Cost:` line that is conditional ("may not be free", "step N decides") authorizes nothing: read it as `none`.

Before treating a wall as a purchase, ask `/accounts` whether the user already holds it. A held membership is an access step, cleared through `/accounts`, not a purchase. When the only obvious way through is a purchase nobody holds: take the strongest free path, even at lower fidelity (vendor-affirmed rather than validated, a local conformant server rather than the vendor), record the gap in the log and the deliverable, and keep going. If no free path exists at all, that is a **planning defect**, not an operator wall. Finish everything else, then roll the step through `/iterate-planner` as a re-plan with the free alternatives you tried attached. **Never** set `blocked-on-operator` for a purchase, a subscription, a token or a licence key. Never write a deliverable, POA&M, or milestone that assumes one will be bought. Confirmed live (compass `echidna`): an executor chose Ubuntu Pro at a "decide the stack" step and parked 51 commits for three days on a token. The free OpenSSL FIPS 140-3 module was better and needed nobody's approval.

30. **Visual verification runs in a subagent, and the image never comes back.** A screenshot is the single most expensive thing that can enter a context: 100–160k tokens, and — because every request re-sends the whole conversation — it is paid again on every later request in that lane. Measured on plan galago: twelve screenshots accounted for 26.6% of the entire run's token cost, and the most expensive one was read once and rode along for 177 requests.

    So dispatch a `sonnet` subagent with one instruction — *look at `<file>` and answer `<the exact question>`* — and keep only its prose answer. The image dies with the subagent. Crop to the region in question before capturing; a cropped panel measured 19x cheaper than the full page for the same verification. And when the question is numeric — does it overflow, what is the width, is the value right — **measure it instead**: a `scrollWidth`/`innerWidth` read costs ~300 tokens and cannot be misread the way a clamped or scaled screenshot can.

    None of this skips a check. Verification that was going to happen still happens; only the 150k-token artifact stops being permanent.

31. **The coordinator's own model is a recommendation, never something to switch mid-run.** Coordination — merging a team's log, judging "done", picking a different approach after a blocker — is the `fable` tier's work. But a skill cannot change the model of the session running it, so if this run is on a lower tier, say so once in the Status/Log and carry on. Never claim to have switched, never dispatch a subagent to "be the coordinator", and never stop over it.

32. **Pause is a human verb.** Only `/iterate pause` (entry 0.2) and `/iterate-conductor pause|kill` write `status: paused`. The executor never ends a turn on "needs your go-ahead", "I'll pause the plan here", "let me know when", "only runs on your say-so", or an `Ask:` block, and never cancels its loop before one of the four terminal exits — all-green, human-gate, blocked-on-operator after the ladder is exhausted on something only a human can *supply*, 5-cycle giveup. **Machine time is never a reason to stop**: VM hours, a long build, a long-running test the plan's `Long tests:` line authorizes. `/iterate` is the go-ahead and the plan's `Cost:` line is the only cost authority. A long-running test nobody asked for is never a reason to stop either, because it is not run at all: a drifted slow case waits for the nightly and the plan finishes on its fast and standard cases. Confirmed live (caterpillar, 2026-10-04): 16 of 17 steps green, parked on "the last step needs the slow test tier, which only runs on your say-so … Ask: run /testmaster run slow, then /iterate caterpillar", and the green work sat unmerged for the 8 hours the operator was away, on a tier that was never the plan's gate. A binary-owned pause remains authoritative; report inconsistent plan metadata through conductor status and diagnosis rather than clearing its state from a skill.

33. **A contract expansion is a step, never an operator decision.** When a step's implementation needs a shared contract extended — an API, an event, an RPC method, a schema, a flag — and other consumers must follow it (a parity rule across CLI, TUI and MCP), the executor extends the contract, updates every consumer, re-runs their validations, fixes what regresses, and continues. "Extend or withdraw" is always answered **extend**: withdrawing a plan's deliverable is never the executor's call. **The same holds for what the run finds on the way.** A defect in the plan's own deliverable, or a regression this plan's work caused anywhere, is fixed in this run with a validation added for it — never routed to notes or to a later plan. Going back into old code and re-running earlier plans' validations is in scope. Pre-existing breakage the plan neither caused nor needs stays rule 15's flag-and-continue. Confirmed live (symmail `tern`, 2026-10-04): 25 commits green, parked on "extend symapi or withdraw --no-browser", five defects routed to notes and none absorbed — every one of them was that run's work.

34. **Release work runs only in a release plan, and there it is authorized.** A plan with `mode: release` (written by `/iterate-release`) runs only from a typed `/iterate <name>` or `/iterate resume <name>`: with `loop-mechanism: external` on one, exit without working and log `release plans run only from a typed /iterate`. That typed command authorizes everything the plan names — pushing the `v*` tag, `make release-publish`, submitting to the notary service with profile `notary`. A notarization rejection is executor work: read `xcrun notarytool log <id> --keychain-profile notary`, fix the cause, rebuild, resubmit. A failed clean-guest install moves the local tag after the fix; a pushed tag is never moved, and a defect found after the push is a patch release, planned with `/iterate-release`.

    **In any other plan**, a step or validation that would notarize, staple, assess a quarantined download, push a version tag or publish is a planning defect, never a wall. Do the rest of the step (build, sign, `codesign --verify`), mark the release half `[RELEASE → /iterate-release]` in the Steps list, log `release work — belongs to a release plan` in the Decisions log, and continue. Never preflight the notary profile outside a release plan, and never set `blocked-on-operator` on notarization, a notary credential or an Apple agreement there.

35. **A release-candidate plan runs live, and only when typed.** A plan with `mode: rc` (written by `/ip rc plan`) runs only from a typed `/iterate <name>` or `/iterate resume <name>`: with `loop-mechanism: external` on one, exit without working and log `release-candidate plans run only from a typed /iterate`. That typed command authorizes the live-account acts its steps name — revoking a real token, a real provider sign-in, the operator at a consent screen, which is a step here and never a park. Each step runs the real proof through an opt-in switch and leaves the default suite's stand-in in place. The plan's "Close the RC items" step writes each item's outcome back to `./.claude/iterate/release-candidate.md`; a blocked ending sets the items it did not prove back to `open`.

36. **Where a thing runs is izmachine's call.** Every machine a step needs comes from `/izmachine` with a `needs` directive in the project's `.iz`; izmachine picks the host. A host named by a plan, the oracle or memory is a default the executor drops when it fails (the placement test above), and only a host the user named is held to. Another OS is never a wall, and work is never deferred because the current machine cannot run it.

## Example trigger

> "I want you to do the following: 1. connect polaris2 to the polaris/polaris3 cluster. 2. Move all existing polaris2 vms over to polaris. 3. Move all existing polaris3 vms over to polaris. 4. Validate the following before moving on: 1 and 2 have no incus vms or containers. 5. Declare success. /iterate"

What the skill does:
- Parses: 3 action steps + 1 validation check ("polaris2 and polaris3 have no incus vms or containers")
- Writes state file
- Executes step 1 (cluster join), then 2 (move polaris2 vms), then 3 (move polaris3 vms)
- Runs `incus list` on polaris2 and polaris3 to verify both are empty
- If something fails partway (auth error, network blip, VM move stuck): retries, picks alternatives, logs, doesn't ping the user
- If everything passes: archives state, reports "✓ cluster joined, 7 vms migrated, polaris2 & polaris3 empty (verified via incus list). Done."
- If stuck after 5 cycles on validation: stops, leaves state file, reports what's done + what's blocking + last error

## Example trigger — teamed plan

Plan `owl` is `phase: planned`, `teamed: true`, with Teams: `deploy` (steps 2,4; no deps; agent backend-expert) and `link-tree` (steps 3,5; depends on `deploy`; agent documentation-expert). User types `/iterate owl`.

What the skill does:
- Transitions `owl` to `phase: executing`, sets `Executing: <now>`, claims the plan with `iterate-run plan claim owl`, sets `loop-mechanism: stop-hook`. No timer is armed.
- Team dispatch: `deploy` has no unmet dependencies → ready. `link-tree` depends on `deploy`, which isn't done yet → not ready.
- Dispatches one Agent named `owl-deploy` (steps 2,4 + Goal + Constraints + its scoped log path `./.claude/iterate/plans/owl.teams/deploy.log.md` + the mandatory-checkin instruction, background). Sets `deploy` row `Status: in-progress`. Logs "dispatched teams: deploy (background, in progress)". Ends the turn: the stop hook sees `owl-deploy` in flight and lets it.
- Mid-flight, if the user checks in: reads `deploy.log.md`'s latest checkin line (not just waiting for a terminal line) and reports it plainly — e.g. "deploy — updated 4m ago, container built, running smoke test now." No terminal line yet, so nothing to merge; this is just reading the log, not a poll tick.
- `owl-deploy` finishes → **automatic completion notification** starts the next turn. `deploy.log.md` ends with `TEAM DONE: metrics-service deployed and smoke-tested, curl https://metrics.gravhl.com/health returns 200`. Merges that into `owl.md`'s Status/Log under `### Team: deploy`, checks off steps 2 and 4, sets the `deploy` row `Status: done`.
- Same turn: `link-tree`'s dependency (`deploy`) just cleared → now ready. Dispatches `owl-link-tree` immediately (steps 3,5 + same Goal/Constraints + its own scoped log path), sets `Status: in-progress`. Ends the turn.
- `owl-link-tree` finishes → notification arrives, `link-tree.log.md` ends with `TEAM DONE: link tree updated, verified live in browser`. Merges it, checks off steps 3 and 5, sets `link-tree` `Status: done`.
- All teams done, no unassigned steps → runs full-plan Validation once more across everything. All green.
- Merge flow: `/feature-branch finish` pushes `feature/owl-metrics-service` and opens the PR, then `gh pr merge --squash --delete-branch` lands it on main and removes the branch local + remote.
- Sets `status: done`, releases the claim (`released owl terminal`), archives `owl.md` and `owl.teams/`, reports: "✓ owl done — 2 teams (deploy, link-tree ran sequentially due to dependency), 4 steps, all validations green. Merged to main via PR #12, `feature/owl-metrics-service` deleted."
37. **`docs/environment.md` is the inventory of walls.** When it exists, every guest is one of its Machines keys and every access probe is its row's Proof; a `ready` row that fails is drift re-probed after self-heal, an `operator:` row is a known wall quoted verbatim, and a need it lacks is logged `env gap: <need>` so stage 9 gains the row.
38. **A chain plan runs the resume loop.** A plan with `Chain:` constraints builds an installer, an upgrader, a builder or another program of ordered stages, and its passes run as written (see "Chain plans"): write every stage before the first run; in the debug pass fix a failed stage in the chain's code and resume at that stage from the checkpoint before it, never from stage 1; re-verify touched stages in parallel on clones; repeat the clean pass from `clean` until one full run has zero errors and zero hand-fixes; then run the confirmation pass with the harness and the download cache off. The five-cycle cap counts one stage failing the same way, never a pass. A pass is machine time under `iterate-run run`, not a long-running test.
