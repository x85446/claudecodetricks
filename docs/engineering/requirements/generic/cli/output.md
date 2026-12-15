# Command output requirements

Command output serves people, scripts, and agents. These requirements define
result formats, format selection, error identifiers, data fidelity, and structured
interface discovery. They apply to CLI-owned results. Commands that relay another
program's stdout or provide an interactive session must document that boundary
and must not silently reformat the relayed stream. Explicit verbosity level 0
suppresses relayed terminal output under **cli-output-verbosity-001**.

Command grammar belongs in [command.md](command.md). Help presentation and usage-error
guidance belong in [help.md](help.md).

## Output formats

### Supported output formats

<span style="color: #D97706; font-weight: bold;">cli-output-format-supported-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-output-format-supported-001-text` | Plain text | Yes |
| `cli-output-format-supported-001-json` | JSON | Yes |
| `cli-output-format-supported-001-csv` | CSV | No |
| `cli-output-format-supported-001-yaml` | YAML | No |
| `cli-output-format-supported-001-table` | Terminal table | No |
| `cli-output-format-supported-001-tsv` | TSV | No |
| `cli-output-format-supported-001-jsonl` | JSON Lines | No |

Selection: multiple choices; minimum 1, maximum 7.

#### Definition

The product must support the selected output formats for CLI-owned command
results. The default supported set is `text` and `json`.

| Choice | Representation |
| --- | --- |
| text | Human-readable values or lines without requiring aligned table columns. |
| json | One valid JSON document containing the complete result. |
| csv | Flat records with a header row and CSV quoting for delimiters, quotes, and newlines. |
| yaml | One YAML document representing the result without application-specific tags. |
| table | Labeled, aligned columns for terminal reading. |
| tsv | Flat records separated by tabs, with a header and a documented escaping convention. |
| jsonl | One complete JSON value per line, suitable for incremental records. |

Every result command must support at least one selected lossless structured
format from `json`, `yaml`, and `jsonl`, as required by **cli-output-data-001**.
The supported set must therefore include at least one of these choices. A command
may reject a selected flat format when its result cannot be represented under a
documented mapping. Such limits must be documented and checked before an operation
with side effects starts. Nested data must not be discarded silently.

#### Acceptance criteria

- With no explicit selections, verify text and JSON are supported.
- For each supported format, render representative results and parse machine
  formats with a compatible reader; quoting and escaping preserve values.
- Verify every result command has a supported lossless structured format, and
  incompatible flat formats fail before operational side effects.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- text
- json
choices:
  text:
    label: Plain text
  json:
    label: JSON
  csv:
    label: CSV
  yaml:
    label: YAML
  table:
    label: Terminal table
  tsv:
    label: TSV
  jsonl:
    label: JSON Lines
```

### Default output format

<span style="color: #D97706; font-weight: bold;">cli-output-format-default-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-output-format-default-001-text` | Plain text | Yes |
| `cli-output-format-default-001-json` | JSON | No |
| `cli-output-format-default-001-csv` | CSV | No |
| `cli-output-format-default-001-yaml` | YAML | No |
| `cli-output-format-default-001-table` | Terminal table | No |
| `cli-output-format-default-001-tsv` | TSV | No |
| `cli-output-format-default-001-jsonl` | JSON Lines | No |

Selection: one choice.

#### Definition

When `--format` is omitted, the CLI must use the selected default format.
The default choice is `text`. The chosen default must belong to the effective
supported set in **cli-output-format-supported-001**. An incompatible combination
must fail requirements validation; it must not silently enable a format.

The default must apply consistently across result commands and must be supported
by each of them. Redirection must not silently change the selected format;
terminal styling may adapt according to the color requirements below.

#### Acceptance criteria

- Resolve an empty choices file; the default is text and belongs to the
  supported text/JSON set.
- Compare omitted --format with explicit --format text under the default
  policy, both interactively and through redirection; representations agree.
- Select a default outside the supported set or unsupported by a result command;
  validation reports the incompatible choice.

#### Selection

```yaml
type: single
default: text
choices:
  text:
    label: Plain text
  json:
    label: JSON
  csv:
    label: CSV
  yaml:
    label: YAML
  table:
    label: Terminal table
  tsv:
    label: TSV
  jsonl:
    label: JSON Lines
