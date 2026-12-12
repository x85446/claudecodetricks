# Application paths requirements

Application paths place generated files in predictable locations for each target
operating system. These requirements cover configuration, durable data, state,
logs, caches, plugins, temporary files, runtime endpoints, and installation paths.
They exclude documents and project files that users explicitly choose to create.

`<app>` denotes the product's stable directory name. `<bundle-id>` denotes its
macOS application identifier. Product documentation must define these names.
Paths in the tables denote application directories, not individual filenames.

## Scope and classification

### Apply requirements to declared targets

<span style="color: #D97706; font-weight: bold;">paths-scope-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-scope-001` | Apply requirements to declared targets |

#### Definition

Each platform requirement must apply when that operating
system is a declared product target. It must not require adding an operating
system, service, package, or capability to the product.

#### Acceptance criteria

- Compare declared targets with applicable path requirements; undeclared platforms introduce no build, service, or capability obligation.

### Classify files by purpose

<span style="color: #D97706; font-weight: bold;">paths-scope-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-scope-002` | Classify files by purpose |

#### Definition

The product must classify each application-created file by
purpose before choosing its location:

| Purpose | Contents |
| --- | --- |
| Configuration | User-selected settings and preferences. |
| Durable data | Persistent application data that users expect to retain. |
| State | History, checkpoints, and other persistent operational state. |
| Logs | Diagnostic and operational records. |
| Cache | Reconstructible content that the system may delete. |
| Plugins | Installed application extensions. |
| Temporary files | Short-lived working files. |
| Runtime endpoints | Process identifiers, sockets, and local communication endpoints. |

#### Acceptance criteria

- Inventory application-created files; each has a purpose classification that matches the definition table.

### Explicit product exceptions

<span style="color: #D97706; font-weight: bold;">paths-scope-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-scope-003` | Explicit product exceptions |

#### Definition

Product requirements must identify any exception by the
generic requirement ID it overrides and specify the affected platform and file
categories. All unaffected requirements must continue to apply.

#### Acceptance criteria

- Inspect product exceptions; each names the overridden generic ID, platform, and categories, while unaffected requirements remain applicable.

## Linux locations

### Linux user directories

<span style="color: #D97706; font-weight: bold;">paths-linux-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `paths-linux-001-xdg` | XDG user directories | Yes |
| `paths-linux-001-explicit` | Explicit user directory root | No |

Selection: one choice.

#### Definition

When Linux is a target, the product must use the selected user-directory policy.
With `xdg`, it must resolve user-owned directories as follows. The fallback applies when the variable is unset or empty.
XDG directory variables must contain absolute paths; relative values must be
ignored in favor of the fallback.

| Purpose | Location | Fallback |
| --- | --- | --- |
| Configuration | `$XDG_CONFIG_HOME/<app>` | `~/.config/<app>` |
| Durable data | `$XDG_DATA_HOME/<app>` | `~/.local/share/<app>` |
| State | `$XDG_STATE_HOME/<app>` | `~/.local/state/<app>` |
| Logs | `$XDG_STATE_HOME/<app>/log` | `~/.local/state/<app>/log` |
| Cache | `$XDG_CACHE_HOME/<app>` | `~/.cache/<app>` |
| Plugins | `$XDG_DATA_HOME/<app>/plugins` | `~/.local/share/<app>/plugins` |

With `explicit`, the product must require an absolute user-selected root and use
its `config`, `data`, `state`, `state/log`, `cache`, and `data/plugins`
subdirectories for the corresponding categories. A missing, relative, or
unwritable root must produce an actionable error. This choice must not place
application data beside the executable or reinterpret project directories as
user storage. The product must document how users supply the root.

#### Depends

- distribution-platform-001-linux

#### Examples

For **paths-linux-001-xdg**, when `<app>` is `example` and `XDG_CONFIG_HOME` is
`/home/alex/settings`, configuration belongs in `/home/alex/settings/example`.
When the variable is unset, it belongs in `/home/alex/.config/example` for that
user. These paths illustrate resolution, not a required product name or home path.

#### Acceptance criteria

- With `xdg`, resolve all six categories with absolute, unset, empty, and relative
  XDG variables; each location matches its table entry or fallback.
- With `explicit`, verify all six subdirectories and errors for absent, relative,
  or unwritable roots. Confirm the executable and project directories are untouched.

#### Selection

```yaml
type: single
default: xdg
choices:
  xdg:
    label: XDG user directories
  explicit:
    label: Explicit user directory root
```

### Private runtime endpoints

<span style="color: #D97706; font-weight: bold;">paths-linux-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-linux-002` | Private runtime endpoints |

#### Definition

When Linux requires filesystem runtime endpoints, the product
must use a private application directory under a valid `$XDG_RUNTIME_DIR`.
When that variable is unavailable, it must use an existing, validated user-owned
`/run/user/<uid>` directory or a securely created private directory under the OS
temporary root. It must not create a predictable shared socket or PID-file path
in a world-writable directory. The fallback must preserve required ownership,
permissions, and cleanup behavior or fail with an actionable diagnostic.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- Exercise valid and unavailable runtime roots; endpoints use private validated locations with required permissions and cleanup, or fail with actionable guidance.

