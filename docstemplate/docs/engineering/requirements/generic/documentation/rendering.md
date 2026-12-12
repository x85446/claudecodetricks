# Documentation rendering requirements

The documentation build produces HTML, PDF and Unix manual pages from the project documentation. Authors can preview the HTML locally.

## Build and hosting

### MkDocs build

<span style="color: #D97706; font-weight: bold;">documentation-rendering-engine-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-engine-001` | Build the site with MkDocs |

#### Definition

The documentation build must use MkDocs to generate the HTML site from Markdown.
The published site must work on a static HTTP server. Python runs on the build
host and may also run the local preview.

#### Acceptance criteria

- Build the site with MkDocs. Copy its output to a static server without Python installed. Open a nested page and verify that its navigation, styles and local assets load.

## Published formats

### HTML output

<span style="color: #D97706; font-weight: bold;">documentation-rendering-html-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-html-001` | HTML output |

#### Definition

The documentation engine must render the documentation as HTML that readers can navigate in a web browser.

#### Acceptance criteria

- Open the rendered documentation in a browser. Follow an internal link and verify that the destination shows the expected content.

### PDF output

<span style="color: #D97706; font-weight: bold;">documentation-rendering-pdf-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-pdf-001` | PDF output |

#### Definition

The documentation engine must render the documentation as a PDF that readers can open independently of the web server.

#### Acceptance criteria

- Generate the PDF, open it in a PDF reader and verify that headings, text, code samples and illustrations present in the source are readable.

### Offline manual pages

<span style="color: #D97706; font-weight: bold;">documentation-rendering-man-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-man-001` | Generate manual pages with Python |

#### Definition

The Python documentation build must generate Unix manual pages from the same
published topics used for the HTML and PDF editions. Readers must be able to
find a topic and read it with `man` offline. Command reference pages must
also satisfy the [CLI manpage requirements](../cli/man.md). The build must
preserve the distinction between a command and a guide about using it.

#### Acceptance criteria

- Compare published topics with the manual index. Verify that each topic maps to a page and that each name and section identifies its intended page.
- Install the generated pages into a temporary manual path. Open a guide by name with `man` while offline and read its headings, instructions and examples.
- Change a source paragraph in a fixture, rebuild all three editions, and verify that the change appears in each edition.

## Author preview

### Local preview

<span style="color: #D97706; font-weight: bold;">documentation-rendering-preview-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-preview-001` | Local preview |

#### Definition

Running `make docs run` from the repository root must start a local HTTP server that serves the rendered HTML documentation. The command must display the preview URL.

#### Acceptance criteria

- Run `make docs run`, open the displayed URL and verify that it serves a documentation page from the current checkout.
