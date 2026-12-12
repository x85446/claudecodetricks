# CLI requirements

The CLI presents a consistent command language across supported implementations.
These requirements cover command grammar, independent selectors, operation scope,
and access to implementation-specific functionality. They apply to products
with a command-line interface; references to multiple backends apply when the
product integrates multiple implementations of an operation.

`<program>` denotes the executable. A backend is an implementation or external
tool that performs an operation. A selector identifies a target property or the
backend that handles it. Examples use fictional commands and resource types;
their syntax illustrates the contract without requiring those features.

## Command framework

### Command and flag framework

<span style="color: #D97706; font-weight: bold;">cli-command-framework-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-framework-001` | Command and flag framework |

#### Definition

When the CLI component uses Go, it must use [Cobra](https://github.com/spf13/cobra)
for command structure, help, usage, and shell completion, with pflag for flag
parsing. Configuration handling follows **configuration-framework-go-001** in
[configuration.md](../configuration.md).

#### Depends

- language-implementation-001-go

#### Acceptance criteria

- For a Go CLI, inspect command construction and flag parsing; Cobra owns commands and pflag parses flags.
- Select a language other than Go without Go; this framework requirement is inactive.

## Command grammar

### Consistent commands across backends

<span style="color: #D97706; font-weight: bold;">cli-command-grammar-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-grammar-001` | Consistent commands across backends |

#### Definition

The CLI must use the same command names, argument order, and shared flag meanings
for equivalent operations across supported backends. Users must not need to learn
a different public command grammar merely because another backend handles the
operation. Backend differences must remain explicit when they affect behavior.

#### Examples

With flag selectors, `<program> resource create demo --backend alpha` and
`<program> resource create demo --backend beta` differ only in implementation.
With subcommand selectors, the corresponding paths use `backend alpha` and
`backend beta` before the common operation path.


#### Acceptance criteria

- Compare equivalent operations across available backends; command names,
  argument order, and shared flags agree.
- Verify that documented backend differences appear explicitly rather than
  changing the meaning of shared flags silently.

### Independent selection dimensions

<span style="color: #D97706; font-weight: bold;">cli-command-grammar-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-grammar-002` | Independent selection dimensions |

#### Definition

The CLI must represent independent target properties and implementation choices
as separate dimensions. Selecting one dimension must not redefine another.
When dispatch depends on several dimensions, the CLI must consider their
combination and reject unsupported combinations without substituting another
target type or backend. Incompatible operation options follow
**cli-command-validation-001**. Diagnostic content follows **cli-help-errors-003** in
[help.md](help.md).


#### Examples

In `<program> create demo --type service --backend alpha`, resource type and
backend identify different properties. An unsupported combination must not cause
the CLI to silently reinterpret `service` as another resource type.

#### Acceptance criteria

- Vary each independent selector while holding the others constant; their
  meanings remain stable.
- Submit an unsupported combination; the diagnostic names the conflicting
  values, and dispatch does not substitute another target type or backend.

### Selector representation

<span style="color: #D97706; font-weight: bold;">cli-command-grammar-003</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-command-grammar-003-flags` | Flag selectors | Yes |
| `cli-command-grammar-003-subcommands` | Subcommand selectors | No |

Selection: one choice.

#### Definition

The selected representation must apply consistently to independent target
dimensions and backend selection within one executable. With `flags`, selectors
must use flags. With `subcommands`, selector values must use documented positions
in the command hierarchy while retaining equivalent operation names and meanings.

Subject-oriented command groups remain available under either choice. Selector
representation and operation ordering in **cli-command-grammar-004** are independent:
selecting subcommands must not silently change the ordering policy.

#### Examples

For the fictional operation `create resource`, the four grammar combinations are:

| Selectors | Ordering | Example |
| --- | --- | --- |
| flags | resource | `<program> resource create demo --backend alpha` |
| flags | action | `<program> create resource demo --backend alpha` |
| subcommands | resource | `<program> backend alpha resource create demo` |
| subcommands | action | `<program> backend alpha create resource demo` |

Here `alpha` is a literal subcommand, while `demo` is a positional target value.
The selector prefix does not count as the operation's resource/action ordering.

#### Acceptance criteria

- With no explicit choice, verify selectors use flags.
- For the selected representation, compare equivalent operations across backends;
  selector placement is consistent and independent dimensions retain their meanings.
- Verify all four combinations of selector and ordering choices have an
  unambiguous documented syntax; implementing a product requires its selected
  combination, not every alternative.

#### Selection

