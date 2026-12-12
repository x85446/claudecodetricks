# Documentation writing requirements

These requirements apply to prose that explains how a product works. For
instructions a reader follows to complete a task, see the
[procedure requirements](procedures.md).

## Describing behavior

### Current behavior

<span style="color: #D97706; font-weight: bold;">documentation-writing-behavior-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-writing-behavior-001` | Describe current behavior |

#### Definition

Product documentation must describe current behavior in the present tense.
Name the actor when the reader needs to distinguish their own action from
work the system performs. Record changes between versions in release notes
or a changelog.

#### Examples

“The service reads its configuration at startup” tells the reader when an
edit takes effect.

#### Acceptance criteria

- Verify that a reader can identify who performs the action and when it takes effect.
- Compare each described behavior with the current product and verify that the description matches.
