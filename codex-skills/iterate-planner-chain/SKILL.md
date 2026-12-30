---
name: "iterate-planner-chain"
description: "iterate-planner child (invoked via $ip chain): plans an installer, upgrader, builder or other staged run as a resume loop with checkpoints. Returns steps, writes no plan."
---


<!-- version: FAMILY version, shared by every iterate skill — never bump this file alone. `skillctl family iterate set X.Y.Z` stamps all members at once; drift between them is a defect, not a state. -->

# $iterate-planner-chain — plan a chain as a resume loop

**Version:** iterate family 5.36.0

<!-- codex-port: Codex frontmatter permits only name and description, so the
     version lives here in the body. Read it from this line when stamping a
     plan's planner-version / executor-version. -->


A **chain** is a program that runs ordered stages against a target, where each
stage needs the result of the stage before it: an installer, an upgrader, a
migrator, a provisioner, a builder, a compile or packaging pipeline, as a script
or a binary. One full run takes minutes, and a failure at stage N hides every
error after N.

## Usage

Argument: "<the chain to build, e.g. \"installer for the edge agent on Ubuntu 24.04\">". `$1` is its first word; `$ARGUMENTS` is the whole thing.

<!-- codex-port: `argument-hint` has no Codex frontmatter home; folded into this Usage section. Argument substitution is documented for Codex custom prompts but not for skills, so the meaning is stated in prose rather than left to the token alone. -->

## Dependencies

Invoked with Codex's explicit `$name` syntax. Each must also exist under Codex's skill-discovery path or the call will not resolve:

- `$dev-makefiles` — ported.
- `$ip` — ported.
- `$iterate` — ported.
- `$iterate-planner` — ported.
- `$izmachine` — ported.
- `$testmaster-derive` — ported.
- `$uxmaster` — ported.

This sub-planner writes the **chain block**: the steps, validations and
constraints that make `$iterate` build a chain with the resume loop.
`$iterate-planner` folds the block into the plan it is writing. The sub-planner
writes no plan file and executes nothing.

## Why the loop

Take a chain of 30 stages with one error in each. Rerunning from stage 1 after
every fix costs 1+2+…+30 = 465 stage runs to find the 30 errors. Resuming at the
failed stage costs 60. Restart is quadratic in the number of stages and resume is
linear. The clean pass and the confirmation pass then catch what resuming can
hide: state repaired by hand on the target.

## How it is reached

- **From a planning pass.** `$iterate-planner` Step 4.5 detects chain work, or
  the request carries the `chain` modifier (`$ip chain <task>`). Produce the block
  for the plan in progress and return to the planner's workflow.
- **From a direct `$iterate <task>` run.** The executor asks for the block before
  it writes its state file. Produce the block and return it.
- **Typed by the user** (`$iterate-planner-chain <task>`). Invoke
  `iterate-planner` through explicit `$name` invocation, with `chain <the user's arguments>`
  as its arguments, then continue in the planner. This procedure is already
  loaded, so the planner follows it without invoking this skill again.
- **`version`.** Answer as every family skill does: the family version from disk
  (`grep -m1 '^version:' ~/.agents/skills/iterate/SKILL.md`) plus
  `iterate-run version`. Stop.

## The loop

| Pass | Starts at | Ends when |
|---|---|---|
| **Write** | nothing | every stage is written and none is a stub |
| **Debug pass** | `clean`, once | the last stage passes |
| **Re-verify** | the checkpoint before each touched stage | every touched stage passes alone |
| **Clean pass** | `clean`, every attempt | one full run has zero errors and zero hand-fixes |
| **Confirmation pass** | `clean` | one more full run passes with the harness off |

The debug pass handles an error this way:

1. Name the stage that failed.
2. Fix the cause in the chain's code. A fix that exists only on the target is
   not a fix.
3. Restore the checkpoint taken before that stage and resume at that stage.
4. When the stage cannot be re-entered (no checkpoint precedes it, or the stage
   is irreversible on the target), also repair the target by hand to the state
   the stage leaves, log the hand-fix, and resume at the next stage.
5. Continue to the last stage. The debug pass starts at stage 1 once.

An error in the clean pass goes back through steps 1 to 5 at the failed stage.
The clean pass then starts again from `clean`. An error in the confirmation pass
returns to the clean pass.

## The eight properties

Four belong to the chain and ship in it. Four belong to the **harness**: the
worker's own tooling for building the chain fast. The shipped chain never needs
the harness and never names it.

