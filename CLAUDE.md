# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Claude Code marketplace providing session hooks for voice announcements, AI-powered logging, and automatic git commits. Written in Go, this repository implements three integrated binaries that enhance Claude Code workflow through the hooks system.

## Skills

This repo is also the canonical backup/source for globally-installed Claude Code skills (deployed via `skills/skillinstall.sh`). Two work together as the iterate stack:

- **`/tutorial`** (`skills/tutorial/`) — builds and maintains self-running bash tutorials that live in the codebase at `docs/tutorials/` (fixed location, every repo): menu-driven buckets of 5-10 min, each step showing the real command pre-filled and editable, running it on Enter. Also `list`/`update`/`audit`/`reorganize`/`delete` as the code drifts. Runtime library in `skills/tutorial/lib/` is copied into projects, never rewritten per project.
- **`/uxmaster`** (`skills/uxmaster*/`) — UXMASTER, the UX/UI design meta: children are `analysis` (platform-agnostic audit), five platform experts (`macos`, `linux`, `windows`, `web`, `cli`), and `implement` (writes the real framework code — SwiftUI, GTK4/libadwaita, WinUI 3, web, TUI). Shared findings ledger at `./.claude/uxmaster/findings.md`; FFIV's Find step routes here for UI scopes. `cli` is the command-line authority and carries two references the implementer codes against: `skills/uxmaster-cli/grammar.md` (the house grammar `<tool> <noun> <verb> … [operands] [--flags anywhere]`, flag vocabulary, help layout, error shape, exit codes, session flow) and `skills/uxmaster-cli/color.md` (the color detection ladder, ANSI-16 semantic roles, contrast, and the six-invocation verification matrix). Flags parse in every position — a parser that can't (Go stdlib `flag`, shell `getopts`) is itself a finding.
- **`/testmaster`** (`skills/testmaster*/`) — TESTMASTER, the SQA suite meta with children adopt/derive/catalog/maintain/register/prune/run/report. `adopt` is the one-time onboarding pass every project runs first: it discovers an existing suite, seeds `catalog.json`, and computes each test's `covers` from real per-test coverage profiles (`covers_source: coverage | convention | manual` — a convention guess is never reported as measured). Nothing else in TESTMASTER means anything until it runs: drift is `git diff ∩ covers`, so an unadopted project reports zero drift and zero impact forever. `derive` turns a requirement in your own words into the cases it implies (negative, every-path, restore-state, interrupted); `catalog` is the organizing index — requirement → cases → covered code — and recomputes validity (valid/drifted/orphaned/unverified) as the code changes, so a green-but-drifted suite can't read as trustworthy. Real-world-measured timing registry at `./.claude/testmaster/registry.json` drives tiers (fast ≤10s, standard ≤2min, slow >2min — slow is not in the default selection). **An iterate session never builds, runs or waits on a long-running test** — anything over 2 minutes: a slow-tier case, a soak, an observation window — unless the user's own words asked for one, quoted on the plan's `Long tests:` line. A property that shows over time gets a bounded test (seeded fixtures, an injected clock, fewer iterations), a property only a long run shows is listed there as `not built`, and a slow case a plan drifts waits for the nightly without holding the plan. A plan exists to land a large block of code proven by fast and standard tests. `testmaster-report` renders a self-contained HTML report card.

  **The tests run outside the model.** The `testmaster` binary (`src/cmd/testmaster/`, installed by `make install`) is the runner, and `registry.json` is its database: each entry records how to run one test (`kind` plus identity), its measured timing, and its last result. `testmaster suite run` prints one summary line plus one line per problem — `FAIL <id> <log>`, `MISSING`, `BLOCKED`, `TIER` — and a pass is only ever a count. Each failure's full output, exit code and one-test `rerun:` command lands in `.claude/testmaster/failures/<id>.log`, which is deleted when the test passes again, so the directory is the red set. The AI reads a log only when it is about to fix that failure. Go and pytest are batched per package/directory and read per-test results from `go test -json` / JUnit XML, so a package compiles once; cargo builds once and runs each test from its binary, keyed by package and target so same-named targets in different workspace packages stay apart; `shell` (exit 0 pass, 77 skip) takes every other language, under `bash -c` on Unix and Git Bash on Windows (then PowerShell 7, Windows PowerShell, `cmd /C`; never the WSL launcher). A timeout or Ctrl-C kills the whole process tree: a process group on Unix, a Job Object on Windows. The binary builds and runs on macOS, Linux and Windows. `.github/workflows/testmaster.yml` tests it on all three, and `make build-testmaster-cross` runs the four cross-builds locally. Blocking tests run first and a failing one stops the run; every other test runs regardless of how many fail, parallel-safe ones concurrently, and a test binary that crashes mid-package has its unrun tests run again. `suite discover` asks each toolchain what tests exist and reports registered tests it does not see as `MISSING` — never by file name, which is how a deleted test went on "passing" under the model-driven runner. A green run stamps `last_validated_commit` on the catalog cases it backs (a case whose `test` lists several ids only when all of them pass); validity itself stays `/testmaster-catalog`'s call.

  **TESTMASTER registers its own suite**, because the binary runs only what the registry names. `/testmaster-run` calls `suite discover` before every run, so a Go, Rust or pytest test written since the last run joins it, and a catalog case whose `test` is not a registered id comes back `UNLINKED`. `/testmaster-register` covers what discovery can't: it registers every other language as `shell` with the narrowest command that runs one test, decides `--blocking` (only a test whose failure makes the rest meaningless) and `--serial` (fixed ports, shared paths, global state), keeps catalog links on registry ids, and runs each new test once. It also holds the rules for writing a test the runner can run: exit 77 to skip, failure output that explains itself, one command per test. Mirrored skills (`skillmap.tsv` owner not `self`) and `codex-skills/` are never registered, because their tests belong to their owners.
