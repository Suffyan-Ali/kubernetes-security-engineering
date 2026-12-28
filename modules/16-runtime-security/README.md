# 16 · Runtime detection, Falco, eBPF and response engineering

**Level:** Advanced | **Suggested time:** 6 hours

## Concepts and subtopics

Preventive controls cannot stop every application flaw. Runtime tools monitor system calls, process execution, file access, network activity and Kubernetes metadata. Falco can use modern eBPF or supported driver; Tetragon uses eBPF observability/enforcement; audit logs see API operations rather than all in-container behavior. Understand rule, condition, macros, lists, output, priorities, false positives, suppression, tuning and response. Distinguish detection from prevention: Falco alerts, not necessarily blocks. Detection sensors require sensitive access and sometimes root/kernel capabilities, so treat DaemonSet, driver and output as privileged infrastructure. Linux kernel/architecture, BTF, capabilities, seccomp and containerized kind nodes may affect compatibility. Do not disable host security controls to install a sensor. For high-fidelity practice use disposable Ubuntu VMs with supported kernel and Kubernetes.

## Files in this module

- `workload.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `sample-events.jsonl` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `falco-values-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Core lab: safe process evidence and fictional event triage.
```bash
k apply -f modules/16-runtime-security/workload.yaml
k -n ks-runtime wait --for=condition=Ready pod/client --timeout=120s
k -n ks-runtime exec client -- sh -c 'echo LAB_RUNTIME_TEST; id; ps'
k -n ks-runtime get pod client -o jsonpath='{.spec.containers[0].securityContext}{"\n"}'
python3 scripts/triage-events.py modules/16-runtime-security/sample-events.jsonl
```
Expected harmless process output and one high-priority synthetic alert (not an actual Falco observation). 
Optional actual Falco install on a compatible isolated cluster: install verified Helm binary; add Falco official Helm repo; list versions; select a pinned reviewed chart and inspect values/manifests.
```bash
helm repo add falcosecurity https://falcosecurity.github.io/charts
helm repo update
helm search repo falcosecurity/falco --versions
# Set FALCO_CHART_VERSION to compatible verified version before continuing
helm show values falcosecurity/falco --version "$FALCO_CHART_VERSION" > .private/falco-values-review.yaml
helm template falco falcosecurity/falco --version "$FALCO_CHART_VERSION" -n falco --set driver.kind=modern_ebpf > .private/falco-rendered.yaml
```
Review rendered privileges, images, host mounts, and chart version. Only if kernel/driver prerequisites match and you have installed the compatible chart on the disposable kind lab, use `helm --kubeconfig .private/kubeconfig --kube-context kind-ks-lab upgrade --install falco falcosecurity/falco --version "$FALCO_CHART_VERSION" -n falco --create-namespace --set driver.kind=modern_ebpf -f modules/16-runtime-security/falco-values-reference.yaml`. Check `k -n falco get pods` and `k -n falco logs -l app.kubernetes.io/name=falco --tail=100`. Trigger the harmless `k -n ks-runtime exec -it client -- sh` and exit; look for shell alert (ruleset dependent). The supplied optional custom rule watches the busybox process; shell builtin may not trigger syscall exec, so use `k -n ks-runtime exec client -- /bin/busybox echo LAB_RUNTIME_TEST` and adjust exact process fields to actual alert. Never treat lack of alert as a pass. If kind kernel driver unsupported, use VM, no bypass.

## Controlled attack scenario, misconfiguration and remediation

Unusual interactive shell or file mutation in a workload may indicate compromised app or legitimate maintenance. Demonstrate a safe shell/process event only. A detector that is blind to certain namespaces or drops events is a risk. Alert with Pod metadata, identity and timestamps; distinguish test events from incidents.

## Troubleshooting

No alerts: check sensor readiness, supported kernel/driver, event loss metrics, rules enabled, namespace selector, test process and output sink. Too many alerts: establish expected baseline, tune narrowly with expiry/owner. Sensor has excessive rights: review chart and isolate infra; do not run arbitrary privileged workload.

## Industry use case and production recommendations

Use runtime sensor at each node, central authenticated log sink, alerts mapped to threat model, SOC triage, response automation with safeguards, tested sensor coverage, event loss monitoring, least privileges and secured agent upgrades. Consider commercial CNAPP/CWPP where needed; runtime prevention policies require canary testing.

## Interview and scenario-based Q&A

**Q1. Falco vs PSA?**  
PSA rejects unsafe Pod specs at admission; Falco observes runtime behavior and alerts.

**Q2. What is eBPF used for here?**  
Kernel-level telemetry or enforcement without modifying each app; support and safety depend on kernel/runtime.

**Q3. A shell alert fired in production. What now?**  
Validate actor and context, correlate audit/runtime/network telemetry, preserve evidence, contain as warranted.

**Q4. No alerts during a known test. Is the cluster safe?**  
No. Verify sensor coverage, rule logic, event ingestion, driver and trigger; absence is not proof.

## Assignment and evidence

Document a detection hypothesis (unexpected shell), legitimate exception, test trigger, expected fields, alert severity, response and false positive handling.

Document in `evidence/16-runtime-security/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-runtime; if installed, helm --kubeconfig .private/kubeconfig --kube-context kind-ks-lab uninstall falco -n falco after exporting redacted results.

## Further reading

- https://falco.org/docs/setup/kubernetes/
- https://falco.org/docs/concepts/rules/
- https://tetragon.io/docs/
