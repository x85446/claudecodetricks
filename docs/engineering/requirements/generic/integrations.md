# External integration requirements

These requirements cover services and libraries that a product uses to perform the same task.

## Providers

### Interchangeable providers

<span style="color: #D97706; font-weight: bold;">integrations-providers-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `integrations-providers-001` | Interchangeable providers |

#### Definition

When a product plans to support two or more providers for the same task, the
application must call that task through a common interface from the first
integration. Each provider must have an adapter that translates the shared
operations into provider-specific calls. Developers must be able to switch
adapters without editing the application code that calls the interface.

#### Examples

An application records a warning through its logging interface. One adapter
writes the warning through a logging library. Another sends it to a hosted
logging service. The code that reports the warning uses the same call for both.

#### Acceptance criteria

- With one planned provider implemented, run a shared operation with its adapter
  and with a test adapter. Verify that the same calling code works with both.
- For each supported provider, select its adapter and run the same shared
  operation. Verify the expected result at that provider and confirm that the
  calling code contains no provider-specific calls or branches.
