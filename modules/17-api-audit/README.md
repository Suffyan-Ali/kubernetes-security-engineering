# 17 · Kubernetes API auditing and evidence

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

API audit events record who did what, when, on which resource, through which request URI, with response code, stage, sourceIPs and userAgent. Audit levels None, Metadata, Request, RequestResponse; policy first matching rule controls logging; omitStages reduces noise. Sensitive requests such as Secret and token operations should avoid logging data bodies. Metadata does not log the contents, but metadata itself can be sensitive. Audit logs differ from kubelet/docker/application logs and container runtime events. Backend may be local file or webhook; production centralizes and restricts read/write, retention, time sync, tamper resistance, collection reliability and access. Audit policy changes affect future events and need carefully managed rollout. Avoid storing full unredacted audit logs in Git.

## Files in this module

- `identity.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Inspect lab policy and flags:
```bash
cat cluster/audit-policy.yaml
docker exec ks-lab-control-plane grep -E 'audit-policy-file|audit-log-path' /etc/kubernetes/manifests/kube-apiserver.yaml
k apply -f modules/17-api-audit/identity.yaml
k -n ks-audit create configmap audit-probe --from-literal=sample=safe
k -n ks-audit get configmap audit-probe --as=system:serviceaccount:ks-audit:viewer
k -n ks-audit delete configmap audit-probe --as=system:serviceaccount:ks-audit:viewer
```
Expected allowed get and Forbidden delete. Retrieve filtered metadata rather than raw logs:
```bash
scripts/audit-summary ks-audit
```
Expect records with verb create/get/delete, user and codes (get 200, denied delete 403). Depending on audit stage, wait a few seconds and re-run. Check presence of impersonatedUser; user reflects authenticated actor, while impersonatedUser is effective identity. This is real local audit evidence if the cluster works. Review sample JSON separately from actual logs.

## Controlled attack scenario, misconfiguration and remediation

Scenario: unauthorized delete attempt in application namespace. Perform only rejected delete on synthetic ConfigMap. An audit policy at None or a log collector outage could hide it; verify audit health and ship metadata securely. Never log Secrets request/response payloads.

## Troubleshooting

No event: confirm API audit flags, mount and readable policy, path, rotation/stages, log storage and collector. Compare user, impersonatedUser, namespace, verb and response. Audit missing Pod file writes? Those are runtime events, not API actions. Investigate log integrity, collector lag and clock skew.

## Industry use case and production recommendations

Centralize encrypted audit stream into SIEM with redaction, access segregation, immutable/append-only retention, alerting on RBAC/privilege changes, Secret reads, unusual exec, admission denials and suspicious identity activities. Budget volume, retention, compliance and availability; protect sensitive requestURI and object names.

## Interview and scenario-based Q&A

**Q1. Metadata vs RequestResponse?**  
Metadata records request context without bodies; RequestResponse includes request and response bodies where applicable and can expose sensitive data.

**Q2. What does audit 403 mean?**  
An operation was forbidden, due to authz or admission depending on decision; investigate context.

**Q3. Audit and Falco difference?**  
Audit records API activity; Falco observes runtime process/syscall events.

**Q4. Why correlate impersonatedUser?**  
Audit user may be the original authenticated admin while impersonatedUser records effective identity used for permission checks.

## Assignment and evidence

Capture redacted audit summaries for success and denial; create alert logic and retention requirements, and explain who can access audit logs.

Document in `evidence/17-api-audit/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-audit.

## Further reading

- https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/
- https://kubernetes.io/docs/reference/config-api/apiserver-audit.v1/
