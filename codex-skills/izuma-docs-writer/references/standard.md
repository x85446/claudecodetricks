# The Izuma documentation standard, requirement by requirement

Each row names a requirement of
`docs/engineering/requirements/generic/documentation/`, the part of the kit that
meets it, and the check that proves it. The requirement files hold the full
definitions and acceptance criteria.

## Rendering (`rendering.md`)

| Requirement | The kit meets it with | Proven by |
| --- | --- | --- |
| `documentation-rendering-engine-001` MkDocs build | `kit/docs-requirements.txt` pins `mkdocs`; `make docs` runs `mkdocs build`. | `make docs` |
| `documentation-rendering-strict-001` Strict build | `mkdocs build --strict`, and `validation` in `mkdocs.yml` sets `omitted_files`, `absolute_links`, `unrecognized_links` and `anchors` to `warn`. | `make docs` exits non-zero on a broken link or a page outside `nav`. |
| `documentation-rendering-location-001` Path prefix | Relative links only, with either value of `use_directory_urls`; `izuma.css` references its fonts by relative URL. | `docs-site-check.py`, checks `links` and `prefix` |
| `documentation-rendering-assets-001` Self-contained site | `theme.font: false`; Poppins, the logo and the favicons ship in `docs/assets/brand/`. | `docs-site-check.py`, check `assets` |
| `documentation-rendering-theme-001` Site theme | `theme.name: material`, the two `palette` entries, the six `features`, the `search` plugin. | `kit status` (config) and `docs-site-check.py`, check `theme`: theme chrome, both schemes, the navigation, the six features and the search index on every page. The table of contents and the previous and next links are seen in the visual check. |
| `documentation-rendering-brand-001` Organization brand | `docs/stylesheets/izuma.css`, `theme.logo`, `theme.favicon`, `extra_css`. | `docs-site-check.py`, check `brand`, and the visual check |
| `documentation-rendering-html-001` HTML output | The MkDocs site in `$(DOCS_OUT)`. | `docs-site-check.py`, check `links` |
| `documentation-rendering-pdf-001` PDF output | Not in the kit. The repo's own generator builds it. | The repo's check; `check` mode reports a missing edition. |
| `documentation-rendering-man-001` Offline manual pages | Not in the kit. The repo's own generator builds them. | The repo's check; `check` mode reports a missing edition. |
| `documentation-rendering-preview-001` Local preview | `make docs-run`, an alias of `make docs-serve`, prints the URL. | Run it under a timeout and request the URL. |

## Structure (`structure.md`)

| Requirement | The kit meets it with | Proven by |
| --- | --- | --- |
| `documentation-structure-published-001` Reader documentation only | `exclude_docs` names `/engineering/`, `/pm/`, `/ops/`, `/tests/` and `/tutorials/`. | `docs-site-check.py`, check `published`, for the HTML site; the search index is built from the same pages. The repo's generator answers for the PDF and the manual pages. |
| `documentation-structure-navigation-001` Navigation by reader goal | The `nav` of `mkdocs.yml`, grouped by goal; `kit/templates/howto-index.md`. | The strict build fails on a page outside `nav`; the groups are read in `check` mode. |
| `documentation-structure-home-001` Home page | `kit/templates/index.md` | Read in `check` mode. |

## Writing and procedures (`writing.md`, `procedures.md`)

| Requirement | The kit meets it with | Proven by |
| --- | --- | --- |
| `documentation-writing-behavior-001` Current behavior | The present-tense rule of the skill. | `make docs-check` runs `doc-guard`; pages are read in `check` mode. |
| `documentation-writing-style-001` Writing style | The style rules of `write` mode. | Pages are read in `check` mode. |
| `documentation-procedures-actions-001` Actions and expected results | `kit/templates/howto.md` | Pages are read in `check` mode. |
| `documentation-procedures-template-001` Guide sections | `kit/templates/howto.md`, in the required section order. | Pages are read in `check` mode. |
| `documentation-procedures-commands-001` Commands and expected output | Step 4 of `write` mode runs every command. | The commands are rerun in `check` mode where the product is at hand. |