## macOS locations

### macOS application directories

<span style="color: #D97706; font-weight: bold;">paths-macos-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `paths-macos-001-native` | Native macOS directories | Yes |
| `paths-macos-001-xdg` | XDG user directories | No |

Selection: one choice.

#### Definition

When macOS is a target, the product must use the selected directory policy.
With `native`, it must use the locations below. XDG environment variables must
not redirect native locations.

| Purpose | Location |
| --- | --- |
| File-based configuration | `~/Library/Application Support/<bundle-id>` |
| Native preferences | OS preferences APIs and `~/Library/Preferences` |
| Durable data | `~/Library/Application Support/<bundle-id>` |
| State | `~/Library/Application Support/<bundle-id>/state` |
| Logs | `~/Library/Logs/<app>` |
| Cache | `~/Library/Caches/<bundle-id>` |
| Plugins | `~/Library/Application Support/<app>/PlugIns` |
| Filesystem runtime endpoints | A private application directory under the OS-provided user temporary root |

With `xdg`, configuration, durable data, state, logs, cache, and plugins must use
the `xdg` policy of **paths-linux-001** in this document, regardless of the Linux
selection. This references that policy without adding Linux as a target.
File-based configuration must not use native preference plists. Temporary and
runtime files must retain the native macOS temporary-root policy.

For sandboxed applications, OS-resolved container locations must take precedence
over literal home-relative paths. Native preference access must use OS APIs or
supported tools rather than editing preference plists directly.

#### Depends

- distribution-platform-001-macos

#### Acceptance criteria

- With `native`, verify the native table with and without XDG variables.
- With `xdg`, verify all six XDG categories and their absolute, unset, empty, and
  relative-variable cases; temporary and runtime locations retain native behavior.
- For sandboxed apps, verify container restrictions. When native preferences
  apply, verify access through supported APIs or tools.

#### Selection

```yaml
type: single
default: native
choices:
  native:
    label: Native macOS directories
  xdg:
    label: XDG user directories
```

## Windows locations

### Windows Known Folder locations

<span style="color: #D97706; font-weight: bold;">paths-windows-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-windows-001` | Windows Known Folder locations |

#### Definition

When Windows is a target, the product must resolve Known
Folders through platform APIs or supported runtime helpers and use these locations:

| Purpose | Location |
| --- | --- |
| Configuration | `%AppData%\<App>` (Roaming) |
| Small, portable durable data | `%AppData%\<App>` |
| Large or machine-bound durable data | `%LocalAppData%\<App>\Data` |
| State | `%LocalAppData%\<App>\State` |
| Logs | `%LocalAppData%\<App>\Logs` |
| Cache | `%LocalAppData%\<App>\Cache` |
| Plugins | `%AppData%\<App>\Plugins` |
| Local IPC endpoints | Named pipes under `\\.\pipe\<app>-<endpoint>` |

The displayed environment-variable notation describes the resolved folders; the
product must not hard-code a drive letter or user-profile path. Architecture- or
machine-bound plugin payloads must use LocalAppData rather than Roaming.

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- Resolve redirected Known Folders for each category; no drive or profile path is hard-coded, and machine-bound plugins use LocalAppData.

### Roaming boundaries and private IPC

<span style="color: #D97706; font-weight: bold;">paths-windows-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-windows-002` | Roaming boundaries and private IPC |

#### Definition

Windows caches, state, logs, and machine-bound content must
not use Roaming storage. User-specific IPC endpoints must prevent access by
unrelated users through appropriate access controls.

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- Inspect state, logs, caches, machine-bound content, and user IPC access; content stays outside Roaming and unrelated users cannot access private endpoints.

## Temporary and installed files

### Private temporary files and cleanup

<span style="color: #D97706; font-weight: bold;">paths-system-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-system-001` | Private temporary files and cleanup |

#### Definition

When temporary files are required, the product must use the
OS temporary-directory resolver and create private application files or
directories there. It must honor supported OS temporary-directory overrides and
remove owned temporary files when their operation ends, including failure paths.

#### Acceptance criteria

- Create temporary files with normal and overridden OS temporary roots; files are private and owned files are removed on success and failure.

### Executable installation destinations

<span style="color: #D97706; font-weight: bold;">paths-system-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-system-002` | Executable installation destinations |

#### Definition

When a distribution requirement selects an executable destination, that
destination must apply. Otherwise, when installing executables outside a package manager, the
product must document its destination. Linux user installations must default to
`~/.local/bin`; macOS user CLI installations must default to `~/bin`, with
`/usr/local/bin` available for an explicitly selected shared installation;
Windows user installations must default to `%LocalAppData%\Programs\<App>`.
Package-managed installations must follow the package manager's conventions.

