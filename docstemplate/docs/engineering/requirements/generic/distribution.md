# Distribution requirements

Distribution requirements define selected delivery channels and their install,
upgrade, and removal contracts. Channel selection applies only to declared
product targets. Selecting a channel defines a delivery requirement; it does
not authorize publishing a release. User configuration follows independently
selected requirements in [paths.md](paths.md).

## Target platforms and versions

### Target operating systems

<span style="color: #D97706; font-weight: bold;">distribution-platform-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-001-macos` | macOS | Yes |
| `distribution-platform-001-linux` | Linux | No |
| `distribution-platform-001-windows` | Windows | No |

Selection: multiple choices; minimum 1, maximum 3.

#### Definition

The product must satisfy applicable requirements for every selected operating
system. macOS is the default target. Unselected platforms must remain inactive;
selecting a dependent choice must not silently add its platform.

Version choices define minimum compatibility floors. A minimum requires support
for that release and later releases in the same OS family or Linux distribution
that the product qualifies. It does not claim compatibility with unreleased or
untested versions. Release documentation must list the qualified versions;
qualification must include the selected minimum before claiming support.

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- macos
choices:
  macos:
    label: macOS
  linux:
    label: Linux
  windows:
    label: Windows
```

### Minimum macOS version

<span style="color: #D97706; font-weight: bold;">distribution-platform-macos-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-macos-001-v15` | macOS 15 Sequoia or later | Yes |
| `distribution-platform-macos-001-v26` | macOS 26 Tahoe or later | No |

Selection: one choice.

#### Definition

The selected choice must define the minimum macOS version. `v15` selects version
15; `v26` selects version 26. Builds and dependencies must be compatible with that
minimum, and release qualification must cover it. These are compatibility policy
choices, not claims that the current implementation has passed qualification.

Version names follow [Apple's macOS version reference](https://support.apple.com/en-us/109033).

#### Depends

- distribution-platform-001-macos

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: single
default: v15
choices:
  v15:
    label: macOS 15 Sequoia or later
  v26:
    label: macOS 26 Tahoe or later
```

### Minimum Windows version

<span style="color: #D97706; font-weight: bold;">distribution-platform-windows-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-windows-001-v1125h2` | Windows 11 25H2 or later | Yes |
| `distribution-platform-windows-001-v1124h2` | Windows 11 24H2 or later | No |

Selection: one choice.

#### Definition

The selected choice must define the Windows 11 compatibility floor: `v1125h2`
means 25H2 and `v1124h2` means 24H2. Product support must identify qualified
editions and architectures; it must not imply vendor lifecycle coverage for all
editions. Builds and release qualification must cover the selected minimum.

Release identifiers follow [Microsoft's Windows release information](https://learn.microsoft.com/en-us/windows/release-health/windows11-release-information).

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: single
default: v1125h2
choices:
  v1125h2:
    label: Windows 11 25H2 or later
  v1124h2:
    label: Windows 11 24H2 or later
```

### Linux distributions

<span style="color: #D97706; font-weight: bold;">distribution-platform-linux-distro-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-linux-distro-001-ubuntu` | Ubuntu | Yes |
| `distribution-platform-linux-distro-001-debian` | Debian | No |

Selection: multiple choices; minimum 1, maximum 2.

#### Definition

The product must qualify each selected Linux distribution independently. Ubuntu
is the default. Selecting Linux must not imply support for every distribution or
apply one distribution's version numbering to another. Each selected distribution
must activate its own minimum-version decision.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- ubuntu
choices:
  ubuntu:
    label: Ubuntu
  debian:
    label: Debian
```

### Minimum Ubuntu version

<span style="color: #D97706; font-weight: bold;">distribution-platform-linux-ubuntu-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-linux-ubuntu-001-v2404` | Ubuntu 24.04 LTS or later | Yes |
| `distribution-platform-linux-ubuntu-001-v2204` | Ubuntu 22.04 LTS or later | No |

Selection: one choice.

#### Definition

The selected choice must define the Ubuntu compatibility floor: `v2404` means
24.04 LTS and `v2204` means 22.04 LTS. Builds and release qualification must cover
the selected minimum. Support for later releases requires recorded qualification.

Release identifiers follow [Ubuntu's release cycle](https://ubuntu.com/about/release-cycle).

#### Depends

- distribution-platform-linux-distro-001-ubuntu

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: single
default: v2404
choices:
  v2404:
    label: Ubuntu 24.04 LTS or later
  v2204:
    label: Ubuntu 22.04 LTS or later
```

### Minimum Debian version

