# 21 · CIS benchmarks, posture management and continuous vulnerability management

**Level:** Expert | **Suggested time:** 6 hours

## Concepts and subtopics

Benchmarks translate security controls into measurable checks. CIS Kubernetes Benchmark profiles depend on distribution/version; managed services have tailored benchmark profiles. NSA/CISA hardening guidance, NIST SP 800-190, CNCF cloud-native security guidance, organizational frameworks (ISO 27001, SOC 2, PCI DSS where applicable) provide context; a scanner pass is not certification. Tools: kube-bench for applicable CIS checks, Kubescape for Kubernetes posture, Trivy Kubernetes/config, kube-linter, cloud CSPM/CNAPP, policy reports, OpenSCAP/Lynis for host controls. Evaluate applicability, severity, exploitability, exposure, asset owner, false positives, exception expiry, compensating controls, remediation verification and evidence. Vulnerability lifecycle: inventory → scan → prioritize → patch/rebuild → deploy → verify → continuous monitoring. Patch clusters, nodes, addons, images, OS, runtimes, CRDs, admission controllers and CI. Follow version skew and deprecation policies, upgrade staging/canary before prod. Separate benchmark findings from actual exploitable vulnerabilities.

## Files in this module

- `control-register.csv` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Baseline inventory:
```bash
k version
k get nodes -o wide
k get pods -A -o json | jq -r '.items[] | [.metadata.namespace,.metadata.name,([.spec.containers[].image]|join(","))] | @tsv'
python3 scripts/check-manifests.py
trivy config modules/07-workload-hardening
```
Install verified Kubescape CLI or kube-bench only from official releases; record supported frameworks and version. Use manifest-only scanning first: `kubescape scan modules/07-workload-hardening/workload.yaml` (confirm CLI help). Kube-bench needs host/config access to evaluate nodes; run only inside disposable kubeadm VM per official instructions, or approved read-only assessment with documented mounts and least necessary rights. A kind cluster differs from production; do not attempt to force all CIS tests green. For production provider choose relevant benchmark version and validate manual findings. Populate `templates/risk-register.csv` and control register below; store redacted reports under evidence. Compare before and after one real fix.

## Controlled attack scenario, misconfiguration and remediation

A scanner flags a risky permission or stale image; team suppresses it without evidence. Use a risk register and explicit review: genuine issue, accepted risk with expiry, nonapplicable or false positive. Never alter cluster settings purely to satisfy irrelevant benchmark checks. Dry-run negative fixtures serve as preventative policy proof, not exploitation.

## Troubleshooting

False positive: compare actual effective defaults/version/provider ownership; assess manually and document. Scanner requires cluster admin: review requested API permissions, use offline mode or narrowly scoped audit identity where feasible. Benchmark outdated: choose profile supported by cluster and provider. Scanner failure is not a pass.

## Industry use case and production recommendations

Regular posture scans, drift alerts, version/patch inventory, risk-based SLAs, policy exceptions, executive report and continuous evidence; keep evidence protected and time-stamped. Assign clear responsibility to cloud provider, platform, app and SOC. Map controls to business compliance explicitly; involve qualified auditors for attestation.

## Interview and scenario-based Q&A

**Q1. What is CIS Benchmark?**  
A scoped configuration-hardening checklist for a technology/profile, not a guarantee of security.

**Q2. Does kube-bench pass mean compliant?**  
No. It checks applicable controls; organizations need broader evidence, ownership, risk and governance.

**Q3. How handle a nonapplicable finding?**  
Record benchmark version, applicability rationale, supporting evidence, reviewer and review date.

**Q4. Critical runtime CVE, no fix yet. What do?**  
Assess exposure, isolate/mitigate, monitor, time-bound exception and patch/rebuild once fixed; follow incident procedure if exploited.

## Assignment and evidence

Create a 15-control assessment with applicability, evidence, risk rating, owner and remediation deadline, and demonstrate a before/after correction.

Document in `evidence/21-compliance/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Keep the files and notes. Remove only lab-created resources if applicable; never apply this lesson to an existing workplace cluster.

## Further reading

- https://www.cisecurity.org/benchmark/kubernetes
- https://github.com/aquasecurity/kube-bench
- https://kubescape.io/docs/
- https://csrc.nist.gov/pubs/sp/800/190/final
- https://kubernetes.io/releases/version-skew-policy/
