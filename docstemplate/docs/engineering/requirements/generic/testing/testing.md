# Testing requirements

These requirements define the evidence needed to judge product quality. Tests
must protect user data, verify promised behavior, and report results that people
can use to make release decisions. Product engineering documentation defines
the tools and commands used to meet these requirements.
[Unit testing requirements](unittest.md) define language defaults and the minimum
unit-test coverage target.

## Safe and useful tests

### Protect user data during testing

<span style="color: #D97706; font-weight: bold;">testing-testing-isolation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-isolation-001` | Protect user data during testing |

#### Definition

Tests must use dedicated test data and resources. Running tests must not change
or delete a user’s existing files, settings, or running services.

#### Acceptance criteria

- Run the tests with existing user data and services present; they remain unchanged.
- After testing, any resources left behind are identified as test resources.

### Working documentation examples

<span style="color: #D97706; font-weight: bold;">testing-testing-documentation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-documentation-001` | Working documentation examples |

#### Definition

Tests must check that runnable examples in product reference documentation and
live CLI help work as written and produce the described result. Every runnable
example must have a corresponding test. The example-coverage check must read
examples from their published source, including the live help, and fail if an
example has no matching test. A failed example test must identify the source,
the example, and the mismatch.

#### Acceptance criteria

- Run each documented example against test data; its result matches the description.
- Add a runnable example to live help without a matching test; the example-coverage check fails and identifies it.
- Add the matching test; the missing-test failure clears.
- Make an example produce an incorrect result; its test fails and identifies the example and mismatch.

### Trustworthy test results

<span style="color: #D97706; font-weight: bold;">testing-testing-scripts-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-scripts-001` | Trustworthy test results |

#### Definition

A test must pass only when the tested operation produces the expected outcome.
An error must not count as success merely because part of the output looks
correct. A failure in the test itself must be reported separately from a
product failure.

#### Acceptance criteria

- Make an operation fail after producing some expected output; the test does not pass.
- Prevent the test from completing its checks; the report identifies a test problem and does not claim a product pass.

### Verify that safeguards stop blocked actions

<span style="color: #D97706; font-weight: bold;">testing-testing-errors-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-errors-001` | Verify that safeguards stop blocked actions |

#### Definition

Tests must verify that an action stops when a required permission, protection,
or validation check rejects it. The product must report the rejection without
performing the blocked action.

#### Acceptance criteria

- Attempt an action that a safeguard rejects; the action does not occur.
- Confirm that the user receives a reason for the rejection.

### Account for every selected test

<span style="color: #D97706; font-weight: bold;">testing-testing-accounting-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-accounting-001` | Account for every selected test |

#### Definition

Every test selected for a run must appear exactly once in its final results.
Each result must identify the test and say whether it passed, failed, was skipped,
or did not finish. Skipped and unfinished tests must include a reason. The
reported totals must equal the number of selected tests and agree with the
individual results.

An interrupted run must retain the selected test list and completed results.
When its report is generated or recovered, tests without a completed result
must appear as unfinished, including those that had not started. They must not
be counted as passed or silently disappear.

#### Acceptance criteria

- Select 10 named tests; the report contains exactly those 10 names once each, with matching totals.
- Produce passing, failing, and skipped results; each appears in the correct total and every skip has a reason.
- Interrupt a run before all selected tests finish, then recover its report; every selected test appears and unfinished tests have a reason.

## Meaningful measurements

### Measure the promised behavior

<span style="color: #D97706; font-weight: bold;">testing-testing-measurement-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-measurement-001` | Measure the promised behavior |

#### Definition

Tests must measure the behavior stated in the requirement under the conditions
that requirement covers. When a test cannot obtain the evidence it needs, the
report must say what could not be verified and why.

#### Acceptance criteria

- Check an example that meets the requirement and one that violates it; the test distinguishes them.
- Remove a prerequisite needed to verify the result; the report names the missing evidence and does not report a pass.

### Check text as users see it

<span style="color: #D97706; font-weight: bold;">testing-testing-measurement-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-measurement-002` | Check text as users see it |

#### Definition

When the product specifies a terminal line-width limit, tests must check the
space the displayed text occupies. Color and supported non-English characters
must not cause incorrect width results.

#### Acceptance criteria

- Display the same text with and without color; the width result is the same.
- Check supported text at the width limit and beyond it; only the text beyond the limit fails.

## Coverage and release decisions

### Explain coverage figures

<span style="color: #D97706; font-weight: bold;">testing-testing-coverage-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-coverage-001` | Explain coverage figures |

#### Definition

Code coverage reports must explain what the percentage measures, how much code
was exercised, and how much was counted. The main figure must cover code
written by the team. Reports must list excluded generated code and also show
the figure with that code included. If there is nothing to measure, the report
must say “not applicable.”

#### Acceptance criteria

- Read the report; the counted code, exercised code, and exclusions explain the reported percentage.
- Compare the figures with and without generated code; both are clearly labeled.
- Report coverage for an empty scope; the result is “not applicable.”

### Show what the results cover

<span style="color: #D97706; font-weight: bold;">testing-testing-coverage-002</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-coverage-002` | Show what the results cover |

#### Definition

Every coverage report must identify the product version or source revision and
the tests included. A report for only part of the product must clearly name
that part. Whole-product coverage must count code exercised indirectly through
other parts of the product as well as code tested directly.

#### Acceptance criteria

- Read a report; the tested version and included tests are identifiable.
- Run tests for only one part of the product; the report identifies that limited scope.
- Exercise shared code through another feature; whole-product coverage includes that activity.

### Apply coverage targets consistently

<span style="color: #D97706; font-weight: bold;">testing-testing-coverage-003</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `testing-testing-coverage-003` | Apply coverage targets consistently |

#### Definition

When a product sets a minimum coverage target, the result must state the target
and whether it was met. The decision must use the same coverage measure and
scope as the report. Missing results or rounding must not turn an unmet target
into a pass.

#### Acceptance criteria

- Check results below, at, and above the target; only the below-target result fails the coverage target.
- Check a result slightly below the target; rounding does not make it pass.
- Remove the coverage result; the target is reported as unverified, not met.