<span style="color: #D97706; font-weight: bold;">distribution-platform-linux-debian-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-platform-linux-debian-001-v13` | Debian 13 or later | Yes |
| `distribution-platform-linux-debian-001-v12` | Debian 12 or later | No |

Selection: one choice.

#### Definition

The selected choice must define the Debian compatibility floor: `v13` means
Debian 13 and `v12` means Debian 12. Builds and release qualification must cover
the selected minimum. Support for later releases requires recorded qualification.

Release identifiers follow [Debian's release reference](https://www.debian.org/releases/).

#### Depends

- distribution-platform-linux-distro-001-debian

#### Acceptance criteria

- With no explicit choice, verify that the declared default resolves automatically.
- Verify that each selected choice activates only its applicable dependent requirements.
- Verify that invalid choices and unsatisfied cardinality produce actionable errors.

#### Selection

```yaml
type: single
default: v13
choices:
  v13:
    label: Debian 13 or later
  v12:
    label: Debian 12 or later
```

## Target architectures

Architecture choices apply independently to each selected operating system.
Selecting an architecture does not activate its operating system.

### macOS release architectures

<span style="color: #D97706; font-weight: bold;">distribution-architecture-macos-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-architecture-macos-001-arm64` | ARM 64-bit | Yes |
| `distribution-architecture-macos-001-amd64` | Intel/AMD 64-bit | No |

Selection: multiple choices; minimum 1, maximum 2.

#### Definition

For the selected macOS target, release builds must support every selected
architecture. The default is `arm64`. An architecture choice identifies a
required build; it does not claim that the build has passed qualification.
A package containing multiple architectures may satisfy more than one choice.

#### Depends

- distribution-platform-001-macos

#### Acceptance criteria

- With no explicit architecture choice, resolve the documented default.
- Select both architectures; the required release target list contains both for this operating system.
- Deselect the operating system; its architecture decision is inactive.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- arm64
choices:
  arm64:
    label: ARM 64-bit
  amd64:
    label: Intel/AMD 64-bit
```

### Linux release architectures

<span style="color: #D97706; font-weight: bold;">distribution-architecture-linux-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-architecture-linux-001-arm64` | ARM 64-bit | No |
| `distribution-architecture-linux-001-amd64` | Intel/AMD 64-bit | Yes |

Selection: multiple choices; minimum 1, maximum 2.

#### Definition

For the selected Linux target, release builds must support every selected
architecture. The default is `amd64`. An architecture choice identifies a
required build; it does not claim that the build has passed qualification.
A package containing multiple architectures may satisfy more than one choice.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- With no explicit architecture choice, resolve the documented default.
- Select both architectures; the required release target list contains both for this operating system.
- Deselect the operating system; its architecture decision is inactive.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- amd64
choices:
  arm64:
    label: ARM 64-bit
  amd64:
    label: Intel/AMD 64-bit
```

### Windows release architectures

<span style="color: #D97706; font-weight: bold;">distribution-architecture-windows-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-architecture-windows-001-arm64` | ARM 64-bit | No |
| `distribution-architecture-windows-001-amd64` | Intel/AMD 64-bit | Yes |

Selection: multiple choices; minimum 1, maximum 2.

#### Definition

For the selected Windows target, release builds must support every selected
architecture. The default is `amd64`. An architecture choice identifies a
required build; it does not claim that the build has passed qualification.
A package containing multiple architectures may satisfy more than one choice.

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- With no explicit architecture choice, resolve the documented default.
- Select both architectures; the required release target list contains both for this operating system.
- Deselect the operating system; its architecture decision is inactive.

#### Selection

```yaml
type: multiple
minimum: 1
default:
- amd64
choices:
  arm64:
    label: ARM 64-bit
  amd64:
    label: Intel/AMD 64-bit
```

## Distribution channels

### macOS distribution channels

<span style="color: #D97706; font-weight: bold;">distribution-channel-macos-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-channel-macos-001-homebrew` | Homebrew | No |
| `distribution-channel-macos-001-shell` | Shell installer | No |
| `distribution-channel-macos-001-dmg` | Disk image | No |

Default: no choices selected.

Selection: multiple choices; minimum 0, maximum 3.

#### Definition

When macOS is a declared target, the product must provide each selected
distribution channel and satisfy its applicable channel requirements below.
The empty default selects no delivery channel. Multiple channels may coexist;
installations must identify their ownership and must not silently overwrite
another channel's files. Selecting channels must not change user-data policy.

#### Depends

- distribution-platform-001-macos

#### Acceptance criteria

- Verify every explicitly selected channel has an install, upgrade, and removal
  contract; the empty default creates no channel delivery obligation.
- Verify channel selection does not add a target platform or alter user paths.

#### Selection

```yaml
type: multiple
minimum: 0
default: []
choices:
  homebrew:
    label: Homebrew
  shell:
    label: Shell installer
  dmg:
    label: Disk image
