# 26 · CRDs, operators, API aggregation and extension security

**Level:** Expert | **Suggested time:** 5 hours

## Concepts and subtopics

Operators are controllers that reconcile custom resources into actions. They can introduce high privilege, broad watches, write access, webhook services, image supply chain and unsafe cross-namespace references. A CustomResourceDefinition adds API types; use structural OpenAPI schema, validation/defaulting, CEL validations, safe conversion webhooks and status/spec separation. CRDs can hold sensitive data and are not automatically included in a Secret-only encryption policy. Review finalizers, owner references, deletion, reconciliation, retry loops, controller leader election, namespace scope and resource watches. Admission/authorization of a CR does not automatically validate every downstream object created by the operator; RBAC and admission must protect both. API aggregation (APIService) extends the API server via authenticated requests and trust CA configuration; secure extension service TLS, front-proxy trust and delegated authn/authz. Avoid escalation through operator-specific config such as arbitrary Pod template, external URL, cloud IAM or secret references. Helm charts may introduce CRDs, roles and hooks; review rendered manifests and dependencies.

## Files in this module

- `crd.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `identity.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `valid.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `negative-dry-run-only.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Create only a harmless schema-backed namespaced CRD; no custom controller runs:
```bash
D=modules/26-api-extensions
k apply -f "$D/crd.yaml"
k wait --for=condition=Established crd/labreviews.security.example.com --timeout=90s
k apply -f "$D/identity.yaml"
k apply -f "$D/valid.yaml"
k get labreviews -n ks-extension
k apply --dry-run=server -f "$D/negative-dry-run-only.yaml"
k auth can-i get labreviews.security.example.com -n ks-extension --as=system:serviceaccount:ks-extension:reviewer
k auth can-i create labreviews.security.example.com -n ks-extension --as=system:serviceaccount:ks-extension:reviewer
k auth can-i get secrets -n ks-extension --as=system:serviceaccount:ks-extension:reviewer
k get apiservices
```
Expect accepted valid, rejected unknown decision, yes read, no create and no Secret read. Check `k explain labreview.spec`. The CR has no operator and cannot trigger workloads. Review extension permissions, build a fake reconciliation flow in notes and analyze where admission applies. Optional operator project: use Kubebuilder with a dedicated VM, restrict controller watches and RBAC markers, unit-test validation, sign image, server dry-run intended generated resources and test reconciliation failures; do not install unknown operator into primary lab.

## Controlled attack scenario, misconfiguration and remediation

An operator with cluster-wide permissions is installed to manage one namespace, or user-set CR fields cause undesired downstream actions. In lab demonstrate schema rejects invalid decision and reader cannot create. Avoid privileged controller installation or exploitation. Prevent broad CR write and webhook/CRD modifications, constrain controller access and validate referenced resources and inputs.

## Troubleshooting

CRD object missing: establish CRD and discovery cache; verify group/version/kind, namespace and schema. Controller stuck: inspect status, events, log, leader election, finalizer, its exact permissions and webhook availability. APIService unavailable may break discovery: inspect conditions, service endpoint/TLS and delegated auth; don't delete unrelated cluster extensions.

## Industry use case and production recommendations

Platform owners approve operators/CRDs and versioned charts; enforce trusted artifacts, limit watchers/service accounts, protect admission and aggregate API trust, monitor reconciliation errors, validate tenant boundaries and protect sensitive CRs with encryption/ACLs. Test uninstall, version migration/conversion, finalizers, rollback and disaster recovery. Cluster-wide CRD deletion destroys all instances; never use for routine troubleshooting.

## Interview and scenario-based Q&A

**Q1. CRD versus operator?**  
CRD defines an API type; a controller/operator watches resources and performs reconciliation.

**Q2. Why review an operator with one namespace install?**  
It may still request ClusterRoles or watch all namespaces and create cluster-scoped resources.

**Q3. Are custom resources automatically encrypted with Secret config?**  
No; configure encryption for relevant resource groups if they store confidential data.

**Q4. Why is schema validation not sufficient?**  
Controller code can act on fields and create resources; authorize, validate semantics and constrain its downstream permissions.

## Assignment and evidence

Create a controller threat model: CR write, controller identity, produced resources, conversion/admission webhook, external network, tenant references, lifecycle and backup. Record schema and RBAC denial evidence.

Document in `evidence/26-api-extensions/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-extension; then k delete crd labreviews.security.example.com only because this exact CRD was created by this lesson.

## Further reading

- https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/
- https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/
- https://kubernetes.io/docs/tasks/extend-kubernetes/configure-aggregation-layer/
- https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/
