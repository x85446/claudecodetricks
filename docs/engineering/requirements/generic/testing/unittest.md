# Unit testing requirements

Unit tests check individual pieces of product behavior without relying on live
external services. These requirements define the minimum coverage and testing
tools for the languages the product uses. The [general testing requirements](testing.md)
also apply.

## Coverage

### Minimum unit-test coverage

<span style="color: #D97706; font-weight: bold;">testing-unittest-coverage-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-unittest-coverage-001` | Minimum unit-test coverage |

#### Definition

Unit tests must cover at least **20% of the hand-written product code**.
The standard unit-test check must fail below 20%. Exactly 20% meets the minimum.
Missing coverage results must fail the check; rounding must not turn a result
below 20% into a pass.

The target applies to all hand-written product code, including files with no
tests. Test code, generated code, and third-party dependencies do not count
toward this target. Integration and end-to-end test results must not contribute
to the unit-test coverage figure.

Use the coverage measure specified for the language below. For products with
multiple implementation languages, each language must meet 20% independently;
a high result in one language must not hide a low result in another. Reports
must label each measure rather than combine unlike percentages.

#### Acceptance criteria

- Run unit tests alone; the report identifies the tested version, code included, exclusions, coverage measure, and percentage.
- Check results below, at, and above 20%; only the below-target result fails the coverage target.
- Remove the coverage result; the unit-test check fails.
- Include a product file without tests; it remains part of the measured code.
- Run integration tests separately; they do not increase the unit-test figure.
- For a product with multiple languages, put one language below 20%; the overall coverage check fails.

## Language defaults

### Testing tools that match the product language

<span style="color: #D97706; font-weight: bold;">testing-unittest-framework-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-unittest-framework-001` | Testing tools that match the product language |

#### Definition

The product must use the unit-test framework and coverage tool mapped to its
implementation language below. The selected languages in **language-implementation-001** in
[language.md](../language.md) and the product build configuration determine the
applicable rows automatically. No separate testing
choice is needed for a listed language.

For products with multiple languages, apply each matching row to that language's
product code. Listing a language here does not require a product to adopt it.
These are project defaults; the linked references describe the tools.