- **`/product`** (`skills/product*/`) — PRODUCT, the product-definition meta: ten chained stages, one document each, all under `docs/` — `brief` → `competitors` → `prd` → `features` → `roadmap` → `requirements` → `architecture` → `engineering` → `milestones` → `environment` — then the plans step. The chain exists so the MVP is not an opinion: it is the top release slice of a story-mapped feature inventory built on a real competitive landscape. Stage 8 groups milestones by implementation context, dependencies, risk and runnable acceptance outcomes, with every requirement owned once and every split justified; v1 is cut in full, v2 and v3 at feature level and re-cut in maintain mode once the release before ships. **Stage 9 tears down the human gates** (`/product-environment`, `docs/environment.md`): every guest the roadmap needs (OS × version × arch, as `needs` definitions in `.iz`, each brought up, smoke-proven on the pinned stack and snapshotted `clean`), every third-party credential (through the substitution test, then `/accounts` and a real end-to-end probe, location recorded and never a value) and every live-only proof (tracked `RC-NN`) ends up `ready`, `substituted`, tracked, or one operator act on one ordered list; the stage is done when that list is empty, approval with acts open is a recorded override, every re-run re-probes, and a plan that parks on a wall the list never carried is a stage 9 defect. Stage 9 opens with `/product-environment-qualify`: the operator's own decision tree of qualifying questions (`skills/product-environment-qualify/questions.md`, edited by the user only; the first asks whether the product is a Mac app, then whether it signs with Apple's official identity), re-walked every run; each branch's obligations — signed builds and pre-set OS permissions in every environment under an official identity, SIP off and scripted grants without one, `.iz` carrying either — must be `ready` in every environment before the gate opens, and the AI never adds a question. A state file that predates a stage gains its row as pending. `/product-iteratemilestones` is the plans step, stage 10: `/product` runs it when stages 0–9 are done and no plan carries a `milestone:` key, before maintain mode, since a definition with nothing planned has nothing built to reconcile. It stages the plans only when stage 9 is done. It is also typable directly, and it is the bridge to `/ip`: coherent execution plans group related checkpoints, preserve every milestone ID and requirement exactly once, and carry their predecessors on `depends:` lines; every plan is staged together, the conductor runs each as soon as the plans it depends on land, and a blocked milestone holds only the plans that depend on it. Reruns skip planned milestones and report stale ones. State at `./.claude/product/state.md` (stage status, lock, verdict, open clarifications, drift log). Gated by default — each stage ends with an approve/revise decision and locks on approval; `--fast` runs the chain unattended, but **never past a `kill` or `needs-clarification` verdict from stage 0**, because six stages on a dead idea is the exact waste the brief exists to prevent. Greenfield/brownfield is auto-detected: with source present the stages read the code and backfill what the product already does. Re-invocation resumes; all ten done and planned, it switches to **maintain mode**, re-probes the environment, and reports drift instead of rewriting.

  Three rules run the whole family. **Altitude is enforced** — stages 0–4 are WHAT/WHY with no technology in them at all (a named stack in the PRD is a decision that skipped the architecture stage), stage 5 is testable behavior, stages 6–7 are HOW, stage 8 is order. **An unknown has three dispositions and only one is a question for the user**: `[NEEDS RESEARCH]` is homework the child owes and clears before its stage ends (research that comes up empty becomes a cited absence, never a question); `[NEEDS CLARIFICATION]` is what only the user knows or decides, asked one at a time as *choices* (multi-select where several answers can be true) before the gate opens, and an open one blocks approval short of a recorded override; a *deferred validation* is what nobody can know until the product exists, carried forward as a planned check, never a marker. An assumption that reads like a finding corrupts every downstream stage. **Traceability is a defect check, not decoration** — every `R-NN` names its `F-NN` and its release, and the audit runs both directions, because requirements-with-no-feature catches invention while features-with-no-requirement catches omission. Each stage ends with an analyze pass (contradictions, gaps, orphans, altitude violations, open markers) before the gate.

  `product-competitors` is dual-role and declares its storage mode per invocation: **matrix mode** (the SQLite kitchensink shared with `feature-tracker`, all verbs, marketing exports) where `marketing.sqlite` already exists, **document mode** (`docs/competitors.md` + research files) everywhere else — it never creates that DB in a repo that lacked it. Its research engine is three agents in parallel (site crawler, feature extractor, positioning analyst). It asks nothing mid-stage: research is written as found, and every judgment call (competitor set, tiers, name merges, the Us column, which rates the product the brief defines) is listed under `## Calls made` for the gate to review. Stages 6–7 carry the standing **free-and-permissive default**: every dependency gets a `License:` and `Cost:` verdict, and copyleft or paid needs a written argument naming the free equivalent and whether the obligation even attaches — then it is the user's call at the gate, never an executor's quiet default. The family **writes no product code**: stage 9 provisions and probes, and handing the documents to `/ip` is the user's move, made with `/product-iteratemilestones`.
