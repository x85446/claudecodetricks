# Tab completion requirements

Tab completion helps users discover commands, flags, and valid argument values
without executing an operation. These requirements apply to any product adopting
this document. `<program>` denotes the executable name.

## Applicability

These requirements apply to the capability named by this document on the
product's declared target platforms. A platform-specific requirement applies when that platform is a declared
target; it does not require adding that platform. Within an applicable platform,
explicit baseline capabilities are required even if they are not implemented.
Other conditional requirements apply when their stated trigger is present. Product documentation must
identify the applicable platforms and supported interfaces.

## Shell support and setup

### Linux completion shells

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-linux-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-completion-shells-linux-001-bash` | Bash | Yes |
| `cli-completion-shells-linux-001-zsh` | Zsh | Yes |
| `cli-completion-shells-linux-001-fish` | Fish | Yes |

Selection: multiple choices; minimum 1, maximum 3.

#### Definition

When Linux is a declared target, the CLI must provide completion scripts for
every selected shell. Documentation must identify supported shell versions,
prerequisites, activation, persistent installation, and removal instructions.
Shell support must not install shells or add operating systems implicitly.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- With no explicit choice, verify support for every default shell.
- For each selected shell and documented supported version, generate and load
  completion scripts and follow activation and removal instructions.
- Verify that unsupported choices and selections below the minimum fail validation.

#### Selection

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

### macOS completion shells

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-macos-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-completion-shells-macos-001-zsh` | Zsh | Yes |
| `cli-completion-shells-macos-001-bash` | Bash | Yes |
| `cli-completion-shells-macos-001-fish` | Fish | No |

Selection: multiple choices; minimum 1, maximum 3.

#### Definition

When macOS is a declared target, the CLI must provide completion scripts for
every selected shell. Documentation must identify supported shell versions,
prerequisites, activation, persistent installation, and removal instructions.
Shell support must not install shells or add operating systems implicitly.

#### Depends

- distribution-platform-001-macos

#### Acceptance criteria

- With no explicit choice, verify support for every default shell.
- For each selected shell and documented supported version, generate and load
  completion scripts and follow activation and removal instructions.
- Verify that unsupported choices and selections below the minimum fail validation.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- zsh
- bash
choices:
  zsh:
    label: Zsh
  bash:
    label: Bash
  fish:
    label: Fish
```

### Windows completion shells

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-windows-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-completion-shells-windows-001-powershell` | PowerShell | Yes |

Selection: multiple choices; minimum 1, maximum 1.

#### Definition

When Windows is a declared target, the CLI must provide completion scripts for
every selected shell. Documentation must identify supported shell versions,
prerequisites, activation, persistent installation, and removal instructions.
Shell support must not install shells or add operating systems implicitly.

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- With no explicit choice, verify support for every default shell.
- For each selected shell and documented supported version, generate and load
  completion scripts and follow activation and removal instructions.
- Verify that unsupported choices and selections below the minimum fail validation.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- powershell
choices:
  powershell:
    label: PowerShell
```

### Explicit script generation

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-shells-002` | Explicit script generation |

#### Definition

Users must be able to generate a script for one selected
shell to standard output without modifying shell startup files or installing
anything. An unsupported shell must produce an actionable error on standard
error and a nonzero exit status.

#### Acceptance criteria

- Generate one shell's script to stdout; startup files and installations remain untouched. An unsupported shell fails on stderr with actionable guidance.

### Dependency-free generation and quiet loading

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-shells-003` | Dependency-free generation and quiet loading |

#### Definition

Completion generation must work without product
configuration, credentials, network access, or background services. Generated
scripts must load without performing product operations or emitting startup
output.

#### Acceptance criteria

- Generate offline without product configuration, credentials, or services; scripts load without startup output or product operations.

### Platform-specific setup instructions

<span style="color: #D97706; font-weight: bold;">cli-completion-shells-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-shells-004` | Platform-specific setup instructions |

#### Definition

