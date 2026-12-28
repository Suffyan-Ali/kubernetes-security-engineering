# Architecture and security boundaries

[Repository](../../README.md) · [Lab topology](lab-topology.md) · [API request controls](api-request-controls.md) · [Artifact delivery](artifact-delivery.md) · [Incident response](incident-response.md)

The main track runs one control-plane node and one worker in kind on Ubuntu. The alternative Hindi track uses its own Minikube profile and state. They share learning objectives while preserving different setup instructions.

| Boundary | Control demonstrated | Evidence |
|---|---|---|
| Workstation → Kubernetes API | Separate kubeconfig, TLS, scoped caller | Context guard, certificate and authorization tests |
| Request → stored state | RBAC, PSA, CEL, audit | Authorized operation and rejected dry-run |
| API server → etcd | Encryption configuration and restricted endpoint | Synthetic encrypted record prefix |
| Container → host | Nonroot, seccomp, capability drop, limited filesystem | Process flags and denied write |
| Client → service | CNI policy and explicit DNS/HTTP rules | Healthy approved path plus blocked unapproved path |
| Build → release | Scan, SBOM, signature and provenance concepts | Offline signature demonstration and release checklist |
| Event → response | Audit/runtime correlation and containment | Synthetic incident timeline and recovery checks |

Mermaid sources are embedded in these Markdown files so GitHub can render them and reviewers can edit the diagrams. The [foundation diagrams](../../supplemental/foundations/diagrams/README.md) explain reconciliation and request lifecycle separately.

Sources: [Kubernetes security](https://kubernetes.io/docs/concepts/security/), [architecture](https://kubernetes.io/docs/concepts/architecture/), [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/).
