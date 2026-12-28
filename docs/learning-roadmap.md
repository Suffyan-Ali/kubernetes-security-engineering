# Kubernetes Security Engineering — Ubuntu lab

A structured, practical curriculum for a Linux administrator moving toward Kubernetes platform/security engineering. From foundations to expert design, including production AI/GPU workloads. Written in English, with a lab-first approach and direct verification criteria.

## Start here

1. Clone the repository into `~/Projects/kubernetes-security-engineering` using the root README instructions.
2. Read [Module 00](../modules/00-ubuntu-lab/README.md). Install required tools, inspect bootstrap, and create a separate kind lab with Calico, audit and API Secret encryption.
3. Run one module at a time. Read its README and files, predict what the command should do, perform the step, verify both permitted and prohibited behavior, troubleshoot, record evidence, then clean up. Never run `kubectl apply -R -f modules/` or apply an entire lesson directory: it contains negative and reference-only examples.
4. Work from the project root. Use the provided `k` wrapper rather than default kubectl:
   ```bash
   cd "$HOME/Projects/kubernetes-security-engineering"
   export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"
   scripts/lab-status
   ```
5. Complete the final capstone and rehearse the security decisions without reciting memorized definitions.

**Safety scope:** Use your own isolated laptop VM/lab cluster only. Synthetic secrets and local dummy services only; no public scanning, exploit payload, credential extraction or escape. Negative manifests are server-side dry-run only; reference manifests are not deployment recipes until prerequisites are installed and reviewed. Do not use real company data or credentials. Keep `.private/` excluded from Git. Optional cloud/GPU/mesh/KMS/runtime-sensor labs require a dedicated authorized sandbox and compatible hardware/versions. This is a learning project, not a production-certified configuration.

## Repository layout

```text
kubernetes-security-engineering/
├── README.md                    # this starting point
├── .gitignore                   # excludes private files/evidence
├── cluster/
│   ├── versions.env             # pinned reference versions
│   ├── kind-config.yaml.template
│   ├── audit-policy.yaml
│   └── calico-installation.yaml
├── scripts/                     # bootstrap, guarded k, verification, cleanup
├── modules/
│   ├── 00-ubuntu-lab/README.md
│   ├── 01-threat-model/
│   ├── ...
│   └── 28-capstone/
├── docs/                        # questions, checklist, troubleshooting, progress
├── templates/                   # lab report, risk, exception, incident, tool lock
├── evidence/                    # local redacted proof; ignored by Git
├── .github/workflows/            # offline and disposable-cluster validation
└── .private/                     # generated locally, excluded from Git
```

## Learning roadmap (29 modules • approximately 161 study hours)

Suggested schedule: 10 weeks at 15–17 hours/week or 15–20 weeks part-time. Your actual time depends on familiarity and troubleshooting. Prioritize native controls before installing optional tools.

| Week | Modules | Focus |
|---|---|---|
| 1 | 00–02 | Workstation, trust model, Linux primitives |
| 2 | 03–05 | TLS, RBAC, ServiceAccounts |
| 3 | 06–08 | Pod admission, hardened workloads, secrets/storage |
| 4 | 09–11 | etcd, network and TLS |
| 5 | 12–14 | CEL, images, SBOM, signing |
| 6 | 15–17 | CI/GitOps, runtime, audit |
| 7 | 18–20 | Observability, control plane/nodes, tenants |
| 8 | 21–23 | Compliance, incident response, recovery |
| 9 | 24–27 | Cloud, AI workloads, extensions, app security |
| 10 | 28 | Capstone, evidence review, interview mock |

