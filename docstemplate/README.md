# docstemplate

The master template for the `docs/` tree of every repo.

| Path | Holds |
| --- | --- |
| `manifest.tsv` | Every path of the layout and its mode. The single source of truth. |
| `docs/` | The template tree. It mirrors `<repo>/docs`. |
| `docstemplate` | The tool that stamps the layout into a repo and audits it. |
| `tests/` | The tool's tests. |

## Modes

Each manifest row is a path relative to `<repo>/docs` and one mode. A trailing
slash marks a directory, and a directory row covers everything under it.

| Mode | In the repo | In the template |
| --- | --- | --- |
| `link` | A symlink that points into `docstemplate/docs`. Every repo reads the same files. | The real files. |
| `copy` | A real file, copied once when absent. The repo owns it and the tool never overwrites it. | A starter file. |
| `dir` | A directory the repo fills. | Nothing. The row is the whole definition. |

Parent directories need no row. A child row implies them.

## Commands

```bash
docstemplate/docstemplate manifest check          # the manifest and the template tree agree
docstemplate/docstemplate repo status <repo>      # every path that departs from the manifest
docstemplate/docstemplate repo apply <repo>       # link, copy and create what the manifest names
```

Flags parse in every position: `--dry-run`, `--force`, `--docs <dir>`,
`--template <dir>`, `-v`.

Output is one tab-separated fact per line and nothing on success. Exit 0 means
conforming, 1 means a problem was printed, and 2 means a usage error.

`manifest check` fails when a `link` or `copy` row has no source in the
template, when a row sits inside a linked or copied directory, and when a
template file has no covering row.

## What apply does

| Repo path | Action |
| --- | --- |
| Absent | `linked`, `copied` or `created`. A directory it creates gets a `.gitkeep`, because git tracks no empty directory. |
| A real file or directory with the template's exact bytes, on a `link` row | `adopted`: replaced by the symlink. |
| A real file or directory that differs, on a `link` row | `differs`: reported and left alone. |
| A symlink that points elsewhere or nowhere | `wrong-target` or `dangling`. `--force` repoints it. |
| A `copy` or `dir` path that exists | Left alone. |
| A symlink into the template at a path no row names | `removed`. `repo status` reports it as `orphan`. |

`apply` never deletes content that differs from the template. To resolve
`differs`, move what the repo's copy adds into the template, delete the repo's
copy, and run `apply` again.

## Links

Links are relative, so they hold under any home directory where the repo and
claudecodetricks keep the same positions under one workspace root. Git stores
the link and not the files, so a clone without claudecodetricks beside it at
that position has dangling links, and `repo status` reports them.

Edit a linked file in claudecodetricks, on a feature branch. An edit made
through a repo's symlink lands in the claudecodetricks working tree.

## Renaming or removing a path

Rename the file under `docs/` and its manifest row, or delete both. The next
`repo apply` on each repo removes the link the old row left behind and creates
the new one. Links inside repo-owned files are the repo's to update.

## Naming

A file named `.rules.md` holds the rules for writing every other file in its
directory. The leading dot keeps it out of globs such as `*.md`, so tools that
walk a directory's documents treat it as the rails and not as one of them.

## Adding to the layout

1. Put the file or directory under `docs/`. A `dir` row needs no file.
2. Add its row to `manifest.tsv`.
3. Run `manifest check`, then `repo apply` on each repo.

Linked content is shared by every repo, so it names no product. This repo is
public, so the template holds no credentials and nothing confidential.