| Product language | Default unit-test framework | Default coverage tool | Measure for the 20% target |
| --- | --- | --- | --- |
| Go | Built-in `testing` and `go test` | [Built-in Go coverage](https://pkg.go.dev/cmd/go#hdr-Testing_flags) | Statements |
| Rust | Built-in tests through `cargo test` | [cargo-llvm-cov](https://github.com/taiki-e/cargo-llvm-cov), using Rust's LLVM coverage | Lines |
| Python | [pytest](https://docs.pytest.org/en/stable/) | [coverage.py](https://coverage.readthedocs.io/en/latest/) through pytest-cov | Statements |
| JavaScript, TypeScript | [Vitest](https://vitest.dev/guide/coverage.html) | Vitest V8 coverage, mapped to the original source | Statements |
| Java | [JUnit Jupiter](https://junit.org/junit5/docs/current/user-guide/) | [JaCoCo](https://www.jacoco.org/jacoco/trunk/doc/counters.html) | Lines |
| Kotlin on the JVM | [JUnit Jupiter with Kotlin tests](https://kotlinlang.org/docs/jvm-test-using-junit.html) | [JaCoCo](https://www.jacoco.org/jacoco/trunk/doc/counters.html) | Lines |
| Scala | [ScalaTest](https://www.scalatest.org/) | [scoverage](https://github.com/scoverage/sbt-scoverage) | Statements |
| C | [Unity](https://www.throwtheswitch.org/unity) | GCC: [gcov](https://gcc.gnu.org/onlinedocs/gcc/Gcov.html); Clang: [LLVM coverage](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html) | Lines |
| C++ | [GoogleTest](https://google.github.io/googletest/) | GCC: [gcov](https://gcc.gnu.org/onlinedocs/gcc/Gcov.html); Clang: [LLVM coverage](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html) | Lines |
| C#, F#, Visual Basic .NET | [xUnit.net](https://xunit.net/) | [Coverlet](https://learn.microsoft.com/en-us/dotnet/core/testing/unit-testing-code-coverage) | Lines |
| Swift | [Swift Testing](https://github.com/swiftlang/swift-testing) | Toolchain coverage through Swift Package Manager; [Xcode coverage](https://developer.apple.com/documentation/xcode/determining-how-much-code-your-tests-cover) for Xcode projects | Lines |
| Objective-C | [XCTest](https://developer.apple.com/documentation/xctest) | [Xcode coverage](https://developer.apple.com/documentation/xcode/determining-how-much-code-your-tests-cover) | Lines |
| Ruby | [RSpec](https://rspec.info/) | [SimpleCov](https://github.com/simplecov-ruby/simplecov) | Lines |
| PHP | [PHPUnit](https://docs.phpunit.de/en/12.5/code-coverage.html) | PHPUnit coverage using Xdebug | Lines |
| Dart | [package:test](https://pub.dev/packages/test); Flutter projects use flutter_test | [package:coverage](https://pub.dev/packages/coverage); Flutter projects use Flutter's coverage output | Lines |
| Elixir | ExUnit through [mix test](https://hexdocs.pm/mix/Mix.Tasks.Test.html) | Built-in `mix test --cover` | Lines |
| R | [testthat](https://testthat.r-lib.org/) | [covr](https://covr.r-lib.org/) | Lines |
| Julia | Built-in [Test](https://docs.julialang.org/en/v1/stdlib/Test/) | Julia coverage with [Coverage.jl](https://github.com/JuliaCI/Coverage.jl) | Lines |
| Lua | [Busted](https://github.com/lunarmodules/busted) | [LuaCov](https://github.com/lunarmodules/luacov) | Lines |
| Perl | [Test2](https://metacpan.org/pod/Test2::V0) | [Devel::Cover](https://metacpan.org/pod/Devel::Cover) | Statements |
| Bash | [Bats](https://bats-core.readthedocs.io/en/stable/) | [kcov](https://github.com/SimonKagstrom/kcov) | Lines |
| PowerShell | [Pester](https://pester.dev/docs/usage/code-coverage) | Pester's built-in coverage | Commands |

C and C++ coverage follows the product's compiler. Swift and Dart coverage
follows the product's build system. A different compiler, runtime, unlisted
language, or replacement framework requires a matching product override in
`product/testing/unittest.md` that names the framework, coverage tool, and
coverage measure. An unavailable tool must not silently disable the coverage
requirement. An override inherits the 20% minimum unless it explicitly overrides
that requirement too.

#### Depends

Any:
- language-implementation-001-go
- language-implementation-001-rust
- language-implementation-001-python
- language-implementation-001-javascript
- language-implementation-001-typescript
- language-implementation-001-java
- language-implementation-001-kotlin
- language-implementation-001-scala
- language-implementation-001-c
- language-implementation-001-cpp
- language-implementation-001-csharp
- language-implementation-001-fsharp
- language-implementation-001-vbnet
- language-implementation-001-swift
- language-implementation-001-objc
- language-implementation-001-ruby
- language-implementation-001-php
- language-implementation-001-dart
- language-implementation-001-elixir
- language-implementation-001-r
- language-implementation-001-julia
- language-implementation-001-lua
- language-implementation-001-perl
- language-implementation-001-bash
- language-implementation-001-powershell

#### Acceptance criteria

- For a Go product with no testing override, unit tests use Go's built-in testing and coverage.
- For Rust and Python products, the matching defaults run the unit tests and produce the stated coverage measure.
- For every other language used by the product, compare its test configuration with the applicable table row or product override; they agree.
- For mixed-language products, each language has its own applicable test and coverage tools.
- For an unlisted language or unsupported toolchain, verification identifies the missing product override instead of silently skipping coverage.

## Test behavior

### Independent checks with clear results

<span style="color: #D97706; font-weight: bold;">testing-unittest-behavior-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-unittest-behavior-001` | Independent checks with clear results |

#### Definition

Unit tests must check expected results, including applicable error cases.
They must run without live external services, personal credentials, or changes
to user data. A failed test must identify the behavior being checked and explain
the expected and actual results. A test failure must fail the unit-test check
even when coverage exceeds 20%.

#### Acceptance criteria

- Run unit tests without personal credentials or live external services; the tests can complete.
- Make a tested result incorrect; the failure names the test and explains the mismatch.
- Make one test fail while coverage exceeds 20%; the unit-test check still fails.