- **`/user-docs`** (`skills/user-docs/`) — keeps end-user product documentation true each iteration: adds new features' operating instructions, updates changed behavior, deletes removed features' docs. Downstream of `/product` and deliberately separate: `/product` defines what to build, `/user-docs` documents how to operate what shipped.
- **`/izuma-docs-writer`** (`skills/izuma-docs-writer/`) — builds and writes documentation to the Izuma standard. The standard has two halves: the generic documentation requirements every repo carries at `docs/engineering/requirements/generic/documentation/` (`rendering.md`, `structure.md`, `writing.md`, `procedures.md`, `versions.md`, synced by `docstemplate`), and the skill's kit, which is how an Izuma repo meets them. Three modes: `setup` brings a repo's docs build to the standard, `write` writes or revises pages from the kit's templates, and `check` audits and changes nothing. The kit (`kit/`) holds the Material for MkDocs config, the Izuma brand (`izuma.css`, the logos, the favicons, Poppins served locally), the page templates and `docs-site-check.py`, which checks a built site for broken and root-absolute links, files loaded from another host, the brand on every page with 4.5:1 contrast, the theme, internal trees in the published site, the version selector on every page, and serving under a path prefix. The site keeps one version of the documentation per release (`versions.md`): `kit/scripts/docs-versions.py`, behind `make docs-release VERSION=<release>`, builds the checkout in strict mode and publishes it with `mike` to the git branch `docs-versions` (a directory per release, `latest/` as a copy of the newest, `versions.json`, a root page that opens `latest/`), and `make docs-versions` exports that branch and checks it. `kit/docs/javascripts/izuma-versions.js` opens the same page when the reader switches release and shows a notice on an older one, from the page's own address, so no `site_url` is set and the site serves under any path prefix. A deployment ships the export, never the single build. `scripts/izuma-docs kit status|install|files` is the deterministic half: kit-owned files (brand, version script, release publisher, site check) are the same in every repo and are restored by `install`; `mkdocs.yml` and the docs requirements file are starters the repo owns. A brand or check change is made once, in the kit. The kit builds the HTML site only; a repo's own generator builds the PDF and the manual pages. `/user-docs` decides what to document after a feature ships; this skill decides how the site is built, branded and written.
- Every iterate plan ends with three standing finisher steps appended by the planner: `/dev-makefiles` maintenance, `/testmaster` run (fast+standard), then `/user-docs` sync. The planner also scans every plan for testable behavior and routes it through `/testmaster-derive` before writing validations.
- **`/iterate-notes`** (`skills/iterate-notes/`) — the notepad: "take a note" captures an idea for the next plan as one synthesized line and acks in one line; a stated decision lands in `## Decisions`. Two sections only, no discussion mode and no research appendix. Notes live at `./.claude/iterate/notes/`; "turn these notes into a plan" hands off to the planner's notes-to-plan op.
- **`/aihandoff`** (`skills/aihandoff/`) — hands a session from one AI to the other when a plan's tokens or context are running out. `/aihandoff write` writes a successor briefing to `./.claude/iterate/handoff/<ts>-<from>.md` (gitignored): goal, done, in flight with a confidence line, dead ends each with its reason and evidence, decisions, gotchas, uncommitted files, next command — the present state, never the chronology; it ends by printing and clipboarding the pickup command (`codex "$aihandoff read"` / `claude "/aihandoff read"`). `/aihandoff read` ingests the newest unconsumed file, flags a branch mismatch first, renames it `.consumed.md`, and acks in three lines. The skill never runs `/compact`, `/exit` or `/clear`; those are typed, and `/compact` is only for the last 5–10% of context since the briefing is a better summary of the full history than of a compaction summary. Ported to Codex as `$aihandoff`.
- **`/qa`** (`skills/qa/`) — Q&A mode. Every reply is a numbered pair: the question restated in 20 words or fewer, then the answer in 20 words or fewer. A follow-up names its entry (`3. What about…`, `One concern on 3…`) and threads under it as 3.1, quoting the parent question. The mode is read-only: it looks things up to answer and changes nothing in the project, so a request for a change is answered with what it involves and `Exit q&a to do it.` It holds until "exit q&a"; `/qa list` prints the index. Every Q&A is saved as one Markdown file, `./.claude/qa/<UTC ts>-<slug>.md`, on exit, on `/qa save` and every 10 entries; a `.gitignore` holding `*` inside that directory keeps it out of git in any project. The file is the one thing the mode writes. Triggers only when the mode is named: "/qa", "q&a mode", "enter q&a". Ported to Codex as `$qa`.
- **`/disk-cleanup`** (`skills/disk-cleanup/`) — audits disk usage (`df`, `ncdu` read-only or `du`, one filesystem), frees space from disposable caches and build outputs within the requested scope, and recommends ways to limit growth. Machine-specific standing permissions live in `skills/disk-cleanup/references/machine-targets.md` (cypressMini: closed terminal session logs under `~/Documents/Log Files` may be cleared on any cleanup request); general tooling and targets in `references/tools-and-targets.md`. Personal data, source, VM disks and anything with an open handle stay unless the user names it. Triggers: "clean up my disk", "free up space", "what is using storage", "low disk space".
- **`/mitosu-doc-import-skill`** (`skills/mitosu-doc-import-skill/`, mirrored from `~/workspace/mitosu/mitosu/skills/mitosu-doc-import-skill`) — exports a finished Markdown document to Mitosu as a new Note through the Mitosu CLI (`mitosu import <file.md>|- --title … --json`), preserving Mermaid, seqdiag, DOT and D3 blocks and packaging referenced images beside the Note. Triggers: "save/send/export/import this to Mitosu".
- **`/mailbox`** (`skills/mailbox/`) — messages between projects and agents, Claude Code and Codex alike. Every project has one inbox, `<project>/.claude/iterate/inbox/`, shared by every session working there; every inbox is listed in `~/.claude/mailbox/registry.json`, seeded from iterate-run's projects and the git repos under `~/workspace`, so any session reaches any project by name. Verbs: `show`, `read`, `send <inbox> <instruction>` (`--kind request|inform`, `--agent claude|codex`), `reply <id>`, `process`, `dismiss`, `inboxes`, `register`. The deterministic half is `skills/mailbox/scripts/mbx.py`: registry, atomic claims (`<inbox>/.claims/<id>/` via `mkdir`, so a Claude pane and a Codex pane never work one message twice), key blocks, threading, and a sent copy in `.claude/iterate/sent/`. `process` claims each open message, does direct asks and replies, and sends plan-sized ones through `/ip plan inbox <id>`, whose plan ends in a step that sends the reply. It then launches one plan with `/iterate` (the typed command is the explicit invocation) and stages the rest. A leading `auto` or `notauto` says who is at the keyboard and never what gets done. The iTerm2 toolbar (`personal-mac-tools/applications/iterm2/pythonapi/itermsb.py`) types `/mailbox auto process` and submits it when a new message lands in a pane with Auto mode on; its menu types `/mailbox notauto process` for a human to submit. `auto` never asks: a decision only the operator can make leaves the message `waiting (operator: …)`, which `/iterate-triage` and the next `notauto` run raise. The toolbar's red flag is the unread count: reading a message (`read`, or claiming it in `process`) takes it off, and nothing waits in `open` for a reply or for the operator. A blue flag counts messages waiting on the operator. A message that needs a third project's answer waits as `waiting (reply: …)` until that reply wakes it. A message requests work and never grants authority. A reply never triggers a reply, and request chains stop at 3 hops. `/ii` and `/iterate-inform` are aliases for `send --kind inform`.
- **`/iterate-brainstorm`** (`skills/iterate-brainstorm/`) — the decision stage: investigates the project, its current implementation, and its toolsets, then presents 3 label-locked options (comparison table first, then a ~150-word paragraph each covering what it is, how to implement it, pros, cons) with one marked `★ Recommended`. The user interrogates and chooses; on request it emits `**Summary N**` (monotonic, never reused) which the user hands to `/ip` ("absorb the last summary" / "absorb summary 2"). Chat-only — writes no files, no notes, no plans, no branches.
- **`/iterate-planner`** (`skills/iterate-planner/`) — formalizes a task into a saved, oracle-aware plan (paired Step/Validation). Plans are flat by default; "team this" / "teamify" opts a plan into parallel teams. `/ip stage <name>` (also `approve`, `queue`) writes `status: queued` — the human approval the nightly tick and the conductor require before launching a plan unattended; the status line shows it orange, and it survives every edit a human or an AI makes before execution starts, because staging authorizes the plan as it is refined; only `/ip unstage` removes it, a fresh draft or rolled successor starts unstaged, and a plan that is executing or held by a live owner refuses planning edits. Every plan names its predecessors on a key-block `depends:` line (plan names or milestone ids, or `none`); `/ip <name> depends on <x>`, `/ip graph` and `/ip retrofit` read and repair it, and editing it keeps the plan staged. Order lives there, never in "stage the next plan" steps. Plans, never executes. `/ip` (`skills/ip/`) is a pure alias for it.
- **`/iterate-planner-chain`** (`skills/iterate-planner-chain/`) — the chain sub-planner. A chain is a program that runs ordered stages against a target, each stage needing the result of the stage before it: an installer, an upgrader, a migrator, a provisioner, a builder, a compile or packaging pipeline, as a script or a binary. `/iterate-planner` Step 4.5 scans every plan for chain work and invokes it; `/ip chain <task>` forces it and "not a chain" suppresses it. It returns the chain block, six Na/Nb pairs the planner folds into the plan as written: harness, write the chain to completion, debug pass, parallel re-verify, clean pass, confirmation pass. The debug pass fixes a failed stage in the chain's code and resumes at that stage from the checkpoint before it, never from stage 1, because restarting costs 1+2+…+N stage runs to find N errors and resuming costs 2N. The clean pass repeats from a `clean` target until one full run has zero errors and zero hand-fixes, and the confirmation pass is one more full run as the chain's user runs it. Four properties ship in the chain (idempotent stages, a postcondition per stage, a preflight stage, addressable stages with `--list`, `--from`, `--only`, `--dry-run`); four belong to the worker's harness and never ship (a checkpoint after every green stage, parallel stage debugging on clones, the download cache, lint before every run). The plan carries `Chain:` constraints, `/iterate` rule 38 runs the passes as written, the five-cycle cap counts one stage failing the same way and never a pass, and a pass is machine time under `iterate-run run`, not a long-running test. It writes no plan and executes nothing.
- **Release candidate** (`/ip` op 8.8) — the ledger of live-only proofs, `./.claude/iterate/release-candidate.md`: work the default suite stands in for (a mocked provider call, a skipped live-account case) because only a real account, a real provider or a human at a consent screen proves it. `/ip release candidate task to track: <x>` appends a task and its EARS requirement as one `RC-NN` pair (`/product` stage 9 seeds it with every live-only proof the roadmap needs); `/ip rc list` shows what is open; `/ip rc plan` turns every open item into one `mode: rc` plan whose steps run the real proof through an opt-in switch, leaving the stand-in in the default suite. A `mode: rc` plan is never staged and runs only from a typed `/iterate <name>`, with the operator present for its sign-ins; `hasStartablePlan` and the conductor skip it like a release. A planner step that writes a stand-in for a live-only proof tracks it in the same step.
- **`/iterate-release`** (`skills/iterate-release/`) — plans a production release. It reads the platforms the project already ships to (Makefile, `docs/engineering.md`, Xcode/WiX/deb/goreleaser config), proposes the next semver from the Conventional Commits since the last tag for the user to confirm, checks each platform's signing credential through `/accounts`, and hands `/iterate-planner` a `release brief` (op 8.7). The plan carries `mode: release` and `version:`: test gate, release commit, local tag, `make release` (build, sign, notarize, staple, package), a clean-guest install per platform, then tag push, `make release-publish`, and a check of what was published. **Only a release plan notarizes, staples, pushes a version tag or publishes**; every other plan stops at signing, never preflights the notary profile, and names it `notary` (one profile per team, every project). A release plan is never staged: the nightly tick (`hasStartablePlan`) and the conductor skip it, and the typed `/iterate <name>` that runs it authorizes the tag push and the publish. It refuses to plan while the release-candidate ledger has an open item.
- **`/iterate-triage`** (`skills/iterate-triage/`) — walk up to a stale terminal and get one short answer. Reads real state (plans, branch, uncommitted work, blockers) and reports **only what is broken**, in a fixed shape: four count lines over problems — `fixed: x/n`, `broken still: y/n`, `I can still fix a/y`, `you must fix b/y` — then one line per open problem, `I can fix <problem> by <≤10 words>` or `You can fix …`, most-unblocking first. Each problem then gets one question that opens with two or three plain-language sentences and answers `y`, `n` or `yr` (`AskUserQuestion`; a choice such as land-or-drop asks its options). `yr` queues the fix and also sends claudecodetricks an inform that the run should not have stopped there, so a planner or executor instruction needs rewriting. With every answer in, triage runs the queued `I can fix` routes itself, writes the queued `You can fix` ones into one non-interactive script, puts `bash <script>` on the clipboard, and ends with `your queued fixes are now on the clipboard.  run them with "! <paste>"`. `I can fix` is the default; `You can fix` is only a command the permission layer refused in this session, the user's credentials, a machine triage cannot reach, a human-only act, or a typed slash command. Asking permission and handing over the keyboard are different things, and only the first was ever required. Things it already fixed count as `fixed` and show nowhere else; their cause goes in the commit message or plan log. **Reaching triage is itself the finding**: `/iterate` is supposed to land an all-green plan on main by itself, so a feature branch sitting idle means automation failed — triage names what. Commits loose work immediately and without asking (a branch commit is not a merge, carries no risk, and the auto-commit hook does NOT cover it — snapshots never move HEAD); finishes an *owed* merge when the plan is genuinely all-green, because that is an obligation, not a decision; never merges anything that is not.
- **`/iterate-conductor`** (`skills/iterate-conductor/`) — a conversational client for the external `conductor` binary at `~/workspace/tmctech/conductor` (`tmctec/conductor`). The service owns schedules, allowance, bounded assignments and the dashboard on localhost:8421. It reads readiness and order through `iterate-run plan graph --json`, claims project execution through `plan claim|heartbeat|release|reconcile`, and writes observations through `iterate-run record append`. Only live execution excludes another executor; unfinished dependencies block both starts and resumes. The CLI iterate session and the Conductor can each claim an idle eligible project. The Conductor alone schedules: its time windows and automations decide when unattended work starts. A typed `/iterate` stops only for a live owner or an unfinished dependency.
- **`/iterate`** (`skills/iterate/`) — executes a saved plan autonomously to completion, carried across turn ends by the session's Stop hook (a Goal the executor creates, under Codex) until every validation passes or it hits a genuine blocker. Dispatches one subagent per team on teamed plans. `/iterate pause [<name>]` stops cleanly at the next turn boundary — loose work committed on the branch, `status: paused` set (and the conductor paused with it if it was driving); `/iterate resume [<name>]` or an explicit `/iterate <name>` continues from the first unchecked step. A bare invocation selects the sole ready plan, including queued work, when no live owner holds the project; several ready plans produce a list without a claim. Named plans obey unfinished dependencies. The binary owns atomic claims, heartbeat, release and reconciliation of a claim nobody is driving, preserving checkpoint evidence and live children. Pause is a human verb: the executor never pauses itself, never ends a turn on "needs your go-ahead" over machine time — VM hours, a long build (`/iterate` is the go-ahead; the plan's `Cost:` line is the only cost authority) — and never runs or waits on a long-running test the user did not ask for: a drifted slow case waits for the nightly. Every plan keeps a **running-resources ledger** (`## Running resources`: each VM / container / background process / agent a step leaves up, with its exact stop and start commands, `scratch` or `deliverable`); `pause` and `/ic kill` stop every entry and sweep `izmachine list` for leaks from this project's other plans, `resume` starts what pause stopped, and every ending stops `scratch` entries — a parked plan never keeps the machine busy. **Every merged ending sweeps the branches**: after the PR merges and the plan branch is gone, the merge flow runs `/feature-branch cleanup` (`skills/feature-branch/scripts/branch-sweep.sh`), which deletes every other local and remote branch already on main, keeps a colleague's unmerged branch, reports yours with their drift (behind by 50+ commits or a base 30+ days old), and fast-forwards local main to origin without ever pushing it. The sweep lives in the merge flow and not among the planner's three finishers because those run on the feature branch before the merge, where the plan's own branch cannot be removed and main cannot be synced.

