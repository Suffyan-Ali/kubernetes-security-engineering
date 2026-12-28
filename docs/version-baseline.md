# Reviewed version baseline

Review date: 2026-12-28. This is a reproducibility baseline. Review current advisories and support windows before deploying any component.

| Component | Version | Evidence |
|---|---|---|
| kind | v0.33.0 | [Official release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) |
| Kubernetes | v1.36.4 | Node image and digest listed in the kind release |
| kubectl | v1.36.4 | Same client/server minor; [installation guidance](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/) |
| Calico | v3.33.1 | [Release](https://github.com/projectcalico/calico/releases/tag/v3.33.1), [compatibility](https://docs.tigera.io/calico/latest/getting-started/kubernetes/requirements) |
| kubeadm configuration | v1beta4 | Used by kind for Kubernetes 1.36+; [transition notes](https://github.com/kubernetes-sigs/kind/releases/tag/v0.32.0) |
| GitHub checkout action | v4 reference resolved to full commit SHA | `11d5960a326750d5838078e36cf38b85af677262`; verified from upstream public GitHub API |

Exact node image:

```text
kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed
```

[Source checksums](../cluster/source-checksums.sha256) pin the reviewed Calico CRD bundle and operator manifest bytes. The Kubernetes 1.36 baseline uses `v3_projectcalico_org.yaml`; earlier minors may require a different CRD bundle. The selected `Installation` enables CNI/policy without the optional upstream observability UI resources. See [Calico kind installation](https://docs.tigera.io/calico/latest/getting-started/kubernetes/kind).

The main examples use a convenience BusyBox tag for interactive instruction. [Module 13](../modules/13-image-security/README.md) demonstrates digest resolution and scanning, and [module 14](../modules/14-signing-provenance/README.md) explains signing and trust. An unverified tag is not presented as production artifact assurance.
