---
name: "dev-makefiles"
description: "Governs ALL build/automation work in any repo that has (or should have) a Makefile — building, compiling, adding build targets, wiring test/install/run/docs automation. Use when creating or modifying a Makefile, adding make targets, setting up a build system, creating makehelp.sh, migrating to the 2-layer convention, or whenever a plan step builds, compiles, or scripts a repeatable dev task — that work goes through make targets per this skill, not ad-hoc shell commands."
---


# Building Makefiles

**Version:** 1.5.0

<!-- codex-port: Codex frontmatter permits only name and description, so the
     version lives here in the body. Read it from this line when stamping a
     plan's planner-version / executor-version. -->


Create and maintain Makefiles using the 2-layer system. If `$ARGUMENTS` is provided, interpret it as the task (e.g., "add test-e2e target", "create new Makefile for Python project", "migrate existing Makefile").

## Usage

Argument: "[action] [details]". `$1` is its first word; `$ARGUMENTS` is the whole thing.

<!-- codex-port: `argument-hint` has no Codex frontmatter home; folded into this Usage section. Argument substitution is documented for Codex custom prompts but not for skills, so the meaning is stated in prose rather than left to the token alone. -->

## Dependencies

Invoked with Codex's explicit `$name` syntax. Each must also exist under Codex's skill-discovery path or the call will not resolve:

- `$tutorial` — ported.

## Task Workflow

Follow these steps in order. The first decision determines which path to take.

### Step 1: Inventory EVERY Makefile in the repo

**Never assume there is one Makefile.** Repos routinely carry several — a root build, an experiment, a subpackage — at different conformance levels. Finding one that already conforms is not a reason to stop looking.

1. Discover them all:
   ```bash
   find . -name Makefile -not -path '*/vendor/*' -not -path '*/node_modules/*' -not -path '*/.git/*'
   ```
2. For each: does a sibling `makehelp.sh` exist, how many `##@` section headers does it have, and **does it define `all`, `run` and `docs`**?
3. Identify the project's language/toolchain (go.mod, package.json, Cargo.toml, pyproject.toml, etc.)
4. **Print the inventory with a path assigned to each, before changing anything:**

   | Makefile | makehelp.sh | `##@` | `all` | `run` | `docs` | Path |
   |---|---|---|---|---|---|---|
   | `./Makefile` | no | 0 | no | no | no | **C — migrate** |
   | `./experiment/policing/Makefile` | yes | 7 | `proto build` | no | no | B — maintain (**add `run`**, **add `##@ Docs`**, **normalize `all`**) |

   A missing `all`, `run` or `##@ Docs` section is a defect on every row it appears on, including rows that
   are otherwise conforming. Record what an existing `all` actually depends on — anything other than `build`
   and `docs` needs normalizing, not preserving.

Every first-party Makefile gets a path. Vendored and third-party Makefiles are excluded — list them as excluded rather than omitting them silently.

### Step 2: Apply the right path to EACH Makefile

The path is chosen **per Makefile**, not per invocation. A repo with a non-conforming root and a conforming subproject needs Path C *and* Path B in the same run — they are independent, and a conforming Makefile elsewhere never excuses skipping a non-conforming one. Do the Path C migrations first, then the Path B maintenance.

**Path A — New Makefile (no Makefile exists):**
1. Identify the project's toolchain from existing config files
2. Set the Variables section using the Toolchain Adaptation table below
3. Generate both `Makefile` and `makehelp.sh` from the templates
4. Replace all `myapp` placeholders with the actual binary/project name
5. **Decide what `run` does** using the run ladder below, and write that into the target's help text
6. Confirm `all: build docs` is present — the template ships it; don't delete it as redundant
7. **Adapt the `##@ Docs` section** using the docs ladder below: the API generator, the site build, the preview command
8. Make makehelp.sh executable: `chmod +x makehelp.sh`

**Path B — Add/modify targets (Makefile exists and follows 2-layer convention):**
0. **If `all`, `run` or the `##@ Docs` section is missing, adding it is part of this pass** — not a follow-up.
   An `all` that depends on anything besides `build` and `docs` gets normalized now (see `all` below)