```yaml
type: single
default: flags
choices:
  flags:
    label: Flag selectors
  subcommands:
    label: Subcommand selectors
```

### Command ordering

<span style="color: #D97706; font-weight: bold;">cli-command-grammar-004</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-command-grammar-004-resource` | Resource-first ordering | Yes |
| `cli-command-grammar-004-action` | Action-first ordering | No |

Selection: one choice.

#### Definition

The CLI must use the selected ordering consistently for operation paths.
With `resource`, subject and resource groups must precede the action, with the
action at the operational leaf. With `action`, the action must precede subject
and resource groups. Selector subcommands, when selected by **cli-command-grammar-003**,
may precede either form in a consistent documented position.

Positional target values must follow the resolved command path. Resource-first
ordering is the default. Neither choice fixes a maximum nesting depth.

#### Acceptance criteria

- With no explicit choice, verify subject groups precede the leaf action.
- Inspect public operation paths; the selected ordering is consistent, including
  when selectors use subcommands.
- Verify help examples and completion reflect the selected grammar.

#### Selection

```yaml
type: single
default: resource
choices:
  resource:
    label: Resource-first ordering
  action:
    label: Action-first ordering
```

### Meaningful command hierarchy

<span style="color: #D97706; font-weight: bold;">cli-command-nesting-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-nesting-001` | Meaningful command hierarchy |

#### Definition

Every command level must narrow a subject, select an implementation dimension,
or identify an operation. The CLI must support the depth required by its public
command tree without imposing an arbitrary fixed maximum. Redundant grouping
levels that add no distinction must not be required.

Help and incomplete-group behavior follow **cli-help-complete-001** in
[help.md](help.md). Nested-command errors follow **cli-help-errors-003** there.
Discovery at each level follows **cli-completion-source-002** in
[completion.md](completion.md).

#### Examples

`<program> organization project member add alice` uses subject groups followed
by a leaf action. `alice` is the positional value, not another command level.

#### Acceptance criteria

- Review each public command level; it has a distinct role in the hierarchy.
- Exercise the deepest declared command path and its intermediate groups;
  dispatch, help, and completion handle every level.

### Positional arguments after command resolution

<span style="color: #D97706; font-weight: bold;">cli-command-nesting-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-nesting-002` | Positional arguments after command resolution |

#### Definition

Positional values must follow the complete command path. A command group must
not require a positional value between subcommand names. After reaching the
operational leaf, the parser must validate values against that command's argument
contract rather than searching for another command inside those values.
Ambiguous names must have documented disambiguation, including delimiter behavior
where supported.

#### Acceptance criteria

- Verify declared positional values follow all command-path tokens.
- Use argument values that match command names; the resolved leaf retains them
  as arguments rather than dispatching elsewhere.
- Verify malformed intermediate paths receive the nested-command guidance
  required by cli-help-errors-003.

### Flag scope and inheritance

<span style="color: #D97706; font-weight: bold;">cli-command-nesting-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-nesting-003` | Flag scope and inheritance |

#### Definition

Persistent flags declared on a command group must apply to its descendants.
Local flags must apply only to the command that declares them. Shared flag names
must retain their meaning along a command path; a descendant must not silently
shadow an inherited flag with different semantics.

Help and completion must distinguish local and inherited flags using the same
command metadata. The parser must reject flags outside their declared scope.

#### Acceptance criteria

- At multiple nesting levels, verify persistent ancestor flags remain available
  and local ancestor flags do not leak into descendants.
- Inspect flag names along each path for conflicting meanings.
- Compare parser acceptance with help and completion; all three agree on scope.

## Operation scope

### Explicit operation targets

<span style="color: #D97706; font-weight: bold;">cli-command-scope-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-scope-001` | Explicit operation targets |

#### Definition

The CLI must constrain an operation to its explicitly selected targets and
scope. When local and remote targets coexist, the interface must provide a way
to select local-only scope and to identify a specific remote target. Discovery
must not implicitly widen the set of resources changed by an operation.

#### Examples

An operation directed at a named remote affects that remote's selected resource.
Discovering another reachable remote does not add it to the operation. A
local-only operation excludes remote resources even when discovery lists them.

#### Acceptance criteria

- With multiple available targets, execute an operation against one explicit
  target and verify that unrelated targets remain untouched.
- When remote access exists, verify that local-only selection excludes remotes
  and an explicitly selected remote resolves unambiguously.
- Verify that discovery results do not expand an operation's mutation scope.

## Backend-specific functionality

### Access to native backend operations

<span style="color: #D97706; font-weight: bold;">cli-command-backends-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-backends-001` | Access to native backend operations |

