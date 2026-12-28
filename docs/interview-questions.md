# Interview and scenario workbook
116 curated questions and answers covering native Kubernetes and advanced security operations. Try answering first; reproduce the evidence for every practical question.

## 00 · Ubuntu workstation and isolated lab

**Q1. What is the difference between Docker, containerd, kind and Kubernetes?**  
Docker runs the outer node containers. containerd runs workloads inside those nodes. Kubernetes schedules and reconciles workloads; kind is a disposable Kubernetes cluster tool.

**Q2. Why separate kubeconfig?**  
To avoid sending privileged API operations to the wrong cluster and to isolate lab credentials.

**Q3. Why pin a node image digest?**  
It selects immutable content instead of relying on a mutable tag; authenticity and scanning still matter.

**Q4. Nodes are NotReady right after creation. Is this a breach?**  
Not necessarily. With default CNI disabled, nodes require a working CNI. Check conditions, operator logs, routes and events.

## 01 · Architecture, trust boundaries and threat modeling

**Q5. What does etcd store?**  
Kubernetes API state, including Secret objects. Protect endpoint, credentials, storage and backups.

**Q6. Authentication vs authorization vs admission?**  
Identity, access decision, and object validation/mutation respectively.

**Q7. Is namespace isolation sufficient for hostile tenants?**  
No. Shared nodes, API, identities, storage, and network need additional controls; use separate clusters for strong isolation.

**Q8. An API request is authenticated but denied. Where investigate?**  
Check authorization first; if authorized but rejected, inspect admission policy and schema errors.

## 02 · Linux security, containers and kernel isolation

**Q9. What separates processes in containers?**  
Namespaces partition visibility; cgroups govern resource usage. Capabilities, seccomp, DAC and LSMs constrain operations.

**Q10. Why drop all capabilities?**  
It reduces kernel privileges beyond merely using a nonroot user.

**Q11. Why seccomp?**  
It filters syscalls. It is not a network firewall or a substitute for patching.

**Q12. A read-only container cannot write a cache. What fix?**  
Mount a bounded writable emptyDir at the required location; retain read-only root and nonroot identity.

## 03 · API server TLS, authentication and PKI

**Q13. 401 versus 403?**  
401 generally means authentication failed or missing; 403 means the identified caller is not authorized or an admission decision forbids the action.

**Q14. What is an OIDC ID token?**  
A signed identity assertion with issuer, audience, expiry and claims verified against configured trust.

**Q15. What is in a kubeconfig?**  
Named clusters, users and contexts; credentials may include certificates, tokens or exec references.

**Q16. TLS error after certificate rotation. What now?**  
Check clocks, chains, SANs and trusted CA rollout. Do not disable certificate verification.

## 04 · Authorization, RBAC and least privilege

**Q17. Role vs ClusterRole?**  
Role is scoped to one namespace; ClusterRole defines reusable or cluster-level permissions. Binding determines where namespaced permissions apply.

**Q18. Does RBAC have deny rules?**  
No; permissions aggregate across bindings. Remove excessive grants.

**Q19. Why are list and watch Secrets sensitive?**  
They return Secret objects, including values, rather than only names.

**Q20. Your deployment needs read access to one ConfigMap. How design?**  
Use a namespace Role with get on configmaps and resourceNames if applicable; bind to one ServiceAccount; test allow/deny.

## 05 · ServiceAccounts, projected tokens and workload identity

**Q21. Is a ServiceAccount token automatically cluster-admin?**  
No. It authenticates an identity; RBAC and external IAM determine privileges.

**Q22. Why set audience?**  
It limits intended token consumers; the receiving service must verify it.

**Q23. What changes with identity federation?**  
Workload authenticates with its own short-lived identity and exchanges it for scoped cloud credentials.

**Q24. App uses an expired token after hours. Fix?**  
Read the rotating projected token dynamically; inspect expiry/clock and audience without logging it.

## 06 · Pod Security Standards and Admission (PSA)

**Q25. What is the difference between PSS and PSA?**  
PSS defines security standards; PSA enforces, audits and warns using namespace labels.

**Q26. Why not use PodSecurityPolicy?**  
It was removed; PSA and supported admission mechanisms replace that approach.

**Q27. Does restricted enforce resource limits?**  
No; quotas/LimitRanges and custom admission complement PSA.

**Q28. Deployment is accepted but Pods rejected. Where look?**  
ReplicaSet events reveal Pod-level admission errors; modify Pod template and retry.

## 07 · Secure deployment design and runtime isolation

