# Kubernetes Security Engineering

**A practical engineering portfolio and progressive security curriculum by [Suffyan Ali](https://github.com/Suffyan-Ali).**

[![Validate curriculum](https://github.com/Suffyan-Ali/kubernetes-security-engineering/actions/workflows/validate.yml/badge.svg)](https://github.com/Suffyan-Ali/kubernetes-security-engineering/actions/workflows/validate.yml)

Build an isolated Ubuntu lab, secure its identities and workloads, prove which operations are allowed or denied, and document the decisions behind every control. This repository brings together **29 primary modules**, **12 supporting Hindi lessons**, architecture and API lifecycle exercises, interview workbooks, operational runbooks and a security capstone.

The work emphasizes observable results: a healthy approved request, a specifically rejected unauthorized request, and enough evidence to explain both. Production recommendations distinguish native Kubernetes controls from optional cloud, policy, runtime and supply-chain integrations.

## Contents

- [Start on Ubuntu](#start-on-ubuntu)
- [What this project demonstrates](#what-this-project-demonstrates)
- [Curriculum](#curriculum)
- [How to work through a lesson](#how-to-work-through-a-lesson)
- [Architecture and repository structure](#architecture-and-repository-structure)
- [Testing and evidence](#testing-and-evidence)
- [Supporting resources](#supporting-resources)
- [Production scope and limitations](#production-scope-and-limitations)
- [Contributing and reuse](#contributing-and-reuse)

## Start on Ubuntu

### 1. Create your project directory

Use **`kubernetes-security-engineering`** as the main folder name. A local checkout preserves the same organization as GitHub:

```bash
sudo apt update
sudo apt install -y git make python3 python3-yaml
mkdir -p "$HOME/Projects"
git clone https://github.com/Suffyan-Ali/kubernetes-security-engineering.git "$HOME/Projects/kubernetes-security-engineering"
cd "$HOME/Projects/kubernetes-security-engineering"
make verify
```

The offline checks need no cluster, cloud account or GPU. They exercise the guard scripts and educational application models, inspect YAML, parse shell examples and check local documentation navigation. Read the [validation report](docs/validation.md) for their scope.

### 2. Prepare the isolated cluster

Follow [Module 00: Ubuntu lab setup](modules/00-ubuntu-lab/README.md) in order. It covers supported Ubuntu prerequisites, Docker installation, client downloads, checksums, cluster creation, Calico, API auditing, Secret encryption, readiness and cleanup.

Plan for **4 CPU cores, 12–16 GB RAM and 40 GB free disk** as a lab capacity estimate. Optional tools increase these requirements. Ubuntu 22.04/24.04 LTS are the documented starting points; verify upstream support when using a newer release. Docker access gives substantial host privileges, so a disposable VM is preferable for isolation experiments.

The primary lab pins kind, a Kubernetes node image digest, kubectl and Calico. See the [reviewed version baseline](docs/version-baseline.md). After installing prerequisites and reviewing the exact scripts and upstream manifests, the main sequence is:

```bash
export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"
scripts/lab-up
scripts/fetch-calico
# Inspect the downloaded Calico manifests as explained in Module 00.
scripts/install-calico --reviewed
scripts/lab-status
```

The `k` wrapper selects the project-local kubeconfig and `kind-ks-lab` context. Generated keys and configuration stay in `.private/`, which Git ignores. Bootstrap refuses to overwrite an existing cluster or encryption key.

**Apply only the files named by each lesson.** Never recursively apply `modules/`: it contains intentionally rejected dry-run fixtures and reference examples that require additional components.

### 3. Begin the curriculum

Read [the study roadmap](docs/learning-roadmap.md), complete the smoke test, then move through the modules in order. The suggested plan totals approximately **161 study hours**; use it as an estimate and spend extra time on failed verification or unfamiliar Linux concepts.

## What this project demonstrates

| Engineering area | Implementations and evidence |
|---|---|
| Identity and access | TLS trust, authentication, narrow RBAC, projected ServiceAccount tokens, positive and negative permission checks |
| Workload isolation | Pod Security Admission, non-root execution, capability reduction, seccomp, read-only filesystems and resource budgets |
| Network boundaries | Enforced Calico NetworkPolicy, explicit DNS rules, healthy approved HTTP requests and denied unapproved paths |
| Data protection | Secret handling, encrypted synthetic etcd records, storage review, key lifecycle and recovery planning |
| Admission and delivery | CEL policy, image/SBOM review, signing concepts, GitOps trust boundaries and constrained CI permissions |
| Detection and operations | Metadata audit events, synthetic runtime signals, triage, containment, troubleshooting and recovery evidence |
| Platform design | Node hardening, tenancy, EKS/GKE/AKS design, extensions, application authorization and AI/GPU workload controls |

## Curriculum

Every primary module includes concepts, files, commands, verification criteria, misconfiguration analysis, troubleshooting, industry use cases, questions, assignments and cleanup or rollback guidance. Some advanced integrations are explicitly conditional or design exercises, rather than preinstalled services.

| Module | Topic | Level | Suggested hours |
|---|---|---|---:|
| 00 | [Ubuntu workstation and isolated lab](modules/00-ubuntu-lab/README.md) | Foundation | 4 |
| 01 | [Architecture, trust boundaries and threat modeling](modules/01-threat-model/README.md) | Foundation | 4 |
| 02 | [Linux security, containers and kernel isolation](modules/02-linux-security/README.md) | Foundation | 5 |
| 03 | [API server TLS, authentication and PKI](modules/03-api-authentication/README.md) | Intermediate | 5 |
| 04 | [Authorization, RBAC and least privilege](modules/04-rbac/README.md) | Intermediate | 6 |
| 05 | [ServiceAccounts, projected tokens and workload identity](modules/05-workload-identity/README.md) | Intermediate | 4 |
| 06 | [Pod Security Standards and Admission (PSA)](modules/06-pod-security/README.md) | Intermediate | 5 |
| 07 | [Secure deployment design and runtime isolation](modules/07-workload-hardening/README.md) | Intermediate | 5 |
| 08 | [Secrets, ConfigMaps, persistent data and CSI security](modules/08-secrets-storage/README.md) | Intermediate | 6 |
| 09 | [etcd security, key management and encryption at rest](modules/09-etcd-encryption/README.md) | Advanced | 5 |
| 10 | [NetworkPolicy, CNI, DNS and lateral movement prevention](modules/10-network-policy/README.md) | Intermediate | 6 |
| 11 | [Ingress, Gateway API, TLS and service-mesh security](modules/11-ingress-tls/README.md) | Advanced | 5 |
| 12 | [Admission control, CEL, Kyverno and OPA Gatekeeper](modules/12-admission-policy/README.md) | Advanced | 6 |
| 13 | [Image hardening, registries, vulnerabilities and SBOM](modules/13-image-security/README.md) | Advanced | 6 |
| 14 | [Cryptographic signing, attestations and supply-chain trust](modules/14-signing-provenance/README.md) | Advanced | 5 |
| 15 | [Secure CI/CD, GitOps and infrastructure as code](modules/15-devsecops-gitops/README.md) | Advanced | 6 |
| 16 | [Runtime detection, Falco, eBPF and response engineering](modules/16-runtime-security/README.md) | Advanced | 6 |
| 17 | [Kubernetes API auditing and evidence](modules/17-api-audit/README.md) | Advanced | 5 |
| 18 | [Monitoring, logging, SIEM, security metrics and alerting](modules/18-observability/README.md) | Advanced | 5 |
| 19 | [Control plane, kubelet, container runtime and host hardening](modules/19-control-plane-nodes/README.md) | Expert | 7 |
| 20 | [Multi-tenancy, scheduling isolation, quotas and availability](modules/20-multitenancy/README.md) | Advanced | 5 |
| 21 | [CIS benchmarks, posture management and continuous vulnerability management](modules/21-compliance/README.md) | Expert | 6 |
| 22 | [Incident response, controlled attack scenarios and forensics](modules/22-incident-response/README.md) | Expert | 6 |
| 23 | [Backup, disaster recovery, resilience and safe upgrades](modules/23-backup-recovery/README.md) | Expert | 5 |
| 24 | [Managed Kubernetes security: AWS EKS, GKE and AKS](modules/24-managed-cloud/README.md) | Expert | 7 |
| 25 | [AI/ML and GPU workload security on Kubernetes](modules/25-ai-workload-security/README.md) | Expert | 6 |
| 26 | [CRDs, operators, API aggregation and extension security](modules/26-api-extensions/README.md) | Expert | 5 |
| 27 | [Application security, secure debugging and security testing strategy](modules/27-app-security-debug/README.md) | Expert | 5 |
| 28 | [Capstone: secure a production-style application platform](modules/28-capstone/README.md) | Expert | 10 |

## How to work through a lesson

1. **Explain the boundary.** Identify the protected asset, caller, permission and failure mode before running commands.
2. **Read the files.** Inspect each manifest and predict admission, scheduling and runtime behavior.
3. **Implement one change.** Use the named files and the lab wrapper; establish prerequisites before a server dry-run.
4. **Verify both outcomes.** Prove the intended path works and the unauthorized path fails for the expected reason. A broken service or DNS failure does not prove effective isolation.
5. **Troubleshoot precisely.** Work through context, TLS, authentication, RBAC, admission, scheduling, runtime, networking and application behavior.
6. **Record evidence.** Separate expected results from observations, explain the cause of failures, and identify the remaining risk.
7. **Repeat independently.** Complete the assignment and explain how the design changes for production.

```bash
mkdir -p evidence/04-rbac
cp templates/lab-report.md evidence/04-rbac/report.md
# Fill in actual observations using your preferred editor.
git check-ignore .private/kubeconfig evidence/04-rbac/report.md
```

Raw evidence stays local by default. Publish only a reviewed, sanitized report. Track actual progress in [progress.csv](docs/progress.csv) and use the [capstone scorecard](docs/capstone-scorecard.csv).

## Architecture and repository structure

Open the [architecture index](docs/architecture/README.md) for rendered diagrams covering the lab topology, API controls, artifact delivery and incident response. The [foundation diagrams](supplemental/foundations/diagrams/README.md) explain the control plane and asynchronous Deployment lifecycle.

| Directory | Purpose |
|---|---|
| [`cluster/`](cluster/) | Version pins, kind template, audit policy, Calico configuration and reviewed checksums |
| [`modules/`](modules/) | The 29 primary lessons and their manifests, fixtures and exercises |
| [`scripts/`](scripts/) | Guarded client, bootstrap, teardown, downloads and control verification |
| [`tests/`](tests/) | Regression tests for guard behavior and manifest validation |
| [`tools/`](tools/) | Repository checks, shell parsing, disposable integration tests and offline reader generation |
| [`docs/`](docs/) | Roadmap, diagrams, interview questions, troubleshooting, validation and production checklists |
| [`supplemental/`](supplemental/README.md) | Earlier Hindi course and architecture/API lifecycle labs |
| [`templates/`](templates/) | Lab report, incident report, exception, risk register and tool provenance templates |
| [`evidence/`](evidence/README.md) | Instructions for private local evidence; generated reports are ignored |
| [`.github/`](.github/) | Validation workflow, issue template and pull-request guidance |

See the [complete file inventory](docs/repository-structure.md) for every maintained file. The [source inventory](docs/source-inventory.md) explains how the seven accessible earlier deliverables were consolidated and duplicate generated readers removed.

## Testing and evidence

```bash
make verify             # Offline: tests, YAML, links and Bash examples
make integration        # Live: creates and removes the disposable ks-lab cluster
```

Run the integration target only after installing the prerequisites and with no existing `ks-lab` cluster or stale `.private/` state. It checks cluster readiness, RBAC, an encrypted synthetic Secret record, permitted and denied network paths, CEL rejection, audit denial and the capstone. It uses no cloud credentials.

The [GitHub Actions workflow](.github/workflows/validate.yml) runs offline checks on pushes and pull requests. Live kind tests run on pushes to `main` and manual runs, not on pull requests. Workflow permissions are read-only and the checkout action is pinned to a full commit SHA. Current execution status is available in [Actions](https://github.com/Suffyan-Ali/kubernetes-security-engineering/actions); the [validation report](docs/validation.md) records observed checks and outstanding work.

Static checks are deliberately limited. They do not replace Kubernetes schema/admission validation, a real network test, a full secret scanner, a penetration test or an external security audit.

## Supporting resources

- [116 interview and scenario questions with answers](docs/interview-questions.md)
- [Earlier 100-answer interview workbook](supplemental/hindi-course/interview/100-answers.txt), with overlapping topics and distinct wording
- [12-lesson Hindi course](supplemental/hindi-course/README.md), including 15 additional scenarios and its independent Minikube environment
- [Architecture lab](supplemental/foundations/architecture/README.md) and [API request lifecycle lab](supplemental/foundations/api-lifecycle/README.md)
- [Troubleshooting runbook](docs/troubleshooting-runbook.md)
- [Production acceptance checklist](docs/production-checklist.md)
- [Tool map and official references](docs/tools-reference.md)
- [Source history and consolidation decisions](docs/source-inventory.md)

To generate a searchable offline HTML reader from the maintained sources:

```bash
sudo apt install -y pandoc
make guide
# Open dist/kubernetes-security-engineering-guide.html in your browser.
```

The generated reader includes the source text and file contents. Mermaid definitions remain readable as source in the offline export; GitHub renders them as diagrams. Generated `dist/` files stay outside version control.

## Production scope and limitations

This portfolio contains learning environments and production design guidance. The kind topology has containerized nodes, a shared host kernel and a single control plane. It does not demonstrate production availability, hostile-tenant isolation or a cloud provider's managed control-plane guarantees.

Cloud IAM, external KMS, registry-backed signature admission, runtime sensors, service meshes and real GPU isolation require separate compatible platforms and recorded tests. Reference examples are labeled accordingly. The earlier Hindi course uses a separate Minikube workflow with greater version drift than the primary pinned kind baseline.

The main BusyBox exercises use a convenience tag. The supply-chain modules explain immutable image references, scanning and signer policy; a tag alone is not production assurance. Recheck versions, advisories, support windows and third-party permissions before installation. Use only owned disposable environments and synthetic data for the controlled scenarios.

## Contributing and reuse

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [NOTICE.md](NOTICE.md). This is an AI-assisted engineering learning project maintained for Suffyan Ali; documentation distinguishes intended behavior from executed evidence. No additional open-source license has been selected for this publication.