```

### Linux distribution channels

<span style="color: #D97706; font-weight: bold;">distribution-channel-linux-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-channel-linux-001-homebrew` | Homebrew | No |
| `distribution-channel-linux-001-shell` | Shell installer | No |

Default: no choices selected.

Selection: multiple choices; minimum 0, maximum 2.

#### Definition

When Linux is a declared target, the product must provide each selected
distribution channel and satisfy its applicable channel requirements below.
The empty default selects no delivery channel. Multiple channels may coexist;
installations must identify their ownership and must not silently overwrite
another channel's files. Selecting channels must not change user-data policy.

#### Depends

- distribution-platform-001-linux

#### Acceptance criteria

- Verify every explicitly selected channel has an install, upgrade, and removal
  contract; the empty default creates no channel delivery obligation.
- Verify channel selection does not add a target platform or alter user paths.

#### Selection

```yaml
type: multiple
minimum: 0
default: []
choices:
  homebrew:
    label: Homebrew
  shell:
    label: Shell installer
```

### Windows distribution channels

<span style="color: #D97706; font-weight: bold;">distribution-channel-windows-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-channel-windows-001-archive` | Portable archive | No |
| `distribution-channel-windows-001-msi` | Windows Installer package | No |

Default: no choices selected.

Selection: multiple choices; minimum 0, maximum 2.

#### Definition

When Windows is a declared target, the product must provide each selected
distribution channel and satisfy its applicable channel requirements below.
The empty default selects no delivery channel. Multiple channels may coexist;
installations must identify their ownership and must not silently overwrite
another channel's files. Selecting channels must not change user-data policy.

#### Depends

- distribution-platform-001-windows

#### Acceptance criteria

- Verify every explicitly selected channel has an install, upgrade, and removal
  contract; the empty default creates no channel delivery obligation.
- Verify channel selection does not add a target platform or alter user paths.

#### Selection

```yaml
type: multiple
minimum: 0
default: []
choices:
  archive:
    label: Portable archive
  msi:
    label: Windows Installer package
```

## Installers and delivery methods

The selected channels define how users obtain and install the product. Installer
requirements define installation scope, upgrades, and removal. Destinations follow
[paths.md](paths.md) and the selected installation choices below. Application
discovery and shell-command discovery are separate checks. A standard installation
directory does not exempt a CLI from **distribution-installation-001**.

### Homebrew delivery

<span style="color: #D97706; font-weight: bold;">distribution-homebrew-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-homebrew-001` | Homebrew delivery |

#### Definition

When Homebrew is selected for macOS or Linux, the package must follow Homebrew
prefix and ownership conventions. A CLI package must expose its executable and
applicable manpages and completions through package-managed locations. Package
metadata must declare dependencies, supported architectures, and version.
Upgrades and removal must use Homebrew's lifecycle and preserve user data.
Installation must not write user configuration into the managed package prefix.

#### Depends

Any:
- distribution-channel-macos-001-homebrew
- distribution-channel-linux-001-homebrew

#### Acceptance criteria

- Verify installation, upgrade, and removal through Homebrew on each applicable
  target; executable and reference artifacts are discoverable.
- Verify package ownership, declared dependencies and architecture, and
  preservation of configuration and durable data.

### Shell installer delivery

<span style="color: #D97706; font-weight: bold;">distribution-shell-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-shell-001` | Shell installer delivery |

#### Definition

When a shell installer is selected, the product must provide both download-and-
inspect instructions and an explicit execution command. The installer must
identify the OS and architecture, validate the downloaded artifact against
published integrity metadata, and fail before installation for unsupported
combinations. It must document required tools and shell syntax, honor the chosen
installation scope, and print the destination and uninstall instructions.
Upgrades must preserve user data and avoid leaving a partial executable.
Removal must delete only installer-owned files. Elevation must be explicit.

#### Depends

Any:
- distribution-channel-macos-001-shell
- distribution-channel-linux-001-shell

#### Acceptance criteria

- Exercise the documented installer with supported and unsupported targets,
  failed downloads, and invalid integrity metadata; failures leave no partial
  installation.
- Verify selected destination, upgrade behavior, ownership-aware removal,
  explicit privilege handling, and user-data preservation.

### Disk image delivery

<span style="color: #D97706; font-weight: bold;">distribution-dmg-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-dmg-001` | Disk image delivery |

#### Definition

