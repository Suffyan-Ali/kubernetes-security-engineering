# 05 · ServiceAccounts, projected tokens and workload identity

**Level:** Intermediate | **Suggested time:** 4 hours

## Concepts and subtopics

ServiceAccounts represent Pods and automation; default account is auto-created per namespace. Disable automatic token mounting except when needed (ServiceAccount and Pod fields). Bound projected tokens have expiration, audience and object binding; kubelet rotates projected tokens, applications must reread them. Avoid long-lived Secret-backed tokens. TokenReview and audience checks are service-side authentication controls. Workload identity federation (EKS Pod Identity/IRSA, GKE Workload Identity Federation and Azure Workload Identity) maps Kubernetes identity to short-lived cloud credentials without static keys; trust policies must restrict issuer, audience, subject and cloud scope. SPIFFE/SPIRE provides workload certificates/identities for mTLS. Pod create permissions and arbitrary serviceAccountName choices are sensitive.

## Files in this module

- `identity.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Deploy two harmless Pods with the same account but different mount intent:
```bash
k apply -f modules/05-workload-identity/identity.yaml
k -n ks-identity wait --for=condition=Ready pod/no-token pod/projected --timeout=120s
k -n ks-identity exec no-token -- sh -c 'test ! -e /var/run/secrets/kubernetes.io/serviceaccount/token && echo no-default-token'
k -n ks-identity exec projected -- sh -c 'test -s /var/run/lab-identity/token && echo projected-token-present'
k auth can-i get secrets -n ks-identity --as=system:serviceaccount:ks-identity:app
```
Expected no-default-token, projected-token-present and no. Examine the volume definition, not token bytes:
```bash
k -n ks-identity get pod projected -o json | jq '.spec.volumes'
```
The audience is intentionally not the Kubernetes API; requesting a projected token does not itself grant permissions. Do not print JWTs or paste them online.

## Controlled attack scenario, misconfiguration and remediation

An app not needing the API receives an automatic token. If the app is compromised, that credential may increase impact. Disable automount and grant the minimum role when needed. Do not extract tokens; prove absence/presence using file tests only.

## Troubleshooting

Missing projected volume: inspect Pod events and ServiceAccount name. API rejects token: verify audience, expiry, issuer and RBAC; do not silence verification. Cloud STS access denied: inspect service account annotations, trust binding, identity agent, clock and policy. App must refresh mounted token instead of caching indefinitely.

## Industry use case and production recommendations

Assign unique identities to each app, forbid shared static credentials, enforce token mount opt-in; map only required cloud permissions. Use token audiences, rotation, short-lived certificates, private issuer trust, and IAM audit events. Protect workload creation and service account token request endpoints.

## Interview and scenario-based Q&A

**Q1. Is a ServiceAccount token automatically cluster-admin?**  
No. It authenticates an identity; RBAC and external IAM determine privileges.

**Q2. Why set audience?**  
It limits intended token consumers; the receiving service must verify it.

**Q3. What changes with identity federation?**  
Workload authenticates with its own short-lived identity and exchanges it for scoped cloud credentials.

**Q4. App uses an expired token after hours. Fix?**  
Read the rotating projected token dynamically; inspect expiry/clock and audience without logging it.

## Assignment and evidence

Compare token mount settings in two Pods. Design a trust policy scope for an S3-read-only application without adding any cloud secret.

Document in `evidence/05-workload-identity/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-identity

## Further reading

- https://kubernetes.io/docs/concepts/security/service-accounts/
- https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/
- https://kubernetes.io/docs/reference/access-authn-authz/authentication/
