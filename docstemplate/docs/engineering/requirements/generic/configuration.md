# Configuration requirements

These requirements define editable product settings and their storage.
Configuration locations follow [paths.md](paths.md), including product overrides.

## Configuration files

### Editable text configuration

<span style="color: #D97706; font-weight: bold;">configuration-file-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `configuration-file-001` | Editable text configuration |

#### Definition

The product must store persistent user configuration in a text-based file that
users can read and edit with a text editor. Product documentation must identify
the filename, text format, and supported settings. The file must reside in the
configuration directory defined by the effective [path requirements](paths.md).
The executable's installation directory must not determine its location.

#### Acceptance criteria

- Locate the configuration file on each selected platform; it uses the effective configuration directory.
- Edit a supported setting in a text editor and reload the product; the setting takes effect.
- Install the executable in a different location; the configuration location remains the same.

## Language frameworks

### Go configuration framework

<span style="color: #D97706; font-weight: bold;">configuration-framework-go-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `configuration-framework-go-001` | Go configuration framework |

#### Definition

When a product component uses Go, it must use [Viper](https://github.com/spf13/viper)
to load and resolve application configuration. For a Go CLI, Viper must integrate
with the Cobra and pflag definitions required by **cli-command-framework-001** in
[cli/command.md](cli/command.md). Product-specific configuration precedence belongs
in product requirements; this requirement does not prescribe that order.

#### Depends

- language-implementation-001-go

#### Acceptance criteria

- For a Go component, inspect configuration loading and verify Viper loads a text-file setting.
- For a Go CLI, verify configuration bindings use the declared Cobra/pflag flags.
- Deselect Go; this framework requirement is inactive.

## Configuration values and edits

### Explicit false, zero, and empty values

<span style="color: #D97706; font-weight: bold;">configuration-values-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `configuration-values-001` | Explicit false, zero, and empty values |

#### Definition

A supported setting explicitly assigned `false`, zero, or an allowed empty
value must not be treated as missing. When that setting wins under the product's
configuration rules, the product must use the supplied value. Removing a setting
must apply the product's documented fallback instead.

#### Acceptance criteria

- Supply false, zero, and an allowed empty value through the winning configuration source; each supplied value takes effect.
- Remove each setting; its documented fallback applies instead.

### Locate errors in text configuration

<span style="color: #D97706; font-weight: bold;">configuration-errors-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `configuration-errors-001` | Locate errors in text configuration |

#### Definition

When a text configuration or definition file has an error, the product must
identify the file and explain the problem. Syntax errors must include the line
and column. Invalid setting values must identify the setting. When values come
from several files, the diagnostic must identify the originating file or setting.
The requested operation must not apply a partly valid configuration.

#### Acceptance criteria

- Place a syntax error at a known line and column; the diagnostic reports that location.
- Supply a value of the wrong type; the diagnostic names the file, setting, and problem.
- Attempt the requested operation with either error; no requested changes occur.

### Preserve unrelated file contents

<span style="color: #D97706; font-weight: bold;">configuration-editing-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `configuration-editing-001` | Preserve unrelated file contents |

#### Definition

This requirement applies only when the product provides an in-place text
configuration or definition editor. It does not require the product to provide
an editor.

Changing one setting must preserve unrelated settings, comments, blank lines,
and sections owned by other tools. The proposed edit must be validated before
saving. An invalid edit or failed save must leave the original file intact,
not a partly written replacement.

#### Acceptance criteria

- For a product with an editor, change one setting in a file containing comments and unrelated sections; only the requested assignment changes.
- Attempt an invalid edit and force a save failure; each leaves the original file intact.
- For a product without an editor, this requirement adds no editor feature.