```

### Output format flag

<span style="color: #D97706; font-weight: bold;">cli-output-format-flag-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-format-flag-001` | Output format flag |

#### Definition

Commands with selectable result formats must accept `--format <format>`.
The flag must retain the same name and meaning across commands and use an
inherited definition for command groups. Commands that relay another program's
output must document whether the flag is unsupported or applies only to a
CLI-owned envelope.

Accepted values must come from **cli-output-format-supported-001**, subject to
documented command compatibility. Omitting the flag must follow
**cli-output-format-default-001**. Help and diagnostics must derive values and their
meanings from the same metadata, following **cli-help-framework-002** and
**cli-help-errors-006** in [help.md](help.md).

#### Acceptance criteria

- At root and nested result commands, verify inherited --format has consistent
  semantics and accepts the supported values applicable to that command.
- Omit the flag and verify the selected default; omit its value or supply an
  invalid value and verify accepted-format definitions and correction guidance.
- Verify format validation occurs before side effects and relayed-output
  commands clearly identify their flag behavior.

## Result and error contracts

### Structured command results

<span style="color: #D97706; font-weight: bold;">cli-output-data-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-data-001` | Structured command results |

#### Definition

Every command producing a CLI-owned result must provide a lossless structured
representation using a selected JSON, YAML, or JSON Lines format. The result must
preserve documented field names, types, and record boundaries. Secret values
follow the explicit masking contract in **cli-output-secrets-001**. Operational
acknowledgments must also have a structured representation where they produce
output. Interactive sessions and relayed program output follow the stated scope
boundary rather than pretending to be structured CLI results.

At verbosity levels 1–9, machine-readable stdout must contain only the selected
result representation. **cli-output-verbosity-001** defines silent level 0.
Progress messages, diagnostic prose, banners, and styling escapes must not
contaminate it. Supplementary diagnostics must use stderr.

#### Acceptance criteria

- At verbosity levels 1–9, parse successful structured results without stripping presentation text or
  styling; verify field types and record boundaries.
- At verbosity levels 1–9, capture operations that emit progress or diagnostics; stdout remains valid
  in the selected structured format and diagnostics appear on stderr.
- Verify documented coverage includes results and acknowledgments and identifies
  interactive or relayed-stream exceptions.

### Stable machine-readable errors

<span style="color: #D97706; font-weight: bold;">cli-output-errors-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-errors-001` | Stable machine-readable errors |

#### Definition

CLI failures must expose stable machine-readable error identifiers and a
documented nonzero process exit status. At verbosity level 0, the exit status
remains available while error output is suppressed under **cli-output-verbosity-001**. Identifiers must describe error classes
independently of human-readable wording. Numeric process statuses may group
multiple error classes, but their mapping must be documented.

When a structured format is selected, errors must use a documented structured
schema and output stream without corrupting successful result records. An error
must be distinguishable from a successful empty result. Usage-error diagnostics
and their stderr routing follow **cli-help-errors-005** in [help.md](help.md).

#### Acceptance criteria

- At verbosity levels 1–9, exercise representative failure classes; error identifiers and nonzero exit
  statuses follow the documented mapping.
- Change or localize human wording in a fixture; consumers can still identify
  the error class without parsing prose.
- Verify structured errors remain parseable on their documented stream and
  are distinct from empty success results.

### Relevant lookup diagnostics

