# 20 · Multi-tenancy, scheduling isolation, quotas and availability

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

Tenant isolation combines namespace, identity, NetworkPolicy, PSA, admission, Secret/data, workload identity, storage, DNS/egress, resources, node placement and telemetry. Namespace per team/application/environment is organizational isolation, not hostile tenant protection. Hard tenancy may require dedicated clusters/accounts/VMs and sandbox runtimes. ResourceQuota caps namespace resource requests/limits/count, LimitRange sets defaults and per-object bounds; requests guide scheduling, limits cap usage, CPU throttles and memory can OOMKill. DoS protection includes API Priority and Fairness (FlowSchema/PriorityLevelConfiguration), request timeouts, rate limits, quotas, HPA/VPA bounds, priority policies, PDB and capacity planning. PDB limits voluntary disruptions, not all failures. Node selectors/affinity, taints/tolerations, topology spread and trusted labels control placement; taint alone is not a security boundary. Restrict tolerations/selectors/priority classes and namespace-label edits via admission. Limit GPU and storage quotas as appropriate.

## Files in this module

- `tenant.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `allowed.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `negative-dry-run-only.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `scheduling-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Apply tenant controls and test resource denial:
```bash
D=modules/20-multitenancy
k apply -f "$D/tenant.yaml"
k apply -f "$D/allowed.yaml"
k -n ks-tenant wait --for=condition=Ready pod/client --timeout=120s
k -n ks-tenant describe resourcequota tenant-budget
k -n ks-tenant describe limitrange defaults
k apply --dry-run=server -f "$D/negative-dry-run-only.yaml"
k -n ks-tenant get networkpolicy
k auth can-i create pods -n ks-tenant --as=system:serviceaccount:ks-tenant:app
```
Expected allowed Pod, negative denied by quota/LimitRange, identity no create. Inspect API fairness resources read-only: `k get flowschemas,prioritylevelconfigurations`. 
Placement exercise (safe inspection, no node changes): `k get nodes --show-labels`; use scheduling-reference dry-run to review node selector/affinity; do not apply it because no matching protected node is configured. In a separate VM staging environment, review protected node pool labels, set taints/labels through controlled infrastructure, apply admission restrictions, test Pods with and without authorized placement, and rollback only your test pool.

## Controlled attack scenario, misconfiguration and remediation

A tenant tries to reserve more resources than approved. Use a server-side dry-run for harmless over-limit Pod; no real resource exhaustion. Quotas provide bounded share but do not prevent all API/network/kernel DoS. An unauthorized tenant could add tolerations or forge labels unless admission protects scheduling choices.

## Troubleshooting

FailedScheduling: compare node allocatable/resources, taints, affinity and quotas. Forbidden quota: check used/hard and defaults. OOMKilled: inspect memory limits and app usage; increase only based on measured need. API overload: assess APF queue metrics and traffic cause, not disable admission. PDB may impede node drains; coordinate availability.

## Industry use case and production recommendations

Separate regulated tenants/environments, enforce onboarding baseline and namespace ownership, network segmentation and role isolation, quotas, rate limits and priority tier, controlled placement on separate node pools, separate cloud accounts for hard boundaries. Use tenancy tests and documented isolation assurance level.

## Interview and scenario-based Q&A

**Q1. Quota vs LimitRange?**  
Quota caps totals/counts in namespace; LimitRange defaults or constrains individual resource values.

**Q2. Can taints isolate an untrusted tenant alone?**  
No; tenant may add tolerations if authorized; use admission and stronger isolation boundaries.

**Q3. What is APF?**  
API Priority and Fairness classifies/queues requests to protect API capacity.

**Q4. Production Pod Pending despite available CPU. What else?**  
Memory, GPUs, PVC/zone, taints, affinity, topology and quota; inspect scheduling events.

## Assignment and evidence

Create a tenant onboarding template with isolation class, resource budget, network allow-list, access roles and node placement controls; test overquota and allowed workload.

Document in `evidence/20-multitenancy/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-tenant

## Further reading

- https://kubernetes.io/docs/concepts/security/multi-tenancy/
- https://kubernetes.io/docs/concepts/policy/resource-quotas/
- https://kubernetes.io/docs/concepts/policy/limit-range/
- https://kubernetes.io/docs/concepts/scheduling-eviction/api-priority-and-fairness/