| # | Property | Belongs to | Block step |
|---|---|---|---|
| 1 | Checkpoint after every green stage | harness | C1, C3 |
| 2 | Idempotent stages | chain | C2, C5 |
| 3 | Postcondition check per stage | chain | C2 |
| 4 | Preflight stage | chain | C2, C5 |
| 5 | Addressable stages | chain | C2 |
| 6 | Parallel stage debugging | harness | C4 |
| 7 | Download cache | harness | C1, off in C6 |
| 8 | Lint and dry run before a run | lint: harness, dry run: chain | C2 |

1. **Checkpoint.** The harness saves the target after every green stage, so a
   failed stage N restarts from checkpoint N-1. On a machine target the
   checkpoint is a guest snapshot through `$izmachine`: `clean` before stage 1,
   `stage-<nn>` after each green stage. On a work-tree target it is a copy or a
   container layer of the tree, or the build tool's own stage cache when that
   restores the stage's inputs exactly.
2. **Idempotent stages.** Every stage checks before it acts. A stage that is
   already done exits 0 and changes nothing, so a full rerun skips finished
   stages in seconds.
3. **Postcondition.** Every stage ends by checking its own result. An error
   then surfaces at the stage that caused it, not ten stages later.
4. **Preflight.** Stage 1 checks everything a later stage needs: disk, memory,
   network reach, OS and architecture, tool versions, ports, privileges,
   credentials. It changes nothing on the target, and it reports every missing
   item in one run.
5. **Addressable stages.** The chain lists its stages, starts from a named
   stage, runs one stage alone, and records completed stages in a state file.
   The default spelling is `--list`, `--from <stage>`, `--only <stage>`; a
   project with its own CLI grammar keeps that grammar.
6. **Parallel stage debugging.** After the debug pass, a checkpoint exists
   before every stage. Each touched stage runs alone on a clone of its
   predecessor's checkpoint, and the clones run at once.
7. **Download cache.** The cache serves the speed of the worker that builds the
   chain: repeated runs fetch each download once. It sits outside the chain, as
   a caching proxy or a host directory that the harness points the target at.
   The chain's code, config and shipped artifact never reference it, and the
   confirmation pass runs with it off.
8. **Lint and dry run.** Before every run the worker runs the language's syntax
   check (`bash -n`, `python -m py_compile`, `go vet`) and its static analyzer.
   The chain has a `--dry-run` that walks every stage and changes nothing.

## Steps

### 1. Draw the stage map

Read the request, the existing scripts and the docs. List every stage in order:
number, name, what it does, its postcondition, and whether it can be re-entered.
Stage 1 is preflight. When the request leaves stages open, write the stages it
implies and mark the map `Inferred:`. The write step completes the map, and
`--list` prints its final form.

### 2. Name the target and its `clean` state

The target is what the chain runs against. `clean` is the state a first-time
user starts from.

| Chain | Target | `clean` |
|---|---|---|
| Installer, provisioner | a machine | a fresh guest of the target OS and version |
| Upgrader, migrator | a machine | the release it upgrades from, installed and holding data |
| Builder, compile or packaging pipeline | a work tree | a fresh checkout on a guest that holds only the documented prerequisites |

Write the machine as a need (kind, OS, version). `$izmachine` places it, and the
block names no host. A chain with several targets (three operating systems, two
starting versions) gets one loop per target, and the targets run concurrently.

### 3. Write the block

Write these six pairs in this order. Replace every `<…>` and keep the rest.
`$iterate-planner` renumbers them into the plan and tags each step.

