# 27 · Application security, secure debugging and security testing strategy

**Level:** Expert | **Suggested time:** 5 hours

## Concepts and subtopics

Kubernetes hardening cannot fix SQL injection, insecure deserialization, broken object authorization, SSRF, unsafe API auth, code vulnerabilities, token leakage, dependency flaws or weak encryption inside an app. Use OWASP ASVS/Top 10, SAST (Semgrep), SCA (Trivy/Dependency-Track), DAST in owned staging, fuzzing with limits, threat modeling, input validation, parameterized queries, safe dependency/update practices, TLS and explicit resource/tenant authorization. SSRF prevention includes validating destination intent, deny-by-default egress, approved DNS and cloud metadata restrictions; never rely only on DNS or one IP check. Application authentication and RBAC are independent of Kubernetes RBAC. Distinguish application identity, service identity and caller identity. Protect error messages, logs, OpenTelemetry spans, headers, and secret redaction. Debugging interfaces (exec, attach, port-forward, ephemeralcontainers, logs, proxy, Node debug) are access paths: review permissions, consent, audit, isolate dedicated debug image and avoid broad production admin. Ephemeral containers cannot be removed/restarted like ordinary containers; admission and security contexts still matter. Service mesh authorization does not replace application object-level authorization.

## Files in this module

- `identity.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `test_object_authorization.py` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Run the small offline toy authorization test (no real HTTP requests):
```bash
python3 modules/27-app-security-debug/test_object_authorization.py
```
Expected five passing tests verifying tenant-level read decisions and nonempty actor. The code is a teaching sketch, not a real identity/auth solution. For controlled Kubernetes debugging, use the capstone namespace after deployment or use the supplied harmless workload:
```bash
k apply -f modules/27-app-security-debug/identity.yaml
k -n ks-debug wait --for=condition=Ready pod/client --timeout=120s
SUB=system:serviceaccount:ks-debug:observer
k auth can-i get pods -n ks-debug --as="$SUB"
k auth can-i get pods/log -n ks-debug --as="$SUB"
k auth can-i create pods/exec -n ks-debug --as="$SUB"
k auth can-i create pods/portforward -n ks-debug --as="$SUB"
k auth can-i update pods/ephemeralcontainers -n ks-debug --as="$SUB"
```
Expected get pods and logs yes; exec, portforward and ephemeralcontainers no. Review which logs might contain confidential values before granting even read access. Debug your own restricted Pod as lab admin (not a real suspected compromise): `k -n ks-debug exec client -- id`; correlate audit-summary ks-debug. For optional app staging, use DAST tools like OWASP ZAP baseline against a benign service you own, with scope/rate restrictions, no exploit chain or credential collection; fix findings and test again. Do not use public targets.

## Controlled attack scenario, misconfiguration and remediation

Misconfigured app returns another tenant's data even though Kubernetes RBAC and NetworkPolicy are secure. The unit tests prove a simple authorization invariant; API/service-level containment and application fix are separate. Debugging Role accidentally grants port-forward access which can bypass intended network entry paths; narrow permissions and log approvals.

## Troubleshooting

App 401/403: identify whether gateway, service mesh, app authorization or Kubernetes API rejects; correlate request IDs and redacted logs. Debug forbidden: verify subresource and role, use approved temporary elevation rather than cluster-admin. Logs missing: check container selection, previous logs and app output; never dump all credentials to diagnose.

## Industry use case and production recommendations

Require app security architecture review alongside platform baseline; ownership of authz, endpoint/token validation, secrets handling, SAST/SCA/DAST, security test fixtures, abuse limits, dependency patching and redaction. Enforce just-in-time debug and restrict privileged debug tooling; record why access needed, expiry and evidence. Coordinate vulnerability disclosure and incidents with app owners.

## Interview and scenario-based Q&A

**Q1. Does Kubernetes RBAC prevent app broken object-level authorization?**  
No; it authorizes Kubernetes API resources, not domain objects handled by your app.

**Q2. Why can port-forward be sensitive?**  
It provides an API-mediated path to an internal workload, potentially bypassing normal ingress controls.

**Q3. What tests are needed besides static scans?**  
Authz/unit/integration tests, staged admission/network checks, appropriate DAST and runtime/monitoring validation.

**Q4. App logs contain tokens. What response?**  
Restrict access, preserve needed evidence, rotate affected credentials, fix redaction and investigate exposure.

## Assignment and evidence

Create an app security acceptance matrix and map each responsibility to app team, platform, CI or SOC. Record debugging permission matrix and negative authorization tests.

Document in `evidence/27-app-security-debug/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-debug.

## Further reading

- https://owasp.org/www-project-application-security-verification-standard/
- https://owasp.org/www-project-top-ten/
- https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/
- https://kubernetes.io/docs/concepts/workloads/pods/ephemeral-containers/