#### Definition

The CLI must distinguish common operations from functionality specific to a
backend. When a requested feature falls outside the common interface, guidance
must identify the native tool or interface that owns it. The CLI must preserve
users' ability to inspect and manage underlying resources through that native
interface, without implying that the common command supports equivalent behavior.

#### Acceptance criteria

- Inspect guidance for functionality outside the common interface; it identifies
  the responsible native tool or interface and the relevant limitation.
- Verify that resources managed through the CLI remain accessible through the
  backend's native interface.
- Verify that common-operation documentation does not claim unsupported
  backend-specific behavior.

## Executing other programs

### Arguments passed to another program

<span style="color: #D97706; font-weight: bold;">cli-command-execution-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-execution-001` | Arguments passed to another program |

#### Definition

When a command executes another program, the first standalone `--` must end
the CLI's own option parsing. Every argument after it must reach the other
program unchanged and in the same order. CLI controls such as `--color`, `--format`, and `--verbosity` after that separator must not alter the parent CLI's behavior.

#### Acceptance criteria

- Pass flag-like values, empty arguments, spaces, and a second -- to an argument-recording program; received argument values and order match.
- Pass --color and --format after the separator; the child receives them and the parent settings do not change.

### Preserved program exit status

<span style="color: #D97706; font-weight: bold;">cli-command-execution-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-execution-002` | Preserved program exit status |

#### Definition

When a command relays the result of another program, it must return that
program's normal exit status unchanged. A failure to start the program must be
reported as a launch failure with a nonzero status, rather than attributed to a
program that did not run.

#### Acceptance criteria

- Run programs that exit with 0, 1, and 42; the CLI returns the same status for each.
- Attempt to launch a missing executable; the CLI reports a launch failure and returns a nonzero status.

## Operation previews

### Provide dry-run previews

<span style="color: #D97706; font-weight: bold;">cli-command-preview-enabled-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `cli-command-preview-enabled-001-enabled` | Require dry-run support (true) | Yes |
| `cli-command-preview-enabled-001-disabled` | Do not require dry-run support (false) | No |

Selection: one choice.

#### Definition

The selected policy determines whether the CLI must provide `--dry-run` for
commands that change product-managed resources, settings, or data. `enabled`
means this obligation is true and is the default. `disabled` removes the
obligation to offer previews; any preview the product does offer must still
follow **cli-command-preview-behavior-001**.

Commands that only read information do not need a preview. Commands that relay
arbitrary user programs or open interactive sessions are outside this obligation;
the CLI must not claim to predict an arbitrary program's changes.

#### Acceptance criteria

- Resolve no explicit choice; dry-run support is required for product-managed changes.
- Inventory commands that change product-managed state; each accepts --dry-run under the enabled policy.
- Under the disabled policy, verify any offered preview still meets the preview behavior requirement.

#### Selection

```yaml
type: single
default: enabled
choices:
  enabled:
    label: Require dry-run support (true)
  disabled:
    label: Do not require dry-run support (false)
```

### Preview without performing changes

<span style="color: #D97706; font-weight: bold;">cli-command-preview-behavior-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-preview-behavior-001` | Preview without performing changes |

#### Definition

When a command accepts `--dry-run`, it must identify its output as a preview
and describe the changes it would make without applying them. It must not run
action scripts or change the resources, settings, or data being previewed.
Validation errors must be reported before any requested change occurs. Preview
support does not authorize execution after the preview.

#### Acceptance criteria

- Preview deletion of a test file with a deletion-triggered script; the file remains unchanged and the script does not run.
- Compare a preview with the subsequent operation on identical test inputs; the described changes match.
- Preview an invalid operation; it reports the problem and leaves the target unchanged.


## Input validation

### Reject incompatible operation options

<span style="color: #D97706; font-weight: bold;">cli-command-validation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `cli-command-validation-001` | Reject incompatible operation options |

#### Definition

When options request incompatible actions, the CLI must reject the combination
before making changes. Swapping the argument order must not cause one action
to silently win. The diagnostic must identify the conflicting options and the
valid alternatives under **cli-help-errors-003** in [help.md](help.md).

This rule applies to mutually exclusive operation choices. It does not replace
a documented precedence rule for several sources supplying the same setting.

#### Acceptance criteria

- Supply incompatible action options in both orders; both fail, identify the conflict, and leave the target unchanged.
- Supply each valid action alone; it performs its documented operation.