**Q29. What does allowPrivilegeEscalation=false do?**  
Requests no_new_privs, limiting a process gaining more privilege through exec.

**Q30. Read-only root versus Secret volume?**  
Root filesystem protection does not prohibit separately mounted volumes; scope and protect them.

**Q31. What is RuntimeClass?**  
An API choice for runtime handler and scheduling/overhead; the node runtime must support it.

**Q32. Why does nonroot app fail to write a mounted directory?**  
Ownership or mount policy mismatch. Align UID/GID/fsGroup or provision permissions rather than run as root.

## 08 · Secrets, ConfigMaps, persistent data and CSI security

**Q33. Base64 vs encryption?**  
Encoding is reversible without a key; encryption requires authorized decryption key.

**Q34. Does encryption at rest block kubectl get Secret?**  
No. Authorized API requests return decrypted content.

**Q35. External Secrets vs CSI?**  
An operator commonly syncs to native Secrets; CSI can mount external values into a Pod. Choose based on app and trust model.

**Q36. A rotated secret seems unchanged. What check?**  
Mount update delay/subPath behavior, app reload, cached credentials, env variable restart and provider status.

## 09 · etcd security, key management and encryption at rest

**Q37. What is envelope encryption?**  
Encrypt resource data using data keys and protect data keys using external key-encryption keys.

**Q38. Does changing provider encrypt old objects automatically?**  
No; existing stored records must be rewritten according to a controlled migration.

**Q39. Why keep old keys temporarily?**  
They are required to decrypt records written before rotation until migration and recovery compatibility are verified.

**Q40. API-server fails to read Secrets after rotation. What first?**  
Stop further changes, check provider ordering and keys, restore valid decrypt configuration, and validate in staging.

## 10 · NetworkPolicy, CNI, DNS and lateral movement prevention

**Q41. Do NetworkPolicies work without a supporting CNI?**  
No. Verify dataplane behavior, not just YAML acceptance.

**Q42. Ingress vs egress?**  
Ingress controls inbound flows to selected Pods; egress controls outbound flows from selected Pods.

**Q43. Why allow DNS separately?**  
Default-deny egress blocks DNS; permit approved resolver TCP and UDP 53 only.

**Q44. Both clients time out after applying allow rules. What check?**  
CNI, endpoints, DNS, port, label selectors and both source egress/destination ingress policy.

## 11 · Ingress, Gateway API, TLS and service-mesh security

**Q45. Ingress vs Ingress controller?**  
Ingress describes routes; the controller implements them. Gateway API provides more explicit role separation and route attachment.

**Q46. TLS vs mTLS?**  
TLS authenticates server with trusted cert; mTLS validates client identity as well.

**Q47. What causes x509 hostname mismatch?**  
The requested hostname does not match a valid SAN in server certificate.

**Q48. Ingress TLS works but backend is plaintext. Is it end-to-end encrypted?**  
No. Add authenticated upstream TLS or service-mesh mTLS and verify each hop.

## 12 · Admission control, CEL, Kyverno and OPA Gatekeeper

**Q49. ValidatingAdmissionPolicy versus webhook?**  
VAP runs CEL in-process. Webhook calls an external service that may support richer validation/mutation but adds operational dependencies.

**Q50. Does admission fix running objects?**  
No; audit/report existing objects and reconcile or redeploy safely.

**Q51. What is failurePolicy?**  
Controls treatment of admission evaluation or webhook failure; Fail favors enforcement and requires availability planning.

**Q52. Developer can create Pods but missing-label request denied. Why?**  
RBAC only authorizes; admission validates schema and policy requirements.

## 13 · Image hardening, registries, vulnerabilities and SBOM

**Q53. Digest versus tag?**  
A digest identifies image manifest content; tag can point at different content over time.

**Q54. What does SBOM show?**  
Inventory of packages/components and metadata; not proof all vulnerabilities are absent.

**Q55. How prioritize critical CVE?**  
Assess fix, known exploitation, reachability, exposure and asset importance; patch or mitigate with time-bound exception.

**Q56. Trivy returns no results because database failed. Can pipeline pass?**  
No. Treat scan errors as failures and verify fresh database and successful execution.

## 14 · Cryptographic signing, attestations and supply-chain trust

**Q57. Can signed vulnerable images be unsafe?**  
Yes. Signing verifies integrity/identity, not absence of known or unknown flaws.

**Q58. What is an attestation?**  
A signed structured claim about an artifact, e.g. provenance or SBOM.

