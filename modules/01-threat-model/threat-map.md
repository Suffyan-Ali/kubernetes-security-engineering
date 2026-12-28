# Example trust map
User/CI -> TLS/auth/RBAC/admission -> API server -> encrypted etcd
API server -> authenticated kubelet -> runtime -> Pod / kernel
Pod -> CNI policy -> Pod/service -> external network
Build -> registry -> admission -> runtime -> audit/SIEM
Assets: identity, keys, workload data, image integrity, availability.
Record allowed paths, threats, owners and verification at every boundary.