## Versions (`versions.md`)

| Requirement | The kit meets it with | Proven by |
| --- | --- | --- |
| `documentation-versions-history-001` One version per release | The git branch `docs-versions`, written by `mike` (pinned in `kit/docs-requirements.txt`): a directory per release. `scripts/docs-versions.py version publish` writes one release and no other. | `docs-versions.py version list`; `docs-site-check.py`, check `versions`: every listed release has its directory, and no directory is unlisted. |
| `documentation-versions-publish-001` Publishing a release | `make docs-release VERSION=<release>` runs `docs-versions.py version publish`: a strict build, then the release; `latest` moves only to the newest release. | `kit status` (the target runs `docs-versions.py`); the kit's tests publish two releases, a correction and a build that fails strict mode. |
| `documentation-versions-addresses-001` Version addresses | `<site>/<release>/`, `<site>/latest/` as a copy of the newest release, and a root page that opens `latest/` by a relative address. | `make docs-versions`: `docs-site-check.py`, checks `versions` and `prefix`, on the exported site. |
| `documentation-versions-selector-001` Version selector | `extra.version` (`provider: mike`, `alias: true`) turns on the theme's selector, which reads `versions.json` when the page opens. `docs/javascripts/izuma-versions.js` opens the same page in the selected release, or that release's home page. | `kit status` (config) and `docs-site-check.py`, check `versions`: every page carries the selector and loads the script. Switching is tried in a browser. |
| `documentation-versions-notice-001` Notice on an older version | `docs/javascripts/izuma-versions.js` reads `versions.json` and shows the notice on a page of any release that is not marked `latest`. | `docs-site-check.py`, check `versions`: every page loads the script. The notice is seen in a browser on the exported site. |
| `documentation-versions-search-001` Search within a version | Each release is a complete build with its own `search/search_index.json`. | `docs-site-check.py`, check `theme`, on the newest release; searched in a browser on the exported site. |

`mike` is BSD-3-Clause and costs nothing. Its files stay on the build host: the
published site is static.

## The Izuma brand

| Part | Value |
| --- | --- |
| Header | Cobalt `#205388` in the light scheme, deep cobalt `#163b63` in the dark scheme, with a 3 px orange `#ff9c2b` rule below. |
| Logo | `assets/brand/izuma-logo-mono-white.svg`, white, at the left of the header at every width. |
| Favicon | `assets/brand/favicon-32.png`. The 64, 128 and 192 pixel icons and `izuma-logo-horizontal.svg`, the logo for light backgrounds, ship beside it for PDF covers and README files. |
| Footer text | `copyright: Copyright &copy; Izuma Networks` and `extra.generator: false`. |
| Links | `#245ab1` in the light scheme, `#7eb1fa` in the dark scheme. |
| Typeface | Poppins 400, 500, 600 and 700, latin and latin-ext, served from `assets/brand/fonts/` (OFL-1.1, `OFL.txt` beside the fonts). |
| Headings | Poppins 600; the page title in the link color. |
| Step numbers | The link color, weight 600. |
| Footer | Deep cobalt. |
| Contrast | Body, link and header text reach 4.5:1 in both schemes. |

## The site check

`scripts/docs-site-check.py <site-dir> [--prefix <path>]... [--skip <check>]...`
prints one line per problem, `<check><TAB><where><TAB><what>`, then one summary
line, `docs-site-check<TAB>pages <n><TAB>problems <n>`. It exits 0 when the site
passes, 1 on any problem and 2 on a usage error. `--skip` drops one of `links`,
`assets`, `brand`, `theme`, `published`, `prefix` and `versions`; a repo passes
it only for a check that its own tooling replaces.

`<site-dir>` is one build or the site of every release, which holds
`versions.json` at its root. In the site of every release the page checks read
`latest/`, the `versions` check reads the whole site, and the `prefix` check
serves it whole.

The error page `404.html` is outside the `links` and `prefix` checks. MkDocs
writes it with root-absolute URLs, because a server returns it for a missing
path at any depth.
