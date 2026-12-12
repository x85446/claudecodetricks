# Manpage requirements

Manpages provide an offline reference for a CLI and its public commands. These
requirements apply to any product adopting this document. `<program>` denotes
the executable name; `<command>` denotes a public subcommand path.

## Applicability

These requirements apply to the capability named by this document on the
product's declared target platforms. A platform-specific requirement applies when that platform is a declared
target; it does not require adding that platform. Within an applicable platform,
explicit baseline capabilities are required even if they are not implemented.
Other conditional requirements apply when their stated trigger is present. Product documentation must
identify the applicable platforms and supported interfaces.

## Source and coverage

### Shared help and manpage metadata

<span style="color: #D97706; font-weight: bold;">cli-man-source-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-source-001` | Shared help and manpage metadata |

#### Definition

Manpage generation must use the command and flag metadata
that supplies CLI help, as defined by **cli-help-framework-002** in
[help.md](help.md). Supplemental reference text must agree with that metadata.

#### Acceptance criteria

- Compare generated descriptions, values, and defaults against help metadata; supplemental text agrees.

### Public command coverage

<span style="color: #D97706; font-weight: bold;">cli-man-source-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-source-002` | Public command coverage |

#### Definition

The CLI must provide a root manpage and a manpage for each
public command, including nested commands where supported. Public manuals must exclude hidden
implementation commands and flags.

#### Acceptance criteria

- Compare generated pages with the public command tree; every public command has a page and hidden interfaces are excluded.

### Page identity and navigation

<span style="color: #D97706; font-weight: bold;">cli-man-source-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-source-003` | Page identity and navigation |

#### Definition

Each page must identify the executable, command path, manual
section, and product version it documents. Page names must map unambiguously to
command paths, with cross-references between parent and child commands where they exist.

#### Acceptance criteria

- Inspect page identities and parent-child links; executable, command, section, and version are correct and page names are unambiguous.

## Reference content

### Command synopsis and reference content

<span style="color: #D97706; font-weight: bold;">cli-man-content-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-content-001` | Command synopsis and reference content |

#### Definition

Each command page must include its name and purpose,
synopsis, behavior, positional arguments, applicable local and inherited flags,
and copyable examples. The synopsis must distinguish required, optional, and
repeatable inputs.

#### Examples

For **cli-man-content-001**, a fictional command named `inspect` can use this synopsis:

```text
<program> inspect [resource] [--format <format>]
```

`<program>` and `<format>` are placeholders. The optional `resource` argument
identifies the object to inspect. This example illustrates notation; adopting
products supply their own commands and argument definitions.

#### Acceptance criteria

- Inspect every command page; all listed content appears and synopsis notation distinguishes input cardinality.

### Argument and flag definitions

<span style="color: #D97706; font-weight: bold;">cli-man-content-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-content-002` | Argument and flag definitions |

#### Definition

Argument and flag descriptions must state value types,
aliases, defaults, required values, constraints, and relevant precedence rules.
Finite choices must list every accepted keyword and define its meaning.

#### Acceptance criteria

- Compare argument and flag descriptions with metadata; types, aliases, defaults, constraints, precedence, and every finite keyword agree.

### Environment, files, and operational behavior

<span style="color: #D97706; font-weight: bold;">cli-man-content-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-content-003` | Environment, files, and operational behavior |

#### Definition

Pages must document applicable environment variables,
configuration and data file locations, exit statuses, and operational side
effects. Sections with no applicable content may be omitted.

#### Acceptance criteria

- Check applicable environment variables, files, exit statuses, and effects against reference material; each appears in the page.

### Related references and usable examples

<span style="color: #D97706; font-weight: bold;">cli-man-content-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-content-004` | Related references and usable examples |

#### Definition

Each page must link to related command pages and explain
how to reach CLI help. Examples must use the syntax and defaults of the
documented version and must exclude secrets and private data.

#### Acceptance criteria

- Follow related-page and help references and check examples against the documented version; links resolve and examples contain no private data.

## Generation and rendering

### Offline generation to a selected directory

<span style="color: #D97706; font-weight: bold;">cli-man-generation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-generation-001` | Offline generation to a selected directory |

