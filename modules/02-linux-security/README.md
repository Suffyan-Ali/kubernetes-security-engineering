# 02 · Linux security, containers and kernel isolation

**Level:** Foundation | **Suggested time:** 5 hours

## Concepts and subtopics

Connect your Ubuntu administration experience to Kubernetes. A container is a process, not a virtual machine. PID, mount, network, IPC, UTS and user namespaces provide different views; cgroups limit resources; Linux DAC (UID/GID/mode), capabilities, seccomp and LSMs (AppArmor on Ubuntu, SELinux on RHEL-based hosts) restrict access. AppArmor is path/profile-based; SELinux uses labels and policy. Root within a container is dangerous even if capabilities are reduced. The shared kernel creates breakout risk. Use nonroot UID, drop capabilities, no_new_privs, read-only root filesystem, controlled writable mounts, default seccomp and sandboxed runtimes where required.

Cgroups are not security ACLs, and network policy does not control syscalls. Understand privileged, hostPID/IPC/network, hostPath, runtime sockets, device access and procfs. Pod-level vs container-level securityContext: UID and seccomp may be set at Pod level, privilege escalation, capabilities and read-only filesystem at container level. Init and debug containers must be reviewed too.

## Files in this module

- `workload.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Inspect your Ubuntu host without changing it:
```bash
id
uname -r
lsns | head
stat -fc %T /sys/fs/cgroup
cat /sys/kernel/security/lsm 2>/dev/null || true
sudo aa-status
```
Run the restricted workload:
```bash
k apply -f modules/02-linux-security/workload.yaml
k -n ks-linux wait --for=condition=Ready pod/client --timeout=120s
k -n ks-linux exec client -- id
k -n ks-linux exec client -- sh -c 'grep -E "CapEff|NoNewPrivs|Seccomp" /proc/1/status'
k -n ks-linux exec client -- sh -c 'touch /blocked-test'
```
Expected: UID 65532, CapEff zero, NoNewPrivs 1, Seccomp mode 2 where runtime supports it; touch fails due to filesystem permission/read-only. Repeat with the writable emptyDir Pod: `k -n ks-linux exec writable -- sh -c 'echo safe > /work/test && cat /work/test'`. Expect success. Compare paths and risk. Use dry-run to see whether a privileged spec would be admitted (module 06); never launch it.

## Controlled attack scenario, misconfiguration and remediation

Risk: an app ships as root with broad capabilities, writable root filesystem and mounted runtime socket. An attacker could gain more access if the app is compromised. In this lab, demonstrate harmless failed filesystem writes and capability state, not a container escape. Fix with the supplied securityContext, a scoped emptyDir and deny dangerous Pod fields.

## Troubleshooting

If ContainerCreating persists, inspect describe pod and events. Nonroot image incompatibility: fix Dockerfile and directory ownership, not runAsUser: 0. Read-only filesystem errors: identify the specific needed path and mount a minimal volume. AppArmor may be absent inside nested kind or kernel features unavailable; inspect host/kernel instead of disabling enforcement. For RHEL study SELinux AVC denials and policy.

## Industry use case and production recommendations

A production platform enforces restricted workloads, runtime defaults, kernel patch SLAs, sandbox isolation for untrusted workloads, and dedicated system namespaces for reviewed DaemonSets. Use gVisor/Kata or separate VMs for higher isolation when compatible. Do not assume Pod Security Standards enforce readOnlyRootFilesystem, AppArmor profile deployment or node patching.

## Interview and scenario-based Q&A

**Q1. What separates processes in containers?**  
Namespaces partition visibility; cgroups govern resource usage. Capabilities, seccomp, DAC and LSMs constrain operations.

**Q2. Why drop all capabilities?**  
It reduces kernel privileges beyond merely using a nonroot user.

**Q3. Why seccomp?**  
It filters syscalls. It is not a network firewall or a substitute for patching.

**Q4. A read-only container cannot write a cache. What fix?**  
Mount a bounded writable emptyDir at the required location; retain read-only root and nonroot identity.

## Assignment and evidence

Capture UID, capability, no_new_privs and seccomp evidence. Explain why fsGroup and emptyDir solved a real filesystem problem. Read official AppArmor and SELinux guidance.

Document in `evidence/02-linux-security/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-linux

## Further reading

- https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/
- https://kubernetes.io/docs/reference/node/seccomp/
- https://kubernetes.io/docs/tasks/configure-pod-container/security-context/