<span style="color: #D97706; font-weight: bold;">cli-output-diagnostics-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-diagnostics-001` | Relevant lookup diagnostics |

#### Definition

When a command searches several sources for one target, a successfully searched
source with no match must not produce an unrelated warning during normal
single-target lookup. A source that could not be searched must produce a
diagnostic identifying the source and the search failure, subject to explicit
silent mode in **cli-output-verbosity-001**. It must not be
reported as a successfully searched source with no match.

Explicit diagnostic or inventory commands may report empty sources. This rule
does not suppress an overall target-not-found error when no source finds the
requested target.

#### Acceptance criteria

- Search two sources without the target and one containing it; the command finds the target without warnings about the empty results.
- Make one source unreadable; the diagnostic identifies that source and the search failure.
- Search accessible sources with no matching target; the command reports that the target was not found.

## Data fidelity

### Authoritative reported values

<span style="color: #D97706; font-weight: bold;">cli-output-facts-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-facts-001` | Authoritative reported values |

#### Definition

Reported facts must come from the system or interface that owns the fact.
The product must not present a guess from a resource name, image label, or other
indirect hint as an observed value. When using cached observations, it must
identify their source and freshness where those affect interpretation.
An unavailable authoritative value must follow **cli-output-facts-002**.

#### Acceptance criteria

- Provide an authoritative value that differs from an image or resource label;
  the reported fact follows the authoritative source.
- Make the source unavailable; output identifies missing or cached information
  without substituting an unlabeled guess.

### Explicit unknown values

<span style="color: #D97706; font-weight: bold;">cli-output-facts-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-facts-002` | Explicit unknown values |

#### Definition

When a fact cannot be established, output must represent it as unknown rather
than inventing a plausible value. Unknown must remain distinguishable from zero,
false, an empty string, and an empty collection.

JSON and YAML must use null or a documented tagged representation. JSON Lines
must preserve the same semantics within each record. Flat and human-readable
formats must document their unknown-value convention; machine-readable flat
formats must escape or otherwise distinguish a literal value matching the marker.
A blank cell alone must not conflate unknown with a known empty string.

#### Acceptance criteria

- Render unknown, zero, false, empty string, and empty collection fixtures;
  readers can distinguish them in every applicable selected format.
- Verify unavailable timestamps or runtime facts are not replaced by invented
  dates, versions, or other plausible values.

### Common and backend-specific fields

<span style="color: #D97706; font-weight: bold;">cli-output-fields-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-fields-001` | Common and backend-specific fields |

#### Definition

When multiple backends report equivalent results, common fields must retain
consistent names, types, and meanings. Backend-specific details must remain
identifiable by their backend and preserve native field names. They must not
collide with or silently redefine common fields. Human-readable status must
present shared information before the backend-specific view.

#### Acceptance criteria

- Compare equivalent backend results; common fields agree in schema and meaning.
- Supply a native field whose name matches a common field; the output preserves
  both without collision and identifies the native field owner.
- Inspect human-readable status; shared information precedes native details.

### Complete values behind compact displays

<span style="color: #D97706; font-weight: bold;">cli-output-values-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-values-001` | Complete values behind compact displays |

#### Definition

When human-readable output shortens a value, the product must document a way
to retrieve the complete value through a detail view or a full-value display
option. Output intended for scripts must preserve complete values under
**cli-output-data-001**. A shortened display must not replace the underlying
value returned to scripts.

#### Acceptance criteria

- Display a long path in a compact list; the documented detail view or full-value option returns the exact original path.
- Read the same result in a supported structured format; the complete value is present without abbreviation.
- Use two paths with the same basename; the full-value view distinguishes them.

## Interface discovery

### Structured command discovery

<span style="color: #D97706; font-weight: bold;">cli-output-discovery-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-discovery-001` | Structured command discovery |

#### Definition

The product must expose the public command tree as structured data, including
nested paths, arguments, flags, accepted values, defaults, and descriptions.
Agents must be able to discover the interface without parsing rendered help or
using a separately maintained command list.

Discovery must use the shared metadata required by **cli-help-framework-002** in
[help.md](help.md), exclude hidden implementation interfaces, and follow the
operational independence of help defined by **cli-help-complete-001** there.

#### Acceptance criteria

- Compare structured discovery with the public command tree at every depth;
  paths, arguments, flags, values, defaults, and descriptions agree.
