# Ingress requirements

Ingress requirements define how traffic from outside a cluster reaches the
workloads in it.

## Controller

### Ingress controller

<span style="color: #D97706; font-weight: bold;">ops-ingress-controller-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `ops-ingress-controller-001` | Ingress controller |

#### Definition

When an environment runs a Kubernetes cluster, Traefik must be the ingress
controller of that cluster. HTTP and HTTPS traffic from outside the cluster
must reach its workloads through Traefik. Another ingress controller must not
serve a route in the cluster.

A route may use the Kubernetes Ingress resource, the Gateway API or Traefik's
own route resources. The environment may install Traefik itself or use the
Traefik that the cluster's distribution packages.

#### Depends

Any:
- ops-platform-orchestrator-001-k3s
- ops-platform-orchestrator-001-k8s

#### Acceptance criteria

- Select no orchestrator; this requirement is inactive.
- Render the environment's charts and manifests; each cluster installs Traefik, or its distribution packages Traefik and the deployment leaves it enabled.
- Search the rendered charts and manifests for a route bound to another ingress controller; none exists.
- List the ingress controllers in a running cluster; Traefik is the only one.
- Request a published route from outside a running cluster; Traefik serves the response.
