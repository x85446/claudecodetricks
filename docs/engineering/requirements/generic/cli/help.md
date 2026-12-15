# CLI help requirements

Help gives users enough information to choose a command, supply its arguments,
and correct an input error without reading source code or guessing keywords.
The following requirements define the CLI help contract. “Must” identifies a
required behavior. The acceptance criteria describe how to verify that behavior.
Requirement IDs use `HELP-<subsection>-<number>`, with three-digit numbering
starting at `001` in each subsection.

## Applicability

These requirements apply to the capability named by this document on the
product's declared target platforms. A platform-specific requirement applies when that platform is a declared
target; it does not require adding that platform. Within an applicable platform,
explicit baseline capabilities are required even if they are not implemented.
Other conditional requirements apply when their stated trigger is present. Product documentation must
identify the applicable platforms and supported interfaces.

## Shared help metadata

### Shared interface metadata

<span style="color: #D97706; font-weight: bold;">cli-help-framework-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-framework-002` | Shared interface metadata |

#### Definition

Command and flag metadata must supply descriptions, accepted values,
defaults, and examples. Help and validation errors must use the same definitions. Where completion or
machine-readable help exists, it must use those definitions as well.

#### Acceptance criteria

- Compare help and error metadata, plus completion and machine-readable help when present; accepted values, defaults, and descriptions agree.

## Complete help

`<program>` denotes the executable name of the product adopting these requirements.

### Help access without operational dependencies

<span style="color: #D97706; font-weight: bold;">cli-help-complete-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-complete-001` | Help access without operational dependencies |

#### Definition

Every public command must support `--help`.
`<program> help <command>` must reach the same command help, including nested
command paths where supported. Help must succeed without a product configuration, credentials,
network access, or a running background service and must perform no operational action.

Both help forms must resolve every public nested command path. Invoking a
non-operational command group without a subcommand must show that group's usage
and available public subcommands without performing an operational action.
A command that performs an operation itself must document that behavior explicitly.


#### Acceptance criteria

- Invoke both help forms for each public command with configuration, credentials, network, and services unavailable; help succeeds without operational effects.
- Invoke each intermediate non-operational group without a subcommand; its own
  usage and immediate public subcommands appear without operational effects.
- Request both help forms at every declared depth, including the deepest leaf;
  each resolves the intended command.

### Complete command reference

<span style="color: #D97706; font-weight: bold;">cli-help-complete-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-complete-002` | Complete command reference |

#### Definition

Each command's help must include:

- A concise purpose and a description of its behavior.
- Usage with required arguments, optional arguments, and repeatable arguments.
- Positional argument definitions, accepted forms, and selection behavior when
  an optional argument is omitted.
- Subcommands with descriptions, where applicable.
- Local and inherited flags, including short aliases, value types, defaults,
  and whether each flag requires a value.
- Every accepted keyword for finite choices, with a definition for each keyword.
- Relevant constraints, incompatible flags, and precedence rules.
- Copyable examples for the common operation and meaningful alternatives.

Purpose, basic usage, and runnable examples must appear before the detailed
flag reference. This order must apply to root and nested command help without
omitting any of the required reference information.

#### Acceptance criteria

- Inspect each public command's help against its metadata; all applicable content listed in the definition appears.
- Render root and nested help; purpose, usage, and runnable examples precede the detailed flag list.

### Clear terminology and defaults

<span style="color: #D97706; font-weight: bold;">cli-help-complete-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-complete-003` | Clear terminology and defaults |

#### Definition

Help must define unfamiliar terms where users encounter them,
describe default behavior explicitly, and use descriptive placeholders such as
`<format>` and `<resource>`. Public help must exclude hidden implementation commands.

#### Acceptance criteria

- Review terminology, placeholders, and defaults; terms are defined and hidden implementation commands are absent.

Help and diagnostics follow **cli-output-verbosity-001** in [output.md](output.md),
including the explicit silent-mode exception. Secret presentation follows
**cli-output-secrets-001** there; sensitive input remains permitted.

## Color and readability

### Consistent and accessible color

<span style="color: #D97706; font-weight: bold;">cli-help-color-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-color-001` | Consistent and accessible color |

#### Definition

Help and diagnostics must use a consistent CLI palette to distinguish
headings, commands, flags, values, and errors. Body text must remain readable with
the terminal's foreground and background colors. Words and layout must convey
every meaning conveyed by color.

#### Acceptance criteria

- Compare colored and plain help; role styling is consistent and words and layout retain every meaning.

### Color controls and precedence

<span style="color: #D97706; font-weight: bold;">cli-help-color-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-color-002` | Color controls and precedence |

#### Definition

Help must use the shared color controls and precedence in
**cli-output-color-001** in [output.md](output.md). The same controls must work
for root help, nested help, and usage-error diagnostics, including errors that
occur before normal command execution.

#### Acceptance criteria

- Apply the shared automatic, forced, disabled, and NO_COLOR cases to root help, nested help, and early usage errors; each follows the same policy.

### Readable wrapping and alignment