When DMG delivery is selected on macOS, the image must contain the application
artifact and clear installation instructions. Application bundles must identify
their destination and any required user action. Distribution must document the
release's signing and notarization policy and satisfy it before publication.
The mounted image must not serve as a mutable application-data directory.
Upgrade and removal instructions must preserve user configuration and durable
data. The DMG format must not select the user-directory policy implicitly.

#### Depends

All:
- distribution-platform-001-macos
- distribution-channel-macos-001-dmg

#### Acceptance criteria

- Mount the image and follow its installation, upgrade, and removal instructions;
  installed artifacts work outside the mounted image and user data survives.
- Verify release signing and notarization match the documented policy and
  user directories follow the independently selected path requirements.

### Archive delivery

<span style="color: #D97706; font-weight: bold;">distribution-archive-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-archive-001` | Archive delivery |

#### Definition

When archive delivery is selected, extraction must produce a documented layout
with the executable and required resources. The archive must identify its target
OS, architecture, and version and include install, upgrade, and removal guidance.
Extraction must not modify shell profiles or user settings. A relocatable
executable must not imply application data belongs beside it.

#### Depends

- distribution-channel-windows-001-archive

#### Acceptance criteria

- Extract and run the artifact on the declared target; required resources and
  version identification are present.
- Verify relocation, upgrade, and removal instructions preserve user data and
  extraction does not change user settings.

### Windows Installer delivery

<span style="color: #D97706; font-weight: bold;">distribution-msi-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-msi-001` | Windows Installer delivery |

#### Definition

When MSI delivery is selected, the release must include a Windows Installer
package for the selected Windows architecture. Installation must follow the
selected user or system scope and the effective [path requirements](paths.md).
The package must identify its product and version in Windows installed-app
management and support upgrade and removal through Windows Installer.

Upgrades must preserve user configuration and durable data. Removal must delete
only package-owned installation files and preserve user configuration and durable
data. A failed installation must report failure and roll back its installation
changes. Required administrator access must be explicit. Any exposed CLI must
satisfy **distribution-installation-001**; installing a GUI app alone does not
require adding its directory to the shell search path.

#### Depends

All:
- distribution-platform-001-windows
- distribution-channel-windows-001-msi

#### Acceptance criteria

- Install the package in the selected scope; its location and Windows installed-app entry match the package identity.
- Upgrade and remove the package; user configuration and durable data remain intact.
- Force an installation failure; the package reports failure and rolls back its installation changes.
- For a package exposing a CLI, verify command discovery separately from GUI launch.

## Installation scope and destinations

### macOS shell installation

<span style="color: #D97706; font-weight: bold;">distribution-install-macos-shell-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-install-macos-shell-001-user` | User installation | Yes |
| `distribution-install-macos-shell-001-system` | System installation | No |

Selection: one choice.

#### Definition

When the shell channel is selected, `user` must install the executable in
`~/bin` on macOS or `~/.local/bin` on Linux without administrator access.
`system` must use `/usr/local/bin` on macOS; on Linux it must follow
**paths-system-linux-001** in [paths.md](paths.md), using `/usr/local/bin` for
`fhs` or `/opt/<app>/bin` for `opt`. The installer must identify any PATH setup
required and must not edit shell startup files without an explicit user action.

#### Depends

All:
- distribution-platform-001-macos
- distribution-channel-macos-001-shell

#### Acceptance criteria

- Verify both available installation scopes use the specified destinations and
  document PATH setup; user scope needs no administrator access.
- Verify system scope requires explicit authorization for privileged writes.

#### Selection

```yaml
type: single
default: user
choices:
  user:
    label: User installation
  system:
    label: System installation
```

### Linux shell installation

<span style="color: #D97706; font-weight: bold;">distribution-install-linux-shell-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-install-linux-shell-001-user` | User installation | Yes |
| `distribution-install-linux-shell-001-system` | System installation | No |

Selection: one choice.

#### Definition

When the shell channel is selected, `user` must install the executable in
`~/bin` on macOS or `~/.local/bin` on Linux without administrator access.
`system` must use `/usr/local/bin` on macOS; on Linux it must follow
**paths-system-linux-001** in [paths.md](paths.md), using `/usr/local/bin` for
`fhs` or `/opt/<app>/bin` for `opt`. The installer must identify any PATH setup
required and must not edit shell startup files without an explicit user action.

#### Depends

All:
- distribution-platform-001-linux
- distribution-channel-linux-001-shell

#### Acceptance criteria

- Verify both available installation scopes use the specified destinations and
  document PATH setup; user scope needs no administrator access.
- Verify system scope requires explicit authorization for privileged writes.

#### Selection