| ID | Lesson (open its README) | Level | Hours |
|---:|---|---|---:|
| 0 | [Ubuntu workstation and isolated lab](../modules/00-ubuntu-lab/README.md) | Foundation | 4 |
| 1 | [Architecture, trust boundaries and threat modeling](../modules/01-threat-model/README.md) | Foundation | 4 |
| 2 | [Linux security, containers and kernel isolation](../modules/02-linux-security/README.md) | Foundation | 5 |
| 3 | [API server TLS, authentication and PKI](../modules/03-api-authentication/README.md) | Intermediate | 5 |
| 4 | [Authorization, RBAC and least privilege](../modules/04-rbac/README.md) | Intermediate | 6 |
| 5 | [ServiceAccounts, projected tokens and workload identity](../modules/05-workload-identity/README.md) | Intermediate | 4 |
| 6 | [Pod Security Standards and Admission (PSA)](../modules/06-pod-security/README.md) | Intermediate | 5 |
| 7 | [Secure deployment design and runtime isolation](../modules/07-workload-hardening/README.md) | Intermediate | 5 |
| 8 | [Secrets, ConfigMaps, persistent data and CSI security](../modules/08-secrets-storage/README.md) | Intermediate | 6 |
| 9 | [etcd security, key management and encryption at rest](../modules/09-etcd-encryption/README.md) | Advanced | 5 |
| 10 | [NetworkPolicy, CNI, DNS and lateral movement prevention](../modules/10-network-policy/README.md) | Intermediate | 6 |
| 11 | [Ingress, Gateway API, TLS and service-mesh security](../modules/11-ingress-tls/README.md) | Advanced | 5 |
| 12 | [Admission control, CEL, Kyverno and OPA Gatekeeper](../modules/12-admission-policy/README.md) | Advanced | 6 |
| 13 | [Image hardening, registries, vulnerabilities and SBOM](../modules/13-image-security/README.md) | Advanced | 6 |
| 14 | [Cryptographic signing, attestations and supply-chain trust](../modules/14-signing-provenance/README.md) | Advanced | 5 |
| 15 | [Secure CI/CD, GitOps and infrastructure as code](../modules/15-devsecops-gitops/README.md) | Advanced | 6 |
| 16 | [Runtime detection, Falco, eBPF and response engineering](../modules/16-runtime-security/README.md) | Advanced | 6 |
| 17 | [Kubernetes API auditing and evidence](../modules/17-api-audit/README.md) | Advanced | 5 |
| 18 | [Monitoring, logging, SIEM, security metrics and alerting](../modules/18-observability/README.md) | Advanced | 5 |
| 19 | [Control plane, kubelet, container runtime and host hardening](../modules/19-control-plane-nodes/README.md) | Expert | 7 |
| 20 | [Multi-tenancy, scheduling isolation, quotas and availability](../modules/20-multitenancy/README.md) | Advanced | 5 |
| 21 | [CIS benchmarks, posture management and continuous vulnerability management](../modules/21-compliance/README.md) | Expert | 6 |
| 22 | [Incident response, controlled attack scenarios and forensics](../modules/22-incident-response/README.md) | Expert | 6 |
| 23 | [Backup, disaster recovery, resilience and safe upgrades](../modules/23-backup-recovery/README.md) | Expert | 5 |
| 24 | [Managed Kubernetes security: AWS EKS, GKE and AKS](../modules/24-managed-cloud/README.md) | Expert | 7 |
| 25 | [AI/ML and GPU workload security on Kubernetes](../modules/25-ai-workload-security/README.md) | Expert | 6 |
| 26 | [CRDs, operators, API aggregation and extension security](../modules/26-api-extensions/README.md) | Expert | 5 |
| 27 | [Application security, secure debugging and security testing strategy](../modules/27-app-security-debug/README.md) | Expert | 5 |
| 28 | [Capstone: secure a production-style application platform](../modules/28-capstone/README.md) | Expert | 10 |

## How to study each lesson

- **Understand:** explain the asset, trust boundary, vulnerability and control in your own words.
- **Predict:** read every YAML field; run `k explain RESOURCE.FIELD`; identify expected admission decision and runtime behavior.
- **Implement:** apply only exact instructed files, one step at a time. Use `--dry-run=server` for new positive manifests when namespace/prerequisites exist. Never apply files named negative-dry-run-only or reference by glob.
- **Verify:** record allowed and denied outcomes, ready endpoints and reason. A timeout with all paths broken is not proof of isolation.
- **Troubleshoot:** isolate context → API authn/authz → admission → scheduling → runtime → network → dependencies → telemetry. Fix the smallest cause; rerun tests.
- **Document:** copy templates/lab-report.md to your module's evidence folder. Keep redacted evidence private; copy sanitized summary into your Git portfolio only after review.
- **Practice:** answer questions aloud, complete assignment, explain industry differences, identify remaining risk. Mark pass/fail/conditional/not-run in docs/progress.csv.

```bash
mkdir -p evidence/04-rbac
cp templates/lab-report.md evidence/04-rbac/report.md
# Edit with nano, vim or your editor.
nano evidence/04-rbac/report.md
git status --short
git check-ignore .private/kubeconfig
```

## Success gates

Foundation: explain request path, UID/capabilities, TLS and roles; complete smoke test. Intermediate: demonstrate identity denies, PSA rejection, Secret mount with no unnecessary API grant, CNI permitted/denied paths. Advanced: versioned admission, image scan/SBOM, artifact trust, audit/monitoring and incident drill. Expert: node/tenant controls, benchmark review and recovery, cloud/AI design, CRD/app security, independently reproducible capstone.

## Reference and operations

- [Production acceptance checklist](production-checklist.md)
- [Troubleshooting runbook](troubleshooting-runbook.md)
- [Tool map and official documentation](tools-reference.md)
- [Interview and scenario questions](interview-questions.md)
- [Progress tracker](progress.csv) and [Capstone scorecard](capstone-scorecard.csv)
- [Validation report](validation.md)
- Kubernetes Security: https://kubernetes.io/docs/concepts/security/
- Kubernetes Security Checklist: https://kubernetes.io/docs/concepts/security/security-checklist/

## Validation and limitations

The original package was statically checked. This repository adds guard regression tests, supplemental model tests, documentation checks and CI; see docs/validation.md for current results. The actual Kubernetes cluster was not started in the authoring environment (Docker/kind/kubectl unavailable). No live Kubernetes commands, Calico, Falco, scanner, cloud IAM or GPU tests were executed there. Expected outputs are acceptance criteria for your laptop, not claims of observed results. Pin/reference versions may age; review official compatibility/advisories before installation, and re-run validation after changes. Core exercises use a convenience busybox tag; the artifact module demonstrates digest resolution/signing and production requires approved scanned/signed immutable references. High-privilege and third-party optional tools need independent review.

## End of course
Archive sanitized evidence and retain report/manifest Git history. When finished with the entire environment, run `scripts/lab-down --delete-ks-lab`; this destroys the lab cluster, not other kind clusters. It does not remove the private key or kubeconfig; after confirming removal, securely archive or delete .private per your learning data retention needs.
