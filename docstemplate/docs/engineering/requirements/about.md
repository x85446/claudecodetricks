# Requirements design language

Requirements describe the behavior a system must provide. Each requirement has
a stable identifier, an explicit obligation, and an observable result. These
documents define the product contract; they do not report implementation status.

## Generic and product requirements

Requirements have two scopes:

| Directory | Scope |
| --- | --- |
| `generic/` | Portable requirements that other products can adopt. |
| `product/` | Requirements for features and interfaces specific to one product. |

Generic requirements must avoid product names, commands, feature vocabulary,
file formats, paths, and interfaces specific to one product. They may prescribe
shared libraries and engineering choices, such as Cobra and pflag for a selected Go CLI. Language-specific
requirements depend on the matching choice in [generic/language.md](generic/language.md). Portability
means another product can adopt the requirement without rewriting references to
a product's features.

Product requirements must describe obligations that depend on the product's
features or interfaces. For example, requirements for a product's plugin
contracts belong in `product/plugins.md`.

Express reusable behavior generically whenever possible. A finite-choice flag's
error requirements belong in [generic/cli/help.md](generic/cli/help.md); they do not
need a product-specific example to define the contract. Create a product section
only when a distinct product obligation requires it. A generic section does not
require a matching product file. Product requirements reference applicable
generic requirements instead of copying them. Overrides use matching identifiers
as described below.

## Product overrides

A requirement in `product/xxx.md` overrides fields of the requirement with the
same identifier in `generic/xxx.md`. Title comes from the heading. The content fields are `Iterations`, `Definition`,
`Depends`, `Examples`, `Acceptance criteria`, and `Selection`.

For each matching identifier, a field present in the product file replaces the
entire corresponding generic field. An omitted field inherits its generic
content. Replacement applies to the whole field, including its paragraphs,
tables, and lists; it does not merge individual sentences or list items.

For example:

```markdown
<!-- generic/xxx.md -->
### Application directories

<span style="color: #D97706; font-weight: bold;">xxx-yyy-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `xxx-yyy-001` | Application directories |

#### Definition

The application must use the platform's native directories.

#### Acceptance criteria

- Verify that resolved directories follow the selected platform policy.
```

```markdown
<!-- product/xxx.md -->
### Application directories

<span style="color: #D97706; font-weight: bold;">xxx-yyy-001</span>

#### Definition

The application must use XDG directories.
```

The effective requirement inherits its Title and Acceptance criteria and uses
the product Definition. Include only fields that differ. To remove inherited
optional Examples, supply an Examples field containing `None.`; omitting the
field inherits it. Required fields must remain populated in the effective
requirement.

Generic requirements without matching product identifiers remain applicable.
A missing product file leaves all generic requirements applicable. Additional
product requirements use distinct identifiers and contain all required fields.
References must include the document path when distinguishing a generic field
from its product replacement.

For example, a `product/paths.md` that defines `paths-macos-001` with only a
Selection field inherits the Title “macOS application directories” from
[generic/paths.md](generic/paths.md). That Selection field can restrict the
policy to XDG and supply that default; the other fields inherit from the
generic requirement. Other platform requirements retain their generic definitions.

Review the effective requirement after applying overrides. When a Definition
changes, check inherited Examples and Acceptance criteria for conflicts and
explicitly override those fields when needed. Inherited criteria remain binding;
a conflicting criterion must not be silently discarded.

When generic choices do not cover a product's needs, define the exception in the
corresponding `product/<directory...>/<filename>.md` file. Override Selection using the same base
ID and include the complete desired choice mapping and a valid default. Override
Definition and Acceptance criteria when the added choice needs different behavior.
A product-only requirement uses a distinct ID and supplies all required fields.
The human choices file selects defined choices; it must not invent new ones.

## Conditional requirements and baselines

Use “When <condition>, <component> must <behavior>” to make a requirement concrete
without expanding its scope. Name the trigger explicitly: a declared target
platform, an input form, a terminal capability, a packaging method, or a runtime
condition. Specify the fallback when the condition cannot be met or detected.

