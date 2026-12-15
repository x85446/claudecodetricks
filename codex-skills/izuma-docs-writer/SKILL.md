---
name: "izuma-docs-writer"
description: "Builds and writes product documentation to the Izuma standard: a Material for MkDocs site that carries the Izuma brand (logo, palette, Poppins, light and dark schemes), builds in strict mode, loads nothing from another host, and passes a page-by-page site check. Use to set up or convert a repo's docs site, to write or revise pages to the standard, or to audit a site against it. Triggers: \"$izuma-docs-writer\", \"izuma docs\", \"brand the docs\", \"the docs site is not styled right\", \"make the docs look like edgev2docs\", \"set up mkdocs for this repo\", \"write this guide to the izuma standard\", \"check the docs against the standard\". Keeping user docs true to shipped features is $user-docs."
---


# $izuma-docs-writer — documentation to the Izuma standard

**Version:** 1.1.0

<!-- codex-port: Codex frontmatter permits only name and description, so the
     version lives here in the body. Read it from this line when stamping a
     plan's planner-version / executor-version. -->


The standard has two halves, and this skill applies both.

## Usage

Argument: "[setup | write <page or topic> | check]". `$1` is its first word; `$ARGUMENTS` is the whole thing.

<!-- codex-port: `argument-hint` has no Codex frontmatter home; folded into this Usage section. Argument substitution is documented for Codex custom prompts but not for skills, so the meaning is stated in prose rather than left to the token alone. -->

## Dependencies

Invoked with Codex's explicit `$name` syntax. Each must also exist under Codex's skill-discovery path or the call will not resolve:

- `$dev-makefiles` — ported.
- `$feature-branch` — ported.
- `$mailbox` — ported.
- `$user-docs` — ported.

- **The requirements** say what every documentation set must do. They live in
  each repo at `docs/engineering/requirements/generic/documentation/`:
  `rendering.md` (engine, strict build, path prefix, self-contained site, theme,
  brand, HTML, PDF, manual pages, preview), `structure.md` (published content,
  navigation, home page), `writing.md` (present behavior, style) and
  `procedures.md` (task instructions, guide sections, commands and expected
  output). Read all four before any work. They are the authority: where this
  skill and a requirement disagree, the requirement wins.
- **The kit** is how an Izuma repo meets them. It lives in this skill at `kit/`
  and holds the Izuma brand, the MkDocs config, the site check and the page
  templates. [references/standard.md](references/standard.md) maps every
  requirement ID to the kit part that meets it and the check that proves it.

The master copy of the four files is
`~/workspace/x85446/claudecodetricks/docstemplate/docs/engineering/requirements/generic/documentation/`.
`kit status` prints a `standard` line when a repo's copy is missing or lacks a
requirement the kit implements. In that case the master is the authority: read
the four files there, never edit the repo's copies (the `docstemplate` sync owns
them), and report the stale template as a departure.

```bash
D=~/.agents/skills/izuma-docs-writer/scripts/izuma-docs
$D kit status  [<repo>]    # one line per departure; silent and exit 0 when the repo conforms
$D kit install [<repo>]    # copy the kit in; write the starters that are absent
$D kit files   [<repo>]    # every kit file with its owner
```

Flags parse in any position: `--docs <dir>`, `--scripts <dir>`, `--config <file>`,
`--requirements <file>`, `--dry-run`.

## Kit files and their owners

| Owner | Files | Rule |
| --- | --- | --- |
| `kit` | `docs/stylesheets/izuma.css`, `docs/assets/brand/**`, `scripts/docs-site-check.py` | The same in every repo. `kit install` overwrites them and `kit status` reports a copy that differs. Never edit them in a repo. |
| `repo` | `mkdocs.yml`, the docs requirements file | Starters. `kit install` writes one only when it is absent. The repo owns the navigation and the site name. |

A brand or check change is made once, in `kit/` in claudecodetricks. A session
in another repo that needs one sends claudecodetricks a request through
`$mailbox`.

## Pick the mode

| Argument | Mode |
| --- | --- |
| `setup` | Bring the repo's docs build to the standard. |
| `write <page or topic>` | Write or revise pages to the standard. |
| `check` | Audit the repo and report every departure. Changes nothing. |
| none | Run `$D kit status .`. Any line means `setup`. Silence means `check`. |

Work on a feature branch, as `$feature-branch` requires.

## Mode: setup

Setup brings the build, the theme and the brand to the standard. It does not
audit what the pages say: step 10 hands that to `check` mode.