**Every team carries a model tier.** The Teams table's `Model` column names it, `/iterate` passes it straight through at dispatch, and `/iterate-planner` rule 30 is the only place the mapping lives: `fable` coordinates, `opus` builds, `sonnet` reads and reports, `haiku` extracts. Bare aliases, not pinned ids, so a model release doesn't mean editing twelve skills. The coordinator's own model is a recommendation only — a skill cannot change the model of the session running it.

**Visual verification runs in a subagent and the image never comes back.** A screenshot is 100–160k tokens and, because every request re-sends the whole conversation, it is paid again on every later request in that lane — twelve of them were 26.6% of plan galago's entire token cost. A `sonnet` subagent looks at the file, answers one question, and dies with the image; crop before capturing, and when the question is numeric (does it overflow, what is the width) measure it instead. Nothing gets skipped — only the artifact stops being permanent.

Plans name their feature branch but do not create it — the branch is born at execution. Git branch and plan state render in the iTerm2 status bar, not in Claude Code's status line. The Claude Code status line (`dotfiles/statusline-command.sh`; `~/.claude/statusline-command.sh` is a symlink to it, so edit the repo copy) shows directory, host, model, context bar, cost, duration, and the `🕔` 5-hour and `📅` weekly usage meters.


**The iterate family shares one version.** `iterate`, `iterate-planner`,
`iterate-conductor`, `iterate-triage`, `iterate-notes`,
`iterate-inform`, `iterate-brainstorm`, `iterate-release`, `iterate-planner-chain` and the seven aliases all carry the same `version:` — the
stack evolves as a unit, so a plan stamped `iterate 5.0.0` says which era of the
*whole* stack produced it, which per-skill numbers could never express. Drift
between members is a defect, not a state.

```bash
skills/skillctl family iterate            # members + shared version, non-zero on drift
skills/skillctl family iterate set 5.1.0  # the only correct way to bump
```

`version` on any family skill answers identically: the family version plus
`iterate-run version` from the real binary. Membership is the `family` column in
`skillmap.tsv`. `/iterate` remains the executor — the family is a versioning and
naming unit, not a router.

**Blocked on one feature never holds the branch.** Every blocked ending runs the **landing test**: the blocked clauses are the only unmet ones, the suite is green on a bare box with the blocked feature's tests skipping, that feature is inert on main (gated or unreferenced), and nothing half-wires a user-visible path. Passing, `/iterate` merges the green work as if all-green and rolls only the parked feature to a new plan on a new branch. A clause-3 or clause-4 failure caused by the plan's own code — a live feature nothing gates, a flag wired half way — is work, not a park: the executor wires the path end to end or gates it and runs the test again. Only a clause-1 failure on a true operator wall leaves the branch unmerged with the ⚠ line. Plans therefore state `Depends on:` against the packages a predecessor produces, never "stage N merged to main".

**Contract expansion is executor work.** When a step needs a shared contract extended — an API, an event, an RPC method, a schema, a flag — and other consumers must follow it under a parity rule (CLI, TUI and MCP move together), `/iterate` extends the contract, updates every consumer, re-runs their validations, fixes what regresses, and continues. "Extend or withdraw" is answered extend; withdrawing a plan's deliverable is never the executor's call. A defect in the plan's own deliverable, or a regression its work caused anywhere, is fixed in the same run with a validation added — old code and earlier plans' validations included. The operator-only list is closed: a secret no agent has, physical access, an external party's act. The planner writes such a step with every consumer named and a `Parity:` constraint; the conductor's ladder clears it without a park; triage reads a park on it as an executor defect it can fix itself. symmail `tern` is the case: 25 commits green, parked on "extend symapi or withdraw --no-browser", with five defects routed to notes instead of fixed.