A conditional baseline requires the stated behavior whenever its trigger applies.
For example, when Windows is a declared target, PowerShell completion is required.
The requirement does not add Windows as a target. Shell support does not imply
that the shell is preinstalled or that the product installs it.

Distinguish required baselines from optional extensions. Avoid “where supported”
when it lets an implementation omit the capability that the requirement intends
to require. Acceptance criteria must cover applicable branches and fallbacks;
inapplicable platforms do not require builds or validation.

## Document structure

Each requirements document covers one subject and uses this structure. Generic
requirements and additional product requirements supply all required fields;
product overrides supply only changed fields, in the same order:

1. One H1 title that names the subject and ends with “requirements”.
2. A short statement of purpose and scope.
3. H2 sections that group related requirements.
4. An H3 heading containing the human-readable title, followed by a separate
   bold orange master ID using the canonical span below.
5. An H4 `Iterations` table listing valid full IDs.
6. A required H4 `Definition` section immediately after Iterations.
7. An optional H4 `Depends` section containing activation dependencies.
8. An optional H4 `Examples` section when examples clarify the behavior.
9. A required H4 `Acceptance criteria` section with observable checks.
10. An optional H4 `Selection` section at the end, containing decision metadata
    in YAML.

Keep each requirement's title, definition, examples, and acceptance criteria together.
Use sentence case for titles and name the requirement's subject in a short
phrase. Prefer stable subjects such as “macOS application directories” over
policy-specific titles such as “Native macOS application directories”. Put the
selected policy in Definition. Titles help readers scan the document; IDs remain
the stable reference and override key. Inherit the generic title unless the
requirement's subject needs a product-specific name.
Do not collect acceptance criteria at the end of the document. Omit empty example
sections. Tables, lists, and code blocks belong within the applicable field.

Each requirement subject must have its own lowercase Markdown file under
`generic/` or `product/`. Related subjects may share a directory, such as
`generic/cli/command.md`, `generic/cli/output.md`, and `generic/cli/help.md`.
Directory and filename components form the requirement ID prefix.

Product overrides must mirror the generic relative path. For example,
`product/cli/output.md` overrides `generic/cli/output.md`. The `generic` and
`product` scope names are excluded from IDs, so both files use matching IDs.
Additional product requirements follow the same path-derived naming convention.

Keep design rationale next to the requirement it explains. Keep implementation
progress, task lists, and change history outside requirements documents.

## Iterations tables

Each generic requirement and additional product requirement must include an
Iterations table first, immediately before Definition. For a decision, list every
available full choice ID, its meaning, and whether it belongs to the default
selection. Show selection cardinality below the table. When the default is an
empty set, state “Default: no choices selected.” Do not invent an ID for that set.

For an ordinary requirement, list its base ID and title in a single row. For a
multiselect decision, rows represent individual choices; do not enumerate every
combination. The requirement's constraints determine valid combinations.

Selection YAML is authoritative for choice keys, labels, defaults, and cardinality.
The table is its human-readable projection and must agree with it. An inherited
table must reflect the effective product Selection. A product override that
changes Selection must include the corresponding Iterations table, without
copying an unchanged Definition. In that case the table appears first in the
partial override; the resolved document places it before the inherited Definition.

## Requirement identifiers

Requirement and choice references use this grammar:

```text
<directory...>-<filename>-<subcategory>[-<subcategory>...]-<number>[-<selection>]
```

| Component | Format | Example |
| --- | --- | --- |
| Directory | Optional lowercase directory segments relative to the scope root | `cli` |
| Filename | Lowercase filename without `.md` | `completion` |
| Subcategory | One or more lowercase alphanumeric segments, each beginning with a letter | `shells-linux` |
| Number | Three digits starting at `001` within the complete subcategory path | `001` |
| Selection | Optional lowercase alphanumeric choice key beginning with a letter | `bash` |

All ID components use lowercase. Directory and filename components must begin
with a letter and contain only lowercase letters or digits. Nested directory
components are joined with hyphens. Root-level files omit the directory segment:
`generic/paths.md` supplies the prefix `paths`; `generic/cli/output.md` supplies
`cli-output`. At least one subcategory follows the file prefix.