<span style="color: #D97706; font-weight: bold;">cli-help-color-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-color-003` | Readable wrapping and alignment |

#### Definition

Help must wrap text to the available terminal width and align
descriptions using visible character widths, excluding ANSI escapes. Long names
and narrow terminals must preserve complete descriptions. Information preservation follows **cli-output-color-002** in [output.md](output.md).

#### Acceptance criteria

- Render long names and descriptions at narrow and wide widths; visible alignment ignores ANSI escapes and no text is lost.

### Automatic terminal color detection

<span style="color: #D97706; font-weight: bold;">cli-help-color-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-color-004` | Automatic terminal color detection |

#### Definition

Help must use color on a color-capable terminal when the shared automatic-color
policy in **cli-output-color-001** in [output.md](output.md) enables it. Headings,
commands, flags, values, and errors must retain the role styling required by
**cli-help-color-001**. Color must preserve information according to
**cli-output-color-002** in [output.md](output.md).

#### Acceptance criteria

- Show root and nested help on a color-capable terminal with automatic mode enabled; applicable help roles receive color.
- Repeat with redirection or NO_COLOR; help follows the shared policy and retains the same information.

### Terminal width and fallback layout

<span style="color: #D97706; font-weight: bold;">cli-help-color-005</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-color-005` | Terminal width and fallback layout |

#### Definition

When the terminal reports its width, help must use that width.
When width detection fails or output is redirected, help must use a documented
default width. When a command name or value cannot fit on one line, help must
preserve its text and move the description to a readable continuation line.

#### Acceptance criteria

- Exercise reported width, failed width detection, redirected output, and overlong tokens; help uses the documented fallback and readable continuation lines.

## Actionable input errors

### Contextual guidance for rejected input

<span style="color: #D97706; font-weight: bold;">cli-help-errors-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-001` | Contextual guidance for rejected input |

#### Definition

When Cobra matches a command or pflag matches a flag but rejects the
input, the diagnostic must provide guidance for that command or flag beyond the
parser's error text.

#### Acceptance criteria

- Submit invalid input to a recognized command or flag; the diagnostic adds context-specific correction guidance to the parser error.

### Required diagnostic content

<span style="color: #D97706; font-weight: bold;">cli-help-errors-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-002` | Required diagnostic content |

#### Definition

An input-error diagnostic must include:

1. The failing argument or flag and the reason it failed.
2. The required syntax or value type.
3. Accepted keywords and their definitions when the choice is finite.
4. A corrected, copyable example.
5. The command-specific `--help` invocation for further details.

#### Acceptance criteria

- Inspect each input-error diagnostic; it includes the reason, syntax or type, applicable value definitions, corrected example, and specific help invocation.

### Guidance for common input failures

<span style="color: #D97706; font-weight: bold;">cli-help-errors-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-003` | Guidance for common input failures |

#### Definition

Missing and invalid values must receive the same accepted-value
definitions. Missing positional arguments must receive their definitions and
usage. Unknown flags and commands must receive relevant suggestions when a
close match exists. Conflicting flags must name the conflict and explain the
valid combination.

For an invalid nested command, the diagnostic must name the unresolved token,
show the successfully matched parent path, and list valid immediate public
subcommands with descriptions. It must provide that parent's help invocation
and must not execute an ancestor's operation as a fallback.


#### Acceptance criteria

- Exercise missing and invalid values, missing positional arguments, near-match unknown names, and conflicting flags; each receives its defined guidance.
- Insert an unknown token at each command-group depth; diagnostics identify the
  failing level, matched parent, valid next commands, and parent-specific help.
- Verify invalid nested paths perform no ancestor operation.

### Focused diagnostics and secret protection

<span style="color: #D97706; font-weight: bold;">cli-help-errors-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-004` | Focused diagnostics and secret protection |

#### Definition

Diagnostics must focus on the error and exclude unrelated root-level
help and global flags. For open-ended values, diagnostics must explain the
expected format and provide an example. Diagnostics must not echo secret values.

#### Acceptance criteria

- Exercise open-ended and secret-bearing inputs; guidance explains the format without unrelated help or secret disclosure.

### Output streams and exit status

<span style="color: #D97706; font-weight: bold;">cli-help-errors-005</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-005` | Output streams and exit status |

#### Definition

Explicit help must write to standard output and exit successfully.
Usage errors must write to standard error. Invalid input must use a documented nonzero
usage-error exit code and perform no operational action.

#### Acceptance criteria

- Capture output streams and exit codes for help and invalid input; help succeeds on stdout, errors fail on stderr, and neither performs operational actions.

### Finite-choice value guidance

<span style="color: #D97706; font-weight: bold;">cli-help-errors-006</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-help-errors-006` | Finite-choice value guidance |

#### Definition

When a flag requires a value from a finite set, a missing or
unsupported value must produce a diagnostic that lists every accepted keyword
and defines its meaning. The diagnostic must identify the default, if one exists,
and explain any conditions that affect a keyword's behavior. An unsupported
value must also identify the rejected value. Both error paths must include valid
command syntax, a corrected example, and the command-specific help invocation.

#### Acceptance criteria

- For each finite-choice flag, omit its value and supply an unsupported value; both diagnostics define every keyword, default and conditions, valid syntax, example, and help invocation, and the latter names the rejected value.
