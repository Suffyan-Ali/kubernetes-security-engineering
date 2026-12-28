# 12 · Admission control, CEL, Kyverno and OPA Gatekeeper

**Level:** Advanced | **Suggested time:** 6 hours

## Concepts and subtopics

Admission happens after authentication/authorization and before most writes persist. Mutating admission defaults or changes objects; validating admission permits/rejects them. Built-in plugins include PSA, ResourceQuota, LimitRanger and NodeRestriction. ValidatingAdmissionPolicy (stable since v1.30) uses CEL in-process and a binding controls scope/actions; validationActions Deny, Warn or Audit (do not combine Deny and Warn). Admission webhooks use external services, TLS CA bundles, match selectors, timeouts, failurePolicy and sideEffects. Treat webhook mutation order, reinvocation, availability, performance, idempotency and exemptions carefully; failing closed improves security but outages can block API operations. Kyverno uses Kubernetes-like policy resources, Gatekeeper uses OPA Rego/ConstraintTemplates/Constraints; both support auditing and more sophisticated policy patterns. Kubewarden is another ecosystem option. Policy-as-code adds tests and reviews; admission is not retroactive enforcement on already-running objects.

## Files in this module

- `namespace.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `policy.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `good.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `negative-dry-run-only.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `kyverno-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

The policy requires an ownership label in exactly one selected namespace, not system namespaces.
```bash
D=modules/12-admission-policy
k apply -f "$D/namespace.yaml"
k apply -f "$D/policy.yaml"
k get validatingadmissionpolicy ks-require-owner -o yaml
k apply --dry-run=server -f "$D/good.yaml"
k apply --dry-run=server -f "$D/negative-dry-run-only.yaml"
```
Expect good accepted; negative rejected with owner label required. Status.typeChecking.expressionWarnings should be absent or empty; allow a short propagation period after creation. Check policy binding and Namespace label if results differ. Apply only good:
```bash
k apply -f "$D/good.yaml"
k -n ks-policy get pods --show-labels
```
Review the optional Kyverno policy reference; install Kyverno or Gatekeeper only in a separate module/VM after confirming version, resources, images and official installation guide. With Kyverno CLI, test deny/allow offline using `kyverno apply modules/12-admission-policy/kyverno-reference.yaml --resource modules/12-admission-policy/good.yaml` and repeat for negative. CLI flags/policy schema depend on installed version; validate official docs. CEL is the executable baseline here.

## Controlled attack scenario, misconfiguration and remediation

Unreviewed manifests arrive from CI with no ownership or insecure fields. Admission prevents creation even for authorized users (unless policy exemptions). A webhook with broad scope or wrong failurePolicy can cause outage; restrict rules and canary namespace, audit then enforce. Test policy scope on lab fixtures only.

## Troubleshooting

Inspect k get validatingadmissionpolicybinding -o yaml and Namespace labels. CEL errors: use type-check warnings, correct API, field presence guards and map key syntax. Webhook timeout: check Service endpoint, cert, kube-apiserver networking, readiness and scope. Do not disable all admission; follow the approved rollback and test unaffected namespaces.

## Industry use case and production recommendations

Require digest or signed images, trusted registries, restricted privileges, ownership, resource limits and approved service types. Use report-only rollout before enforcement, versioned policy repo, positive/negative CI, documented exceptions and separate admin. Design HA webhooks, bounded timeouts, least privileges and monitoring. Review CRD controllers and avoid circular dependencies.

## Interview and scenario-based Q&A

**Q1. ValidatingAdmissionPolicy versus webhook?**  
VAP runs CEL in-process. Webhook calls an external service that may support richer validation/mutation but adds operational dependencies.

**Q2. Does admission fix running objects?**  
No; audit/report existing objects and reconcile or redeploy safely.

**Q3. What is failurePolicy?**  
Controls treatment of admission evaluation or webhook failure; Fail favors enforcement and requires availability planning.

**Q4. Developer can create Pods but missing-label request denied. Why?**  
RBAC only authorizes; admission validates schema and policy requirements.

## Assignment and evidence

Extend CEL with a nonempty team label or resource constraint; create one failing and passing server dry-run fixture and review false positives.

Document in `evidence/12-admission-policy/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete -f modules/12-admission-policy/policy.yaml; k delete namespace ks-policy

## Further reading

- https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/
- https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/
- https://kyverno.io/docs/
- https://open-policy-agent.github.io/gatekeeper/website/docs/