When the target is Windows, setup instructions must
use PowerShell syntax and identify the profile and completion registration
mechanism. When the target is macOS or Linux, instructions must identify each
shell's startup or completion-loading mechanism and user-owned installation
location. When a shell needs an additional completion framework, instructions
must identify that prerequisite and explain how to activate it. When shell
versions need different scripts or setup, documentation must distinguish them.

#### Acceptance criteria

- Follow setup instructions for each target and supported shell version; syntax, profile or loading mechanism, user location, and framework prerequisites are correct.

## Source and command discovery

### Shared completion metadata

<span style="color: #D97706; font-weight: bold;">cli-completion-source-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-source-001` | Shared completion metadata |

#### Definition

Completion must use the command and flag metadata that
supplies CLI help, as defined by **cli-help-framework-002** in [help.md](help.md).
Completion candidates, accepted values, aliases, and descriptions must agree
with validation and help.

#### Acceptance criteria

- Compare candidates and descriptions with validation and help metadata; values and aliases agree.

### Public command discovery

<span style="color: #D97706; font-weight: bold;">cli-completion-source-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-source-002` | Public command discovery |

#### Definition

Completion must discover public commands and, where
supported, nested subcommands at the applicable position. It must exclude hidden implementation
commands and flags and must not suggest deprecated entries as preferred choices.

At every public command-group depth, completion must offer the valid immediate
subcommands for the already matched path. At an operational leaf it must follow
that leaf's argument contract. It must not suggest unrelated branches or depend
on a fixed maximum nesting depth.


#### Acceptance criteria

- Complete root and applicable nested commands; public entries appear in context, hidden entries are absent, and deprecated entries are not preferred.
- Complete every intermediate group and the deepest leaf; candidates match the
  immediate children or leaf arguments, without unrelated branch names.

### Candidate matching, ordering, and descriptions

<span style="color: #D97706; font-weight: bold;">cli-completion-source-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-source-003` | Candidate matching, ordering, and descriptions |

#### Definition

Candidates must match the current token prefix, contain
no duplicates, and use deterministic ordering for identical inputs. Shells that
support candidate descriptions must receive concise descriptions separately from
the text inserted into the command line.

#### Acceptance criteria

- Repeat completion for identical input and several prefixes; candidates match the prefix, have no duplicates, and retain ordering, with descriptions separate from insertion text.

## Flags and arguments

### Context-aware flag suggestions

<span style="color: #D97706; font-weight: bold;">cli-completion-input-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-001` | Context-aware flag suggestions |

#### Definition

Flag completion must include applicable local and
inherited flags and respect the selected command. It must exclude flags that
conflict with supplied options and flags already supplied when repetition is
invalid.

Scope must follow **cli-command-nesting-003** in [command.md](command.md): persistent ancestor
flags are available to descendants, while local ancestor flags are excluded.


#### Acceptance criteria

- Complete flags after selecting commands and supplying conflicting or nonrepeatable options; only applicable local and inherited flags appear.
- At the deepest public leaf, compare candidate flags with parser acceptance;
  persistent ancestor flags appear and local ancestor flags do not.

### Value-taking flags and accepted syntax

<span style="color: #D97706; font-weight: bold;">cli-completion-input-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-002` | Value-taking flags and accepted syntax |

#### Definition

Completion must distinguish flags that require values
from boolean flags. For each value syntax accepted by the parser, completion must complete values
and preserve the user's selected form. Supporting one syntax must not require
adding another syntax to the parser.

#### Acceptance criteria

- Complete boolean and value-taking flags using every parser-supported value form; inserted values preserve the selected form.

### Finite-choice value completion

<span style="color: #D97706; font-weight: bold;">cli-completion-input-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-003` | Finite-choice value completion |

#### Definition

Finite-choice flags and positional arguments must
complete every valid keyword matching the prefix. Where the shell supports
descriptions, completion must provide each keyword's meaning.

#### Examples

For **cli-completion-input-003**, consider a fictional flag `--format` that accepts
`text` and `json`. Given `<program> --format j` followed by Tab, completion offers
`json`. If the parser also accepts `<program> --format=`, completion offers both values
while preserving the equals-sign form. The flag and values illustrate behavior; adopting products
supply their own interface definitions.

#### Acceptance criteria