The three-digit numeric segment separates requirement identity from its optional
choice. Subcategory segments and choice keys must not contain hyphens internally
or consist only of digits. A choice reference has exactly one selection suffix.
Multiselect decisions list separate choices; they do not chain suffixes.

`cli-completion-shells-linux-001` identifies the Linux shell requirement.
`cli-completion-shells-linux-001-bash` identifies its Bash choice.
`distribution-install-macos-homebrew-001-user` illustrates a deeper hierarchy;
its existence must be established by a definition before it can be selected.

Order subcategories from subject to specialization. Prefixes provide grouping;
all applicability and choice semantics must be declared in the requirement,
rather than guessed from a segment's spelling. Platform-specific decisions use
platform-specific IDs; shared behaviors retain shared IDs.

Identifiers must be unique within each scope. The same identifier across scopes
identifies an override in the corresponding section file. Use a title-only H3
heading and place the master ID in its own paragraph immediately below it:

```html
<span style="color: #D97706; font-weight: bold;">paths-scope-001</span>
```

The parser reads the text content of this standalone span as the requirement ID.
It must validate the ID grammar and require exactly one master ID between each
requirement heading and its first H4 field. The title and CSS are presentation;
neither determines identity. Table entries, cross-references, and sample IDs in
code fences must not be interpreted as master IDs.

Product overrides display the generic title when they inherit it. A matching
title is a display copy, not an additional behavior override; a different title
explicitly replaces it. The renderer must refresh inherited display titles when
the generic title changes. Product fields remain partial overrides.

Use ordinary Markdown headings and tables. H3 headings contain human-readable
requirement titles for editor outline navigation. Requirements documents must not
contain tables of contents, disclosure wrappers, or separate H4 Title fields. Selection
YAML belongs at the end of its requirement. The following example shows the
canonical presentation:

```markdown
## Scope and classification

### Apply requirements to declared targets

<span style="color: #D97706; font-weight: bold;">paths-scope-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-scope-001` | Apply requirements to declared targets |

#### Definition

When an operating system is a declared product target, its platform-specific
path requirements must apply. These requirements must not require adding
another operating system to the product's targets.

#### Examples

A product targeting macOS and Linux applies their path requirements without
requiring a Windows build.

#### Acceptance criteria

- Verify that each declared target has applicable path requirements.
- Verify that undeclared platforms introduce no build or validation obligation.
```

Keep an identifier stable when refining the same requirement. Assign the next
unused number when adding a requirement to a subsection. Do not renumber existing
requirements to match their display order or reuse an identifier for a different
obligation. References use the full identifier and a link to its document.

## Choices and defaults

An ordinary requirement has no Selection field. A decision uses a fenced YAML
mapping under Selection. Its Title, Definition, Examples, and Acceptance criteria
remain human-readable Markdown. The definition must explain every available
choice and its consequences.

```yaml
type: multiple
minimum: 1
default:
  - bash
  - zsh
  - fish
choices:
  bash:
    label: Bash
  zsh:
    label: Zsh
  fish:
    label: Fish
```

`type` is `single` or `multiple`. Single-select defaults contain one choice key
as a scalar. Multiselect defaults contain a list and must satisfy `minimum` and
any `maximum`. If omitted, minimum is zero and maximum is the number of available
choices. Every decision must declare a valid default; an empty multiselect
list is valid only when its minimum permits it. Defaults apply without prompting.
Unknown keys, duplicate choices, invalid cardinality, and incompatible selections
must produce diagnostics rather than silently reverting to defaults.

## Dependencies

A Depends field lists complete choice IDs that activate the requirement. It may
appear on an ordinary requirement or a decision. With one reference, use a plain
list. Multiple references must declare `All:` or `Any:` explicitly:

```markdown
#### Depends

All:
- distribution-platform-001-macos
- distribution-channel-macos-001-dmg
```

```markdown
#### Depends

