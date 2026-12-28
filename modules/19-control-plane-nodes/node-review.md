# Node hardening review
- OS version, boot integrity, kernel/runtime versions, patch SLA
- SSH/key access, security groups/firewall, private API/etcd/kubelet
- Node and cloud IAM, metadata service isolation, credential rotation
- Runtime socket owner/mode; kubelet authn/authz/cert rotation
- CNI/CSI/DaemonSet privileges; kernel AppArmor/SELinux/seccomp
- Local data encryption, log forwarding, NTP, monitoring, recovery
- Node drain, replacement test, upgrade compatibility, rollback
