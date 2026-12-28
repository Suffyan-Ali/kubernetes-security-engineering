# First-response troubleshooting runbook

Run from repository root, using only `k` for the isolated cluster. For real incidents, get authorization and preserve evidence before changing state; follow your organization runbook.

| Symptom | First checks | Remediation principle |
|---|---|---|
| Connection refused | scripts/lab-status; docker ps; kind logs | API readiness; expected loopback endpoint; don't change production context |
| x509 error | openssl certificate dates/SAN; trusted CA; clock | Correct trust or rotate cert; never skip TLS |
| Unauthorized (401) | k auth whoami; identity/token issuer/audience/expiry | Renew approved credential, check authentication |
| Forbidden (403) | k auth can-i VERB RESOURCE -n NS --as=...; role/binding/admission error | Narrow exact role; fix policy violation, don't grant admin |
| PodSecurity rejection | namespace labels; securityContext; init and debug specs | Nonroot, default seccomp, drop ALL, no privilege escalation |
| FailedCreate/Deployment not ready | describe deployment/replicaset; events | Check admission and quotas at actual Pod creation |
| Pending | describe Pod, nodes, quotas, PVC and storageclass | Scheduling, resources, topology and provisioning |
| CrashLoopBackOff | logs --previous; describe; probe, UID, volume | Fix app/config; bounded writable volume instead of root |
| ImagePullBackOff | Pod events; digest, registry credentials, platform | Authorized registry access and immutable image |
| Timeout/network policy | endpointSlice, labels, CNI, DNS, both ingress+egress | Correct selector or scoped allow; confirm live endpoint |
| Secret mount failure | Secret name/namespace metadata; Pod events; volume UID/mode | Correct mount/ref and scope; never print value |
| Token/cloud AccessDenied | SA, audience, IAM trust, role scope | Least permission and credential lifetime |
| Webhook timeout | webhook service/endpoints, CA bundle, policy scope | Restore service or approved scoped rollback |
| Node NotReady | conditions, kubelet journal, runtime, CNI, disk | Patch/replace nodes carefully; if compromised preserve evidence |
| Missing audit event | flags, policy/stages, file rotation, collector health | Verify collection and retention, use metadata |
| No runtime alerts | sensor coverage, driver, rule/test condition, output | Fix telemetry; don't assume no events means no threat |
| Scanner failure | tool version, vulnerability DB, network and permissions | Treat as inconclusive/failure; rerun |
| PVC/restore issue | storageclass, snapshots, plugin, key, application consistency | Restore isolated, verify data and RPO/RTO |

## Safe collection

```bash
# Set NS to only a namespace created in this course.
NS=ks-capstone
k get --raw='/readyz?verbose'
k -n "$NS" get pods,services,deployments,networkpolicy
k -n "$NS" get events --sort-by=.metadata.creationTimestamp
k -n "$NS" get endpointslice
k -n "$NS" describe resourcequota
k -n "$NS" get role,rolebinding
scripts/audit-summary "$NS"
```

Logs, Events, annotations and descriptions may carry sensitive details. Review/redact before sharing. Avoid Secret YAML, token outputs, full kubeconfig, snapshot contents, private keys and raw logs. Record UTC timestamp, context, command, expected/actual result, change author, error and recovery.

## Change safety
1. Confirm ownership, context and scope.
2. Reproduce in the smallest disposable lab; check dependencies.
3. Read resource/schema (`k explain ...`), inspect events and exact policy error.
4. Propose minimal versioned fix; use server dry-run; review.
5. Apply only to test namespace, wait for readiness; positive and negative tests.
6. Document before/after, residual risk, rollback and operational monitoring.