Any:
- distribution-channel-macos-001-homebrew
- distribution-channel-linux-001-homebrew
```

Each list item must contain exactly one full choice ID. Nested groups are not
part of this format. A dependency is satisfied only when its owning requirement
is active and that choice is selected. Unsatisfied dependencies make a requirement
inactive; they must not auto-select prerequisites. Unknown references, duplicate
references, and cycles are errors, even when a branch is inactive.

An omitted Depends field makes a generic requirement unconditional. An omitted
product field inherits generic dependencies; a product field containing `None.`
explicitly removes them. Product overrides replace a whole dependency field.
Runtime conditions such as missing files or redirected output remain in Definition
and Acceptance criteria rather than activating product choices.

Platform targets are selected by **distribution-platform-001** in
[generic/distribution.md](generic/distribution.md). Its default is macOS. Minimum
OS versions, Linux distributions, and distribution channels have their own
conditional decisions and defaults. No separate target document or external
platform declaration is required to resolve choices.

## Resolution without explicit decisions

Every Selection field must have a valid default, including inactive decisions
that may become applicable later. Ordinary requirements have no artificial choice;
they apply unconditionally or through their dependencies. An empty human choice
table must resolve all active decisions without questions or guessed inputs.

Apply product field overrides, validate all definitions and references, and
resolve dependencies in topological order. For each active decision, use its
explicit row or effective default. Inactive decisions produce no selected choices.
Validate cardinality and compatibility after resolution. Unrecognized or invalid
explicit choices must fail rather than falling back silently.

The default platform is macOS and its minimum is version 15. Generic macOS user
paths default to native locations, and a product override can select XDG.
Completion defaults to Zsh and Bash. Distribution channels default to an empty set, meaning
no channel delivery obligation. These defaults describe the intended contract;
they do not attest to implementation or release qualification.

Choices activate obligations only within their applicable scope. Unselected
branches do not require implementation or validation. A selected policy may
reference another requirement's named choice without selecting that choice on
another platform. Dependencies must resolve without cycles; unknown references
or conflicts are errors.

A product Selection field replaces the entire generic Selection mapping, just
like other fields. Resolve product field overrides first, then applicability,
then explicit selections or defaults. This allows a product to narrow available
choices and change a default. Explicit choices must be valid under the effective
Selection mapping. The effective Definition and Acceptance criteria must agree
with the available choices.

## Human choice file

[generic-choices.md](generic-choices.md), beside this document, is the authoritative
human-editable record of departures from defaults. Its table uses these columns:

| Requirement ID | Description | Selected choice IDs |
| --- | --- | --- |
| cli-completion-shells-linux-001 | Linux completion shells | bash, fish |

This row is illustrative. Requirement ID is an exact base ID; Selected choice IDs
contains comma-separated choice keys from that requirement. Each key expands to
`<requirement-ID>-<choice>`. Description and surrounding prose are ignored by the
parser. Labels can contain spelling mistakes without changing behavior; keyword
mistakes must produce errors identifying the row and valid choices.

Omitting a row uses the effective default. A row containing `[]` explicitly selects
no choices when permitted. A blank choice cell is invalid, and duplicate rows are
invalid. An empty table uses all applicable defaults. Explicit selections for
inactive requirements must produce a diagnostic so stale decisions remain visible.
Targets are resolved through the platform decision and its default or explicit
selection in this table. No Platform column is needed because specialized decisions have distinct IDs.

## Generated choice representation

`generic-choices.yaml` is generated from effective requirement definitions,
dependencies, and `generic-choices.md`. It must not be edited by hand or used to
overwrite the human file. Its header is:

```yaml
# --machine generated: do not edit
# Source: generic-choices.md
```

The representation records base IDs, resolved full choice IDs, applicability,
and selection provenance. For example:

```yaml
schema_version: 1
requirements:
  cli-completion-shells-linux-001:
    applicable: true
    source: explicit
    definition_source: generic/cli/completion.md
    selection_source: generic/cli/completion.md
    choices:
      - cli-completion-shells-linux-001-bash
      - cli-completion-shells-linux-001-fish
  paths-macos-001:
    applicable: true
    source: default
    definition_source: generic/paths.md
    selection_source: product/paths.md
    choices:
      - paths-macos-001-xdg