- Parse discovery offline without credentials, configuration, or services;
  it performs no operational action and exposes no hidden interfaces.


## Color

These shared color rules apply to human-readable command results, diagnostics,
and help. Help-specific styling remains defined in [help.md](help.md). Relayed
program output is outside the CLI-owned styling contract.

### Color controls and automatic detection

<span style="color: #D97706; font-weight: bold;">cli-output-color-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-color-001` | Color controls and automatic detection |

#### Definition

The CLI must provide automatic, forced, and disabled color modes. Automatic
mode is the default. An explicit forced or disabled setting takes precedence;
otherwise, a nonempty `NO_COLOR` disables color. With no override, automatic
mode must use color only when the destination is a terminal with detected color
support. Redirection, unknown capability, and no-color terminals must use plain
text. Detection must evaluate stdout and stderr independently.

Product documentation must identify the controls and any additional environment
settings, including their precedence. Machine-readable results must contain no
styling escapes even when color is forced. Human-readable output may contain
color escapes in a redirected stream only when color is explicitly forced.

#### Acceptance criteria

- Redirect stdout while stderr remains a color-capable terminal, then reverse them; automatic color follows each stream independently.
- Exercise a color-capable terminal, a no-color terminal, and failed capability detection; only the first receives automatic color.
- Set NO_COLOR to a nonempty value; automatic output is plain. Explicit force enables color and explicit disable suppresses it.
- Force color while requesting a machine-readable result; the result contains no styling escapes.

### Information preserved without color

<span style="color: #D97706; font-weight: bold;">cli-output-color-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-color-002` | Information preserved without color |

#### Definition

Color must not add, remove, reorder, or truncate information in human-readable
results, diagnostics, or help. Words or symbols must convey every distinction
shown by color. For identical data and layout width, removing color escapes
from a colored result must produce exactly the plain result, including spacing
and line breaks. Coloring must not change column alignment or wrapping.

#### Acceptance criteria

- Render fixed data at the same width with color enabled and disabled; removing color escapes produces identical text.
- Compare statuses and errors without color; their words or symbols still distinguish each meaning.
- Compare colored and plain tables and wrapped text; columns and line breaks match.

## Verbosity

### Output detail levels

<span style="color: #D97706; font-weight: bold;">cli-output-verbosity-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-verbosity-001` | Output detail levels |

#### Definition

The CLI must accept an inherited `--verbosity <level>` flag with integer values
from 0 through 9. The default is 4. The levels are cumulative: each level above
0 retains the requested result and errors, then adds the detail listed below.

| Level | Name | Output |
| --- | --- | --- |
| 0 | Silent | No terminal output: no results, errors, help, prompts, or progress. Exit status still reports success or failure. |
| 1 | Minimal | Requested results and errors only. |
| 2 | Warnings | Level 1 plus warnings that affect interpretation of the result. |
| 3 | Brief | Level 2 plus essential operational notes; no routine progress. |
| 4 | Normal | Level 3 plus normal progress and completion messages. Default. |
| 5 | Informational | Level 4 plus operation stages and summaries. |
| 6 | Detailed | Level 5 plus individual steps and decisions. |
| 7 | Debug | Level 6 plus diagnostic context for troubleshooting. |
| 8 | Trace | Level 7 plus detailed execution flow. |
| 9 | Silly | All available diagnostic detail. |

The level must not change the requested operation, result values, or exit
status. For levels 1–9, structured results must remain unchanged; extra detail
must use stderr and follow the existing structured-error contract. Diagnostic
detail at every level must follow **cli-output-secrets-001**.

At level 0, both stdout and stderr must be empty, including output relayed from
child programs. Silence does not grant confirmation: an operation needing
interactive input must fail without a prompt unless the required input or
confirmation was supplied explicitly. An interactive-only command must reject
silent mode without starting the session. Normal CLI diagnostics must honor a
valid explicit verbosity setting even when another argument is invalid.

A missing, non-integer, or out-of-range value must fail validation before the
operation starts, with accepted values and their meanings as required by
[help.md](help.md). Legacy quiet or verbose aliases, when provided, must map to
a documented level. Conflicting alias and explicit level inputs follow **cli-command-validation-001**
in [command.md](command.md).

#### Acceptance criteria

- Omit the flag; output matches explicit level 4.
- Run successful and failing commands at every level; exit statuses and result values agree, and level 0 leaves both streams empty.
- At levels 1–9, compare structured stdout byte for byte; additional messages appear only on stderr.
- Exercise messages assigned to each detail level; each appears at its level and higher, never below it.
- Run a child that writes to both streams at level 0; both captured streams remain empty.
- Request help or trigger a usage error with an explicit valid level 0; output stays empty and the appropriate exit status remains.
- Request an interactive operation at level 0; it fails without prompting or starting an interactive session.
- Supply a missing, invalid, or conflicting verbosity value; validation fails before the operation starts.


## Secret presentation

### Secret values in output

<span style="color: #D97706; font-weight: bold;">cli-output-secrets-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-secrets-001` | Secret values in output |