- Complete finite-choice flags and positional arguments with empty and partial prefixes; every matching valid keyword appears, with meanings when supported.

### Positional arguments and delimiters

<span style="color: #D97706; font-weight: bold;">cli-completion-input-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-004` | Positional arguments and delimiters |

#### Definition

Positional completion must respect argument position,
cardinality, and values already supplied. When the parser supports a `--` delimiter, completion must treat subsequent
tokens as positional arguments and must not suggest CLI flags.

Completion must distinguish the command path from positional values according
to **cli-command-nesting-002** in [command.md](command.md), including values that match command names.


#### Acceptance criteria

- Complete each positional argument, including repeated arguments and tokens after a supported -- delimiter; candidates respect cardinality and no CLI flags appear after the delimiter.

### File and directory completion

<span style="color: #D97706; font-weight: bold;">cli-completion-input-005</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-005` | File and directory completion |

#### Definition

Where arguments accept files or directories, they must use context-appropriate
path completion. Arguments that do not accept paths must suppress unrelated
filesystem suggestions. Directory candidates must allow continued traversal.

#### Acceptance criteria

- Complete file, directory, and nonpath arguments; path suggestions match context, directories allow traversal, and unrelated filesystem candidates are suppressed.

### Literal insertion and shell escaping

<span style="color: #D97706; font-weight: bold;">cli-completion-input-006</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-input-006` | Literal insertion and shell escaping |

#### Definition

Inserted candidates must preserve literal values across
shell quoting and escaping. Spaces, Unicode, quotes, backslashes, and shell
metacharacters must not alter the value or execute shell code. Completion must
apply trailing spaces according to whether the token is complete.

#### Acceptance criteria

- Insert candidates containing spaces, Unicode, quotes, backslashes, and metacharacters; literal values survive quoting, no text executes, and trailing spaces match token completeness.

## Dynamic values and safety

### Completion without operational side effects

<span style="color: #D97706; font-weight: bold;">cli-completion-runtime-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-runtime-001` | Completion without operational side effects |

#### Definition

Completion must not create, modify, or delete product
resources, start background services, prompt for input, or request authentication.
Candidate lookup must not evaluate candidate text as executable shell code.

#### Acceptance criteria

- Request completion and inspect effects; resources and services are untouched, no input or authentication prompt appears, and candidate text is never executed.

### Bounded dynamic lookup

<span style="color: #D97706; font-weight: bold;">cli-completion-runtime-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-runtime-002` | Bounded dynamic lookup |

#### Definition

Where dynamic completion exists, it must prefer
available local metadata or cached values. It must not require adding a cache or
an external lookup. Any external lookup must have a documented finite timeout. An
unavailable dependency, expired credential, or timeout must return available
local candidates or no candidates without blocking an interactive prompt.

#### Acceptance criteria

- When dynamic lookup exists, exercise unavailable services, expired credentials, and timeouts; completion returns available local candidates or none within its documented bound.

### Clean responses and secret protection

<span style="color: #D97706; font-weight: bold;">cli-completion-runtime-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-runtime-003` | Clean responses and secret protection |

#### Definition

Completion must keep its machine-readable response
separate from diagnostics and must emit no ANSI styling escapes in that response.
Normal completion must not clutter the terminal with logs. Completion must not
expose secret values in candidates, descriptions, or diagnostics.

#### Acceptance criteria

- Inspect protocol responses and terminal output; diagnostics do not contaminate candidates, normal logs do not clutter the terminal, and no styling escapes or secrets appear.

### Cache and service failure handling

<span style="color: #D97706; font-weight: bold;">cli-completion-runtime-004</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-completion-runtime-004` | Cache and service failure handling |

#### Definition

When candidate lookup uses cached data, completion
must tolerate a missing or stale cache and must not require a refresh to return
control. When lookup uses an external service, the documented timeout must bound
the total lookup, including retries. When the service is unavailable, completion
must return available local candidates or no candidates.

#### Acceptance criteria

- When caching or external lookup exists, exercise missing and stale caches and service failures; lookup returns without a required refresh and retries stay within the total timeout.
