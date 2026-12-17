# Documentation version requirements

These requirements apply to the release history of the published HTML site.
The site holds the documentation of every release of the product, so that a
reader chooses the release they run and reads the documentation as it stood at
that release. The [rendering requirements](rendering.md) cover the build and
the presentation of each version.

## Release history

### One version per release

<span style="color: #D97706; font-weight: bold;">documentation-versions-history-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-history-001` | One version per release |

#### Definition

The published site must hold one version of the documentation for each release
of the product, from the first release to the newest. Each version must hold
the documentation as it stood when its release was published. Publishing a
release must add the version of that release and must leave every file of every
other version unchanged.

#### Acceptance criteria

- Publish three releases. Verify that the site holds three versions and that the home page of each opens.
- Change a paragraph between the second and the third release. Verify that the version of the second release shows the earlier text and that the version of the third release shows the changed text.
- Record a checksum of every file of the first version, publish another release, and verify that no checksum differs.

### Publishing a release

<span style="color: #D97706; font-weight: bold;">documentation-versions-publish-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-publish-001` | Publishing a release |

#### Definition

Running `make docs-release VERSION=<release>` from the repository root must
build the documentation of the current checkout in strict mode and publish it
as the version of that release. A release that is newer than every published
release must become the latest version. Publishing a release that is already
published must replace the version of that release and no other. The command
must exit non-zero and publish nothing when `VERSION` is unset or the strict
build fails.

#### Examples

A correction to the documentation of release `1.0`, published while `2.0` is
the newest release, replaces the `1.0` version. The latest version stays `2.0`.

#### Acceptance criteria

- Run `make docs-release VERSION=<release>` with a release newer than every published release. Verify that the site holds the new version and that it is the latest.
- Run the command with an earlier release that is already published. Verify that the version of that release holds the current checkout and that the latest version is unchanged.
- Run the command without `VERSION`, then with a link to a missing page in the source. Verify that each run exits non-zero and that the published site is unchanged.

### Version addresses

<span style="color: #D97706; font-weight: bold;">documentation-versions-addresses-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-addresses-001` | Version addresses |

#### Definition

The site must serve each version under a path segment that names its release,
directly below the site root. The path segment `latest` must serve the version
of the newest release. The site root must open the latest version. The address
of a page within a version must stay the same when a later release is
published. The site root, the list of versions and every version must satisfy
the [path prefix requirement](rendering.md#path-prefix) as one site.

#### Examples

A site published at `https://docs.example.com/product/` serves the version of
release `1.2` at `https://docs.example.com/product/1.2/` and the version of the
newest release at `https://docs.example.com/product/latest/`.

#### Acceptance criteria

- Open the site root and verify that it opens the home page of the latest version.
- Open `<site>/<release>/` for each published release and verify that each shows the home page of that version.
- Note the address of a nested page of a version, publish a newer release, and verify that the address opens the same page with the same text. Verify that `<site>/latest/` shows the newer release.
- Serve the site under a path prefix such as `/docs/`. Open the root and verify that it opens the latest version under the prefix.

## Reader controls

### Version selector

<span style="color: #D97706; font-weight: bold;">documentation-versions-selector-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-selector-001` | Version selector |

#### Definition

Every page must show a version selector in its header. The selector must name
the release of the version in view. It must list every published release,
ordered from the newest to the first, and mark the newest as the latest. The
selector must read the list from the site's own files when the page opens, so
that a page of an older version lists the releases published after it.
Selecting a release must open the same page in the version of that release when
the page exists there, and the home page of that version when it does not.

#### Acceptance criteria

- Open a page of each version and verify that the selector names the release of that version.
- Open the selector on a page of the first version. Verify that it lists every published release from the newest to the first and marks the newest as the latest.
- On a nested page that exists in two versions, select the other release and verify that the same page opens in that version.
- On a page that a later release added, select a release that precedes it and verify that the home page of that version opens.

### Notice on an older version

<span style="color: #D97706; font-weight: bold;">documentation-versions-notice-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-notice-001` | Notice on an older version |

#### Definition

Every page of a version other than the latest must show a notice above its
content. The notice must name the release that the page documents, state that a
newer release exists, and link to the latest version. A page of the latest
version must show no such notice.

#### Acceptance criteria

- Open a page of an older version. Verify that the notice names the release of that version, and follow its link to the latest version.
- Open the same page in the latest version and verify that it shows no notice.

### Search within a version

<span style="color: #D97706; font-weight: bold;">documentation-versions-search-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-versions-search-001` | Search within a version |

#### Definition

Search must return results from the version in view only. A result must open a
page of that version.

#### Acceptance criteria

- Search an older version for a word that only a later release documents and verify that nothing matches.
- Search for a word that every version holds. Verify that each result appears once and opens a page of the version in view.