1. Read the existing Makefile and makehelp.sh
2. Identify the correct `##@` section for the new target
3. Add the target with `.PHONY`, `## help text`, and recipe
4. If the recipe needs >10 lines or OS branching, delegate to makehelp.sh
5. If delegating: add both the `cmd_function()` and dispatcher entry in makehelp.sh

**Path C — Migrate existing Makefile (exists but doesn't follow 2-layer convention):**
1. Read the existing Makefile thoroughly — preserve ALL existing targets and behavior
2. Reorganize targets into the eight `##@` sections (General, Build, Test, Quality, Docs, Install, Development, Cleanup)
3. Add `.PHONY` declarations and `## help text` to every target
4. Add the `help` target and awk recipe
5. Extract any inline shell logic >10 lines into a new makehelp.sh
6. Create makehelp.sh with dispatcher if any logic was extracted
7. **Add `run` if the Makefile doesn't have one** — the run ladder below picks what it does
8. **Add the `##@ Docs` section** — existing documentation targets move into it under the `docs-*` names;
   the docs ladder below fills in what is missing
9. **Reconcile `all`**: absent, add `all: build docs`; present and depending on anything else, fold those
   prerequisites into `build` or `docs` and reduce `all` to those two
10. Verify: every original target still works the same way — `make all` included, which goes through `build` and `docs`

### Step 3: Validate

Validate **each** Makefile from the Step 1 inventory:

- Run `make help` to verify help output renders correctly
- Confirm all `##@` sections appear with their targets
- **Run `make all` and confirm it builds everything, documentation included**, through `build` and `docs` and nothing else
- **Run `make docs`** and confirm the output lands in `$(DOCS_OUT)`; run `make docs-check` and confirm it passes on clean docs and fails on a broken relative link
- **Start `make docs-serve` under a timeout** and confirm it prints its URL and serves a page; confirm `make docs-run` does the same
- **Run `make clean`** and confirm `$(DOCS_OUT)` is gone and the hand-written docs are untouched
- **Confirm `run` appears in `make help`, and that its help text names the actual thing it runs** — "Run development version" is not a passing help line
- **Actually run `make run`.** It must build and reach the software's working state. For a long-running process, start it under a timeout (`timeout 15 make run`) and confirm it reaches its ready line rather than waiting for it to exit; kill it and confirm the terminal is clean
- If makehelp.sh was created/modified, verify it's executable and the dispatcher covers all delegated targets

Then **re-print the Step 1 inventory with an outcome on every row** — `migrated`, `maintained`, `already conforming`, `excluded (vendored)`, or `untouched (<reason>)`. A Makefile that appeared in the inventory and has no outcome is an incomplete run, not a finished one.

## The 2-Layer System

```
+-------------------------------------+
|           Makefile                   |  <- Declarative interface (WHAT)
|  targets, dependencies, help text   |     Short commands, readable
+-----------+-------------------------+
            | delegates via @./makehelp.sh <cmd>
+-----------v-------------------------+
|          makehelp.sh                 |  <- Imperative logic (HOW)
|  OS branching, multi-step ops,      |     Testable, maintainable
|  anything >10 lines                 |
+-------------------------------------+
```

## The Mantra (3 Rules)

1. **"If it's a build-time operation, it's in make"** — compiling, testing, linting, formatting, building docs, installing dev tools
2. **"If it's a runtime operation, it's in the CLI"** — daemon management, service lifecycle, version queries
3. **"Complex shell logic belongs in makehelp.sh, not inline"** — anything >10 lines, OS branching, multi-step ops

## `make all` — everything, through two targets

All means all: `make all` builds the software and its documentation. `.DEFAULT_GOAL := help` means bare
`make` prints help — but GNU convention, CI scripts and `make && make install` habits all type `all`. So
**every Makefile ships `all` with exactly two prerequisites, `build` and `docs`**, under `##@ Build`, no recipe:

```makefile
.PHONY: all
all: build docs  ## Build everything: binaries and documentation
```

**Never give `all` a recipe or a third prerequisite.** `all: check-tools build docs` and `all: proto build docs`
are the failure mode: `make all` then does work that neither `make build` nor `make docs` does, and nobody can
say which command CI should call. Whatever an existing `all` does beyond those two belongs *in* `build` or
*in* `docs`. `build` is the one path that builds the software; `docs` is the one path that builds the docs.

`all` is never the `.DEFAULT_GOAL` — `help` is. Help text calling `all` "the default target" is the artifact
a migration leaves behind most often.

## `make run` — the target every Makefile ships

Two commands tell a stranger what a repo is: `make help` lists what they *can* do, and **`make run` shows them
the software doing its job**. `run` is therefore mandatory — in a new Makefile, in a migration, in a
maintenance pass on a Makefile that somehow never had one.

**The contract:**

- `run` depends on `build`, so it always exercises current code.
- `run` performs **the most common thing the software is designed to do** — the thing the README leads with,
  the reason someone installed it. Not `--help`. Not `--version`. Not a test suite standing in for a demo.
- `run` needs no arguments to be useful. `make run` with nothing after it does something real.
- `run` accepts `ARGS` for everything else: `make run ARGS="vm list --json"`.
- Its help text names the actual behavior: `## Run the dashboard at http://localhost:8080`, not
  `## Run development version`.

### The run ladder — pick the first row that matches the project

| Project shape | `make run` does |
|---|---|
| Single app or CLI binary | Runs it with the invocation the README leads with |
| Long-running service / server / daemon | Starts it in the foreground in dev mode, on its default port, printing the URL; `Ctrl-C` exits clean |
| CLI with subcommands | The most common subcommand (`serve`, `status`, `list`), overridable via `ARGS` |
| TUI / interactive app | Launches the interface |
| Multiple binaries | The **primary** one — the binary named after the repo, or the one the README leads with; each other binary gets its own `run-<name>` |
| Web frontend | The dev server (`npm run dev`), printing the URL |
| Data pipeline / batch job | One representative run against sample or fixture data — never against production inputs |
| Library with an example/demo | The canonical example program |
| Library with nothing runnable | The smoke path that proves the library works (a doc example, an example test), with one line saying that's what it is |

When two rows are arguable, pick the one a new contributor would want after `make build` — and record the
choice in the target's help text so nobody re-litigates it.

### Rules

- **Never leave `run` out**, and never stub it with `@echo "nothing to run"`. Every project can demonstrate
  itself; the bottom row of the ladder is the floor, not an excuse.
- **Never make `run` destructive.** It must be safe to type blind — no production endpoints, no writes
  outside the repo and its normal dev state, no `sudo`. Destructive work lives behind its own named target.
- **`run` fails loudly and usefully.** Missing config, missing service, missing credential → say which one and
  print the exact command that fixes it. Never a stack trace, never a silent exit 0.
- **Keep `run` in `##@ Development`** alongside `dev` and `cycle`.

## `make docs` — the eighth section

`##@ Docs` sits between Quality and Install. Every Makefile ships all six targets:

| Target | Depends on | Does |
|---|---|---|
| `docs` | `docs-api` | Builds the complete documentation set into `$(DOCS_OUT)` |
| `docs-api` | — | Generates the API reference from source |
| `docs-check` | — | Fails on change narration (`doc-guard scan`) and on a relative Markdown link that resolves to no file |
| `docs-serve` | `docs` | Previews `$(DOCS_OUT)` in the foreground, printing the URL; `Ctrl-C` exits clean |
| `docs-run` | `docs-serve` | Alias for `docs-serve`, no recipe |
| `docs-tutorial` | — | Launches `docs/tutorials/run.sh`, the menu the `$tutorial` skill builds |

### The docs ladder — pick the first row that matches the project

| Project shape | `make docs` builds | `make docs-serve` runs |
|---|---|---|
| Site generator configured (`mkdocs.yml`, `book.toml`, Sphinx `conf.py`, Docusaurus, Hugo) | The site, into `$(DOCS_OUT)` | The generator's own server |
| Markdown under `docs/`, no generator | A copy of `docs/` beside the generated API reference | `python3 -m http.server` on `$(DOCS_OUT)` |
| No `docs/` directory | The API reference alone | `python3 -m http.server` on `$(DOCS_OUT)` |

### Rules

- **Generated output goes to `$(DOCS_OUT)` (`./build/docs`) and nowhere else.** `clean` removes `$(DOCS_OUT)`
  and never touches `docs/`: hand-written documentation is source.
- **`check` depends on `docs-check`**, so docs that narrate a change or link to a missing file fail the same
  gate as a lint error.
- **`docs-check` runs offline.** It checks relative links only; it never fetches a URL.
- **`docs-check` skips the narration scan with one line on stderr when `doc-guard` is absent**, and still
  checks links. It looks for `doc-guard` on `PATH`, then at `~/.claude/hooks/doc-guard`.
- **`docs-tutorial` fails with the fix** when `docs/tutorials/run.sh` is absent: it names the `$tutorial`
  skill and exits non-zero. It is in no dependency chain, so nothing else breaks.
- **`prereqs` installs the documentation tooling** `docs` needs, so `make all` works on a fresh checkout.
- **Documentation tooling follows the free-and-permissive default**: `go doc`, `cargo doc`, `pdoc`, TypeDoc,
  MkDocs, mdBook and Sphinx all qualify.

## Toolchain Adaptation

When creating a Makefile, set the Variables section based on the project's language. Use this table:

| Variable | Go | Node/TypeScript | Python | Rust | Generic |
|----------|----|----|--------|------|---------|
| `BUILD_CMD` | `go build` | `npm run build` | `python -m build` | `cargo build` | `echo "no build step"` |
| `TEST_CMD` | `go test ./...` | `npm test` | `pytest` | `cargo test` | `echo "no tests"` |
| `LINT_CMD` | `golangci-lint run` | `eslint .` | `ruff check .` | `cargo clippy` | `echo "no linter"` |
| `FMT_CMD` | `gofmt -w .` | `prettier --write .` | `ruff format .` | `cargo fmt` | `echo "no formatter"` |
| `BINARY_DIR` | `./bin` | `./dist` | `./dist` | `./target` | `./build` |
| `COVERAGE_FILE` | `coverage.out` | `coverage/lcov.info` | `htmlcov/` | `tarpaulin-report.html` | `coverage/` |
| `docs-api` runs | `go doc -all` per package | `typedoc --out` | `pdoc -o` | `cargo doc --no-deps` | `echo "no API reference"` |
| `DOCS_OUT` | `./build/docs` | `./build/docs` | `./build/docs` | `./build/docs` | `./build/docs` |
| `CLEAN_EXTRAS` | `vendor` | `node_modules` | `__pycache__ *.egg-info .venv` | `target` | _(none)_ |

For the `build` target recipe, adapt accordingly:
- **Go**: `@$(BUILD_CMD) -o $(BINARY_DIR)/myapp ./cmd/myapp`
- **Node**: `@$(BUILD_CMD)`
- **Python**: `@$(BUILD_CMD)` (or skip if no build step)
- **Rust**: `@$(BUILD_CMD) --release` (for production)

Omit targets that don't apply (e.g., no `build-production` for a pure Python library), but keep all eight `##@` section headers with at least one target in each. The six `##@ Docs` targets always ship.

## Templates

[TEMPLATES.md](references/TEMPLATES.md) holds the complete `Makefile` and `makehelp.sh` templates. Read it before Path A or
Path C, and copy from it: every new or migrated Makefile starts from those two files, with all eight
`##@` sections and a matching `cmd_function()` and dispatcher entry for every delegated target.

## Conventions

### Naming
- **Lowercase with hyphens**: `test-unit`, `build-production`, `install-dev`
- **Not**: `testUnit`, `build_production`, `TEST`

### Help Annotations
```makefile
##@ Section Name                    # Section header in help output
.PHONY: target-name
target-name:  ## Short description  # Help text for this target
	@command
```

### When to Delegate to makehelp.sh
- More than ~10 lines of shell in a single target
- OS-specific branching (Darwin vs Linux)
- Multi-step operations with user prompts
- Reusable logic needed by multiple targets

### Key Target Relationships
- `all` depends on `build` and `docs` and nothing else (no recipe)
- `install` is always an **alias** for `install-dev` (via dependency, no recipe)
- `install-dev` depends on `build` (builds first, then symlinks)
- `install-production` depends on `build-production` (builds optimized, then copies)
- `run` depends on `build` (always runs current code) and is **mandatory in every Makefile**
- `check` depends on `lint`, `test` and `docs-check` (runs all three)
- `docs` depends on `docs-api`; `docs-serve` depends on `docs`; `docs-run` is an **alias** for `docs-serve`
- `clean` removes `$(DOCS_OUT)` along with the build artifacts
- `dev` depends on `fmt`, `test`, `build` (developer workflow chain)
- `cycle` depends on `uninstall`, `clean`, `build`, `install` (full rebuild)
- `clean-all` depends on `clean` (extends it)

## Adding New Targets Checklist

1. Choose the right `##@` section (General, Build, Test, Quality, Docs, Install, Development, Cleanup)
2. Use `lowercase-with-hyphens` naming
3. Add `.PHONY` declaration
4. Add `## Description` help annotation
5. Decide: inline command or `@./makehelp.sh target-name`?
6. If makehelp.sh: add `cmd_target_name()` function AND dispatcher entry

## Edge Cases

**Empty ##@ section**: Keep the section header even if there's only a placeholder target. All eight sections must appear for consistency. Use a comment like `# No targets yet` only as last resort — prefer adding at least the standard target for that section.

**Project has no build step** (e.g., pure scripting language): Replace the `build` target recipe with `@echo "No build step required"` but keep the target so `all`, `dev` and `cycle` chains still work.

**Project has no installable binary**: Remove `install-dev`, `install-production`, and `uninstall` target *recipes* but keep stub targets with `@echo "Nothing to install"` so `cycle` doesn't break.

**Multiple binaries**: Add one `build-<name>` target per binary under `##@` Build, and have the main `build` target depend on all of them: `build: build-foo build-bar` — which is what keeps `all` at its two prerequisites. `run` runs the primary binary; each other binary gets `run-<name>`.

**No API to document** (config repo, docs site, shell scripts): `docs-api` keeps its target and echoes `No API reference for this project`, so `docs` and `all` still chain.

**Generated docs the project commits** (an API reference checked in under `docs/`): `docs` still builds into `$(DOCS_OUT)`; a separate `docs-publish` target copies the result into the committed location, so `clean` stays safe.

**Nothing obvious to run** (pure library, config repo, docs site): the run ladder's bottom rows still apply — the canonical example, or the smoke path that proves the thing works, with one line of output saying so. `run` is never omitted and never a no-op echo.

**`run` needs a service or credential**: `run` checks for it first and fails with the exact fix (`Error: no database at $DATABASE_URL — start one with: make dev-db`). It never starts production dependencies and never prompts for a secret.

**Makefile includes other Makefiles**: The help awk recipe uses `$(MAKEFILE_LIST)` so included targets will appear in help automatically. Ensure included files use the same `##@` and `##` conventions.

**Windows compatibility**: makehelp.sh is bash-only. If Windows support is needed, note it in the Makefile header and provide PowerShell alternatives in a separate `makehelp.ps1`, delegated the same way.

## What NOT to Do

- **Don't stop at the first Makefile you find** — inventory the whole repo (Step 1). A conforming subproject Makefile does not mean the repo conforms.
- **Don't silently leave a non-conforming Makefile untouched.** If you have been told not to modify one, honor that — then report it as non-conforming *and name where the constraint came from*: the user's instruction in this session, or the file and line that states it. An "off limits" you cannot source is not a constraint; verify it before letting it block a migration.
- **Don't ship a Makefile without `all`** — and don't give it a recipe or a prerequisite besides `build` and `docs`; that makes `make all` do work no other target does
- **Don't ship a Makefile without the `##@ Docs` section** — all six targets, with `check` depending on `docs-check`
- **Don't generate docs into `docs/`** — generated output goes to `$(DOCS_OUT)`, the only documentation path `clean` removes
- **Don't ship a Makefile without `run`** — it's mandatory, and a migration that leaves it out is unfinished
- **Don't let `run` print a help screen or a version string** — it runs the software doing its actual job
- **Don't put runtime operations in make** — daemon start/stop, service management, and version queries belong in the CLI
- **Don't inline complex shell in Makefile recipes** — if it's >10 lines or has `if/case`, move it to makehelp.sh
- **Don't use tabs inconsistently** — Makefile recipes MUST use tabs, not spaces
- **Don't skip `.PHONY`** — every target that doesn't produce a file needs it
- **Don't omit `## help text`** — every target must appear in `make help` output

## See Also

- [TEMPLATES.md](references/TEMPLATES.md) — the complete `Makefile` and `makehelp.sh` templates
- [REFERENCE.md](references/REFERENCE.md) — Install modes explained, optional targets, worked application example