**Q59. Why require OIDC issuer and identity?**  
A valid signature by an unapproved identity is not sufficient; policy needs the expected issuer/subject.

**Q60. An image digest verifies but its tag changes. Is it the same artifact?**  
The verified digest is stable. Deploy that digest, not a newly resolved tag.

## 15 · Secure CI/CD, GitOps and infrastructure as code

**Q61. What is shift-left security?**  
Identify and prevent defects before deployment, while still monitoring actual running systems.

**Q62. Why pin GitHub Actions SHAs?**  
Tags can change; verified commit SHA makes the workflow dependency immutable for review.

**Q63. What does GitOps drift indicate?**  
Live desired state mismatch; determine approved change or unauthorized change before reconciliation.

**Q64. A PR needs a secret to build. How design?**  
Do not expose privileged secrets to untrusted PR; use scoped build identity and secrets only on approved trusted workflows.

## 16 · Runtime detection, Falco, eBPF and response engineering

**Q65. Falco vs PSA?**  
PSA rejects unsafe Pod specs at admission; Falco observes runtime behavior and alerts.

**Q66. What is eBPF used for here?**  
Kernel-level telemetry or enforcement without modifying each app; support and safety depend on kernel/runtime.

**Q67. A shell alert fired in production. What now?**  
Validate actor and context, correlate audit/runtime/network telemetry, preserve evidence, contain as warranted.

**Q68. No alerts during a known test. Is the cluster safe?**  
No. Verify sensor coverage, rule logic, event ingestion, driver and trigger; absence is not proof.

## 17 · Kubernetes API auditing and evidence

**Q69. Metadata vs RequestResponse?**  
Metadata records request context without bodies; RequestResponse includes request and response bodies where applicable and can expose sensitive data.

**Q70. What does audit 403 mean?**  
An operation was forbidden, due to authz or admission depending on decision; investigate context.

**Q71. Audit and Falco difference?**  
Audit records API activity; Falco observes runtime process/syscall events.

**Q72. Why correlate impersonatedUser?**  
Audit user may be the original authenticated admin while impersonatedUser records effective identity used for permission checks.

## 18 · Monitoring, logging, SIEM, security metrics and alerting

**Q73. Audit log vs Event?**  
Audit log records selected API operations; Events are short-lived controller/workload observations.

**Q74. Prometheus vs SIEM?**  
Prometheus collects time-series metrics; SIEM correlates security event streams for detection and investigation.

**Q75. Why is high 403 ratio ambiguous?**  
It can be misconfigured app, deployment, or malicious attempts; enrich with identity and intent.

**Q76. A dashboard suddenly shows zero events. Is system safe?**  
First check pipeline health, lag, scrape and sensor availability.

## 19 · Control plane, kubelet, container runtime and host hardening

**Q77. Why is kubelet access sensitive?**  
It controls containers and may expose logs or execution; it has a privileged relationship with the node.

**Q78. What does NodeRestriction do?**  
Limits authenticated kubelet mutations, including protected node labels, when configured with appropriate authorizer.

**Q79. Why not directly edit static control plane manifests?**  
Changes cause restarts and outages, may conflict with kubeadm/managed lifecycle; use versioned staged config and rollback.

**Q80. Node compromised: should you just restart it?**  
No. Contain, preserve evidence, rotate affected credentials and replace from trusted image after scope assessment.

## 20 · Multi-tenancy, scheduling isolation, quotas and availability

**Q81. Quota vs LimitRange?**  
Quota caps totals/counts in namespace; LimitRange defaults or constrains individual resource values.

**Q82. Can taints isolate an untrusted tenant alone?**  
No; tenant may add tolerations if authorized; use admission and stronger isolation boundaries.

**Q83. What is APF?**  
API Priority and Fairness classifies/queues requests to protect API capacity.

**Q84. Production Pod Pending despite available CPU. What else?**  
Memory, GPUs, PVC/zone, taints, affinity, topology and quota; inspect scheduling events.

## 21 · CIS benchmarks, posture management and continuous vulnerability management

**Q85. What is CIS Benchmark?**  
A scoped configuration-hardening checklist for a technology/profile, not a guarantee of security.

**Q86. Does kube-bench pass mean compliant?**  
No. It checks applicable controls; organizations need broader evidence, ownership, risk and governance.

**Q87. How handle a nonapplicable finding?**  
Record benchmark version, applicability rationale, supporting evidence, reviewer and review date.

