# 03 · API server TLS, authentication and PKI

**Level:** Intermediate | **Suggested time:** 5 hours

## Concepts and subtopics

TLS validates the API endpoint and protects request transport. A kubeconfig contains endpoint, CA trust and user credentials or credential-exec configuration. Kubernetes supports client certificates, bearer tokens, OIDC and authentication proxies. Human users typically come from external identity providers; ServiceAccounts are workload identities. Authentication can fail before authorization. Understand X.509 subject/SAN/issuer/expiry, CA trust, mutual TLS, CSR approval/signing, certificate rotation, short-lived tokens, anonymous requests, federation, phishing-resistant MFA and break-glass access. Kubernetes does not store normal user accounts as native API objects. A CSR is a sensitive workflow, not proof of entitlement.

## Files in this module

- `identity.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Check the lab client's identity without printing its keys:
```bash
k auth whoami
k config current-context
k get --raw='/version'
k get csr
docker exec ks-lab-control-plane kubeadm certs check-expiration
```
Read the public server certificate from the isolated control-plane node:
```bash
docker exec ks-lab-control-plane cat /etc/kubernetes/pki/apiserver.crt | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```
Inspect only safe configuration fields:
```bash
k config view --minify -o jsonpath='{.clusters[0].cluster.server}{"\n"}'
k config view --minify -o jsonpath='{.contexts[0].context.user}{"\n"}'
```
Create the identity namespace and an account:
```bash
k apply -f modules/03-api-authentication/identity.yaml
k auth can-i list pods -n ks-auth --as=system:serviceaccount:ks-auth:reader
```
Expected no; account existence alone does not grant workload permissions.

Optional TLS negative check using the endpoint and its actual CA without printing admin data:
```bash
SERVER="$(k config view --minify -o jsonpath='{.clusters[0].cluster.server}')"
k config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > .private/api-ca.crt
curl --cacert .private/api-ca.crt -sS -o /dev/null -w '%{http_code}\n' "$SERVER/api/v1/namespaces"
```
Expect TLS success but anonymous access denied (401/403 depending auth configuration); investigate if allowed. Never use insecure-skip-tls-verify to resolve a failed certificate check.

## Controlled attack scenario, misconfiguration and remediation

Scenario: a stale admin client certificate or malicious kubeconfig can lead to unauthorized access. Verify trust chain, expiration and current context; never run untrusted kubeconfig exec plugins. Simulate a denied anonymous request to your own lab only. Do not export client private keys. If exposed, revoke applicable access through identity provider or rotate affected credentials/trust according to incident plan.

## Troubleshooting

x509 unknown authority: confirm trusted CA; expired: verify clock and cert dates; SAN mismatch: compare server hostname/address with cert SAN; unauthorized: check valid credential, audience and issuer; forbidden: inspect RBAC. kubeadm certs check-expiration is for this self-managed lab, not the managed service control plane.

## Industry use case and production recommendations

Use private API endpoint, identity provider groups, MFA, short sessions and restrictive RBAC. Separate human/automation identities; remove stale mappings; restrict CSR approve/sign privileges and enforce rotation tested with rollback. Avoid shared kubeconfig. Record ownership for all trusted CAs and certificates; use managed identity instead of static keys.

## Interview and scenario-based Q&A

**Q1. 401 versus 403?**  
401 generally means authentication failed or missing; 403 means the identified caller is not authorized or an admission decision forbids the action.

**Q2. What is an OIDC ID token?**  
A signed identity assertion with issuer, audience, expiry and claims verified against configured trust.

**Q3. What is in a kubeconfig?**  
Named clusters, users and contexts; credentials may include certificates, tokens or exec references.

**Q4. TLS error after certificate rotation. What now?**  
Check clocks, chains, SANs and trusted CA rollout. Do not disable certificate verification.

## Assignment and evidence

Create a certificate inventory with expiry, issuer, owner and intended rotation cadence, plus an authentication/authorization troubleshooting flow.

Document in `evidence/03-api-authentication/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-auth; remove .private/api-ca.crt if desired.

## Further reading

- https://kubernetes.io/docs/reference/access-authn-authz/authentication/
- https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/
- https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/
