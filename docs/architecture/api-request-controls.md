# API request controls

[Architecture index](README.md)

## Accept or reject the requested state

```mermaid
sequenceDiagram
  participant K as kubectl
  participant API as API server
  participant E as etcd
  participant C as Controllers
  K->>API: TLS request with caller identity
  API->>API: Authenticate and authorize
  API->>API: Admission and object validation
  alt Request rejected
    API-->>K: Denial and reason
  else Accepted
    API->>E: Persist desired state
    API-->>K: Accepted object response
    API-->>C: Watch Deployment state
    C->>API: Reconcile ReplicaSet and Pod objects
    API->>E: Persist admitted generated objects
  end
  Note over API,E: Audit selected operations; encrypt configured stored resources
```

## Place and run the admitted workload

```mermaid
sequenceDiagram
  participant API as API server
  participant S as Scheduler
  participant N as Kubelet
  participant R as Container runtime
  API-->>S: Observe unscheduled Pod
  S->>API: Bind Pod to suitable node
  API-->>N: Observe assigned Pod
  N->>R: Prepare sandbox and start containers
  R-->>N: Runtime state
  N->>N: Evaluate probes
  N->>API: Report Pod status and readiness
  API-->>S: Updated cluster state
```

Controllers, scheduler and kubelet communicate through the API server; they do not read etcd directly in normal Kubernetes control flow. The diagrams divide an asynchronous, repeatedly reconciled system into two views. API acceptance does not prove that the workload becomes ready. Admission can reject a controller-created Pod after the Deployment itself was accepted. Tests therefore inspect ReplicaSet events and actual workload readiness.

Sources: [Admission](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/), [controllers](https://kubernetes.io/docs/concepts/architecture/controller/), [audit](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/).
