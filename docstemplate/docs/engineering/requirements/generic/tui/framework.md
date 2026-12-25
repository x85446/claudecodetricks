# Terminal UI framework requirements

## Framework selection

### Go terminal interfaces

<span style="color: #D97706; font-weight: bold;">tui-framework-go-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `tui-framework-go-001` | Go terminal interfaces use tuiframework by default |

#### Definition

A Go terminal user interface uses [tuiframework](https://github.com/tmctec/tuiframework) by default. Its Go module path is `github.com/tmctec/tuiframework`. The framework provides application navigation, keyboard dispatch, themes and overlays on Bubble Tea and Lip Gloss.

#### Depends

- language-implementation-001-go

#### Acceptance criteria

- Inspect the Go TUI module and its application code. The module declares `github.com/tmctec/tuiframework` and the application uses its packages for the terminal interface. A direct dependency on Bubble Tea alone does not satisfy this requirement.
- If the product selects another Go TUI framework, its product requirements record the override under the same requirement ID.

### Rust terminal interfaces

<span style="color: #D97706; font-weight: bold;">tui-framework-rust-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `tui-framework-rust-001` | Rust terminal interfaces use Ratatui |

#### Definition

A terminal user interface written in Rust must use [Ratatui](https://ratatui.rs/) to render its views. This applies to interactive terminal builders and other Rust TUI components.

#### Depends

- language-implementation-001-rust

#### Acceptance criteria

- Inspect the Rust TUI crate's manifest and rendering code. The crate declares Ratatui directly or inherits it from the Cargo workspace, and renders its terminal views with Ratatui.