```yaml
type: single
default: user
choices:
  user:
    label: User installation
  system:
    label: System installation
```

### macOS application bundle installation

<span style="color: #D97706; font-weight: bold;">distribution-install-macos-dmg-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-install-macos-dmg-001-applications` | Applications directory | Yes |
| `distribution-install-macos-dmg-001-user` | User Applications directory | No |

Selection: one choice.

#### Definition

When the DMG channel is selected, `applications` must direct application-bundle
installation to `/Applications`; `user` must direct it to `~/Applications`.
The instructions must explain any required privileges. Both destinations must
use the same selected user-data policy, independent of bundle location.

#### Depends

All:
- distribution-platform-001-macos
- distribution-channel-macos-001-dmg

#### Acceptance criteria

- Follow instructions for the selected destination and verify privilege
  guidance and application discovery.
- Verify moving between bundle destinations does not change user-data paths.

#### Selection

```yaml
type: single
default: applications
choices:
  applications:
    label: Applications directory
  user:
    label: User Applications directory
```


### Windows Installer scope

<span style="color: #D97706; font-weight: bold;">distribution-install-windows-msi-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `distribution-install-windows-msi-001-user` | Current user | Yes |
| `distribution-install-windows-msi-001-system` | All users | No |

Selection: one choice.

#### Definition

When MSI delivery is selected, `user` must install for the current user without
requiring administrator access. `system` must install for all users and request
required administrator authorization. Destinations follow **paths-system-windows-001**
in [paths.md](paths.md). Neither scope changes the selected user-configuration
or user-data directories. Windows Installer's [installation context](https://learn.microsoft.com/en-us/windows/win32/msi/installation-context)
defines the per-user and per-machine package behavior.

#### Depends

All:
- distribution-platform-001-windows
- distribution-channel-windows-001-msi

#### Acceptance criteria

- With no scope choice, install for the current user without administrator access.
- Select system scope; installation requests required privileges and registers the product for all users.
- Compare both scopes; user configuration remains in the effective user-configuration directory.

#### Selection

```yaml
type: single
default: user
choices:
  user:
    label: Current user
  system:
    label: All users
```

## Release builds and identification

### Release version information

<span style="color: #D97706; font-weight: bold;">distribution-release-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-release-001` | Release version information |

#### Definition

Each release executable must provide a documented way to report its release
version, source revision, and build date without running a product operation.
Those values must match the release's build records. Release verification must
reject missing values and development placeholders such as `dev`, `none`, or
`unknown`.

#### Acceptance criteria

- Build a release with known version, source revision, and build date; the executable reports matching values.
- Omit a required value or supply a development placeholder; release verification fails.
- Request version information; no product operation occurs.

### Complete platform builds

<span style="color: #D97706; font-weight: bold;">distribution-release-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-release-002` | Complete platform builds |

#### Definition

For every selected operating system, a release must provide a runnable build
for each selected architecture. Release verification must compare the required
target list with the actual build contents and fail when a selected combination
is missing or mislabeled. The list comes from the platform and architecture
choices, not a fixed count of files.

For example, selecting macOS with ARM 64-bit and Intel/AMD 64-bit requires both
builds, either separately or in a package supporting both. Installers, checksums,
and documentation may accompany those builds. This requirement does not add
unselected operating systems or architectures.

#### Acceptance criteria

- Select macOS with both architectures; verify both runnable builds are present.
- Remove or mislabel one selected build; release verification fails and names the missing or incorrect target.
- Include installers, checksums, and documentation; these do not cause an unexpected-file failure.
- Select only one operating system; the required target list does not include other operating systems.


## Installation checks

### CLI discovery after installation

<span style="color: #D97706; font-weight: bold;">distribution-installation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `distribution-installation-001` | CLI discovery after installation |

#### Definition

When an installation exposes a command-line executable, its completion report
must identify the installed path. If the intended user's command search path
does not include that location, it must warn and provide the steps needed to
make the command discoverable. If another copy resolves first, it must identify
both paths and explain which copy the shell will run.

The installer must follow the effective destination policy in [paths.md](paths.md)
and the selected distribution channel. It must not choose a different destination
merely because another directory is already on the command search path. If it
cannot inspect the intended user's search path, it must say that command
discovery is unverified and provide a command the user can run to check it.

#### Acceptance criteria

- Install to a selected directory absent from the intended user’s search path; the report names the location and gives corrective steps.
- Place another executable with the same name earlier on the search path; the report identifies both copies and which resolves first.
- Change search-path order; the policy-selected installation destination does not change.
- Make the intended user’s search path unavailable; the report states that discovery is unverified and gives a verification command.