```

This example assumes both platforms are selected through distribution-platform-001. Inactive decisions use
`applicable: false`, `source: inactive`, and `choices: []`. Ordinary requirements
need no choice entry. Generation must reject invalid dependency definitions, invalid
selections, inconsistent definitions, and dependency cycles before replacing
output. Generated output must identify its source revision or content digest so
consumers can detect stale results. Defaults and explicit choices must remain
inspectable without requiring users to maintain the generated file.

This document specifies the parser and renderer contract. The generated file is
an output of tooling, not an additional hand-authored requirements document.

## Requirement language

Use active voice, present tense, and concrete subjects. State what the system
must do under a defined condition.

| Term | Meaning |
| --- | --- |
| Must | Required behavior. |
| Must not | Prohibited behavior. |
| May | Explicitly permitted behavior or an optional capability. |

Use “must” consistently for obligations. Avoid “should”, “ideally”, “try to”, and
other wording that leaves acceptance uncertain. Use “can” to describe capability,
not to establish an obligation. Define specialized terms and abbreviations where
readers first encounter them.

Each identifier covers one coherent obligation. Related details can share a
statement or a list when they define one behavior. Give independently verifiable
behaviors separate identifiers when they need separate acceptance decisions.

Specify applicable inputs, defaults, constraints, outputs, errors, and side
effects. Replace vague qualities such as “robust”, “fast”, and “user-friendly”
with observable behavior or a measurable limit. Name required libraries or
architecture only when they form part of the engineering contract.

Describe behavior directly. Exclude edit annotations, migration narratives, and
comparisons with earlier implementations. A requirement states the contract,
not whether the implementation currently satisfies it.

## Examples

Examples clarify requirements with realistic, copyable inputs and representative
outputs. Introduce each example with its triggering condition and identify the
requirement it illustrates.

State whether output must match exactly or only convey equivalent information.
Use placeholders for variable values and define them. Keep credentials and
private data out of examples. Examples supplement explicit requirements; they
do not introduce unstated obligations.

## Acceptance criteria

Acceptance criteria describe observable checks under the requirement they verify.
The enclosing ID establishes their scope; repeat other IDs only for cross-references. Include the input or condition and the expected result.
Cover relevant success, failure, boundary, and environment-dependent cases.

For example:

> **cli-help-errors-006:** Given a finite-choice flag with a missing or unsupported
> value, the diagnostic lists and defines every accepted keyword, identifies the
> applicable default and conditions, and provides valid syntax, a corrected
> example, and a command-specific help invocation.

Criteria describe evidence needed for acceptance. Test results and completion
status belong in validation reports, plans, or pull requests.

## Review checklist

- The document defines a clear subject and scope.
- Generic requirements contain no product-specific interface references.
- Product requirements describe distinct product obligations and reference
  applicable generic requirements.
- Each requirement subject has its own lowercase file; IDs begin with its
  directory and filename path relative to `generic/` or `product/`.
- Every requirement has an identifier in the required format, unique within its
  scope; matching identifiers across scopes identify intentional overrides.
- Every obligation uses “must” or “must not” and names the responsible component.
- Each statement provides enough detail for an acceptance decision.
- Examples agree with the requirements and define their matching expectations.
- Every effective requirement has a title in its H3 heading, plus H4 Definition
  and Acceptance criteria fields. Iterations comes first, followed immediately
  by Definition, optional Depends and Examples, Acceptance criteria, and
  optional Selection last.
- Every requirement heading has exactly one standalone bold orange master ID.
- Product headings display inherited titles or explicitly replace them; matching
  titles remain inherited display copies.
- Requirement documents use H3 titles for editor outline navigation and contain
  no tables of contents or disclosure wrappers.
- Product overrides contain only changed fields; omitted fields inherit generic
  content, and the effective fields agree with one another.
- Each title gives readers a concise name for the requirement.
- Criteria verify their enclosing requirement and cover applicable conditions
  and fallbacks.
- The text describes the contract in present tense without narrating edits.
- Iterations tables list all valid full IDs and agree with effective Selection
  metadata, including defaults and cardinality.
- Every decision has valid defaults, documented choices, and explicit applicability.
- Choice references resolve, and product selections satisfy effective constraints.
- The document passes `~/.claude/hooks/doc-guard scan <file>`.
