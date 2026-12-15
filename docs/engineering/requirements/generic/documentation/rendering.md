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

### Strict build

<span style="color: #D97706; font-weight: bold;">documentation-rendering-strict-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-strict-001` | Strict build |

#### Definition

The documentation build must fail when MkDocs reports a warning. A link to a
missing page, a link to a missing anchor, a navigation entry that names a
missing file, and a page that the navigation omits must each stop the build
with a message that names the source file.

#### Acceptance criteria

- Add a link to a page that does not exist, run the build, and verify that it exits non-zero and names the file that holds the link.
- Add a page without a navigation entry, run the build, and verify that it exits non-zero and names the page.
- Remove both defects, run the build, and verify that it exits zero.

### Path prefix

<span style="color: #D97706; font-weight: bold;">documentation-rendering-location-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-location-001` | Path prefix |

#### Definition

The built site must serve from the root of a host and from any path prefix
without a rebuild. Every link, stylesheet, script, image and font reference in
the built site must be relative.

#### Acceptance criteria

- Serve one build at the root of a host and under a path prefix such as `/docs/`. Open a nested page in each and verify that its navigation, styles, fonts and images load.
- Request every page and every file that a page or stylesheet references under the prefix, and verify that each request returns the file and stays under the prefix.

### Self-contained site

<span style="color: #D97706; font-weight: bold;">documentation-rendering-assets-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-assets-001` | Self-contained site |

#### Definition

The built site must load every stylesheet, script, font and image from its own
files, so that it renders in full on a network without internet access. A page
or stylesheet must not request a file from another host. A link that the reader
follows to another site is permitted.

#### Acceptance criteria

- Scan every built page and stylesheet and verify that none loads a stylesheet, script, font or image from another host.
- Open a page in a browser that has no route to the internet and verify that the theme, the typeface and the logo render.

## Presentation

### Site theme

<span style="color: #D97706; font-weight: bold;">documentation-rendering-theme-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-theme-001` | Site theme |

#### Definition

The HTML site must use the Material for MkDocs theme. The site must provide a
light and a dark color scheme, select the scheme from the reader's system
preference, and offer a control that switches it. Every page must show the site
navigation grouped in sections, a table of contents for the page, full-text
search, links to the previous and the next page, and a copy control on each
code block.

#### Acceptance criteria

- Open a page and verify that it shows the section navigation, the page's table of contents, the search field, and the previous and next links.
- Set the operating system to its dark appearance, reload the page and verify that the dark scheme applies. Use the control and verify that the scheme switches.
- Search for a word that appears on one page and verify that the result opens that page.
- Use the copy control of a code block and verify that the clipboard holds the text of the block.

### Organization brand

<span style="color: #D97706; font-weight: bold;">documentation-rendering-brand-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-rendering-brand-001` | Organization brand |

#### Definition

The HTML site must carry the brand of the organization that publishes it. Every
page must show the organization's logo in the header and use its favicon. One
brand stylesheet must set the palette and the typeface for the light and the
dark scheme. Body text, link text and header text must each reach a contrast
ratio of at least 4.5:1 against their background in both schemes. An automated
check must fail when a page lacks the logo, the favicon or the brand
stylesheet, or when a color pair falls below that ratio.

#### Examples

A site that keeps the theme's default colors, typeface and icon does not meet
this requirement, even when its content is complete.

#### Acceptance criteria

- Open three pages at different depths in each color scheme and verify that each shows the logo, the favicon, the brand colors and the brand typeface.
- Compute the contrast ratio of body text, link text and header text against their backgrounds in both schemes and verify that each is at least 4.5:1.
- Run the brand check on a build that lacks the logo, then on a build that lacks the brand stylesheet, and verify that each run fails and names the defect.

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

Running `make docs-run` from the repository root must start a local HTTP server that serves the rendered HTML documentation. The command must display the preview URL.

#### Acceptance criteria

- Run `make docs-run`, open the displayed URL and verify that it serves a documentation page from the current checkout.
