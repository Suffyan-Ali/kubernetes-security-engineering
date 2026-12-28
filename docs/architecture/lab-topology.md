# Lab topology

[Architecture index](README.md)

```mermaid
flowchart TB
  subgraph Ubuntu[Ubuntu workstation]
    K[Guarded kubectl client]
    P[Private lab kubeconfig and encryption key]
    subgraph Kind[Disposable kind cluster]
      subgraph CP[Control-plane node container]
        API[API server: TLS, RBAC, admission]
        AUDIT[Metadata audit log]
        ETCD[etcd: encrypted Secret records]
        CTRL[Controllers and scheduler]
      end
      subgraph Worker[Worker node container]
        R[containerd and kubelet]
        APP[Restricted web workload]
        YES[Approved client]
        NO[Unapproved client]
      end
      CNI[Calico policy enforcement]
      DNS[CoreDNS]
    end
  end
  P --> K
  K -->|Loopback API endpoint| API
  API --> ETCD
  API --> AUDIT
  CTRL <-->|Watch and update API objects| API
  R <-->|Watch assignments and report status| API
  R --> APP
  YES --> CNI
  NO --> CNI
  CNI -->|Approved TCP 8080 only| APP
  CNI -->|Explicit DNS rules| DNS
```

The containerized nodes share the workstation kernel. This topology is a reproducible learning environment and does not provide independent machine isolation or production high availability. The encryption key is generated locally, excluded from Git, and never printed. Calico and CoreDNS must be ready before tests can assert traffic behavior.

The GitHub integration workflow creates the same disposable topology on an ephemeral runner. It does not provision paid cloud resources or use a production kubeconfig.