```
C1a. Stand up the chain harness for <chain>: the target as an izmachine need
     (<kind, OS, version>), a `clean` checkpoint, and a download cache outside
     the chain. [skill: $izmachine]
C1b. The need resolves and a command runs on the target; `clean` restores; a
     second fetch of one chain download comes from the cache; a search of the
     chain's source finds no reference to the cache.

C2a. Write <chain> to completion, all <N> stages, before the first run: stage 1
     is preflight; every stage checks before it acts and ends with a check of
     its own result; stages are addressable (`--list`, `--from`, `--only`,
     `--dry-run`) with a state file of completed stages.
C2b. Lint is clean (<syntax check and analyzer>); `<chain> --list` prints stages
     1 to <N> in map order; `<chain> --dry-run` walks every stage, changes
     nothing on the target and exits 0.

C3a. Debug pass: run <chain> from `clean`. At each error, fix the cause in the
     chain's code, restore the checkpoint before the failed stage and resume
     there with `--from`. Checkpoint after every green stage. Continue to
     stage <N>. [skill: $izmachine]
C3b. Stage <N>'s postcondition passes on the target; the log holds one
     `stage <n>: <error> → <fix commit>` line per failure and one
     `hand-fixed: stage <n> — <what>` line per hand repair; the pass started at
     stage 1 once.

C4a. Re-verify every stage the debug pass fixed or hand-fixed: run it alone
     with `--only` on a clone of its predecessor's checkpoint, all clones at
     once. Fix what fails and run that stage again. [skill: $izmachine]
C4b. Every touched stage passes its postcondition on a clone that carries no
     hand repair; the clones are destroyed.

C5a. Clean pass: restore `clean` and run <chain> from stage 1 to stage <N> with
     no intervention. An error goes back through the debug loop at that stage,
     and this pass starts again from `clean`. Then run <chain> a second time on
     the finished target. [skill: $izmachine]
C5b. One run from `clean` exits 0 with every postcondition green, zero errors
     and zero hand-fixes; the second run exits 0 and reports every stage already
     done; preflight on a target that lacks <one prerequisite> fails before any
     stage changes the target and names what is missing.

C6a. Confirmation pass: restore `clean` and run <chain> once more as its user
     runs it: the shipped command, the cache off, no checkpoints. An error
     returns to the clean pass. [skill: $izmachine]
C6b. The run exits 0; <the product's own acceptance check>; the shipped artifact
     holds no reference to the cache or the harness.
```

The acceptance check in C6b is the product's, in real use: the installed service
answers, the built artifact runs, the upgraded data is intact.

C2a's skill tag follows the nature of the work: `$dev-makefiles` when the chain
is the build, `$uxmaster` when it is a CLI with its own grammar, otherwise
`[skill: none — chain code]`.

### 4. Write the constraints

```
- Chain: <chain> — <N> stages on <target>; passes: debug (step <a>), re-verify (step <b>), clean (step <c>), confirmation (step <d>)
- Chain: resume, never restart — a failed stage is fixed in the chain's code and re-entered from the checkpoint before it; only the clean pass and the confirmation pass start at stage 1
- Chain: written to completion before the first run
- Chain: the harness is the worker's — checkpoints, clones and the download cache stay outside the chain, and the confirmation pass runs with them off
- Chain: a pass is a run of the deliverable, not a test — it runs under `iterate-run run` at whatever length it takes
```

### 5. State the behavior for the test scan

Hand `$iterate-planner` Step 5.9 these statements, in the chain's own terms, so
`$testmaster-derive` derives bounded cases from them:

- Preflight refuses a target that lacks a prerequisite, names every missing
  item, and changes nothing.
- A finished stage that runs again exits 0 and changes nothing.
- `--from <stage>` refuses when an earlier stage has not completed.
- A stage interrupted halfway completes on the next run.

A full run from `clean` is never a test case. The passes prove it.

### 6. Hand back the block

Return this, and nothing else:

```
chain: <name> — <N> stages on <target>; clean = <definition>
stages: 1 preflight · 2 <name> · … · <N> <name>
steps: C1 to C6, each Na/Nb pair in full
constraints: the Chain: lines
test requirements: the statements from step 5
```

## Changing a chain that exists

When the plan changes stages of an existing chain, the block keeps its six pairs
with these differences:

- C2 changes the touched stages and gives each of them properties 2, 3 and 4.
  A chain with no addressable stages gains property 5 first, across every
  stage, because the loop cannot resume without it.
- C3 builds the checkpoints with one run of the chain as it stands, then starts
  at the earliest touched stage.
- C5 and C6 run in full. A changed stage can break a later one.

## Rules

1. **Return the block; write nothing.** The plan file belongs to
   `$iterate-planner` and execution to `$iterate`.
2. **Ask nothing.** A stage detail the request leaves open is an `Inferred:`
   provenance line, never a question.
3. **The passes and their order are fixed.** Only the user's own words drop a
   pass ("no confirmation pass"), and the block then carries one line naming
   the pass and quoting them. The planner's `skip` modifier removes the
   standing finishers and never a pass.
4. **Name a need, never a host.** `$izmachine` places every target and clone.
5. **Harness tools follow the free-and-permissive default.** The planner's
   Step 5.6 gives each one its `License:` and `Cost:` line.
6. **Write no halt step.** A pass that fails loops back; it never stops the plan.
7. **Provenance.** C2 carries the user's ask. C1 and C3 to C6 carry
   `Standing rule: chain resume loop ($iterate-planner-chain)`.
