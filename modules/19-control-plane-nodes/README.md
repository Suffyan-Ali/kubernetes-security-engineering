# 19 · Control plane, kubelet, container runtime and host hardening

**Level:** Expert | **Suggested time:** 7 hours

## Concepts and subtopics

A self-managed cluster is responsible for all components: API server TLS, authz/Node/RBAC, admission, anonymous access scope, audit, etcd encryption; scheduler/controller-manager bind/secure ports, service-account signing keys and fine-grained client certs, HA and version skew; etcd mTLS/quorum/backup; kubelet authentication, webhook authorization, anonymous disabled, read-only port disabled, TLS certificate rotation and protected kubelet config; kube-proxy/CNI/CSI privilege; containerd/runc/CRI socket restricted; node OS hardening, vulnerability/patch management, minimal SSH and packages, firewall/security groups, kernel LSM, disk encryption, secure boot, time sync, systemd logs, egress, node IAM and metadata service. NodeRestriction limits kubelet mutations and protects labels with appropriate prefix when enabled; do not rely on arbitrary labels set by a compromised node. Restrict API server and kubelet endpoints (including nodes/proxy), never public etcd. Separate control plane and high-sensitivity workload nodes, maintain immutable replacement and tested drain/upgrade. Cloud managed control plane changes responsibility but worker nodes and workload controls remain yours.

## Files in this module

- `kubelet-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `node-review.md` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Read-only checks on the local node containers:
```bash
k get nodes -o wide
k get --raw='/readyz?verbose'
docker exec ks-lab-control-plane grep -E 'authorization-mode|enable-admission-plugins|anonymous-auth|audit-log-path|encryption-provider-config' /etc/kubernetes/manifests/kube-apiserver.yaml
docker exec ks-lab-worker sh -c 'grep -A8 -E "^authentication:|^authorization:|^readOnlyPort:|^rotateCertificates:" /var/lib/kubelet/config.yaml'
docker exec ks-lab-worker stat -c '%a %U %n' /var/lib/kubelet/config.yaml /run/containerd/containerd.sock
docker exec ks-lab-worker crictl ps
docker exec ks-lab-worker journalctl -u kubelet -n 30 --no-pager
```
Check effective config, not merely missing flag defaults. Expect webhook authz and restricted anonymous access in a kubeadm-built cluster; consult versioned defaults. Compare results to kubelet reference and CIS profile; some kind checks are intentionally not production compliant. Do not modify host or nested node configs.

For real advanced work build two Ubuntu VMs on a private virtual network using official kubeadm and containerd documentation, choose supported versions, host CIS baseline and secure API endpoint. In the VM, configure kubelet through tested versioned kubeadm config, validate server cert and RBAC, monitor kubelet journal, drain one worker at a time and replace/patch. The supplied kubelet reference is a partial configuration for review, not a complete live replacement.

## Controlled attack scenario, misconfiguration and remediation

Control endpoints or runtime socket exposed to untrusted identities can compromise workloads/nodes. Inventory access controls without connecting to unauthorized endpoints. Review a fictional policy granting nodes/proxy and deny by default. A hostPath socket mount must be rejected by PSA; only use server dry-run. Patch kernel/runtime security advisories using tested node replacement, not exploit demos.

## Troubleshooting

Node NotReady: check conditions, kubelet logs, CNI, disk/memory and certificates. Kubelet authz issues: inspect webhook and node/client identity, do not enable anonymous or read-only port. API unavailable: examine static pods, etcd, certs and recent change. If compromised, isolate and replace (not simply restart); preserve evidence.

## Industry use case and production recommendations

Managed node pools with immutable images, CIS-aligned OS controls, private/control plane ACLs, no broad node credentials, rotation, drift/patch SLAs, HA across zones and monitored upgrades. Use separate sensitive node pools and enforce protected labels via admission. Separate infrastructure agent identities and service accounts. Never grant broad nodes/proxy permissions as a monitoring shortcut.

## Interview and scenario-based Q&A

**Q1. Why is kubelet access sensitive?**  
It controls containers and may expose logs or execution; it has a privileged relationship with the node.

**Q2. What does NodeRestriction do?**  
Limits authenticated kubelet mutations, including protected node labels, when configured with appropriate authorizer.

**Q3. Why not directly edit static control plane manifests?**  
Changes cause restarts and outages, may conflict with kubeadm/managed lifecycle; use versioned staged config and rollback.

**Q4. Node compromised: should you just restart it?**  
No. Contain, preserve evidence, rotate affected credentials and replace from trusted image after scope assessment.

## Assignment and evidence

Write a control-plane and node baseline audit with observed vs desired state, evidence, severity, remediation owner and upgrade plan.

Document in `evidence/19-control-plane-nodes/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Keep the files and notes. Remove only lab-created resources if applicable; never apply this lesson to an existing workplace cluster.

## Further reading

- https://kubernetes.io/docs/concepts/security/security-checklist/
- https://kubernetes.io/docs/reference/access-authn-authz/kubelet-authn-authz/
- https://kubernetes.io/docs/reference/access-authn-authz/node/
- https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/