**Free and permissive is the standing default** across the whole family: no purchase, no subscription, no metered account; MIT/BSD/Apache-2.0/ISC/MPL-2.0 and never GPL/LGPL/AGPL/SSPL — unless an argument survives being written down (name the free equivalent, say what it can't do, say whether the obligation attaches at all — linking a library is not the same as running a container). A paid or copyleft choice is then the user's to make **at planning time** (`AskUserQuestion` or `/ibs`), never a `human-gate` step, a later "pick the stack" step, or an executor's workaround. Paid includes "free for personal use", capped tiers, trials and anything needing a vendor account or entitlement token. A membership the user already holds is not paid: the planner and stages 6–7 ask `/accounts` first, and a held one is `Cost: held — <program>, per /accounts`, adopted with no question. Plans emit `License:` and `Cost:` constraints for everything they adopt, and those constraints are the only authorization. A `Cost:` line is `none`, `held` per `/accounts`, or quotes the user's approval, never conditional. An approved line is binding the other way too: `/iterate` builds it without re-asking or substituting, and its credential is checked in the access preflight. An executor that meets a purchase-shaped wall takes the strongest free path and records the gap. It never parks `blocked-on-operator` waiting for someone to buy something. A plan stuck that way is a planning defect, routed back to the planner.

**The substitution test** runs before anything is called an access dependency: a vendor named in a requirement (Fastmail, Stripe, a hosted dashboard) is a dependency on that vendor only when the vendor is the deliverable. When the requirement is an open standard, standing up a conformant server is a *creation step* — Dovecot for IMAP, Stalwart/Apache James/Cyrus for JMAP, MinIO for S3, Keycloak for OIDC — and there is nothing to preflight. `/iterate-planner` applies it in the access preflight and writes validations against the local server; `/iterate` applies it again before declaring any access wall, substituting the endpoint (same assertions, logged) rather than blocking; the conductor's access ladder starts there.

**The placement test**: where a thing runs is `izmachine`'s decision. A machine a step, a stage or a release needs (a guest of any OS, a clean install box, a server to test against) is written as a need — kind, OS, version — kept as a `needs` definition in the project's `.iz` by `/izmachine`, which ranks registered hosts and places it. `/product` stage 9 brings every guest the roadmap needs up once, proves the stack on it and snapshots it `clean`, so plans use its keys (`/iterate-planner` and `/iterate` rule 37) and log `env gap: <need>` for anything it lacks. A host named by a document, a plan, the oracle or memory is a default, dropped when it fails; only a host the user named is held to. The operating system is not a release axis: every target OS is buildable and testable from the first commit, so no product stage orders operating systems, splits a feature by OS or places one OS in a later release, and the team's own machines are never a reason (`/product` rule 11 and its Platform staging analyze check; the roadmap, features, architecture, engineering and milestones stages each carry it), no plan defers work because the current machine runs another OS (`/iterate-planner` Step 5, rule 36), and `/iterate` re-places a guest through izmachine before it calls a machine a wall (rule 36). `/incus` is for work on Incus itself, never for getting a machine.

Aliases: `/ip` → iterate-planner, `/i` → iterate, `/in` → iterate-notes, `/ii` → mailbox send --kind inform, `/it` → iterate-triage, `/ibs` → iterate-brainstorm, `/ic` → iterate-conductor (all in `skills/`). `/ip`, `/in`, `/ii` and `/it` delegate via the Skill tool; `/i`, `/ibs` and `/ic` cannot (their targets' flags block the Skill tool), so they read and follow the target's SKILL.md directly — the user typing `/i`, `/ibs` or `/ic` is the explicit invocation the flag reserves.

`/iterate`, `/iterate-brainstorm`, `/iterate-conductor`, `/i`, `/in`, `/ii`, `/it`, `/ip`, `/ibs`, and `/ic` carry `disable-model-invocation: true`. For `/iterate` it is side effects (autonomous execution, PR merges); for `/iterate-brainstorm` it is that a decision session is something the user opens deliberately, never something natural language trips into; for `/iterate-conductor` it is the same side effects as `/iterate` but across the whole queue, unattended. `/iterate-planner` deliberately does NOT carry the flag: `/ip` delegates to it via the Skill tool, and that flag blocks Skill-tool delegation entirely. Plan state lives at `./.claude/iterate/plans/<name>.md` in whichever project they're run from; live status/dashboard for that state is `iterate-run` (`src/cmd/iterate-run/`, this repo's own Go binary — `iterate-run serve` for the web dashboard, `iterate-run status`/`timeline`/`tokens` for the CLI).

**A claim belongs to the session that can drive the plan.** `iterate-run plan claim <name>` records the claiming session (`CLAUDE_CODE_SESSION_ID`, or `CODEX_THREAD_ID` under Codex) on the plan's `owner-session:` line, and `src/internal/iterrun/coordinator.go` judges the claim by that session's own turn. Hooks are the evidence: `hook pre|post` report its tool calls, `hook subagent-start|subagent-stop` its agents in flight, `hook stop` and `hook interrupt` the end of its turn, all kept in `~/.claude/iterate-run/sessions/<session>.json` for claiming sessions only. A running process proves nothing, because Codex hosts every thread in one app-server daemon, and a heartbeat proves nothing, because any helper can loop on one: only the claiming session can heartbeat, attach a child, declare a wait or release. `iterate-run plan owner` prints every claim as `driven` or `not driven` with its state (`coordinating`, `waiting`, `turn-ended`, `interrupted`, `idle`, `process-gone`, `unverified`), the latest evidence and its age; an owned child that outlives its coordinator excludes another executor and is reported apart from it. The Conductor claims as its own dedicated process. A claim that names a process and no session is `unverified` and lapses with its heartbeat. A session that only reads a claimed project, a status check or a triage, stamps neither its heartbeat nor its run record.

**No plan carries a goal, and no executor arms a timer.** The planner writes the same plan file on both runtimes, and the typed commands are `/iterate <name>` and `$iterate <name>`. Under Claude Code the loop is `iterate-run hook stop --continue`, wired into the `Stop` event in `~/.claude/settings.json`: while a plan the session claimed is executing, holds on nothing and has nothing in flight, the hook hands the turn back, and the binary is the judge, reading the plan file and never the conversation. A turn ends on a terminal state released (`iterate-run plan release` prints `terminal` or `not-terminal`), on agents or a declared `iterate-run plan wait` in flight, or on `status: paused`; three continued turns in a row with no tool call end it too. Under Codex the executor calls `create_goal` at claim time and marks the Goal `complete` when the plan is released in a terminal state, an operator block included, and `~/.codex/hooks.json` wires `hook stop` and `hook interrupt` record-only. `loop-mechanism:` reads `stop-hook`, `goal` or `external`.

**The run record is the plan report's history.** `src/internal/runrecord` keeps one append-only, versioned log per plan execution under `~/.claude/iterate-run/records/<project-key>/<plan>/<run-id>.jsonl` (`ITERATE_RUN_RECORD_DIR` overrides it, and every test binary sets it). Hooks, `/iterate` and the external Conductor write it through `iterate-run record append`; `GET /api/record`, `GET /api/report`, `iterate-run record` and the plan page read it, and reads never write. Its fold drops duplicate event ids, orders by event time, and lists every figure nobody observed under `unknown` — unknown is never zero. A plan that predates the record gets a read-only legacy view rebuilt from its plan file, hook log and Conductor runs. `docs/run-record.md` is the schema.

**Token spend is read, never recorded.** Hook payloads carry no usage figures, so `src/internal/iterrun/tokens.go` joins the session transcripts Claude Code already writes under `~/.claude/projects/` to the hook event log on the two ids both carry: a coordinator's transcript is `<slug>/<session-id>.jsonl` and a teammate's is `<slug>/<session-id>/subagents/agent-<agent-id>.jsonl`, where `<agent-id>` is byte-for-byte the `agent_id` the hook recorded. Three rules hold that accuracy together and each fixed a real miscount: fold streaming rewrites by message id keeping the **last** write (the earlier ones carry a placeholder `output_tokens` — keeping the first undercounted one teammate 9x); drop all-zero synthetic records, which are not requests; and window every lane to the plan's own `Executing:`→`Finished:` span, because one coordinator session spans plans months apart. Codex sessions resolve the same way to their `$CODEX_HOME/sessions` files, and Conductor assignments contribute the provider usage the run record holds; a request counts once across a parent's transcript, a resumed session and the record. Dollars are only ever Claude Code's own `cost-state` figure for a whole session, reported as whole-session cost and never split across lanes — the plan report's Usage section counts tokens.

## chain-guard (`src/cmd/chain-guard/`)

A PreToolUse hook that refuses a Bash call which buries an allowlisted,
classifier-sensitive command inside a compound command.

A `permissions.allow` rule matches a **command, not a pipeline**. Chaining an
allowlisted command with `&&`, `;` or `|` means the combined invocation stops
matching the rule, so it drops out of permission decision-step 1 ("actions
matching your allow rules resolve immediately") to step 3 ("everything else
goes to the classifier") — and auto mode's classifier then vetoes the exact
operation the rule was written to permit. Confirmed live: `gh pr merge 23
--merge --delete-branch 2>&1 | tail -3 && git checkout main` was denied as
`[Merge Without Review]` despite `Bash(gh pr merge:*)` being allowlisted; the
same merge run bare went through instantly.

The guard is deliberately narrow, because chaining is normally correct and
saves round-trips. A command is flagged only when it is **both** allowlisted
**and** in `sensitivePrefixes` (`gh pr merge|create|ready`, `gh release
create`, `git push|merge|rebase`) — the cases where losing the rule actually
costs something. A benign allowlisted command like `cat` is never guarded: the
classifier approves that pipeline anyway, so blocking it would be pure tax.

Two properties keep it from becoming the problem it solves:

- **It reads the real allow rules** from `~/.claude/settings.json` and
  `settings.local.json`, so a rule the user removes stops being guarded with
  nothing to edit here. A prefix with no allow rule is never flagged — there is
  no rule to lose.
- **It fails open.** Unparseable input, a missing settings file, or a non-Bash
  tool all pass through silently. `SplitTopLevel` errs toward seeing *fewer*
  separators, so exotic quoting under-reports rather than blocking a command
  that was fine. `2>&1` is a redirection, not a boundary, and an operator inside
  quotes belongs to the argument.

The matching rule for humans lives in `~/.claude/CLAUDE.md` under "Never chain
an allowlisted command"; this hook is its enforcement.

## doc-guard (`src/cmd/doc-guard/`)

A PostToolUse hook on Write and Edit that keeps documentation in the present
tense. It scans the text just written to a doc for change narration ("is now",
"no longer", "previously", "we renamed", "formerly", "as of v2", "Update:")
and hands every hit back to the model to rewrite. The write has already
happened, so it never blocks a tool call.

`internal/docguard` holds both halves. `Scan` matches high-precision phrases
only, skipping fenced code, inline code and quoted text, because a rule that
lists the banned phrases quotes them on purpose. `Applies` scopes it: `.md`,
`.mdx`, `.rst`, `.adoc`, `.txt` and READMEs, but not changelogs, release
notes, ADR logs, or state under `.claude/` (plans, archives, notes, inbox,
product state, memory). `CLAUDE.md`, skills and agent definitions are
documentation and are checked. `doc-guard scan <file|dir>…` audits existing
files (`path:line<TAB>phrase<TAB>text`, exit 1 on any hit). Codex has no hook,
so `~/.codex/AGENTS.md` tells Codex to run the scan itself. The rule for
humans lives in `~/.claude/CLAUDE.md` under "Documentation describes the
present".

## Skills management (`skills/skillctl`)

`skillctl` is the agent-facing tool for skills. Machine-first output: silent on
success, one tab-separated fact per line, no colour, no banners. A whole-system
health check is one line and ~40 characters.

```bash
skills/skillctl status [-v]     # skills N stale N broken N no-source N
skills/skillctl sync [--apply] [--mirrored]  # install everything stale (--mirrored: owner-repo skills only)
skills/skillctl install <name>… # install to mapped targets
skills/skillctl where <name>…   # targets + owner
skills/skillctl why <name>…     # source, ownership,each target and its path
skills/skillctl audit [-v]      # registry audit, one line
skills/skillctl targets         # symbolic target -> path
```

**`skills/skillmap.tsv` is the single source of truth** for "installed where and
why" — `name`, `targets`, `owner`, `family`, `bundle`. Nothing else records a skill's
targets or owner. `skillinstall.sh` is a thin human-facing shim over
`skillctl`, not a second implementation.

`owner` is `self` when the skill's files live in this repo, or the path of the
repo they are checked into — those are **mirrored** here. **claudecodetricks
authors every skill, for Claude Code and Codex, wherever its files live.** A
mirrored skill is edited by a claudecodetricks session in its owner repo (a
worktree branch and a PR there), then mirrored into `skills/<name>/` and ported.
No other project's session writes, restructures or ports a skill; one that
needs a skill change sends claudecodetricks a request.
`targets` of `-` means backup-only: registered so it is backed up, never
deployed. That is the normal state for most adopted skills, not a problem.

A mirrored skill installs straight from its owner path, so an owner change
reads as `stale` until it is pushed. The nightly job
(`skills/skill-2-codex/scripts/daily-sync.sh`) runs `skillctl sync --apply
--mirrored`, and a typed request ("push the hive skills") runs `skillctl install
<name>…`. `bundle` (`<path in skill>=<source file>`) copies a helper the owner
keeps outside the skill folder into every install: `hive-cards` and
`hive-store`, owned by `gravhl-hive-mind`, ship its root `hive-store.py` as
`scripts/hive-store.py` to the gravhl backend group (`gravbackend` for Claude
Code, `gravbackendcodex` for Codex). A target is a directory a session starts
in. Neither Claude Code nor Codex reads skills from a parent of the project
directory, so a group of repos gets a skill only by installing it into each
target.

**`sync` refuses to push over a target that is newer than its source** unless
`--force`. Installing is a one-way push, so a newer target means someone edited
the installed copy directly — pushing would destroy that edit silently.

## Codex skill mirror

Every globally-installed Claude Code skill is mirrored to Codex format under
`~/.agents/skills/`, generated from `skills/` into `codex-skills/` by
`/skill-2-codex`. The mirror is one-directional (Claude Code → Codex) and fully
regenerated, never diffed back.

```bash
skills/skill-2-codex/scripts/sync-all.sh --install --prune   # port every global skill
skills/skill-2-codex/scripts/install-daily.sh --status       # daily job state + last run
```

A launchd LaunchAgent (`com.x85446.codex-skill-sync`) runs the sync nightly at
03:15; logs land in `~/.claude/log/codex-sync/`, with a one-line `status.txt`.
Steady state is a 2-second no-op.

Two rules matter when editing a ported skill:

- **`.portstamp` protects judgment work.** A port marked `manual=true` (the
  whole iterate family) is never regenerated when its Claude source changes —
  the run reports it instead. `--force <skill>` is the deliberate override.
- **The sync refuses to install broken or over-cap output.** `validate.py`
  YAML-parses every generated port, requires a non-empty `name` and
  `description`, and checks the manifest against the cap; anything failing exits
  non-zero with the skills named, and nothing is installed. Descriptions are
  always emitted double-quoted — an unquoted `**Always invoke…` is a YAML alias,
  not text, and Codex skips the skill.
- **Codex's catalog budget is pinned at `[skills] max_context_tokens = 10000`**
  in `~/.codex/config.toml` — the maximum Codex accepts. Unset, it is 2% of the
  model's context window in tokens, or 8,000 characters when the window is
  unknown, so the budget would change with the model; pinned, it doesn't. Each
  implicitly-invocable skill costs one line, `- name: description (file: path)`,
  at ⌈bytes/4⌉ tokens, with descriptions cut at 1,024 chars — the **path counts**.
  The budget is shared with Codex's own `.system` skills and every enabled
  plugin's skills. `scripts/manifest.py` is that cost model; `validate.py` and
  `diet.py` both use it. Overflow is silent: descriptions are **shortened
  first**, round-robin, and the tail is where the least-common trigger phrases
  live; skills are omitted, with a warning, only after that. Only
  implicitly-invocable skills spend it, and in Codex disabling implicit
  invocation does *not* block delegation — so children of a meta are folded to
  explicit-only for free (`FOLD_CHILDREN_OF` in `sync-all.sh`).
- **The description can never move to another file** — it is Codex's only
  routing signal. `scripts/diet.py` instead relocates the non-routing prose in a
  description (what the skill does, where it stores state) into a
  `## What this skill does` body section, which loads on trigger. Trigger
  phrases and negative scope always stay. It runs automatically against what
  the other listed skills leave of the budget, with no margin; `validate.py`
  refuses to install a broken or over-budget port, and fails outright when no
  budget is configured.

## Docs template (`docstemplate/`)

`docstemplate/` is the master template for the `docs/` tree of every repo, and
the tool that keeps each repo's copy merged with it.
`docstemplate/manifest.tsv` is the single source of truth for the layout: one
row per path, relative to `<repo>/docs`, with a mode.

- `sync`: real files in every repo, merged both ways with the master.
  `engineering/requirements/generic/` and `ops/requirements/generic/` are the
  case: the requirements that hold across all products and across all deployed
  environments. A session edits them in whichever repo it works in.
- `copy`: copied once when absent, then owned by the repo and never
  overwritten.
- `dir`: a directory the repo fills, such as
  `engineering/requirements/product/`. The template holds nothing for it.

```bash
docstemplate/docstemplate hub sync             # collect edits, land the master, update the repos that changed
docstemplate/docstemplate hub sync --all       # also bring idle repos up to the master
docstemplate/docstemplate hub conflicts        # conflicts the last run left open
docstemplate/docstemplate watch install        # launchd tick every 60 seconds
docstemplate/docstemplate watch status         # the schedule and the last run
docstemplate/docstemplate repo status <repo>   # how one working tree departs from the master
docstemplate/docstemplate repo pull <repo>     # bring one working tree up to the master
docstemplate/docstemplate manifest check       # manifest and template tree agree
python3 -m unittest discover -s docstemplate/tests
```

The master is the template as committed on origin's default branch, never a
working tree or a feature branch. Each repo's `docs/.docstemplate.tsv` stamps
every shared file with the master version it last synced to, which is the base
of the next three-way merge. `hub sync` reads each registered repo's
default branch as origin holds it, merges every repo's edits into
the master, lands that commit, and then gives each repo that changed one sync
commit. It builds that commit without a checkout, so no working tree and no
local hook takes part, and the commit carries `[skip ci]` unless the default
branch requires status checks. An idle repo is
reported `stale` and costs no commit. Overlapping edits are a `conflict`: the
repo's copy stays as it is until a session here puts the standing wording into
the master and runs `hub resolve <repo> <path>`. A file deleted in one repo is
reported and never spread; shared files are deleted in the master. One repo's
failure is `skipped` and never stops the run. After a commit lands, the
registered clone fast-forwards its default branch when that loses no work.

`watch install` schedules `watch run` with launchd, one tick a minute. A tick
costs one call to this repo's origin. It runs `hub sync --all` when the
template's `docs/` or `manifest.tsv` changed, 15 minutes after a run that left
something open, and every 15 minutes to collect edits made in the repos.
`pr` landing needs a GitHub origin. A repo whose merge to the default branch
deploys, or whose `docs/` is the source of a published site with no exclusion
for `engineering/`, `pm/`, `ops/` and `tests/`, is registered only once that is
settled.

The registry of repos and the conflict queue live in `~/.claude/docstemplate/`,
outside this public repo. A file named `.rules.md` holds the rules for writing
every other file in its directory, and shared content names no product.
`docstemplate/README.md` holds the full rules.

## Build & Development Commands

### Core Commands
```bash
# Build all binaries (default target)
make build

# Clean and rebuild
make rebuild

# Remove built binaries
make clean

# Show available make targets
make help
```

### Testing Commands
```bash
# Run all tests (unit + hook tests)
make test

# Run only Go unit tests
make test-unit

# Run only hook integration tests
make test-hook

# Generate coverage report
make coverage

# Generate HTML coverage report and open in browser
make coverage-html
```

### Quality Checks
```bash
# Format all Go source files
make fmt

# Check if files are formatted (CI-friendly)
make fmt-check

# Run go vet
make vet

# Run golangci-lint (if installed)
make lint

# Run all quality checks (fmt-check, vet, test-unit)
make check
```

### Dependency Management
```bash
# Install and tidy Go dependencies
make deps

# Verify dependencies
make deps-check

# Update all dependencies to latest versions
make deps-update
```

### Installation
```bash
# Install hooks to ~/.claude/hooks/
make install

# Uninstall hooks
make uninstall
```

### Development Tools
```bash
# Watch for changes and rebuild (requires fswatch or inotifywait)
make watch

# Display version information
make version

# Display build configuration and status
make info

# Verbose mode (show all commands)
make V=1 build
```

### Building Individual Binaries
The Makefile automatically tracks dependencies and rebuilds only when necessary:
```bash
make plugins/session-hooks/hooks/voice-announcer
make plugins/session-hooks/hooks/session-logger
make plugins/session-hooks/hooks/git-committer
```

## Architecture

### Hook System Integration

All three binaries follow the Claude Code hooks protocol:
- **Input**: JSON via stdin conforming to `hooks.HookInput` structure (src/pkg/hooks/types.go:4)
- **Output**: Stderr for user-visible messages, exit code 0 always
- **Event Types**: Notification, UserPromptSubmit, PostToolUse, Stop

### Package Structure

```
src/
├── cmd/                          # Binary entry points (main.go files)
│   ├── voice-announcer/          # TTS event announcements
│   ├── session-logger/           # AI-powered session logging
│   └── git-committer/            # Auto-commit with Conventional Commits
├── internal/                     # Internal implementation packages
│   ├── claude/                   # Claude API client for summarization
│   │   ├── client.go            # HTTP client for Messages API (Haiku)
│   │   └── summarizer.go        # Transcript parsing & summarization
│   ├── git/                     # Git operations wrapper
│   │   ├── commit.go            # Core git commands (stage, commit, status)
│   │   └── conventional.go      # Conventional Commits logic
│   └── voice/                   # Voice synthesis integration
└── pkg/
    └── hooks/                   # Shared types for hook protocol
        └── types.go             # HookInput, TranscriptEntry structs
```

### Component Behavior

**voice-announcer** (src/cmd/voice-announcer/main.go)
- Listens for: Notification, UserPromptSubmit, Stop events
- Generates context-aware messages based on event type (src/cmd/voice-announcer/main.go:47)
- Calls external `kokoroSay.sh` script for TTS via src/internal/voice/kokoro.go
- Non-blocking: continues if TTS unavailable

**session-logger** (src/cmd/session-logger/main.go)
- Listens for: Stop events only (main.go:31)
- Generates log entries with timestamp, project name, and summary (main.go:58-59)
- Parses JSONL transcript files to extract tool calls via src/internal/claude/summarizer.go
- Uses Claude 3.5 Haiku API to generate 8-word Conventional Commits summaries
- Writes to `~/.claude/log/cAudit-YYYY-MM-DD.log` (main.go:52)
- Falls back to basic logging if API key missing or transcript unavailable (main.go:75-89)

**git-committer** (src/cmd/git-committer/main.go)
- Listens for: PostToolUse (Write/Edit tools), Stop events
- **PostToolUse**: Auto-commits immediately after Write/Edit operations
  - Skips if not in git repo, file in gitignore, or in plan mode
  - Generates semantic commit messages via src/internal/git/conventional.go:23
  - Truncates messages to 50 chars
- **Stop**: Prompts user to commit any remaining uncommitted changes
  - Interactive y/n prompt on stderr

### Conventional Commits Logic

The git package implements automatic commit type detection (src/internal/git/conventional.go):

**Commit Types**:
- `feat`: Write tool (new files)
- `fix`: Edit tool with bug fix keywords
- `docs`: .md, .rst, README files
- `test`: Files/dirs containing "test" or "spec"
- `chore`: Config files (package.json, go.mod, Makefile, etc.)
- `refactor`: Edits with significant size changes
- `style`: Formatting changes
- `perf`: Performance improvements

**Scope Detection** (src/internal/git/conventional.go:78):
- Uses last directory name in path
- Falls back to filename without extension
- Omitted if scope > 20 chars

**Message Format**: `<type>(<scope>): <subject>` where subject uses imperative mood (add, update, modify).

### Claude API Integration

The session-logger uses Claude API for transcript summarization (src/internal/claude/):
- Model: `claude-3-5-haiku-20241022` (src/internal/claude/client.go:15)
- Max tokens: 30
- Endpoint: `https://api.anthropic.com/v1/messages`
- Cost: ~$0.005 per summary
- Requires: `ANTHROPIC_API_KEY` environment variable

**Transcript Processing** (src/internal/claude/summarizer.go:50):
- Parses JSONL line-by-line
- Extracts significant tool calls (Write, Edit, Read, Bash)
- Limits to last 20 tool calls to avoid large prompts
- Prompt enforces exactly 8 words, Conventional Commits format

## Configuration

**Required for session-logger**:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

**Required for voice-announcer**:
- `kokoroSay.sh` must be in PATH

## Testing Hooks Manually

```bash
# Voice announcer
echo '{"hook_event_name":"Stop","cwd":"/Users/travis/.claude"}' | \
  plugins/session-hooks/hooks/voice-announcer

# Session logger with transcript
echo '{"hook_event_name":"Stop","transcript_path":"/path/to/transcript.jsonl","cwd":"/Users/travis/.claude"}' | \
  plugins/session-hooks/hooks/session-logger

# Git committer PostToolUse event
echo '{"hook_event_name":"PostToolUse","tool_name":"Write","cwd":"'$(pwd)'","tool_input":{"file_path":"test.txt"},"permission_mode":"default"}' | \
  plugins/session-hooks/hooks/git-committer

# Git committer Stop event (requires git repo with uncommitted changes)
echo '{"hook_event_name":"Stop","cwd":"'$(pwd)'"}' | \
  plugins/session-hooks/hooks/git-committer
```

## Marketplace Integration

### Plugin Architecture

This repository follows Claude Code's marketplace plugin pattern, similar to [wshobson/agents](https://github.com/wshobson/agents):

**Directory Structure:**
```
claudecodetricks/
├── .claude-plugin/
│   └── marketplace.json          # Central marketplace registry
├── plugins/
│   └── session-hooks/            # Single plugin bundling 3 hooks
│       └── hooks/                # Hook executables
│           ├── voice-announcer
│           ├── session-logger
│           └── git-committer
├── src/                          # Go source code
└── Makefile
```

### Marketplace Definition

The marketplace is defined in `.claude-plugin/marketplace.json` (.claude-plugin/marketplace.json:1):

**Key Fields:**
- `source`: `"./plugins/session-hooks"` - Points to plugin directory (marketplace.json:15)
- `hooks`: Relative paths to executables from plugin root (marketplace.json:35-39)
- `category`: `"productivity"` - Plugin categorization (marketplace.json:33)
- `strict`: `false` - Marketplace entry serves as complete manifest (marketplace.json:34)

**Hook Paths:**
Paths in the `hooks` array are relative to the plugin's `source` directory:
```json
"source": "./plugins/session-hooks",
"hooks": [
  "./hooks/voice-announcer",      // Resolves to: ./plugins/session-hooks/hooks/voice-announcer
  "./hooks/session-logger",
  "./hooks/git-committer"
]
```

### Installation & Usage

**Add Marketplace:**
```bash
# Via Claude Code CLI
/plugin marketplace add /Users/travis/workspace/x85446/claudecodetricks

# Or manually edit ~/.claude/plugins/known_marketplaces.json:
{
  "claudecodetricks": {
    "source": {
      "source": "local",
      "path": "/Users/travis/workspace/x85446/claudecodetricks"
    },
    "installLocation": "/Users/travis/workspace/x85446/claudecodetricks",
    "lastUpdated": "2025-10-17T00:48:00.000Z"
  }
}
```

**Install Plugin:**
```bash
/plugin install session-hooks@claudecodetricks
```

**Enable/Disable:**
```bash
/plugin enable session-hooks@claudecodetricks
/plugin disable session-hooks@claudecodetricks
```

**Installation Locations:**
- Marketplace registry: `~/.claude/plugins/known_marketplaces.json`
- Plugin enablement: `~/.claude/settings.json` → `enabledPlugins.session-hooks@claudecodetricks`
- Session logs: `~/.claude/log/cAudit-*.log`
- Debug output: `/tmp/claudelog/` (stderr from hooks)

### Bundle Architecture

The `session-hooks` plugin uses a **bundled approach**:
- All three hooks install together as one unit
- Shared Go codebase in `src/` directory
- Common build infrastructure (Makefile)
- Unified versioning and releases

**Alternative Pattern:**
The [wshobson/agents](https://github.com/wshobson/agents) repository demonstrates a **single-purpose plugin** pattern where each plugin contains one focused capability. For this repository, that would mean three separate plugins (voice-announcer, session-logger, git-committer) with individual marketplace entries. The current bundled approach prioritizes simplicity and shared infrastructure.

## Key Implementation Details

### Makefile Features
The Makefile includes:
- **Automatic versioning**: Embeds git commit, tag, and build time into binaries via `-ldflags`
- **Colored output**: Green for success, yellow for warnings, blue for info, cyan for version details
- **Verbose mode**: `V=1` flag shows all executed commands
- **Dependency tracking**: Rebuilds only when source files change
- **Tool checking**: Verifies required tools (Go, gofmt, etc.) are installed
- **Graceful degradation**: Lints only if golangci-lint is installed
- **Coverage reporting**: Generates both text and HTML coverage reports
- **Watch mode**: Auto-rebuild on file changes (requires fswatch/inotifywait)
- **Comprehensive help**: Self-documenting via `##` comments

Version information is embedded at build time:
```bash
LDFLAGS += -X main.Version=$(VERSION)
LDFLAGS += -X main.Commit=$(GIT_COMMIT)
LDFLAGS += -X main.BuildTime=$(BUILD_TIME)
```

### Go Module
- Module path: `github.com/x85446/claudecodetricks`
- Go version: 1.25.3
- No external dependencies (uses only stdlib)

### Build Flags
- `-ldflags="-s -w"`: Strip debug info and symbol table for smaller binaries
- `-trimpath`: Remove absolute paths from binaries for reproducible builds
- Race detector enabled in tests: `go test -race`

### Error Handling Philosophy
All hooks exit with code 0 regardless of errors to avoid blocking Claude Code operation. Errors are logged to stderr for debugging but do not interrupt workflow.

### Git Operations
All git commands are executed via `os/exec` package (src/internal/git/commit.go). The `git-committer` uses:
- `git rev-parse --git-dir`: Check if in git repo (commit.go:14)
- `git status --porcelain`: Get modified files (commit.go:21, commit.go:59)
- `git add <files>`: Stage files (commit.go:33)
- `git commit -m <message>`: Create commit (commit.go:46)
- `git check-ignore <file>`: Check gitignore status (commit.go:85)
- `git rev-parse --show-toplevel`: Get repo root (commit.go:92)

The `PromptUser` function (commit.go:119) provides interactive y/n prompts on stderr for the Stop event handler.

### Transcript Format
Claude Code transcripts are JSONL files where each line is a `TranscriptEntry` (src/pkg/hooks/types.go:16). Tool use appears in `content` blocks with `type: "tool_use"` and nested `ToolUseBlock` containing tool name and input parameters.
