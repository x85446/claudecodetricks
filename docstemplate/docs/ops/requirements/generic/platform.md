# Platform requirements

Platform requirements identify what an environment runs on. Each selection
activates the operations requirements that depend on it.

## Orchestration

### Container orchestrators

<span style="color: #D97706; font-weight: bold;">ops-platform-orchestrator-001</span>

#### Iterations

| Full requirement ID | Meaning | Default |
| --- | --- | --- |
| `ops-platform-orchestrator-001-k3s` | k3s | No |
| `ops-platform-orchestrator-001-k8s` | Another conformant Kubernetes distribution | No |

Default: no choices selected.

Selection: multiple choices; minimum 0, maximum 2.

#### Definition

The selected choices must identify every container orchestrator that the
environment runs workloads on. The empty default selects none: the environment
runs no cluster, and every requirement that depends on an orchestrator is
inactive.

Select `k3s` when the environment runs a k3s cluster. Select `k8s` when it runs
a cluster of any other conformant Kubernetes distribution, managed or
self-hosted. An environment that runs both kinds selects both. Selecting an
orchestrator records a fact about the environment; it does not require the
environment to add a cluster.

#### Acceptance criteria

- Resolve no explicit choice; no orchestrator is selected, and every requirement that depends on one is inactive.
- Compare the selected orchestrators with the clusters that the environment's charts, manifests and provisioning scripts create; they agree.
- Select `k3s` alone; a requirement that depends only on `k8s` is inactive.

#### Selection

```yaml
type: multiple
minimum: 0
default: []
choices:
  k3s:
    label: k3s
  k8s:
    label: Another conformant Kubernetes distribution
```