#### Definition

When the product handles values marked as secret, normal displays, exports,
and diagnostic messages must mask those values in every supported output
format. A marker such as `<secret>` is acceptable. This requirement governs
output; it does not prohibit sensitive values in configuration files, flags,
standard input, or other supported inputs.

If the product offers a reveal option, disclosure must require an explicit
request for that operation. It must not persist into subsequent operations.
Verbosity alone must never reveal a secret, including at debug, trace, or silly
levels. Secret-input error messages also follow **cli-help-errors-004** in
[help.md](help.md). This requirement does not require a reveal feature.

#### Acceptance criteria

- Store a recognizable test secret; ordinary displays and exports in every supported format contain the marker, not the secret.
- Exercise verbosity levels 0–9; none discloses the test secret without an explicit reveal request.
- If reveal exists, reveal once, then repeat an ordinary display; the second operation masks the value.
- Provide a sensitive value through a supported input; masking policy does not reject that input merely because it is sensitive.


## Interactive terminal views

### Restore the terminal after an interactive view

<span style="color: #D97706; font-weight: bold;">cli-output-terminal-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-terminal-001` | Restore the terminal after an interactive view |

#### Definition

When the product provides a full-screen terminal view, it must restore the
cursor, keyboard behavior, and terminal display settings when the view exits
normally, receives Ctrl-C, or encounters an error it can handle.

This requirement does not require a full-screen view. It applies only when one
exists. Forced termination that prevents cleanup code from running is outside
this cleanup guarantee.

#### Acceptance criteria

- Record terminal settings, open the view, and exit with its quit command; settings are restored and the cursor and typing work normally.
- Repeat with Ctrl-C and a simulated handled error; terminal settings are restored in both cases.

### Ordinary output when a live view is redirected

<span style="color: #D97706; font-weight: bold;">cli-output-terminal-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-output-terminal-002` | Ordinary output when a live view is redirected |

#### Definition

When a command provides both a live terminal view and ordinary result output,
redirecting its output must select the ordinary output. The command must not
open a full-screen interface, wait for keyboard commands, or include cursor-control
sequences in the result. The selected output format must remain unchanged.

For a repeating monitor, a redirected invocation must produce one complete
reading and exit by default. An explicit reading count may request more. Multiple
readings must follow the selected format's documented representation; a single
JSON document format must remain one valid document, while JSON Lines may use
one document per reading. Invalid format/count combinations must be rejected
before the operation starts.

This requirement applies only to existing live views; it does not require one.
Explicit silent mode follows **cli-output-verbosity-001** and suppresses output
without changing the selected reading count.

#### Acceptance criteria

- Redirect a live-view command with keyboard input unavailable; it finishes after one reading without waiting for keyboard commands.
- Inspect the captured result; the requested format is valid and contains no screen-control sequences.
- Explicitly request three readings; the result contains exactly three in the selected format’s documented representation.
- Repeat at verbosity 0; the command completes with no output.