1. **Read the state.** Run `$D kit status .` and keep its output. Read the four
   requirement files and the repo's `mkdocs.yml`, `Makefile` and `makehelp.sh`.
   Then find what `make docs` runs. When it is `mkdocs build` on `mkdocs.yml`,
   the repo builds directly. When it is a script that copies `docs/` elsewhere,
   generates pages, or calls MkDocs with another `docs_dir`, the repo **stages**
   its docs: read that script, and apply
   [A repo that stages its docs](#a-repo-that-stages-its-docs) through the steps
   below.
2. **Install the kit.** Run `$D kit install .`. Pass `--docs`, `--scripts`,
   `--config` or `--requirements` when the repo keeps those elsewhere.
3. **Bring `mkdocs.yml` to the standard.** `kit/mkdocs.yml` is the reference.
   - Fix every `config` line of the status output.
   - Copy every key of the reference that the repo's config lacks, `copyright`,
     `extra.generator`, the `toc`, `pymdownx.tabbed` and `search` settings
     included.
   - Keep the repo's `site_name`, `site_description`, `nav`, `docs_dir` and
     `use_directory_urls`. Both values of `use_directory_urls` meet the
     standard, and a change moves every page URL.
   - Remove options that belong to the previous theme, such as `highlightjs`.
   - Keep any other setting the reference does not name.

   A starter that `kit install` wrote needs its `site_name`, `site_description`
   and `nav` filled in.
4. **Pin the tools.** The docs requirements file pins `mkdocs` and
   `mkdocs-material` to the versions in `kit/docs-requirements.txt`. Keep the
   repo's other pins.
5. **Wire the make targets** under the `$dev-makefiles` conventions: the `##@
   Docs` section, `.PHONY`, a `##` help line, logic over 10 lines in
   `makehelp.sh`. The docs targets do this:

   | Target | Depends on | Does |
   | --- | --- | --- |
   | `docs` | `docs-api` | Creates the docs virtualenv from the docs requirements file, through `prereqs` or a file target, then runs `mkdocs build --strict --site-dir $(DOCS_OUT)`. |
   | `docs-serve` | `docs` | Serves the site and prints its URL: `mkdocs serve --dev-addr 127.0.0.1:<port>`. |
   | `docs-run` | `docs-serve` | Alias, no recipe. |
   | `docs-site-check` | `docs` | `python3 scripts/docs-site-check.py $(DOCS_OUT)` |
   | `check` | adds `docs-site-check` | Fails when the built site departs from the standard. |

   - Add `--prefix <path>` to `docs-site-check` for each path the site is
     published under. With no `--prefix` the check serves the site under
     `/docs/`.
   - `check` depending on `docs-site-check` makes `make check` build the site.
     Where that build needs tools or minutes that the rest of `check` does not,
     keep `docs-site-check` out of `check`, run it as its own CI step, and state
     the reason in a comment above the target.
   - Validate the docs targets only. Do not run `make all`, `make run` or
     `make clean` to prove this change.
6. **Keep internal documents out.** `exclude_docs` in `mkdocs.yml` names each
   internal tree that exists under the docs directory: `/engineering/`, `/pm/`,
   `/ops/`, `/tests/` and `/tutorials/`. They hold engineering and operations
   requirements, product management documents, test records and tutorials. No
   reader page lives under them.
7. **Build and check.** Run `make docs`, then `make docs-site-check`. Fix each
   problem line at its source and rerun until the check prints `problems 0`.
8. **Look at it.** Run the [visual check](#visual-check).
9. **Confirm the build.** `$D kit status .` prints nothing and exits 0. A
   `standard` line is the one exception: the `docstemplate` sync clears it, not
   this session. Report it.
10. **Hand over the content.** Run `check` mode and report its departures. A
    site that passes setup has the standard's build and brand. Its pages meet
    `structure.md`, `writing.md` and `procedures.md` only when `check` mode says
    so.

Setup changes the build, not the content. Leave page text alone, with two
exceptions: a page that a strict-build warning points at, and the page that
documents the docs build and its checks, which gains the new target.

### A repo that stages its docs

A staging repo copies `docs/` into a build directory, generates pages into it,
and points MkDocs at that directory. In such a repo:

- `docs` keeps the repo's staging command. That command builds in strict mode:
  `--strict` on the command line, or `strict=True` through the MkDocs API.
- The staging step copies `docs/stylesheets/` and `docs/assets/` with the pages.
  Without them the site builds with no brand, and the site check reports every
  brand file as missing from the build.
- The staging step copies reader pages only, so the internal trees never reach
  the staging directory. Keep `exclude_docs` in `mkdocs.yml` all the same: it
  protects a direct `mkdocs build`.
- `docs-serve` serves `$(DOCS_OUT)` with `python3 -m http.server` when
  `mkdocs serve` cannot see the generated pages.
- The generators of the PDF and the manual pages stay as they are. Compare
  their output before and after the change.

## Mode: write

1. **Read** the four requirement files, `mkdocs.yml` and the pages that the new
   page links to or replaces.
2. **Pick the page type** and start from its template in `kit/templates/`:

   | Page | Template | Holds |
   | --- | --- | --- |
   | Home | `index.md` | What the product is, how the documentation is organized, concepts, example values, where to start. |
   | Guide index | `howto-index.md` | Every guide of a group, listed by the reader's goal ("I need to…"). |
   | Guide | `howto.md` | One task from start to finish, in the fixed section order of `documentation-procedures-template-001`. |
   | Reference | `reference.md` | Every command and option of one subject, and a closing list of the guides that use it. |

3. **Write the page.** These rules come from the requirements; the requirement
   files hold the full text and the acceptance criteria.
   - Present tense, current behavior. Name who acts: the reader or the system.
   - Google developer documentation style: active voice, "you", sentence-case
     headings, short sentences, the point first.
   - Commands, file names and typed values in code font. A command sits in an
     `sh` block with no prompt character, and its expected output follows in a
     `text` block.
   - One set of example values across the site, listed on the home page. Name
     and explain every placeholder.
   - Define a term where the reader first meets it.
   - A guide links its reference pages, and each reference page lists the
     guides that link to it.
4. **Run every command** the page shows against the current product, and paste
   the real output. A command that cannot run here is not published as
   verified: say which command and why in the report.
5. **Add the page to `nav`** exactly once, under the group that names the
   reader's goal. A new guide also gets its row in the guide index.
6. **Build and check.** `make docs`, `make docs-check` and `make docs-site-check`
   all pass.

## Mode: check

Change nothing. Report one line per departure, most severe first, each with the
requirement ID it breaks:

1. `$D kit status .`: kit files, config, pins, make targets and the
   requirement files.
2. `make docs`: the strict build.
3. `make docs-site-check`, or `python3 scripts/docs-site-check.py <site-dir>`
   when the target is absent: links, assets, brand, theme, published content
   and path prefix.
4. The pages: read each against `structure.md`, `writing.md` and
   `procedures.md`. Report a guide that lacks a template section, a command
   without expected output, a page outside the navigation's goal groups, and a
   home page that does not say what the product is.
5. The editions: `documentation-rendering-pdf-001` and
   `documentation-rendering-man-001` require a PDF and manual pages. The kit
   builds the HTML site only. Report an edition the repo does not build.

End with the count of departures. A site with none gets one line saying so.

## Visual check

The site check proves the brand files are present on every page. It cannot see
a layout that renders wrong. Confirm the look in a subagent, so that no
screenshot enters this conversation.

1. Start the preview in the background: `make docs-serve`. It builds first, so
   poll the URL until it answers before going on. Take the URL from the port
   variable of the Makefile when the background task does not show the printed
   line.
2. Pick a nested page that has `##` sections, so that it has a table of
   contents.
3. Dispatch one `sonnet` subagent with this prompt, filling in the two URLs and
   a scratch directory:

   > Take three screenshots with headless Chrome at 1400x1000 and read each.
   > The command is
   > `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --hide-scrollbars --window-size=1400,1000 --screenshot=<file> <url>`.
   > A: `<home url>` to `<scratch>/home.png`.
   > B: `<nested url>` to `<scratch>/nested.png`.
   > C: `<nested url>` to `<scratch>/dark.png`, with `--force-dark-mode` added.
   > For each screenshot answer yes or no with one clause:
   > 1. Is the header a cobalt blue bar with a white Izuma logo at its left?
   > 2. Is there a thin orange rule under the header?
   > 3. Is the body text a geometric sans-serif (Poppins), not a serif or a system font?
   > 4. Is the page title in blue?
   > 5. Is the navigation on the left and, on B and C, a table of contents on the right?
   > 6. Does anything overlap, overflow or render unstyled? Two things are
   >    normal and do not count: a navigation entry that scrolls under the sticky
   >    sidebar title, and a long line in a code block that runs to the edge of
   >    the block, which scrolls sideways.
   > In C the header is a darker cobalt, the background is dark, and the title
   > and links are light blue. Report the eighteen answers and nothing else.
   > Do not return an image.

4. Stop the server.

A "no" on 1 to 5, or a "yes" on 6, is a departure from
`documentation-rendering-brand-001` or `documentation-rendering-theme-001`.
Serve over HTTP: opened from `file://`, the theme's script does not run and the
page looks broken.

## Rules

- **Never pass `--quiet` with `--strict`.** `--quiet` hides warnings from strict
  mode, and the build passes with a broken link.
- **Every file is local.** No font, script, stylesheet or image comes from
  another host. `theme.font: false` keeps Material from loading Google Fonts;
  the kit serves Poppins from `docs/assets/brand/fonts/`.
- **Every link is relative.** A link that starts with `/` breaks under a path
  prefix.
- **Never edit a kit-owned file in a repo.** `kit status` reports it and
  `kit install` restores it.
- **Never publish an internal document.** Requirements, plans, test records
  and audit material stay out of the site, its search index, the PDF and the
  manual pages.
- **Documentation describes the present.** No page narrates a change; the
  changelog does. `make docs-check` runs `doc-guard` over `docs/`.
- **The error page is outside the standard.** MkDocs writes `404.html` with
  root-absolute URLs, so both link checks skip it. A site published under a
  path prefix does not ship it; the server answers a missing path itself.
- **No product content in the kit.** The kit holds the brand and the build. A
  repo's pages, navigation and product checks stay in the repo.

## Tests

```bash
python3 -m unittest discover -s ~/.agents/skills/izuma-docs-writer/tests
MKDOCS=<path to a mkdocs with Material> python3 -m unittest discover -s ~/.agents/skills/izuma-docs-writer/tests
```

The second form also builds the kit with MkDocs in strict mode. In
claudecodetricks the tests live at `skills/izuma-docs-writer/tests`.
