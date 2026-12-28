# Complete repository structure

Maintained source files are listed below. Generated `.private/`, `evidence/` reports, `dist/` readers and Python caches are excluded from Git.

**218 source files across 61 subdirectories** (repository root excluded).

| Directory | Files |
|---|---|
| `./` | `.editorconfig`, `.gitattributes`, `.gitignore`, `CONTRIBUTING.md`, `Makefile`, `NOTICE.md`, `README.md`, `SECURITY.md` |
| `.github/` | `PULL_REQUEST_TEMPLATE.md` |
| `.github/ISSUE_TEMPLATE/` | `bug-report.md` |
| `.github/workflows/` | `validate.yml` |
| `cluster/` | `audit-policy.yaml`, `calico-installation.yaml`, `client-checksums.sha256`, `kind-config.yaml.template`, `source-checksums.sha256`, `versions.env` |
| `docs/` | `capstone-scorecard.csv`, `interview-questions.md`, `learning-roadmap.md`, `modules.json`, `production-checklist.md`, `progress.csv`, `repository-structure.md`, `source-inventory.md`, `tools-reference.md`, `troubleshooting-runbook.md`, `validation.md`, `version-baseline.md` |
| `docs/architecture/` | `README.md`, `api-request-controls.md`, `artifact-delivery.md`, `incident-response.md`, `lab-topology.md` |
| `evidence/` | `README.md` |
| `modules/00-ubuntu-lab/` | `README.md`, `smoke.yaml` |
| `modules/01-threat-model/` | `README.md`, `threat-map.md` |
| `modules/02-linux-security/` | `README.md`, `workload.yaml` |
| `modules/03-api-authentication/` | `README.md`, `identity.yaml` |
| `modules/04-rbac/` | `README.md`, `least-privilege.yaml`, `namespace.yaml`, `temporary-overgrant.yaml` |
| `modules/05-workload-identity/` | `README.md`, `identity.yaml` |
| `modules/06-pod-security/` | `README.md`, `namespace.yaml`, `negative-dry-run-only.yaml`, `secure.yaml` |
| `modules/07-workload-hardening/` | `README.md`, `runtimeclass-reference.yaml`, `workload.yaml` |
| `modules/08-secrets-storage/` | `README.md`, `consumer.yaml`, `namespace.yaml`, `pvc.yaml` |
| `modules/09-etcd-encryption/` | `README.md`, `encryption-reference.yaml`, `namespace.yaml` |
| `modules/10-network-policy/` | `README.md`, `allow-web.yaml`, `default-deny.yaml`, `dns.yaml`, `workloads.yaml` |
| `modules/11-ingress-tls/` | `README.md`, `ingress-reference.yaml`, `workload.yaml` |
| `modules/12-admission-policy/` | `README.md`, `good.yaml`, `kyverno-reference.yaml`, `namespace.yaml`, `negative-dry-run-only.yaml`, `policy.yaml` |
| `modules/13-image-security/` | `.dockerignore`, `Dockerfile`, `Dockerfile.negative-reference`, `README.md`, `index.html`, `lab-image.yaml` |
| `modules/14-signing-provenance/` | `README.md`, `trust-policy-template.md` |
| `modules/15-devsecops-gitops/` | `README.md`, `argoproject-reference.yaml`, `ci-gates.md` |
| `modules/16-runtime-security/` | `README.md`, `falco-values-reference.yaml`, `sample-events.jsonl`, `workload.yaml` |
| `modules/17-api-audit/` | `README.md`, `identity.yaml` |
| `modules/18-observability/` | `README.md`, `prometheus-rule-reference.yaml` |
| `modules/19-control-plane-nodes/` | `README.md`, `kubelet-reference.yaml`, `node-review.md` |
| `modules/20-multitenancy/` | `README.md`, `allowed.yaml`, `negative-dry-run-only.yaml`, `scheduling-reference.yaml`, `tenant.yaml` |
| `modules/21-compliance/` | `README.md`, `control-register.csv` |
| `modules/22-incident-response/` | `README.md`, `quarantine.yaml`, `recovery.yaml`, `workload.yaml` |
| `modules/23-backup-recovery/` | `README.md`, `source.yaml`, `target.yaml` |
| `modules/24-managed-cloud/` | `README.md`, `provider-matrix.csv` |
| `modules/25-ai-workload-security/` | `README.md`, `gpu-pod-reference.yaml`, `mock-inference.yaml`, `policies.yaml` |
| `modules/26-api-extensions/` | `README.md`, `crd.yaml`, `identity.yaml`, `negative-dry-run-only.yaml`, `valid.yaml` |
| `modules/27-app-security-debug/` | `README.md`, `identity.yaml`, `test_object_authorization.py` |
| `modules/28-capstone/` | `README.md`, `negative-dry-run-only.yaml`, `network.yaml`, `platform.yaml`, `workloads.yaml` |
| `scripts/` | `audit-summary`, `check-etcd-encryption`, `check-manifests.py`, `fetch-calico`, `install-calico`, `install-client`, `k`, `lab-down`, `lab-status`, `lab-up`, `test-capstone`, `test-network`, `test-rbac`, `triage-events.py` |
| `supplemental/` | `README.md` |
| `supplemental/foundations/` | `README.md` |
| `supplemental/foundations/api-lifecycle/` | `README.md`, `lab.py`, `web.json` |
| `supplemental/foundations/architecture/` | `README.md`, `client.yaml`, `deployment.yaml`, `service.yaml`, `trace.py` |
| `supplemental/foundations/diagrams/` | `README.md` |
| `supplemental/foundations/tests/` | `test_offline_models.py` |
| `supplemental/hindi-course/` | `.gitignore`, `FILES.md`, `README.md`, `SOURCES.md`, `TROUBLESHOOTING.md` |
| `supplemental/hindi-course/bin/` | `audit-review`, `check`, `demo-secret`, `install-minikube`, `lab`, `offline-check` |
| `supplemental/hindi-course/interview/` | `100-answers.txt`, `scenarios.md` |
| `supplemental/hindi-course/lessons/` | `01-ubuntu.md`, `02-architecture.md`, `03-access.md`, `04-workloads.md`, `05-network.md`, `06-secrets.md`, `07-admission.md`, `08-supply-chain.md`, `09-detection.md`, `10-control-plane.md`, `11-compliance-cloud.md`, `12-capstone.md` |
| `supplemental/hindi-course/manifests/01-access/` | `00-namespace.yaml`, `01-identities.yaml`, `02-rbac.yaml`, `03-budget.yaml` |
| `supplemental/hindi-course/manifests/02-pods/` | `10-web.yaml`, `11-clients.yaml` |
| `supplemental/hindi-course/manifests/03-network/` | `20-isolate.yaml`, `21-dns.yaml`, `22-client-egress.yaml`, `23-web-ingress.yaml` |
| `supplemental/hindi-course/manifests/04-secrets/` | `30-reader.yaml` |
| `supplemental/hindi-course/manifests/05-policy/` | `40-require-owner.yaml`, `41-bind-demo.yaml` |
| `supplemental/hindi-course/notes/` | `incident.md`, `template.md` |
| `supplemental/hindi-course/practice/` | `audit.jsonl`, `release-review.csv` |
| `supplemental/hindi-course/production/` | `audit-policy.example.yaml`, `review.csv`, `runbooks.md` |
| `supplemental/hindi-course/tests/` | `missing-owner.yaml`, `root-dry-run.yaml`, `valid-owner.yaml` |
| `templates/` | `exception.md`, `incident.md`, `lab-report.md`, `risk-register.csv`, `tool-lock.tsv` |
| `tests/` | `test_manifest_validation.py`, `test_safety.py` |
| `tools/` | `build-guide.py`, `check-shell.py`, `install-ci-tools.sh`, `integration-test.sh`, `validate-repository.py` |
