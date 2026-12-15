# Documentation procedure requirements

These requirements apply to instructions for completing a task. The
[writing requirements](writing.md) also apply.

## Task instructions

### Actions and expected results

<span style="color: #D97706; font-weight: bold;">documentation-procedures-actions-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-procedures-actions-001` | Guide the reader through a task |

#### Definition

A procedure must state what the reader will accomplish. If an action depends
on an earlier action, use numbered steps in execution order. Identify where
to perform an action when the choice affects the result. Give the reader an
observable way to tell that the task succeeded.

#### Examples

When a setting takes effect at startup, tell the reader which service to
restart and where to check the active setting.

#### Acceptance criteria

- Follow the instructions in order and verify that each required input is available when the reader needs it.
- Use the stated check to confirm that the procedure produced the expected result.

### Guide sections

<span style="color: #D97706; font-weight: bold;">documentation-procedures-template-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-procedures-template-001` | Guide sections |

#### Definition

A guide that takes the reader through one task must use these sections in this
order:

1. An opening paragraph that states the task, its result and the example the
   guide uses.
2. `Before you begin`: the prerequisites, each with a link to the page that
   meets it.
3. `Steps`: the numbered steps.
4. `Verify`: the observable result that proves the task worked.
5. `Clean up`: how to remove what the guide created. A guide that creates
   nothing must say so there.
6. `Troubleshooting`: a table of symptoms, each with its cause and its fix.
7. `Next steps`: links to related guides and reference pages.

#### Acceptance criteria

- Open each guide and verify that it holds every section in this order.
- Complete a guide, follow `Clean up`, and verify that nothing the guide created remains.
- Cause a failure that `Troubleshooting` lists and verify that the stated fix resolves it.

### Commands and expected output

<span style="color: #D97706; font-weight: bold;">documentation-procedures-commands-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-procedures-commands-001` | Commands and expected output |

#### Definition

A step that runs a command must show the command in a code block that the
reader can copy and run without removing a prompt character. The output that
the reader expects must follow the command. A placeholder for a value of the
reader's own must be named and explained. Every command in a published
procedure must have run against the current product.

#### Acceptance criteria

- Copy each command of a guide into a shell on a system that meets the prerequisites and verify that it runs and that its output matches the output shown.
- Verify that the page, or a page it links, explains each placeholder.
