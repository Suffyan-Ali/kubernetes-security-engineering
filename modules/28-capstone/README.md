# 28 · Capstone: secure a production-style application platform

**Level:** Expert | **Suggested time:** 10 hours

## Concepts and subtopics

Design a complete security baseline, not just a hardened Pod. Requirements: isolated namespace; restricted PSA; named ServiceAccount with token opt-out and minimum permissions; safe nonroot Deployment; resource requests/limits and quotas; ClusterIP; deny-by-default network including DNS and explicit app access; authorization denial, admission dry-run, audit event, image vulnerability/SBOM gate, approved digest and signature workflow, secure storage/encryption, telemetry and IR recovery; documented assumptions. In this local mock, artifact uses a teaching tag, and public ingress/cloud IAM/HA/sandbox are not provisioned. To advance from production-style to production-approved, select scanned signed digest and validate trust at admission, use external identity/storage/KMS, provider/VM hardening, HA, CI controls and monitoring with owners. Security is a living assurance process rather than checkbox.

## Files in this module

- `platform.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `workloads.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `network.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `negative-dry-run-only.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Deploy and validate the bundled reference:
```bash
D=modules/28-capstone
k apply -f "$D/platform.yaml"
k apply -f "$D/workloads.yaml"
k apply -f "$D/network.yaml"
k -n ks-capstone rollout status deployment/web --timeout=180s
k -n ks-capstone wait --for=condition=Ready pod/approved pod/unapproved --timeout=120s
scripts/test-capstone
```
Expected pass: approved HTTP, unapproved denied, service account cannot read secrets, cannot create pods, namespace restricted, nonroot workload, and privileged dry-run rejected. The wrapper restricts lab context. Run `scripts/audit-summary ks-capstone`, image scan from module 13, signature proof from 14, and incident/backup drills from 22/23. Complete risk register, threat model, scoped RBAC/traffic matrix, rollback/DR plan and release gate.

Run `k -n ks-capstone get deployments,pods,services,networkpolicy,resourcequota,role,rolebinding`. Do not include Secret objects in saved output. Treat every failure as work item; rerun after fixes. Optional promotion: replace image with approved registry digest and require verification via trusted admission controller in a separate staging environment; verify allowed signed and denied policy fixture. Run capstone on new cluster as a regression after upgrade.

## Controlled attack scenario, misconfiguration and remediation

Scenario: authorized deployment request violates policy, workload identity requests Secrets, unapproved peer reaches service. Use the exact harmless negative tests; no live privileged Pod or exfiltration. Record denial reason and root cause. Remaining risks include vulnerable app, compromised node, malicious trusted builder, shared kernel and improperly scoped cloud identity.

## Troubleshooting

Start at context/readiness, then API authz/admission, Pod events, workload filesystem/runtime, service/endpoints/DNS, CNI policy, quotas, then audit/runtime telemetry. Avoid weakening any security control without approved change/expiry. If dynamic test fails due to timing, ensure endpoints and policies propagated; rerun once with actual evidence.

## Industry use case and production recommendations

Production onboarding requires signed artifacts, tested policies, tenant boundaries, immutable nodes, identity federation, encryption and backups, private endpoints, monitoring and incident response, patch/upgrade SLAs, owners and evidence. Independent security review should validate threat model and residual risks. Create scorecard and demonstrate allowed/denied/recovery outcomes to reviewers.

## Interview and scenario-based Q&A

**Q1. What is defense in depth here?**  
Independent identity, Pod, network, artifact, monitoring and recovery controls address different failure modes.

**Q2. Can a cluster be secure just because tests pass?**  
No; tests cover defined properties at one time. Continuous controls, threat review and independent assessment remain needed.

**Q3. What are three highest-risk exceptions?**  
Depends on threat model; broadly unbounded admin credentials, privileged workloads/runtime socket mounts and unrestricted sensitive egress deserve careful scrutiny.

**Q4. How prove readiness to a hiring manager?**  
Show reproducible manifests, versioned design, allow/deny evidence, remediation and explanation of residual risk and production differences.

## Assignment and evidence

Complete capstone scorecard: 15 measurable properties, before/after, actual command evidence, four scenario explanations, risk register, architecture diagram, Git history and live demo. Aim for zero unexpected failures; clearly mark not-run or conditional tests.

Document in `evidence/28-capstone/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-capstone after evidence; use scripts/lab-down --delete-ks-lab only when all labs are finished.

## Further reading

- https://kubernetes.io/docs/concepts/security/security-checklist/
- https://kubernetes.io/docs/concepts/security/
- https://kubernetes.io/docs/concepts/security/rbac-good-practices/
