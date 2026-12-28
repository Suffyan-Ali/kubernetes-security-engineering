# Kubernetes architecture and request flow

[Foundation labs](../README.md) · [Main security curriculum](../../../README.md)

The diagrams distinguish Kubernetes API operations from application traffic. Controllers and agents exchange API objects through the API server; the arrows do not imply direct access to etcd by every component.

## Control plane and worker node

```mermaid
flowchart TB
    client["kubectl / CI identity"] -->|"TLS request"| api["API server: authentication, authorization, admission"]
    api <-->|"Persist and read API state"| etcd[("etcd")]
    ctrl["Controllers"] <-->|"Watch / reconcile / write via API"| api
    sched["Scheduler"] <-->|"Watch pending Pods / bind"| api
    subgraph worker["Worker node"]
        kubelet["kubelet"] -->|"CRI"| runtime["Container runtime"]
        runtime --> pods["Pod processes"]
        cni["CNI networking and policy"] --> pods
    end
    kubelet <-->|"Watch assigned Pods / report status"| api
    user["Application caller"] --> gateway["Gateway or internal Service"]
    gateway -->|"Application network path"| pods
```

Only the API server reads and writes the authoritative Kubernetes API state in this simplified diagram. The runtime configures Pod networking through the selected implementation; CNI policy enforcement is a data-plane concern. In some distributions a network add-on replaces kube-proxy.

## From a Deployment write to a Ready Pod

### Accept, reconcile and schedule

The first diagram follows the desired state from the client request through the controller-created objects and node assignment.

```mermaid
sequenceDiagram
    participant U as kubectl
    participant A as API server
    participant E as etcd
    participant C as Deployment / ReplicaSet controllers
    participant S as Scheduler
    U->>A: Submit Deployment request over TLS
    A->>A: Authenticate, authorize, admit and validate
    A->>E: Persist accepted Deployment
    A-->>U: API response (not a readiness guarantee)
    A-->>C: Watch events / observed state
    C->>A: Reconcile ReplicaSet and Pod objects
    A->>E: Persist accepted objects
    A-->>S: Observe unscheduled Pod
    S->>A: Bind Pod to suitable node
    A->>E: Persist node assignment
```

### Start containers and observe readiness

The second diagram continues after node assignment. The kubelet observes the assigned Pod through the API server; the client's original request does not wait for these operations to finish.

```mermaid
sequenceDiagram
    participant K as kubelet
    participant R as Container runtime
    participant A as API server
    participant E as etcd
    participant U as kubectl
    A-->>K: Assigned Pod desired state
    K->>R: Prepare sandbox and start containers via CRI
    R-->>K: Runtime state
    K->>K: Evaluate startup / readiness probes
    K->>A: Report Pod status
    A->>E: Persist status
    U->>A: Observe rollout / Ready conditions
    A-->>U: Current observed state
```

The real system uses asynchronous watch/relist and repeated reconciliation, rather than one synchronous chain. Each subsequent resource write has its own API authorization and admission decisions. A successful Deployment request can therefore be followed by failed Pod admission, scheduling, image pull or readiness. EndpointSlice reconciliation and service data-plane updates are separate; verify DNS and application traffic as described in the architecture lab.

## Security checkpoints

| Boundary | Control or evidence |
|---|---|
| Client → API | TLS trust, identity, RBAC, audit |
| Requested workload → persisted object | PSA and admission policy; schema validity |
| API → etcd | Restricted access, mTLS, encryption configuration and recoverable backups |
| Pod → node/kernel | Security context, capabilities, seccomp, runtime and node hardening |
| Pod → service or external destination | Enforced NetworkPolicy, approved egress and application authorization |
| Desired state → evidence | Readiness, EndpointSlices, real allow/deny traffic and audit/runtime observations |

## Official references

- [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/)
- [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/)
- [Admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