#### Acceptance criteria

- Inspect applicable user, shared, and package-managed executable installations; documented destinations match the platform or package conventions.

### Machine-wide configuration and data

<span style="color: #D97706; font-weight: bold;">paths-system-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-system-003` | Machine-wide configuration and data |

#### Definition

When machine-wide files are required, the product must
separate configuration from mutable data and document required privileges:

| Platform | Configuration | Durable data |
| --- | --- | --- |
| Linux | Selected by **paths-system-linux-001** | Selected by **paths-system-linux-001** |
| macOS | `/Library/Application Support/<App>` | `/Library/Application Support/<App>` |
| Windows | `%ProgramData%\<App>` | `%ProgramData%\<App>` |

When categories share a root, the product must distinguish their files or
subdirectories. User operations must not silently elevate privileges or fall
back to machine-wide storage when user-directory resolution fails.

#### Acceptance criteria

- Inspect applicable machine-wide configuration and data destinations and required privileges; categories remain distinguishable and user-path failures cause no implicit elevation or machine-wide fallback.

## Resolution and safety

### Shared path resolution without writes

<span style="color: #D97706; font-weight: bold;">paths-resolution-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-resolution-001` | Shared path resolution without writes |

#### Definition

All components must use a shared path resolver for each
category. The resolver must apply platform selection before environment-based
overrides, except where a product requirement explicitly selects another policy.
Resolution must not create directories merely to report a path.

#### Acceptance criteria

- Resolve each category from multiple components; results agree, platform policy precedes overrides, and reporting paths creates no directories.

### Application write boundaries

<span style="color: #D97706; font-weight: bold;">paths-resolution-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-resolution-002` | Application write boundaries |

#### Definition

The product must not write application-managed files
beside its executable or invent home-directory dotfiles on macOS or Windows.
An explicit product override or selected directory policy may authorize a named
home-relative layout. User-chosen
document destinations and project-owned files remain outside this restriction.

#### Acceptance criteria

- Observe application writes; none occur beside the executable or in prohibited home dotfiles unless an explicit product override or selected directory policy authorizes them.

### Directory access and safe cleanup

<span style="color: #D97706; font-weight: bold;">paths-resolution-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-resolution-003` | Directory access and safe cleanup |

#### Definition

When writing application files, the product must create
only required directories and apply access appropriate to the content. Private
runtime directories must restrict access to their owner. Cache deletion must not
delete configuration, durable data, or state. Path failures must identify the
affected category and destination without exposing secret content.

#### Acceptance criteria

- Exercise directory creation, private runtime access, cache cleanup, and path failures; permissions fit the content, persistent files survive cleanup, and errors name category and destination without secrets.

## Linux system layout

### Linux system directories

<span style="color: #D97706; font-weight: bold;">paths-system-linux-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `paths-system-linux-001-fhs` | FHS system layout | Yes |
| `paths-system-linux-001-opt` | FHS add-on application layout | No |

Selection: one choice.

#### Definition

When Linux requires machine-wide installation, the selected system layout must
apply. This decision must not change per-user directory selections.

| Choice | Application files | Configuration | Mutable data |
| --- | --- | --- | --- |
| fhs | Package-manager prefix, or `/usr/local` for local administration | `/etc/<app>` | `/var/lib/<app>` |
| opt | `/opt/<app>` | `/etc/opt/<app>` | `/var/opt/<app>` |

With `fhs`, package-owned executable and shared-resource locations must follow
the package manager's policy. With `opt`, executables and static resources must
remain inside the application subtree; configuration and mutable data must use
their separate trees. Neither choice permits ordinary user operations to elevate
privileges implicitly.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- Verify the chosen layout for executables, configuration, and mutable data.
- Verify user-data locations retain their independent selection and installation
  does not silently elevate privileges.

#### Selection

```yaml
type: single
default: fhs
choices:
  fhs:
    label: FHS system layout
  opt:
    label: FHS add-on application layout
```

## Windows package installation

### Windows Installer application directories

<span style="color: #D97706; font-weight: bold;">paths-system-windows-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `paths-system-windows-001` | Windows Installer application directories |

#### Definition

When Windows Installer delivery is selected, a user-scoped package must install
application files under the OS-resolved Local AppData Programs directory in a
product-specific directory. A system-scoped package must use the Windows
Installer Program Files directory appropriate to the package architecture.
The package must resolve these directories through Windows folder properties,
not hard-coded drive letters or the shell search path.

User configuration and durable data must remain in their independently selected
user directories. The installation scope must not move them into Program Files
or beside the executable.

#### Depends

All:
- distribution-platform-001-windows
- distribution-channel-windows-001-msi

#### Acceptance criteria

- Install in user scope; application files reside under the resolved Local AppData Programs directory.
- Install in system scope; application files reside under the architecture-appropriate Program Files directory.
- Change the shell search path; the installation destination remains unchanged.
- Upgrade the application; user settings and data remain in their selected user directories.
