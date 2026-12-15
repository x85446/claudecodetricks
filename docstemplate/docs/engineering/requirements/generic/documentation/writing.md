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

## Style

### Writing style

<span style="color: #D97706; font-weight: bold;">documentation-writing-style-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-writing-style-001` | Writing style |

#### Definition

Documentation must follow the Google developer documentation style guide. It
must use the active voice, address the reader as “you”, and start each section
with its point. Headings must use sentence case. Commands, file names and
values that the reader types must appear in code font. A page must define a
term where the reader first meets it.

#### Acceptance criteria

- Review a page and verify that its instructions use the active voice and address the reader as “you”.
- Verify that every heading uses sentence case and that every command, file name and typed value appears in code font.
- Verify that each term specific to the product is defined on the page or on a page it links where the term first appears.
