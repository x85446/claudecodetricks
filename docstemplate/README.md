# docstemplate

The master template for the `docs/` tree of every repo, and the tool that keeps
each repo's copy merged with it.

| Path | Holds |
| --- | --- |
| `manifest.tsv` | Every path of the layout and its mode. The single source of truth. |
| `docs/` | The template tree. It mirrors `<repo>/docs`. |
| `docstemplate` | The tool: per-repo pull and status, and the hub job. |
| `tests/` | The tool's tests. |

## Modes

Each manifest row is a path relative to `<repo>/docs` and one mode. A trailing
slash marks a directory, and a directory row covers everything under it.

| Mode | In the repo | In the template |
| --- | --- | --- |
| `sync` | Real files, merged both ways with the master. | The master copy. |
| `copy` | A real file, copied once when absent. The repo owns it and the tool never overwrites it. | A starter file. |
| `dir` | A directory the repo fills. | Nothing. The row is the whole definition. |

Parent directories need no row. A child row implies them.

## How sync works

Every repo holds real copies of the shared files, so they render on GitHub and
exist in every clone. People and agents edit them in whichever repo they work
in. The hub job carries each edit to the master and on to the other repos.

**The master** is the template as committed on the default branch of this
repo's origin. The tool never reads shared content from a working tree or a
feature branch.

**The stamp** is `docs/.docstemplate.tsv` in each repo. It names every shared
file and the git blob hash of the master version that file last synced to.
That version is the base of the next merge.

For each shared file the tool compares the repo's copy, the master and the base:

| Repo copy | Master | Verdict |
| --- | --- | --- |
| Equals the base | Differs | `stale`: the repo takes the master's version. |
| Differs | Equals the base | `edited`: the master takes the repo's version. |
| Differs | Differs | A three-way merge. A clean result goes to both sides; overlapping changes are a `conflict`. |
| Absent, with a base | Present | `removed`: reported, never spread. Delete a shared file in the master. |
| Present, no base | Absent | `new`: the master takes the file. |
| Equals the base | Absent | The file leaves the repo. |

## The hub job

```bash
docstemplate/docstemplate hub sync            # collect, land the master, update the repos that changed
docstemplate/docstemplate hub sync --all      # also bring idle repos up to the master
docstemplate/docstemplate hub sync --dry-run  # print the plan, push nothing
```

`hub sync` works on a temporary checkout of each repo's `origin` default
branch. It never touches a working tree, an open branch or uncommitted work.

1. **Collect.** For each registered repo in turn, edits and new files go into
   the master. A repo's edit merges against the master as the repos before it
   left it.
2. **Land the master.** The collected edits become one commit on this repo's
   default branch. No repo is updated until that commit is on origin.
3. **Distribute.** Each repo that had an edit collected gets one commit that
   brings its shared files and stamp up to the master. A repo with nothing to
   collect is reported as `stale` and left alone, so an idle repo costs no
   commit. `--all` and `--only <repo>` update it.

`--land` picks how a commit reaches the default branch: `pr` opens a pull
request and merges it, `push` pushes straight to the branch, and `branch`
pushes `docstemplate/sync` and stops. A sync branch that is still on a remote
makes the next run report `pending` and skip that repo.

Each output line is `<fact><TAB><repo or master><TAB><detail>`:
`collected`, `merged`, `added`, `updated`, `deleted`, `landed`, `stale`,
`conflict`, `pending`, `pr-open` and `skipped`. The run exits 1 when a
conflict, a pending branch, an open pull request or a skipped repo remains.

## Conflicts

A conflict leaves the repo's copy and its stamp untouched. Everything else in
the run proceeds. `hub conflicts` prints the open ones.

To resolve one, put the wording that should stand into the master, land it, and
run:

```bash
docstemplate/docstemplate hub resolve <repo> <path>
```

The next `hub sync` replaces that repo's copy with the master's. The ruling
names the exact copy it overrides, so an edit made to the copy after the ruling
is a fresh conflict and is never overwritten.

## One working tree

```bash
docstemplate/docstemplate repo status <repo>   # how this working tree departs from the master
docstemplate/docstemplate repo pull <repo>     # bring it up to the master, merging local edits
```

`repo pull` writes only the repo: it adds, updates and merges shared files,
copies `copy` rows that are absent, creates `dir` rows, and rewrites the stamp.
Local edits stay in place for the hub to collect once they are on origin. A
symlink that points into a template is replaced by real files.

## Registry

```bash
docstemplate/docstemplate repo register <repo>
docstemplate/docstemplate repo list
```

The registry, the conflict queue and the rulings live in
`~/.claude/docstemplate/`, outside every repo: `repos.tsv`, `conflicts.tsv`
and `resolved.tsv`. `--home <dir>` or `DOCSTEMPLATE_HOME` names another
directory.

## Other commands and flags

`manifest check` validates the working tree's manifest: every `sync` and `copy`
row has a source of the right type, no row sits inside a synced or copied
directory, and every template file has a covering row.

Flags parse in every position: `--all`, `--only <repo>`, `--land <how>`,
`--dry-run`, `--docs <dir>`, `--ref <ref>`, `--template <dir>`, `--home <dir>`
and `-v`. Output is one tab-separated fact per line and nothing on success.
Exit 0 means nothing is open, 1 means a problem was printed, and 2 means a
usage error.

## Changing the layout

1. Put the file or directory under `docs/`. A `dir` row needs no file.
2. Add its row to `manifest.tsv` and run `manifest check`.
3. Land the change. `hub sync --all` carries it to every repo.

A file named `.rules.md` holds the rules for writing every other file in its
directory. Shared content names no product. This repo is public, so the
template holds no credentials and nothing confidential.
