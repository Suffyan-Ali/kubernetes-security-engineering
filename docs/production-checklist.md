# Production security acceptance checklist

Use this as a control catalog, not a claim of compliance. For every row record scope, owner, evidence, last test, status (pass/fail/not applicable/not tested), residual risk, and date for next review. Review every change, new tenant, new operator, and cluster upgrade.

## Governance and architecture
- [ ] Inventory clusters, Kubernetes distribution, versions, addons, APIs, workloads, critical data and owners.
- [ ] Threat model and classify trust tiers; distinguish hard and soft multi-tenancy and dedicated clusters.
- [ ] Document cloud provider/customer responsibilities; use separate accounts/environments and approved network boundaries.
- [ ] Apply supported version and patch SLAs; review vendor security advisories, known exploited vulnerabilities and change management.
- [ ] Device compliance for administrators, private access path, protected kubeconfigs and MFA; break-glass process audited and tested.
- [ ] Approve exception scope, risk, owner, compensating controls, and expiry. No permanent silent exemptions.

## Cluster and identity
- [ ] Private/restricted API endpoint; trusted TLS, certificate rotation and no insecure client skip.
- [ ] OIDC/federated human identity; short-lived access, separate automation identities, disable stale access.
- [ ] RBAC least privilege; no default admin for developers/app accounts; review wildcard, bind, escalate, impersonate, nodes/proxy, pods/exec, token/CSR and Secrets permissions.
- [ ] RoleBindings scoped to app/tenant; restrict namespace label and service account changes.
- [ ] Workload identity and audience-scoped rotating projected tokens; automount false for apps that don't need API.
- [ ] Enable intended authorizers, NodeRestriction, secure kubelet authentication and webhook authorization. Review service account issuer/signing key.
- [ ] etcd accessible only to approved components with TLS; encrypt sensitive API resources, KMS/keys and encrypted backup.
- [ ] Control plane HA/monitoring, restricted scheduler/controller ports, versioned settings, secure component credentials.
- [ ] Protected audit policy and collector; Secret/token bodies excluded; actor/status alerts and audit loss monitoring.

## Nodes and runtime
- [ ] Supported OS/kernel/containerd/runc/CRI, secure boot and disk encryption per risk.
- [ ] Restrict node access, SSH, cloud node roles and metadata; no arbitrary socket or path mounts.
- [ ] Kubelet and runtime sockets private; read-only ports off; certificate lifecycle tested.
- [ ] CNI/CSI/agents signed and reviewed for privileges, version and update.
- [ ] Nonroot/UID, drop capabilities, allowPrivilegeEscalation false, seccomp, read-only root and minimal writable mounts.
- [ ] PSA restricted in app namespaces; no broad exemptions; validate all init/sidecars/ephemeral containers.
- [ ] Reject privileged, hostNetwork/PID/IPC, unsafe sysctls, unrestricted hostPath, unapproved devices.
- [ ] AppArmor/SELinux policy where supported; sandboxed runtime or separate nodes/clusters for elevated risk.
- [ ] Protected labels and admission-governed placement, dedicated sensitive/system node pools; controlled GPU sharing.

## Application and network
- [ ] Namespaced quota, LimitRange, workload requests/limits, controlled PriorityClasses and availability strategy.
- [ ] Policy-enforcing CNI; ingress/egress default deny, authorized DNS, explicit flows including egress to cloud APIs.
- [ ] Positive and negative connection tests across namespaces and tenant boundaries; review overlapping policy rules.
- [ ] Gateway/Ingress class governance, private/public listener ownership, TLS verification, expiry monitoring, WAF/rate limiting if applicable.
- [ ] Authenticated upstream traffic and workload mTLS when necessary; no assumption that TLS termination covers all hops.
- [ ] Validate authorization at application object level, secure input/output/logs, prevent excessive inference/API abuse, app-specific security tests.
- [ ] Debug/port-forward/exec permissions tightly scoped, approved, time bound and audited.
- [ ] Secret access minimal; never commit live values; external manager, rotation, correct reload, encryption and logs redaction.
- [ ] Storage/PVC/Snapshot and reclaim policy reviewed; volume encryption and backup separately validated.

## Supply chain and admission
- [ ] Trusted registry, immutable digest promotion, limited push/pull credentials, private network and registry audit.
- [ ] Minimal nonroot images, pinned base/dependencies, no credentials in layers, scan rebuild/redeploy at fix.
- [ ] SBOM, trustworthy signature and provenance verification, approved issuers/identities and required attestations.
- [ ] CI runner isolation, secret scanning, SAST/SCA/IaC scan, least permissions, pinned verified action/release revisions, protected branches.
- [ ] Validate manifests and Helm render; CRD compatibility, server dry-run, expected-positive and expected-negative policy tests.
- [ ] CEL/Kyverno/Gatekeeper as needed; scoped binding, audit-first and staged enforcement, safe fail-closed behavior and rollback.
- [ ] Review webhook TLS, timeout, availability, exemptions, mutations and scope; CRD/controller/APIService RBAC, schema, trust and upgrade lifecycle.
- [ ] GitOps repository/destination/project restrictions, drift monitoring, release promotion and rollback testing.

## Detection, incident response and continuity
- [ ] Runtime security sensor compatible with kernel; detection rules and known benign trigger tests; event-loss coverage.
- [ ] Central log/metric/network/cloud identity signals; SIEM correlation, access segregation, timestamps, retention and redaction.
- [ ] Alert routing, SOC triage, owner, runbook, response SLO; monitoring pipeline health independently observed.
- [ ] Incident tabletop for leaked credential, compromised Pod/node, risky image, unauthorized access; preserve evidence and contain.
- [ ] Practice targeted isolation, identity revocation/rotation, clean-image replacement, rollback and verification; no assumption default-deny overrides all allow rules.
- [ ] etcd snapshots, application/PVC and external data backups, independent key access, immutable/offsite copies; RPO/RTO tests.
- [ ] Restore into isolated environment, validates integrity and workload, not just snapshot command success.
- [ ] Canary upgrades, policy/network/RBAC regressions and availability testing.
- [ ] CIS/provider benchmark applicability and continuous risk remediation; independent review and no scanner-only compliance claim.

Official baseline: https://kubernetes.io/docs/concepts/security/security-checklist/
