# 04 · Authorization, RBAC and least privilege

**Level:** Intermediate | **Suggested time:** 6 hours

## Concepts and subtopics

Understand Role, ClusterRole, RoleBinding and ClusterRoleBinding. Role scope is one namespace; a ClusterRole can describe namespaced or cluster-scoped resources, and a RoleBinding can bind a ClusterRole only inside its namespace. RBAC is additive (no explicit deny rules). Permissions consist of API group, resource/subresource, verbs and optionally resourceNames. Namespaced and cluster-scoped resources differ. Node authorizer and NodeRestriction admission govern kubelet access. Be particularly careful with cluster-admin, system:masters, bind/escalate/impersonate, nodes/proxy, pods/exec, workload create, CSR approval, token requests, Secrets list/watch and wildcard permissions. Permission to create Pods can indirectly expose mounted resources in that namespace; viewing logs may leak confidential content. RoleBinding roleRef is immutable. Use a separate account per application and review transitive paths, including groups and aggregation labels.

## Files in this module

- `namespace.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `least-privilege.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `temporary-overgrant.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Create a read-only Pod viewer:
```bash
D=modules/04-rbac
k apply -f "$D/namespace.yaml"
k apply -f "$D/least-privilege.yaml"
SUB=system:serviceaccount:ks-rbac:viewer
k auth can-i list pods -n ks-rbac --as="$SUB"
k auth can-i get secrets -n ks-rbac --as="$SUB"
k auth can-i create pods -n ks-rbac --as="$SUB"
k auth can-i list pods -n default --as="$SUB"
k auth can-i create pods/exec -n ks-rbac --as="$SUB"
k auth can-i --list -n ks-rbac --as="$SUB"
```
Expected: first yes; next four no. The admin performs impersonation only for the lab. Inspect binding and subject names:
```bash
k -n ks-rbac get role,rolebinding -o yaml
k apply -f "$D/temporary-overgrant.yaml"
k auth can-i get configmaps -n ks-rbac --as="$SUB"
k delete -f "$D/temporary-overgrant.yaml"
k auth can-i get configmaps -n ks-rbac --as="$SUB"
```
Expected yes then no; intentional overgrant is only to harmless ConfigMaps, never secrets or admin. Run scripts/test-rbac to assert the least-privilege matrix.

## Controlled attack scenario, misconfiguration and remediation

A team grants an app more permissions than necessary. The temporary RoleBinding demonstrates how additional access is additive. Remove the binding; validate denials. Do not perform privilege-escalation exploits; review dangerous permission combinations as code and test only approved actions. Never use cluster-admin to fix a missing list/watch on one namespace.

## Troubleshooting

Forbidden: identify exact caller, API group, plural resource, verb, namespace/subresource and roleRef. Check subject namespace and spelling. Some kubectl auth can-i results may require group impersonation to reflect real users. Role changes cannot modify roleRef; recreate a binding under a reviewed change. Missing API resources may mean wrong API group.

## Industry use case and production recommendations

Implement group-to-role mapping using IdP, access reviews, namespace-level roles, just-in-time elevation, break-glass controls and automated RBAC policy tests. Review CRD controllers and GitOps service accounts; separate deploy, approve and secret-access roles. Use audit events to detect unexpected privilege changes. Tools: kubectl-who-can, rbac-tool or audit tooling in authorized environments.

## Interview and scenario-based Q&A

**Q1. Role vs ClusterRole?**  
Role is scoped to one namespace; ClusterRole defines reusable or cluster-level permissions. Binding determines where namespaced permissions apply.

**Q2. Does RBAC have deny rules?**  
No; permissions aggregate across bindings. Remove excessive grants.

**Q3. Why are list and watch Secrets sensitive?**  
They return Secret objects, including values, rather than only names.

**Q4. Your deployment needs read access to one ConfigMap. How design?**  
Use a namespace Role with get on configmaps and resourceNames if applicable; bind to one ServiceAccount; test allow/deny.

## Assignment and evidence

Make a permission matrix for viewer, deployment operator and secret reader; implement only viewer and a single named ConfigMap reader. Explain why create/list/watch with resourceNames has limitations.

Document in `evidence/04-rbac/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-rbac

## Further reading

- https://kubernetes.io/docs/reference/access-authn-authz/rbac/
- https://kubernetes.io/docs/concepts/security/rbac-good-practices/