#### Definition

The product must provide a documented way to generate manpages
into a caller-selected directory without installing them. Generation must work
without credentials, network access, product configuration, or background
services and must perform no operational action. Generation may use development
or packaging tools; the installed executable need not contain a generator.

#### Acceptance criteria

- Generate into a selected directory offline without product configuration, credentials, or services; pages are written without installation or operational effects.

### Valid roff and literal text rendering

<span style="color: #D97706; font-weight: bold;">cli-man-generation-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-generation-002` | Valid roff and literal text rendering |

#### Definition

Generated pages must use valid roff markup suitable for
the documented manual section and render with the declared manpage tools.
User commands belong in section 1; other page types use their applicable section. Generation must escape
command metadata so that punctuation, backslashes, and leading control characters
render as literal text rather than unintended roff instructions.

#### Acceptance criteria

- Render metadata containing roff-sensitive punctuation, backslashes, and leading control characters with declared tools; text renders literally in the correct manual section.

### Readable terminal presentation

<span style="color: #D97706; font-weight: bold;">cli-man-generation-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-generation-003` | Readable terminal presentation |

#### Definition

Pages must contain no terminal color escapes or raw
Markdown formatting artifacts. Rendering must preserve complete descriptions,
legible indentation, and copyable command syntax at narrow and wide terminal
widths.

#### Acceptance criteria

- Render at narrow and wide widths; descriptions and command syntax remain complete without ANSI escapes or raw Markdown artifacts.

### Reproducible page content

<span style="color: #D97706; font-weight: bold;">cli-man-generation-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-generation-004` | Reproducible page content |

#### Definition

Identical command metadata, supplemental text, version,
and explicit generation options must produce identical page content. Generation
must not embed the current time or machine-specific paths implicitly.

#### Acceptance criteria

- Generate twice with identical inputs; page contents are identical and contain no implicit time or host-specific paths.

### Actionable generation failures

<span style="color: #D97706; font-weight: bold;">cli-man-generation-005</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-generation-005` | Actionable generation failures |

#### Definition

Generation failures must report the affected destination
and cause, return a nonzero exit status, and leave no truncated page at its final
destination. Generation must report success only after writing all requested
pages.

#### Acceptance criteria

- Generate into an unwritable destination; the operation fails with the destination and cause, and no truncated final page remains.

## Installation and discovery

### User-owned installation and artifact access

<span style="color: #D97706; font-weight: bold;">cli-man-installation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-installation-001` | User-owned installation and artifact access |

#### Definition

For target platforms with manpage installation support,
installation documentation must identify generated page names, destination
directories, and viewing commands. It must cover a user-selected manual path
without requiring administrator access. Other target platforms must document
how to obtain the generated reference artifacts without requiring a man viewer.

#### Acceptance criteria

- Follow documented user-owned installation and viewing instructions on applicable targets; other targets provide reference artifacts without requiring a viewer.

### Package version agreement and discovery

<span style="color: #D97706; font-weight: bold;">cli-man-installation-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-installation-002` | Package version agreement and discovery |

#### Definition

When a package includes manpages, they must match the
packaged executable's version. On platforms with manpage installation support,
users must be able to discover installed pages through documented `man` invocations.

#### Acceptance criteria

- For packages containing manpages, compare page and executable versions and open installed pages through documented man invocations.

### Platform-specific installation conventions

<span style="color: #D97706; font-weight: bold;">cli-man-installation-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-man-installation-003` | Platform-specific installation conventions |

#### Definition

When macOS or Linux is a declared target, documentation
must provide a user-owned manpage installation method and a `man` invocation
that uses it, including any required manual search-path configuration. When a
Linux target lacks a manpage viewer, documentation must identify the viewer as
an optional prerequisite for reading installed pages. When Windows is a declared
target, users must be able to obtain reference artifacts without installing a
Unix environment. When a package manager installs manpages, the package must use
that manager's manual directory conventions.

#### Acceptance criteria

- Verify macOS and Linux user installation and search-path instructions, Linux viewer prerequisites, Windows artifact access, and applicable package-manager destinations.
