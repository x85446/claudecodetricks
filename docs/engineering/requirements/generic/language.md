# Implementation language requirements

Language selection activates the applicable framework and tooling requirements.

## Product languages

### Implementation languages

<span style="color: #D97706; font-weight: bold;">language-implementation-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `language-implementation-001-go` | Go | Yes |
| `language-implementation-001-rust` | Rust | No |
| `language-implementation-001-python` | Python | No |
| `language-implementation-001-javascript` | JavaScript | No |
| `language-implementation-001-typescript` | TypeScript | No |
| `language-implementation-001-java` | Java | No |
| `language-implementation-001-kotlin` | Kotlin | No |
| `language-implementation-001-scala` | Scala | No |
| `language-implementation-001-c` | C | No |
| `language-implementation-001-cpp` | C++ | No |
| `language-implementation-001-csharp` | C# | No |
| `language-implementation-001-fsharp` | F# | No |
| `language-implementation-001-vbnet` | Visual Basic .NET | No |
| `language-implementation-001-swift` | Swift | No |
| `language-implementation-001-objc` | Objective-C | No |
| `language-implementation-001-ruby` | Ruby | No |
| `language-implementation-001-php` | PHP | No |
| `language-implementation-001-dart` | Dart | No |
| `language-implementation-001-elixir` | Elixir | No |
| `language-implementation-001-r` | R | No |
| `language-implementation-001-julia` | Julia | No |
| `language-implementation-001-lua` | Lua | No |
| `language-implementation-001-perl` | Perl | No |
| `language-implementation-001-bash` | Bash | No |
| `language-implementation-001-powershell` | PowerShell | No |

Selection: multiple choices; minimum 1, maximum 25.

#### Definition

The selected languages must identify the languages used to implement the product.
Go is the default when no selection is recorded. Multiple languages may be
selected for a product with multiple components. Product documentation must name
which components use each selected language. Build-only utilities and third-party
code do not add implementation languages.

A language-specific requirement applies only to components written in that
language. Selecting Go for one component does not require another language's
component to use Go libraries. An unlisted language requires a product override
that extends this selection and defines its applicable tooling.

#### Acceptance criteria

- Resolve no explicit language choice; Go is selected.
- Compare selected languages with the product's implementation and component map; they agree.
- Select Python without Go; Go-specific framework requirements are inactive.
- Select Go and TypeScript; each component follows its own language requirements.

#### Selection

```yaml
type: multiple
minimum: 1
maximum: 25
default:
- go
choices:
  go:
    label: Go
  rust:
    label: Rust
  python:
    label: Python
  javascript:
    label: JavaScript
  typescript:
    label: TypeScript
  java:
    label: Java
  kotlin:
    label: Kotlin
  scala:
    label: Scala
  c:
    label: C
  cpp:
    label: C++
  csharp:
    label: C#
  fsharp:
    label: F#
  vbnet:
    label: Visual Basic .NET
  swift:
    label: Swift
  objc:
    label: Objective-C
  ruby:
    label: Ruby
  php:
    label: PHP
  dart:
    label: Dart
  elixir:
    label: Elixir
  r:
    label: R
  julia:
    label: Julia
  lua:
    label: Lua
  perl:
    label: Perl
  bash:
    label: Bash
  powershell:
    label: PowerShell
```
