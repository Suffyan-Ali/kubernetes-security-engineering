# 11 · Ingress, Gateway API, TLS and service-mesh security

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

An Ingress is a routing API resource; it needs an installed Ingress controller. Gateway API separates infrastructure owner, Gateway and Route attachment, with permitted listeners and cross-namespace ReferenceGrants. A Service of type ClusterIP is internal, NodePort opens node ports, LoadBalancer provisions provider exposure. TLS encrypts transport; server certificate verification authenticates endpoint; mTLS authenticates both peers. TLS termination at a gateway does not automatically encrypt upstream traffic. Service meshes (Istio, Linkerd) can provide workload mTLS, identity-based authorization, telemetry and policy; require validated trust, certificate rotation, strict mode and an enforcement-aware traffic path. L7 authorization, WAF, rate limits, secure headers, JWT auth, DDoS protection, private load balancers, TLS policies and DNS ownership are extra controls. Know difference between ingress, egress, DNS, endpoint identity and network segmentation.

## Files in this module

- `workload.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `ingress-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Run a local TLS exercise, not a public service:
```bash
mkdir -p .private/tls
chmod 700 .private/tls
(umask 077; openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj '/CN=lab.local' -addext 'subjectAltName=DNS:lab.local' -keyout .private/tls/server.key -out .private/tls/server.crt)
openssl x509 -in .private/tls/server.crt -noout -subject -issuer -dates -ext subjectAltName
k apply -f modules/11-ingress-tls/workload.yaml
k -n ks-tls create secret tls lab-tls --cert=.private/tls/server.crt --key=.private/tls/server.key
k apply --dry-run=server -f modules/11-ingress-tls/ingress-reference.yaml
k -n ks-tls get secret lab-tls -o custom-columns=NAME:.metadata.name,TYPE:.type
```
Only the reference Ingress is validated; no controller is installed, so do not claim routing works. Prove TLS on loopback with a local OpenSSL server in terminal 1:
```bash
openssl s_server -accept 127.0.0.1:8443 -cert .private/tls/server.crt -key .private/tls/server.key -www
```
In terminal 2:
```bash
cd "$HOME/Projects/kubernetes-security-engineering"
curl --noproxy '*' --cacert .private/tls/server.crt --resolve lab.local:8443:127.0.0.1 https://lab.local:8443/ -o /dev/null -w '%{http_code}\n'
curl --noproxy '*' --cacert .private/tls/server.crt --resolve wrong.local:8443:127.0.0.1 https://wrong.local:8443/
```
First succeeds (200); second fails on hostname mismatch. Stop local server with Ctrl+C. Optional separate advanced environment: choose a supported Gateway API controller (e.g. Envoy Gateway) with version-compatible CRDs, use official install docs; configure a local-only Gateway HTTPS listener and HTTPRoute, validate status Accepted/ResolvedRefs, test TLS with a trusted CA, then strict mTLS across two test services using official mesh docs. Record separation of end-user and workload certificates.

## Controlled attack scenario, misconfiguration and remediation

A gateway accepts plaintext or client bypasses cert verification. The lab produces a harmless hostname mismatch and verifies failure; never use curl -k as a fix. Prevent uncontrolled public NodePort/LoadBalancer and stale default backend routes. Misconfigured mTLS permissive mode may allow plaintext; verify actual peer authentication.

## Troubleshooting

No address: check ingressClass/controller and status; 404: host/path and route binding; 502/503: endpoints/readiness/ports, upstream TLS policy and NetworkPolicy. TLS errors: trust chain, SAN, expiration, SNI, Secret namespace/type. In mesh check sidecar/ambient enrollment, peer authentication and authorization policy before blaming DNS.

## Industry use case and production recommendations

Platform teams own approved Gateway classes and listeners, DNS and certificates (cert-manager, ACME, private CA), private/public separation, WAF, mTLS where required, and identity-aware authorization. Track expiry, cipher/protocol policy, route ownership and egress. Do not deploy unmaintained controllers or assume TLS on every hop.

## Interview and scenario-based Q&A

**Q1. Ingress vs Ingress controller?**  
Ingress describes routes; the controller implements them. Gateway API provides more explicit role separation and route attachment.

**Q2. TLS vs mTLS?**  
TLS authenticates server with trusted cert; mTLS validates client identity as well.

**Q3. What causes x509 hostname mismatch?**  
The requested hostname does not match a valid SAN in server certificate.

**Q4. Ingress TLS works but backend is plaintext. Is it end-to-end encrypted?**  
No. Add authenticated upstream TLS or service-mesh mTLS and verify each hop.

## Assignment and evidence

Create a TLS trust/expiry test, document each hop and establish a migration plan from HTTP to verified HTTPS/mTLS.

Document in `evidence/11-ingress-tls/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Stop s_server and k delete namespace ks-tls; keep/remove lab-only private certificate files as appropriate.

## Further reading

- https://kubernetes.io/docs/concepts/services-networking/ingress/
- https://gateway-api.sigs.k8s.io/
- https://cert-manager.io/docs/
- https://istio.io/latest/docs/tasks/security/
- https://linkerd.io/
