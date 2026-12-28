# 07 · Secure deployment design and runtime isolation

**Level:** Intermediate | **Suggested time:** 5 hours

## Concepts and subtopics

A secure workload uses least privilege across image, runtime and requests. Use nonroot, minimal image, pinned digests in production, read-only root, bounded scratch, seccomp, dropped capabilities, explicit requests/limits, startup/readiness/liveness probes, graceful shutdown, serviceAccount token off, minimal services and no host mounts or host networking. Init containers, sidecars, ephemeral containers, lifecycle hooks and debug tools are part of the attack surface. Security profile choices include AppArmor RuntimeDefault/Localhost (profile on every node), SELinux options, seccomp Localhost, user namespaces (hostUsers false where supported), RuntimeClass with gVisor/Kata, safe sysctls and isolated node pools. RuntimeClass requires a matching handler on the nodes; do not blindly deploy a runtime configuration.

## Files in this module

- `workload.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `runtimeclass-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Deploy a simple nonroot web workload and internal Service:
```bash
k apply -f modules/07-workload-hardening/workload.yaml
k -n ks-hardening rollout status deployment/secure-web --timeout=180s
k -n ks-hardening get pods -o wide
k -n ks-hardening exec deployment/secure-web -- id
k -n ks-hardening exec deployment/secure-web -- sh -c 'grep -E "CapEff|NoNewPrivs|Seccomp" /proc/1/status'
k -n ks-hardening exec deployment/secure-web -- sh -c 'wget -qO- http://127.0.0.1:8080'
k -n ks-hardening exec deployment/secure-web -- sh -c 'touch /etc/test'
k get runtimeclass
```
Expect security-lab-ok, nonroot and denied filesystem write. The busybox shell is deliberately present for instruction; production application images should minimize tools. Review the hypothetical runtimeclass example (do not apply until node runtime handler is installed and verified). Inspect `k explain pod.spec.hostUsers` to see API availability; user namespace support also depends on runtime/kernel/storage.

## Controlled attack scenario, misconfiguration and remediation

An application requires writing /tmp and its author requests privileged mode. Provide a bounded emptyDir at /tmp instead, confirm ownership and test negative writes elsewhere. A compromised debug tool can increase attack surface; restrict pods/ephemeralcontainers and exec, and log approved debugging.

## Troubleshooting

CrashLoopBackOff: inspect k logs and describe, probes and filesystem writes. CreateContainerError: inspect runAsNonRoot vs image USER, UID and volume ownership. Localhost profile missing: deploy verified profile to appropriate nodes; avoid Unconfined workaround. If sandbox runtime unavailable, inspect RuntimeClass handler and scheduling.

## Industry use case and production recommendations

Use hardened golden Deployment templates, immutable signed digests, security controls for all container types, separate debug authorization, limited writable paths and node isolation. Sidecars are not inherently a trust boundary. Add PDBs, resource sizing and disruption tests; availability is a security requirement.

## Interview and scenario-based Q&A

**Q1. What does allowPrivilegeEscalation=false do?**  
Requests no_new_privs, limiting a process gaining more privilege through exec.

**Q2. Read-only root versus Secret volume?**  
Root filesystem protection does not prohibit separately mounted volumes; scope and protect them.

**Q3. What is RuntimeClass?**  
An API choice for runtime handler and scheduling/overhead; the node runtime must support it.

**Q4. Why does nonroot app fail to write a mounted directory?**  
Ownership or mount policy mismatch. Align UID/GID/fsGroup or provision permissions rather than run as root.

## Assignment and evidence

Add a bounded scratch mount and startup probe; prove the app works while /etc stays read-only. Record runtime options that require another VM.

Document in `evidence/07-workload-hardening/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-hardening

## Further reading

- https://kubernetes.io/docs/tasks/configure-pod-container/security-context/
- https://kubernetes.io/docs/concepts/containers/runtime-class/
- https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/