**Q88. Critical runtime CVE, no fix yet. What do?**  
Assess exposure, isolate/mitigate, monitor, time-bound exception and patch/rebuild once fixed; follow incident procedure if exploited.

## 22 · Incident response, controlled attack scenarios and forensics

**Q89. What is first action after an alert?**  
Validate and scope, preserve evidence, assess severity, contain based on ongoing impact; follow authorized incident procedure.

**Q90. Why not delete Pod immediately?**  
May lose volatile evidence and obscure cause; balance evidence with immediate containment needs.

**Q91. Does deny-all override another NetworkPolicy allow?**  
No, standard policies are additive. Review all allowed flows or use appropriate stronger isolation.

**Q92. Node compromise suspected. Recovery?**  
Isolate node, preserve evidence, revoke/rotate affected identities and replace from trusted image; verify no lateral impact.

## 23 · Backup, disaster recovery, resilience and safe upgrades

**Q93. Does etcd snapshot include PVC data?**  
No, it captures API state; back up volume/application data separately.

**Q94. RPO vs RTO?**  
RPO is tolerable data loss interval; RTO is tolerable restoration time.

**Q95. Why restore into isolated environment?**  
Validate integrity without overwriting live state or causing identity/split-brain issues.

**Q96. Backup encrypted but key lost. Can recover?**  
Not without appropriate decryption material; secure independent backup of key lifecycle is essential.

## 24 · Managed Kubernetes security: AWS EKS, GKE and AKS

**Q97. IAM vs RBAC in EKS?**  
IAM authenticates or grants AWS permissions; access entries and Kubernetes authorization govern Kubernetes API access; workload IAM governs cloud APIs.

**Q98. Why workload identity?**  
Short-lived scoped cloud credentials replace static secrets and broad node roles.

**Q99. Does provider secure workload YAML?**  
No. Customer generally owns application RBAC, network, Secrets and admission.

**Q100. Private endpoint prevents all attacks?**  
No. It reduces exposure but compromised identities/workloads and supply-chain risks remain.

## 25 · AI/ML and GPU workload security on Kubernetes

**Q101. Does GPU scheduling guarantee security isolation?**  
No. Device allocation is not complete security isolation; sharing mode, drivers, nodes and tenancy matter.

**Q102. Why sign model artifacts?**  
To verify provenance and integrity before loading; also validate file format and trusted source.

**Q103. How prevent AI workloads accessing all data buckets?**  
Dedicated workload identity with scoped cloud permissions and dataset policy, plus network restrictions and audit.

**Q104. Inference Pod Pending even with GPU quota?**  
Quota allows reservation, not actual GPU availability. Check device plugin, allocatable, placement and request.

## 26 · CRDs, operators, API aggregation and extension security

**Q105. CRD versus operator?**  
CRD defines an API type; a controller/operator watches resources and performs reconciliation.

**Q106. Why review an operator with one namespace install?**  
It may still request ClusterRoles or watch all namespaces and create cluster-scoped resources.

**Q107. Are custom resources automatically encrypted with Secret config?**  
No; configure encryption for relevant resource groups if they store confidential data.

**Q108. Why is schema validation not sufficient?**  
Controller code can act on fields and create resources; authorize, validate semantics and constrain its downstream permissions.

## 27 · Application security, secure debugging and security testing strategy

**Q109. Does Kubernetes RBAC prevent app broken object-level authorization?**  
No; it authorizes Kubernetes API resources, not domain objects handled by your app.

**Q110. Why can port-forward be sensitive?**  
It provides an API-mediated path to an internal workload, potentially bypassing normal ingress controls.

**Q111. What tests are needed besides static scans?**  
Authz/unit/integration tests, staged admission/network checks, appropriate DAST and runtime/monitoring validation.

**Q112. App logs contain tokens. What response?**  
Restrict access, preserve needed evidence, rotate affected credentials, fix redaction and investigate exposure.

## 28 · Capstone: secure a production-style application platform

**Q113. What is defense in depth here?**  
Independent identity, Pod, network, artifact, monitoring and recovery controls address different failure modes.

**Q114. Can a cluster be secure just because tests pass?**  
No; tests cover defined properties at one time. Continuous controls, threat review and independent assessment remain needed.

**Q115. What are three highest-risk exceptions?**  
Depends on threat model; broadly unbounded admin credentials, privileged workloads/runtime socket mounts and unrestricted sensitive egress deserve careful scrutiny.

**Q116. How prove readiness to a hiring manager?**  
Show reproducible manifests, versioned design, allow/deny evidence, remediation and explanation of residual risk and production differences.
