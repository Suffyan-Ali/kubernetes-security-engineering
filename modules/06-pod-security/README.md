# 06 · Pod Security Standards and Admission (PSA)

**Level:** Intermediate | **Suggested time:** 5 hours

## Concepts and subtopics

Pod Security Standards define Privileged (unrestricted), Baseline (blocks known privilege escalation patterns), Restricted (hardened Linux workloads). Built-in Pod Security Admission uses namespace labels enforce (reject), audit (record), warn (client warnings) and version labels. Pin policy versions for controlled upgrades and test newer revisions. Enforce acts on Pod admission; higher-level controllers may be accepted but fail to create Pods. Audit/warn help migrations; existing Pods are not automatically evicted. PodSecurityPolicy was removed in Kubernetes 1.25; use PSA plus admission policies. Restricted covers nonroot, seccomp, capability drops, privilege escalation restrictions, permitted volumes and more. It does not enforce read-only root filesystem, CPU limits, image signature, network policy or app-level hardening.

## Files in this module

- `namespace.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `secure.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `negative-dry-run-only.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Set restricted labels, deploy valid and test invalid Pod by server-side dry-run only.
```bash
D=modules/06-pod-security
k apply -f "$D/namespace.yaml"
k get ns ks-psa --show-labels
k apply --dry-run=server -f "$D/secure.yaml"
k apply -f "$D/secure.yaml"
k -n ks-psa wait --for=condition=Ready pod/client --timeout=120s
k apply --dry-run=server -f "$D/negative-dry-run-only.yaml"
```
Expected success on secure Pod and explicit Forbidden PodSecurity rejection on negative fixture. Never apply negative fixture without --dry-run=server. Inspect audit/warn labels. Try `k explain pod.spec.securityContext` and `k explain pod.spec.containers.securityContext`. To understand baseline separately, create an empty temporary namespace with enforce=baseline (no vulnerable workload) and compare a locally edited dry-run fixture; remove namespace afterward.

## Controlled attack scenario, misconfiguration and remediation

A privileged Pod request would expose host-level resources if permitted. Use only rejection tests, not a live privileged Pod, hostPath or escape demonstration. Restrict who can edit namespace labels; otherwise developers can weaken PSA. A namespace exemption for a trusted infrastructure agent is not a reason to exempt app namespaces.

## Troubleshooting

Forbidden error names fields. Fix every reported field, including init/ephemeral containers. If deployment accepted but replicas missing, inspect ReplicaSet events. Warn-only is not enforcement. Compare effective namespace labels and admission configuration. Do not disable policy to make an image start.

## Industry use case and production recommendations

Start with audit/warn, remediate app incompatibilities, enforce baseline then restricted for application namespaces. Maintain security-reviewed exceptions in separate namespaces, with owner/expiry/compensating controls and controlled node placement. Block privilege and runtime socket mounts through layered policies.

## Interview and scenario-based Q&A

**Q1. What is the difference between PSS and PSA?**  
PSS defines security standards; PSA enforces, audits and warns using namespace labels.

**Q2. Why not use PodSecurityPolicy?**  
It was removed; PSA and supported admission mechanisms replace that approach.

**Q3. Does restricted enforce resource limits?**  
No; quotas/LimitRanges and custom admission complement PSA.

**Q4. Deployment is accepted but Pods rejected. Where look?**  
ReplicaSet events reveal Pod-level admission errors; modify Pod template and retry.

## Assignment and evidence

Record accepted and denied dry-runs, identify each field responsible, explain migration strategy for a legacy workload.

Document in `evidence/06-pod-security/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-psa

## Further reading

- https://kubernetes.io/docs/concepts/security/pod-security-standards/
- https://kubernetes.io/docs/concepts/security/pod-security-admission/
